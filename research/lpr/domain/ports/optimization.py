"""Optimization ports (M5+ implementations)."""

from __future__ import annotations

from typing import Any, Protocol

from lpr.core.result import Result


class IOptimizer(Protocol):
    """Parameter search engine."""

    def search(
        self,
        parameter_space: dict[str, Any],
        objective: str,
        max_evaluations: int,
    ) -> Result[dict[str, Any]]:
        """Run optimization and return best candidate metadata."""
        ...


class IOptimizationProvider(Protocol):
    """Factory/registry for optimizer implementations."""

    def get_optimizer(self, method: str) -> Result[IOptimizer]:
        """Resolve optimizer by method name."""
        ...
