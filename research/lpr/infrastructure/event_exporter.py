"""CSV and JSON event exporters — M2."""

from __future__ import annotations

import csv
import json
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from typing import Sequence

from lpr.core.result import DomainError, Result
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord
from lpr.domain.ports.events import IEventExporter


def _serialize(value: object) -> object:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, StrEnum):
        return value.value
    if isinstance(value, dict):
        return {k: _serialize(v) for k, v in value.items()}
    return value


class CsvJsonEventExporter:
    """Export observation data to CSV and JSON files."""

    EVENT_CSV_FIELDS = [
        "event_id",
        "event_type",
        "timestamp",
        "symbol",
        "trading_day",
        "session",
        "zone_id",
        "pivot_level",
        "adr_pips",
        "spread_pips",
        "current_price",
        "distance_to_pivot_pips",
        "touch_number",
        "pip_delta",
        "parent_event_id",
        "observatory_run_id",
        "data_version",
        "research_id",
    ]

    def export_events_json(self, events: Sequence[MarketEvent], path: Path) -> Result[int]:
        try:
            payload = []
            for event in events:
                row = {
                    "event_id": event.event_id,
                    "event_type": event.event_type.value,
                    "timestamp": event.timestamp.isoformat(),
                    "symbol": event.symbol,
                    "trading_day": event.trading_day.isoformat(),
                    "session": event.session.value,
                    "zone_id": event.zone_id.value if event.zone_id else None,
                    "pivot_level": _serialize(event.pivot_level),
                    "adr_pips": _serialize(event.adr_pips),
                    "spread_pips": _serialize(event.spread_pips),
                    "current_price": _serialize(event.current_price),
                    "distance_to_pivot_pips": _serialize(event.distance_to_pivot_pips),
                    "touch_number": event.touch_number,
                    "pip_delta": _serialize(event.pip_delta),
                    "parent_event_id": event.parent_event_id,
                    "observatory_run_id": event.observatory_run_id,
                    "data_version": event.data_version,
                    "research_id": event.research_id,
                    "extra": event.extra,
                }
                payload.append(row)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            return Result.ok(len(payload))
        except OSError as exc:
            return Result.err(DomainError("EXP_WRITE_FAILED", str(exc)))

    def export_events_csv(self, events: Sequence[MarketEvent], path: Path) -> Result[int]:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=self.EVENT_CSV_FIELDS)
                writer.writeheader()
                for event in events:
                    writer.writerow(
                        {
                            "event_id": event.event_id,
                            "event_type": event.event_type.value,
                            "timestamp": event.timestamp.isoformat(),
                            "symbol": event.symbol,
                            "trading_day": event.trading_day.isoformat(),
                            "session": event.session.value,
                            "zone_id": event.zone_id.value if event.zone_id else "",
                            "pivot_level": str(event.pivot_level or ""),
                            "adr_pips": str(event.adr_pips or ""),
                            "spread_pips": str(event.spread_pips or ""),
                            "current_price": str(event.current_price or ""),
                            "distance_to_pivot_pips": str(event.distance_to_pivot_pips or ""),
                            "touch_number": event.touch_number or "",
                            "pip_delta": str(event.pip_delta or ""),
                            "parent_event_id": event.parent_event_id or "",
                            "observatory_run_id": event.observatory_run_id,
                            "data_version": event.data_version,
                            "research_id": event.research_id or "",
                        }
                    )
            return Result.ok(len(events))
        except OSError as exc:
            return Result.err(DomainError("EXP_WRITE_FAILED", str(exc)))

    def export_zone_records_csv(
        self, records: Sequence[ZoneObservationRecord], path: Path
    ) -> Result[int]:
        if not records:
            return Result.ok(0)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            rows = [rec.to_csv_row() for rec in records]
            fieldnames = list(rows[0].keys())
            with path.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            return Result.ok(len(rows))
        except OSError as exc:
            return Result.err(DomainError("EXP_WRITE_FAILED", str(exc)))
