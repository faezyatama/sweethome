"""Per-zone touch and excursion tracking — pure domain logic (M2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from lpr.domain.engines.zone_engine import ZoneBand
from lpr.domain.enums import TradeSession
from lpr.domain.event_types import ZoneId, ZoneOutcome
from lpr.domain.events.market_event import ZoneObservationRecord


@dataclass
class ActiveTouch:
    """In-progress touch observation."""

    record: ZoneObservationRecord
    zone_band: ZoneBand
    touch_start_price: Decimal
    is_support_zone: bool


@dataclass
class ZoneTracker:
    """
    Track touches, rejections, breakouts per zone for one session.

    Support zones (S1, S2): favorable = price up, adverse = price down.
    Resistance zones (R1, R2): favorable = price down, adverse = price up.
    """

    pip_size: Decimal
    rejection_threshold_pips: Decimal = Decimal("15")
    breakout_threshold_pips: Decimal = Decimal("15")
    bounce_milestones: tuple[Decimal, ...] = (
        Decimal("20"),
        Decimal("40"),
        Decimal("80"),
        Decimal("120"),
    )
    breakout_milestones: tuple[Decimal, ...] = (
        Decimal("15"),
        Decimal("30"),
        Decimal("60"),
    )
    _touch_counts: dict[ZoneId, int] = field(default_factory=dict)
    _active: dict[ZoneId, ActiveTouch] = field(default_factory=dict)
    _closed: list[ZoneObservationRecord] = field(default_factory=list)
    _bounce_hit: dict[ZoneId, set[Decimal]] = field(default_factory=dict)
    _breakout_hit: dict[ZoneId, set[Decimal]] = field(default_factory=dict)

    def _is_support(self, zone_id: ZoneId) -> bool:
        return zone_id in (ZoneId.S1, ZoneId.S2)

    def _price_in_zone(self, price: Decimal, band: ZoneBand) -> bool:
        return band.lower <= price <= band.upper

    def _to_pips(self, price_delta: Decimal) -> Decimal:
        return price_delta / self.pip_size

    def on_bar(
        self,
        timestamp: datetime,
        high: Decimal,
        low: Decimal,
        close: Decimal,
        spread_pips: Decimal,
        session: TradeSession,
        pivot: Decimal,
        adr_pips: Decimal,
        zones: dict[ZoneId, ZoneBand],
        symbol: str,
        trading_day: datetime,
        run_id: str,
        data_version: str,
        research_id: str | None = None,
    ) -> tuple[list[ZoneObservationRecord], list[ZoneObservationRecord]]:
        """Process one bar; return (newly_closed, new_touches)."""
        newly_closed: list[ZoneObservationRecord] = []
        new_touches: list[ZoneObservationRecord] = []
        day = trading_day if isinstance(trading_day, date) else trading_day.date()

        for zone_id, band in zones.items():
            # Check active touch updates using bar extremes
            if zone_id in self._active:
                active = self._active[zone_id]
                rec = active.record
                ref = active.touch_start_price
                support = active.is_support_zone

                for price in (high, low, close):
                    if support:
                        favorable = self._to_pips(price - ref)
                        adverse = self._to_pips(ref - price)
                    else:
                        favorable = self._to_pips(ref - price)
                        adverse = self._to_pips(price - ref)

                    if favorable > rec.max_favorable_excursion_pips:
                        rec.max_favorable_excursion_pips = favorable
                        rec.max_rejection_pips = favorable
                    if adverse > rec.max_adverse_excursion_pips:
                        rec.max_adverse_excursion_pips = adverse
                        rec.max_breakout_pips = adverse

                    self._maybe_mark_rejection(rec, favorable, timestamp)
                    self._maybe_mark_breakout(rec, adverse, timestamp)

                rec.last_touch_time = timestamp
                if rec.outcome != ZoneOutcome.OPEN:
                    rec.observation_closed_time = timestamp
                    if rec.first_touch_time:
                        rec.zone_lifetime_seconds = int(
                            (timestamp - rec.first_touch_time).total_seconds()
                        )
                    self._closed.append(rec)
                    del self._active[zone_id]
                    newly_closed.append(rec)
                continue

            # Detect new touch
            touched = self._price_in_zone(low, band) or self._price_in_zone(high, band)
            if not touched:
                continue

            touch_count = self._touch_counts.get(zone_id, 0) + 1
            self._touch_counts[zone_id] = touch_count
            touch_price = close

            rec = ZoneObservationRecord(
                zone_id=zone_id,
                symbol=symbol,
                trading_day=day,
                pivot_level=pivot,
                adr_pips=adr_pips,
                observatory_run_id=run_id,
                data_version=data_version,
                research_id=research_id,
                touch_number=touch_count,
                first_touch_time=timestamp if touch_count == 1 else None,
                second_touch_time=timestamp if touch_count == 2 else None,
                last_touch_time=timestamp,
                spread_at_first_touch_pips=spread_pips,
                session_at_first_touch=session,
                zone_created_time=timestamp,
            )
            if touch_count == 1:
                rec.first_touch_time = timestamp
            elif touch_count == 2:
                rec.second_touch_time = timestamp

            self._active[zone_id] = ActiveTouch(
                record=rec,
                zone_band=band,
                touch_start_price=touch_price,
                is_support_zone=self._is_support(zone_id),
            )
            new_touches.append(rec)

        return newly_closed, new_touches

    def _maybe_mark_rejection(
        self, rec: ZoneObservationRecord, favorable_pips: Decimal, timestamp: datetime
    ) -> None:
        if favorable_pips >= self.rejection_threshold_pips and rec.outcome == ZoneOutcome.OPEN:
            rec.outcome = ZoneOutcome.REJECTED
            if rec.first_touch_time and rec.time_to_rejection_seconds is None:
                rec.time_to_rejection_seconds = int(
                    (timestamp - rec.first_touch_time).total_seconds()
                )

    def _maybe_mark_breakout(
        self, rec: ZoneObservationRecord, adverse_pips: Decimal, timestamp: datetime
    ) -> None:
        if adverse_pips >= self.breakout_threshold_pips:
            rec.outcome = ZoneOutcome.BROKEN
            if rec.first_touch_time and rec.time_to_breakout_seconds is None:
                rec.time_to_breakout_seconds = int(
                    (timestamp - rec.first_touch_time).total_seconds()
                )

    def close_session(self, timestamp: datetime) -> list[ZoneObservationRecord]:
        """Close all open observations at end of session."""
        closed: list[ZoneObservationRecord] = []
        for zone_id in list(self._active.keys()):
            rec = self._active[zone_id].record
            rec.observation_closed_time = timestamp
            if rec.first_touch_time:
                rec.zone_lifetime_seconds = int(
                    (timestamp - rec.first_touch_time).total_seconds()
                )
            if rec.outcome == ZoneOutcome.OPEN:
                rec.outcome = ZoneOutcome.REJECTED if rec.max_rejection_pips > 0 else ZoneOutcome.OPEN
            closed.append(rec)
            self._closed.append(rec)
            del self._active[zone_id]
        return closed

    @property
    def closed_records(self) -> list[ZoneObservationRecord]:
        return list(self._closed)

    def touch_count(self, zone_id: ZoneId) -> int:
        return self._touch_counts.get(zone_id, 0)
