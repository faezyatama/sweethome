# LPR Framework — Core Principles

| Field | Value |
|-------|-------|
| **Document ID** | LPR-CP-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §03.1](../SRS.md#031-core-principles-binding), [MISSION.md](../MISSION.md) |

---

## Policy Statement

> **These ten principles govern every design choice, milestone deliverable, and merge decision.**

They derive from the [Mission](../MISSION.md) and are enforced by [Engineering Priority Order](ENGINEERING-PRIORITY.md), [Scope Discipline](SCOPE-DISCIPLINE.md), and [Acceptance Gate](MILESTONE-ACCEPTANCE-GATE.md).

Violation of any principle is a **merge blocker** unless an **Accepted ADR** documents an explicit, justified exception.

**Absolute prohibitions:** [NEVER-RULES.md](NEVER-RULES.md) — no ADR may authorize NV-01 through NV-06.

---

## The Ten Principles

```
 1. Research before implementation.
 2. Every hypothesis must be testable.
 3. Every parameter must be configurable.
 4. Every feature must have measurable value.
 5. Domain logic must remain platform independent.
 6. No magic numbers.
 7. No hidden assumptions.
 8. Backtests must be reproducible.
 9. Architecture must evolve without rewrites.
10. Simplicity is preferred over complexity.
```

---

## Table of Contents

1. [Principle Definitions](#1-principle-definitions)
2. [Enforcement Rules](#2-enforcement-rules)
3. [Policy Mapping](#3-policy-mapping)
4. [Violation Examples](#4-violation-examples)
5. [Compliance Checklist](#5-compliance-checklist)

---

## 1. Principle Definitions

### CP-01: Research before implementation

**Statement:** Research before implementation.

**Meaning:** Hypothesis formulation, sub-claim design, and pass/fail criteria are defined **before** infrastructure or feature code is written. Milestones answer research questions — they do not build infrastructure hoping research will follow.

**Enforced by:** Roadmap principles (§19.1), H001 sub-claims (M2→M8), Scope Discipline SD-01

**Violations:** Building optimization (M5) before backtest validates edge (M3); live EA before walk-forward (M6)

---

### CP-02: Every hypothesis must be testable

**Statement:** Every hypothesis must be testable.

**Meaning:** Every claim — H001-a/b/c/d and future hypotheses — defines explicit pass/fail criteria, falsification conditions, and milestone tests. Untestable claims are not hypotheses.

**Enforced by:** Milestone Test Policy (MT-01–MT-04), Statistics Strategy, H001 docs

**Violations:** "Price might reverse at pivot" without reversal rate threshold; strategy with no defined reject condition

---

### CP-03: Every parameter must be configurable

**Statement:** Every parameter must be configurable.

**Meaning:** Every tunable threshold — lookback, zone fraction, spread, slippage, gate threshold — is a **named, bounded, documented** parameter loaded from config. Not hardcoded. Not buried in source. **Value changes** require a [Decision Log](../decisions/README.md) entry with evidence before promotion.

**Enforced by:** FR requirements, Parameter Schema, SRS §03.5, DD-009

**Violations:** `lookback = 14` in engine code; gate threshold as class constant without config path

---

### CP-04: Every feature must have measurable value

**Statement:** Every feature must have measurable value.

**Meaning:** Every merged feature advances a milestone deliverable, passes milestone tests, or enables a documented research gate. Features without measurable research or engineering value are scope creep.

**Enforced by:** Scope Discipline SD-01, Milestone tests, Roadmap "working version" principle

**Violations:** Telegram notifications before M8; dashboard before hypothesis validated; speculative AI stub

---

### CP-05: Domain logic must remain platform independent

**Statement:** Domain logic must remain platform independent.

**Meaning:** Pivot, ADR, zones, strategy signals, and risk rules have **zero** dependencies on MT5, MQL5, SQLite, CSV, Telegram, UI, or broker APIs. Platform code lives in adapters only.

**Enforced by:** [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md), [ADR-001](../adr/ADR-001-clean-architecture.md), Clean Architecture Domain ring

**Violations:** `import MetaTrader5` in domain; SQL query in `ADREngine`; pivot math in MQL5 V1

---

### CP-06: No magic numbers

**Statement:** No magic numbers.

**Meaning:** No unexplained numeric literals in domain, application, or strategy code. Every number traces to a named parameter, documented constant, or formula specification.

**Enforced by:** G-03, Parameter Schema, code review, SRS §08.3 Coding Standards

**Violations:** `0.382` zone fraction hardcoded; `if reversal > 0.3` without named parameter; TTL = 3600 inline

---

### CP-07: No hidden assumptions

**Statement:** No hidden assumptions.

**Meaning:** Every assumption is explicit — documented in DESIGN-DECISIONS (A-XXX), ADR, or hypothesis doc — with validation criteria and revision trigger. Silent defaults are prohibited.

**Enforced by:** SRS §08.2.2 Assumption Format, Design Decision Standards, ADR policy

**Violations:** Undocumented session boundary; assumed touch-fill without ADR; implicit "market open" definition

---

### CP-08: Backtests must be reproducible

**Statement:** Backtests must be reproducible.

**Meaning:** Same data version + experiment config + git commit + random seed → identical trades, metrics, and artifacts. Every published result includes a reproduce command.

**Enforced by:** M2-T2, M4-T3, M5-T4, M8 reproduce test, Experiment Registry, EPO-02

**Violations:** Non-deterministic optimization; missing seed; results without config hash; floating-point drift undocumented

---

### CP-09: Architecture must evolve without rewrites

**Statement:** Architecture must evolve without rewrites.

**Meaning:** New capabilities plug in through stable ports and new modules — core domain and frozen interfaces are not rewritten. **Built Once. Extended Forever.**

**Enforced by:** [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md), [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md), ARCHITECTURE.md

**Violations:** Modifying frozen `IStrategy` for new filter; rewriting `RunBacktest` for tick data; God class refactor mid-milestone

---

### CP-10: Simplicity is preferred over complexity

**Statement:** Simplicity is preferred over complexity.

**Meaning:** When two designs satisfy the same requirement, choose the simpler one — fewer layers, fewer abstractions, fewer files. Complexity requires justification in ADR.

**Enforced by:** Scope Discipline, Architecture Review gate, EPO-04 maintainability

**Violations:** EventBus before needed; 5-layer config hierarchy in V1; custom backtest engine when adapter suffices; premature C++ core

---

## 2. Enforcement Rules

| Rule | Requirement |
|------|-------------|
| **CP-R01** | All ten principles apply from M0 — no "we'll fix it later" |
| **CP-R02** | Code review MUST verify compliance before merge |
| **CP-R03** | Completion criterion 6 (Architecture review) checks CP-05, CP-09, CP-10 |
| **CP-R04** | Completion criterion 2 (Milestone tests) checks CP-02, CP-08 |
| **CP-R05** | Parameter schema audit checks CP-03, CP-06 |
| **CP-R06** | Hypothesis docs check CP-02, CP-07 |
| **CP-R07** | Complexity beyond milestone scope requires ADR (CP-10) |

---

## 3. Policy Mapping

| Principle | Primary Policies |
|-----------|-----------------|
| CP-01 Research first | Roadmap §19.1, Scope Discipline, Mission |
| CP-02 Testable hypothesis | Milestone Test Policy, Statistics Strategy |
| CP-03 Configurable parameters | Parameter Schema, FR-DC-*, SRS §03.5 |
| CP-04 Measurable value | Scope Discipline SD-01, Milestone deliverables |
| CP-05 Platform-independent domain | Dependency Rules, ADR-001, Clean Architecture |
| CP-06 No magic numbers | G-03, Coding Standards, Parameter Schema |
| CP-07 No hidden assumptions | SRS §08.2.2, DESIGN-DECISIONS A-XXX, ADR |
| CP-08 Reproducible backtests | Engineering Priority EPO-02, Experiment Registry |
| CP-09 Evolve without rewrites | Extensibility Contract, Interface Freeze |
| CP-10 Simplicity | Architecture Review, Scope Discipline, ADR for complexity |

---

## 4. Violation Examples

| Principle | Violation | Correct Action |
|-----------|-----------|----------------|
| CP-01 | Implement MQL5 EA at M2 | Wait until M7 after M6 validation |
| CP-02 | H001 with no falsification criteria | Document reject conditions in hypothesis doc |
| CP-03 | Hardcoded ADR lookback | Add to parameter schema with bounds |
| CP-04 | Add web UI at M4 | Defer — not in milestone scope |
| CP-05 | SQLite import in PivotEngine | Move to ExperimentRepository adapter |
| CP-06 | `zone_width = adr * 0.25` inline | Named parameter `zone_adr_fraction` |
| CP-07 | Assume NY session close without doc | ADR-002 session boundary |
| CP-08 | Optimization results differ on re-run | Fix seed handling; block promotion |
| CP-09 | Modify frozen port for new feature | New sibling port + ADR if needed |
| CP-10 | Build custom event bus at M0 | Use direct calls; add complexity when proven needed |

---

## 5. Compliance Checklist

Before milestone sign-off:

- [ ] **CP-01** — Research question for Mx answered before M(x+1) begins
- [ ] **CP-02** — All hypothesis sub-claims have pass/fail tests
- [ ] **CP-03** — All tunable values in parameter schema or experiment YAML
- [ ] **CP-04** — Every merged file maps to milestone deliverable
- [ ] **CP-05** — Domain import-lint clean (no forbidden dependencies)
- [ ] **CP-06** — No unexplained numeric literals in domain/application
- [ ] **CP-07** — All assumptions documented with validation criteria
- [ ] **CP-08** — Reproduce command verified for Mx artifacts
- [ ] **CP-09** — No frozen port modifications without ADR
- [ ] **CP-10** — No unjustified complexity introduced

---

## Supporting Research Doctrine

These operational doctrines **derive from** the ten principles above:

| Doctrine | Derives From |
|----------|--------------|
| **Data First** | CP-01, CP-08 — decisions from versioned data |
| **Statistics First** | CP-02, CP-04 — promotion requires statistical gates |
| **Research First** | CP-01 — validation before live deployment |
| **Optimization First** | CP-03 — every threshold is a named parameter |
| **Explainability** | CP-02, CP-07 — decision records and documented assumptions |
| **Falsifiability** | CP-02 — hypotheses define reject conditions |

---

## Document Hierarchy

```
Constitution (supreme authority)
    ↓
Mission (why)
    ↓
Core Principles (CP-01–CP-10)
    ↓
Never Rules (NV-01–NV-06)  ← absolute prohibitions
    ↓
Engineering Priority · Completion Checklist · Dependency Rules
```

---

*End of Core Principles*
