"""Multi-symbol and portfolio ports (V2+ implementations)."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import MarketState, RiskProfile


class IPortfolioProvider(Protocol):
    """
    Coordinate multiple symbols under one experiment or live session.

    Domain strategies remain single-symbol; portfolio orchestration lives
    in Application layer use cases that inject this port.
    """

    def active_symbols(self) -> Result[Sequence[str]]:
        """Return symbols currently in scope."""
        ...

    def market_state_for(self, symbol: str) -> Result[MarketState]:
        """Return latest market state for one symbol."""
        ...

    def portfolio_risk_profile(self) -> Result[RiskProfile]:
        """Return portfolio-level risk limits."""
        ...
