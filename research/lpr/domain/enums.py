"""Domain enumerations — no behavior, classification only."""

from enum import StrEnum, auto


class OrderType(StrEnum):
    """Order type classification."""

    MARKET = auto()
    LIMIT = auto()
    STOP = auto()
    STOP_LIMIT = auto()


class TradeDirection(StrEnum):
    """Trade direction relative to market."""

    LONG = auto()
    SHORT = auto()
    FLAT = auto()


class SignalStrength(StrEnum):
    """Relative signal confidence tier (strategy-defined thresholds in M3+)."""

    WEAK = auto()
    MODERATE = auto()
    STRONG = auto()


class ZoneType(StrEnum):
    """Liquidity zone placement relative to pivot."""

    UPPER = auto()
    LOWER = auto()
    PIVOT = auto()


class ValidationStatus(StrEnum):
    """Outcome of a validation gate or pipeline."""

    PASS = auto()
    FAIL = auto()
    SKIP = auto()
    PENDING = auto()


class MarketRegime(StrEnum):
    """Volatility regime label for analysis (assigned in M6+)."""

    LOW_VOLATILITY = auto()
    NORMAL = auto()
    HIGH_VOLATILITY = auto()
    UNKNOWN = auto()


class TradeSession(StrEnum):
    """Named trading session bucket."""

    ASIA = auto()
    LONDON = auto()
    NEW_YORK = auto()
    OVERLAP = auto()
    OFF_HOURS = auto()


class ExperimentStatus(StrEnum):
    """Lifecycle status of a research experiment."""

    DRAFT = auto()
    VALIDATED = auto()
    PROMOTED = auto()
    RETIRED = auto()


class ResearchExperimentStatus(StrEnum):
    """Lifecycle status of a Research ID (RID) observatory run."""

    DRAFT = auto()
    RUNNING = auto()
    COMPLETE = auto()
    INCONCLUSIVE = auto()
    FAILED = auto()


class QualityGateVerdict(StrEnum):
    """Outcome of research quality gate evaluation."""

    PASS = auto()
    FAIL = auto()
    INCONCLUSIVE = auto()


class LogLevel(StrEnum):
    """Structured log severity."""

    DEBUG = auto()
    INFO = auto()
    WARNING = auto()
    ERROR = auto()
    FATAL = auto()


class ExecutionPlatform(StrEnum):
    """Execution runtime technology — adapters are swappable per platform."""

    INTERNAL_SIM = auto()
    MT5 = auto()
    NAUTILUS = auto()
    FIX = auto()
    REST = auto()


class BrokerVendor(StrEnum):
    """Broker or venue vendor — multiple brokers coexist via IBrokerRegistry."""

    GENERIC = auto()
    METATRADER5 = auto()
    INTERACTIVE_BROKERS = auto()
    CTRADER = auto()
    CUSTOM_FIX = auto()
