"""Pivot, ADR, and liquidity zone calculator ports (M1+ implementations)."""

from __future__ import annotations

from typing import Protocol

from lpr.core.result import Result
from lpr.domain.value_objects import ADRValue, LiquidityZone, PivotLevel, Price


class IPivotProvider(Protocol):
    """Compute daily pivot from prior session H/L/C. Alias: IPivotCalculator."""

    def compute(
        self,
        prior_high: Price,
        prior_low: Price,
        prior_close: Price,
    ) -> Result[PivotLevel]:
        """Return pivot level for the upcoming session."""
        ...


class IADRProvider(Protocol):
    """Compute adaptive ADR. Alias: IADRCalculator."""

    def compute(self, symbol: str, lookback_days: int, method: str) -> Result[ADRValue]:
        """Return ADR for the given symbol and configuration."""
        ...


class ILiquidityZoneCalculator(Protocol):
    """Derive liquidity zones from pivot and ADR."""

    def compute(
        self,
        pivot: PivotLevel,
        adr: ADRValue,
        zone_offset_adr_fraction: float,
        zone_width_adr_fraction: float,
    ) -> Result[tuple[LiquidityZone, LiquidityZone]]:
        """Return upper and lower liquidity zones."""
        ...
