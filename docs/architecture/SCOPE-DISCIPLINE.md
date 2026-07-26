# LPR Framework — Scope Discipline Policy

| Field | Value |
|-------|-------|
| **Document ID** | LPR-SDP-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §19](../SRS.md#19-milestones), [MILESTONE-TEST-POLICY.md](MILESTONE-TEST-POLICY.md) |

---

## Policy Statement

> **Features explicitly deferred MUST NOT appear before their milestone.**

Additionally:

- **Correctness before profitability** — see [ENGINEERING-PRIORITY.md](ENGINEERING-PRIORITY.md)
- **No premature optimization**
- **No hidden implementation**
- **No experimental code**
- **No placeholder classes**
- **No partial AI modules**
- **No unfinished features**

Every file merged to the main branch must be **complete, tested, and within current milestone scope**. Violations are **merge blockers**.

---

## Table of Contents

1. [Scope Discipline Rules](#1-scope-discipline-rules)
2. [Deferred Feature Registry](#2-deferred-feature-registry)
3. [Prohibited Patterns](#3-prohibited-patterns)
4. [Allowed vs Prohibited by Milestone](#4-allowed-vs-prohibited-by-milestone)
5. [AI Readiness vs Partial AI](#5-ai-readiness-vs-partial-ai)
6. [Code Review & CI Enforcement](#6-code-review--ci-enforcement)
7. [Compliance Checklist](#7-compliance-checklist)

---

## 1. Scope Discipline Rules

### SD-01: Deferred Features Stay Deferred

Features listed in the [Deferred Feature Registry](#2-deferred-feature-registry) **must not exist in code, config, or wiring** until their assigned milestone begins.

| Violation | Example |
|-----------|---------|
| M3 code imports SQLite | SQLite is M4 |
| M1 domain contains backtest loop | Backtest is M3 |
| M0 defines `BayesianOptimizer` stub | Optimization is M5 |
| M7 EA computes pivot internally | Domain in MQL5 prohibited in V1 |
| M4 wires walk-forward gate | Validation is M6 |

**Test:** If the feature is not in the current milestone's "Deliverables" and not in regression scope, it must not be merged.

### SD-02: No Premature Optimization

Optimization infrastructure appears **only at M5**. Before M5:

| Prohibited Before M5 | Permitted |
|---------------------|-----------|
| `IOptimizer` implementations | Schema-defined parameters in config (M0) |
| `RunOptimization` use case | Single-parameter manual runs via CLI flags |
| Optuna / hyperparameter libraries | Fixed-parameter backtest (M3–M4) |
| Grid search scripts | Documented parameter defaults (M0) |
| Parameter sweep loops in use cases | — |

**Rule:** Parameters are **declarable** from M0. Parameter **sweeping** is M5 only.

**Rule:** Performance micro-optimization (caching, vectorization, C++ core) before M8 acceptance is premature unless a milestone test fails due to performance (document in ADR).

### SD-03: No Hidden Implementation

All behavior must be **explicit, tested, and documented**. Prohibited:

| Hidden Pattern | Required Instead |
|----------------|------------------|
| Logic in comments ("TODO: implement later") | Implement fully or do not merge |
| Dead code paths guarded by `if False` | Remove or implement in correct milestone |
| Undocumented `**kwargs` changing behavior | Named parameters in config schema |
| Feature flags enabling deferred features | Milestone gating only |
| Magic constants not in experiment YAML | All tunables in config (M0) |
| Behavior only in local uncommitted scripts | CLI command + tests in repo |

**Rule:** If it affects trading decisions, metrics, or execution — it must be in a named module, covered by a milestone test, and listed in milestone deliverables.

### SD-04: No Experimental Code

Experimental code **does not merge** to the main branch.

| Prohibited | Permitted |
|------------|-----------|
| `experiments/` scratch code imported by production | Git branches for exploration |
| `notebooks/` logic copied into domain without tests | Notebooks for analysis only — not imported |
| `# experimental` modules in `research/lpr/` | Local dev branches discarded or promoted fully |
| `try/except: pass` swallowing untested paths | Explicit `Result` errors with codes |
| Alternative algorithms behind undocumented toggles | One algorithm per domain engine until ADR |

**Rule:** Main branch = production milestone code only. Exploration happens on feature branches and is either deleted or completed before merge.

### SD-05: No Placeholder Classes

Placeholder and stub classes are **prohibited** on main branch.

| Prohibited | Example |
|------------|---------|
| `class BayesianOptimizer: pass` | Wait until M5 |
| `def optimize(self): raise NotImplementedError` | Do not create the class |
| `IStrategy` stub with empty methods in M0 | M0 ports are `Protocol` types only — no impl bodies |
| `TODO` / `FIXME` / `XXX` in production modules | Complete implementation or omit file |
| Abstract class with all methods raising | Use `typing.Protocol` without impl until milestone |

**M0 exception:** Port definitions in `ports.py` are **`typing.Protocol`** declarations — not classes with method bodies. No `NotImplementedError` stubs.

```python
# ✅ M0 — Protocol only (no implementation)
class IStrategy(Protocol):
    def on_bar(self, bar: Bar) -> Result[None, Error]: ...

# ❌ M0 — placeholder class
class IStrategy:
    def on_bar(self, bar): raise NotImplementedError
```

### SD-06: No Partial AI Modules

AI and ML code is **deferred to M15**. Before M15:

| Prohibited | Permitted (AI-readiness, not AI) |
|------------|----------------------------------|
| `import torch`, `sklearn`, ONNX inference | Structured `DecisionRecord` export (M4) |
| `RegimeClassifier` implementation | Port name reserved in docs only — no code until M15 |
| `IFeatureProvider` with model loading | — |
| Training scripts, model weights in repo | — |
| AI parameter suggestion engine | — |
| Comments like "future AI will use this" in domain logic | DecisionRecord JSON schema (M4) |

**Rule:** "AI-ready" means **data structures** (DecisionRecords, experiment registry) — not partial model code.

### SD-07: No Unfinished Features

Every merged feature must be **complete within its milestone scope**:

| Criterion | Requirement |
|-----------|-------------|
| **Functional** | All public methods work — no stubs |
| **Tested** | Covered by milestone test(s) MT-02 |
| **Wired** | Registered in composition root if applicable |
| **Documented** | Listed in milestone deliverables (SRS §19) |
| **No dangling** | No unused modules, no orphan files |

**Definition of unfinished:** A module exists but is not wired, not tested, or not listed in deliverables.

**Rule:** Do not merge "80% done" features. Split work so each merge completes one milestone increment.

---

## 2. Deferred Feature Registry

Features **explicitly deferred** with target milestone. **Must not appear before target.**

### V1 Milestones (M0–M8)

| Feature | Deferred Until | Must Not Appear Before |
|---------|----------------|------------------------|
| Domain engines (Pivot, ADR, Zones) | M1 | M0 |
| Reversal study (`StudyReversalsAtZones`) | M2 | M1 |
| Backtest engine (`RunBacktest`, `SimAdapter`) | M3 | M2 |
| Fill models (`PenetrationFill`, `TouchFill`) | M3 | M2 |
| `DailyPivotReversalStrategy` | M3 | M2 |
| Metrics (`ComputeMetrics`) | M4 | M3 |
| SQLite experiment repository | M4 | M3 |
| DecisionRecord logging | M4 | M3 |
| Optimizer (`IOptimizer`, `RunOptimization`) | M5 | M4 |
| Random / grid search | M5 | M4 |
| Validation gates (`IValidationGate`) | M6 | M5 |
| Walk-forward analysis | M6 | M5 |
| Fill sensitivity analysis | M6 | M5 |
| MQL5 ExecAdapter | M7 | M6 |
| Manifest generation / reader | M7 | M6 |
| Demo live execution | M7 | M6 |
| H001 final verdict report | M8 | M7 |
| Reproduce command | M8 | M7 |

### Post-V1 (M9+)

| Feature | Deferred Until |
|---------|----------------|
| Monte Carlo gate | M9 |
| Bootstrap CI | M9 |
| Multi-symbol support | M10 |
| C++ computation core | M11 |
| H002 strategy | M12 |
| Trend filter chain (`IFilter`) | M13 |
| Automated promotion pipeline | M14 |
| AI / ML modules | M15 |
| Web dashboard / REST API | V3.2 (post-M15) |
| Telegram notifications | Not scheduled — propose ADR |
| Technical indicators | V2.2+ |
| Tick-level backtest | V2.0 |
| Bayesian optimizer | V2.1 |
| EventBus | Never (prohibited pattern) |

### V1 Permanently Out of Scope (Until Explicit ADR)

From SRS §02.3 — must not appear in V1 (M0–M8) at all:

- Technical indicators (RSI, MACD, MA, etc.)
- AI / ML models
- Trend filters
- Multi-symbol portfolio
- Web dashboard / REST API
- Tick-level microstructure

---

## 3. Prohibited Patterns

### 3.1 Code Patterns (Merge Blockers)

```python
# ❌ Placeholder class
class WalkForwardEngine:
    def run(self): raise NotImplementedError

# ❌ Hidden deferred feature
ENABLE_AI = False  # set True when ready
if ENABLE_AI:
    score = model.predict(x)

# ❌ Experimental import in production
from experiments.scratch import fast_backtest

# ❌ Partial AI
class RegimeClassifier:
    def load_model(self, path): ...  # M15 only

# ❌ Premature optimization
from optuna import create_study  # M5 only

# ❌ Unfinished — exists but unwired
class LocalGridOptimizer:  # no registration in composition root
    ...
```

### 3.2 File & Directory Patterns

| Pattern | Verdict |
|---------|---------|
| `research/lpr/**/_experimental/` | ❌ Prohibited on main |
| `**/TODO_*.py` | ❌ Prohibited |
| `**/placeholder_*.py` | ❌ Prohibited |
| `**/stub_*.py` | ❌ Prohibited |
| `notebooks/` importing into `lpr.domain` | ❌ Prohibited |
| `research/tests/milestones/m{N+1}/` before M{N} complete | ❌ Prohibited unless tests are `@pytest.mark.skip` with milestone tag — prefer wait |

### 3.3 MQL5 Patterns

```cpp
// ❌ Domain engine in MQL5 before M11 C++ core decision
class CPivotEngine { ... }  // V1: Python only + manifest

// ❌ Placeholder
class CWalkForwardGate {
   double Run() { return 0; }  // stub
};

// ❌ Hidden broker calls outside adapter
void CStrategy::OnBar() {
   OrderSend(...);  // must go through IBrokerAdapter
}
```

### 3.4 Comment Markers (Review Flags)

These markers in `research/lpr/` or `execution/mql5/` trigger review rejection:

```
TODO    FIXME    HACK    XXX    TEMP    WIP
NotImplementedError    pass  # placeholder
experimental    prototype    stub
```

**Exception:** `docs/`, `notebooks/`, and git branch names may use these freely — not production code.

---

## 4. Allowed vs Prohibited by Milestone

| Current Milestone | May Merge | Must NOT Merge |
|-------------------|-----------|----------------|
| **M0** | Protocols, Pydantic config, folder scaffold, schemas, hypothesis doc | Domain engines, backtest, SQLite, MQL5, optimizers, AI |
| **M1** | Domain engines, value objects, domain tests | Backtest, repository, strategy, MQL5 |
| **M2** | Reversal study, minimal bar repo | Orders, fills, metrics DB, optimizer |
| **M3** | Backtest, strategy, fill models | SQLite persistence, optimizer, validation, MQL5 |
| **M4** | Metrics, SQLite repo, DecisionRecords | Optimizer, walk-forward, MQL5 |
| **M5** | Optimizers, RunOptimization | Walk-forward gates, MQL5 |
| **M6** | Validation gates, walk-forward | MQL5 exec, automated promotion |
| **M7** | MQL5 adapters, manifest | Dashboard, AI, multi-symbol |
| **M8** | Report, reproduce, verdict | H002, filters, new features |

---

## 5. AI Readiness vs Partial AI

Goal G-07 ("Design for future AI integration") means **data export readiness** — not partial AI code.

| AI-Ready (Permitted) | Partial AI (Prohibited until M15) |
|----------------------|-----------------------------------|
| `DecisionRecord` JSON schema (M4) | `RegimeClassifier` class |
| Experiment registry with full lineage (M4) | Model training scripts |
| Structured log export | ONNX / PyTorch inference |
| Feature vectors in DecisionRecord metadata field (optional, M4) | AI parameter suggestion |
| Documented `IFeatureProvider` port in architecture docs | Any `IFeatureProvider` implementation |
| Reserved port name in `ports.py` as commented Protocol outline | Uncommented AI port with stub methods |

**Rule:** Export data now. Build models later.

---

## 6. Code Review & CI Enforcement

### 6.1 Automated Checks (CI)

| Check | Detects |
|-------|---------|
| Import boundary lint | Domain importing adapters, SQLite, optuna, torch |
| Forbidden path glob | `**/stub_*.py`, `**/_experimental/**` |
| Deferred import denylist | `optuna`, `torch`, `sklearn`, `MetaTrader5` in domain/ |
| TODO scanner on `research/lpr/`, `execution/mql5/` | Hidden unfinished code |
| Milestone tag on PR | PR must declare target milestone Mx |
| Regression suite | MT-04 non-regression |

### 6.2 PR Requirements

Every PR must declare:

```markdown
## Milestone: M3
## Scope: Backtest engine only (SD-01)
## Deferred features touched: None
## Placeholder classes: None
## Milestone tests added: M3-T1, M3-T2
## Regression: M0–M2 pass
```

**Merge blocked if:** deferred feature appears, placeholder class added, milestone tests missing, regression fails.

### 6.3 Review Questions

1. Does this PR introduce any feature from the Deferred Registry before its milestone?
2. Are all new classes fully implemented and tested?
3. Are there any `NotImplementedError`, empty methods, or TODO in production paths?
4. Is any AI/ML code present before M15?
5. Is any optimization code present before M5?
6. Is all behavior visible in milestone deliverables and tests?

---

## 7. Compliance Checklist

### Author (Before PR)

- [ ] All code within current milestone scope (SD-01)
- [ ] No optimizer code before M5 (SD-02)
- [ ] No hidden toggles or dead paths (SD-03)
- [ ] No experimental modules on branch to merge (SD-04)
- [ ] No placeholder/stub classes (SD-05)
- [ ] No AI/ML imports or classes before M15 (SD-06)
- [ ] Every new module wired, tested, documented (SD-07)
- [ ] Milestone tests added (4–7 rule, MT-01)
- [ ] Regression suite passes (MT-04)

### Reviewer (Before Merge)

- [ ] PR milestone tag matches code scope
- [ ] Deferred Feature Registry cross-checked
- [ ] No prohibited comment markers in production code
- [ ] No unfinished features merged
- [ ] SRS §19 deliverables list updated if new modules added

---

## Related Documents

| Document | Scope |
|----------|-------|
| [MILESTONE-TEST-POLICY.md](MILESTONE-TEST-POLICY.md) | Test gates MT-01–MT-04 |
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Additive milestones only |
| [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) | Domain isolation |
| [SRS.md §19](../SRS.md#19-milestones) | Milestone deliverables and exclusions |
| [SRS.md §02.3](../SRS.md#023-out-of-scope-v1) | V1 out of scope |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-26 | LPR Architecture Team | Initial scope discipline policy |

---

*Deferred stays deferred. Complete code only. No stubs, no secrets, no AI before M15.*
