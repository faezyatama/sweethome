"""Port interface definitions — Protocol contracts only (M0 bootstrap)."""

from lpr.domain.ports.backtest import IBacktestSink, IFillModel, IFrictionModel
from lpr.domain.ports.clock import IClock
from lpr.domain.ports.configuration import IConfigurationProvider
from lpr.domain.ports.execution import IOrderRepository, ITradeExecutor
from lpr.domain.ports.events import IEventExporter, IEventRepository
from lpr.domain.ports.experiment import IExperimentRepository
from lpr.domain.ports.observatory import IMarketObserver
from lpr.domain.ports.features import IFeatureProvider, IFilter
from lpr.domain.ports.logging import ILogger
from lpr.domain.ports.market_data import IBarRepository, IMarketDataProvider
from lpr.domain.ports.optimization import IOptimizationProvider, IOptimizer
from lpr.domain.ports.pivot import IADRProvider, ILiquidityZoneCalculator, IPivotProvider
from lpr.domain.ports.platform import IBrokerAdapter, IExecutionAdapter, IPlatformAdapter
from lpr.domain.ports.portfolio import IPortfolioProvider
from lpr.domain.ports.registry import (
    IBrokerRegistry,
    IOptimizerRegistry,
    IStrategyRegistry,
    IValidationGateRegistry,
)
from lpr.domain.ports.research import AnalysisResult, IResearchAnalyzer
from lpr.domain.ports.session import IManifestReader, IManifestWriter, ISessionProvider
from lpr.domain.ports.statistics import IStatisticsCollector
from lpr.domain.ports.strategy import ISignalGenerator, IStrategy
from lpr.domain.ports.validation import IValidationGate

# Architecture registry aliases (ADR-001 / ARCHITECTURE.md §5)
IPivotCalculator = IPivotProvider
IADRCalculator = IADRProvider
IOrderExecutor = ITradeExecutor

__all__ = [
    "IADRProvider",
    "IADRCalculator",
    "IBacktestSink",
    "IBarRepository",
    "IBrokerAdapter",
    "IBrokerRegistry",
    "IClock",
    "IConfigurationProvider",
    "IExecutionAdapter",
    "IEventExporter",
    "IEventRepository",
    "IExperimentRepository",
    "IFeatureProvider",
    "IFillModel",
    "IFilter",
    "IFrictionModel",
    "ILiquidityZoneCalculator",
    "ILogger",
    "IManifestReader",
    "IManifestWriter",
    "IMarketDataProvider",
    "IMarketObserver",
    "IOptimizationProvider",
    "IOptimizer",
    "IOptimizerRegistry",
    "IOrderExecutor",
    "IOrderRepository",
    "IPivotCalculator",
    "IPivotProvider",
    "IPlatformAdapter",
    "IPortfolioProvider",
    "IResearchAnalyzer",
    "IRiskManager",
    "IRiskPolicy",
    "IRiskRule",
    "ISessionProvider",
    "ISignalGenerator",
    "IStatisticsCollector",
    "IStrategy",
    "IStrategyRegistry",
    "ITradeExecutor",
    "IValidationGate",
    "IValidationGateRegistry",
    "AnalysisResult",
]
