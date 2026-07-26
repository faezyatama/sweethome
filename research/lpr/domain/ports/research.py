"""Research analyzer port — pluggable M3 questions (framework M2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    """Output of one research analyzer."""

    analyzer_id: str
    question_id: str
    summary: dict[str, object]
    narrative: str = ""
    research_id: str | None = None
    conclusions_allowed: bool = True
    quality_gate_verdict: str | None = None


class IResearchAnalyzer(Protocol):
    """Independent analyzer — add new RQ without modifying existing analyzers."""

    @property
    def analyzer_id(self) -> str:
        """Stable analyzer identifier."""
        ...

    @property
    def question_id(self) -> str:
        """Research question ID (e.g. RQ-001)."""
        ...

    def analyze(
        self,
        events: Sequence[MarketEvent],
        zone_records: Sequence[ZoneObservationRecord],
    ) -> Result[AnalysisResult]:
        """Run analysis on observation data."""
        ...
