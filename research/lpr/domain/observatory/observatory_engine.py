"""Observatory session orchestration — emits events, never trades (M2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Sequence

from lpr.core.result import DomainError, Result
from lpr.domain.bars import Bar, DailyBar
from lpr.domain.engines.adr_engine import ADREngine
from lpr.domain.engines.pivot_engine import PivotEngine
from lpr.domain.engines.zone_engine import LiquidityZoneEngine, ZoneBand
from lpr.domain.enums import TradeSession
from lpr.domain.event_types import MarketEventType, ResearchStatus, ZoneId, ZoneOutcome
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord, new_event_id
from lpr.domain.observatory.session_rules import classify_session
from lpr.domain.observatory.zone_tracker import ZoneTracker


@dataclass
class ObservatoryConfig:
    """Observation parameters — loaded from YAML at infrastructure layer."""

    symbol: str
    pip_size: Decimal
    adr_lookback_days: int
    adr_method: str
    zone_width_adr_fraction: Decimal
    spread_pips: Decimal
    data_version: str
    observatory_run_id: str
    research_id: str | None = None
    rejection_threshold_pips: Decimal = Decimal("15")
    breakout_threshold_pips: Decimal = Decimal("15")


@dataclass
class ObservatorySession:
    """One trading day observation context."""

    trading_day: date
    pivot: Decimal
    adr_pips: Decimal
    zones: dict[ZoneId, ZoneBand]
    tracker: ZoneTracker
    events: list[MarketEvent] = field(default_factory=list)
    records: list[ZoneObservationRecord] = field(default_factory=list)


class ObservatoryEngine:
    """
    Replay or live observation engine.

    Computes pivot/ADR/zones, tracks touches, produces event stream.
    No trading, no PnL, no optimization.
    """

    def __init__(self, config: ObservatoryConfig) -> None:
        self._config = config
        self._pivot_engine = PivotEngine()
        self._adr_engine = ADREngine()
        self._zone_engine = LiquidityZoneEngine()
        self._status = ResearchStatus.IDLE

    @property
    def status(self) -> ResearchStatus:
        return self._status

    def run_replay(
        self,
        daily_bars: Sequence[DailyBar],
        intraday_bars: Sequence[Bar],
    ) -> Result[list[MarketEvent]]:
        if len(daily_bars) < self._config.adr_lookback_days + 1:
            return Result.err(
                DomainError(
                    "OBS_INSUFFICIENT_DATA",
                    "Not enough daily bars for ADR lookback + pivot prior day",
                )
            )

        self._status = ResearchStatus.OBSERVING
        all_events: list[MarketEvent] = []
        all_zone_records: list[ZoneObservationRecord] = []

        # Group intraday bars by date
        bars_by_day: dict[date, list[Bar]] = {}
        for bar in intraday_bars:
            d = bar.timestamp.date()
            bars_by_day.setdefault(d, []).append(bar)
        for d in bars_by_day:
            bars_by_day[d].sort(key=lambda b: b.timestamp)

        daily_index = {b.session_date: b for b in daily_bars}
        sorted_days = sorted(bars_by_day.keys())

        for trading_day in sorted_days:
            prior_candidates = [b for b in daily_bars if b.session_date < trading_day]
            if not prior_candidates:
                continue
            prior = prior_candidates[-1]

            pivot_result = self._pivot_engine.compute(prior, self._config.symbol)
            if pivot_result.is_err:
                return Result.err(pivot_result.error)  # type: ignore[arg-type]

            history = [b for b in daily_bars if b.session_date < trading_day]
            if len(history) < self._config.adr_lookback_days:
                continue
            adr_result = self._adr_engine.compute(
                history,
                self._config.adr_lookback_days,
                self._config.adr_method,
                self._config.pip_size,
            )
            if adr_result.is_err:
                return Result.err(adr_result.error)  # type: ignore[arg-type]

            levels = pivot_result.value
            adr_pips = adr_result.value
            assert levels is not None and adr_pips is not None

            zones_result = self._zone_engine.build_zones(
                levels,
                adr_pips,
                self._config.pip_size,
                self._config.zone_width_adr_fraction,
            )
            if zones_result.is_err:
                return Result.err(zones_result.error)  # type: ignore[arg-type]
            zones = zones_result.value
            assert zones is not None

            tracker = ZoneTracker(
                pip_size=self._config.pip_size,
                rejection_threshold_pips=self._config.rejection_threshold_pips,
                breakout_threshold_pips=self._config.breakout_threshold_pips,
            )

            session_events = self._open_session(trading_day, levels.pivot, adr_pips, zones)

            current_session: TradeSession | None = None
            for bar in bars_by_day[trading_day]:
                session = classify_session(bar.timestamp)
                if session != current_session:
                    current_session = session
                    session_events.append(
                        self._make_event(
                            MarketEventType.SESSION_CHANGED,
                            bar.timestamp,
                            trading_day,
                            session,
                            pivot=levels.pivot,
                            adr_pips=adr_pips,
                            current_price=bar.close,
                            extra={"session": session.value},
                        )
                    )

                spread_event = self._make_event(
                    MarketEventType.SPREAD_UPDATED,
                    bar.timestamp,
                    trading_day,
                    session,
                    pivot=levels.pivot,
                    adr_pips=adr_pips,
                    spread_pips=self._config.spread_pips,
                    current_price=bar.close,
                )
                session_events.append(spread_event)

                closed, new_touches = tracker.on_bar(
                    timestamp=bar.timestamp,
                    high=bar.high,
                    low=bar.low,
                    close=bar.close,
                    spread_pips=self._config.spread_pips,
                    session=session,
                    pivot=levels.pivot,
                    adr_pips=adr_pips,
                    zones=zones,
                    symbol=self._config.symbol,
                    trading_day=trading_day,
                    run_id=self._config.observatory_run_id,
                    data_version=self._config.data_version,
                    research_id=self._config.research_id,
                )

                for rec in new_touches:
                    session_events.append(
                        self._make_event(
                            MarketEventType.ZONE_TOUCHED,
                            rec.first_touch_time or bar.timestamp,
                            trading_day,
                            rec.session_at_first_touch or session,
                            zone_id=rec.zone_id,
                            pivot=rec.pivot_level,
                            adr_pips=rec.adr_pips,
                            spread_pips=rec.spread_at_first_touch_pips,
                            touch_number=rec.touch_number,
                        )
                    )

                for rec in closed:
                    all_zone_records.append(rec)
                    session_events.extend(self._events_from_record(rec, bar.timestamp, session))

            # End of day
            eod_time = bars_by_day[trading_day][-1].timestamp + timedelta(minutes=1)
            for rec in tracker.close_session(eod_time):
                all_zone_records.append(rec)
                session_events.extend(self._events_from_record(rec, eod_time, current_session or TradeSession.OFF_HOURS))

            session_events.append(
                self._make_event(
                    MarketEventType.END_OF_DAY,
                    eod_time,
                    trading_day,
                    current_session or TradeSession.OFF_HOURS,
                    pivot=levels.pivot,
                    adr_pips=adr_pips,
                )
            )
            all_events.extend(session_events)

        self._status = ResearchStatus.RUN_COMPLETE
        self._zone_records = all_zone_records
        return Result.ok(all_events)

    @property
    def zone_records(self) -> list[ZoneObservationRecord]:
        return list(getattr(self, "_zone_records", []))

    def _open_session(
        self,
        trading_day: date,
        pivot: Decimal,
        adr_pips: Decimal,
        zones: dict[ZoneId, ZoneBand],
    ) -> list[MarketEvent]:
        ts = datetime.combine(trading_day, datetime.min.time())
        session = TradeSession.ASIA
        events: list[MarketEvent] = [
            self._make_event(
                MarketEventType.PIVOT_CALCULATED,
                ts,
                trading_day,
                session,
                pivot=pivot,
                adr_pips=adr_pips,
            ),
            self._make_event(
                MarketEventType.ADR_CALCULATED,
                ts,
                trading_day,
                session,
                pivot=pivot,
                adr_pips=adr_pips,
            ),
        ]
        for zone_id, band in zones.items():
            events.append(
                self._make_event(
                    MarketEventType.LIQUIDITY_ZONE_CREATED,
                    ts,
                    trading_day,
                    session,
                    zone_id=zone_id,
                    pivot=pivot,
                    adr_pips=adr_pips,
                    current_price=band.center,
                    extra={"lower": str(band.lower), "upper": str(band.upper)},
                )
            )
        return events

    def _events_from_record(
        self,
        rec: ZoneObservationRecord,
        timestamp: datetime,
        session: TradeSession,
    ) -> list[MarketEvent]:
        events: list[MarketEvent] = []
        if rec.first_touch_time is None:
            return events

        touch_id = new_event_id()
        if rec.outcome == ZoneOutcome.REJECTED:
            outcome_type = MarketEventType.ZONE_REJECTED
        elif rec.outcome == ZoneOutcome.BROKEN:
            outcome_type = MarketEventType.ZONE_BROKEN
        else:
            outcome_type = MarketEventType.OBSERVATION_CLOSED
        events.append(
            self._make_event(
                outcome_type,
                timestamp,
                rec.trading_day,
                session,
                zone_id=rec.zone_id,
                pivot=rec.pivot_level,
                adr_pips=rec.adr_pips,
                pip_delta=rec.max_rejection_pips if rec.outcome == ZoneOutcome.REJECTED else rec.max_breakout_pips,
                touch_number=rec.touch_number,
                parent_event_id=touch_id,
                extra={
                    "mfe_pips": str(rec.max_favorable_excursion_pips),
                    "mae_pips": str(rec.max_adverse_excursion_pips),
                    "outcome": rec.outcome.value,
                },
            )
        )
        return events

    def _make_event(
        self,
        event_type: MarketEventType,
        timestamp: datetime,
        trading_day: date,
        session: TradeSession,
        *,
        zone_id: ZoneId | None = None,
        pivot: Decimal | None = None,
        adr_pips: Decimal | None = None,
        spread_pips: Decimal | None = None,
        current_price: Decimal | None = None,
        pip_delta: Decimal | None = None,
        touch_number: int | None = None,
        parent_event_id: str | None = None,
        event_id: str | None = None,
        extra: dict[str, str] | None = None,
    ) -> MarketEvent:
        distance = None
        if pivot is not None and current_price is not None and self._config.pip_size > 0:
            distance = (current_price - pivot) / self._config.pip_size

        return MarketEvent(
            event_id=event_id or new_event_id(),
            event_type=event_type,
            timestamp=timestamp,
            symbol=self._config.symbol,
            trading_day=trading_day,
            session=session,
            observatory_run_id=self._config.observatory_run_id,
            data_version=self._config.data_version,
            research_id=self._config.research_id,
            zone_id=zone_id,
            pivot_level=pivot,
            adr_pips=adr_pips,
            spread_pips=spread_pips,
            current_price=current_price,
            distance_to_pivot_pips=distance,
            touch_number=touch_number,
            pip_delta=pip_delta,
            parent_event_id=parent_event_id,
            extra=extra or {},
        )
