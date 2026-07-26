"""Run a Research ID (RID) observatory experiment."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from lpr.application.run_observatory import ObservatoryReplayResult, RunObservatoryReplay
from lpr.core.errors import ErrorCode
from lpr.core.result import DomainError, Result
from lpr.domain.enums import QualityGateVerdict, ResearchExperimentStatus
from lpr.domain.ports.events import IEventRepository
from lpr.domain.ports.research import AnalysisResult, IResearchAnalyzer
from lpr.domain.ports.research_registry import IResearchRegistry
from lpr.domain.research.quality_gate import ResearchQualityGate
from lpr.domain.research.research_experiment import ResearchExperiment, ResearchQualityGateResult
from lpr.application.run_observatory import ObservatoryReplayResult, RunObservatoryReplay
from lpr.infrastructure.research_config_loader import (
    config_to_experiment,
    load_research_experiment_config,
)
from lpr.research.analyzers.registry import AnalyzerRegistry


@dataclass(frozen=True, slots=True)
class ResearchRunResult:
    """Output of one RID observatory run."""

    research: ResearchExperiment
    replay: ObservatoryReplayResult
    quality_gate: ResearchQualityGateResult
    analyses: Sequence[AnalysisResult]
    output_dir: Path


class RunResearchExperiment:
    """Execute observatory replay under a registered Research ID."""

    def __init__(
        self,
        registry: IResearchRegistry,
        event_repo: IEventRepository,
        analyzers: Sequence[IResearchAnalyzer] | None = None,
        quality_gate: ResearchQualityGate | None = None,
    ) -> None:
        self._registry = registry
        self._repo = event_repo
        self._gate = quality_gate or ResearchQualityGate()
        self._analyzer_list = list(analyzers or [])
        self._analyzers = AnalyzerRegistry(self._analyzer_list)

    def execute(
        self,
        research_id: str,
        bars_csv: Path,
        registry_root: Path,
        output_dir: Path,
    ) -> Result[ResearchRunResult]:
        rid_path = registry_root / "experiments" / f"{research_id}.yaml"
        rid_cfg = load_research_experiment_config(rid_path)
        if rid_cfg.is_err:
            return Result.err(rid_cfg.error)  # type: ignore[arg-type]
        assert rid_cfg.value is not None

        research = config_to_experiment(rid_cfg.value)
        exp_path = registry_root.parent / rid_cfg.value.experiment_config
        if not exp_path.is_file():
            exp_path = Path(rid_cfg.value.experiment_config)
        if not exp_path.is_file():
            return Result.err(
                DomainError(
                    ErrorCode.CONFIG_FILE_NOT_FOUND,
                    f"Linked experiment config not found: {rid_cfg.value.experiment_config}",
                )
            )

        run_id = f"{research_id}-RUN"
        replay_use_case = RunObservatoryReplay(self._repo, analyzers=self._analyzer_list)
        replay_result = replay_use_case.execute(
            bars_csv,
            exp_path,
            run_id,
            research_id=research_id,
        )
        if replay_result.is_err:
            return Result.err(replay_result.error)  # type: ignore[arg-type]
        assert replay_result.value is not None

        events = self._repo.list_events().value or ()
        zone_records = self._repo.list_zone_records().value or ()
        gate = self._gate.evaluate(research, events, zone_records)

        analyses = self._apply_gate_to_analyses(
            replay_result.value.analyses, research_id, gate
        )

        primary_result = self._extract_primary_result(analyses, research)
        status = self._derive_status(gate, replay_result.value.quality_event_count)

        self._registry.update_run_result(
            research_id,
            sample_count=replay_result.value.quality_event_count,
            primary_result=primary_result,
            status=status,
        )

        rid_output = output_dir / research_id
        return Result.ok(
            ResearchRunResult(
                research=research,
                replay=replay_result.value,
                quality_gate=gate,
                analyses=analyses,
                output_dir=rid_output,
            )
        )

    @staticmethod
    def _apply_gate_to_analyses(
        analyses: Sequence[AnalysisResult],
        research_id: str,
        gate: ResearchQualityGateResult,
    ) -> list[AnalysisResult]:
        allowed = gate.conclusions_allowed
        out: list[AnalysisResult] = []
        for a in analyses:
            narrative = a.narrative
            if not allowed:
                narrative = (
                    f"[GATE BLOCKED] {gate.verdict.value}: {', '.join(gate.messages)}. "
                    f"Raw data: {a.narrative}"
                )
            out.append(
                AnalysisResult(
                    analyzer_id=a.analyzer_id,
                    question_id=a.question_id,
                    summary=a.summary,
                    narrative=narrative,
                    research_id=research_id,
                    conclusions_allowed=allowed,
                    quality_gate_verdict=gate.verdict.value,
                )
            )
        return out

    @staticmethod
    def _extract_primary_result(
        analyses: Sequence[AnalysisResult],
        research: ResearchExperiment,
    ) -> str | None:
        if not analyses:
            return None
        first = analyses[0]
        if research.focus_zone and research.focus_zone in first.summary:
            zone_data = first.summary[research.focus_zone]
            if isinstance(zone_data, dict) and "bounce_rate_pct" in zone_data:
                return f"{zone_data['bounce_rate_pct']:.1f}%"
        return None

    @staticmethod
    def _derive_status(gate: ResearchQualityGateResult, sample_count: int) -> str:
        if gate.verdict == QualityGateVerdict.PASS:
            return ResearchExperimentStatus.COMPLETE.value
        if sample_count == 0:
            return ResearchExperimentStatus.FAILED.value
        return ResearchExperimentStatus.INCONCLUSIVE.value
