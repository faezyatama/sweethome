"""Market data access ports (M2+ implementations)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import MarketState, Price


class IMarketDataProvider(Protocol):
    """Live or historical quote stream."""

    def get_quote(self, symbol: str, at: datetime) -> Result[MarketState]:
        """Return bid/ask snapshot at timestamp."""
        ...


class IBarRepository(Protocol):
    """Bar history persistence."""

    def get_daily_bars(
        self,
        symbol: str,
        start: date,
        end: date,
    ) -> Result[Sequence[tuple[datetime, Price, Price, Price, Price]]]:
        """Return OHLC sequences (timestamp, open, high, low, close)."""
        ...
