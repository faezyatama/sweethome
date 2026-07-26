"""Backtest simulation ports (M3+ implementations)."""

from __future__ import annotations

from typing import Protocol

from lpr.core.result import Result
from lpr.domain.value_objects import MarketState, TradeDecision, TradeResult


class IBacktestSink(Protocol):
    """Receives bars and simulated order events during backtest."""

    def on_bar(self, state: MarketState) -> Result[None]:
        """Process one bar."""
        ...

    def submit_limit(self, decision: TradeDecision) -> Result[str]:
        """Register a limit order in simulation."""
        ...

    def cancel_all(self) -> Result[None]:
        """Cancel all pending simulated orders."""
        ...


class IFillModel(Protocol):
    """Determines whether a limit order fills on a bar."""

    def should_fill(self, decision: TradeDecision, state: MarketState) -> Result[bool]:
        """Return fill eligibility without look-ahead."""
        ...


class IFrictionModel(Protocol):
    """Apply spread/slippage to simulated fills."""

    def apply(self, trade: TradeResult, spread_pips: float) -> Result[TradeResult]:
        """Return trade with friction costs applied."""
        ...
