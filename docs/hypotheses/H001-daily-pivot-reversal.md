# H001 — Daily Pivot Reversal

| Field | Value |
|-------|-------|
| **Hypothesis ID** | H001 |
| **Version** | 2.0.0 |
| **Status** | Active |
| **Date** | 2026-07-26 |
| **Parent** | [SRS.md §03.3](../SRS.md#033-v1-hypothesis-h001) |
| **Roadmap** | [ROADMAP.md](../ROADMAP.md) v3.0 Evidence-First |

---

## Claim

Price exhibits **reversal behavior** at liquidity zones adjacent to the daily pivot point, where zone validity is contextualized by Adaptive ADR.

**Null hypothesis:** Daily Pivot Reversal at ADR-derived liquidity zones has **zero or negative expectancy** after friction costs.

**V1 execution (M4+ only):** limit orders at evidence-selected zones — zone choice informed by M3 Research Questions, not assumption.

---

## Evidence-First Progression

| Phase | Milestone | H001 Activity |
|-------|-----------|---------------|
| Observe | **M2 Market Observatory** | Record touches, bounces, breakouts — no trading |
| Analyze | **M3 Research Analytics** | Answer RQ-001–004; bounce rates for S1/S2/R1/R2 |
| Trade | **M4 Trading Engine** | Limit orders — **blocked until ≥10k events** |
| Validate | M6 Production Candidate | H001-d OOS verdict |

---

## Sub-Claims (Updated Mapping)

### H001-a — Reversal Occurrence → M2 + M3

| Field | Value |
|-------|-------|
| **Question** | Do reversals occur at pivot-adjacent zones? |
| **Answered by** | Market Observatory events + M3 bounce rate analytics |
| **Research Questions** | RQ-001 (zone hierarchy), RQ-004 (ADR regime) |
| **Primary metric** | Bounce rate per zone; avg max bounce pip |
| **Pass threshold** | Zone with highest bounce rate identified with n ≥ 500 touches |
| **Fail threshold** | All zones bounce rate ≤ 50% OR insufficient events |
| **Gate** | Must pass before M4 unlock (via EFG-02) |

### H001-b — Zone Geometry → M3 + M4

| Field | Value |
|-------|-------|
| **Question** | Which zones (S1/S2/R1/R2) merit limit orders? |
| **Answered by** | RQ-001 evidence — e.g. "R2 better than R1" |
| **Milestone** | M3 selects zones; M4 backtests evidence-based selection |
| **Decision Log** | Required if default zones change from baseline |

### H001-c — Positive Expectancy → M4 + M5

| Field | Value |
|-------|-------|
| **Question** | Positive expectancy after friction on in-sample data? |
| **Milestone** | M4 Trading Engine, M5 Optimization |
| **Primary metric** | Expectancy per trade (penetration fill) |

### H001-d — OOS Validation → M6

| Field | Value |
|-------|-------|
| **Question** | Edge survives holdout and walk-forward? |
| **Milestone** | M6 Production Candidate |
| **Verdict** | Accept or reject H001 with full report |

---

## Research Questions (Core)

See [RESEARCH-QUESTIONS.md](../research/RESEARCH-QUESTIONS.md):

| ID | Question |
|----|----------|
| RQ-001 | S2 bounces more than S1? R2 vs R1? |
| RQ-002 | Spread > 2 pip reduces bounce? |
| RQ-003 | London better than Tokyo? |
| RQ-004 | High ADR increases reversal probability? |

**Every RQ must be answered at M3 before Trading Engine.**

---

## Parameters (Baseline)

[`config/experiments/H001-baseline.yaml`](../../config/experiments/H001-baseline.yaml) — may change via Decision Log after M3 evidence.

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [EVIDENCE-FIRST-GATE.md](../architecture/EVIDENCE-FIRST-GATE.md) | M4 blocker |
| [MARKET-OBSERVATORY.md](../architecture/MARKET-OBSERVATORY.md) | M2 data collection |
| [EVENT-DATABASE.md](../architecture/EVENT-DATABASE.md) | Event storage |
| [RISK-REGISTER.md](../RISK-REGISTER.md) | RR-002–004 |

---

*End of H001 Hypothesis*
