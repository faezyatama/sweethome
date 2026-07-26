# LPR Framework — Module Design & SOLID Architecture

| Field | Value |
|-------|-------|
| **Document ID** | LPR-MODULE-001 |
| **Version** | 1.0.0 |
| **Status** | Draft |
| **Date** | 2026-07-25 |
| **Parent Documents** | [SRS.md](../SRS.md), [ARCHITECTURE-REVIEW.md](ARCHITECTURE-REVIEW.md) |

---

## Purpose

This document defines how every LPR module satisfies:

- **Single Responsibility Principle (SRP)**
- **Loose Coupling**
- **High Cohesion**
- **Dependency Injection (DI)**
- **SOLID Principles**
- **Appropriate Design Patterns**
- **Clean Architecture**
- **No God Classes**

It supersedes the informal module list in the SRS for implementation guidance. Architectural challenges from [ARCHITECTURE-REVIEW.md](ARCHITECTURE-REVIEW.md) are incorporated — notably the **Single-Brain, Dual-Adapter** model.

All modules are governed by the [Extensibility Contract](EXTENSIBILITY-CONTRACT.md): **Built Once. Extended Forever.** Port interfaces defined here are stable contracts — modification requires a breaking change ADR.

---

## Table of Contents

1. [Clean Architecture Overview](#1-clean-architecture-overview)
2. [SOLID Principles Applied](#2-solid-principles-applied)
3. [Coupling & Cohesion Rules](#3-coupling--cohesion-rules)
4. [Dependency Injection Strategy](#4-dependency-injection-strategy)
5. [Design Patterns Catalog](#5-design-patterns-catalog)
6. [Module Catalog](#6-module-catalog)
7. [God Class Prevention](#7-god-class-prevention)
8. [Dependency Graph](#8-dependency-graph)
9. [Runtime-Specific Notes](#9-runtime-specific-notes)
10. [Module Review Checklist](#10-module-review-checklist)
11. [Interface Stability & Extension](#11-interface-stability--extension)

---

## 1. Clean Architecture Overview

LPR follows **Clean Architecture** (Uncle Bob) with four concentric rings. Dependencies point **inward only**.

```
┌──────────────────────────────────────────────────────────────┐
│  FRAMEWORKS & DRIVERS (outermost)                            │
│  MT5 Terminal │ Parquet │ SQLite │ CLI │ File System         │
├──────────────────────────────────────────────────────────────┤
│  INTERFACE ADAPTERS                                          │
│  MQL5ExecAdapter │ SimAdapter │ ResearchCLI │ ManifestIO     │
│  BarRepositoryImpl │ ExperimentRepositoryImpl │ LoggerImpl   │
├──────────────────────────────────────────────────────────────┤
│  APPLICATION (Use Cases)                                     │
│  RunBacktest │ RunOptimization │ PromoteExperiment           │
│  ExecuteSession │ ValidateHypothesis │ GenerateManifest      │
├──────────────────────────────────────────────────────────────┤
│  DOMAIN (Entities + Domain Services)                         │
│  PivotEngine │ ADREngine │ LiquidityZoneEngine               │
│  DailyPivotReversalStrategy │ RiskPolicy │ OrderIntent       │
│  Bar │ LiquidityZone │ DecisionRecord (value objects)        │
└──────────────────────────────────────────────────────────────┘
```

### Ring Rules

| Ring | Contains | May Depend On | Must NOT Depend On |
|------|----------|---------------|---------------------|
| **Domain** | Entities, domain services, value objects | Nothing external | Adapters, frameworks, I/O |
| **Application** | Use cases, orchestration | Domain, port interfaces | Concrete adapters, MT5, SQLite |
| **Interface Adapters** | Port implementations, translators | Domain, Application, frameworks | Other adapters directly |
| **Frameworks & Drivers** | MT5, Parquet, SQLite, OS | Nothing (leaf nodes) | Domain, Application |

### Revised Topology (Single-Brain, Dual-Adapter)

Incorporates [ARCHITECTURE-REVIEW](ARCHITECTURE-REVIEW.md) C-01 and C-02:

```
                    ┌─────────────────────┐
                    │   DOMAIN + APP      │  ← Python (V1), C++ (V1.5)
                    │   (Single Brain)    │
                    └──────────┬──────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         │                     │                     │
  ┌──────▼──────┐      ┌───────▼───────┐     ┌───────▼───────┐
  │ SimAdapter  │      │ ResearchCLI   │     │ ExecAdapter   │
  │ (backtest)  │      │ (optimize)    │     │ (MQL5 OMS)    │
  └─────────────┘      └───────────────┘     └───────────────┘
```

**MQL5 ExecAdapter does NOT contain domain engines in V1.** It reads a promoted manifest and manages orders.

---

## 2. SOLID Principles Applied

### 2.1 Single Responsibility Principle (SRP)

> A module has one reason to change.

| Module | Single Responsibility | Reason to Change |
|--------|----------------------|------------------|
| `PivotEngine` | Compute pivot from prior H/L/C | Pivot formula changes |
| `ADREngine` | Compute adaptive ADR | ADR algorithm changes |
| `LiquidityZoneEngine` | Derive zones from pivot + ADR | Zone geometry rules change |
| `DailyPivotReversalStrategy` | Compose domain outputs into signals | H001 logic changes |
| `RiskPolicy` | Evaluate whether an intent is allowed | Risk rules change |
| `RunBacktest` (use case) | Orchestrate one backtest run | Backtest workflow changes |
| `SimAdapter` | Translate domain intents to simulated fills | Fill model changes |
| `MQL5ExecAdapter` | Translate manifest to MT5 orders | Broker API changes |
| `ExperimentRepository` | Persist and query experiments | Storage schema changes |

**Violation example (prohibited):** `TradingEngine` that computes pivot, runs backtest, optimizes parameters, and sends orders.

---

### 2.2 Open/Closed Principle (OCP)

> Open for extension, closed for modification.

**Application:** New strategies, fill models, optimizers, and risk rules are added by **implementing interfaces**, not modifying existing modules.

| Extension Point | Interface | Example Extension |
|-----------------|-----------|-------------------|
| Strategy | `IStrategy` | `DailyPivotReversalV1`, future `H002Strategy` |
| Fill model | `IFillModel` | `PenetrationFill`, `TouchFill`, `VolumeFill` |
| Optimizer | `IOptimizer` | `RandomSearchOptimizer`, `GridSearchOptimizer` |
| Risk rule | `IRiskRule` | `MaxDrawdownRule`, `MaxPendingOrdersRule` |
| Validation gate | `IValidationGate` | `MinTradesGate`, `ExpectancyGate` |
| Data source | `IBarRepository` | `ParquetBarRepository`, `MT5ExportRepository` |

**Rule:** Adding H002 must not require editing `PivotEngine`, `RunBacktest`, or `SimAdapter`.

---

### 2.3 Liskov Substitution Principle (LSP)

> Subtypes must be substitutable for their base types without altering correctness.

**Rules:**

1. `IStrategy` implementations must not throw unexpectedly — return `Result<OrderIntent[], Error>` instead
2. `IFillModel` implementations must not fill orders using future bar data (no look-ahead substitutes)
3. `IRiskRule` implementations return `Pass | Reject(reason)` — never silently modify the intent
4. Mock implementations used in tests must behave identically to production implementations at the contract level

**Test requirement:** Every interface has a contract test suite run against all implementations.

---

### 2.4 Interface Segregation Principle (ISP)

> Clients should not depend on interfaces they do not use.

**Split fat interfaces into focused ports:**

```python
# PROHIBITED — fat interface
class ITradingSystem(Protocol):
    def compute_pivot(self): ...
    def run_backtest(self): ...
    def place_order(self): ...
    def log_decision(self): ...

# REQUIRED — segregated ports
class IPivotCalculator(Protocol):
    def compute(self, prior: DailyContext) -> Result[float, Error]: ...

class IBacktestSink(Protocol):
    def on_bar(self, bar: Bar) -> None: ...
    def submit_limit(self, intent: OrderIntent) -> None: ...

class IOrderExecutor(Protocol):
    def submit(self, intent: OrderIntent) -> Result[OrderTicket, Error]: ...
    def cancel(self, ticket: OrderTicket) -> Result[None, Error]: ...
```

**MQL5 equivalent:** Separate `.mqh` interface files — never one `ITrading.mqh` containing everything.

---

### 2.5 Dependency Inversion Principle (DIP)

> High-level modules depend on abstractions, not concretions.

**Application layer depends on ports (interfaces):**

```
RunBacktest
  → depends on: IStrategy, IBacktestSink, IBarRepository, IClock
  → does NOT depend on: SimAdapter, ParquetBarRepository, datetime
```

**Concrete adapters implement ports at composition root:**

```
# composition_root.py (CLI entry point — ONLY place that wires concretions)
strategy = DailyPivotReversalStrategy(params)
sink = SimAdapter(fill_model=PenetrationFill(), friction=SpreadFriction())
bars = ParquetBarRepository(path)
use_case = RunBacktest(strategy, sink, bars)
```

---

## 3. Coupling & Cohesion Rules

### 3.1 Loose Coupling Rules

| Rule | Description |
|------|-------------|
| **LC-01** | Domain modules import no adapter, application, or framework modules — see [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) |
| **LC-02** | Modules communicate via interfaces or immutable value objects only |
| **LC-03** | No global singletons except composition root wiring |
| **LC-04** | No direct file I/O, database, or network calls outside adapter layer |
| **LC-05** | Strategy modules do not reference other strategy modules |
| **LC-06** | MQL5 ExecAdapter reads manifest — does not import domain `.mqh` files (V1) |
| **LC-07** | Configuration is injected at construction — not read inside domain services |

### 3.2 High Cohesion Rules

| Rule | Description |
|------|-------------|
| **HC-01** | All functions in a module serve the module's single responsibility |
| **HC-02** | Value objects (`Bar`, `LiquidityZone`, `OrderIntent`) are immutable dataclasses/structs |
| **HC-03** | Domain services are stateless — state passed explicitly via parameters |
| **HC-04** | Use cases own workflow logic; domain services own business rules |
| **HC-05** | Adapter modules contain translation logic only — no business rules |
| **HC-06** | Related tests live adjacent to the module they test |

### 3.3 Allowed vs Prohibited Dependencies

Full matrix: [DEPENDENCY-RULES.md §2](DEPENDENCY-RULES.md#2-layer-dependency-matrix)

```
ALLOWED:
  Application  →  Domain
  Application  →  Port (interface)
  Adapter      →  Port (implements)
  Adapter      →  Framework
  CompositionRoot  →  Everything (wires only)

PROHIBITED:
  Domain       →  Application
  Domain       →  Adapter
  Domain       →  Framework
  Domain       →  MQL5, MT5, SQLite, CSV, Telegram, UI, Optimization, AI, Broker APIs
  Application  →  Concrete adapters
  Adapter      →  Adapter (direct)
  Strategy     →  Broker API
  Domain       →  Config file
```

---

## 4. Dependency Injection Strategy

### 4.1 Python — Constructor Injection (Primary)

All dependencies injected via `__init__`. No service locator. No `@staticmethod` that reads global config.

```python
# domain/adr.py — pure, no I/O
class ADREngine:
    def compute(
        self,
        daily_bars: Sequence[Bar],
        config: ADRConfig,
    ) -> Result[AdaptiveADR, DomainError]:
        ...

# application/run_backtest.py — depends on abstractions
class RunBacktest:
    def __init__(
        self,
        strategy: IStrategy,
        sink: IBacktestSink,
        bars: IBarRepository,
        clock: IClock,
    ) -> None:
        self._strategy = strategy
        self._sink = sink
        self._bars = bars
        self._clock = clock

# cli/composition_root.py — ONLY file that knows concretions
def build_backtest_runner(experiment: ExperimentConfig) -> RunBacktest:
    strategy = DailyPivotReversalStrategy(experiment.strategy_params)
    sink = SimAdapter(
        fill_model=resolve_fill_model(experiment.fill_model),
        friction=SpreadFriction(experiment.spread_pips),
    )
    bars = ParquetBarRepository(experiment.data_path)
    return RunBacktest(strategy, sink, bars, SystemClock())
```

### 4.2 MQL5 — Constructor Injection via Init Methods

MQL5 lacks DI containers. Use explicit `Init()` with interface pointers/references:

```cpp
// PROHIBITED
class COrderManager {
    void Submit(COrderIntent &intent) {
        double spread = SymbolInfoInteger(_Symbol, SYMBOL_SPREAD); // hard coupling
        ...
    }
};

// REQUIRED
class COrderManager {
private:
    IBrokerAdapter *m_broker;   // injected
    IRiskPolicy    *m_risk;     // injected
    ILogger        *m_logger;   // injected

public:
    void Init(IBrokerAdapter *broker, IRiskPolicy *risk, ILogger *logger) {
        m_broker = broker;
        m_risk   = risk;
        m_logger = logger;
    }
};
```

**Composition root:** `LPR_EA.mq5` `OnInit()` — the only place that instantiates concrete classes and calls `Init()`.

### 4.3 DI Scope by Layer

| Layer | DI Method | Container |
|-------|-----------|-----------|
| Domain | No injection needed — pure functions/stateless services | — |
| Application | Constructor injection of port interfaces | Composition root |
| Adapters | Constructor/`Init()` injection of framework handles | Composition root |
| MQL5 EA | `OnInit()` wiring | `LPR_EA.mq5` only |

### 4.4 What NOT to Inject

| Do Inject | Do NOT Inject |
|-----------|---------------|
| `IBarRepository` | Raw file paths into domain |
| `ILogger` | Global `Print()` calls in domain |
| `IClock` | `TimeCurrent()` in domain (breaks backtest) |
| `IRiskPolicy` | Account balance reads in strategy |
| `IFillModel` | Spread values into pivot calculation |

Use **`IClock`** abstraction so backtest and live share domain code — backtest injects `SimulatedClock`, live injects `SystemClock`.

---

## 5. Design Patterns Catalog

Patterns are used **only where they solve a identified problem**. No pattern for pattern's sake.

### 5.1 Strategy Pattern

**Problem:** Multiple trading hypotheses with interchangeable logic.  
**Application:** `IStrategy` interface; `DailyPivotReversalStrategy` is V1 concrete strategy.

```
IStrategy
  ├── DailyPivotReversalStrategy   (H001)
  ├── [future] H002Strategy
  └── [future] FilteredPivotStrategy
```

**SRP:** Each strategy owns one hypothesis's signal logic only.

---

### 5.2 Adapter Pattern

**Problem:** Domain must not depend on backtest engine, MT5, or storage formats.  
**Application:**

| Adapter | Adapts | To Port |
|---------|--------|---------|
| `SimAdapter` | Domain `OrderIntent` | Simulated fill engine |
| `MQL5ExecAdapter` | Promoted manifest | MT5 `OrderSend` |
| `ParquetBarRepository` | Parquet files | `IBarRepository` |
| `SQLiteExperimentRepository` | SQLite DB | `IExperimentRepository` |
| `ManifestReader` | JSON manifest file | `ISessionManifest` |

---

### 5.3 Repository Pattern

**Problem:** Domain/application should not know storage mechanics.  
**Application:**

```python
class IBarRepository(Protocol):
    def get_bars(self, symbol: str, tf: Timeframe, start: datetime, end: datetime) -> Sequence[Bar]: ...
    def get_daily_bars(self, symbol: str, count: int) -> Sequence[Bar]: ...

class IExperimentRepository(Protocol):
    def save(self, experiment: Experiment) -> ExperimentId: ...
    def find_by_hypothesis(self, hypothesis_id: str) -> Sequence[Experiment]: ...
    def get_promoted(self, hypothesis_id: str) -> Experiment | None: ...
```

**SRP:** Repository handles persistence only — no business logic, no metric computation.

---

### 5.4 Command Pattern

**Problem:** Signal generation must be separated from order execution; intents must be auditable before submission.  
**Application:** `OrderIntent` is an immutable command object:

```
OrderIntent {
    signal_type: BUY_LIMIT | SELL_LIMIT
    price: float
    stop_loss: float
    take_profit: float
    expiry: datetime
    metadata: DecisionRecord
}
```

Flow: Strategy **creates** intent → Risk **evaluates** intent → Executor **executes** intent. Intent is never modified after creation.

---

### 5.5 Specification Pattern

**Problem:** Validation gates must be composable and testable independently.  
**Application:**

```python
class IValidationGate(Protocol):
    def evaluate(self, result: BacktestResult) -> GateResult: ...

class MinTradesGate(IValidationGate): ...
class ExpectancyGate(IValidationGate): ...
class MaxDrawdownGate(IValidationGate): ...

class ValidationPipeline:
    def __init__(self, gates: Sequence[IValidationGate]) -> None:
        self._gates = gates  # injected, composable
```

**OCP:** New gate = new class implementing `IValidationGate`. Pipeline unchanged.

---

### 5.6 Factory Pattern (Limited Use)

**Problem:** Strategy and fill model selection from experiment config.  
**Application:** `StrategyFactory` and `FillModelFactory` at composition root only.

```python
# factories.py — lives in composition root, NOT in domain
def create_strategy(config: StrategyConfig) -> IStrategy:
    registry = {
        "daily-pivot-reversal-v1": DailyPivotReversalStrategy,
    }
    cls = registry.get(config.strategy_id)
    if cls is None:
        raise ConfigError(f"Unknown strategy: {config.strategy_id}")
    return cls(config.params)
```

**Rule:** Factories exist only in the composition root. Domain and application do not contain `if strategy_type == ...` switches.

---

### 5.7 Facade Pattern (Restricted)

**Problem:** CLI and EA entry points must wire many components without exposing internals.  
**Application:** `RunBacktest`, `RunOptimization`, and `LPR_EA.mq5` act as facades over use cases.

**God Class warning:** A facade delegates — it does not implement. If `RunBacktest` grows beyond ~80 lines or contains business logic, split it.

---

### 5.8 Value Object Pattern

**Problem:** Primitive obsession leads to undifferentiated `float` prices and ambiguous dicts.  
**Application:** Immutable value objects for all domain concepts:

| Value Object | Fields | Mutable |
|--------------|--------|---------|
| `Bar` | timestamp, ohlcv, symbol, tf | No |
| `DailyContext` | session_date, prior_hlc | No |
| `AdaptiveADR` | value, lookback, method | No |
| `LiquidityZone` | center, upper, lower, side | No |
| `OrderIntent` | type, price, sl, tp, expiry | No |
| `DecisionRecord` | full audit payload | No |
| `Price` | value, symbol (optional) | No |

**Rule:** Domain functions accept and return value objects — not raw floats or dicts.

---

### 5.9 Patterns Explicitly NOT Used (V1)

| Pattern | Why Excluded |
|---------|--------------|
| **EventBus / Observer** | Unnecessary indirection for single-strategy V1. Direct calls with return values. Revisit V2 multi-strategy. |
| **Singleton** | Prevents testing, hides dependencies. Use composition root instead. |
| **Service Locator** | Anti-pattern — masks dependencies. Constructor injection only. |
| **Active Record** | Couples domain entities to database. Repository pattern instead. |
| **God Facade** | Facade that implements business logic. Facades delegate only. |

---

## 6. Module Catalog

Every module below has exactly **one responsibility**. Modules are grouped by Clean Architecture ring.

### 6.1 Domain Ring

#### `PivotEngine`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Compute standard daily pivot from prior session H/L/C |
| **Interface** | `IPivotCalculator` |
| **Dependencies** | None |
| **Inputs** | `DailyContext` (value object) |
| **Outputs** | `Result[Price, DomainError]` |
| **Pattern** | Stateless domain service |
| **Max size** | ~60 lines |

```python
class PivotEngine:
    def compute(self, prior: DailyContext) -> Result[Price, DomainError]:
        ...
```

---

#### `ADREngine`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Compute adaptive ADR from daily bar ranges |
| **Interface** | `IADRCalculator` |
| **Dependencies** | None |
| **Inputs** | `Sequence[Bar]`, `ADRConfig` |
| **Outputs** | `Result[AdaptiveADR, DomainError]` |
| **Pattern** | Stateless domain service + Strategy (smoothing method via config enum) |
| **Max size** | ~100 lines |

**Cohesion note:** Smoothing method selection is a parameter to `compute()`, not a separate engine class — the responsibility is still "compute ADR."

---

#### `LiquidityZoneEngine`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Derive liquidity zone bounds from pivot and ADR |
| **Interface** | `ILiquidityZoneCalculator` |
| **Dependencies** | None |
| **Inputs** | `Price` (pivot), `AdaptiveADR`, `ZoneConfig` |
| **Outputs** | `Result[tuple[LiquidityZone, LiquidityZone], DomainError]` |
| **Pattern** | Stateless domain service |
| **Max size** | ~80 lines |

---

#### `DailyPivotReversalStrategy`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Implement H001 signal logic — compose domain outputs into order intents |
| **Interface** | `IStrategy` |
| **Dependencies** | `IPivotCalculator`, `IADRCalculator`, `ILiquidityZoneCalculator` (injected) |
| **Inputs** | `Bar`, session state |
| **Outputs** | `Sequence[OrderIntent]`, `Sequence[DecisionRecord]` |
| **Pattern** | Strategy |
| **Max size** | ~150 lines |

**SRP boundary:** Strategy **composes** domain services — it does not implement pivot/ADR/zone math inline.

```python
class DailyPivotReversalStrategy:
    def __init__(
        self,
        pivot_calc: IPivotCalculator,
        adr_calc: IADRCalculator,
        zone_calc: ILiquidityZoneCalculator,
        config: H001Config,
    ) -> None:
        self._pivot_calc = pivot_calc
        self._adr_calc = adr_calc
        self._zone_calc = zone_calc
        self._config = config
```

---

#### `RiskPolicy`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Evaluate order intents against risk rules |
| **Interface** | `IRiskPolicy` |
| **Dependencies** | `Sequence[IRiskRule]` (injected) |
| **Inputs** | `OrderIntent`, `PortfolioSnapshot` |
| **Outputs** | `RiskDecision` (Approved \| Rejected(reason)) |
| **Pattern** | Specification (composite of rules) |
| **Max size** | ~60 lines |

**SRP:** `RiskPolicy` orchestrates rules — each `IRiskRule` has its own class (`MaxPendingOrdersRule`, `MaxDrawdownRule`).

---

### 6.2 Application Ring (Use Cases)

Each use case is one class, one public method (`execute`), ~80–120 lines max.

#### `RunBacktest`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Orchestrate a single backtest from bars to result |
| **Dependencies** | `IStrategy`, `IBacktestSink`, `IBarRepository`, `IClock` |
| **Output** | `BacktestResult` |
| **Does NOT** | Compute metrics, optimize, save to DB (delegates) |

#### `RunOptimization`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Orchestrate parameter search using injected optimizer |
| **Dependencies** | `IOptimizer`, `RunBacktest` (or factory), `IExperimentRepository` |
| **Does NOT** | Implement search algorithm, run validation gates |

#### `ValidateExperiment`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Run validation gate pipeline on a backtest result |
| **Dependencies** | `Sequence[IValidationGate]`, `IExperimentRepository` |
| **Does NOT** | Compute metrics (receives `BacktestResult`) |

#### `GenerateManifest`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Compute session levels and write promoted manifest for MQL5 |
| **Dependencies** | `IStrategy`, `IBarRepository`, `IManifestWriter`, `IClock` |
| **Does NOT** | Place orders, run backtest |

#### `ComputeMetrics`

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Calculate performance metrics from trade list |
| **Dependencies** | None (pure function over trades) |
| **Does NOT** | Run backtest, apply gates, save results |

---

### 6.3 Interface Adapter Ring

#### `SimAdapter` (implements `IBacktestSink`)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Simulate order fills and position state during backtest |
| **Dependencies** | `IFillModel`, `IFrictionModel`, `IClock` (injected) |
| **Does NOT** | Generate signals, compute pivot, compute metrics |

#### `PenetrationFill` / `TouchFill` (implement `IFillModel`)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Determine whether a limit order fills on a given bar |
| **Dependencies** | None |
| **Pattern** | Strategy (interchangeable fill algorithms) |

#### `ParquetBarRepository` (implements `IBarRepository`)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Load bar data from Parquet files |
| **Dependencies** | File path (injected at construction) |
| **Does NOT** | Validate bars (separate `BarValidator`), compute indicators |

#### `SQLiteExperimentRepository` (implements `IExperimentRepository`)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | CRUD operations for experiment records |
| **Dependencies** | Database connection (injected) |
| **Does NOT** | Run experiments, compute metrics |

#### `MQL5ExecAdapter` (MQL5 — implements `IOrderExecutor`)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Read manifest, submit/cancel/manage MT5 orders |
| **Dependencies** | `IBrokerAdapter`, `IRiskPolicy`, `ILogger`, `IManifestReader` (injected via Init) |
| **Does NOT** | Compute pivot, ADR, zones (V1) |

#### `ManifestReader` (MQL5 / Python)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Parse and validate promoted manifest file |
| **Dependencies** | File path |
| **Does NOT** | Execute orders, compute levels |

#### `JsonLogger` / `FileLogger` (implement `ILogger`)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Write structured log entries to destination |
| **Does NOT** | Make trading decisions, format business messages (caller formats) |

---

### 6.4 Composition Root

#### `composition_root.py` (Python) / `LPR_EA.mq5` (MQL5)

| Attribute | Value |
|-----------|-------|
| **Responsibility** | Wire concrete implementations to use cases — ONLY |
| **Dependencies** | All concrete classes |
| **Max size** | ~150 lines |
| **Does NOT** | Contain business logic, domain computation, or workflow |

This is the **only** module allowed to know about concrete implementations.

---

## 7. God Class Prevention

### 7.1 Definition

A **God Class** is a module that:
- Has more than one reason to change
- Exceeds ~200 lines (guideline)
- Knows about multiple architecture layers
- Is modified every time any feature is added
- Cannot be unit tested without mocking the entire system

### 7.2 Prohibited God Classes

| Prohibited Class | Why | Split Into |
|------------------|-----|------------|
| `LPRTradingSystem` | Does everything | Use cases + domain services |
| `LPR_EA` with domain logic | Computes pivot + places orders + logs + manages risk | `GenerateManifest` (Python) + thin `LPR_EA` (MQL5) |
| `BacktestEngine` that also optimizes and validates | Three responsibilities | `RunBacktest`, `RunOptimization`, `ValidateExperiment` |
| `ConfigManager` that loads, validates, and resolves hierarchy | Three responsibilities | `ExperimentConfig` (Pydantic), `ConfigLoader`, composition root |
| `ExperimentManager` that runs, stores, and reports | Three responsibilities | Use cases + repository + report generator |
| `EventBus` routing all system events | Hidden coupling hub | Direct calls with explicit return values |

### 7.3 Size Limits (Guidelines)

| Module Type | Max Lines | Action if Exceeded |
|-------------|-----------|-------------------|
| Value object | 40 | Split into smaller VOs |
| Domain service | 100 | Extract sub-calculator |
| Strategy | 150 | Extract helper domain service |
| Use case | 120 | Extract sub-use-case |
| Adapter | 150 | Split read/write concerns |
| Composition root | 150 | Extract factory functions |
| MQL5 EA orchestrator | 200 | Move logic to `.mqh` modules |

### 7.4 Warning Signs During Code Review

- [ ] Class imports from more than one architecture ring
- [ ] Class has more than 5 injected dependencies (split orchestration)
- [ ] Class name contains "Manager", "Handler", "Util", "Helper" without specific domain
- [ ] Class has both `compute_*` and `save_*` and `send_*` methods
- [ ] Class uses global variables or `SymbolInfo*` calls outside adapter layer
- [ ] Test requires more than 3 mocks to set up
- [ ] Class modified in every PR regardless of feature area

---

## 8. Dependency Graph

### 8.1 Python Research Runtime

```mermaid
flowchart TB
    subgraph CompositionRoot
        CR[composition_root.py]
    end

    subgraph Application
        RB[RunBacktest]
        RO[RunOptimization]
        VE[ValidateExperiment]
        GM[GenerateManifest]
        CM[ComputeMetrics]
    end

    subgraph Domain
        PE[PivotEngine]
        AE[ADREngine]
        LZ[LiquidityZoneEngine]
        ST[DailyPivotReversalStrategy]
        RP[RiskPolicy]
    end

    subgraph Ports
        IStrat[IStrategy]
        ISink[IBacktestSink]
        IBars[IBarRepository]
        IExp[IExperimentRepository]
        IClock[IClock]
        IFill[IFillModel]
    end

    subgraph Adapters
        SA[SimAdapter]
        PB[ParquetBarRepository]
        SE[SQLiteExperimentRepository]
        PF[PenetrationFill]
        JL[JsonLogger]
    end

    CR --> RB & RO & VE & GM
    CR --> SA & PB & SE & PF & ST & PE & AE & LZ

    RB --> IStrat & ISink & IBars & IClock
    RO --> RB & IExp
    VE --> IExp
    GM --> IStrat & IBars

    ST --> PE & AE & LZ
    ST -.implements.-> IStrat
    SA -.implements.-> ISink
    SA --> IFill
    PB -.implements.-> IBars
    SE -.implements.-> IExp
    PF -.implements.-> IFill

    PE & AE & LZ & RP --> DomainOnly[No outward deps]
```

### 8.2 MQL5 Execution Runtime (V1)

```mermaid
flowchart TB
    subgraph CompositionRoot
        EA[LPR_EA.mq5]
    end

    subgraph Adapters
        MR[ManifestReader]
        BA[MT5BrokerAdapter]
        JL[FileLogger]
    end

    subgraph Application
        ES[ExecuteSession]
    end

    subgraph Domain
        RP[RiskPolicy]
        OM[OrderManager]
        PT[PositionTracker]
    end

    subgraph Ports
        IManifest[IManifestReader]
        IBroker[IBrokerAdapter]
        IRisk[IRiskPolicy]
        ILogger[ILogger]
        IExec[IOrderExecutor]
    end

    EA --> ES
    EA --> MR & BA & JL & RP & OM & PT

    ES --> IManifest & IExec & IRisk
    OM --> IBroker & IRisk & ILogger
    MR -.implements.-> IManifest
    BA -.implements.-> IBroker
    RP -.implements.-> IRisk
    JL -.implements.-> ILogger
    OM -.implements.-> IExec
```

**Note:** No `PivotEngine`, `ADREngine`, or `LiquidityZoneEngine` in MQL5 V1.

---

## 9. Runtime-Specific Notes

### 9.1 Python

| Practice | Rule |
|----------|------|
| Type hints | Required on all public interfaces |
| Protocol classes | Use `typing.Protocol` for port definitions |
| Dataclasses | Use `@dataclass(frozen=True)` for value objects |
| Pydantic | Experiment config validation only — not domain entities |
| Static methods | Prohibited in domain/application — use module functions or instance methods |
| Global state | Prohibited except in `composition_root.py` |
| `import` direction | `domain/` imports nothing from project. `application/` imports `domain/` and ports. `adapters/` imports all. |

### 9.2 MQL5

| Practice | Rule |
|----------|------|
| Interface simulation | Abstract base classes with virtual methods + `= NULL` default in MQL5 |
| One class per file | Each `.mqh` contains exactly one class |
| Include guards | Required on every header |
| Global variables | Prohibited except `LPR_EA.mq5` orchestrator state |
| `OnTick` | Delegates to use case — max 10 lines |
| Broker API calls | Only in `MT5BrokerAdapter.mqh` |
| JSON parsing | Only in `ManifestReader.mqh` |

### 9.3 Cross-Runtime Contract

Domain logic lives in **Python only (V1)**. The contract between runtimes is the **Promoted Manifest**, not duplicated code:

```
Manifest {
    experiment_id, checksum, promotion_status,
    session_date, symbol,
    pivot, adr,
    upper_zone: { center, upper, lower },
    lower_zone: { center, upper, lower },
    buy_limit_price, sell_limit_price,
    stop_loss, take_profit, order_ttl,
    parameters_snapshot
}
```

Both runtimes validate manifest against schema. MQL5 never recomputes these values in V1.

---

## 10. Module Review Checklist

**Required first:** Complete the six [Review Checklist](REVIEW-CHECKLIST.md) questions (RC-01–RC-06) in the PR description.

**Then apply** this technical checklist for each new or modified module:

Every new or modified module must pass this checklist before merge.

### SRP & Cohesion

- [ ] Module has exactly one stated responsibility (documented in module docstring)
- [ ] All methods serve that responsibility
- [ ] Module would change for only one category of requirement change

### Coupling

- [ ] No imports from outer architecture rings (domain especially)
- [ ] Dependencies are interfaces, not concrete classes (except composition root)
- [ ] No global state, no direct framework calls outside adapter layer
- [ ] Module is testable with ≤ 3 mock dependencies

### SOLID

- [ ] **S** — Single reason to change confirmed
- [ ] **O** — Extension via new implementation, not modification of existing code
- [ ] **L** — All interface implementations pass contract tests
- [ ] **I** — Interface is focused; no unused methods forced on implementers
- [ ] **D** — High-level module depends on abstraction; concretion at composition root

### Clean Architecture

- [ ] Module resides in correct ring (domain / application / adapter / framework)
- [ ] Dependency direction points inward
- [ ] No business logic in adapter layer

### God Class

- [ ] Module ≤ size limit for its type (Section 7.3)
- [ ] Class name is specific (no `Manager`, `Handler`, `Util` without domain prefix)
- [ ] ≤ 5 injected dependencies
- [ ] No method that belongs to a different module's responsibility

### Patterns

- [ ] Pattern used is documented in module docstring (if non-obvious)
- [ ] Pattern solves a stated problem — not applied decoratively
- [ ] No Singleton, Service Locator, EventBus, or Active Record

### Extensibility (see EXTENSIBILITY-CONTRACT.md, INTERFACE-FREEZE-POLICY.md, SCOPE-DISCIPLINE.md)

- [ ] Change adds capability — does not rewrite core module
- [ ] Frozen port file unchanged (unless ADR approved)
- [ ] Extension uses Mechanism 1–4: new implementation, optional method, adapter, or decorator
- [ ] No required methods added to frozen port
- [ ] No deferred features before their milestone (SD-01)
- [ ] No placeholder classes, stubs, or partial AI (SD-05, SD-06)
- [ ] No unfinished/unwired modules (SD-07)
- [ ] Prior milestone tests pass unchanged
- [ ] If breaking change: ADR approved with all four mechanisms explicitly rejected

---

## 11. Interface Stability & Extension

Port interfaces are **frozen** when their introducing milestone completes. Full policy: [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md).

### 11.1 Freeze Rule

> Once accepted during a milestone, an interface becomes frozen. Extend only through: **new implementations**, **optional methods**, **adapters**, **decorators**. Never modify existing contracts unless absolutely necessary.

### 11.2 Frozen After Milestone

| Port | Frozen After | Extension Mechanisms |
|------|--------------|---------------------|
| `IPivotCalculator`, `IADRCalculator`, `ILiquidityZoneCalculator` | M1 | New implementation; decorator for caching |
| `IStrategy` | M3 | New implementation (`H002Strategy`); `IFilter` sibling port; logging decorator |
| `IBacktestSink`, `IFillModel` | M3 | New implementation; framework adapter; metrics decorator |
| `IBarRepository` | M2 | New implementation (Postgres); format adapter |
| `IExperimentRepository` | M4 | New implementation (Postgres); migration adapter |
| `IOptimizer` | M5 | New implementation (`BayesianOptimizer`) |
| `IValidationGate` | M6 | New implementation (`MonteCarloGate`); timing decorator |
| `IOrderExecutor`, `IBrokerAdapter` | M7 | New implementation; retry decorator |
| `IManifestReader`, `IManifestWriter` | M7 | Version adapter (v1/v1.1); checksum decorator |

### 11.3 Extension Rules for Modules

```
ALLOWED — Four Mechanisms:
  1. New implementation:  DailyPivotReversalStrategy + H002Strategy
  2. Optional methods:    OrderIntent + optional metadata field
                          IFilter as sibling port (not method on IStrategy)
  3. Adapter:             NautilusTraderAdapter(IBacktestSink)
  4. Decorator:           LoggingStrategyDecorator(IStrategy)

NEVER (without ADR):
  modify IStrategy.on_bar() signature
  rename OrderIntent.price
  rewrite PivotEngine.compute() output format
  merge RunBacktest into RunOptimization
  add required method to frozen port
```

---

## Appendix A: Port Interface Summary

| Port | Methods | Implementations |
|------|---------|-----------------|
| `IPivotCalculator` | `compute(prior) → Result[Price]` | `PivotEngine` |
| `IADRCalculator` | `compute(bars, config) → Result[AdaptiveADR]` | `ADREngine` |
| `ILiquidityZoneCalculator` | `compute(pivot, adr, config) → Result[Zones]` | `LiquidityZoneEngine` |
| `IStrategy` | `on_session_open()`, `on_bar()`, `get_intents()` | `DailyPivotReversalStrategy` |
| `IBacktestSink` | `on_bar()`, `submit_limit()`, `cancel_all()` | `SimAdapter` |
| `IFillModel` | `should_fill(order, bar) → bool` | `PenetrationFill`, `TouchFill` |
| `IFrictionModel` | `apply(trade) → Trade` | `SpreadFriction` |
| `IBarRepository` | `get_bars(...)`, `get_daily_bars(...)` | `ParquetBarRepository` |
| `IExperimentRepository` | `save()`, `find_by_*()`, `get_promoted()` | `SQLiteExperimentRepository` |
| `IRiskPolicy` | `evaluate(intent, portfolio) → RiskDecision` | `RiskPolicy` |
| `IRiskRule` | `check(intent, portfolio) → Pass\|Reject` | `MaxPendingOrdersRule`, etc. |
| `IValidationGate` | `evaluate(result) → GateResult` | `MinTradesGate`, etc. |
| `IOptimizer` | `search(space, objective) → SearchResult` | `RandomSearchOptimizer` |
| `IOrderExecutor` | `submit()`, `cancel()`, `get_pending()` | `OrderManager`, `MQL5ExecAdapter` |
| `IBrokerAdapter` | `place_limit()`, `cancel()`, `get_positions()` | `MT5BrokerAdapter` |
| `IManifestReader` | `read(path) → Result[Manifest]` | `ManifestReader` |
| `IManifestWriter` | `write(manifest, path) → Result[None]` | `JsonManifestWriter` |
| `ILogger` | `log(entry: LogEntry) → None` | `JsonLogger`, `FileLogger` |
| `IClock` | `now() → datetime` | `SystemClock`, `SimulatedClock` |

---

## Appendix B: Related Documents

| Document | Relationship |
|----------|--------------|
| [SRS.md](../SRS.md) | Functional requirements this design satisfies |
| [DESIGN-DECISIONS.md](DESIGN-DECISIONS.md) | Decision rationale; DD-008 superseded by manifest pattern for V1 |
| [ARCHITECTURE-REVIEW.md](ARCHITECTURE-REVIEW.md) | Adversarial review that informed this module design |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial module design with SOLID and Clean Architecture |

---

*End of Module Design Document*
