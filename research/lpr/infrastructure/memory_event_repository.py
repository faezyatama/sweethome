"""In-memory event repository — M2 adapter."""

from __future__ import annotations

from datetime import date
from typing import Sequence

from lpr.core.result import Result
from lpr.domain.enums import TradeSession
from lpr.domain.event_types import MarketEventType, ZoneId
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord
from lpr.domain.ports.events import IEventRepository


class InMemoryEventRepository:
    """Append-only in-memory store; swappable for SQLite in M3."""

    def __init__(self) -> None:
        self._events: list[MarketEvent] = []
        self._zone_records: list[ZoneObservationRecord] = []

    def append(self, event: MarketEvent) -> Result[None]:
        self._events.append(event)
        return Result.ok(None)

    def append_many(self, events: Sequence[MarketEvent]) -> Result[int]:
        self._events.extend(events)
        return Result.ok(len(events))

    def list_events(self) -> Result[Sequence[MarketEvent]]:
        return Result.ok(tuple(self._events))

    def list_zone_records(self) -> Result[Sequence[ZoneObservationRecord]]:
        return Result.ok(tuple(self._zone_records))

    def add_zone_record(self, record: ZoneObservationRecord) -> Result[None]:
        self._zone_records.append(record)
        return Result.ok(None)

    def count_quality_events(self) -> Result[int]:
        quality = [
            e
            for e in self._events
            if e.event_type
            in (
                MarketEventType.ZONE_TOUCHED,
                MarketEventType.ZONE_REJECTED,
                MarketEventType.ZONE_BROKEN,
            )
            and e.zone_id is not None
            and e.pivot_level is not None
            and e.adr_pips is not None
        ]
        return Result.ok(len(quality))

    def query_touches(
        self,
        zone_id: ZoneId | None = None,
        session: TradeSession | None = None,
        min_adr_pips: float | None = None,
        max_spread_pips: float | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> Result[Sequence[MarketEvent]]:
        out: list[MarketEvent] = []
        for event in self._events:
            if event.event_type != MarketEventType.ZONE_TOUCHED:
                continue
            if zone_id is not None and event.zone_id != zone_id:
                continue
            if session is not None and event.session != session:
                continue
            if min_adr_pips is not None and event.adr_pips is not None:
                if float(event.adr_pips) < min_adr_pips:
                    continue
            if max_spread_pips is not None and event.spread_pips is not None:
                if float(event.spread_pips) > max_spread_pips:
                    continue
            if start is not None and event.trading_day < start:
                continue
            if end is not None and event.trading_day > end:
                continue
            out.append(event)
        return Result.ok(tuple(out))
