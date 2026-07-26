# LPR Framework — Risk Register

| Field | Value |
|-------|-------|
| **Document ID** | LPR-RR-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §03.4](../SRS.md#034-risk-philosophy), [SRS.md §17](../SRS.md#17-validation-pipeline) |

---

## Policy Statement

> **Every known project risk MUST be recorded in this register from day one.**  
> **Every mitigation MUST map to a parameter, validation gate, test, or architectural decision.**

Design is not complete until foreseeable failure modes are named. Silent risks — problems we did not document — are merge blockers for milestone promotion (M6+).

---

## Register Summary

| ID | Risk | Impact | Mitigation | Status |
|----|------|--------|------------|--------|
| [RR-001](#rr-001-broker-spread-widens) | Broker spread widens | Bad entry / inflated backtest edge | Spread filter + realistic friction model | **Open** |
| [RR-002](#rr-002-pivot-too-close) | Pivot zone too close | Poor reward-to-risk | Minimum ADR distance | **Open** |
| [RR-003](#rr-003-pivot-too-far) | Pivot zone too far | Orders never filled | Maximum ADR distance | **Open** |
| [RR-004](#rr-004-overfitting) | Overfitting | Strategy fails live | Walk-forward + OOS + **Evidence-First Gate** (≥10k events before M4) | **Open** |
| [RR-005](#rr-005-broker-data-differs) | Broker data differs | Backtest results not reproducible across sources | Multi-broker / multi-source data test | **Open** |
| [RR-006](#rr-006-fill-model-bias) | Fill model too optimistic | False positive edge | Penetration-fill default; sensitivity test | **Open** |
| [RR-007](#rr-007-researchexecution-drift) | Research ≠ execution levels | Live trades at wrong prices | Single-brain + manifest contract (M7) | **Open** |
| [RR-008](#rr-008-insufficient-trades) | Too few trades | Statistically meaningless metrics | Min trades gate (≥100) | **Open** |
| [RR-009](#rr-009-session-boundary) | Wrong session boundary | Pivot/ADR computed on wrong day | ADR-002 session boundary; golden fixtures | **Open** |
| [RR-010](#rr-010-regime-change) | Market regime shift | Edge disappears post-validation | Walk-forward + regime split analysis | **Open** |

---

## Table of Contents

1. [Risk Categories](#1-risk-categories)
2. [Detailed Risk Entries](#2-detailed-risk-entries)
3. [Mitigation Mapping](#3-mitigation-mapping)
4. [Review Protocol](#4-review-protocol)
5. [Compliance Checklist](#5-compliance-checklist)

---

## 1. Risk Categories

| Category | Code | Examples |
|----------|------|----------|
| **Market & friction** | MKT | Spread, slippage, gap, liquidity |
| **Strategy geometry** | GEO | Zone distance, ADR scaling, order placement |
| **Research validity** | RES | Overfitting, sample size, look-ahead |
| **Data quality** | DAT | Broker differences, gaps, bad ticks |
| **Execution & parity** | EXE | Research–live drift, fill realism |
| **Architecture & process** | ARC | Scope creep, untested merges, hidden assumptions |

---

## 2. Detailed Risk Entries

### RR-001: Broker spread widens

| Field | Value |
|-------|-------|
| **Category** | MKT |
| **Risk** | Broker spread widens beyond backtest assumption |
| **Impact** | Entries at worse prices; limit fills less attractive; backtest overstates edge |
| **Likelihood** | Medium (news, rollover, low liquidity sessions) |
| **Mitigation** | **Spread filter** — reject signals when spread > `max_spread_pips`; realistic spread in backtest (`IFrictionModel`); document assumed vs live spread (A-005) |
| **Parameters** | `max_spread_pips`, `backtest.spread_pips`, `live.max_spread_pips` |
| **Validation** | M3 backtest with spread sensitivity; M7 demo compares live spread log vs assumption |
| **Owner** | Strategy + Execution |
| **Status** | Open |

---

### RR-002: Pivot too close

| Field | Value |
|-------|-------|
| **Category** | GEO |
| **Risk** | Liquidity zone too close to pivot (insufficient ADR distance) |
| **Impact** | Poor reward-to-risk; stop too tight; reversal noise dominates |
| **Likelihood** | Medium (small ADR days, aggressive zone fractions) |
| **Mitigation** | **Minimum ADR distance** — `min_zone_adr_fraction` enforces minimum offset from pivot; zone geometry validated in M1 golden fixtures |
| **Parameters** | `liquidity.zone_offset_adr_fraction` (min bound), `min_pivot_zone_adr_distance` |
| **Validation** | M1-T3 zone bounds; M2 reversal study by zone distance quartile |
| **Owner** | Domain |
| **Status** | Open |

---

### RR-003: Pivot too far

| Field | Value |
|-------|-------|
| **Category** | GEO |
| **Risk** | Liquidity zone too far from current price (excessive ADR distance) |
| **Impact** | Limit orders never filled; backtest shows zero trades; false negative on H001 |
| **Likelihood** | Medium (high ADR days, conservative zone fractions) |
| **Mitigation** | **Maximum ADR distance** — `max_zone_adr_fraction` caps zone placement; order TTL cancels stale limits |
| **Parameters** | `liquidity.zone_offset_adr_fraction` (max bound), `max_zone_adr_fraction`, `execution.order_ttl_bars` |
| **Validation** | M3 fill rate metrics; parameter sensitivity in M5 |
| **Owner** | Domain + Strategy |
| **Status** | Open |

---

### RR-004: Overfitting

| Field | Value |
|-------|-------|
| **Category** | RES |
| **Risk** | Parameters optimized to in-sample noise |
| **Impact** | Strong backtest; strategy fails live (H001 false accept) |
| **Likelihood** | High (7+ dimensional parameter space) |
| **Mitigation** | **Walk-forward + out-of-sample** — holdout 20% never used in optimization; WFA mandatory (M6); parameter stability check ±20%; min OOS trades; **Decision Log** entry required for every promoted parameter change |
| **Parameters** | `validation.min_walk_forward_efficiency`, `validation.max_parameter_sensitivity`, holdout window |
| **Validation** | M6 walk-forward gates; M8 H001 verdict on OOS only |
| **Owner** | Research / Validation |
| **Status** | Open |

---

### RR-005: Broker data differs

| Field | Value |
|-------|-------|
| **Category** | DAT |
| **Risk** | OHLC/data from broker A ≠ broker B for same symbol/period |
| **Impact** | Backtest results change; pivot/ADR levels shift; non-reproducible research |
| **Likelihood** | Medium (different feeds, timezone, holiday handling) |
| **Mitigation** | **Multi-source data test** — pin `data_version` in every experiment; ingest from ≥2 sources on key validation runs; document data manifest hash |
| **Parameters** | `data.source`, `data_version` (experiment registry) |
| **Validation** | M0 reproducibility; M4 experiment lineage; optional cross-broker comparison in M6 |
| **Owner** | Data pipeline |
| **Status** | Open |

---

### RR-006: Fill model bias

| Field | Value |
|-------|-------|
| **Category** | RES |
| **Risk** | Touch-fill assumes fills that live broker would not give |
| **Impact** | Inflated reversal rate and expectancy in backtest |
| **Likelihood** | High if touch-fill used |
| **Mitigation** | **Penetration-fill default** (ADR-004 planned); fill model sensitivity test; compare touch vs penetration in M3 |
| **Parameters** | `backtest.fill_model` (`penetration` \| `touch`), `penetration_adr_fraction` |
| **Validation** | M3-T2 known fixture; M6 pessimistic fill re-run |
| **Owner** | Backtest adapter |
| **Status** | Open — ADR-004 pending |

---

### RR-007: Research/execution drift

| Field | Value |
|-------|-------|
| **Category** | EXE |
| **Risk** | Python research computes different levels than live EA |
| **Impact** | Live orders at wrong prices — capital event |
| **Likelihood** | High if dual domain logic (rejected per ADR-001) |
| **Mitigation** | **Single-brain + manifest** — Python computes all levels; MQL5 reads manifest only; parity check before promotion |
| **Parameters** | Promoted manifest v1 fields; parity tolerance |
| **Validation** | M7-T3 demo orders match manifest; FR-PV-01 parity tool |
| **Owner** | Architecture |
| **Status** | Open |

---

### RR-008: Insufficient trades

| Field | Value |
|-------|-------|
| **Category** | RES |
| **Risk** | Sample size too small for statistical inference |
| **Impact** | High Sharpe from luck; promotion of noise |
| **Likelihood** | Medium (restrictive zones, short history) |
| **Mitigation** | **Min trades gate** — ≥100 completed trades required for promotion (configurable) |
| **Parameters** | `validation_gates.min_trades` |
| **Validation** | M4 metrics; M6 validation pipeline |
| **Owner** | Statistics engine |
| **Status** | Open |

---

### RR-009: Session boundary ambiguity

| Field | Value |
|-------|-------|
| **Category** | DAT |
| **Risk** | Daily pivot/ADR computed on wrong session (timezone, close time) |
| **Impact** | Systematic level error; H001 tests wrong hypothesis |
| **Likelihood** | Medium until ADR-002 accepted |
| **Mitigation** | **Explicit session boundary** in config + ADR-002; golden fixtures for holiday/weekend edges |
| **Parameters** | `session.boundary`, `session.timezone` |
| **Validation** | M1-T1 pivot correctness; ADR-002 acceptance |
| **Owner** | Domain |
| **Status** | Open — ADR-002 planned |

---

### RR-010: Market regime change

| Field | Value |
|-------|-------|
| **Category** | MKT |
| **Risk** | Volatility/regime shift after validation window |
| **Impact** | Edge degrades live despite passing historical gates |
| **Likelihood** | Medium (structural FX changes) |
| **Mitigation** | Walk-forward across rolling windows; ADR-normalized zones adapt partially; regime quartile analysis in M6; honest H001 falsification |
| **Parameters** | `adr.lookback_days`, WFA window sizes |
| **Validation** | M6 regime split report; M8 verdict documents regime coverage |
| **Owner** | Research |
| **Status** | Open |

---

## 3. Mitigation Mapping

| Mitigation type | Risks | Implementation |
|-----------------|-------|----------------|
| **Configurable parameter** | RR-001–003, RR-006, RR-009 | Parameter schema + experiment YAML |
| **Validation gate** | RR-004, RR-008 | §17 Validation Pipeline, M6 |
| **Architecture pattern** | RR-007 | ADR-001 Single-brain, manifest M7 |
| **Data discipline** | RR-005, RR-009 | Dataset manifest, `data_version` pin |
| **Statistical test** | RR-004, RR-010 | Walk-forward, regime split M6 |
| **ADR decision** | RR-006, RR-009 | ADR-004 fill model, ADR-002 session |

### Parameter placeholders (V1 schema)

```yaml
# Risk-driven parameters (conceptual — see schemas/parameters/lpr-v1.schema.json)
risk:
  max_spread_pips: 2.0

liquidity:
  min_zone_adr_fraction: 0.15    # RR-002
  max_zone_adr_fraction: 1.0     # RR-003
  zone_offset_adr_fraction: 0.5

validation:
  min_trades: 100                # RR-008
  min_walk_forward_efficiency: 0.5   # RR-004
  max_parameter_sensitivity: 0.3       # RR-004

backtest:
  fill_model: penetration          # RR-006
  spread_pips: 1.0                 # RR-001
```

---

## 4. Review Protocol

| Event | Action |
|-------|--------|
| **New risk identified** | Add row with RR-ID; link mitigation to parameter/gate/test |
| **Milestone sign-off** | Review all **Open** risks in scope; update status or defer with ADR |
| **M6 validation** | Verify RR-004, RR-008 mitigations tested on OOS data |
| **M7 live adapter** | Verify RR-001, RR-007 mitigations in demo |
| **M8 verdict** | All **Critical** risks **Mitigated** or **Accepted** with documented residual |
| **Promotion blocked if** | Any **Critical** risk has no mitigation plan |

### Status values

| Status | Meaning |
|--------|---------|
| **Open** | Risk acknowledged; mitigation planned or in progress |
| **Mitigated** | Mitigation implemented and verified by milestone test |
| **Accepted** | Residual risk documented; conscious decision to proceed |
| **Closed** | No longer applicable (e.g., risk materialized and hypothesis rejected) |

---

## 5. Compliance Checklist

Before M6 promotion gate:

- [ ] All register risks reviewed for current milestone scope
- [ ] RR-001–RR-005 have parameter or gate mappings in experiment YAML
- [ ] RR-004 walk-forward results recorded
- [ ] RR-005 `data_version` pinned on all promotion candidates
- [ ] New risks from milestone review added to register (RC-03 in [REVIEW-CHECKLIST.md](architecture/REVIEW-CHECKLIST.md))

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [SRS.md §03.4](../SRS.md#034-risk-philosophy) | Risk philosophy — centralized Risk Engine |
| [SRS.md §17](../SRS.md#17-validation-pipeline) | Validation gates implement RR-004, RR-008 |
| [SRS.md §16](../SRS.md#16-optimization-engine) | Overfit prevention (RR-004) |
| [DESIGN-DECISIONS.md](architecture/DESIGN-DECISIONS.md) | A-005 spread assumption |
| [ADR-001](adr/ADR-001-clean-architecture.md) | RR-007 mitigation |
| [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md) | Criterion 6 — architecture review includes risk register |
| [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md) | RR-004 — no Trading Engine before observation evidence |

---

*End of Risk Register*
