"""Immutable domain value object definitions — structure only, no computation (M0)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from lpr.domain.enums import (
    BrokerVendor,
    ExecutionPlatform,
    ExperimentStatus,
    MarketRegime,
    OrderType,
    SignalStrength,
    TradeDirection,
    TradeSession,
    ValidationStatus,
    ZoneType,
)


@dataclass(frozen=True, slots=True)
class Price:
    """Symbol price with explicit precision."""

    value: Decimal
    symbol: str
    digits: int = 5


@dataclass(frozen=True, slots=True)
class PivotLevel:
    """Daily pivot level for a session."""

    date: date
    symbol: str
    pivot: Price
    prior_high: Price
    prior_low: Price
    prior_close: Price


@dataclass(frozen=True, slots=True)
class ADRValue:
    """Adaptive Average Daily Range snapshot."""

    date: date
    symbol: str
    value: Decimal
    lookback_days: int
    method: str


@dataclass(frozen=True, slots=True)
class LiquidityZone:
    """ADR-scaled liquidity zone adjacent to pivot."""

    zone_type: ZoneType
    lower_bound: Price
    upper_bound: Price
    pivot_distance_adr_fraction: Decimal


@dataclass(frozen=True, slots=True)
class SpreadInfo:
    """Bid/ask spread snapshot at decision time."""

    symbol: str
    timestamp: datetime
    bid: Price
    ask: Price
    spread_pips: Decimal


@dataclass(frozen=True, slots=True)
class SessionInfo:
    """Trading session boundary metadata."""

    session_date: date
    symbol: str
    session: TradeSession
    open_time: datetime
    close_time: datetime
    timezone: str


@dataclass(frozen=True, slots=True)
class MarketState:
    """Point-in-time market context passed to strategies (M3+)."""

    timestamp: datetime
    symbol: str
    bid: Price
    ask: Price
    session: TradeSession
    regime: MarketRegime


@dataclass(frozen=True, slots=True)
class DailySnapshot:
    """End-of-day or session-open context bundle."""

    session_info: SessionInfo
    pivot: PivotLevel | None
    adr: ADRValue | None
    upper_zone: LiquidityZone | None
    lower_zone: LiquidityZone | None


@dataclass(frozen=True, slots=True)
class TradeSignal:
    """Strategy output before risk filtering."""

    signal_id: str
    timestamp: datetime
    symbol: str
    direction: TradeDirection
    strength: SignalStrength
    zone: LiquidityZone
    reason_code: str


@dataclass(frozen=True, slots=True)
class TradeDecision:
    """Final decision after risk and execution rules."""

    decision_id: str
    timestamp: datetime
    symbol: str
    order_type: OrderType
    direction: TradeDirection
    entry_price: Price
    stop_loss: Price | None
    take_profit: Price | None
    approved: bool
    rejection_reason: str | None = None


@dataclass(frozen=True, slots=True)
class TradeResult:
    """Closed trade outcome."""

    trade_id: str
    symbol: str
    direction: TradeDirection
    entry_time: datetime
    exit_time: datetime
    entry_price: Price
    exit_price: Price
    gross_pnl: Decimal
    net_pnl: Decimal
    r_multiple: Decimal | None = None


@dataclass(frozen=True, slots=True)
class RiskProfile:
    """Active risk limits for a run or session."""

    max_risk_per_trade_fraction: Decimal
    max_daily_drawdown_fraction: Decimal
    max_open_orders: int
    max_spread_pips: Decimal


@dataclass(frozen=True, slots=True)
class StrategyContext:
    """Inputs supplied to strategy evaluation (M3+)."""

    snapshot: DailySnapshot
    market_state: MarketState
    risk_profile: RiskProfile
    parameters: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ExperimentResult:
    """Summary metrics for one experiment run (M4+)."""

    experiment_id: str
    hypothesis_id: str
    status: ExperimentStatus
    trade_count: int
    expectancy: Decimal | None
    max_drawdown_fraction: Decimal | None
    metrics: dict[str, Decimal] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Outcome of one validation gate or full pipeline (M6+)."""

    gate_id: str
    status: ValidationStatus
    message: str
    threshold: Decimal | None = None
    observed: Decimal | None = None


@dataclass(frozen=True, slots=True)
class StrategyMetadata:
    """Registry entry for one strategy plugin — no implementation details."""

    strategy_id: str
    version: str
    hypothesis_id: str
    description: str


@dataclass(frozen=True, slots=True)
class BrokerIdentity:
    """Identifies one broker connection in a multi-broker deployment."""

    broker_id: str
    vendor: BrokerVendor
    platform: ExecutionPlatform
    display_name: str


@dataclass(frozen=True, slots=True)
class FeatureVector:
    """
    Opaque feature payload from IFeatureProvider.

    Strategies consume numeric features only — never ML model handles.
    """

    symbol: str
    timestamp: datetime
    provider_id: str
    features: dict[str, Decimal]

