"""Research quality gate — block conclusions from undersampled data."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from typing import Sequence

from lpr.domain.enums import QualityGateVerdict
from lpr.domain.event_types import MarketEventType, ZoneOutcome
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord
from lpr.domain.research.research_experiment import (
    BrokerComparison,
    ResearchExperiment,
    ResearchQualityGateConfig,
    ResearchQualityGateResult,
    YearBreakdown,
)


class ResearchQualityGate:
    """
    Evaluate whether a research run has enough evidence to draw conclusions.

    Rules:
    - Minimum event count (default 1,000 quality events)
    - Year-by-year breakdown for consistency checks
    - Multi-broker comparison when configured
    """

    def evaluate(
        self,
        research: ResearchExperiment,
        events: Sequence[MarketEvent],
        zone_records: Sequence[ZoneObservationRecord],
        *,
        broker_event_counts: dict[str, int] | None = None,
        broker_bounce_rates: dict[str, Decimal] | None = None,
    ) -> ResearchQualityGateResult:
        cfg = research.quality_gate
        quality_events = self._count_quality_events(events)
        messages: list[str] = []

        event_ok = quality_events >= cfg.min_events
        if not event_ok:
            messages.append(
                f"Insufficient events: {quality_events} < {cfg.min_events} required"
            )

        year_breakdown = self._year_breakdown(events, zone_records)
        year_consistency_ok = self._check_year_consistency(year_breakdown, cfg, messages)

        broker_comparisons = self._broker_comparisons(
            research, broker_event_counts, broker_bounce_rates
        )
        multi_broker_ok = self._check_multi_broker(cfg, broker_comparisons, messages)

        if event_ok and year_consistency_ok and multi_broker_ok:
            verdict = QualityGateVerdict.PASS
        elif quality_events == 0:
            verdict = QualityGateVerdict.INCONCLUSIVE
        else:
            verdict = QualityGateVerdict.FAIL

        return ResearchQualityGateResult(
            research_id=research.research_id,
            verdict=verdict,
            event_count=len(events),
            quality_event_count=quality_events,
            min_events_required=cfg.min_events,
            year_breakdown=tuple(year_breakdown),
            broker_comparisons=tuple(broker_comparisons),
            year_consistency_ok=year_consistency_ok,
            multi_broker_ok=multi_broker_ok,
            messages=tuple(messages),
            evaluated_at=datetime.now(timezone.utc),
        )

    @staticmethod
    def _count_quality_events(events: Sequence[MarketEvent]) -> int:
        return sum(
            1
            for e in events
            if e.event_type
            in (
                MarketEventType.ZONE_TOUCHED,
                MarketEventType.ZONE_REJECTED,
                MarketEventType.ZONE_BROKEN,
            )
            and e.zone_id is not None
            and e.pivot_level is not None
            and e.adr_pips is not None
        )

    @staticmethod
    def _year_breakdown(
        events: Sequence[MarketEvent],
        zone_records: Sequence[ZoneObservationRecord],
    ) -> list[YearBreakdown]:
        touch_by_year: dict[int, int] = defaultdict(int)
        bounce_by_year: dict[int, int] = defaultdict(int)
        break_by_year: dict[int, int] = defaultdict(int)
        event_by_year: dict[int, int] = defaultdict(int)

        for event in events:
            event_by_year[event.trading_day.year] += 1

        for rec in zone_records:
            year = rec.trading_day.year
            touch_by_year[year] += 1
            if rec.outcome.value == ZoneOutcome.REJECTED.value:
                bounce_by_year[year] += 1
            elif rec.outcome.value == ZoneOutcome.BROKEN.value:
                break_by_year[year] += 1

        years = sorted(set(event_by_year) | set(touch_by_year))
        return [
            YearBreakdown(
                year=y,
                event_count=event_by_year[y],
                zone_touch_count=touch_by_year[y],
                bounce_count=bounce_by_year[y],
                breakout_count=break_by_year[y],
            )
            for y in years
        ]

    @staticmethod
    def _check_year_consistency(
        breakdown: list[YearBreakdown],
        cfg: ResearchQualityGateConfig,
        messages: list[str],
    ) -> bool:
        if not cfg.require_year_breakdown:
            return True
        if len(breakdown) < 2:
            messages.append("Year breakdown requires at least 2 calendar years of data")
            return False
        zero_touch_years = [y.year for y in breakdown if y.zone_touch_count == 0]
        if zero_touch_years:
            messages.append(
                f"Years with zero zone touches (check consistency): {zero_touch_years}"
            )
            return False
        return True

    @staticmethod
    def _broker_comparisons(
        research: ResearchExperiment,
        broker_event_counts: dict[str, int] | None,
        broker_bounce_rates: dict[str, Decimal] | None,
    ) -> list[BrokerComparison]:
        if not research.data_sources:
            return []
        out: list[BrokerComparison] = []
        for src in research.data_sources:
            count = (broker_event_counts or {}).get(src.broker_id, 0)
            rate = (broker_bounce_rates or {}).get(src.broker_id)
            out.append(
                BrokerComparison(
                    broker_id=src.broker_id,
                    data_version=src.data_version,
                    event_count=count,
                    bounce_rate_pct=rate,
                )
            )
        return out

    @staticmethod
    def _check_multi_broker(
        cfg: ResearchQualityGateConfig,
        comparisons: list[BrokerComparison],
        messages: list[str],
    ) -> bool:
        if not cfg.require_multi_broker:
            return True
        active = [c for c in comparisons if c.event_count > 0]
        if len(active) < cfg.min_brokers:
            messages.append(
                f"Multi-broker check: {len(active)}/{cfg.min_brokers} brokers with data"
            )
            return False
        return True
