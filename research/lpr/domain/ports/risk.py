"""Risk evaluation ports (M3+ implementations)."""

from __future__ import annotations

from typing import Protocol

from lpr.core.result import Result
from lpr.domain.value_objects import RiskProfile, TradeDecision, TradeSignal


class IRiskRule(Protocol):
    """Single composable risk rule."""

    def check(
        self,
        signal: TradeSignal,
        profile: RiskProfile,
    ) -> Result[None]:
        """Pass or reject with structured error."""
        ...


class IRiskPolicy(Protocol):
    """Composable risk policy over multiple rules."""

    def evaluate(
        self,
        signal: TradeSignal,
        profile: RiskProfile,
    ) -> Result[TradeDecision]:
        """Apply all rules and return approved or rejected decision."""
        ...


class IRiskManager(Protocol):
    """Session-level risk manager facade."""

    def approve(self, signal: TradeSignal) -> Result[TradeDecision]:
        """Run policy chain for one signal."""
        ...
