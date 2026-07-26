"""Logging port — implementations: JsonLogger, NullLogger (M0+)."""

from __future__ import annotations

from typing import Any, Protocol


class ILogger(Protocol):
    """Structured logging sink."""

    def log(self, level: str, message: str, **fields: Any) -> None:
        """Emit one structured log entry."""
        ...
