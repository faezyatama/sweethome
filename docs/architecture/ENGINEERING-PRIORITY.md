# LPR Framework — Engineering Priority Order

| Field | Value |
|-------|-------|
| **Document ID** | LPR-EPO-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §03.2](../SRS.md#032-engineering-priority-order-binding), [SRS.md §19](../SRS.md#19-milestones) |

---

## Policy Statement

> **The project is NOT allowed to optimize for profit before it optimizes for correctness.**

Every design choice, implementation trade-off, research decision, and promotion gate MUST respect the priority order below. A lower-priority concern **never** justifies compromising a higher-priority one.

When priorities conflict, **the higher tier wins**. Deferral of a lower tier must be **explicit and documented** — never silent.

---

## Priority Stack

```
┌─────────────────────────────────────────┐
│  1. Correctness                         │  ← highest — never trade away
├─────────────────────────────────────────┤
│  2. Reproducibility                     │
├─────────────────────────────────────────┤
│  3. Testability                         │
├─────────────────────────────────────────┤
│  4. Maintainability                     │
├─────────────────────────────────────────┤
│  5. Performance                         │
├─────────────────────────────────────────┤
│  6. Profitability                       │  ← lowest — earned only after 1–5
└─────────────────────────────────────────┘
```

| Rank | Priority | One-Line Definition |
|------|----------|---------------------|
| **1** | **Correctness** | Domain logic, data handling, and reported metrics reflect mathematical and statistical truth |
| **2** | **Reproducibility** | Identical inputs (data, config, seed, commit) produce identical outputs |
| **3** | **Testability** | Every behavior is verifiable in isolation through automated pass/fail tests |
| **4** | **Maintainability** | Code and docs can be changed safely without hidden coupling or God classes |
| **5** | **Performance** | System meets documented NFR latency and throughput targets |
| **6** | **Profitability** | Strategy expectancy, Sharpe, and promotion metrics after all above are satisfied |

---

## Table of Contents

1. [Priority Definitions](#1-priority-definitions)
2. [Binding Rules](#2-binding-rules)
3. [Conflict Resolution](#3-conflict-resolution)
4. [Application by Activity](#4-application-by-activity)
5. [Violations & Merge Blockers](#5-violations--merge-blockers)
6. [Compliance Checklist](#6-compliance-checklist)

---

## 1. Priority Definitions

### 1. Correctness

**What it means:**

- Pivot, ADR, zone, fill, and metric formulas match documented specifications
- No silent data mutation, off-by-one session errors, or incorrect statistical calculations
- Research results reflect what the code actually does — not what we wish it did
- Promotion decisions based on metrics that were computed correctly

**Verified by:** Unit tests, golden fixtures, formula docs (`core/formulas/`), completion criterion 6

**Violations:** Touch-fill bias accepted because it shows better reversal rate; rounding errors ignored; wrong session boundary hidden behind "good enough" backtest

---

### 2. Reproducibility

**What it means:**

- Same experiment YAML + data version + git commit + random seed → identical metrics and artifacts
- Experiment registry stores full lineage (config hash, data hash, commit SHA)
- No non-deterministic behavior without explicit seed control and documentation
- Reproduce command works for every published result

**Verified by:** Reproducibility milestone tests (M2-T2, M4-T3, M5-T4, M8), sign-off records

**Violations:** Optimization results that change on re-run; missing seed; undocumented floating-point ordering differences

---

### 3. Testability

**What it means:**

- Domain logic testable without MT5, network, or live broker
- Every milestone delivers 4–7 pass/fail tests scoped to its functionality
- Regression suite (48 tests) never weakened to greenwash CI
- Ports enable mock injection; no hidden singletons

**Verified by:** Milestone tests (MT-01–MT-04), completion checklist criterion 2

**Violations:** Skipping tests to meet deadline; deleting failing regression test; untestable static calls in domain

---

### 4. Maintainability

**What it means:**

- Clean Architecture rings respected; dependency rules enforced
- Single Responsibility — no God classes
- Frozen interfaces extended additively; breaking changes require ADR
- Documentation matches merged code

**Verified by:** Import-lint, module review checklist, completion criterion 6, criterion 3

**Violations:** Quick hack in domain to avoid new port; duplicated logic across modules; docs not updated with code

---

### 5. Performance

**What it means:**

- Milestone NFR targets met on reference hardware (within completion criterion 2)
- Optimization applied **after** correctness and reproducibility are proven — not before
- Performance work does not remove tests, logging, or audit trails

**Verified by:** Performance benchmarks (within criterion 2), NFR-PF-* requirements

**Violations:** Removing DecisionRecords to speed backtest; vectorizing before golden fixtures pass; C++ rewrite before M8 without ADR

---

### 6. Profitability

**What it means:**

- Strategy expectancy, win rate, drawdown, and promotion metrics
- Hypothesis validation or falsification (H001-a/b/c/d)
- **Lowest priority** — never pursued at the expense of tiers 1–5

**Verified by:** H001 research gates, validation pipeline (M6), final verdict (M8)

**Violations:** Promoting config with failing reproducibility because Sharpe is high; skipping walk-forward to deploy faster; cherry-picking date ranges without documenting selection bias

---

## 2. Binding Rules

| Rule | Requirement |
|------|-------------|
| **EPO-01** | Correctness is non-negotiable — no milestone, promotion, or live deployment bypasses it |
| **EPO-02** | Reproducibility MUST pass before optimization results (M5) or promotion (M6) are trusted |
| **EPO-03** | Untested code MUST NOT merge — testability precedes feature velocity |
| **EPO-04** | Maintainability rules (Clean Architecture, ADR, scope discipline) apply even under schedule pressure |
| **EPO-05** | Performance optimization MUST NOT remove or weaken correctness, reproducibility, or test coverage |
| **EPO-06** | Profitability metrics MUST NOT override a failed research gate or falsified sub-claim |
| **EPO-07** | Any intentional deferral of a lower priority MUST be documented in ADR or milestone sign-off |

---

## 3. Conflict Resolution

When two priorities conflict, apply this protocol:

```
Conflict detected (e.g., "faster backtest vs reproducible fill model")
        ↓
Identify both priorities on the stack
        ↓
Higher rank wins automatically
        ↓
Document deferral of lower rank (ADR or sign-off note)
        ↓
Never merge silent compromise of higher rank
```

### Resolution Examples

| Conflict | Winner | Correct Action |
|----------|--------|----------------|
| High Sharpe vs failing M2 reproducibility test | Reproducibility (2) | Fix pipeline; do not promote |
| Faster backtest vs penetration-fill correctness | Correctness (1) | Keep penetration fill; optimize later |
| Skip unit tests vs hit M3 deadline | Testability (3) | Delay milestone; do not skip tests |
| Add God class vs ship M4 faster | Maintainability (4) | Split module; follow SRP |
| Cache ADR vs pass M1 golden fixtures | Correctness (1) | Fix engine first; cache only after fixtures pass |
| Deploy live vs incomplete walk-forward | Correctness + Reproducibility (1, 2) | Complete M6 gates first |

---

## 4. Application by Activity

### 4.1 Code & Architecture

| Activity | Priority Order Applied |
|----------|------------------------|
| Domain engine implementation | Correctness → Testability → Maintainability |
| Port / adapter design | Maintainability → Testability |
| Performance tuning | Only after milestone tests pass |
| Refactoring | Maintainability — must not break regression |

### 4.2 Research & Validation

| Activity | Priority Order Applied |
|----------|------------------------|
| H001-a reversal study (M2) | Correctness of metrics → Reproducibility |
| Backtest (M3) | Correct fill model → Reproducible runs |
| Optimization (M5) | Reproducible search → then evaluate profitability |
| Walk-forward (M6) | Statistical validity → then promotion |
| H001 verdict (M8) | Falsification honest even if profitability negative |

### 4.3 Milestone Completion Checklist

The 8 criteria map to the priority stack:

| Criterion | Primary Priority Served |
|-----------|------------------------|
| 1. Compiles successfully | Correctness (build integrity) |
| 2. Passes all milestone tests | Correctness, Testability, Reproducibility, Performance |
| 3. Documentation updated | Maintainability, Reproducibility |
| 4. Logging implemented | Correctness, Maintainability |
| 5. Error handling implemented | Correctness, Testability |
| 6. Architecture review passed | Maintainability, Testability |
| 7. No TODO in production code | Maintainability, Correctness |
| 8. No duplicated logic introduced | Maintainability, Correctness |

**Criterion 2 rule:** Performance benchmarks **cannot** pass by removing tests, fixtures, or audit logging (EPO-05).

### 4.4 Optimization & Promotion

```
Profitability is evaluated LAST:

Correct formulas + reproducible pipeline + passing tests
        ↓
Optimization finds best parameters WITHIN valid space
        ↓
Validation gates test statistical robustness
        ↓
ONLY THEN → promotion / live deployment decision
```

**Prohibited:** "This parameter set makes money — ship it" without reproducibility and validation gates.

---

## 5. Violations & Merge Blockers

The following are **automatic merge blockers**:

| Violation | Priority Breached |
|-----------|-------------------|
| Merge with failing unit or regression tests | Testability (3), Correctness (1) |
| Non-reproducible experiment marked as promoted | Reproducibility (2) |
| Domain imports forbidden adapter/framework | Maintainability (4), Correctness (1) |
| Performance patch removes DecisionRecords or golden fixtures | Performance (5) over Correctness (1) |
| Promotion with failing walk-forward because of high Sharpe | Profitability (6) over Correctness (1) |
| Skip ADR for breaking change to ship faster | Maintainability (4) |
| Cherry-picked backtest window without documented ADR | Profitability (6) over Correctness (1) |

---

## 6. Compliance Checklist

Before milestone sign-off:

- [ ] All domain outputs verified against formula docs and golden fixtures (**Correctness**)
- [ ] Reproduce command produces identical metrics (**Reproducibility**)
- [ ] All Mx tests + regression suite pass (**Testability**)
- [ ] No dependency rule violations; no new God classes (**Maintainability**)
- [ ] Performance targets met without removing audit trail (**Performance**)
- [ ] Research gates evaluated honestly — falsification accepted if warranted (**Profitability** subordinate)

---

## Relationship to Other Policies

| Policy | Relationship |
|--------|--------------|
| [SCOPE-DISCIPLINE.md](SCOPE-DISCIPLINE.md) | Enforces maintainability; SD-02 defers performance until targets fail |
| [MILESTONE-ACCEPTANCE-GATE.md](MILESTONE-ACCEPTANCE-GATE.md) | Gates implement priority verification |
| [MILESTONE-TEST-POLICY.md](MILESTONE-TEST-POLICY.md) | Testability and regression enforce tiers 1–3 |
| [ADR-POLICY.md](ADR-POLICY.md) | Documents intentional trade-offs (EPO-07) |
| [ARCHITECTURE.md §9](ARCHITECTURE.md#9-decision-priority-framework) | Extension decisions — subordinate to this stack |
| [MISSION.md](../MISSION.md) | Project mission — profitability subordinate to research quality |
| [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) | Ten binding principles — research first, no magic numbers, reproducibility |

**This document is the supreme priority order** (subordinate only to the [Constitution](../CONSTITUTION.md)). When any other policy appears to conflict with EPO-01 through EPO-07, this document governs — in service of the [Mission](../MISSION.md) and [Core Principles](CORE-PRINCIPLES.md).

---

*End of Engineering Priority Order*
