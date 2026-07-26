"""AI and pre-strategy filter ports — intelligence stays outside Domain (V2+)."""

from __future__ import annotations

from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.value_objects import FeatureVector, StrategyContext, TradeSignal


class IFeatureProvider(Protocol):
    """
    Supply feature vectors to strategies or filters.

    Implementations may use ML, indicators, or external APIs.
    Domain and strategies consume FeatureVector data only — never model objects.
    """

    @property
    def provider_id(self) -> str:
        """Stable provider identifier (e.g. 'regime-v1', 'indicator-pack-a')."""
        ...

    def extract(self, context: StrategyContext) -> Result[FeatureVector]:
        """Extract features from strategy context."""
        ...


class IFilter(Protocol):
    """
    Pre-strategy or post-signal filter in a composable chain.

    AI scoring, regime gates, and session filters implement this port.
    """

    @property
    def filter_id(self) -> str:
        """Stable filter identifier."""
        ...

    def apply(self, signals: Sequence[TradeSignal]) -> Result[Sequence[TradeSignal]]:
        """Return filtered signal sequence."""
        ...
