# LPR Framework — M0 Bootstrap Report

| Field | Value |
|-------|-------|
| **Document ID** | LPR-BOOT-001 |
| **Version** | 1.1.0 |
| **Status** | Accepted |
| **Date** | 2026-07-26 |
| **Milestone** | M0 — Foundation |
| **Author** | LPR Architecture Team |

---

## Executive Summary

M0 bootstrap establishes the **permanent software foundation** for the Liquidity Pivot Reversal Framework. This phase delivers:

- Clean Architecture folder structure aligned with [`DEPENDENCY-RULES.md`](../architecture/DEPENDENCY-RULES.md)
- **35 port interfaces** (Protocol contracts — no implementations)
- **18 domain value objects**, **11 enumerations**, **6 configuration structs**
- Compilable Python package (`pip install -e`, `pytest`, `lpr validate-config`)
- Compilable MQL5 EA skeleton (no `OrderSend`, no domain engines)
- H001 hypothesis contract with sub-claims H001-a/b/c/d
- Baseline experiment YAML with all parameters explicit

**No trading logic exists.** No pivot, ADR, zone, signal, or order code was written.

---

## 1. Bootstrap Report

### 1.1 Phase Objectives

| Objective | Status |
|-----------|--------|
| Professional folder structure | ✅ |
| Module separation (Core → Platform) | ✅ |
| Interface-only ports | ✅ |
| Domain object definitions | ✅ |
| Configuration model | ✅ |
| Documentation & policies | ✅ |
| Compilable Python + MQL5 skeleton | ✅ |
| M0 acceptance tests (T1–T4) | ✅ |

### 1.2 What Was Created

| Category | Count | Location |
|----------|-------|----------|
| Port interfaces | 35 | `research/lpr/domain/ports/` |
| Value objects | 18 | `research/lpr/domain/value_objects.py` |
| Enums | 11 | `research/lpr/domain/enums.py` |
| Config structs | 6 | `research/lpr/domain/configuration.py` |
| Python packages | 12 | `research/lpr/*` |
| MQL5 includes | 4 | `execution/mql5/Include/LPR/` |
| Config files | 5 | `config/` |
| JSON schemas | 2 | `schemas/` |
| M0 tests | 4 test classes | `research/tests/test_m0_bootstrap.py` |

### 1.3 What Was Explicitly NOT Created

Per bootstrap strict rules and [SCOPE-DISCIPLINE.md](../architecture/SCOPE-DISCIPLINE.md) SD-05:

- PivotEngine, ADREngine, LiquidityZoneEngine
- Backtest engine, fill models, optimizers
- Strategy implementations, signal generation logic
- SQLite/Parquet repositories
- MT5 `OrderSend` or live trading paths
- Placeholder classes with `NotImplementedError` or fake returns

### 1.4 Bootstrap Acceptance Criteria

| Criterion | Evidence |
|-----------|----------|
| Project compiles | `pip install -e ".[dev]"` + `pytest` PASS |
| No trading logic | Grep: no pivot/ADR formulas in codebase |
| No duplicated responsibility | One port per concern (ISP) |
| Every module has clear purpose | See §3 Module Description |
| All interfaces documented | Google-style docstrings on every Protocol |
| Folder structure finalized | See §2 Folder Tree |
| Architecture documented | This report + ARCHITECTURE.md |
| Dependency flow documented | See §6 Dependency Diagram |
| Future milestones extend without bootstrap rewrite | Additive modules per §9 |

---

## 2. Folder Tree

```
sweethome/
├── README.md
├── .gitignore
│
├── docs/
│   ├── SRS.md
│   ├── MISSION.md
│   ├── RISK-REGISTER.md
│   ├── bootstrap/
│   │   └── BOOTSTRAP-REPORT.md          ← this document
│   ├── hypotheses/
│   │   └── H001-daily-pivot-reversal.md
│   ├── architecture/                    ← binding policies
│   ├── adr/
│   └── decisions/
│
├── config/
│   ├── experiments/
│   │   └── H001-baseline.yaml
│   ├── environments/
│   │   ├── research.default.yaml
│   │   ├── backtest.default.yaml
│   │   └── live.default.yaml
│   └── symbols/
│       └── EURUSD.yaml
│
├── schemas/
│   ├── parameters/
│   │   └── lpr-v1.schema.json
│   └── events/
│       └── session-manifest.schema.json
│
├── core/
│   └── formulas/                        ← M1: pivot.md, adr.md (planned)
│
├── research/
│   ├── pyproject.toml
│   ├── lpr/
│   │   ├── __init__.py
│   │   ├── core/                        ← Result, ErrorCode
│   │   ├── domain/
│   │   │   ├── enums.py
│   │   │   ├── value_objects.py
│   │   │   ├── configuration.py
│   │   │   └── ports/                   ← all interfaces
│   │   ├── application/                 ← use cases (M2+)
│   │   ├── infrastructure/
│   │   │   ├── experiment_config.py
│   │   │   └── config_loader.py
│   │   ├── platform/                    ← adapters (M7+)
│   │   ├── research/                    ← studies (M2+)
│   │   ├── statistics/                  ← metrics (M4+)
│   │   ├── optimization/                ← search (M5+)
│   │   ├── validation/                  ← gates (M6+)
│   │   ├── utilities/
│   │   └── cli/
│   │       ├── main.py
│   │       └── composition_root.py
│   └── tests/
│       └── test_m0_bootstrap.py
│
├── execution/
│   └── mql5/
│       ├── Experts/
│       │   └── LPR_EA.mq5
│       └── Include/LPR/
│           ├── Core/
│           │   ├── Version.mqh
│           │   └── Types.mqh
│           └── Ports/
│               ├── IStrategy.mqh
│               └── IPlatformAdapter.mqh
│
├── datasets/manifests/.gitkeep
├── results/experiments/.gitkeep
└── tools/                               ← planned
```

---

## 3. Module Description

| Module | Package Path | Responsibility | M0 Contents |
|--------|--------------|----------------|-------------|
| **Core** | `lpr.core` | Shared Result/Error primitives | `Result`, `DomainError`, `ErrorCode` |
| **Domain** | `lpr.domain` | Value objects, enums, ports | Types only — no engines |
| **Application** | `lpr.application` | Use case orchestration | Empty package (M2+) |
| **Infrastructure** | `lpr.infrastructure` | Config I/O, persistence adapters | Pydantic model + YAML loader |
| **Platform** | `lpr.platform` | Broker/runtime bindings | Empty package (M7+) |
| **Research** | `lpr.research` | Reversal studies, reports | Empty package (M2+) |
| **Statistics** | `lpr.statistics` | Metrics aggregation | Re-exports `IStatisticsCollector` |
| **Optimization** | `lpr.optimization` | Parameter search | Re-exports `IOptimizer` |
| **Validation** | `lpr.validation` | Promotion gates | Re-exports `IValidationGate` |
| **Utilities** | `lpr.utilities` | Cross-cutting helpers | Empty (keep minimal) |
| **CLI** | `lpr.cli` | Composition root + commands | `validate-config` |
| **Configuration** | `config/`, `schemas/` | External YAML/JSON | Baseline H001 + schemas |
| **Documentation** | `docs/` | Policies, SRS, hypotheses | Existing + bootstrap |
| **Tests** | `research/tests/` | Milestone regression | M0-T1–T4 |
| **MQL5 Execution** | `execution/mql5/` | Compilable EA skeleton | Types + port headers |

---

## 4. Interface List

All interfaces live in `research/lpr/domain/ports/`. Implementations are added in later milestones only.

| Interface | File | Purpose | Default Impl (future) |
|-----------|------|---------|----------------------|
| `IClock` | `clock.py` | Time source | `SystemClock`, `SimulatedClock` (M3) |
| `ILogger` | `logging.py` | Structured logging | `JsonLogger` (M0+) |
| `IPivotProvider` | `pivot.py` | Daily pivot | `PivotEngine` (M1) — alias `IPivotCalculator` |
| `IADRProvider` | `pivot.py` | Adaptive ADR | `ADREngine` (M1) — alias `IADRCalculator` |
| `ILiquidityZoneCalculator` | `pivot.py` | Zone geometry | `LiquidityZoneEngine` (M1) |
| `IStrategy` | `strategy.py` | Strategy lifecycle | `DailyPivotReversalStrategy` (M3) |
| `ISignalGenerator` | `strategy.py` | Raw signal emission | Strategy component (M3) |
| `IRiskManager` | `risk.py` | Risk facade | `RiskManager` (M3) |
| `IRiskPolicy` | `risk.py` | Composable policy | `RiskPolicy` (M3) |
| `IRiskRule` | `risk.py` | Single rule | `MaxSpreadRule`, etc. (M3) |
| `ITradeExecutor` | `execution.py` | Order submission | `SimExecutor` (M3), MQL5 (M7) — alias `IOrderExecutor` |
| `IOrderRepository` | `execution.py` | Order persistence | SQLite adapter (M4) |
| `IMarketDataProvider` | `market_data.py` | Live quotes | MT5 adapter (M7) |
| `IBarRepository` | `market_data.py` | Bar history | `ParquetBarRepository` (M2) |
| `IBacktestSink` | `backtest.py` | Simulation sink | `SimAdapter` (M3) |
| `IFillModel` | `backtest.py` | Fill eligibility | `PenetrationFill` (M3) |
| `IFrictionModel` | `backtest.py` | Spread/slippage | `SpreadFriction` (M3) |
| `IStatisticsCollector` | `statistics.py` | Metrics | `MetricsCollector` (M4) |
| `IExperimentRepository` | `experiment.py` | Experiment registry | `SQLiteExperimentRepository` (M4) |
| `IOptimizer` | `optimization.py` | Parameter search | `GridSearchOptimizer` (M5) |
| `IOptimizationProvider` | `optimization.py` | Optimizer factory | Composition root (M5) |
| `IValidationGate` | `validation.py` | Promotion gate | Gate plugins (M6) |
| `IConfigurationProvider` | `configuration.py` | Config loading | `YamlConfigurationProvider` (M0+) |
| `ISessionProvider` | `session.py` | Session boundaries | `SessionProvider` (M1) |
| `IManifestReader` | `session.py` | Read manifest | `JsonManifestReader` (M7) |
| `IManifestWriter` | `session.py` | Write manifest | `JsonManifestWriter` (M7) |
| `IBrokerAdapter` | `platform.py` | Broker API | `MT5BrokerAdapter` (M7) |
| `IPlatformAdapter` | `platform.py` | Platform lifecycle | MT5 adapter (M7) |

**Import convention:**

```python
from lpr.domain.ports import IStrategy, IPivotProvider, IBacktestSink
```

---

## 5. Domain Model

### 5.1 Value Objects

| Type | Fields (summary) | Used By |
|------|------------------|---------|
| `Price` | value, symbol, digits | All price-bearing types |
| `PivotLevel` | date, symbol, pivot, prior H/L/C | M1 engines, H001 |
| `ADRValue` | date, symbol, value, lookback, method | M1 engines |
| `LiquidityZone` | zone_type, bounds, adr_fraction | M1, strategy |
| `SpreadInfo` | bid, ask, spread_pips | Risk, execution |
| `SessionInfo` | session_date, timezone, open/close | Session boundary |
| `MarketState` | timestamp, bid/ask, session, regime | Strategy context |
| `DailySnapshot` | session + pivot + adr + zones | Strategy input |
| `TradeSignal` | direction, strength, zone, reason | Pre-risk |
| `TradeDecision` | order_type, prices, approved | Post-risk |
| `TradeResult` | entry/exit, pnl, r_multiple | Statistics |
| `RiskProfile` | drawdown, spread, order caps | Risk engine |
| `StrategyContext` | snapshot + market + risk + params | `IStrategy` |
| `ExperimentResult` | metrics, status, trade_count | Registry |
| `ValidationResult` | gate_id, status, threshold | M6 pipeline |

### 5.2 Enumerations

`OrderType`, `TradeDirection`, `SignalStrength`, `ZoneType`, `ValidationStatus`, `MarketRegime`, `TradeSession`, `ExperimentStatus`, `LogLevel`

### 5.3 Configuration Structs

`StrategyConfiguration`, `RiskConfiguration`, `ResearchConfiguration`, `OptimizationConfiguration`, `LoggingConfiguration`, `PlatformConfiguration`

Runtime experiment validation uses Pydantic `ExperimentConfigModel` in infrastructure (YAML → typed config).

---

## 6. Dependency Diagram

### 6.1 Clean Architecture Rings

```mermaid
flowchart TB
    subgraph Frameworks["Frameworks & Drivers"]
        YAML[YAML Files]
        MT5[MT5 Terminal]
        Parquet[Parquet / SQLite]
    end

    subgraph Adapters["Interface Adapters — M2+"]
        ConfigLoader[config_loader]
        SimAdapter[SimAdapter M3]
        MT5Adapter[MT5 Adapter M7]
    end

    subgraph Application["Application — M2+"]
        RunBacktest[RunBacktest]
        RunOptimization[RunOptimization]
        ValidateExp[ValidateExperiment]
    end

    subgraph Domain["Domain — M0 types, M1+ engines"]
        VO[value_objects]
        Ports[ports Protocols]
        Engines[Pivot/ADR/Zone M1+]
    end

    YAML --> ConfigLoader
    ConfigLoader --> Application
    Application --> Ports
    Application --> Engines
    Engines --> VO
    SimAdapter --> Ports
    MT5Adapter --> Ports
    Parquet --> Adapters
    MT5 --> MT5Adapter
```

### 6.2 Dependency Rules (Binding)

```
OUTER → may depend on → INNER   ✅
INNER → depends on    → OUTER   ❌ merge blocker
```

| Layer | May Import |
|-------|------------|
| Domain | stdlib, typing, other domain |
| Application | domain, ports |
| Infrastructure | domain, pydantic, yaml |
| CLI / Composition Root | all layers (wiring only) |

Full matrix: [`DEPENDENCY-RULES.md`](../architecture/DEPENDENCY-RULES.md)

### 6.3 Single-Brain, Dual-Adapter (ADR-001)

```
Python Domain + Application  =  Single Brain (computes all levels)
        │
        ├── SimAdapter        (backtest — M3)
        └── MQL5 ExecAdapter  (reads manifest — M7, no pivot math)
```

---

## 7. Development Notes

### 7.1 Naming Convention

| Element | Convention | Example |
|---------|------------|---------|
| Hypothesis ID | `H` + zero-padded number | `H001` |
| Experiment ID | `EXP-` + descriptor | `EXP-H001-BASELINE-001` |
| ADR ID | `ADR-` + number | `ADR-001` |
| Decision Log ID | `DECISION-` + number | `DECISION-014` |
| Python packages | snake_case | `daily_pivot_reversal_v1` |
| Python classes | PascalCase | `ExperimentConfigModel` |
| Port interfaces | `I` + PascalCase | `IStrategy` |
| Parameters | snake_case | `zone_offset_adr_fraction` |
| MQL5 includes | `LPR/Module/File.mqh` | `LPR/Core/Types.mqh` |
| MQL5 guards | `LPR_MODULE_FILE_MQH` | — |

Full reference: [SRS §04](../SRS.md#04-terminology)

### 7.2 Coding Standard

Binding rules: [SRS §08.3](../SRS.md#083-coding-standards), [NEVER-RULES.md](../architecture/NEVER-RULES.md)

| Rule | Standard |
|------|----------|
| Python | 3.11+, Black, Ruff, mypy strict on domain |
| MQL5 | One class per `.mqh`, include guards, no globals except EA state |
| Max function length | 50 lines (guideline) |
| Max file length | 400 lines (guideline) |
| Docstrings | Google style on public APIs |
| No magic numbers | All tunables in YAML/schema (CP-03, NV-01) |

### 7.3 Error Handling Policy

| Layer | Pattern |
|-------|---------|
| Domain/Application contracts | `Result[T]` with `DomainError` — no bare exceptions across boundaries |
| Infrastructure | Catch I/O errors → map to `ErrorCode` |
| CLI | Print `[CODE]: message` to stderr; exit 1 on failure |

Codes at M0: `CONFIG_INVALID_YAML`, `CONFIG_VALIDATION_ERROR`, `CONFIG_FILE_NOT_FOUND`

Full policy: [SRS §08.4](../SRS.md#084-error-handling-strategy)

### 7.4 Logging Policy

- Structured JSON logs in Python (M0+: define `ILogger` port; implement in M1 infrastructure)
- Every run tagged with `experiment_id`
- DecisionRecords are specialized log events (M2+) — not debug printf

Full policy: [SRS §08.5](../SRS.md#085-logging-strategy)

### 7.5 Configuration Policy

Hierarchy: `schemas/` → `config/environments/` → `config/symbols/` → `config/experiments/`

- All H001 parameters explicit in YAML (M0-T2)
- Pydantic validates on load — no silent defaults in Python for trading params
- Parameter changes require [Decision Log](../decisions/README.md) entry before promotion

### 7.6 Documentation Policy

| Change Type | Document |
|-------------|----------|
| Architecture | ADR in `docs/adr/` |
| Strategy parameter | Decision Log in `docs/decisions/` |
| New risk | `RISK-REGISTER.md` |
| Milestone complete | `results/milestones/Mx-signoff.yaml` |

Every PR: [Review Checklist RC-01–RC-06](../architecture/REVIEW-CHECKLIST.md)

### 7.7 Testing Policy

| Level | Location | M0 |
|-------|----------|-----|
| Unit | `research/tests/unit/` | M0 bootstrap tests |
| Integration | `research/tests/integration/` | M2+ |
| Regression | Full suite per milestone | MT-04 |

M0 tests: T1 config errors, T2 completeness, T3 imports, T4 hypothesis doc

Full policy: [MILESTONE-TEST-POLICY.md](../architecture/MILESTONE-TEST-POLICY.md)

### 7.8 Engineering Priority

Correctness → Reproducibility → Testability → Maintainability → Performance → **Profitability last**

[EPO-01–EPO-07](../architecture/ENGINEERING-PRIORITY.md)

---

## 8. Risks

| ID | Risk | Impact | Mitigation (bootstrap) |
|----|------|--------|------------------------|
| RR-007 | Research/execution drift | Live wrong prices | ADR-001 Single-Brain; MQL5 has no pivot math at M0 |
| RR-004 | Overfitting | False live edge | Decision Log + validation gates reserved in ports |
| RR-009 | Session boundary wrong | Bad levels | `ISessionProvider` port defined; ADR-002 planned |
| ARC-01 | Folder restructure later | Massive refactor | Rings match MODULE-DESIGN from day one |
| ARC-02 | Fat interfaces | God classes | ISP — 27 focused ports |
| ARC-03 | Placeholder stubs | False progress | SD-05 enforced — Protocols only, no `NotImplementedError` |
| ARC-04 | Implicit defaults | Hidden params | Pydantic `extra=forbid`; M0-T2 test |

Full register: [RISK-REGISTER.md](../RISK-REGISTER.md)

---

## 9. Future Extension Points

| Milestone | Add Module | Touch Bootstrap? |
|-----------|------------|------------------|
| **M1** | `PivotEngine`, `ADREngine`, `LiquidityZoneEngine` | No — implements existing ports |
| **M2** | `ParquetBarRepository`, reversal study use case | No — new adapter + use case |
| **M3** | `SimAdapter`, `IStrategy` impl, `RunBacktest` | No — wire in composition root |
| **M4** | `SQLiteExperimentRepository`, metrics | No |
| **M5** | `IOptimizer` implementations | No |
| **M6** | `IValidationGate` plugins, walk-forward | No |
| **M7** | MQL5 ExecAdapter, manifest I/O | No — extend MQL5 Includes only |
| **M8** | Report generator, H001 verdict | No |
| **V2+** | `IFeatureProvider`, AI modules, multi-symbol | Add new ports — never modify frozen ones |

**Extension mechanisms** (never modify frozen ports):

1. New implementation of existing port
2. New sibling port (e.g. `IFeatureProvider`)
3. Registry entry at composition root
4. Optional manifest/schema fields with defaults

See [EXTENSIBILITY-CONTRACT.md](../architecture/EXTENSIBILITY-CONTRACT.md)

---

## Verification Commands

```bash
cd research
pip install -e ".[dev]"
pytest -v
lpr validate-config ../config/experiments/H001-baseline.yaml
python -c "from lpr.domain.ports import IStrategy; print('OK')"
```

---

## Sign-Off Checklist (M0)

- [x] Repository scaffold matches Clean Architecture
- [x] Port interfaces defined and documented
- [x] Domain value objects and enums defined
- [x] H001 hypothesis with H001-a/b/c/d pass/fail criteria
- [x] Baseline experiment YAML complete
- [x] M0-T1–T4 tests implemented
- [x] No trading logic in codebase
- [x] Bootstrap report published
- [ ] `results/milestones/M0-signoff.yaml` (human sign-off)

---

## 10. Longevity Self-Review

Binding reference: [`LONGEVITY-PRINCIPLES.md`](../architecture/LONGEVITY-PRINCIPLES.md)

| Question | Result | Mechanism Added (v1.1.0) |
|----------|--------|--------------------------|
| 100 future strategies? | **Yes** | `IStrategyRegistry`, `StrategyMetadata`, `strategies/` plugin layout |
| Multiple brokers? | **Yes** | `IBrokerRegistry`, `BrokerIdentity`, `BrokerVendor` enum |
| MT5 today, other platform tomorrow? | **Yes** | `IPlatformAdapter`, `IExecutionAdapter`, `ExecutionPlatform` enum |
| AI without Domain changes? | **Yes** | `IFeatureProvider`, `IFilter`, `FeatureVector` value object |
| New strategies without editing existing? | **Yes** | `IStrategy.strategy_id`; registry-only registration |
| Survive 5 years / 100k LOC? | **Yes** | Replaceability matrix; frozen ports; `PluginRegistries` in composition root |

**Initial M0 (v1.0.0) gap:** Registry ports and AI/feature isolation were documented in ARCHITECTURE.md but not yet in code. **Closed in v1.1.0** before sign-off.

---

*End of M0 Bootstrap Report*
