"""Trade execution and order persistence ports (M3/M7+ implementations)."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import TradeDecision, TradeResult


class ITradeExecutor(Protocol):
    """Submit and manage orders. Alias: IOrderExecutor."""

    def submit(self, decision: TradeDecision) -> Result[str]:
        """Submit order; return broker ticket or internal order id."""
        ...

    def cancel(self, order_id: str) -> Result[None]:
        """Cancel a pending order."""
        ...

    def get_pending_ids(self) -> Result[Sequence[str]]:
        """List pending order identifiers."""
        ...


class IOrderRepository(Protocol):
    """Persist and query order history."""

    def save(self, decision: TradeDecision) -> Result[None]:
        """Persist a trade decision."""
        ...

    def find_by_id(self, order_id: str) -> Result[TradeDecision]:
        """Load decision by identifier."""
        ...

    def list_closed_trades(self, experiment_id: str) -> Result[Sequence[TradeResult]]:
        """Return closed trades for an experiment."""
        ...
