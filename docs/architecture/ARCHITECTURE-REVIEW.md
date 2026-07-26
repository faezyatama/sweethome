# LPR Framework — Architecture Review & Challenge

| Field | Value |
|-------|-------|
| **Document ID** | LPR-ARCH-REVIEW-001 |
| **Version** | 1.0.0 |
| **Status** | Draft — For Discussion |
| **Date** | 2026-07-25 |
| **Reviewer Stance** | Senior Software Architect (adversarial review) |

---

## Purpose

This document challenges the architecture defined in the SRS and DESIGN-DECISIONS record. It does not reject the project's goals — it rejects several structural choices that will create disproportionate cost, hidden research bias, and maintenance failure modes relative to V1 scope.

**Verdict upfront:** The current design is a V3 platform blueprint forced onto a V1 hypothesis test. Several accepted decisions (DD-008, DD-007, DD-004, DD-018) optimize for architectural elegance and future-proofing at the expense of the project's stated primary goal: *validate H001 with statistical rigor*.

---

## Executive Summary of Challenges

| # | Current Decision | Severity | Core Problem |
|---|------------------|----------|--------------|
| C-01 | Dual-runtime with duplicated domain logic (DD-008) | **Critical** | Guaranteed drift; parity tests detect failure after the damage |
| C-02 | MQL5 reimplements strategy intelligence | **Critical** | Wrong boundary — execution adapter should not think |
| C-03 | Custom backtest engine from scratch (DD-015) | **High** | Months of undifferentiated engineering before first experiment |
| C-04 | YAML + JSON Schema + 5-layer config hierarchy (DD-007, DD-022) | **High** | Configuration framework built before strategy exists |
| C-05 | 5-layer architecture + EventBus in MQL5 (DD-004) | **Medium** | Enterprise patterns without enterprise scale |
| C-06 | Grid search as primary optimizer (DD-018) | **Medium** | Wrong default for 7+ dimensional space |
| C-07 | Touch-fill limit order model (A-005) | **High** | Research bias toward false positive edge |
| C-08 | JSON file experiment registry (DD-017) | **Medium** | Will collapse under optimization volume |
| C-09 | Gated promotion pipeline before first backtest (DD-016) | **Medium** | Process before proof |
| C-10 | Deferred C++ core (DD-008 alternative rejected) | **Critical** | The rejected option is the correct long-term path; parity is the wrong shortcut |

---

## C-01: Dual-Runtime with Duplicated Domain Logic Is the Wrong Default

### What the current design says

DD-001 and DD-008 accept dual runtimes and implement Pivot, ADR, and Liquidity Zone engines independently in Python and MQL5, with a parity-check tool as the safety net.

### Why this is wrong

Parity verification is **failure detection**, not **failure prevention**. The architecture treats drift as an operational inconvenience. For a trading system, research–execution divergence is a **capital event**.

Concrete failure modes:

1. Developer fixes an ADR off-by-one bug in Python. Forgets MQL5. Parity CI passes on synthetic fixtures but fails on edge case (holiday gap, partial session). Config promoted. Live trades at wrong levels.
2. MQL5 `double` operation ordering differs from Python on EMA convergence after 60 bars. Difference is 0.3 pips — above tolerance on some days, below on others. Intermittent, undebuggable live behavior.
3. V2 adds a fourth domain engine. Duplication cost doubles again. Team velocity halved.

The DESIGN-DECISIONS document acknowledges this ("bug fixes may need to be applied in two places") and accepts it for V1 speed. **This trades a 2-week delay (C++ core) for 2+ years of tax on every change.** That is a bad trade for a platform meant to evolve across many hypotheses.

### What was incorrectly rejected

The C++ shared core was rejected as "excessive V1 scope." That assessment is wrong for this domain:

- Pivot + ADR + zone math is ~200–400 lines of C++ with no external dependencies
- pybind11 exposure is ~100 lines
- MQL5 DLL import is well-documented
- Total: 2–3 weeks for a senior C++ developer, not months

The **actual** excessive scope is building parity infrastructure + dual test suites + dual config loaders + ongoing sync tax indefinitely.

### Better architecture: Single Computation Core

```
┌─────────────────────────────────────────────────────────┐
│                  lpr-core (C++20)                       │
│  PivotEngine │ ADREngine │ LiquidityZoneEngine │ Types  │
└────────┬───────────────────────────────┬────────────────┘
         │                               │
    pybind11                         MQL5 DLL
         │                               │
┌────────▼────────┐             ┌────────▼────────┐
│ Python Research │             │  MQL5 Execution │
│ Backtest / Opt  │             │  OMS + Risk     │
└─────────────────┘             └─────────────────┘
```

**Reason this is better:** One implementation. Zero parity problem. Python retains full research ecosystem. MQL5 retains native broker access. The boundary moves to where it belongs — language adapters, not business logic.

**If C++ is truly unavailable in V1:** use the Signal Manifest pattern (see C-02) as a temporary bridge, not duplicated logic.

---

## C-02: MQL5 Should Not Reimplement Strategy Intelligence

### What the current design says

MQL5 includes full Domain and Strategy layers — pivot computation, ADR, zone derivation, signal composition — mirroring Python.

### Why this is wrong

The EA is described as a "thin orchestrator" (DD-005) but the module list contradicts this. An EA with `PivotEngine.mqh`, `AdaptiveADREngine.mqh`, `LiquidityZoneEngine.mqh`, and `DailyPivotReversalV1.mqh` is not thin — it is a **full strategy runtime** in a language unsuited for research validation.

H001 is a **daily** strategy. Pivot and zones change **once per session**. There is no intraday recomputation requirement that justifies embedding domain logic in MQL5.

### Better architecture: Execution Adapter Pattern

For V1, MQL5 should be an **Order Execution Adapter**, not a strategy engine:

```
Session Open (external):
  Python batch job → computes pivot, ADR, zones, limit prices
                  → writes promoted manifest (JSON/binary)
                  → copies to MT5 Files directory

MQL5 EA (on init / session open):
  → reads manifest
  → validates checksum + promotion status + expiry
  → places limit orders at manifest prices
  → manages fills, SL, TP, TTL
  → logs execution events (not recomputation)
```

**Reason this is better:**

- Eliminates DD-008 entirely for V1
- MQL5 codebase drops from ~15 modules to ~5
- Research results map 1:1 to live — live trades the manifest, not a reimplementation
- Parity becomes trivial: compare manifest prices to backtest prices

**Disadvantages (honest):**

- Requires Python (or pre-computed manifest) available before session open
- Adds deployment step: manifest delivery to VPS
- Intraday manifest updates not supported without re-run (acceptable for H001)

**Future impact:** When sub-minute strategies arrive (V2+), migrate to C++ core (C-01), not to duplicated MQL5 domain logic. The manifest pattern was always a V1 bridge, not the destination.

### Alternative considered in original design that should be re-ranked

"Python-only live via MetaTrader5 package" was correctly rejected for latency. But "Python computes, MQL5 executes" was never properly evaluated — it avoids the bridge latency problem (MQL5 places orders natively) while keeping intelligence in one place.

---

## C-03: Building a Custom Backtest Engine Is the Wrong Priority

### What the current design says

DD-015 commits to building an event-driven backtest engine from scratch in Python.

### Why this is wrong

A backtest engine is undifferentiated infrastructure. It is not the product. The product is H001 validation. Building a correct event-driven simulator with limit order fills, session boundaries, spread modeling, and order TTL handling is 4–8 weeks of careful engineering — before any hypothesis insight.

The DESIGN-DECISIONS document rejects "vectorized backtest" for look-ahead risk (correct) and rejects "MT5 Strategy Tester" for scriptability (correct). It does not evaluate **existing event-driven frameworks**.

### Better architecture: Pluggable Simulation Backend

```
┌──────────────────────────────────────────┐
│         lpr-strategy (domain + H001)     │
│  Pure functions / strategy interface     │
└─────────────────┬────────────────────────┘
                  │
         ┌────────▼────────┐
         │  IBacktestSink  │  ← thin adapter interface
         └────────┬────────┘
                  │
     ┌────────────┼────────────┐
     │            │            │
  Custom       NautilusTrader  MT5 Tester
  (fallback)   (preferred)    (parity sanity)
```

**Recommended path:**

1. **V1:** Implement strategy as pure functions with a minimal `IBacktestSink` interface (on_session_open, on_bar, submit_limit, cancel)
2. **V1:** Use an existing framework (NautilusTrader, Backtrader, or VectorBT Pro with event mode) as the simulation backend via adapter
3. **V1.1:** Custom engine only if framework cannot model limit order TTL + session boundaries correctly

**Reason this is better:** First backtest in days, not months. Framework authors already solved look-ahead, order state machines, and fill modeling edge cases. LPR invests engineering in domain logic and statistical validation — the actual differentiators.

**Disadvantages:**

- Framework dependency and learning curve
- Fill model may not match MT5 exactly — requires documented divergence
- Some frameworks are opinionated about data format

**Future impact:** If a custom engine is needed later, the `IBacktestSink` interface means strategy code does not change — only the adapter.

---

## C-04: Configuration Architecture Is Over-Engineered for V1

### What the current design says

DD-007 and DD-022 define: JSON Schema for parameters + YAML strategy spec + environment profiles + symbol profiles + experiment manifests + hierarchical override resolution — all before H001 runs once.

### Why this is wrong

V1 has **one strategy**, **one symbol**, **~10 parameters**. The current config architecture serves a multi-strategy platform (V2+) and imposes:

- Custom JSON Schema parser in MQL5 (MQL5 has no native JSON Schema support)
- Code generation or manual mapping from schema → MQL5 inputs
- Override resolution debugging ("which layer set this value?")
- Three config file types to maintain in sync

This violates the project's own principle: *validate the core hypothesis first*.

The "no magic numbers" principle does not require JSON Schema. It requires **named constants loaded from config** — achievable with a single typed YAML file per experiment.

### Better architecture: Experiment-Centric Config (V1)

```
config/
  experiments/
    H001-baseline.yaml      # complete, self-contained config for one run
    H001-opt-run-042.yaml   # specific parameter set from optimization
  templates/
    H001-defaults.yaml      # starting template, copied not inherited
```

Each experiment file contains everything needed to reproduce the run:

```yaml
experiment:
  id: H001-baseline
  hypothesis: H001
  data_version: sha256:abc123

strategy:
  adr_lookback: 20
  adr_smoothing: ema
  zone_offset_adr_fraction: 0.5
  # ... all params explicit, no inheritance chain

environment:
  spread_pips: 1.0
  fill_model: penetration  # pessimistic default
```

**Schema validation:** Python validates on load using Pydantic (not JSON Schema file + custom MQL5 parser). MQL5 reads a **generated** `.mqh` constants file or manifest — not a schema.

**Reason this is better:** Reproducible (full snapshot per experiment). No inheritance debugging. No MQL5 schema parser. "No magic numbers" satisfied — all values in YAML.

**When to add hierarchy:** V1.2 multi-symbol or V2 multi-strategy — when duplication pain exceeds inheritance benefit. Not before.

---

## C-05: Five Layers and EventBus Are Premature Abstraction

### What the current design says

DD-004 defines five layers. MQL5 includes `EventBus.mqh`. Strategy, Domain, Execution, Infrastructure are separate module trees.

### Why this is wrong

Layers and event buses solve **coordination problems between multiple teams and multiple strategies**. V1 has one developer, one strategy, one symbol.

The EventBus in MQL5 is particularly problematic:

- MQL5 is single-threaded — "bus" is function call indirection with extra steps
- No native pub/sub — must be hand-rolled
- Debugging event chains in MQL5 is painful (no stack traces, print debugging)
- `PivotComputed → EventBus → Logger` adds no value over `Logger.LogPivotComputed(result)`

### Better architecture: Three Concerns, Not Five Layers

```
┌─────────────────────────────────────┐
│  Adapters (CLI, MT5 EA, Data I/O)   │  ← thin, dumb
├─────────────────────────────────────┤
│  Application (Backtest, Optimize)   │  ← orchestration
├─────────────────────────────────────┤
│  Core (Domain + Strategy + Risk)    │  ← all pure logic
└─────────────────────────────────────┘
```

**Rules:**

- Core has zero I/O dependencies
- Adapters call Core, never the reverse
- No EventBus — direct calls with explicit return values
- Logging is an adapter concern, not an event subscription

**Reason this is better:** Same separation guarantees as 5 layers with half the indirection. Refactor to 5 layers when a second strategy forces the issue.

---

## C-06: Grid Search Is the Wrong Default Optimizer

### What the current design says

DD-018 makes grid search the primary V1 optimizer.

### Why this is wrong

V1 parameter space (from DESIGN-DECISIONS):

- `adr.lookback_days`: 5–60, step 1 → 56 values
- `adr.smoothing`: 3 enum values
- `zone_offset_adr_fraction`: 0.1–1.0, step 0.05 → 19 values
- `zone_width_adr_fraction`: 0.05–0.5, step 0.05 → 10 values
- `order_ttl_bars`: 1–96 → 96 values
- `stop_loss_adr_fraction`: 0.1–2.0, step 0.1 → 20 values
- `take_profit_adr_fraction`: 0.1–3.0, step 0.1 → 30 values

**Total combinations: 56 × 3 × 19 × 10 × 96 × 20 × 30 ≈ 1.8 billion backtests.**

Even at 1 second per backtest, that is 57 years. The document acknowledges "curse of dimensionality" as a disadvantage but still selects grid search as primary. **This is internally inconsistent.**

### Better architecture: Sequential Optimization Protocol

```
Phase 1 — Screening (Random Search):
  500 random parameter draws from full space
  Rank by expectancy with constraint filters
  Identify top 5% cluster

Phase 2 — Refinement (Grid Search on reduced space):
  ±2 steps around top cluster centroids only
  ~500–2000 backtests, feasible

Phase 3 — Validation (Walk-Forward):
  Top 10 candidates from Phase 2
  Mandatory WFA before any promotion
```

**Reason this is better:** Computationally feasible. Random search finds promising regions without exhaustive enumeration. Grid search applied where it works — small local neighborhoods.

**Default optimizer:** Random search with early stopping (stop if no improvement in N consecutive trials).

---

## C-07: Touch-Fill Model Will Produce False Positive Edge

### What the current design says

A-005 assumes touch = fill for limit order backtesting, with a plan to test penetration model in V1.1.

### Why this is wrong

For a **limit order reversal strategy at pivot zones**, fill assumption is not a minor detail — it **is** the hypothesis test. Touch-fill assumes you get filled when price merely wicks to your level. In live trading:

- You compete with other limit orders at the same level
- Queue position matters
- Spread widens at reversal points
- Wick touches are not fills

Starting with optimistic fill model means V1 will likely show edge that disappears live. The team will spend V1.1 debugging "why live underperforms" when the architecture baked in the bias from day one.

### Better architecture: Pessimistic Default, Optimistic Sensitivity

```
Default fill model: penetration
  Buy limit fills only if bar low <= limit_price - penetration_buffer
  penetration_buffer = max(spread/2, penetration_adr_fraction × ADR)

Sensitivity analysis (required for promotion):
  Run same config with: no_penetration, half_penetration, full_penetration
  Edge must survive at least half_penetration to be considered real
```

**Reason this is better:** If edge exists under pessimistic fills, it is stronger evidence. If edge only exists under touch-fill, the hypothesis is rejected — which is a valid and valuable V1 outcome.

**Revision to A-005:** Change default from touch to penetration. Touch-fill becomes upper-bound sensitivity, not baseline.

---

## C-08: File-Based Experiment Registry Will Not Scale

### What the current design says

DD-017 stores experiments in a registry. DESIGN-DECISIONS rejects SQLite as "excessive for V1."

### Why this is wrong

Phase 1 random search alone produces 500+ experiment records. Each with metrics, parameter snapshot, trade list, validation results. Querying "show me all H001 experiments where expectancy > 0 and max_dd < 15%" across JSON files is grep hell.

The registry is described as future AI training corpus (V3). ML pipelines require queryable, indexed storage — not a directory of JSON files.

### Better architecture: SQLite from Day One

```
experiments.db (SQLite)
  tables: experiments, parameters, metrics, trades, validation_results, promotions
  views: best_candidates, promotion_eligible, hypothesis_summary
```

**Reason this is better:**

- Zero infrastructure (single file, no server)
- SQL queries for optimization analysis
- Atomic writes — no partial JSON files
- Direct export to Pandas for statistical analysis
- Scales to millions of experiments without architecture change

**Disadvantages:** Schema migrations needed as metrics evolve. Trivial with Alembic or manual migration scripts.

**Why "excessive" is wrong:** SQLite setup is ~2 hours. JSON registry query tooling is ~2 weeks and still inferior.

---

## C-09: Promotion Pipeline Before First Backtest Is Process-First Thinking

### What the current design says

DD-016 defines draft → validated → promoted → retired status flow as a V1 requirement.

### Why this is wrong

The team has not run a single backtest. Building promotion gates, status transitions, and live config loading from promoted manifests is building **governance for a system that does not yet exist**.

Risk: weeks spent on promotion workflow while H001 validation is unstarted. Classic enterprise anti-pattern — process architecture before product proof.

### Better architecture: Phased Governance

```
V1.0 (Hypothesis Test):
  - Manual promotion (human copies config to live)
  - Validation gates computed and displayed, not enforced
  - Focus: does H001 have edge?

V1.1 (Robustness):
  - Automated gate evaluation
  - Walk-forward mandatory before human promotion decision

V1.2 (Production Discipline):
  - Automated promotion blocking
  - Live EA refuses non-promoted configs
  - Full audit trail
```

**Reason this is better:** Matches maturity to project stage. Governance tightens as evidence accumulates, not before.

---

## C-10: The Statistical Framework Has a Circular Risk

### What the current design says (cross-cutting)

DD-019 (walk-forward mandatory), DD-020 (expectancy primary), DD-016 (gates), A-010 (5 years data), A-008 (100 min trades) — combined create a statistical framework that can reject true strategies or accept false ones depending on parameter interactions not analyzed.

### Why this is wrong

Specific circular risks:

1. **Expectancy requires R-multiple requires SL definition requires ADR fraction** — if SL is optimizable and ADR is optimizable, exit dominates entry. H001 may appear validated when actually "we found a good SL/TP combo attached to a weak entry."

2. **Walk-forward with grid search** — if grid search cannot run exhaustively (C-06), walk-forward operates on a poorly explored parameter space. WFA validates overfit of a bad search, not robustness of a good strategy.

3. **100 trade minimum with limit orders and single position** — limit orders at pivot zones may produce 30–50 trades over 5 years. Gate fails permanently. Team loosens gate. Gate becomes meaningless.

### Better architecture: Hypothesis-Isolated Validation Protocol

Separate H001 into testable sub-claims:

```
H001-a: Do pivot zones contain price reversals? (price action study, no orders)
H001-b: Do limit orders at zones fill at useful frequency? (fill rate study)
H001-c: Do filled trades have positive expectancy? (trade simulation)
H001-d: Does edge survive OOS walk-forward? (robustness)
```

Each sub-claim has its own metrics and gates. V1.0 targets H001-a through H001-c. H001-d is V1.1.

**Reason this is better:** If H001-a fails (price doesn't reverse at zones), stop before building order infrastructure. Fail fast on the actual claim, not on a composite score distorted by fill assumptions and exit optimization.

---

## Proposed Revised Architecture

### Architecture Name: Single-Brain, Dual-Adapter

```
                    ┌─────────────────────────┐
                    │      lpr-core           │
                    │  (Domain + Strategy)    │
                    │                         │
                    │  C++20 in V1.5          │
                    │  OR Python-only in V1   │
                    └───────────┬─────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                 │
    ┌─────────▼──────┐ ┌───────▼───────┐ ┌───────▼───────┐
    │ Research Adapter │ │ Sim Adapter   │ │ Exec Adapter  │
    │ (Python CLI)     │ │ (Framework)   │ │ (MQL5 OMS)    │
    │                  │ │               │ │               │
    │ - optimize       │ │ - backtest    │ │ - read manifest│
    │ - statistics     │ │ - fill model  │ │ - place orders │
    │ - experiments    │ │ - friction    │ │ - manage SL/TP │
    └─────────┬────────┘ └───────┬───────┘ └───────┬───────┘
              │                  │                 │
    ┌─────────▼──────────────────▼─────────────────▼───────┐
    │                  lpr-data                            │
    │  Parquet bars │ SQLite experiments │ Manifests      │
    └──────────────────────────────────────────────────────┘
```

### Component Responsibilities (Revised)

| Component | Owns | Does NOT Own |
|-----------|------|--------------|
| **lpr-core** | Pivot, ADR, zones, signal logic, risk rules (pure) | I/O, broker calls, logging |
| **Research Adapter** | Optimization, statistics, experiment management | Domain math, fill simulation |
| **Sim Adapter** | Event-driven backtest, order state, friction | Strategy decisions |
| **Exec Adapter (MQL5)** | Read manifest, place/manage orders, log fills | Pivot/ADR/zone computation |
| **lpr-data** | Bar storage, experiment DB, promoted manifests | Business logic |

### V1 Implementation Sequence (Revised)

| Week | Deliverable | Current Design Equivalent |
|------|-------------|--------------------------|
| 1 | H001 hypothesis doc + sub-claims H001-a/b/c/d | Same |
| 1 | Single experiment YAML config + Pydantic validation | Schema + hierarchy + YAML spec |
| 2 | Domain engines in Python (pure functions) + unit tests | Python + MQL5 domain engines |
| 2 | H001-a price action study (reversal at zones?) | Not in current design |
| 3 | Sim adapter with existing framework | Custom backtest engine |
| 3 | First full backtest with penetration fill model | Touch-fill backtest |
| 4 | Random search optimization (500 trials) | Grid search (infeasible) |
| 4 | SQLite experiment registry | JSON file registry |
| 5 | MQL5 exec adapter (manifest reader + OMS) | Full MQL5 strategy reimplementation |
| 5 | Demo account test with manifest delivery | Parity check + full EA |
| 6 | H001-c results + statistical report | Promotion pipeline + validation gates |

**Estimated time to first meaningful result:** 3 weeks (vs 6–8 weeks in current design).

---

## What the Current Design Gets Right (Do Not Change)

Credit where due — these decisions are sound and should be retained:

| Decision | Why it stands |
|----------|---------------|
| **Research-first philosophy** | Correct north star |
| **No indicators in V1 (DD-014)** | Scientific isolation of H001 |
| **Schema-driven parameters principle (DD-009)** | Right goal; simplify implementation, not principle |
| **DecisionRecords / structured logging (DD-023)** | Essential for explainability and future AI |
| **Centralized risk engine concept (DD-025)** | Correct boundary; simplify V1 implementation |
| **Event-driven simulation semantics (DD-015 goal)** | Correct; achieve via adapter, not custom engine |
| **Walk-forward as validation (DD-019 goal)** | Correct; defer enforcement to V1.1 |
| **Parquet for bar data (DD-021)** | Correct choice |
| **Monorepo (DD-006)** | Correct for shared contracts |
| **Documented assumptions (A-001–A-010)** | Excellent practice; revise A-005 default |

---

## Decision Change Recommendations

| Current | Recommended | Priority |
|---------|-------------|----------|
| DD-008: Dual domain implementation | DD-008-R: Python-only domain V1; MQL5 reads manifest. C++ core in V1.5 | **P0** |
| DD-015: Custom backtest engine | DD-015-R: Framework adapter (NautilusTrader/Backtrader) | **P0** |
| DD-018: Grid search primary | DD-018-R: Random search → local grid → WFA | **P0** |
| A-005: Touch = fill | A-005-R: Penetration default, touch as sensitivity | **P0** |
| DD-007: YAML + JSON Schema | DD-007-R: Pydantic-validated experiment YAML (V1); schema codegen (V1.2) | **P1** |
| DD-017: JSON experiment registry | DD-017-R: SQLite from V1 | **P1** |
| DD-004: 5-layer architecture | DD-004-R: 3-concern model (Core / Application / Adapters) | **P1** |
| DD-016: Gated promotion V1 | DD-016-R: Manual promotion V1; automated V1.2 | **P2** |
| DD-005: Thin EA with full strategy | DD-005-R: True thin EA — manifest reader + OMS only | **P0** |
| New: H001 sub-claims | Add H001-a/b/c/d phased validation protocol | **P1** |

---

## Final Assessment

The current architecture is **well-documented enterprise design applied to a startup-phase research question**. It will produce excellent documentation, a comprehensive folder structure, and zero trading insight for the first two months.

The project's stated goal is to validate H001 with statistical evidence. The revised architecture above optimizes for:

1. **Time to first falsifiable result** (3 weeks vs 8 weeks)
2. **Zero research–execution divergence** (manifest or C++ core vs parity tax)
3. **Honest fill modeling** (penetration default vs optimistic bias)
4. **Feasible optimization** (random search vs 1.8B grid points)
5. **Incremental governance** (manual promotion V1 vs process-before-proof)

The current design is not wrong in direction. It is wrong in **timing and boundary placement**. Build the platform after the hypothesis survives contact with data — not before.

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Review | Initial adversarial review |

---

*End of Architecture Review*
