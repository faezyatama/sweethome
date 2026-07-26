"""Configuration struct definitions — typed holders, loaded from YAML at composition root."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class StrategyConfiguration:
    """Strategy-level parameters (H001 and future strategies)."""

    strategy_id: str
    hypothesis_id: str
    zone_offset_adr_fraction: Decimal
    zone_width_adr_fraction: Decimal
    min_zone_adr_fraction: Decimal
    max_zone_adr_fraction: Decimal


@dataclass(frozen=True, slots=True)
class RiskConfiguration:
    """Risk engine limits."""

    max_risk_per_trade_fraction: Decimal
    max_daily_drawdown_fraction: Decimal
    max_open_orders: int
    max_spread_pips: Decimal


@dataclass(frozen=True, slots=True)
class ResearchConfiguration:
    """Research mode settings."""

    mode: str
    data_version: str
    random_seed: int
    holdout_fraction: Decimal


@dataclass(frozen=True, slots=True)
class OptimizationConfiguration:
    """Optimization engine settings (M5+)."""

    method: str
    max_evaluations: int
    primary_objective: str
    min_trades: int


@dataclass(frozen=True, slots=True)
class LoggingConfiguration:
    """Structured logging settings."""

    level: str
    format: str
    include_experiment_id: bool


@dataclass(frozen=True, slots=True)
class PlatformConfiguration:
    """Platform adapter settings."""

    platform: str
    adapter_id: str
    manifest_path: str | None = None
