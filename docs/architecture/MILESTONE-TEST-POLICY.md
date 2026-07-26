# LPR Framework — Milestone Test Policy

| Field | Value |
|-------|-------|
| **Document ID** | LPR-MTP-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-25 |
| **Parent Document** | [SRS.md §19](../SRS.md#19-milestones) |

---

## Policy Statement

Every milestone in the LPR Framework must satisfy four testing rules:

| Rule | Requirement |
|------|-------------|
| **MT-01** | Each milestone defines **4–7 independent pass/fail tests** |
| **MT-02** | Tests verify **only** functionality introduced in that milestone |
| **MT-03** | A milestone **cannot proceed** until all its tests pass |
| **MT-04** | Later milestones **must never break** earlier milestone tests |

Violation of MT-01 through MT-04 is a **milestone gate failure** — the next milestone does not begin.

**Completion checklist:** Milestone tests are necessary but not sufficient. All **eight completion criteria** must pass before a milestone is COMPLETE — see [MILESTONE-ACCEPTANCE-GATE.md](MILESTONE-ACCEPTANCE-GATE.md).

---

## Table of Contents

1. [Test Design Rules](#1-test-design-rules)
2. [Milestone Gate Protocol](#2-milestone-gate-protocol)
3. [Regression Suite Rules](#3-regression-suite-rules)
4. [Test Scope Boundaries](#4-test-scope-boundaries)
5. [Test ID Convention](#5-test-id-convention)
6. [CI Pipeline Structure](#6-ci-pipeline-structure)
7. [Complete Test Registry](#7-complete-test-registry)
8. [Compliance Checklist](#8-compliance-checklist)

---

## 1. Test Design Rules

### MT-01: Four to Seven Tests Per Milestone

| Constraint | Detail |
|------------|--------|
| Minimum | 4 tests per milestone |
| Maximum | 7 tests per milestone |
| Independence | Each test pass/fails on its own — no test depends on another test's outcome |
| Pass/fail | Every test has an explicit, binary pass condition — no subjective grading |
| ID format | `Mx-Tn` where x = milestone number, n = test sequence |

**Rationale:** Fewer than 4 tests insufficiently covers the milestone deliverable. More than 7 indicates the milestone scope is too large and should be split.

### MT-02: Scope Isolation

Each milestone test verifies **only** functionality **introduced** in that milestone.

| Milestone | Tests Verify | Tests Must NOT Verify |
|-----------|--------------|----------------------|
| M0 | Config, scaffold, ports stubs, hypothesis doc | Domain math, backtest, metrics |
| M1 | Pivot, ADR, zones, value objects, domain purity | Backtest fills, SQLite, optimization |
| M2 | Reversal study, report output | Order simulation, limit fills |
| M3 | Backtest engine, fill models, strategy wiring | SQLite persistence, optimization |
| M4 | Metrics computation, experiment repository | Walk-forward, MQL5 |
| M5 | Optimizer, trial storage, ranking | Validation gates, live execution |
| M6 | Validation gates, walk-forward, fill sensitivity | MQL5 manifest, demo orders |
| M7 | Manifest generation, MQL5 exec adapter | Full H001 verdict report |
| M8 | Reproduction, final report, verdict | New strategies, new features |

**Rule:** If a test requires functionality from a later milestone to pass, it belongs in the wrong milestone.

**Rule:** Regression of prior milestones is handled by the **regression suite** (§3) — not by duplicating prior tests inside the current milestone's 4–7 tests.

### MT-03: Gate Before Proceed

```
Milestone Mx development complete
        ↓
Run Mx-T1 … Mx-Tn (4–7 tests)     →  ALL must PASS
        ↓
Run regression M0 … M(x-1)         →  ALL must PASS
        ↓
Mark Mx COMPLETE
        ↓
Begin M(x+1)
```

**No exceptions.** A failing test blocks the next milestone regardless of schedule pressure.

### MT-04: Non-Regression

The **regression suite** accumulates permanently:

```
After M3 complete, CI runs:
  M0-T1, M0-T2, M0-T3, M0-T4
  M1-T1, M1-T2, M1-T3, M1-T4, M1-T5, M1-T6
  M2-T1, M2-T2, M2-T3, M2-T4
  M3-T1, M3-T2, M3-T3, M3-T4, M3-T5, M3-T6, M3-T7
```

When M4 begins, M0–M3 tests must still pass. **Modifying a test's expected output requires breaking change ADR** (see [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md)).

Golden fixtures from earlier milestones are **immutable** unless ADR approved.

---

## 2. Milestone Gate Protocol

### 2.1 Gate Checklist (Required Before Milestone Sign-Off)

**Completion checklist (all 8 must PASS):** See [MILESTONE-ACCEPTANCE-GATE.md](MILESTONE-ACCEPTANCE-GATE.md)

| # | Criterion |
|---|-----------|
| 1 | Compiles successfully |
| 2 | Passes all milestone tests |
| 3 | Documentation updated |
| 4 | Logging implemented |
| 5 | Error handling implemented |
| 6 | Architecture review passed |
| 7 | No TODO in production code |
| 8 | No duplicated logic introduced |

**If one fails → milestone NOT COMPLETE.**

Additionally:
- [ ] Each test has explicit pass condition documented in SRS §19
- [ ] Each test verifies only Mx-introduced functionality (MT-02)
- [ ] All Mx tests pass locally
- [ ] All regression tests M0–M(x-1) pass locally
- [ ] CI pipeline green on merge commit
- [ ] Test files committed under `research/tests/milestones/mx/`
- [ ] Extensibility Contract compliance verified (prior modules unchanged)

### 2.2 Milestone Status States

| Status | Meaning |
|--------|---------|
| `NOT_STARTED` | Milestone not begun |
| `IN_PROGRESS` | Development active; tests may fail |
| `TESTING` | Deliverables complete; running Mx + regression tests |
| `COMPLETE` | Completion checklist all PASS + Mx tests + regression pass — next milestone unlocked |
| `BLOCKED` | Any completion criterion fail, Mx test fail, or regression fail — next milestone locked |

### 2.3 Sign-Off Record

Each completed milestone records:

```yaml
milestone: M3
status: COMPLETE
date: 2026-08-15
tests:
  milestone: [M3-T1, M3-T2, M3-T3, M3-T4, M3-T5, M3-T6, M3-T7]
  regression: [M0-T1..M0-T4, M1-T1..M1-T6, M2-T1..M2-T4]
  result: ALL_PASS
git_commit: abc123def
```

Stored in `results/milestones/M3-signoff.yaml`.

---

## 3. Regression Suite Rules

### 3.1 Accumulation

| After Milestone | Regression Suite Contains |
|-----------------|---------------------------|
| M0 complete | 4 tests (M0-T1–T4) |
| M1 complete | 10 tests (M0 + M1) |
| M2 complete | 14 tests |
| M3 complete | 21 tests |
| M4 complete | 26 tests |
| M5 complete | 31 tests |
| M6 complete | 36 tests |
| M7 complete | 43 tests |
| M8 complete | 48 tests |

**Total V1 regression suite: 48 tests** (within M0–M8).

### 3.2 Regression Test Immutability

| Action | Permitted |
|--------|-----------|
| Add new test to new milestone | ✅ Yes |
| Fix implementation so existing test passes | ✅ Yes (preferred) |
| Change test expected output | ❌ ADR required |
| Delete regression test | ❌ ADR required |
| Skip regression test temporarily | ❌ Never — fix or revert |

### 3.3 What Regression Catches

Regression tests verify that **later milestones did not break earlier functionality**:

- M4 work must not break M3 backtest determinism (M3-T7)
- M5 optimization must not break M4 metric correctness (M4-T1)
- M7 MQL5 adapter must not break M1 domain purity (M1-T6)
- M8 report must not break M0 config validation (M0-T1)

---

## 4. Test Scope Boundaries

### 4.1 Allowed Test Types Per Milestone

| Test Type | Use For | Example |
|-----------|---------|---------|
| **Unit** | Single module, introduced in Mx | M1-T1: pivot calculation |
| **Contract** | Port implementation obeys interface | M3-T1: no look-ahead |
| **Integration** | Mx modules wired together | M3-T2: 10-bar backtest fixture |
| **Static analysis** | Architecture rule enforcement | M1-T6: domain import purity |
| **Schema validation** | Output format correctness | M2-T3: JSON report schema |
| **Manual / demo** | Requires MT5 terminal | M7-T3: demo order placement |
| **End-to-end** | Full pipeline for Mx scope | M8-T1: reproduce command |

### 4.2 Prohibited Test Patterns

| Pattern | Why Prohibited |
|---------|----------------|
| M1 test that runs full backtest | Backtest is M3 scope |
| M3 test that queries SQLite | Repository is M4 scope |
| M4 test that runs walk-forward | Validation is M6 scope |
| M5 test that places MT5 orders | Live execution is M7 scope |
| Test with subjective pass ("looks good") | Must be binary pass/fail |
| Test depending on another test's side effects | Violates independence |

### 4.3 Test Isolation Requirements

Each test must:

1. Set up its own fixtures (or use committed golden fixtures)
2. Not depend on execution order relative to other tests
3. Clean up external state (temp DBs, files) in teardown
4. Run in < 60 seconds (unit/contract) or < 5 minutes (integration) unless documented

---

## 5. Test ID Convention

```
Format:  M{ milestone }-T{ sequence }

Examples:
  M0-T1   Foundation test 1
  M3-T7   Backtest engine test 7
  M8-T5   H001 verdict test 5

File mapping:
  research/tests/milestones/m0/test_m0_t1_config_validation.py
  research/tests/milestones/m3/test_m3_t2_known_fixture.py
  execution/mql5/Tests/test_m7_t3_demo_order_placement.mq5
```

Test function naming:

```python
def test_m3_t2_known_fixture_produces_expected_trades(): ...
```

---

## 6. CI Pipeline Structure

```yaml
# Conceptual CI stages per pull request

stage_1_unit:
  run: pytest research/tests/unit/
  gate: must pass

stage_2_milestone_current:
  run: pytest research/tests/milestones/m{N}/   # current milestone under development
  gate: must pass before merge to milestone branch

stage_3_regression:
  run: pytest research/tests/milestones/m0/ … m{N-1}/
  gate: must pass — MT-04 non-regression

stage_4_architecture:
  run: lint-imports, god-class-check, domain-purity
  gate: must pass

stage_5_golden:
  run: golden fixture comparison (M3+ backtest, M7 manifest)
  gate: must pass
```

**Merge rule:** PR to milestone branch requires stages 1–5 green.

**Milestone completion:** All tests in stages 2 (Mx) and 3 (M0–Mx) green on main branch → update sign-off record.

---

## 7. Complete Test Registry

### M0: Foundation — 4 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M0-T1 | Config validation | Invalid YAML rejected with explicit error code |
| M0-T2 | Config completeness | All H001 parameters present — no implicit defaults in code |
| M0-T3 | Project import | `from lpr.domain.ports import IStrategy` succeeds |
| M0-T4 | Hypothesis doc | H001-a/b/c/d each have metrics and pass/fail criteria |

### M1: Domain Core — 6 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M1-T1 | PivotEngine | 30 known H/L/C inputs match hand-calculated pivot |
| M1-T2 | ADREngine | SMA/EMA/Median outputs match reference implementation |
| M1-T3 | LiquidityZoneEngine | Zone bounds match formula document |
| M1-T4 | Determinism | Identical inputs → identical outputs × 100 runs |
| M1-T5 | Error handling | Insufficient history returns `Result` error — no crash |
| M1-T6 | Domain purity | Static analysis: no adapter/framework imports in domain |

### M2: H001-a Reversal Study — 4 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M2-T1 | StudyReversalsAtZones | Synthetic price path reversal detected correctly |
| M2-T2 | Reproducibility | Same data + config → identical metrics |
| M2-T3 | Report schema | JSON report validates against schema |
| M2-T4 | H001-a metrics | Reversal rate and mean reversal computed with thresholds |

### M3: Backtest Engine — 7 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M3-T1 | No look-ahead | Strategy cannot access future bars (contract test) |
| M3-T2 | Known fixture | 10-bar synthetic scenario → exact expected trades |
| M3-T3 | Fill models | Penetration fill count ≤ touch fill count |
| M3-T4 | Order TTL | Expired orders not filled after TTL |
| M3-T5 | Session boundary | Pivot recomputed only at session open |
| M3-T6 | Fill rate | Fill rate metric computable (H001-b input) |
| M3-T7 | Determinism | Identical config → identical trade list |

### M4: Metrics & Registry — 5 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M4-T1 | ComputeMetrics | Known trade list → hand-calculated expectancy |
| M4-T2 | SQLiteExperimentRepository | Save, retrieve, query by hypothesis ID |
| M4-T3 | Persistence | Re-run produces retrievable experiment record |
| M4-T4 | DecisionRecord | Every signal has corresponding DecisionRecord |
| M4-T5 | H001-c metrics | Expectancy and profit factor reported |

### M5: Optimization — 5 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M5-T1 | Bounds enforcement | No parameter outside schema min/max |
| M5-T2 | Trial persistence | N trials → N repository entries |
| M5-T3 | Ranking | Best trial has highest expectancy |
| M5-T4 | Reproducibility | Same seed → identical search sequence |
| M5-T5 | Local grid | Reduced grid search completes in time limit |

### M6: Validation — 5 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M6-T1 | Validation gates | Each gate passes/fails on known inputs |
| M6-T2 | Walk-forward | Known split → expected IS/OOS metrics |
| M6-T3 | Fill sensitivity | Edge direction consistent across fill levels |
| M6-T4 | Overfit detection | Overfit config FAILS walk-forward gate |
| M6-T5 | H001-d outcome | Gate results computable for all candidates |

### M7: Live Execution — 7 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M7-T1 | GenerateManifest | Manifest prices match Python compute-levels |
| M7-T2 | Checksum | Tampered manifest rejected — no orders |
| M7-T3 | Demo orders | Orders appear in MT5 at manifest prices |
| M7-T4 | SL/TP | Stop loss and take profit match manifest |
| M7-T5 | Order TTL | Expired orders cancelled per manifest |
| M7-T6 | Promotion gate | Non-promoted manifest rejected by EA |
| M7-T7 | MQL5 purity | No domain engines in MQL5 codebase |

### M8: H001 Verdict — 5 tests

| ID | Scope | Pass Condition |
|----|-------|----------------|
| M8-T1 | Reproduce | `reproduce` command matches original metrics |
| M8-T2 | Report | All sub-claims a/b/c/d addressed |
| M8-T3 | Verdict | Accept or reject with statistical justification |
| M8-T4 | Lineage | Experiment traceable hypothesis → final config |
| M8-T5 | Demo confirmation | If accepted: ≥ 5 demo trades logged |

### Registry Summary

| Milestone | Test Count | Valid (4–7) |
|-----------|:----------:|:-----------:|
| M0 | 4 | ✅ |
| M1 | 6 | ✅ |
| M2 | 4 | ✅ |
| M3 | 7 | ✅ |
| M4 | 5 | ✅ |
| M5 | 5 | ✅ |
| M6 | 5 | ✅ |
| M7 | 7 | ✅ |
| M8 | 5 | ✅ |
| **Total** | **48** | ✅ |

---

## 8. Compliance Checklist

### Per Milestone (Before Sign-Off)

- [ ] Exactly 4–7 tests defined with `Mx-Tn` IDs
- [ ] Each test verifies only Mx-introduced functionality
- [ ] Each test has binary pass condition
- [ ] All Mx tests implemented and passing
- [ ] All regression tests M0–M(x-1) passing
- [ ] Sign-off record committed to `results/milestones/`
- [ ] No regression test expected outputs changed without ADR

### Per Pull Request

- [ ] New tests added only for current milestone scope
- [ ] Regression suite green in CI
- [ ] No tests removed or weakened
- [ ] Test files follow naming convention (§5)

---

## Related Documents

| Document | Scope |
|----------|-------|
| [SRS.md §19](../SRS.md#19-milestones) | Milestone deliverables and test definitions |
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Golden fixture immutability |
| [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) | M1-T6 domain purity enforcement |
| [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md) | Contract tests on frozen ports |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial milestone test policy |

---

*4–7 tests per milestone. Scope isolated. Gate before proceed. Never break regression.*
