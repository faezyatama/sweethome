"""Session and manifest ports (M1/M7+ implementations)."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any, Protocol

from lpr.core.result import Result
from lpr.domain.value_objects import SessionInfo


class ISessionProvider(Protocol):
    """Resolve session boundaries and timezone rules."""

    def get_session(self, symbol: str, on: date) -> Result[SessionInfo]:
        """Return session metadata for symbol and date."""
        ...


class IManifestReader(Protocol):
    """Read promoted session manifest (M7+)."""

    def read(self, path: Path) -> Result[dict[str, Any]]:
        """Load manifest from path."""
        ...


class IManifestWriter(Protocol):
    """Write session manifest (M7+)."""

    def write(self, manifest: dict[str, Any], path: Path) -> Result[None]:
        """Persist manifest to path."""
        ...
