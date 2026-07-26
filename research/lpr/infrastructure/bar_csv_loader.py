"""Load OHLC CSV fixtures for observatory replay."""

from __future__ import annotations

import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from lpr.core.result import DomainError, Result
from lpr.domain.bars import Bar, DailyBar


def load_intraday_csv(path: Path) -> Result[list[Bar]]:
    try:
        bars: list[Bar] = []
        with path.open(encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                bars.append(
                    Bar(
                        timestamp=datetime.fromisoformat(row["timestamp"]),
                        open=Decimal(row["open"]),
                        high=Decimal(row["high"]),
                        low=Decimal(row["low"]),
                        close=Decimal(row["close"]),
                        volume=Decimal(row["volume"]) if row.get("volume") else None,
                    )
                )
        return Result.ok(bars)
    except (OSError, KeyError, ValueError) as exc:
        return Result.err(DomainError("DAT_LOAD_FAILED", str(exc)))


def aggregate_daily_bars(intraday: list[Bar]) -> list[DailyBar]:
    by_day: dict[str, list[Bar]] = {}
    for bar in intraday:
        key = bar.timestamp.date().isoformat()
        by_day.setdefault(key, []).append(bar)

    daily: list[DailyBar] = []
    for day_str in sorted(by_day.keys()):
        day_bars = by_day[day_str]
        daily.append(
            DailyBar(
                session_date=day_bars[0].timestamp.date(),
                high=max(b.high for b in day_bars),
                low=min(b.low for b in day_bars),
                close=day_bars[-1].close,
            )
        )
    return daily
