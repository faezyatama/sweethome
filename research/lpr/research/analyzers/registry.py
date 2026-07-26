"""Analyzer registry — add RQ analyzers without modifying hosts."""

from __future__ import annotations

from typing import Sequence

from lpr.core.result import Result
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord
from lpr.domain.ports.research import AnalysisResult, IResearchAnalyzer


class AnalyzerRegistry:
    """Composable registry for independent research analyzers."""

    def __init__(self, analyzers: Sequence[IResearchAnalyzer] | None = None) -> None:
        self._analyzers: list[IResearchAnalyzer] = list(analyzers or [])

    def register(self, analyzer: IResearchAnalyzer) -> None:
        self._analyzers.append(analyzer)

    def run_all(
        self,
        events: Sequence[MarketEvent],
        zone_records: Sequence[ZoneObservationRecord],
    ) -> Result[list[AnalysisResult]]:
        results: list[AnalysisResult] = []
        for analyzer in self._analyzers:
            outcome = analyzer.analyze(events, zone_records)
            if outcome.is_err:
                return Result.err(outcome.error)  # type: ignore[arg-type]
            assert outcome.value is not None
            results.append(outcome.value)
        return Result.ok(results)
