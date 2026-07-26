"""Plugin registry ports — resolve implementations without modifying host modules."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.ports.optimization import IOptimizer
from lpr.domain.ports.platform import IBrokerAdapter
from lpr.domain.ports.strategy import IStrategy
from lpr.domain.ports.validation import IValidationGate
from lpr.domain.value_objects import BrokerIdentity, StrategyMetadata


class IStrategyRegistry(Protocol):
    """
    Resolve strategy plugins by stable ID.

    Adding strategy #101 = register in composition root only.
    RunBacktest / RunOptimization never change.
    """

    def resolve(self, strategy_id: str) -> Result[IStrategy]:
        """Instantiate or return strategy for the given ID."""
        ...

    def list_metadata(self) -> Result[Sequence[StrategyMetadata]]:
        """Return metadata for all registered strategies."""
        ...


class IBrokerRegistry(Protocol):
    """
    Resolve broker adapters for multi-broker and multi-platform deployments.

    Each broker (MT5 demo, MT5 live, IB, cTrader) registers independently.
    """

    def resolve(self, broker_id: str) -> Result[IBrokerAdapter]:
        """Return broker adapter for the given broker ID."""
        ...

    def list_brokers(self) -> Result[Sequence[BrokerIdentity]]:
        """Return identities of all registered brokers."""
        ...


class IOptimizerRegistry(Protocol):
    """Resolve optimizer plugins (grid, random, bayesian) without editing use cases."""

    def resolve(self, method: str) -> Result[IOptimizer]:
        """Return optimizer for method name."""
        ...


class IValidationGateRegistry(Protocol):
    """Compose validation pipelines from registered gates."""

    def resolve_pipeline(self, profile: str) -> Result[Sequence[IValidationGate]]:
        """Return ordered gates for a validation profile."""
        ...
