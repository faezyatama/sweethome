"""Time source port — implementations: SystemClock, SimulatedClock (M3+)."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol


class IClock(Protocol):
    """Provides current time without domain calling framework APIs directly."""

    def now(self) -> datetime:
        """Return current timestamp in the configured timezone."""
        ...
