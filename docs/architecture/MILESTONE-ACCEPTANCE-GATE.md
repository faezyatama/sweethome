# LPR Framework — Milestone Acceptance Gate

| Field | Value |
|-------|-------|
| **Document ID** | LPR-MAG-001 |
| **Version** | 2.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §19](../SRS.md#19-milestones), [MILESTONE-TEST-POLICY.md](MILESTONE-TEST-POLICY.md) |

---

## Policy Statement

> **A milestone is complete only if all eight completion criteria pass.**  
> **If one item fails — the milestone is not complete.**

A milestone is marked **COMPLETE** only when **every box is ✓**. Partial completion is not recognized. The next milestone does not begin until all eight pass.

---

## Milestone Completion Checklist

```
┌─────────────────────────────────────────────────────────┐
│           MILESTONE Mx — COMPLETION CHECKLIST            │
├─────────────────────────────────────────────────────────┤
│  1. Compiles successfully        [ ] PASS  [ ] FAIL   │
│  2. Passes all milestone tests   [ ] PASS  [ ] FAIL   │
│  3. Documentation updated        [ ] PASS  [ ] FAIL   │
│  4. Logging implemented          [ ] PASS  [ ] FAIL   │
│  5. Error handling implemented   [ ] PASS  [ ] FAIL   │
│  6. Architecture review passed   [ ] PASS  [ ] FAIL   │
│  7. No TODO in production code   [ ] PASS  [ ] FAIL   │
│  8. No duplicated logic          [ ] PASS  [ ] FAIL   │
├─────────────────────────────────────────────────────────┤
│  RESULT:  ALL PASS → Mx COMPLETE                       │
│           ANY FAIL → Mx NOT COMPLETE                   │
└─────────────────────────────────────────────────────────┘
```

---

## Table of Contents

1. [Gate Protocol](#1-gate-protocol)
2. [Completion Criteria Definitions](#2-completion-criteria-definitions)
3. [Criteria by Milestone](#3-criteria-by-milestone)
4. [Sign-Off Record](#4-sign-off-record)
5. [CI Pipeline Mapping](#5-ci-pipeline-mapping)
6. [Failure Handling](#6-failure-handling)
7. [Compliance Checklist](#7-compliance-checklist)

---

## 1. Gate Protocol

### 1.1 Sequence

Completion checklist runs **after** milestone development and **before** milestone sign-off:

```
Mx development complete
        ↓
┌─ COMPLETION CHECKLIST (all 8 must PASS) ────────────────┐
│  1. Compiles successfully                               │
│  2. Passes all milestone tests                          │
│  3. Documentation updated                               │
│  4. Logging implemented                                 │
│  5. Error handling implemented                          │
│  6. Architecture review passed                          │
│  7. No TODO in production code                          │
│  8. No duplicated logic introduced                      │
└─────────────────────────────────────────────────────────┘
        ↓
   ALL PASS? ──NO──→ Fix → re-run failed criteria → NOT COMPLETE
        │
       YES
        ↓
Write sign-off → results/milestones/Mx-signoff.yaml
        ↓
Merge to main (CI green, PR approved)
        ↓
Mx COMPLETE → unlock M(x+1)
```

**Recommended review order:** 6 → 1 → 2 → 4 → 5 → 7 → 8 → 3. Order of execution is flexible; **all eight must PASS** regardless of sequence.

### 1.2 Binding Rule (AG-01)

| Condition | Milestone Status |
|-----------|------------------|
| All 8 criteria PASS | **COMPLETE** — next milestone unlocked |
| Any 1 criterion FAIL | **NOT COMPLETE** — next milestone locked |
| 7 of 8 PASS | **NOT COMPLETE** — no exceptions |

### 1.3 Merge Prerequisites

In addition to all eight criteria, merge to `main` requires:

- CI pipeline green on merge commit
- PR approved (architecture review sign-off)
- `results/milestones/Mx-signoff.yaml` committed with all criteria `PASS`

---

## 2. Completion Criteria Definitions

### Criterion 1: Compiles successfully ✓

**Purpose:** Verify all code builds without error.

**Pass criteria:**

| Runtime | Command | Pass Condition |
|---------|---------|----------------|
| Python | `pip install -e research/ && python -c "import lpr"` | Zero import errors |
| Python | `mypy research/lpr/` (strict paths) | Zero errors on domain/application |
| MQL5 (M7+) | MetaEditor compile `LPR_EA.mq5` | Zero compile errors, **zero warnings** on LPR includes (NV-06) |
| MQL5 (M7+) | All `Include/LPR/**/*.mqh` compile | Clean include chain |

| Milestone | Compile Required |
|-----------|-----------------|
| M0–M6 | Python only |
| M7–M8 | Python + MQL5 |

**Fail examples:** Syntax error; missing import; MQL5 undeclared identifier; circular include.

---

### Criterion 2: Passes all milestone tests ✓

**Purpose:** Verify all test obligations for this milestone — scope tests, regression, and performance.

**Pass criteria — all of the following:**

| Test Layer | Command / Scope | Pass Condition |
|------------|-----------------|----------------|
| **Mx milestone tests** | `pytest research/tests/milestones/m{x}/ -v` | All `Mx-T1`…`Tn` pass (4–7 tests, MT-01) |
| **Unit tests** | `pytest research/tests/unit/ -v` | Zero failures on modules introduced in Mx |
| **Integration tests** | `pytest research/tests/integration/ -v` | End-to-end within milestone boundary |
| **Regression tests** | `pytest research/tests/milestones/m0/ … m{x-1}/ -v` | All prior milestone tests pass unchanged (MT-04) |
| **Performance benchmarks** | `perf-benchmark-mx` | Milestone NFR targets met (see §3) |
| **Working version** | CLI command from SRS §19 | Executes successfully with documented output |

**Regression counts:**

| Milestone | Prior Tests | Pass Condition |
|-----------|:-----------:|----------------|
| M0 | 0 | M0-T1–T4 only |
| M1 | 4 (M0) | All pass |
| M2 | 10 | All pass |
| M3 | 14 | All pass |
| M4 | 21 | All pass |
| M5 | 26 | All pass |
| M6 | 31 | All pass |
| M7 | 36 | All pass |
| M8 | 43 | All pass |

**Golden fixtures:** Expected outputs unchanged unless breaking-change ADR approved.

**Priority rule (EPO-05):** Performance benchmarks MUST NOT pass by removing tests, fixtures, or DecisionRecords.

**Fail examples:** Any test failure; M3 breaks M1 pivot test; backtest exceeds NFR target; CLI crashes.

---

### Criterion 3: Documentation updated ✓

**Purpose:** Verify documentation reflects what was built — no code without docs.

**Pass criteria:**

| Document | Required When |
|----------|---------------|
| SRS §19 milestone deliverables | Every milestone — deliverables match merged code |
| `docs/hypotheses/H001-*.md` | M0 (created), M2/M6/M8 (updated with results) |
| `core/formulas/*.md` | M1 (pivot, ADR, zone formulas) |
| `docs/runbooks/*.md` | M3 (backtest), M5 (optimize), M7 (live deploy) |
| `docs/adr/ADR-*.md` | Any architectural decision made during Mx |
| `docs/decisions/DECISION-*.md` | Any strategy parameter change during Mx (M2+) |
| Port registry in ARCHITECTURE.md | New port introduced |
| README.md | M0 (scaffold), M7 (MT5 setup), M8 (reproduce instructions) |
| Sign-off record | Every milestone — `results/milestones/Mx-signoff.yaml` |

**Verification checklist:**

- [ ] All new modules listed in SRS §19 deliverables
- [ ] All new CLI commands documented with example output
- [ ] Formula docs match domain engine implementation
- [ ] No undocumented public interfaces

**Fail examples:** New CLI command not in README; ADR decision not recorded; deliverables list outdated.

---

### Criterion 4: Logging implemented ✓

**Purpose:** Verify structured logging is in place for all new production code — no silent operations.

**Pass criteria:**

| Requirement | Source |
|-------------|--------|
| Structured log entries (JSON in Python) | [SRS §08.5](../SRS.md#085-logging-strategy) |
| Log levels applied consistently (DEBUG–FATAL) | SRS §08.5.2 |
| Every run tagged with `experiment_id` or `session_id` | SRS §08.5.1 |
| New use cases log start, completion, and errors | Milestone scope |
| New adapters log I/O operations and failures | Milestone scope |
| DecisionRecords emitted where signals/orders occur | M2+ (M0–M1: infrastructure only) |
| MQL5 logging (M7+) | JSON-like structured log via `LoggerImpl` |

**Milestone applicability:**

| Milestone | Logging Requirement |
|-----------|---------------------|
| M0 | Logger port stub + `ILogger` implementation skeleton; config loads log level |
| M1 | Domain operations log warnings (insufficient history) at WARNING |
| M2+ | Full structured logging on use case entry/exit and errors |
| M7+ | MQL5 session log with manifest read and order lifecycle events |

**Verification:**

```bash
# No production module without logger injection or explicit no-log justification in ADR
grep -r "TODO.*log" research/lpr/   # must return zero matches
```

**Fail examples:** Use case with no log on error path; silent catch block; unstructured `print()` in production code.

---

### Criterion 5: Error handling implemented ✓

**Purpose:** Verify errors are handled explicitly — no silent failures, no bare exceptions.

**Pass criteria:**

| Requirement | Source |
|-------------|--------|
| Domain returns `Result[T, Error]` — no sentinel values | [SRS §08.4](../SRS.md#084-error-handling-strategy), DD-024 |
| Configuration errors fail fast (prevent startup) | SRS §08.4.2 rule 1 |
| Every error produces structured log with code + context | SRS §08.4.2 rule 2 |
| Error codes use registered prefixes (`CFG-`, `DAT-`, `DOM-`, etc.) | SRS §08.4.1 |
| No bare `except:` or silent `pass` on error paths | Code review |
| MQL5 broker calls wrapped in result objects (M7+) | SRS §08.4.2 rule 4 |
| Fatal errors trigger safe shutdown path (M7+) | SRS §08.4.2 rule 7 |

**Milestone applicability:**

| Milestone | Error Handling Requirement |
|-----------|---------------------------|
| M0 | Result type defined; config validation returns `CFG-*` errors |
| M1 | Domain engines return `Result` on insufficient data (`DOM-*`, `DAT-*`) |
| M2+ | Use cases propagate errors; no unhandled exceptions to CLI |
| M7+ | MQL5 order errors return `EXE-*` codes with retry policy |

**Fail examples:** `return None` on computation failure; missing error code; swallowed exception; EA continues after fatal config error.

---

### Criterion 6: Architecture review passed ✓

**Purpose:** Verify the milestone respects Clean Architecture, dependency rules, scope discipline, and extensibility contract.

**Pass criteria:**

| Check | Source |
|-------|--------|
| Domain purity — no forbidden imports | [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) |
| No deferred features before milestone | [SCOPE-DISCIPLINE.md](SCOPE-DISCIPLINE.md) SD-01 |
| No placeholder classes, stubs, partial AI | SD-05, SD-06 |
| Frozen ports unchanged (unless ADR) | [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md) |
| Additive only — no core rewrites | [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) |
| Module review checklist passed | [MODULE-DESIGN.md §10](MODULE-DESIGN.md#10-module-review-checklist) |
| No God classes introduced | MODULE-DESIGN §7 |
| All architectural decisions have **Accepted** ADRs | [ADR-POLICY.md](ADR-POLICY.md) |
| Core Principles CP-01–CP-10 respected | [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) |
| Never Rules NV-01–NV-06 not violated | [NEVER-RULES.md](NEVER-RULES.md) |
| Risk register reviewed for milestone scope | [RISK-REGISTER.md](../RISK-REGISTER.md) |

**Verification:** Manual architecture review + automated import-lint CI job + [Review Checklist RC-01–RC-06](REVIEW-CHECKLIST.md) complete in PR.

**Fail examples:** Domain imports SQLite; placeholder optimizer class; modified frozen `IStrategy` signature.

---

### Criterion 7: No TODO left in production code ✓

**Purpose:** Verify no deferred work markers remain in merged production code.

**Pass criteria:**

```bash
# Must return zero matches in production paths:
rg -i "TODO|FIXME|HACK|XXX" research/lpr/ execution/mql5/Include/LPR/ execution/mql5/Experts/LPR/
```

| Rule | Detail |
|------|--------|
| Production paths | `research/lpr/**`, `execution/mql5/Include/LPR/**`, `execution/mql5/Experts/LPR/**` |
| Excluded paths | `research/tests/**`, `docs/**`, `schemas/**` |
| Allowed | Issue tracker references in commit messages — not in code comments |
| Stub milestones | M0 port stubs must be fully implemented or removed by end of introducing milestone |

**Fail examples:** `# TODO: implement fill model`; `FIXME: handle edge case`; `pass  # HACK`.

**Rule:** If work is incomplete, it belongs in the **next milestone** — not in a TODO comment on main.

---

### Criterion 8: No duplicated logic introduced ✓

**Purpose:** Verify DRY compliance — no copy-pasted domain logic, no parallel implementations.

**Pass criteria:**

| Check | Requirement |
|-------|-------------|
| Single brain | No pivot/ADR/zone computation in MQL5 V1 (manifest pattern) |
| No copy-paste | Shared logic extracted to domain module or port — not duplicated across adapters |
| No parallel engines | One implementation per port interface per milestone |
| Extensibility | New behavior via new implementation of port — not copy of existing engine |
| Cross-runtime | Python domain is authoritative; MQL5 reads manifest — no formula duplication |

**Verification:**

- Architecture review checks for duplicated formulas, parallel class hierarchies, copy-pasted adapter code
- Automated: detect duplicate function bodies above similarity threshold (optional CI job `dup-check`)
- Manual: reviewer confirms no new duplication in PR diff

**Fail examples:** ADR formula copied into MQL5; second `PivotEngine` variant inline in strategy; duplicated fill logic in two adapters.

**Maps to:** CP-09 (evolve without rewrites), CP-05 (platform-independent domain), ADR-001 (Single-Brain).

---

## 3. Criteria by Milestone

Quick reference — milestone-specific requirements:

| Criterion | M0 | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 |
|-----------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1. Compile (Python) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 1. Compile (MQL5) | — | — | — | — | — | — | — | ✓ | ✓ |
| 2. Milestone tests | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 2. Performance bench | auto | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 3. Documentation | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 4. Logging | stub | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 5. Error handling | Result type | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 6. Architecture review | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 7. No TODO | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 8. No duplication | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**auto** = no performance-critical code yet; criterion 2 performance sub-check passes by definition.

**Performance targets (within criterion 2):**

| Milestone | Target | Pass Condition |
|-----------|--------|----------------|
| M0 | N/A | auto |
| M1 | Domain compute | 1000 pivot+ADR+zone cycles < 1 second |
| M2 | Reversal study | 5 years H1 EURUSD study < 5 minutes |
| M3 | Backtest | 5 years H1 backtest < 60 seconds (NFR-PF-03) |
| M4 | Metrics + SQLite | Backtest + persist < 90 seconds |
| M5 | Optimization | 500 trials < 8 hours |
| M6 | Walk-forward | Top-10 candidate WFA < 4 hours |
| M7 | EA handler | MQL5 OnInit + manifest read < 100 ms |
| M8 | Reproduce | Full reproduce command < 5 minutes |

---

## 4. Sign-Off Record

Each completed milestone commits `results/milestones/Mx-signoff.yaml`:

```yaml
milestone: M3
status: COMPLETE  # COMPLETE | NOT_COMPLETE
date: 2026-08-20
git_commit: abc123def456
git_tag: milestone/M3-complete

completion_checklist:
  1_compiles_successfully:
    python: PASS
    mql5: N/A
  2_passes_all_milestone_tests:
    result: PASS
    mx_tests: [M3-T1, M3-T2, M3-T3, M3-T4, M3-T5, M3-T6, M3-T7]
    regression_count: 14
    regression_range: M0-M2
    performance:
      target: "5 years H1 backtest < 60s"
      actual: "42.3s"
      result: PASS
  3_documentation_updated: PASS
  4_logging_implemented: PASS
  5_error_handling_implemented: PASS
  6_architecture_review_passed: PASS
  7_no_todo_in_production_code: PASS
  8_no_duplicated_logic: PASS

reviewer: architecture-team
review:
  rc01_what_changed: "Backtest engine, fill models, M3 milestone tests"
  rc02_why: "M3 deliverable — H001-b limit order backtest"
  rc03_risk: "Medium — fill model affects trade count; golden fixture M3-T2"
  rc04_module_impact: "SimAdapter, IBacktestSink; frozen IStrategy unchanged"
  rc05_tests: "M3 7/7, regression M0-M2 14/14"
  rc06_deferred: "Walk-forward → M6; MQL5 → M7"
notes: ""
```

**Rule:** `status: COMPLETE` is valid only if all eight criteria are `PASS`. Any `FAIL` → `status: NOT_COMPLETE`.

---

## 5. CI Pipeline Mapping

| Completion Criterion | CI Stage / Job |
|---------------------|----------------|
| 1. Compiles successfully | `python-build`, `mypy`, `mql5-compile` (M7+) |
| 2. Passes all milestone tests | `pytest-milestone-mx`, `pytest-unit`, `pytest-regression`, `perf-benchmark-mx` |
| 3. Documentation updated | `docs-check` |
| 4. Logging implemented | `logging-audit` (static check for unstructured print, missing logger) |
| 5. Error handling implemented | `error-handling-audit` (bare except check, Result type coverage) |
| 6. Architecture review passed | `lint-imports`, `scope-discipline`, `god-class-check` + manual PR approval |
| 7. No TODO in production code | `todo-check` (`rg TODO\|FIXME\|HACK` on production paths) |
| 8. No duplicated logic | `dup-check` (optional) + manual architecture review |

**Merge rule:** CI job `milestone-complete-mx` aggregates all eight — must be green before merge.

---

## 6. Failure Handling

### If One Criterion Fails

```
Criterion N FAIL
  → Milestone status: NOT_COMPLETE
  → Next milestone: LOCKED
  → Action: fix root cause
  → Re-run: failed criterion + any dependent criteria
  → Do NOT partially sign off
  → Do NOT begin M(x+1) work on main branch
```

### Common Failures and Fixes

| Failed Criterion | Typical Cause | Fix |
|------------------|---------------|-----|
| 1. Compile | Syntax/type error | Fix code |
| 2. Milestone tests | Logic bug or regression | Fix implementation; do not weaken tests |
| 3. Documentation | Missing runbook or outdated SRS | Update docs |
| 4. Logging | Silent error path | Add structured log entry |
| 5. Error handling | Bare except or missing Result | Implement Result pattern |
| 6. Architecture review | Domain imports adapter | Move to adapter layer |
| 7. No TODO | `# TODO` in production code | Implement or defer to next milestone branch |
| 8. No duplication | Copied formula in MQL5 | Use manifest pattern |

---

## 7. Compliance Checklist

### Before Declaring Milestone COMPLETE

- [ ] **1.** Python compiles; MQL5 compiles (if M7+)
- [ ] **2.** All `Mx-T1`…`Tn`, unit, integration, regression, and performance tests pass
- [ ] **3.** Documentation updated per criterion definition
- [ ] **4.** Structured logging on all new use cases and adapters
- [ ] **5.** Result types and error codes on all new error paths
- [ ] **6.** Architecture review signed off; CP-01–CP-10 verified
- [ ] **7.** Zero TODO/FIXME/HACK in production code paths
- [ ] **8.** No duplicated domain logic or parallel implementations
- [ ] Sign-off YAML committed with all criteria PASS
- [ ] CI green; PR approved; merged to main
- [ ] **If any unchecked → milestone NOT COMPLETE**

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [MILESTONE-TEST-POLICY.md](MILESTONE-TEST-POLICY.md) | Criterion 2 implements MT-01–MT-04 |
| [SCOPE-DISCIPLINE.md](SCOPE-DISCIPLINE.md) | Criterion 6 verifies SD-01–SD-07 |
| [SRS §08.4–§08.5](../SRS.md#084-error-handling-strategy) | Criteria 4–5 reference error handling and logging strategies |
| [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) | Criterion 8 maps to CP-05, CP-09 |
| [REVIEW-CHECKLIST.md](REVIEW-CHECKLIST.md) | RC-01–RC-06 — required for every PR and criterion 6 |
| [RISK-REGISTER.md](../RISK-REGISTER.md) | Criterion 6 — risks reviewed for milestone scope |
| [DECISION-LOG-POLICY.md](DECISION-LOG-POLICY.md) | Criterion 3 — parameter changes documented |
| [docs/decisions/](../decisions/) | Strategy decision log index |
| [SRS.md §19](../SRS.md#19-milestones) | Milestone deliverables for criterion 3 |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-26 | LPR Architecture Team | Initial milestone acceptance gate (8 technical gates) |
| 2.0.0 | 2026-07-26 | LPR Architecture Team | Revised to milestone completion checklist — compile, tests, docs, logging, error handling, architecture, no TODO, no duplication |

---

*All eight criteria PASS → milestone COMPLETE. Any criterion FAIL → milestone NOT COMPLETE.*
