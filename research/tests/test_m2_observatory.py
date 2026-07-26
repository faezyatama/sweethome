"""M2 Market Observatory milestone tests."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from lpr.application.export_observation import ExportObservationData, ExportPaths
from lpr.application.run_observatory import RunObservatoryReplay
from lpr.domain.bars import DailyBar
from lpr.domain.engines.adr_engine import ADREngine
from lpr.domain.engines.pivot_engine import PivotEngine
from lpr.domain.event_types import MarketEventType
from lpr.infrastructure.event_exporter import CsvJsonEventExporter
from lpr.infrastructure.memory_event_repository import InMemoryEventRepository
from lpr.research.analyzers.bounce_rate_analyzer import BounceRateAnalyzer
from tests.fixtures.generate_sample_bars import write_sample_month_csv

REPO_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = REPO_ROOT.parent
EXPERIMENT = PROJECT_ROOT / "config" / "experiments" / "H001-baseline.yaml"
FIXTURE_CSV = REPO_ROOT / "tests" / "fixtures" / "sample_month_h1.csv"


@pytest.fixture(scope="module", autouse=True)
def sample_bars() -> Path:
    write_sample_month_csv(FIXTURE_CSV)
    return FIXTURE_CSV


class TestM2T1NoTradingCode:
    def test_observatory_engine_has_no_trade_ports(self) -> None:
        import lpr.domain.observatory.observatory_engine as mod

        source = Path(mod.__file__).read_text(encoding="utf-8")
        assert "OrderSend" not in source
        assert "ITradeExecutor" not in source


class TestM2T2PivotAdrEngines:
    def test_pivot_standard_formula(self) -> None:
        prior = DailyBar(
            session_date=date(2024, 1, 1),
            high=Decimal("1.0900"),
            low=Decimal("1.0800"),
            close=Decimal("1.0850"),
        )
        result = PivotEngine().compute(prior, "EURUSD")
        assert result.is_ok
        assert result.value is not None
        assert result.value.pivot == Decimal("1.0850")

    def test_adr_sma(self) -> None:
        history = [
            DailyBar(date(2024, 1, d), Decimal("1.01"), Decimal("1.00"), Decimal("1.005"))
            for d in range(1, 21)
        ]
        result = ADREngine().compute(history, 20, "sma", Decimal("0.0001"))
        assert result.is_ok


class TestM2T3ObservatoryReplay:
    def test_one_month_replay_produces_events(self, sample_bars: Path) -> None:
        repo = InMemoryEventRepository()
        use_case = RunObservatoryReplay(repo, analyzers=[BounceRateAnalyzer()])
        result = use_case.execute(sample_bars, EXPERIMENT, "OBS-TEST-001")
        assert result.is_ok, result.error
        assert result.value is not None
        assert result.value.event_count > 0

    def test_events_include_pivot_and_zones(self, sample_bars: Path) -> None:
        repo = InMemoryEventRepository()
        RunObservatoryReplay(repo).execute(sample_bars, EXPERIMENT, "OBS-TEST-002")
        events = repo.list_events().value
        assert events is not None
        types = {e.event_type for e in events}
        assert MarketEventType.PIVOT_CALCULATED in types
        assert MarketEventType.LIQUIDITY_ZONE_CREATED in types


class TestM2T4Determinism:
    def test_identical_replay_identical_event_count(self, sample_bars: Path) -> None:
        def run_once() -> int:
            repo = InMemoryEventRepository()
            RunObservatoryReplay(repo).execute(sample_bars, EXPERIMENT, "OBS-DET")
            events = repo.list_events().value
            return len(events or [])

        assert run_once() == run_once()


class TestM2T5Export:
    def test_csv_json_export(self, sample_bars: Path, tmp_path: Path) -> None:
        repo = InMemoryEventRepository()
        RunObservatoryReplay(repo).execute(sample_bars, EXPERIMENT, "OBS-EXP")
        exporter = ExportObservationData(repo, CsvJsonEventExporter())
        result = exporter.execute(
            ExportPaths(
                events_json=tmp_path / "events.json",
                events_csv=tmp_path / "events.csv",
                zone_records_csv=tmp_path / "zones.csv",
            )
        )
        assert result.is_ok
        assert (tmp_path / "events.json").is_file()
        assert (tmp_path / "events.csv").is_file()


class TestM2T6AnalyzerFramework:
    def test_bounce_rate_analyzer_runs(self, sample_bars: Path) -> None:
        repo = InMemoryEventRepository()
        outcome = RunObservatoryReplay(repo, analyzers=[BounceRateAnalyzer()]).execute(
            sample_bars, EXPERIMENT, "OBS-AN"
        )
        assert outcome.is_ok
        assert outcome.value is not None
        assert len(outcome.value.analyses) == 1
        assert outcome.value.analyses[0].question_id == "RQ-001"
