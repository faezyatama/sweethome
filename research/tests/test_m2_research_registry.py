"""Research ID registry and quality gate tests."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from lpr.application.research_registry import EvaluateResearchQuality, ListResearchExperiments
from lpr.application.run_observatory import RunObservatoryReplay
from lpr.application.run_research import RunResearchExperiment
from lpr.domain.enums import QualityGateVerdict, ResearchExperimentStatus
from lpr.domain.research.quality_gate import ResearchQualityGate
from lpr.domain.research.research_experiment import (
    DataSourceRef,
    ResearchExperiment,
    ResearchQualityGateConfig,
)
from lpr.infrastructure.memory_event_repository import InMemoryEventRepository
from lpr.infrastructure.research_config_loader import load_research_experiment_config
from lpr.infrastructure.yaml_research_registry import YamlResearchRegistry
from lpr.research.analyzers.bounce_rate_analyzer import BounceRateAnalyzer
from tests.fixtures.generate_sample_bars import write_sample_month_csv

REPO_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = REPO_ROOT.parent
REGISTRY_ROOT = PROJECT_ROOT / "config" / "research"
FIXTURE_CSV = REPO_ROOT / "tests" / "fixtures" / "sample_month_h1.csv"


@pytest.fixture(scope="module", autouse=True)
def sample_bars() -> Path:
    write_sample_month_csv(FIXTURE_CSV)
    return FIXTURE_CSV


class TestRIDConfig:
    def test_rid_001_yaml_validates(self) -> None:
        path = REGISTRY_ROOT / "experiments" / "RID-001.yaml"
        result = load_research_experiment_config(path)
        assert result.is_ok, result.error
        assert result.value is not None
        assert result.value.research_id == "RID-001"
        assert result.value.quality_gate.min_events == 1000


class TestExperimentRegistry:
    def test_list_all_experiments(self) -> None:
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        result = ListResearchExperiments(registry).execute()
        assert result.is_ok
        exps = result.value or ()
        rids = {e.research_id for e in exps}
        assert "RID-001" in rids
        assert "RID-002" in rids
        assert "RID-003" in rids

    def test_find_rid_002_has_result(self) -> None:
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        found = registry.find_by_id("RID-002")
        assert found.is_ok
        assert found.value is not None
        assert found.value.primary_result == "82%"
        assert found.value.sample_count == 8120


class TestResearchQualityGate:
    def _make_research(self, min_events: int = 1000) -> ResearchExperiment:
        return ResearchExperiment(
            research_id="RID-TEST",
            objective="Test",
            hypothesis="Test",
            symbol="EURUSD",
            period_start=date(2020, 1, 1),
            period_end=date(2024, 12, 31),
            engine_version="research-engine-v1",
            status=ResearchExperimentStatus.RUNNING,
            experiment_config_path="experiments/H001-baseline.yaml",
            quality_gate=ResearchQualityGateConfig(min_events=min_events),
        )

    def test_blocks_conclusions_under_1000_events(self, sample_bars: Path) -> None:
        repo = InMemoryEventRepository()
        RunObservatoryReplay(repo, analyzers=[BounceRateAnalyzer()]).execute(
            sample_bars,
            PROJECT_ROOT / "config" / "experiments" / "H001-baseline.yaml",
            "OBS-GATE",
            research_id="RID-TEST",
        )
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        research = self._make_research(min_events=1000)
        events = repo.list_events().value or ()
        records = repo.list_zone_records().value or ()
        gate = ResearchQualityGate().evaluate(research, events, records)
        assert gate.verdict in (QualityGateVerdict.FAIL, QualityGateVerdict.INCONCLUSIVE)
        assert not gate.conclusions_allowed
        assert gate.quality_event_count < 1000

    def test_year_breakdown_populated(self, sample_bars: Path) -> None:
        repo = InMemoryEventRepository()
        RunObservatoryReplay(repo).execute(
            sample_bars,
            PROJECT_ROOT / "config" / "experiments" / "H001-baseline.yaml",
            "OBS-YEAR",
        )
        research = self._make_research(min_events=1)
        gate = ResearchQualityGate().evaluate(
            research,
            repo.list_events().value or (),
            repo.list_zone_records().value or (),
        )
        assert len(gate.year_breakdown) >= 1


class TestResearchRun:
    def test_run_rid_tags_events(self, sample_bars: Path, tmp_path: Path) -> None:
        repo = InMemoryEventRepository()
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        result = RunResearchExperiment(
            registry, repo, analyzers=[BounceRateAnalyzer()]
        ).execute("RID-001", sample_bars, REGISTRY_ROOT, tmp_path)
        assert result.is_ok, result.error
        events = repo.list_events().value or ()
        assert all(e.research_id == "RID-001" for e in events if e.research_id)

    def test_gate_blocks_analysis_narrative(self, sample_bars: Path, tmp_path: Path) -> None:
        repo = InMemoryEventRepository()
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        result = RunResearchExperiment(
            registry, repo, analyzers=[BounceRateAnalyzer()]
        ).execute("RID-001", sample_bars, REGISTRY_ROOT, tmp_path)
        assert result.is_ok
        assert result.value is not None
        if not result.value.quality_gate.conclusions_allowed:
            assert result.value.analyses[0].narrative.startswith("[GATE BLOCKED]")

    def test_evaluate_quality_cli_path(self, sample_bars: Path) -> None:
        repo = InMemoryEventRepository()
        RunObservatoryReplay(repo).execute(
            sample_bars,
            PROJECT_ROOT / "config" / "experiments" / "H001-baseline.yaml",
            "OBS-EVAL",
        )
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        eval_result = EvaluateResearchQuality(registry, repo).execute("RID-001")
        assert eval_result.is_ok
        assert eval_result.value is not None

class TestMultiBrokerGate:
    def test_rid_003_requires_multi_broker(self) -> None:
        registry = YamlResearchRegistry(REGISTRY_ROOT)
        found = registry.find_by_id("RID-003")
        assert found.is_ok
        assert found.value is not None
        assert found.value.quality_gate.require_multi_broker is True
        assert len(found.value.data_sources) >= 2
