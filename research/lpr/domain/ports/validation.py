"""Validation gate port (M6+ implementations)."""

from __future__ import annotations

from typing import Protocol

from lpr.core.result import Result
from lpr.domain.value_objects import ExperimentResult, ValidationResult


class IValidationGate(Protocol):
    """Single statistical or rule-based promotion gate."""

    @property
    def gate_id(self) -> str:
        """Stable gate identifier."""
        ...

    def evaluate(self, result: ExperimentResult) -> Result[ValidationResult]:
        """Evaluate experiment against gate criteria."""
        ...
