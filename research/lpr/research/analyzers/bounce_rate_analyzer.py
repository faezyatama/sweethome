"""RQ-001 zone bounce hierarchy analyzer."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Sequence

from lpr.core.result import Result
from lpr.domain.event_types import ZoneId, ZoneOutcome
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord
from lpr.domain.ports.research import AnalysisResult, IResearchAnalyzer


class BounceRateAnalyzer:
    """Compute bounce vs breakout probability per pivot zone."""

    @property
    def analyzer_id(self) -> str:
        return "bounce-rate-v1"

    @property
    def question_id(self) -> str:
        return "RQ-001"

    def analyze(
        self,
        events: Sequence[MarketEvent],
        zone_records: Sequence[ZoneObservationRecord],
    ) -> Result[AnalysisResult]:
        stats: dict[str, dict[str, int | Decimal]] = defaultdict(
            lambda: {"touches": 0, "bounces": 0, "breaks": 0, "avg_bounce": Decimal(0)}
        )

        bounce_pips: dict[str, list[Decimal]] = defaultdict(list)
        for rec in zone_records:
            zone = rec.zone_id.value
            bucket = stats[zone]
            bucket["touches"] = int(bucket["touches"]) + 1
            if rec.outcome == ZoneOutcome.REJECTED:
                bucket["bounces"] = int(bucket["bounces"]) + 1
                bounce_pips[zone].append(rec.max_rejection_pips)
            elif rec.outcome == ZoneOutcome.BROKEN:
                bucket["breaks"] = int(bucket["breaks"]) + 1

        summary: dict[str, object] = {}
        for zone in (ZoneId.S1, ZoneId.S2, ZoneId.R1, ZoneId.R2):
            z = zone.value
            touches = int(stats[z]["touches"])
            bounces = int(stats[z]["bounces"])
            rate = (Decimal(bounces) / Decimal(touches) * 100) if touches else Decimal(0)
            avg = (
                sum(bounce_pips[z], start=Decimal(0)) / Decimal(len(bounce_pips[z]))
                if bounce_pips[z]
                else Decimal(0)
            )
            summary[z] = {
                "touch_count": touches,
                "bounce_count": bounces,
                "breakout_count": int(stats[z]["breaks"]),
                "bounce_rate_pct": float(rate),
                "avg_bounce_pips": float(avg),
            }

        narrative = "; ".join(
            f"{z}: {summary[z.value]['bounce_rate_pct']:.1f}% bounce"  # type: ignore[index]
            for z in (ZoneId.R1, ZoneId.R2, ZoneId.S1, ZoneId.S2)
            if summary.get(z.value, {}).get("touch_count", 0)  # type: ignore[union-attr]
        )

        return Result.ok(
            AnalysisResult(
                analyzer_id=self.analyzer_id,
                question_id=self.question_id,
                summary=summary,
                narrative=narrative or "No zone touches recorded",
            )
        )
