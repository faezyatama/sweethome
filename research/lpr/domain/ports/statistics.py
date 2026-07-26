"""Statistics collection port (M4+ implementations)."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import ExperimentResult, TradeResult


class IStatisticsCollector(Protocol):
    """Aggregate trade lists into experiment metrics."""

    def compute_metrics(
        self,
        trades: Sequence[TradeResult],
        experiment_id: str,
        hypothesis_id: str,
    ) -> Result[ExperimentResult]:
        """Compute summary metrics from closed trades."""
        ...
