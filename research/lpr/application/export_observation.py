"""Export observation data to CSV/JSON."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from lpr.core.result import Result
from lpr.domain.ports.events import IEventExporter, IEventRepository


@dataclass(frozen=True, slots=True)
class ExportPaths:
    events_json: Path
    events_csv: Path
    zone_records_csv: Path


class ExportObservationData:
    """Export repository contents via IEventExporter."""

    def __init__(self, repo: IEventRepository, exporter: IEventExporter) -> None:
        self._repo = repo
        self._exporter = exporter

    def execute(self, paths: ExportPaths) -> Result[dict[str, int]]:
        events = self._repo.list_events()
        if events.is_err:
            return Result.err(events.error)  # type: ignore[arg-type]
        records = self._repo.list_zone_records()
        if records.is_err:
            return Result.err(records.error)  # type: ignore[arg-type]

        assert events.value is not None and records.value is not None

        j = self._exporter.export_events_json(events.value, paths.events_json)
        if j.is_err:
            return Result.err(j.error)  # type: ignore[arg-type]
        c = self._exporter.export_events_csv(events.value, paths.events_csv)
        if c.is_err:
            return Result.err(c.error)  # type: ignore[arg-type]
        z = self._exporter.export_zone_records_csv(records.value, paths.zone_records_csv)
        if z.is_err:
            return Result.err(z.error)  # type: ignore[arg-type]

        return Result.ok(
            {
                "events_json": j.value or 0,
                "events_csv": c.value or 0,
                "zone_records_csv": z.value or 0,
            }
        )
