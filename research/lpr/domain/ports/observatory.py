"""Market Observatory port — live/historical observation without trading (M2+)."""

from __future__ import annotations

from typing import Protocol

from lpr.core.result import Result
from lpr.domain.ports.events import IEventRepository


class IMarketObserver(Protocol):
    """
    Observe market relative to pivot zones — record events, never trade.

    Implemented by MQL5 Observatory EA and Python historical replay.
    """

    @property
    def observer_id(self) -> str:
        """Stable observer deployment identifier."""
        ...

    def start_session(self) -> Result[None]:
        """Begin observation for current session."""
        ...

    def on_tick(self) -> Result[None]:
        """Process one tick — may append events to repository."""
        ...

    def stop_session(self) -> Result[None]:
        """End observation; flush events."""
        ...

    def event_repository(self) -> IEventRepository:
        """Return bound event store."""
        ...
