"""Experiment registry port (M4+ implementations)."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import ExperimentResult


class IExperimentRepository(Protocol):
    """Persist and query experiment lineage."""

    def save(self, result: ExperimentResult) -> Result[None]:
        """Store experiment summary."""
        ...

    def find_by_id(self, experiment_id: str) -> Result[ExperimentResult]:
        """Load experiment by id."""
        ...

    def list_by_hypothesis(self, hypothesis_id: str) -> Result[Sequence[ExperimentResult]]:
        """List experiments for a hypothesis."""
        ...

    def get_promoted(self, hypothesis_id: str) -> Result[ExperimentResult | None]:
        """Return promoted config for hypothesis, if any."""
        ...
