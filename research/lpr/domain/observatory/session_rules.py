"""Session classification — pure rules (M2)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

from lpr.domain.enums import TradeSession

# UTC hour boundaries (simplified V1 — ADR-002 will refine)
_SESSION_RULES: tuple[tuple[int, int, TradeSession], ...] = (
    (0, 7, TradeSession.ASIA),
    (7, 12, TradeSession.LONDON),
    (12, 17, TradeSession.NEW_YORK),
    (17, 21, TradeSession.OVERLAP),
    (21, 24, TradeSession.OFF_HOURS),
)


def classify_session(timestamp: datetime, timezone: str = "UTC") -> TradeSession:
    """Map timestamp to trading session bucket."""
    if timestamp.tzinfo is None:
        ts = timestamp.replace(tzinfo=ZoneInfo(timezone))
    else:
        ts = timestamp.astimezone(ZoneInfo(timezone))
    hour = ts.hour
    for start, end, session in _SESSION_RULES:
        if start <= hour < end:
            return session
    return TradeSession.OFF_HOURS
