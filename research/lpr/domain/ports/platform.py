"""Platform and broker adapter ports — execution technology is replaceable (M7+)."""

from __future__ import annotations

from typing import Protocol

from lpr.core.result import Result
from lpr.domain.value_objects import BrokerIdentity, TradeDecision


class IBrokerAdapter(Protocol):
    """
    Broker-specific order translation (MT5, IB, cTrader, FIX).

    One adapter per broker connection. Multiple adapters coexist via IBrokerRegistry.
    """

    @property
    def identity(self) -> BrokerIdentity:
        """Broker and platform identity for this adapter."""
        ...

    def place_limit(self, decision: TradeDecision) -> Result[str]:
        """Place limit order via broker API."""
        ...

    def cancel_order(self, ticket: str) -> Result[None]:
        """Cancel order by ticket."""
        ...


class IPlatformAdapter(Protocol):
    """
    Runtime platform lifecycle — MT5 terminal, Nautilus node, FIX session.

    Distinct from IBrokerAdapter: platform connects infrastructure;
    broker adapter translates orders.
    """

    @property
    def platform_id(self) -> str:
        """Stable platform identifier (e.g. 'mt5', 'nautilus', 'fix-acme')."""
        ...

    def connect(self) -> Result[None]:
        """Establish platform connection."""
        ...

    def disconnect(self) -> Result[None]:
        """Release platform resources."""
        ...

    def is_connected(self) -> bool:
        """Return connection status."""
        ...


class IExecutionAdapter(Protocol):
    """
    Unified execution port for backtest sim, MT5, or future platforms.

    Use cases depend on IExecutionAdapter — not on MT5 or SimAdapter directly.
    """

    @property
    def platform_id(self) -> str:
        """Execution backend identifier."""
        ...

    def execute(self, decision: TradeDecision) -> Result[str]:
        """Execute one trade decision; return order/ticket id."""
        ...
