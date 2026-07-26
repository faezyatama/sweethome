"""Adaptive ADR engine — pure computation (M1)."""

from __future__ import annotations

from decimal import Decimal
from typing import Sequence

from lpr.core.result import DomainError, Result
from lpr.domain.bars import DailyBar


class ADREngine:
    """Compute ADR from daily bar history."""

    def compute(
        self,
        history: Sequence[DailyBar],
        lookback_days: int,
        method: str,
        pip_size: Decimal,
    ) -> Result[Decimal]:
        if lookback_days < 1:
            return Result.err(DomainError("DOM_INVALID_CONFIG", "lookback_days must be >= 1"))
        if len(history) < lookback_days:
            return Result.err(
                DomainError(
                    "DOM_INSUFFICIENT_HISTORY",
                    f"Need {lookback_days} daily bars, got {len(history)}",
                )
            )
        if pip_size <= 0:
            return Result.err(DomainError("DOM_INVALID_CONFIG", "pip_size must be > 0"))

        window = history[-lookback_days:]
        ranges = [bar.high - bar.low for bar in window]

        if method == "sma":
            adr_price = sum(ranges, start=Decimal(0)) / Decimal(len(ranges))
        elif method == "ema":
            alpha = Decimal(2) / Decimal(lookback_days + 1)
            adr_price = ranges[0]
            for r in ranges[1:]:
                adr_price = (r * alpha) + (adr_price * (Decimal(1) - alpha))
        elif method == "median":
            sorted_ranges = sorted(ranges)
            mid = len(sorted_ranges) // 2
            if len(sorted_ranges) % 2 == 0:
                adr_price = (sorted_ranges[mid - 1] + sorted_ranges[mid]) / Decimal(2)
            else:
                adr_price = sorted_ranges[mid]
        else:
            return Result.err(DomainError("DOM_INVALID_CONFIG", f"Unknown ADR method: {method}"))

        adr_pips = adr_price / pip_size
        return Result.ok(adr_pips)
