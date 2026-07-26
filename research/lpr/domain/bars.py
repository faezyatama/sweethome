"""Bar and daily context types — pure data (M1/M2)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Bar:
    """Single OHLC bar."""

    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None = None


@dataclass(frozen=True, slots=True)
class DailyBar:
    """Daily OHLC for pivot and ADR computation."""

    session_date: date
    high: Decimal
    low: Decimal
    close: Decimal


@dataclass(frozen=True, slots=True)
class PivotLevels:
    """Standard daily pivot floor levels."""

    session_date: date
    symbol: str
    pivot: Decimal
    r1: Decimal
    r2: Decimal
    s1: Decimal
    s2: Decimal
    prior_high: Decimal
    prior_low: Decimal
    prior_close: Decimal
