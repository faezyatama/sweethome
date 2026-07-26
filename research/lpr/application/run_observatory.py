"""Run historical observatory replay — no trading."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Sequence

from lpr.core.result import DomainError, Result
from lpr.domain.events.market_event import MarketEvent, ZoneObservationRecord
from lpr.domain.observatory.observatory_engine import ObservatoryConfig, ObservatoryEngine
from lpr.domain.ports.events import IEventRepository
from lpr.domain.ports.research import AnalysisResult, IResearchAnalyzer
from lpr.infrastructure.bar_csv_loader import aggregate_daily_bars, load_intraday_csv
from lpr.infrastructure.config_loader import load_experiment_config
from lpr.research.analyzers.registry import AnalyzerRegistry


@dataclass(frozen=True, slots=True)
class ObservatoryReplayResult:
    """Output of one replay run."""

    event_count: int
    zone_record_count: int
    quality_event_count: int
    analyses: Sequence[AnalysisResult]


class RunObservatoryReplay:
    """Replay intraday CSV through observatory engine and persist events."""

    def __init__(
        self,
        event_repo: IEventRepository,
        analyzers: Sequence[IResearchAnalyzer] | None = None,
    ) -> None:
        self._repo = event_repo
        self._registry = AnalyzerRegistry(analyzers or [])

    def execute(
        self,
        bars_csv: Path,
        experiment_yaml: Path,
        run_id: str,
        research_id: str | None = None,
    ) -> Result[ObservatoryReplayResult]:
        exp = load_experiment_config(experiment_yaml)
        if exp.is_err:
            return Result.err(exp.error)  # type: ignore[arg-type]
        assert exp.value is not None

        bars_result = load_intraday_csv(bars_csv)
        if bars_result.is_err:
            return Result.err(bars_result.error)  # type: ignore[arg-type]
        intraday = bars_result.value
        assert intraday is not None

        daily = aggregate_daily_bars(intraday)
        model = exp.value

        config = ObservatoryConfig(
            symbol=model.symbol,
            pip_size=Decimal("0.0001"),
            adr_lookback_days=model.adr.lookback_days,
            adr_method=model.adr.smoothing,
            zone_width_adr_fraction=model.liquidity.zone_width_adr_fraction,
            spread_pips=model.backtest.spread_pips,
            data_version=model.research.data_version,
            observatory_run_id=run_id,
            research_id=research_id,
        )

        engine = ObservatoryEngine(config)
        replay = engine.run_replay(daily, intraday)
        if replay.is_err:
            return Result.err(replay.error)  # type: ignore[arg-type]
        events = replay.value
        assert events is not None

        store = self._repo.append_many(events)
        if store.is_err:
            return Result.err(store.error)  # type: ignore[arg-type]

        for rec in engine.zone_records:
            add = self._repo.add_zone_record(rec)
            if add.is_err:
                return Result.err(add.error)  # type: ignore[arg-type]

        quality = self._repo.count_quality_events()
        if quality.is_err:
            return Result.err(quality.error)  # type: ignore[arg-type]

        analysis = self._registry.run_all(events, engine.zone_records)
        if analysis.is_err:
            return Result.err(analysis.error)  # type: ignore[arg-type]

        return Result.ok(
            ObservatoryReplayResult(
                event_count=len(events),
                zone_record_count=len(engine.zone_records),
                quality_event_count=quality.value or 0,
                analyses=analysis.value or [],
            )
        )
