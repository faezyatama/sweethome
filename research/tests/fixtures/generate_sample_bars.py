"""Generate synthetic intraday bars for observatory tests."""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path


def write_sample_month_csv(path: Path, base: Decimal = Decimal("1.08500")) -> None:
    """~22 trading days, 24 H1 bars/day — includes engineered S1 touch."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["timestamp,open,high,low,close,volume\n"]
    start = datetime(2023, 12, 1, 0, 0, 0)
    price = base

    day = 0
    total_days = 45  # ~20 day ADR warmup + 22 observation days
    while day < total_days:
        for hour in range(24):
            ts = start + timedelta(days=day, hours=hour)
            drift = Decimal("0.00010") if hour % 2 == 0 else Decimal("-0.00008")
            # Day 10 hour 10: push low to touch S1 band (~below pivot)
            if day == 10 and hour == 10:
                open_p = price
                low_p = base - Decimal("0.00120")
                high_p = price + Decimal("0.00030")
                close_p = base - Decimal("0.00040")
            else:
                open_p = price
                close_p = price + drift
                high_p = max(open_p, close_p) + Decimal("0.00015")
                low_p = min(open_p, close_p) - Decimal("0.00015")

            lines.append(
                f"{ts.isoformat()},{open_p},{high_p},{low_p},{close_p},1000\n"
            )
            price = close_p
        day += 1

    path.write_text("".join(lines), encoding="utf-8")
