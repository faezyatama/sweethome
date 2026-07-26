# LPR Framework — Never Rules

| Field | Value |
|-------|-------|
| **Document ID** | LPR-NVR-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §08.3.2](../SRS.md#0832-never-rules-binding), [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) |

---

## Policy Statement

> **These six actions are never permitted in the LPR Framework.**

No milestone, ADR, or schedule pressure overrides a Never Rule. Violation is an **automatic merge blocker**.

---

## Never List

```
NEVER:
  • Hardcode values
  • Duplicate logic
  • Access MT5 APIs from Domain
  • Create God Classes
  • Mix business logic with execution logic
  • Ignore compiler warnings
```

---

## Table of Contents

1. [Rule Definitions](#1-rule-definitions)
2. [Enforcement](#2-enforcement)
3. [Policy Mapping](#3-policy-mapping)
4. [Violation Examples](#4-violation-examples)
5. [Compliance Checklist](#5-compliance-checklist)

---

## 1. Rule Definitions

### NV-01: Never hardcode values

**Never** embed tunable numeric or string thresholds directly in production source code.

| Prohibited | Required Instead |
|------------|------------------|
| `lookback = 14` in engine | Parameter `adr_lookback` in schema/YAML |
| `zone_fraction = 0.382` inline | Named config field with bounds |
| `if spread > 2.0` magic threshold | Parameter `max_spread_pips` |
| MQL5 `#define PIVOT_SESSION 17` | Manifest or input parameter |

**Allowed exceptions:** Mathematical constants with universal definition (e.g., `3.0` in `(H+L+C)/3` pivot formula) — must be documented in `core/formulas/`.

**Maps to:** CP-03, CP-06, G-03

---

### NV-02: Never duplicate logic

**Never** copy-paste domain formulas, fill rules, or strategy logic across modules, files, or runtimes.

| Prohibited | Required Instead |
|------------|------------------|
| Pivot formula in Python AND MQL5 | Single brain — manifest carries computed levels |
| Copy-pasted fill logic in two adapters | Shared domain service or single adapter implementation |
| Second `ADREngine` variant inline in strategy | Extend via port implementation or parameter |
| Parallel class hierarchies for same behavior | Extract shared module; one implementation per port |

**Maps to:** CP-09, Completion criterion 8, ADR-001 (Single-Brain)

---

### NV-03: Never access MT5 APIs from Domain

**Never** import, call, or reference MetaTrader 5 / MQL5 broker APIs from the Domain or Application layers.

| Prohibited | Required Instead |
|------------|------------------|
| `import MetaTrader5` in `research/lpr/domain/` | `IBrokerAdapter` in adapter layer |
| `OrderSend()` in domain service | `IOrderExecutor` port implemented by MQL5ExecAdapter |
| `pd.read_csv()` in ADREngine | `IBarRepository` adapter |
| SQLite query in strategy | `IExperimentRepository` adapter |

**Forbidden in Domain:** MT5, MQL5, SQLite, Parquet, CSV parsers, Telegram, HTTP, UI frameworks, broker SDKs.

**Maps to:** CP-05, [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md), ADR-001

---

### NV-04: Never create God Classes

**Never** create a module or class that accumulates unrelated responsibilities, exceeds size limits, or requires > 3 mock dependencies to test.

| God Class Signal | Threshold |
|------------------|-----------|
| Multiple reasons to change | SRP violation — split |
| File length | > 400 lines (Python) — split |
| Function length | > 50 lines — extract |
| Mock count in unit test | > 3 dependencies — split module |
| Name contains "Manager" doing everything | `TradingManager`, `SystemController` — prohibited |

**Known prohibited patterns:** Singleton orchestrator absorbing domain logic; facade that implements business rules instead of delegating.

**Maps to:** MODULE-DESIGN §7, SRS §08.3.1 rule 8

---

### NV-05: Never mix business logic with execution logic

**Never** combine strategy/domain decision-making with broker order placement, file I/O, or framework calls in the same module.

| Layer | Contains | Must NOT Contain |
|-------|----------|------------------|
| **Domain** | Pivot, ADR, zones, signals, `OrderIntent` | OrderSend, file writes, DB queries |
| **Application** | Use case orchestration | Broker API calls, SQL |
| **Adapter** | Port implementations, I/O translation | Pivot math, strategy rules |
| **MQL5 V1** | Manifest read, OMS, order routing | Pivot/ADR/zone computation |

**Anti-pattern:** Strategy class that both computes signals AND calls `OrderSend`.  
**Correct pattern:** Strategy emits `OrderIntent` → RiskEngine → `IOrderExecutor` adapter.

**Maps to:** Clean Architecture rings, CP-05, ADR-001

---

### NV-06: Never ignore compiler warnings

**Never** merge code with unresolved compiler, linter, or type-checker warnings.

| Tool | Scope | Pass Condition |
|------|-------|----------------|
| **mypy** | `research/lpr/domain/`, `application/` | Zero errors |
| **Ruff** | `research/lpr/` | Zero errors; warnings addressed or explicitly suppressed with justification |
| **MetaEditor (MQL5)** | `Include/LPR/**`, `Experts/LPR/**` | Zero warnings on LPR includes (M7+) |
| **Python compile** | All production modules | Clean import |

**Prohibited:** `# type: ignore` without comment; `@SuppressWarning` in MQL5 without ADR; `--no-verify` on CI.

**Maps to:** Completion criterion 1 (Compiles successfully)

---

## 2. Enforcement

| Rule | Enforcement Mechanism |
|------|----------------------|
| NV-01 | Parameter schema audit; code review; `magic-number-check` CI (optional) |
| NV-02 | Architecture review; completion criterion 8; `dup-check` CI (optional) |
| NV-03 | `lint-imports` CI; forbidden import list in DEPENDENCY-RULES |
| NV-04 | `god-class-check` CI; module review checklist MODULE-DESIGN §10 |
| NV-05 | Architecture review; layer import lint |
| NV-06 | `mypy`, `ruff`, `mql5-compile --warnings-as-errors` in CI |

**All Never Rules are verified at milestone completion criterion 6 (Architecture review) and criterion 1 (Compile).**

---

## 3. Policy Mapping

| Never Rule | Core Principle | Completion Criterion | Primary Doc |
|------------|---------------|---------------------|-------------|
| NV-01 Hardcode values | CP-03, CP-06 | 6, 7 | Parameter Schema |
| NV-02 Duplicate logic | CP-09 | 8 | EXTENSIBILITY-CONTRACT |
| NV-03 MT5 from Domain | CP-05 | 6 | DEPENDENCY-RULES |
| NV-04 God Classes | CP-10 | 6 | MODULE-DESIGN §7 |
| NV-05 Mix business/execution | CP-05 | 6 | ADR-001 |
| NV-06 Ignore warnings | — | 1 | SRS §08.3.4 |

---

## 4. Violation Examples

| Never Rule | Violation | Fix |
|------------|-----------|-----|
| NV-01 | `DEFAULT_LOOKBACK = 14` in `ADREngine` | Move to `ADRConfig` from YAML |
| NV-02 | Fill logic copied to `SimAdapter` and `LiveAdapter` | Extract to shared `FillModel` domain service |
| NV-03 | `import sqlite3` in `PivotEngine` | Move to `ExperimentRepositoryImpl` |
| NV-04 | `RunBacktest` class with 600 lines doing metrics + fills + reporting | Split into use case + injected services |
| NV-05 | `DailyPivotReversalStrategy.place_order()` calls broker | Return `OrderIntent`; adapter executes |
| NV-06 | MQL5 compile with "possible loss of data" warning ignored | Fix cast or explicit type |

---

## 5. Compliance Checklist

Before merge:

- [ ] **NV-01** — No tunable literals in production code; schema/YAML is source of truth
- [ ] **NV-02** — No duplicated formulas or parallel implementations
- [ ] **NV-03** — Domain/application import-lint clean
- [ ] **NV-04** — No module exceeds size limits; ≤ 3 mocks per unit test
- [ ] **NV-05** — Business logic in domain; execution in adapters only
- [ ] **NV-06** — mypy, Ruff, MQL5 compile — zero warnings

---

## Document Hierarchy

```
Mission
    ↓
Core Principles (CP-01–CP-10)
    ↓
Never Rules (NV-01–NV-06)  ← absolute prohibitions
    ↓
Engineering Priority · Completion Checklist · Dependency Rules
```

Never Rules are **narrower and absolute** — they define what is never allowed regardless of context.

---

*End of Never Rules*
