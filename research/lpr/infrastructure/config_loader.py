"""YAML configuration loader — infrastructure only, no domain formulas."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from lpr.core.errors import ErrorCode
from lpr.core.result import DomainError, Result
from lpr.infrastructure.experiment_config import ExperimentConfigModel


def load_experiment_config(path: Path) -> Result[ExperimentConfigModel]:
    """Load and validate experiment YAML from path."""
    if not path.is_file():
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_FILE_NOT_FOUND,
                message=f"Configuration file not found: {path}",
            )
        )

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_INVALID_YAML,
                message=f"Cannot read configuration file: {exc}",
            )
        )

    try:
        raw: Any = yaml.safe_load(raw_text)
    except yaml.YAMLError as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_INVALID_YAML,
                message=f"Invalid YAML syntax: {exc}",
            )
        )

    if not isinstance(raw, dict):
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_VALIDATION_ERROR,
                message="Configuration root must be a mapping",
            )
        )

    try:
        model = ExperimentConfigModel.model_validate(raw)
    except ValidationError as exc:
        return Result.err(
            DomainError(
                code=ErrorCode.CONFIG_VALIDATION_ERROR,
                message="Configuration validation failed",
                details={"errors": exc.json()},
            )
        )

    return Result.ok(model)


def config_summary(model: ExperimentConfigModel) -> str:
    """Human-readable one-line summary for CLI output."""
    return (
        f"Config valid. hypothesis={model.hypothesis_id}, "
        f"symbol={model.symbol}, strategy={model.strategy_id}, "
        f"experiment={model.experiment_id}"
    )
