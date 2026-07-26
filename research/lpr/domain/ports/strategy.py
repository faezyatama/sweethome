"""Strategy and signal generation ports (M3+ implementations)."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import DailySnapshot, MarketState, StrategyContext, TradeDecision, TradeSignal


class ISignalGenerator(Protocol):
    """Generate raw trade signals from market context."""

    def generate(self, context: StrategyContext) -> Result[Sequence[TradeSignal]]:
        """Evaluate context and return zero or more signals."""
        ...


class IStrategy(Protocol):
    """
    Full strategy lifecycle — session hooks and intent emission (M3+).

    Each strategy is an isolated plugin identified by stable strategy_id.
    New strategies implement this port; existing strategies are never modified.
    """

    @property
    def strategy_id(self) -> str:
        """Stable plugin ID (e.g. 'daily-pivot-reversal-v1')."""
        ...

    @property
    def hypothesis_id(self) -> str:
        """Hypothesis this strategy validates (e.g. 'H001')."""
        ...

    def on_session_open(self, snapshot: DailySnapshot) -> Result[None]:
        """Called at session boundary."""
        ...

    def on_bar(self, market_state: MarketState) -> Result[None]:
        """Called on each new bar."""
        ...

    def get_decisions(self) -> Result[Sequence[TradeDecision]]:
        """Return pending trade decisions."""
        ...
