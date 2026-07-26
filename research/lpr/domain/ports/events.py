"""Event storage and export ports — M2."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Protocol, Sequence

from lpr.core.result import Result
from lpr.domain.enums import TradeSession
from lpr.domain.event_types import ZoneId
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord


class IEventRepository(Protocol):
    """Append-only event store for Market Observatory."""

    def append(self, event: MarketEvent) -> Result[None]:
        """Persist one event."""
        ...

    def append_many(self, events: Sequence[MarketEvent]) -> Result[int]:
        """Persist batch; return count stored."""
        ...

    def list_events(self) -> Result[Sequence[MarketEvent]]:
        """Return all events in append order."""
        ...

    def list_zone_records(self) -> Result[Sequence[ZoneObservationRecord]]:
        """Return aggregated zone observation summaries."""
        ...

    def add_zone_record(self, record: ZoneObservationRecord) -> Result[None]:
        """Store closed zone observation."""
        ...

    def count_quality_events(self) -> Result[int]:
        """Return count of events meeting quality criteria (EFG-01)."""
        ...

    def query_touches(
        self,
        zone_id: ZoneId | None = None,
        session: TradeSession | None = None,
        min_adr_pips: float | None = None,
        max_spread_pips: float | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> Result[Sequence[MarketEvent]]:
        """Filter zone touch events."""
        ...


class IEventExporter(Protocol):
    """Export events and research records — CSV, JSON; storage-agnostic."""

    def export_events_json(self, events: Sequence[MarketEvent], path: Path) -> Result[int]:
        """Write raw events JSON array; return event count."""
        ...

    def export_events_csv(self, events: Sequence[MarketEvent], path: Path) -> Result[int]:
        """Write flat events CSV; return row count."""
        ...

    def export_zone_records_csv(
        self, records: Sequence[ZoneObservationRecord], path: Path
    ) -> Result[int]:
        """Write research summary CSV; return row count."""
        ...
