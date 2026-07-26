"""Configuration loading port (M0+ implementations)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

from lpr.core.result import Result


class IConfigurationProvider(Protocol):
    """Load and validate hierarchical configuration."""

    def load_yaml(self, path: Path) -> Result[dict[str, Any]]:
        """Load and parse YAML configuration file."""
        ...

    def validate_experiment(self, raw: dict[str, Any]) -> Result[dict[str, Any]]:
        """Validate experiment dict against schema."""
        ...
