# LPR Framework — Extensibility Contract

## Built Once. Extended Forever.

| Field | Value |
|-------|-------|
| **Document ID** | LPR-EXT-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-25 |
| **Parent Documents** | [SRS.md](../SRS.md), [MODULE-DESIGN.md](MODULE-DESIGN.md) |

---

## Purpose

This document defines the **non-negotiable extensibility contract** for the LPR Framework. Every contributor, milestone, and architectural decision must comply.

**Governing principle:**

> Core architecture is written once and never rewritten. Every milestone **adds** capabilities. Existing interfaces remain stable. Breaking changes require formal architectural justification. Backward compatibility is preferred whenever possible.

**Four pillars:** Stable Interfaces · Extensible Modules · Replaceable Implementations · Testable Components — see [ARCHITECTURE.md](ARCHITECTURE.md#2-four-pillars).

Violation of this contract requires an ADR with explicit approval before implementation.

---

## Table of Contents

1. [Core Principles](#1-core-principles)
2. [What Is Core vs Extension](#2-what-is-core-vs-extension)
3. [Interface Stability Rules](#3-interface-stability-rules)
4. [Milestone Extension Rules](#4-milestone-extension-rules)
5. [Breaking Change Protocol](#5-breaking-change-protocol)
6. [Backward Compatibility Policy](#6-backward-compatibility-policy)
7. [Versioning Strategy](#7-versioning-strategy)
8. [Allowed vs Prohibited Changes](#8-allowed-vs-prohibited-changes)
9. [Extension Patterns](#9-extension-patterns)
10. [Compliance Checklist](#10-compliance-checklist)

---

## 1. Core Principles

### EP-01: Built Once, Extended Forever

Core modules — domain engines, port interfaces, use case orchestrators, value objects — are implemented once during their introducing milestone. All future work **extends** them through new implementations, new parameters, or new sibling modules. Rewriting core logic is prohibited unless a breaking change ADR is approved.

### EP-02: Never Rewrite Core Architecture

The following are **immutable by default**:

- Clean Architecture ring structure (Domain → Application → Adapters → Frameworks)
- Dependency direction (inward only)
- Composition root pattern (single wiring point per runtime)
- Port-based dependency inversion
- Manifest as cross-runtime contract (M7+)
- Single-brain domain model (Python domain, MQL5 execution adapter)

Refactoring for readability is permitted. **Structural rewrites are not.**

### EP-03: Additive Milestones Only

Every milestone (M0–M8 and beyond) may **only add**:

- New modules implementing existing ports
- New port interfaces (never modify existing port signatures)
- New use cases (never merge or split existing use cases in breaking ways)
- New parameters with defaults (never remove or rename existing parameters)
- New validation gates, optimizers, strategies, fill models
- New adapter implementations

Milestones may **not**:

- Rename port methods
- Change value object field names or types
- Move modules between architecture rings
- Merge use cases into God classes
- Replace domain engine implementations

### EP-04: Interface Stability

Port interfaces (`IStrategy`, `IBacktestSink`, `IExperimentRepository`, etc.) are **stable contracts**. Once published in a milestone, their public method signatures, return types, and semantic behavior are frozen.

New capability is added via:
- New interfaces (e.g., `IFilter` in V2 — does not modify `IStrategy`)
- New optional parameters on value objects (with defaults)
- New enum values (never rename or remove existing enum values)

### EP-05: Breaking Changes Require Justification

A breaking change is any modification that causes existing experiments, manifests, configs, or adapter implementations to fail without code changes. Breaking changes require:

1. ADR document with architectural justification
2. Explicit statement of why extension is insufficient
3. Migration path for all affected artifacts
4. Version bump on affected contract
5. Deprecation period before removal (minimum one milestone)

### EP-06: Backward Compatibility Preferred

When a design choice allows either a breaking change or a backward-compatible extension, **always choose extension**. Examples:

- Add `IFilter` chain → do not modify `IStrategy.on_bar()` signature
- Add `BayesianOptimizer implements IOptimizer` → do not modify `IOptimizer.search()` signature
- Add manifest schema v2 fields with defaults → do not rename v1 fields

---

## 2. What Is Core vs Extension

### 2.1 Core (Built Once — Never Rewritten)

| Category | Artifacts | Introduced |
|----------|-----------|------------|
| **Domain engines** | `PivotEngine`, `ADREngine`, `LiquidityZoneEngine` | M1 |
| **Value objects** | `Bar`, `DailyContext`, `AdaptiveADR`, `LiquidityZone`, `OrderIntent`, `DecisionRecord`, `Price` | M0–M1 |
| **Port interfaces** | All ports in MODULE-DESIGN Appendix A | M0 (stubs), M1–M7 (complete) |
| **Use cases** | `RunBacktest`, `RunOptimization`, `ValidateExperiment`, `GenerateManifest`, `ComputeMetrics`, `StudyReversalsAtZones` | M2–M7 |
| **Architecture rings** | Domain, Application, Adapters, Frameworks | M0 |
| **Composition roots** | `composition_root.py`, `LPR_EA.mq5` | M0, M7 |
| **Manifest schema** | `session-manifest.schema.json` v1 | M0, M7 |
| **Experiment config shape** | Pydantic `ExperimentConfig` core fields | M0 |

### 2.2 Extension (Added Per Milestone — Never Replaces Core)

| Category | Examples | Added In |
|----------|----------|----------|
| **Strategy implementations** | `DailyPivotReversalStrategy`, future `H002Strategy` | M3, M12 |
| **Fill models** | `PenetrationFill`, `TouchFill` | M3 |
| **Optimizers** | `RandomSearchOptimizer`, `LocalGridOptimizer`, future `BayesianOptimizer` | M5, M15 |
| **Validation gates** | `MinTradesGate`, `WalkForwardGate`, etc. | M6 |
| **Repositories** | `SQLiteExperimentRepository`, future `PostgresExperimentRepository` | M4 |
| **Adapters** | `SimAdapter`, `MQL5ExecAdapter`, `ParquetBarRepository` | M3, M4, M7 |
| **Risk rules** | `MaxPendingOrdersRule`, `MaxDrawdownRule` | M3, M7 |
| **Filters** | `MATrendFilter`, future `IFilter` implementations | M13 |
| **Parameters** | New schema fields with defaults | Any milestone |
| **Metrics** | New metrics in `ComputeMetrics` (additive functions) | M4, M9 |

### 2.3 Classification Rule

If removing an artifact would break existing experiments, configs, or adapter implementations — it is **core** and cannot be removed without a breaking change ADR.

If removing an artifact only reduces optional capability — it is **extension** and can be deprecated with notice.

---

## 3. Interface Stability Rules

**Binding policy:** [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md)

Once an interface has been **accepted during a milestone**, it becomes **frozen**. Future milestones may extend it only through:

1. **New implementations** — new class implementing the frozen Port
2. **Optional methods** — optional value object fields, default virtual methods, or new sibling Ports
3. **Adapters** — translate between frozen Port and foreign API/format
4. **Decorators** — wrap inner implementation, add cross-cutting behavior

**Never modify existing contracts unless absolutely necessary** (breaking change ADR required).

### 3.1 Port Interface Contract

Once a port is published and its introducing milestone is complete, the following are **frozen**:

```python
class IStrategy(Protocol):
    def on_session_open(self, ctx: DailyContext) -> Result[None, Error]: ...
    def on_bar(self, bar: Bar) -> Result[None, Error]: ...
    def get_intents(self) -> Sequence[OrderIntent]: ...
    def get_decision_records(self) -> Sequence[DecisionRecord]: ...
```

| Change Type | Permitted Mechanism | Example |
|-------------|---------------------|---------|
| Add new port interface | New sibling Port | `IFilter` in M13 — `IStrategy` unchanged |
| Add new implementation | Mechanism 1 | `H002MomentumStrategy implements IStrategy` |
| Add optional value object field | Mechanism 2A | `OrderIntent.metadata: dict = {}` |
| Add optional method with default | Mechanism 2B | Default no-op virtual in MQL5 base class |
| Bridge foreign API | Mechanism 3 | `NautilusTraderAdapter implements IBacktestSink` |
| Add logging/metrics/retry | Mechanism 4 | `LoggingStrategyDecorator(IStrategy)` |
| Add required method to frozen port | ❌ ADR only | Create sibling Port instead |
| Remove method from port | ❌ ADR only | Deprecate port, create replacement |
| Change method signature | ❌ ADR only | Create sibling Port |
| Change return type | ❌ ADR only | Breaking change ADR |
| Change semantic behavior | ❌ ADR only | Documented contract is binding |

### 3.2 Value Object Contract

Value objects are **immutable** and **additive-only**:

```python
@dataclass(frozen=True)
class OrderIntent:
    signal_type: SignalType
    price: Price
    stop_loss: Price
    take_profit: Price
    expiry: datetime
    # V2: optional field with default — ALLOWED
    metadata: dict = field(default_factory=dict)
```

| Change Type | Allowed |
|-------------|---------|
| Add optional field with default | ✅ Yes |
| Add new enum value | ✅ Yes |
| Remove field | ❌ No — breaking |
| Rename field | ❌ No — breaking |
| Change field type | ❌ No — breaking |

### 3.3 Manifest Schema Contract

Manifest schema uses **semantic versioning**. v1 fields are permanent.

```json
{
  "manifest_version": "1.0.0",
  "experiment_id": "...",
  "pivot": 1.08500,
  "buy_limit_price": 1.08200
}
```

| Change Type | Allowed |
|-------------|---------|
| Add new optional field | ✅ Yes (minor version bump: 1.0 → 1.1) |
| Add required field | ⚠️ Major version bump (1.x → 2.0) + ADR |
| Rename field | ❌ No — add new field, deprecate old |
| Change field type | Major version + migration |

MQL5 ExecAdapter must support **all manifest versions** declared as supported in its config until deprecation period ends.

### 3.4 Experiment Config Contract

Experiment YAML fields introduced in M0 are permanent. New parameters added with defaults.

```yaml
strategy:
  adr_lookback: 20          # M0 — permanent
  zone_offset_adr_fraction: 0.5  # M0 — permanent
  # trend_filter_period: 50  # M13 — added with default=null (disabled)
```

Old experiment files must run without modification on new code versions.

---

## 4. Milestone Extension Rules

### 4.1 What Each Milestone Adds (Never Replaces)

| Milestone | Adds | Must NOT Modify |
|-----------|------|-----------------|
| **M0** | Ports (stubs), config model, folder structure, manifest schema v1 | — |
| **M1** | Domain engines, value objects | Port signatures from M0 |
| **M2** | `StudyReversalsAtZones`, `ParquetBarRepository` | M1 domain engines |
| **M3** | `SimAdapter`, `IStrategy` impl, fill models, `RunBacktest` | M1 engines, M0 ports |
| **M4** | `ComputeMetrics`, `SQLiteExperimentRepository`, DecisionRecord logging | M3 backtest flow |
| **M5** | `IOptimizer` impls, `RunOptimization` | M4 repository schema (additive columns only) |
| **M6** | `IValidationGate` impls, walk-forward, `ValidateExperiment` | M5 optimizer interface |
| **M7** | MQL5 adapters, manifest I/O, `GenerateManifest` | Manifest v1 schema, M1 domain |
| **M8** | Report generator, reproduce command | All prior contracts |
| **M9+** | New gates, metrics, strategies, adapters | All core from M0–M8 |

### 4.2 Milestone Prohibited Actions

```
PROHIBITED in any milestone:

✗ Rename IStrategy.on_bar → on_bar_closed
✗ Merge RunBacktest + RunOptimization into RunExperiment
✗ Move PivotEngine from domain/ to adapters/
✗ Change OrderIntent.price from Price to float
✗ Remove penetration fill model (deprecate instead)
✗ Rewrite ADREngine with different output format
✗ Add broker calls to DailyPivotReversalStrategy
✗ Embed domain logic in LPR_EA.mq5
```

### 4.3 Extension Verification Gate

Before a milestone is marked complete, verify:

- [ ] All prior milestone tests still pass unchanged
- [ ] No existing port signatures modified
- [ ] No existing value object fields removed or renamed
- [ ] Old experiment YAML files run on new code
- [ ] Old manifest v1 files consumed by M7 EA
- [ ] New capability added via new module or new implementation — not rewrite

---

## 5. Breaking Change Protocol

### 5.1 Definition

A **breaking change** is any change that requires modification of:

- Existing experiment YAML files
- Existing manifest files
- Existing adapter implementations
- Existing test fixtures expecting prior behavior
- Existing SQLite experiment records (schema)

### 5.2 When Breaking Changes Are Permitted

Breaking changes are permitted **only** when all four conditions are met:

1. **Extension is insufficient** — the desired capability cannot be added via new interface, new module, or optional parameter
2. **ADR approved** — document in `docs/adr/ADR-XXX-breaking-change-description.md`
3. **Migration path defined** — script or procedure to convert old artifacts to new format
4. **Deprecation period observed** — old contract supported for minimum one full milestone after new contract published

### 5.3 ADR Required Contents for Breaking Changes

Use the standard ADR format from [ADR-POLICY.md](ADR-POLICY.md), plus these additional sections:

```markdown
# ADR-XXX: [Breaking Change Title]

## Why [Question]?
## Decision
## Consequences
## Alternatives
## Status: Proposed

## Breaking Change
Exactly what changes, what breaks.

## Why Extension Is Insufficient
Specific proof that all four extension mechanisms were rejected.

## Migration Path
Step-by-step migration for: configs, manifests, DB, adapters.

## Backward Compatibility Period
Duration and support plan for old contract.

## Rollback Plan
How to revert if migration fails.
```

### 5.4 Breaking Change Examples

| Scenario | Verdict | Correct Approach |
|----------|---------|------------------|
| Need trend filter on strategy | ❌ Don't modify `IStrategy` | Add `IFilter` port + filter chain in M13 |
| Need tick-level backtest | ❌ Don't rewrite `IBacktestSink` | Add `ITickBacktestSink` port alongside existing |
| Need new manifest fields | ✅ Add optional fields | Minor version bump 1.0 → 1.1 |
| Need to rename `pivot` → `pivot_price` in manifest | ❌ Breaking | Add `pivot_price`, keep `pivot`, deprecate in v2 |
| SQLite schema needs new column | ✅ Additive migration | `ALTER TABLE ADD COLUMN` with default |
| ADREngine algorithm is wrong | ⚠️ Fix in place if pre-M8 and no promoted configs | Post-M8: new `IADRCalculatorV2` port |

---

## 6. Backward Compatibility Policy

### 6.1 Compatibility Layers

| Artifact | Compatibility Rule |
|----------|---------------------|
| Experiment YAML | All M0 fields permanent; new fields have defaults; old files run unchanged |
| Manifest JSON | Version field required; adapter supports N and N-1 versions |
| Port interfaces | Frozen after introducing milestone; new ports for new capability |
| SQLite schema | Additive migrations only; no column drops without ADR |
| Domain engine output | Same inputs → same outputs forever (determinism contract) |
| CLI commands | Existing commands and flags permanent; new commands added |
| MQL5 EA inputs | Map to experiment config; new inputs have defaults |

### 6.2 Compatibility Tests (Required in CI)

| Test | Description |
|------|-------------|
| **Regression suite** | All prior milestone tests pass on every commit |
| **Golden config** | M0 baseline YAML runs on current code |
| **Golden manifest** | M7 v1 manifest consumed by current EA |
| **Golden backtest** | M3 fixture produces identical trade list |
| **Repository migration** | DB schema migrates without data loss |

### 6.3 Deprecation Process

1. Mark artifact `@deprecated` in docs and code comments
2. Log warning when deprecated path used — do not fail
3. Support deprecated path for minimum **one full milestone**
4. Remove only after ADR approval and migration script provided

---

## 7. Versioning Strategy

### 7.1 Contract Versioning

| Contract | Version Format | Bump Rule |
|----------|---------------|-----------|
| Manifest schema | Semver `MAJOR.MINOR.PATCH` | Major = breaking, Minor = additive, Patch = clarification |
| Port interfaces | Milestone tag | New port = new interface name, not version suffix |
| Experiment config | Date-stamped experiments | New params = additive; never rename |
| Domain engines | Git commit + milestone | Output determinism = permanent contract |
| MQL5 EA | Semver aligned with manifest support | Major = manifest major version change |

### 7.2 Interface Naming for New Capability

Prefer **new interface names** over versioned interfaces:

```
PREFERRED:
  IStrategy          (M3 — permanent)
  IFilter            (M13 — new capability)
  IOptimizer         (M5 — permanent)
  IOptimizerV2       (only if IOptimizer cannot be extended — requires ADR)

AVOID:
  IStrategyV2        (unless IStrategy truly cannot support extension)
  IBacktestSink2     (create ITickBacktestSink instead)
```

---

## 8. Allowed vs Prohibited Changes

### 8.1 Always Allowed (No ADR Required)

| Change | Example |
|--------|---------|
| New class implementing existing port | `H002Strategy implements IStrategy` |
| New port interface | `IFilter`, `ITickBacktestSink` |
| New use case | `RunMonteCarlo` in M9 |
| New optional config parameter with default | `trend_filter_period: null` |
| New validation gate | `RegimeStabilityGate` |
| New metric function | `compute_ulcer_index(trades)` |
| New adapter implementation | `PostgresExperimentRepository` |
| New CLI command | `lpr monte-carlo` |
| Bug fix preserving I/O contract | ADR off-by-one fix returning same types |
| Internal refactor with passing tests | Extract private helper from domain engine |

### 8.2 Requires ADR (Breaking Change)

| Change | Example |
|--------|---------|
| Modify port method signature | Add parameter to `IStrategy.on_bar()` |
| Remove port method | Delete `get_decision_records()` |
| Rename value object field | `price` → `limit_price` |
| Change domain output for same input | ADR formula change post-promotion |
| Remove config parameter | Delete `zone_offset_adr_fraction` |
| Rename manifest field | `pivot` → `pivot_price` |
| Drop SQLite column | Remove `expectancy` column |
| Merge use cases | Combine RunBacktest + ValidateExperiment |

### 8.3 Always Prohibited (Even With ADR — Requires Architecture Review)

| Change | Reason |
|--------|--------|
| Domain imports adapter | Violates Clean Architecture permanently |
| Strategy calls broker API | Violates boundary permanently |
| God class creation | Violates SRP permanently |
| Remove Clean Architecture rings | Structural destruction |
| Duplicate domain in MQL5 (V1+) | Violates single-brain permanently |
| Singleton / Service Locator | Violates DI permanently |

---

## 9. Extension Patterns

Use these patterns to add capability without breaking contracts.

### 9.1 New Implementation Pattern

```
Existing: IStrategy ← DailyPivotReversalStrategy
Extension: IStrategy ← H002MomentumStrategy   (M12 — no change to IStrategy)
```

### 9.2 New Port Pattern

```
Existing: IStrategy → RunBacktest
Extension: IFilter → FilterChain → IStrategy   (M13 — IStrategy unchanged)
```

### 9.3 Optional Parameter Pattern

```
# M0 config
adr_lookback: 20

# M13 config — old files still valid (trend_filter_period defaults to null)
adr_lookback: 20
trend_filter_period: null
```

### 9.4 Adapter Swap Pattern

```
# M4
IExperimentRepository ← SQLiteExperimentRepository

# V3 — swap implementation, port unchanged
IExperimentRepository ← PostgresExperimentRepository
```

### 9.5 Manifest Version Pattern

```
# v1.0 manifest — permanent support
{ "manifest_version": "1.0.0", "pivot": 1.085 }

# v1.1 manifest — additive
{ "manifest_version": "1.1.0", "pivot": 1.085, "regime_label": "low_vol" }

# EA reads manifest_version, handles both
```

### 9.6 Composable Gate Pattern

```
# M6
ValidationPipeline([MinTradesGate, ExpectancyGate])

# M9 — add gate, pipeline unchanged
ValidationPipeline([MinTradesGate, ExpectancyGate, MonteCarloGate])
```

---

## 10. Compliance Checklist

Every pull request must confirm:

### Extensibility

- [ ] Change adds capability — does not rewrite core module
- [ ] No existing port signatures modified
- [ ] No existing value object fields removed or renamed
- [ ] No existing config parameters removed or renamed
- [ ] New parameters have defaults (backward compatible)

### Stability

- [ ] All prior milestone tests pass unchanged
- [ ] Golden config / manifest / backtest fixtures pass
- [ ] Domain determinism preserved (same inputs → same outputs)

### Architecture

- [ ] New code in correct Clean Architecture ring
- [ ] Dependencies point inward
- [ ] No God classes introduced
- [ ] Composition root is only wiring point for new concretions

### Breaking Changes

- [ ] If breaking: ADR exists and approved
- [ ] If breaking: migration path documented
- [ ] If breaking: deprecation period defined
- [ ] If not breaking: confirm extension pattern used

---

## Appendix A: Milestone Extension Map

Visual summary of additive growth:

```
M0  [ports stubs][config][folders][manifest v1 schema]
M1  [PivotEngine][ADREngine][LiquidityZoneEngine][value objects]
M2  [StudyReversalsAtZones][ParquetBarRepository]
M3  [SimAdapter][PenetrationFill][TouchFill][DailyPivotReversalStrategy][RunBacktest]
M4  [ComputeMetrics][SQLiteExperimentRepository][DecisionRecord]
M5  [RandomSearchOptimizer][LocalGridOptimizer][RunOptimization]
M6  [ValidationGates×N][WalkForward][ValidateExperiment]
M7  [GenerateManifest][MQL5ExecAdapter][ManifestReader][OrderManager]
M8  [ReportGenerator][ReproduceCommand]
M9+ [MonteCarlo][MultiSymbol][C++Core][H002Strategy][IFilter]...
     ↑ each adds — nothing above is rewritten
```

---

## Appendix B: Related Documents

| Document | Relationship |
|----------|--------------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Four pillars, plugin model, port registry — canonical architecture |
| [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md) | Frozen interface rules, four extension mechanisms |
| [MODULE-DESIGN.md](MODULE-DESIGN.md) | Port definitions protected by this contract |
| [DESIGN-DECISIONS.md](DESIGN-DECISIONS.md) | Breaking changes require new ADR entry |
| [SRS.md Section 19](../SRS.md#19-milestones) | Milestones governed by extension rules |
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Port stability and extension rules |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial extensibility contract |

---

*Built Once. Extended Forever.*
