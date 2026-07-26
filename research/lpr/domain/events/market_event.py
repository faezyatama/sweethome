"""Market event and zone observation records — M2."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from uuid import uuid4

from lpr.domain.enums import TradeSession
from lpr.domain.event_types import MarketEventType, ZoneId, ZoneOutcome


def new_event_id() -> str:
    return str(uuid4())


@dataclass(frozen=True, slots=True)
class MarketEvent:
    """Canonical append-only market observation event."""

    event_id: str
    event_type: MarketEventType
    timestamp: datetime
    symbol: str
    trading_day: date
    session: TradeSession
    observatory_run_id: str
    data_version: str
    research_id: str | None = None
    zone_id: ZoneId | None = None
    pivot_level: Decimal | None = None
    adr_pips: Decimal | None = None
    spread_pips: Decimal | None = None
    current_price: Decimal | None = None
    distance_to_pivot_pips: Decimal | None = None
    touch_number: int | None = None
    pip_delta: Decimal | None = None
    volume: Decimal | None = None
    parent_event_id: str | None = None
    extra: dict[str, str] = field(default_factory=dict)


@dataclass
class ZoneObservationRecord:
    """
    Aggregated zone tracking for one touch sequence.

    Mutable during observation; frozen snapshot exported at close.
    """

    zone_id: ZoneId
    symbol: str
    trading_day: date
    pivot_level: Decimal
    adr_pips: Decimal
    observatory_run_id: str
    data_version: str
    research_id: str | None = None
    touch_number: int = 0
    first_touch_time: datetime | None = None
    second_touch_time: datetime | None = None
    last_touch_time: datetime | None = None
    spread_at_first_touch_pips: Decimal | None = None
    session_at_first_touch: TradeSession | None = None
    max_rejection_pips: Decimal = Decimal(0)
    max_breakout_pips: Decimal = Decimal(0)
    max_favorable_excursion_pips: Decimal = Decimal(0)
    max_adverse_excursion_pips: Decimal = Decimal(0)
    time_to_rejection_seconds: int | None = None
    time_to_breakout_seconds: int | None = None
    zone_lifetime_seconds: int | None = None
    outcome: ZoneOutcome = ZoneOutcome.OPEN
    touch_event_id: str | None = None
    zone_created_time: datetime | None = None
    observation_closed_time: datetime | None = None

    def to_csv_row(self) -> dict[str, str]:
        """Export summary row for research CSV."""
        return {
            "Date": self.trading_day.isoformat(),
            "Symbol": self.symbol,
            "Zone": self.zone_id.value,
            "Pivot": str(self.pivot_level),
            "ADR_Pips": str(self.adr_pips),
            "Touch_Number": str(self.touch_number),
            "First_Touch": self.first_touch_time.isoformat() if self.first_touch_time else "",
            "Second_Touch": self.second_touch_time.isoformat() if self.second_touch_time else "",
            "Spread_Pips": str(self.spread_at_first_touch_pips or ""),
            "Session": self.session_at_first_touch.value if self.session_at_first_touch else "",
            "Max_Rejection_Pips": str(self.max_rejection_pips),
            "Max_Breakout_Pips": str(self.max_breakout_pips),
            "MFE_Pips": str(self.max_favorable_excursion_pips),
            "MAE_Pips": str(self.max_adverse_excursion_pips),
            "Time_To_Rejection_Sec": str(self.time_to_rejection_seconds or ""),
            "Time_To_Breakout_Sec": str(self.time_to_breakout_seconds or ""),
            "Zone_Lifetime_Sec": str(self.zone_lifetime_seconds or ""),
            "Outcome": self.outcome.value,
            "Research_ID": self.research_id or "",
        }
