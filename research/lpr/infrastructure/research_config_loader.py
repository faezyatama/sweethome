"""Load Research ID (RID) YAML configuration."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from lpr.core.errors import ErrorCode
from lpr.core.result import DomainError, Result
from lpr.domain.enums import ResearchExperimentStatus
from lpr.domain.research.research_experiment import (
    DataSourceRef,
    ResearchExperiment,
    ResearchQualityGateConfig,
)
from lpr.infrastructure.research_config import (
    ResearchExperimentConfigModel,
    ResearchRegistryIndexModel,
)

_STATUS_MAP = {
    "draft": ResearchExperimentStatus.DRAFT,
    "running": ResearchExperimentStatus.RUNNING,
    "complete": ResearchExperimentStatus.COMPLETE,
    "inconclusive": ResearchExperimentStatus.INCONCLUSIVE,
    "failed": ResearchExperimentStatus.FAILED,
}


def load_research_experiment_config(path: Path) -> Result[ResearchExperimentConfigModel]:
    """Load and validate one RID YAML file."""
    if not path.is_file():
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_FILE_NOT_FOUND,
                message=f"Research config not found: {path}",
            )
        )
    try:
        raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_INVALID_YAML,
                message=f"Invalid research YAML: {exc}",
            )
        )
    if not isinstance(raw, dict):
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_VALIDATION_ERROR,
                message="Research config root must be a mapping",
            )
        )
    try:
        return Result.ok(ResearchExperimentConfigModel.model_validate(raw))
    except ValidationError as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_VALIDATION_ERROR,
                message="Research config validation failed",
                details={"errors": exc.json()},
            )
        )


def config_to_experiment(model: ResearchExperimentConfigModel) -> ResearchExperiment:
    """Map validated config to domain record."""
    return ResearchExperiment(
        research_id=model.research_id,
        objective=model.objective,
        hypothesis=model.hypothesis,
        symbol=model.symbol,
        period_start=model.period_start,
        period_end=model.period_end,
        engine_version=model.engine_version,
        status=_STATUS_MAP[model.status],
        experiment_config_path=model.experiment_config,
        data_sources=tuple(
            DataSourceRef(
                broker_id=ds.broker_id,
                data_version=ds.data_version,
                symbol=ds.symbol,
                notes=ds.notes,
            )
            for ds in model.data_sources
        ),
        quality_gate=ResearchQualityGateConfig(
            min_events=model.quality_gate.min_events,
            require_year_breakdown=model.quality_gate.require_year_breakdown,
            require_multi_broker=model.quality_gate.require_multi_broker,
            min_brokers=model.quality_gate.min_brokers,
        ),
        focus_zone=model.focus_zone,
        question_id=model.question_id,
        notes=model.notes,
        sample_count=model.sample_count,
        primary_result=model.primary_result,
    )


def load_research_registry_index(path: Path) -> Result[ResearchRegistryIndexModel]:
    """Load master registry index."""
    if not path.is_file():
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_FILE_NOT_FOUND,
                message=f"Research registry not found: {path}",
            )
        )
    try:
        raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_INVALID_YAML,
                message=f"Invalid registry YAML: {exc}",
            )
        )
    try:
        return Result.ok(ResearchRegistryIndexModel.model_validate(raw))
    except ValidationError as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_VALIDATION_ERROR,
                message="Registry validation failed",
                details={"errors": exc.json()},
            )
        )


def experiment_to_yaml_dict(exp: ResearchExperiment) -> dict[str, Any]:
    """Serialize domain record back to YAML-compatible dict."""
    status_rev = {v: k for k, v in _STATUS_MAP.items()}
    return {
        "research_id": exp.research_id,
        "objective": exp.objective,
        "hypothesis": exp.hypothesis,
        "symbol": exp.symbol,
        "period_start": exp.period_start.isoformat(),
        "period_end": exp.period_end.isoformat(),
        "engine_version": exp.engine_version,
        "status": status_rev.get(exp.status, "draft"),
        "experiment_config": exp.experiment_config_path,
        "data_sources": [
            {
                "broker_id": ds.broker_id,
                "data_version": ds.data_version,
                "symbol": ds.symbol,
                "notes": ds.notes,
            }
            for ds in exp.data_sources
        ],
        "quality_gate": {
            "min_events": exp.quality_gate.min_events,
            "require_year_breakdown": exp.quality_gate.require_year_breakdown,
            "require_multi_broker": exp.quality_gate.require_multi_broker,
            "min_brokers": exp.quality_gate.min_brokers,
        },
        "focus_zone": exp.focus_zone,
        "question_id": exp.question_id,
        "sample_count": exp.sample_count,
        "primary_result": exp.primary_result,
        "notes": exp.notes,
    }
