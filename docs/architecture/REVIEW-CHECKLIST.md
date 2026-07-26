# LPR Framework — Review Checklist

| Field | Value |
|-------|-------|
| **Document ID** | LPR-RC-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §08.3.3](../SRS.md#0833-review-checklist-binding), [MILESTONE-ACCEPTANCE-GATE.md](MILESTONE-ACCEPTANCE-GATE.md) |

---

## Policy Statement

> **Every pull request, milestone review, and architecture sign-off MUST answer all six review questions.**

A review without complete answers is **incomplete** — it cannot approve merge or mark a milestone criterion 6 as PASS.

---

## The Six Questions

```
┌─────────────────────────────────────────────────────────┐
│                    REVIEW CHECKLIST                      │
├─────────────────────────────────────────────────────────┤
│  RC-01  Apa yang berubah?          What changed?        │
│  RC-02  Kenapa berubah?            Why did it change?   │
│  RC-03  Risiko perubahan?          Risk of change?      │
│  RC-04  Dampak ke modul lain?      Impact on modules?   │
│  RC-05  Test apa yang dilakukan?   Tests performed?     │
│  RC-06  Apa yang sengaja ditunda?  Intentionally deferred? │
└─────────────────────────────────────────────────────────┘
```

---

## Table of Contents

1. [Question Definitions](#1-question-definitions)
2. [When Required](#2-when-required)
3. [PR Template](#3-pr-template)
4. [Reviewer Responsibilities](#4-reviewer-responsibilities)
5. [Integration with Milestone Completion](#5-integration-with-milestone-completion)
6. [Compliance Checklist](#6-compliance-checklist)

---

## 1. Question Definitions

### RC-01: Apa yang berubah? — What changed?

**Purpose:** Explicit inventory of the diff — no surprises in merge.

**Must include:**

| Element | Detail Required |
|---------|-----------------|
| **Files/modules** | List added, modified, deleted paths |
| **Behavior** | What user-visible or system-visible behavior differs |
| **Interfaces** | Any port signature, manifest field, or schema change |
| **Config** | New or changed parameters, defaults, bounds |
| **Scope** | Which milestone deliverable this serves |

**Good answer:**
> Added `ADREngine.compute()` with SMA smoothing. Modified `research/lpr/domain/adr/engine.py`. New parameter `adr_smoothing_method` in experiment YAML. No port signature changes.

**Bad answer:**
> Fixed ADR stuff.

---

### RC-02: Kenapa berubah? — Why did it change?

**Purpose:** Connect the change to mission, milestone, ADR, or bug — not preference alone.

**Must include:**

| Element | Detail Required |
|---------|-----------------|
| **Trigger** | Milestone deliverable, bug report, ADR decision, research gate |
| **Problem solved** | What was wrong or missing before |
| **Alternative rejected** | At least one approach considered and why not chosen |
| **Reference** | Link to ADR, Decision Log, issue, milestone test ID, or SRS section |

**Good answer:**
> M1-T2 requires ADR SMA/EMA/Median outputs. Chose SMA as default per DD-011; EMA deferred to parameter toggle. Rejected hardcoded 14-day window — violates NV-01. Parameter default change will require DECISION-015 when applied.

**Bad answer:**
> Because we needed ADR.

---

### RC-03: Risiko perubahan? — Risk of change?

**Purpose:** Surface what could break before merge — honesty over optimism.

**Must include:**

| Risk Category | Assess |
|---------------|--------|
| **Correctness** | Could formulas, fills, or metrics produce wrong results? |
| **Reproducibility** | Could outputs drift across runs or environments? |
| **Regression** | Which prior milestone tests might break? |
| **Performance** | Latency or memory impact? |
| **Live execution** | Impact on MQL5/manifest path (if applicable)? |
| **Severity** | Low / Medium / High — with mitigation |
| **Risk register** | New risks added to [RISK-REGISTER.md](../RISK-REGISTER.md) if identified |

**Good answer:**
> Medium risk: smoothing method affects zone bounds downstream. Mitigation: golden fixtures in M1-T2; regression M0 unchanged. No live path until M7.

**Bad answer:**
> Low risk.

---

### RC-04: Dampak ke modul lain? — Impact on other modules?

**Purpose:** Map dependency ripple — required by Clean Architecture and CP-09.

**Must include:**

| Element | Detail Required |
|---------|-----------------|
| **Upstream** | Modules that now depend on this change |
| **Downstream** | Modules this change depends on or modifies contracts for |
| **Frozen ports** | Any port touched — confirm unchanged or ADR linked |
| **Adapters** | SimAdapter, MQL5ExecAdapter, repositories affected? |
| **Regression scope** | Which milestone test directories must re-run |

**Good answer:**
> `LiquidityZoneEngine` consumes new `AdaptiveADR` fields — no signature change. `RunBacktest` unchanged. Frozen `IADRCalculator` unchanged. Re-run M0–M1 regression.

**If no impact:**
> Isolated to `ADREngine` — no port or adapter changes. Regression M0 only.

---

### RC-05: Test apa yang dilakukan? — What tests were performed?

**Purpose:** Prove testability (CP-02, EPO-03) — claims require evidence.

**Must include:**

| Element | Detail Required |
|---------|-----------------|
| **Unit tests** | New or updated test files; pass/fail count |
| **Milestone tests** | `Mx-Tn` IDs executed |
| **Regression** | `M0`…`M(x-1)` suite result |
| **Manual** | CLI commands run with sample output (if no automated test yet) |
| **Not tested** | Explicit gaps — and why acceptable or follow-up ticket |

**Good answer:**
> `pytest research/tests/milestones/m1/ -v` — 6/6 pass. Regression M0: 4/4 pass. Added `test_adr_sma_golden_fixture`. Manual: `lpr compute-adr --date 2024-01-15` matches formula doc.

**Bad answer:**
> Tests pass.

---

### RC-06: Apa yang sengaja ditunda? — What was intentionally deferred?

**Purpose:** Prevent scope creep AND document honest deferrals — aligns with Scope Discipline SD-01.

**Must include:**

| Element | Detail Required |
|---------|-----------------|
| **Deferred items** | Features, refactors, optimizations not in this PR |
| **Target milestone** | When each deferred item is scheduled |
| **Why deferred** | Scope boundary, dependency on later milestone, CP-10 simplicity |
| **Not deferred by accident** | Confirm no TODO left in production code (criterion 7) |

**Good answer:**
> EMA/Median ADR methods implemented but not wired to CLI — M1 scope is compute only; CLI flags deferred to M2. C++ core deferred to V1.5 per ADR-001. No TODO markers in merged code.

**If nothing deferred:**
> None — all M1 deliverables complete within scope.

**Bad answer:** *(empty section)* — empty is only valid if truly nothing was deferred.

---

## 2. When Required

| Event | RC-01–RC-06 Required | Where Documented |
|-------|:--------------------:|------------------|
| Pull request to `main` | ✓ | PR description |
| Milestone completion (criterion 6) | ✓ | PR + sign-off YAML `review:` block |
| ADR acceptance | ✓ | ADR body (Why/Decision/Consequences covers RC-02–RC-03) |
| Breaking change | ✓ | ADR + PR |
| Docs-only PR | ✓ (abbreviated) | RC-01, RC-02 sufficient; RC-05 = link check |
| Hotfix | ✓ | All six — expedited review, not skipped |

---

## 3. PR Template

Copy into every milestone PR:

```markdown
## Milestone / Scope
Mx — [short title]

## Review Checklist

### RC-01 — Apa yang berubah? (What changed?)
- Files:
- Behavior:
- Interfaces / config:

### RC-02 — Kenapa berubah? (Why?)
- Trigger:
- Problem solved:
- Reference (ADR / milestone / SRS):

### RC-03 — Risiko perubahan? (Risk?)
- Correctness:
- Reproducibility:
- Severity + mitigation:

### RC-04 — Dampak ke modul lain? (Module impact?)
- Upstream / downstream:
- Frozen ports:
- Regression scope:

### RC-05 — Test apa yang dilakukan? (Tests?)
- Unit:
- Milestone (Mx-Tn):
- Regression:
- Manual (if any):

### RC-06 — Apa yang sengaja ditunda? (Deferred?)
- Item → target milestone → reason

## Completion Checklist
- [ ] 1. Compiles successfully
- [ ] 2. Passes all milestone tests
- [ ] 3. Documentation updated
- [ ] 4. Logging implemented
- [ ] 5. Error handling implemented
- [ ] 6. Architecture review passed
- [ ] 7. No TODO in production code
- [ ] 8. No duplicated logic introduced
```

---

## 4. Reviewer Responsibilities

The reviewer **verifies** each RC answer — not just code diff.

| Check | Reviewer Action |
|-------|-----------------|
| RC-01 complete | Diff matches stated inventory |
| RC-02 justified | Change tied to milestone/ADR; NV-01–NV-06 respected |
| RC-03 honest | Risks not understated; High severity has mitigation plan |
| RC-04 accurate | Dependency graph checked; frozen ports confirmed |
| RC-05 evidenced | Test commands reproducible; CI matches claims |
| RC-06 explicit | Deferred items in registry — not smuggled as TODO |

**Reject PR if:** any RC section empty, vague, or contradicted by the diff.

**Module-level checklist:** After RC-01–RC-06, apply [MODULE-DESIGN.md §10](MODULE-DESIGN.md#10-module-review-checklist) for SOLID, God Class, and extensibility checks.

---

## 5. Integration with Milestone Completion

Criterion **6 (Architecture review passed)** requires:

- [ ] All six review questions answered in PR
- [ ] Reviewer sign-off on RC-01–RC-06
- [ ] [MODULE-DESIGN.md §10](MODULE-DESIGN.md#10-module-review-checklist) passed
- [ ] [NEVER-RULES.md](NEVER-RULES.md) NV-01–NV-06 verified
- [ ] [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) CP-01–CP-10 verified

**Sign-off YAML extension** (`results/milestones/Mx-signoff.yaml`):

```yaml
review:
  rc01_what_changed: "summary"
  rc02_why: "summary"
  rc03_risk: "Low|Medium|High — mitigation"
  rc04_module_impact: "summary"
  rc05_tests: "Mx 6/6, regression 14/14"
  rc06_deferred: "item → M{y}"
  reviewer: name
  date: YYYY-MM-DD
```

---

## 6. Compliance Checklist

### Author (before requesting review)

- [ ] RC-01 through RC-06 filled in PR description
- [ ] RC-05 lists exact pytest commands and results
- [ ] RC-06 lists all out-of-scope work explicitly deferred
- [ ] No production TODO markers (criterion 7)

### Reviewer (before approval)

- [ ] All six answers complete and credible
- [ ] RC-03 risk matches diff complexity
- [ ] RC-04 cross-checked against dependency rules
- [ ] RC-05 verified locally or via CI
- [ ] Module review checklist (MODULE-DESIGN §10) complete

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [MODULE-DESIGN.md §10](MODULE-DESIGN.md#10-module-review-checklist) | Technical module checks after RC questions |
| [MILESTONE-ACCEPTANCE-GATE.md](MILESTONE-ACCEPTANCE-GATE.md) | Criterion 6 requires this checklist |
| [NEVER-RULES.md](NEVER-RULES.md) | RC-02 must confirm no Never Rule violations |
| [SCOPE-DISCIPLINE.md](SCOPE-DISCIPLINE.md) | RC-06 maps to deferred feature registry |
| [ADR-POLICY.md](ADR-POLICY.md) | RC-02 references ADRs for architectural changes |

---

*End of Review Checklist*
