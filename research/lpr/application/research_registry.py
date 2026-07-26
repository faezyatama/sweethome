"""Evaluate Research Quality Gate for one RID."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from lpr.core.result import Result
from lpr.domain.ports.events import IEventRepository
from lpr.domain.ports.research_registry import IResearchRegistry
from lpr.domain.research.quality_gate import ResearchQualityGate
from lpr.domain.research.research_experiment import ResearchQualityGateResult


@dataclass(frozen=True, slots=True)
class QualityGateEvaluation:
    """Gate result with research metadata."""

    research_id: str
    objective: str
    gate: ResearchQualityGateResult


class EvaluateResearchQuality:
    """Re-evaluate quality gate from stored events."""

    def __init__(
        self,
        registry: IResearchRegistry,
        event_repo: IEventRepository,
        quality_gate: ResearchQualityGate | None = None,
    ) -> None:
        self._registry = registry
        self._repo = event_repo
        self._gate = quality_gate or ResearchQualityGate()

    def execute(self, research_id: str) -> Result[QualityGateEvaluation]:
        found = self._registry.find_by_id(research_id)
        if found.is_err:
            return Result.err(found.error)  # type: ignore[arg-type]
        assert found.value is not None

        events = self._repo.list_events().value or ()
        zone_records = self._repo.list_zone_records().value or ()
        gate = self._gate.evaluate(found.value, events, zone_records)
        return Result.ok(
            QualityGateEvaluation(
                research_id=research_id,
                objective=found.value.objective,
                gate=gate,
            )
        )


class ListResearchExperiments:
    """Return registry table for CLI display."""

    def __init__(self, registry: IResearchRegistry) -> None:
        self._registry = registry

    def execute(self) -> Result[tuple]:
        return self._registry.list_all()
