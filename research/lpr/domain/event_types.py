"""Market event types — Event Database (M2)."""

from enum import StrEnum


class MarketEventType(StrEnum):
    """Observation event classification — aligned with M2 event model."""

    PIVOT_CALCULATED = "pivot_calculated"
    ADR_CALCULATED = "adr_calculated"
    LIQUIDITY_ZONE_CREATED = "liquidity_zone_created"
    ZONE_TOUCHED = "zone_touched"
    ZONE_REJECTED = "zone_rejected"
    ZONE_BROKEN = "zone_broken"
    SESSION_CHANGED = "session_changed"
    SPREAD_UPDATED = "spread_updated"
    END_OF_DAY = "end_of_day"
    # Milestone tracking aliases
    BOUNCE_MILESTONE = "bounce_milestone"
    BREAKOUT_MILESTONE = "breakout_milestone"
    OBSERVATION_CLOSED = "observation_closed"


class ZoneId(StrEnum):
    """Standard pivot zone identifiers."""

    S1 = "S1"
    S2 = "S2"
    R1 = "R1"
    R2 = "R2"
    PIVOT = "PIVOT"


class ZoneOutcome(StrEnum):
    """Final zone observation outcome."""

    OPEN = "open"
    REJECTED = "rejected"
    BROKEN = "broken"


class ResearchStatus(StrEnum):
    """Observatory run status for visual debug."""

    IDLE = "idle"
    OBSERVING = "observing"
    SESSION_COMPLETE = "session_complete"
    RUN_COMPLETE = "run_complete"
