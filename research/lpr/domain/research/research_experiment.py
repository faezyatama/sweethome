"""Research ID (RID) experiment record — lineage for observatory runs."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from lpr.domain.enums import QualityGateVerdict, ResearchExperimentStatus


@dataclass(frozen=True, slots=True)
class DataSourceRef:
    """Pinned data lineage for one broker or vendor feed."""

    broker_id: str
    data_version: str
    symbol: str
    notes: str = ""


@dataclass(frozen=True, slots=True)
class ResearchQualityGateConfig:
    """Thresholds that must be met before trusting conclusions."""

    min_events: int = 1000
    require_year_breakdown: bool = True
    require_multi_broker: bool = False
    min_brokers: int = 2


@dataclass(frozen=True, slots=True)
class YearBreakdown:
    """Event and outcome counts for one calendar year."""

    year: int
    event_count: int
    zone_touch_count: int
    bounce_count: int
    breakout_count: int


@dataclass(frozen=True, slots=True)
class BrokerComparison:
    """Side-by-side metrics when multiple data sources are available."""

    broker_id: str
    data_version: str
    event_count: int
    bounce_rate_pct: Decimal | None


@dataclass(frozen=True, slots=True)
class ResearchQualityGateResult:
    """Evaluation output — conclusions blocked until PASS."""

    research_id: str
    verdict: QualityGateVerdict
    event_count: int
    quality_event_count: int
    min_events_required: int
    year_breakdown: tuple[YearBreakdown, ...] = ()
    broker_comparisons: tuple[BrokerComparison, ...] = ()
    year_consistency_ok: bool = False
    multi_broker_ok: bool = False
    messages: tuple[str, ...] = ()
    evaluated_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def conclusions_allowed(self) -> bool:
        return self.verdict == QualityGateVerdict.PASS


@dataclass(frozen=True, slots=True)
class ResearchExperiment:
    """
    One Research ID (RID) — all results reference this identifier.

    Example: RID-001 — Measure S1 reversal probability on GBPJPY 2018–2025.
    """

    research_id: str
    objective: str
    hypothesis: str
    symbol: str
    period_start: date
    period_end: date
    engine_version: str
    status: ResearchExperimentStatus
    experiment_config_path: str
    data_sources: tuple[DataSourceRef, ...] = ()
    quality_gate: ResearchQualityGateConfig = field(default_factory=ResearchQualityGateConfig)
    focus_zone: str | None = None
    question_id: str | None = None
    sample_count: int = 0
    primary_metric: str | None = None
    primary_result: str | None = None
    last_run_at: datetime | None = None
    notes: str = ""
