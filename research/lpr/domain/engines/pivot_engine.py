"""Standard daily pivot engine — pure computation (M1)."""

from __future__ import annotations

from decimal import Decimal

from lpr.core.result import DomainError, Result
from lpr.domain.bars import DailyBar, PivotLevels


class PivotEngine:
    """Compute floor pivot and S1/S2/R1/R2 from prior daily bar."""

    def compute(self, prior: DailyBar, symbol: str) -> Result[PivotLevels]:
        if prior.high < prior.low:
            return Result.err(DomainError("DOM_INVALID_BAR", "High < low in prior daily bar"))

        pivot = (prior.high + prior.low + prior.close) / Decimal(3)
        r1 = (Decimal(2) * pivot) - prior.low
        s1 = (Decimal(2) * pivot) - prior.high
        r2 = pivot + (prior.high - prior.low)
        s2 = pivot - (prior.high - prior.low)

        return Result.ok(
            PivotLevels(
                session_date=prior.session_date,
                symbol=symbol,
                pivot=pivot,
                r1=r1,
                r2=r2,
                s1=s1,
                s2=s2,
                prior_high=prior.high,
                prior_low=prior.low,
                prior_close=prior.close,
            )
        )
