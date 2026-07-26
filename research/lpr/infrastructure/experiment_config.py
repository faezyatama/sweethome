"""Pydantic experiment configuration model — validates YAML, no trading logic."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ADRConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lookback_days: int = Field(ge=5, le=60)
    smoothing: Literal["sma", "ema", "median"]


class LiquidityConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    zone_offset_adr_fraction: Decimal = Field(ge=Decimal("0.1"), le=Decimal("1.0"))
    zone_width_adr_fraction: Decimal = Field(ge=Decimal("0.05"), le=Decimal("0.5"))
    min_zone_adr_fraction: Decimal = Field(ge=Decimal("0.05"), le=Decimal("1.0"))
    max_zone_adr_fraction: Decimal = Field(ge=Decimal("0.1"), le=Decimal("2.0"))


class ExecutionConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_ttl_bars: int = Field(ge=1, le=96)


class ExitConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    stop_loss_adr_fraction: Decimal = Field(ge=Decimal("0.1"), le=Decimal("2.0"))
    take_profit_adr_fraction: Decimal = Field(ge=Decimal("0.1"), le=Decimal("3.0"))


class RiskConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_risk_per_trade_fraction: Decimal = Field(ge=Decimal("0.001"), le=Decimal("0.05"))
    max_daily_drawdown_fraction: Decimal = Field(ge=Decimal("0.01"), le=Decimal("0.25"))
    max_open_orders: int = Field(ge=1, le=10)
    max_spread_pips: Decimal = Field(ge=Decimal("0.1"), le=Decimal("10.0"))


class BacktestConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fill_model: Literal["penetration", "touch"]
    spread_pips: Decimal = Field(ge=Decimal("0.0"), le=Decimal("10.0"))


class ValidationConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    min_trades: int = Field(ge=1, le=10000)
    min_walk_forward_efficiency: Decimal = Field(ge=Decimal("0.0"), le=Decimal("1.0"))
    max_parameter_sensitivity: Decimal = Field(ge=Decimal("0.0"), le=Decimal("1.0"))


class ResearchConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["research", "backtest", "live"]
    data_version: str = Field(min_length=1)
    random_seed: int
    holdout_fraction: Decimal = Field(ge=Decimal("0.0"), le=Decimal("0.5"))


class ExperimentConfigModel(BaseModel):
    """Complete H001 experiment configuration — all fields required in YAML (M0-T2)."""

    model_config = ConfigDict(extra="forbid")

    experiment_id: str = Field(min_length=1)
    hypothesis_id: Literal["H001"]
    strategy_id: str = Field(min_length=1)
    symbol: str = Field(min_length=3, max_length=12)
    adr: ADRConfigModel
    liquidity: LiquidityConfigModel
    execution: ExecutionConfigModel
    exit: ExitConfigModel
    risk: RiskConfigModel
    backtest: BacktestConfigModel
    validation: ValidationConfigModel
    research: ResearchConfigModel
