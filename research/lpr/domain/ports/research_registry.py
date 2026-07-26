"""Research registry port — RID lineage persistence."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.research.research_experiment import ResearchExperiment


class IResearchRegistry(Protocol):
    """Persist and query Research ID (RID) experiments."""

    def save(self, experiment: ResearchExperiment) -> Result[None]:
        """Create or update one RID record."""
        ...

    def find_by_id(self, research_id: str) -> Result[ResearchExperiment]:
        """Load one RID by identifier."""
        ...

    def list_all(self) -> Result[Sequence[ResearchExperiment]]:
        """Return all registered experiments."""
        ...

    def update_run_result(
        self,
        research_id: str,
        *,
        sample_count: int,
        primary_result: str | None,
        status: str,
    ) -> Result[None]:
        """Update metrics after a replay run."""
        ...
