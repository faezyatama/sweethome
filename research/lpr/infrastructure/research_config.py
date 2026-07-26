"""Pydantic models for Research ID (RID) YAML configuration."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DataSourceConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    broker_id: str = Field(min_length=1)
    data_version: str = Field(min_length=1)
    symbol: str = Field(min_length=3, max_length=12)
    notes: str = ""


class QualityGateConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    min_events: int = Field(default=1000, ge=1, le=1_000_000)
    require_year_breakdown: bool = True
    require_multi_broker: bool = False
    min_brokers: int = Field(default=2, ge=2, le=10)


class ResearchExperimentConfigModel(BaseModel):
    """One RID definition — loaded from config/research/experiments/RID-XXX.yaml."""

    model_config = ConfigDict(extra="forbid")

    research_id: str = Field(pattern=r"^RID-\d{3}$")
    objective: str = Field(min_length=1)
    hypothesis: str = Field(min_length=1)
    symbol: str = Field(min_length=3, max_length=12)
    period_start: date
    period_end: date
    engine_version: str = Field(default="research-engine-v1")
    status: Literal["draft", "running", "complete", "inconclusive", "failed"] = "draft"
    experiment_config: str = Field(
        min_length=1,
        description="Path to strategy/experiment YAML relative to project root",
    )
    data_sources: list[DataSourceConfigModel] = Field(default_factory=list)
    quality_gate: QualityGateConfigModel = Field(default_factory=QualityGateConfigModel)
    focus_zone: Literal["S1", "S2", "R1", "R2", "PIVOT"] | None = None
    question_id: str | None = None
    notes: str = ""
    sample_count: int = Field(default=0, ge=0)
    primary_result: str | None = None


class ResearchRegistryIndexModel(BaseModel):
    """Master registry index — config/research/registry.yaml."""

    model_config = ConfigDict(extra="forbid")

    version: str = "1.0.0"
    experiments: list[str] = Field(
        default_factory=list,
        description="RID config paths relative to config/research/",
    )
