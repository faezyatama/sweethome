# LPR Framework — System Architecture

| Field | Value |
|-------|-------|
| **Document ID** | LPR-ARCH-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-25 |
| **Parent Document** | [SRS.md](../SRS.md) |

---

## Purpose

This document defines the **canonical system architecture** for the Liquidity Pivot Reversal Framework.

**Project mission:** [Develop a statistically validated quantitative trading framework](MISSION.md) — decisions must be explainable, reproducible, measurable, and continuously improvable through research. Short-term profit maximization is not the objective.

Its primary architectural objective is to **avoid large-scale refactoring** by designing every layer for extension from day one.

**Architectural goal:**

> Future milestones introduce **new modules** — they do not modify existing ones. Every new feature **plugs into** the existing architecture through stable interfaces.

**Governing principle:** [Built Once. Extended Forever.](EXTENSIBILITY-CONTRACT.md)

---

## Table of Contents

1. [Architectural North Star](#1-architectural-north-star)
2. [Four Pillars](#2-four-pillars)
3. [System Topology](#3-system-topology)
4. [Plugin Architecture](#4-plugin-architecture)
5. [Port Registry](#5-port-registry)
6. [Milestone Extension Model](#6-milestone-extension-model)
7. [Feature Integration Guide](#7-feature-integration-guide)
8. [Anti-Refactoring Guarantees](#8-anti-refactoring-guarantees)
9. [Decision Priority Framework](#9-decision-priority-framework)
10. [Related Documents](#10-related-documents)

---

## 1. Architectural North Star

> **Correctness before profitability.** The project is NOT allowed to optimize for profit before it optimizes for correctness. See [ENGINEERING-PRIORITY.md](ENGINEERING-PRIORITY.md).

Large-scale refactoring is a project failure mode. It indicates incorrect initial boundaries, unstable contracts, or conflated responsibilities. LPR architecture prevents this by enforcing:

| Priority | Rule |
|----------|------|
| 1 | **Stable interfaces** outlive implementations |
| 2 | **Extensible modules** accept new behavior without modification |
| 3 | **Replaceable implementations** swap at composition root only |
| 4 | **Testable components** verify contracts in isolation |
| 5 | **New modules, not modified modules** for every milestone |
| 6 | **Plug-in, not patch-in** for every new feature |

When a design choice trades refactoring risk against short-term convenience, **always choose the option that preserves stable interfaces**.

---

## 2. Four Pillars

### Pillar 1: Stable Interfaces

**Definition:** Port interfaces are permanent contracts between architecture layers. Once published, signatures, return types, and documented semantics do not change.

**Why:** Unstable interfaces force every dependent module to change simultaneously — the definition of large-scale refactoring.

**Implementation:**

```
Domain          →  publishes nothing (pure logic)
Application     →  depends on Port interfaces only
Ports           →  frozen after introducing milestone
Adapters        →  implement Ports; swappable
CompositionRoot →  wires Port → Implementation
```

**Rules:**

- Ports defined in M0 as stubs; **frozen when introducing milestone completes** (first implementation + contract tests pass)
- New capability → new implementation, adapter, decorator, or sibling Port — **not modified frozen Port**
- Value objects extended via optional fields with defaults (Mechanism 2A)
- Manifest schema v1 fields are permanent

**Four extension mechanisms:** See [INTERFACE-FREEZE-POLICY.md §3](INTERFACE-FREEZE-POLICY.md#3-four-permitted-extension-mechanisms)

**Verification:** Golden contract tests — all implementations (including new) pass identical contract suite.

**Detailed rules:** [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md)

---

### Pillar 2: Extensible Modules

**Definition:** Each module has one responsibility and exposes extension points — registries, composable pipelines, strategy slots — so new behavior attaches without editing the module's source.

**Why:** Modules that require modification for every new feature become merge conflict hotspots and regression vectors.

**Implementation:**

| Module | Extension Mechanism | Example Extension |
|--------|--------------------|--------------------|
| `ValidationPipeline` | Composable `IValidationGate` list | Add `MonteCarloGate` — pipeline unchanged |
| `RiskPolicy` | Composable `IRiskRule` list | Add `MaxCorrelationRule` — policy unchanged |
| `RunOptimization` | Injected `IOptimizer` | Add `BayesianOptimizer` — use case unchanged |
| `RunBacktest` | Injected `IStrategy` + `IBacktestSink` | Add `H002Strategy` — use case unchanged |
| `StrategyFactory` | Registry map at composition root | Register new strategy ID — factory unchanged |
| `ComputeMetrics` | Independent metric functions | Add `ulcer_index()` — existing metrics unchanged |

**Rules:**

- Modules accept behavior via constructor injection — not internal `if/else` on feature flags
- No module contains a switch statement on strategy type, optimizer type, or gate type
- Feature selection happens at composition root via registry/factory

**Verification:** Adding a new strategy/optimizer/gate requires zero edits to use case modules.

---

### Pillar 3: Replaceable Implementations

**Definition:** Any concrete class implementing a Port can be swapped for an alternative implementation without changing any consumer code.

**Why:** Technology choices (SQLite → Postgres, SimAdapter → NautilusTrader adapter, penetration fill → volume fill) must not cascade into application-layer rewrites.

**Implementation:**

```
Composition Root (only place that changes):

  # M4 — SQLite
  repo: IExperimentRepository = SQLiteExperimentRepository(db_path)

  # V3 — Postgres (swap implementation, port unchanged)
  repo: IExperimentRepository = PostgresExperimentRepository(dsn)

  # Use cases never import SQLite or Postgres
  RunOptimization(experiment_repo=repo)  # unchanged
```

**Swap pairs (designed from M0):**

| Port | V1 Implementation | Future Replacement |
|------|-------------------|-------------------|
| `IBarRepository` | `ParquetBarRepository` | `MT5LiveBarRepository`, `TickParquetRepository` |
| `IExperimentRepository` | `SQLiteExperimentRepository` | `PostgresExperimentRepository` |
| `IBacktestSink` | `SimAdapter` | `NautilusTraderAdapter` |
| `IFillModel` | `PenetrationFill` | `VolumeFill`, `QueuePositionFill` |
| `IOptimizer` | `RandomSearchOptimizer` | `BayesianOptimizer` |
| `IOrderExecutor` | `SimAdapter` (backtest) | `MQL5ExecAdapter` (live) |
| `IClock` | `SimulatedClock` | `SystemClock` |
| `ILogger` | `JsonLogger` | `DatadogLogger` |

**Rules:**

- Consumers depend on Port type annotations only
- Implementations are never imported outside composition root and adapter layer
- Two implementations of same Port must pass identical contract tests

**Verification:** Contract test suite run against all implementations of each Port.

---

### Pillar 4: Testable Components

**Definition:** Every module is testable in isolation with explicit inputs, explicit outputs, and ≤ 3 mock dependencies.

**Why:** Untestable modules hide regressions until integration — when fixing them requires refactoring multiple layers simultaneously.

**Implementation:**

| Layer | Test Type | Mock Boundaries |
|-------|-----------|-----------------|
| Domain engines | Unit — pure functions, table-driven | No mocks needed |
| Use cases | Unit — mock Ports | Mock `IStrategy`, `IBacktestSink`, `IBarRepository` |
| Adapters | Integration — real I/O, fixture data | Test against real Parquet/SQLite files |
| Contract | Cross-implementation | All `IFillModel` impls pass same fill tests |
| Golden | End-to-end reproducibility | Fixed config + data → fixed output forever |

**Rules:**

- Domain modules: zero mocks, zero I/O
- Use cases: mock Ports only — never mock domain objects
- If a test requires > 3 mocks, the module under test has too many responsibilities — split it
- Golden fixtures are permanent — new milestones add fixtures, never modify existing ones

**Verification:** MODULE-DESIGN.md Section 10 checklist + golden test CI gate.

---

## 3. System Topology

### 3.1 Single-Brain, Dual-Adapter Model

```
                         ┌─────────────────────────────┐
                         │         DOMAIN              │
                         │  Pivot │ ADR │ Zones │ VOs  │
                         └──────────────┬──────────────┘
                                        │
                         ┌──────────────▼──────────────┐
                         │       APPLICATION           │
                         │  Use Cases + Port Interfaces │
                         └──────────────┬──────────────┘
                                        │
              ┌─────────────────────────┼─────────────────────────┐
              │                         │                         │
   ┌──────────▼─────────┐   ┌──────────▼──────────┐   ┌─────────▼────────┐
   │  Research Adapter  │   │    Sim Adapter      │   │   Exec Adapter   │
   │  CLI, Optimize,    │   │  Backtest, Fill,    │   │  MQL5 OMS,       │
   │  Validate, Report  │   │  Friction           │   │  Manifest Reader │
   └──────────┬─────────┘   └──────────┬──────────┘   └─────────┬────────┘
              │                         │                         │
   ┌──────────▼─────────────────────────▼─────────────────────────▼────────┐
   │                         DATA & FRAMEWORKS                           │
   │              Parquet │ SQLite │ Manifest Files │ MT5 Terminal         │
   └───────────────────────────────────────────────────────────────────────┘
```

**Boundary invariant:** Domain and Application layers contain **zero** framework imports. All framework coupling lives in Adapters — the only replaceable outer ring.

### 3.2 Dependency Flow

```
Frameworks  →  Adapters  →  Application  →  Domain
   ↑              ↑              ↑             (center)
   │              │              │
 replaceable   replaceable    stable use cases
                               stable ports
```

**Nothing points outward from Domain.** This single rule prevents the majority of large-scale refactors.

**Domain forbidden knowledge:** MQL5 · MT5 · SQLite · CSV · Telegram · UI · Optimization · AI · Broker APIs — [DEPENDENCY-RULES.md §3](DEPENDENCY-RULES.md#3-domain-isolation--forbidden-knowledge)

---

## 4. Plugin Architecture

Every feature is a **plugin** — a new module implementing an existing Port or registering in an existing composition slot. Features never modify host modules.

### 4.1 Plugin Types

| Plugin Type | Port | Registration Point | Host Module (Unchanged) |
|-------------|------|-------------------|------------------------|
| **Strategy** | `IStrategy` | `StrategyFactory` registry | `RunBacktest`, `RunOptimization` |
| **Fill Model** | `IFillModel` | Constructor injection in `SimAdapter` | `SimAdapter` (accepts any IFillModel) |
| **Optimizer** | `IOptimizer` | Constructor injection in `RunOptimization` | `RunOptimization` |
| **Validation Gate** | `IValidationGate` | List injection in `ValidationPipeline` | `ValidateExperiment` |
| **Risk Rule** | `IRiskRule` | List injection in `RiskPolicy` | `RiskPolicy` |
| **Repository** | `IBarRepository`, `IExperimentRepository` | Composition root | All use cases |
| **Filter** | `IFilter` (M13) | Chain injection before strategy | `RunBacktest` |
| **Metric** | Pure function | Import in report generator | `ComputeMetrics` |
| **Broker Adapter** | `IBrokerAdapter` | Composition root (MQL5) | `OrderManager` |

### 4.2 Plugin Lifecycle

```mermaid
flowchart LR
    A[New Feature Request] --> B{Existing Port?}
    B -->|Yes| C[New Implementation Class]
    B -->|No| D[New Port Interface + ADR]
    D --> C
    C --> E[Contract Tests]
    E --> F[Register in Composition Root]
    F --> G[Host Modules Unchanged]
```

**Rule:** Step G is mandatory. If host modules require editing, the plugin boundary is wrong — redesign before implementing.

### 4.3 Plugin Registration (Composition Root)

```python
# composition_root.py — the ONLY file that grows with new features

STRATEGY_REGISTRY: dict[str, type[IStrategy]] = {
    "daily-pivot-reversal-v1": DailyPivotReversalStrategy,  # M3
    # "h002-momentum-v1": H002MomentumStrategy,              # M12 — add line only
}

OPTIMIZER_REGISTRY: dict[str, type[IOptimizer]] = {
    "random_search": RandomSearchOptimizer,     # M5
    "local_grid": LocalGridOptimizer,           # M5
    # "bayesian": BayesianOptimizer,             # M15 — add line only
}

def build_validation_pipeline(profile: str) -> ValidationPipeline:
    gates: list[IValidationGate] = [
        MinTradesGate(threshold=100),
        ExpectancyGate(min_value=0.0),
        MaxDrawdownGate(max_pct=25.0),
        WalkForwardGate(min_efficiency=0.5),
        # MonteCarloGate(n_simulations=1000),    # M9 — append only
    ]
    return ValidationPipeline(gates)
```

Adding a feature = adding a line to a registry or appending to a list. **No host module edits.**

---

## 5. Port Registry

Complete registry of stable interfaces. **Frozen after the milestone indicated.**

### 5.1 Domain Ports (Pure — No I/O)

| Port | Method(s) | Frozen | Default Implementation |
|------|-----------|--------|------------------------|
| `IPivotCalculator` | `compute(prior) → Result[Price]` | M1 | `PivotEngine` |
| `IADRCalculator` | `compute(bars, config) → Result[AdaptiveADR]` | M1 | `ADREngine` |
| `ILiquidityZoneCalculator` | `compute(pivot, adr, config) → Result[Zones]` | M1 | `LiquidityZoneEngine` |

### 5.2 Application Ports

| Port | Method(s) | Frozen | Plugin Implementations |
|------|-----------|--------|------------------------|
| `IStrategy` | `on_session_open`, `on_bar`, `get_intents` | M3 | `DailyPivotReversalStrategy`, future strategies |
| `IBacktestSink` | `on_bar`, `submit_limit`, `cancel_all` | M3 | `SimAdapter`, future tick adapter |
| `IFillModel` | `should_fill(order, bar) → bool` | M3 | `PenetrationFill`, `TouchFill` |
| `IFrictionModel` | `apply(trade) → Trade` | M3 | `SpreadFriction` |
| `IOptimizer` | `search(space, objective) → SearchResult` | M5 | `RandomSearchOptimizer`, `LocalGridOptimizer` |
| `IValidationGate` | `evaluate(result) → GateResult` | M6 | 4+ gate implementations |
| `IRiskPolicy` | `evaluate(intent, portfolio) → RiskDecision` | M3 | `RiskPolicy` |
| `IRiskRule` | `check(intent, portfolio) → Pass\|Reject` | M3 | Multiple rule plugins |
| `IClock` | `now() → datetime` | M3 | `SimulatedClock`, `SystemClock` |

### 5.3 Infrastructure Ports

| Port | Method(s) | Frozen | Replaceable Implementations |
|------|-----------|--------|----------------------------|
| `IBarRepository` | `get_bars(...)`, `get_daily_bars(...)` | M2 | `ParquetBarRepository`, future sources |
| `IExperimentRepository` | `save(...)`, `find_by_*`, `get_promoted` | M4 | `SQLiteExperimentRepository`, future Postgres |
| `IOrderExecutor` | `submit`, `cancel`, `get_pending` | M7 | `OrderManager` (MQL5) |
| `IBrokerAdapter` | `place_limit`, `cancel`, `get_positions` | M7 | `MT5BrokerAdapter` |
| `IManifestReader` | `read(path) → Result[Manifest]` | M7 | `JsonManifestReader` |
| `IManifestWriter` | `write(manifest, path) → Result[None]` | M7 | `JsonManifestWriter` |
| `ILogger` | `log(entry) → None` | M0 | `JsonLogger`, `FileLogger` |

### 5.4 Future Ports (Reserved — Do Not Modify Existing)

| Port | Introduced | Purpose |
|------|------------|---------|
| `IFilter` | M13 | Pre-strategy signal filtering |
| `IFeatureProvider` | V2 | Indicator/AI feature vectors |
| `ITickBacktestSink` | V2 | Tick-level simulation |
| `IRegimeClassifier` | V3 | AI regime labels |
| `IPortfolioRiskPolicy` | V3 | Multi-symbol risk |

New ports are added alongside existing ones. Existing ports are never extended with methods — if a new port is needed, create a sibling interface.

---

## 6. Milestone Extension Model

Every milestone **plugs in** new modules. No milestone **patches** existing modules.

### 6.1 Module Introduction Map

```
M0  + ports.py (stubs)
    + experiment_config.py
    + composition_root.py (skeleton)
    + session-manifest.schema.json

M1  + pivot.py          (implements IPivotCalculator)
    + adr.py            (implements IADRCalculator)
    + liquidity.py      (implements ILiquidityZoneCalculator)
    + value_objects.py

M2  + study_reversals.py     (new use case)
    + parquet_repository.py  (implements IBarRepository)

M3  + sim_adapter.py         (implements IBacktestSink)
    + penetration_fill.py    (implements IFillModel)
    + touch_fill.py          (implements IFillModel)
    + daily_pivot_strategy.py (implements IStrategy)
    + run_backtest.py        (new use case)

M4  + compute_metrics.py     (new pure module)
    + sqlite_repository.py   (implements IExperimentRepository)

M5  + random_search.py       (implements IOptimizer)
    + local_grid.py          (implements IOptimizer)
    + run_optimization.py    (new use case)

M6  + gates/*.py             (implements IValidationGate × N)
    + walk_forward.py        (new module)
    + validate_experiment.py (new use case)

M7  + generate_manifest.py   (new use case)
    + MQL5/*.mqh             (ExecAdapter modules)

M8  + report_generator.py    (new module)
    + reproduce.py           (new use case)

M9+ + monte_carlo_gate.py    (implements IValidationGate — append to pipeline)
    + h002_strategy.py       (implements IStrategy — register in factory)
    + filter.py              (implements IFilter — new port)
```

**Notice:** Every line is `+` (add). No line is `~` (modify) or `-` (remove).

### 6.2 Milestone Modification Prohibition

| Milestone | Modules That Must NOT Change |
|-----------|------------------------------|
| M1+ | All M0 port signatures |
| M2+ | All M1 domain engines |
| M3+ | All M1 domain engines, M0 ports |
| M4+ | `RunBacktest`, `SimAdapter` interface, M1 domain |
| M5+ | `IExperimentRepository` port, `ComputeMetrics` |
| M6+ | `IOptimizer` port, `RunOptimization` |
| M7+ | All M3 backtest modules, manifest v1 schema |
| M8+ | All prior modules |
| M9+ | All M0–M8 modules |

---

## 7. Feature Integration Guide

When adding any new feature, follow this sequence. **Never skip steps.**

### Step 1: Identify the Port

```
Question: Does an existing Port cover this feature?
  YES → Implement the Port (new class, new file)
  NO  → Define new Port in ports.py + ADR → then implement
```

### Step 2: Implement in Isolation

```
- New file in correct architecture ring
- Implements Port interface exactly
- Zero imports from sibling adapters
- Unit tests with ≤ 3 mocks
- Contract tests if replacing/swapping an implementation
```

### Step 3: Register at Composition Root

```
- Add to registry dict OR append to injected list
- One line change in composition_root.py
- No changes to use case modules
```

### Step 4: Verify Host Modules Unchanged

```
- git diff must show ZERO changes to:
    RunBacktest, RunOptimization, ValidateExperiment,
    PivotEngine, ADREngine, LiquidityZoneEngine,
    ValidationPipeline, RiskPolicy
- All prior milestone tests pass unchanged
- Golden fixtures pass unchanged
```

### Step 5: Document

```
- Add to Port Registry (this document §5)
- Add to Milestone Extension Map (§6)
- Update EXTENSIBILITY-CONTRACT if new Port introduced
```

### Example: Adding Monte Carlo Gate (M9)

```
1. Port: IValidationGate (exists since M6)
2. New file: gates/monte_carlo_gate.py
3. Register: append MonteCarloGate() to build_validation_pipeline() gates list
4. Verify: ValidateExperiment unchanged, all M6 tests pass
5. Document: add to §5.2 plugin table
```

**Files modified:** 2 (`monte_carlo_gate.py` new, `composition_root.py` +1 line)  
**Files NOT modified:** `ValidateExperiment`, `ValidationPipeline`, any domain module

---

## 8. Anti-Refactoring Guarantees

These structural choices specifically prevent the most common quant-platform refactors:

| Refactor Trap | Prevention Mechanism |
|---------------|---------------------|
| "Rewrite backtest when adding tick data" | `IBacktestSink` port — add `ITickBacktestSink` sibling, keep bar sink |
| "Rewrite strategy when adding filters" | `IFilter` port chain — strategy unchanged |
| "Rewrite EA when adding strategy" | `IStrategy` + manifest — MQL5 unchanged for new strategies |
| "Rewrite optimizer when adding Bayesian" | `IOptimizer` port — new class, same use case |
| "Rewrite metrics when adding new stat" | Pure functions in `ComputeMetrics` — add function, don't restructure |
| "Rewrite config when adding parameter" | Additive YAML fields with defaults |
| "Rewrite domain when fixing ADR bug" | Bug fix preserving I/O contract — same types, same determinism |
| "Rewrite everything for multi-symbol" | Symbol as parameter injected via config — not hardcoded in modules |
| "Rewrite research when adding live" | Manifest contract — Python computes, MQL5 reads |
| "Rewrite storage when scaling" | `IExperimentRepository` port — swap SQLite for Postgres |

### 8.1 Refactoring Smell Detection

If any of these occur during development, **stop and redesign** before proceeding:

| Smell | Meaning | Action |
|-------|---------|--------|
| Editing `RunBacktest` for new feature | Wrong plugin boundary | Extract Port, inject implementation |
| Adding method to existing Port | Breaking change incoming | Create new Port interface |
| Importing adapter in domain | Layer violation | Move to adapter, inject via Port |
| Test needs > 3 mocks | Module has too many responsibilities | Split module (SRP violation) |
| `if strategy_type == ...` in use case | Missing factory/registry | Move to composition root |
| Copy-pasting domain logic to MQL5 | Single-brain violation | Use manifest pattern |
| Modifying golden fixture expected output | Contract broken | Fix implementation or ADR |

---

## 9. Decision Priority Framework

**Supreme order:** [ENGINEERING-PRIORITY.md](ENGINEERING-PRIORITY.md) — Correctness → Reproducibility → Testability → Maintainability → Performance → Profitability.

When making **architecture extension** decisions (within maintainability tier), evaluate in this order:

```
1. Does this preserve stable interfaces?
   NO → Reject or create new Port

2. Can this be added as a new module implementing an existing Port?
   YES → Plugin pattern — preferred path

3. Can this be added via optional parameter with default?
   YES → Additive config — no code structure change

4. Does this require modifying an existing module?
   YES → Requires justification:
         - Is the module's SRP wrong? → Split module (one-time, creates new stable modules)
         - Can extension point be added instead? → Add extension point
         - Is modification truly unavoidable? → Breaking change ADR

5. Does this require modifying a Port signature?
   YES → Breaking change ADR — last resort

6. Backward compatibility impact?
   ANY BREAK → Migration path + deprecation period required
```

**Default answer to "should we modify an existing module?" is NO.**

---

## 10. Related Documents

| Document | Scope |
|----------|-------|
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Binding rules — breaking change protocol, compatibility tests |
| [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md) | Frozen interfaces — four extension mechanisms |
| [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) | Dependency direction, domain isolation |
| [MILESTONE-ACCEPTANCE-GATE.md](MILESTONE-ACCEPTANCE-GATE.md) | 8-gate acceptance checklist per milestone |
| [ENGINEERING-PRIORITY.md](ENGINEERING-PRIORITY.md) | Correctness → Profitability priority stack (supreme) |
| [MISSION.md](../MISSION.md) | Project mission — research over short-term profit |
| [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) | Ten binding principles CP-01–CP-10 |
| [NEVER-RULES.md](NEVER-RULES.md) | Absolute prohibitions NV-01–NV-06 |
| [REVIEW-CHECKLIST.md](REVIEW-CHECKLIST.md) | Six questions — RC-01–RC-06 for every PR |
| [ADR-POLICY.md](ADR-POLICY.md) | ADR format, lifecycle, review gate |
| [docs/adr/](../adr/) | Architecture Decision Records (binding) |
| [MILESTONE-TEST-POLICY.md](MILESTONE-TEST-POLICY.md) | Milestone gates, regression suite |
| [SCOPE-DISCIPLINE.md](SCOPE-DISCIPLINE.md) | Deferred features, no stubs/AI/placeholders |
| [MODULE-DESIGN.md](MODULE-DESIGN.md) | SOLID, Clean Architecture rings, module catalog, God class prevention |
| [DESIGN-DECISIONS.md](DESIGN-DECISIONS.md) | Bootstrap decision record (DD-XXX); superseded entries point to ADRs |
| [ARCHITECTURE-REVIEW.md](ARCHITECTURE-REVIEW.md) | Adversarial review — single-brain, manifest pattern |
| [SRS.md §19](../SRS.md#19-milestones) | Milestone plan governed by this architecture |
| [SRS.md §20](../SRS.md#20-future-extensions) | Extensibility and future roadmap |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial architecture — four pillars, plugin model, port registry |

---

*Stable Interfaces. Extensible Modules. Replaceable Implementations. Testable Components.*

*Built Once. Extended Forever.*
