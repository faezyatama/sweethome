# LPR Framework — Research Questions

| Field | Value |
|-------|-------|
| **Document ID** | LPR-RQ-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §03](../SRS.md#03-trading-theory), [EVIDENCE-FIRST-GATE.md](../architecture/EVIDENCE-FIRST-GATE.md) |

---

## Policy Statement

> **Every implementation milestone must answer documented Research Questions — not just ship code.**

Hypotheses (H001) state what we believe. Research Questions (RQ) state what we **measure**. Code without an RQ is scope drift.

---

## Question vs Hypothesis

| Aspect | Hypothesis (H001) | Research Question (RQ) |
|--------|-------------------|------------------------|
| Form | Claim to validate/falsify | Specific measurable question |
| Example | "Price reverses at ADR zones" | "Does S2 bounce more than S1?" |
| Answered by | Full pipeline + verdict | Event Database analytics (M3) |
| Changes strategy | Final accept/reject | Parameter and zone selection before M4 |

---

## Core Questions (M3 — Required Before M4)

### RQ-001: Zone Bounce Hierarchy

| Field | Value |
|-------|-------|
| **Question** | Apakah **S2** lebih sering **bounce** daripada **S1**? (Dan R2 vs R1?) |
| **Metrics** | Bounce rate % per zone; sample count per zone |
| **Data source** | Event Database — `zone_touch` + `observation_closed` |
| **Milestone** | M3 |
| **Gate link** | EFG-02 |
| **Pass example** | S2 bounce rate > S1 by ≥ 5 pp with n ≥ 500 touches each |
| **Impact if true** | Prefer S2 limits over S1 in Trading Engine (Decision Log) |
| **Status** | **Open** |

---

### RQ-002: Spread vs Bounce

| Field | Value |
|-------|-------|
| **Question** | Apakah **spread di atas 2 pip** **mengurangi bounce**? |
| **Metrics** | Bounce rate by spread bucket (≤1, 1–2, 2–3, >3 pip) |
| **Data source** | Events with `spread_snapshot` at touch |
| **Milestone** | M3 |
| **Gate link** | EFG-05 |
| **Pass example** | Statistically significant drop in bounce rate above 2 pip |
| **Impact if true** | Set `max_spread_pips` from data — RR-001 mitigation |
| **Status** | **Open** |

---

### RQ-003: Session Edge

| Field | Value |
|-------|-------|
| **Question** | Apakah **sesi London** lebih bagus daripada **Tokyo** untuk reversal? |
| **Metrics** | Bounce rate and avg bounce pip by session |
| **Data source** | Events grouped by `session` |
| **Milestone** | M3 |
| **Gate link** | EFG-04 |
| **Pass example** | London bounce rate ≥ Tokyo + 10 pp |
| **Impact if true** | Session filter in Trading Engine; ADR-002 session boundary critical |
| **Status** | **Open** |

---

### RQ-004: ADR Regime

| Field | Value |
|-------|-------|
| **Question** | Apakah **ADR tinggi** **meningkatkan probabilitas reversal**? |
| **Metrics** | Bounce rate by ADR quartile; avg max bounce by quartile |
| **Data source** | Events with `adr_pips` at touch |
| **Milestone** | M3 |
| **Gate link** | EFG-03 |
| **Pass example** | Monotonic or U-shaped relationship documented with confidence interval |
| **Impact if true** | ADR-normalized zone sizing validated or revised (RR-002, RR-003) |
| **Status** | **Open** |

---

## Answer Template (Required at M3 Close)

Each RQ MUST be closed with:

```markdown
## RQ-XXX Answer

| Field | Value |
|-------|-------|
| **Answer** | Yes / No / Inconclusive |
| **Evidence** | Report R-XXX, event count, date range |
| **Statistics** | Bounce rate S2=62%, S1=58%, n=..., p-value=... |
| **Confidence** | High / Medium / Low |
| **Trading implication** | e.g. "Prefer R2 over R1" |
| **Decision Log** | DECISION-XXX if parameters change |
```

---

## Index

| ID | Question | Milestone | Status |
|----|----------|-----------|--------|
| [RQ-001](#rq-001-zone-bounce-hierarchy) | S2 vs S1 bounce | M3 | Open |
| [RQ-002](#rq-002-spread-vs-bounce) | Spread > 2 pip | M3 | Open |
| [RQ-003](#rq-003-session-edge) | London vs Tokyo | M3 | Open |
| [RQ-004](#rq-004-adr-regime) | High ADR reversal | M3 | Open |

*Next ID: **RQ-005***

---

## Adding New Questions

1. Assign next RQ-ID in this index
2. Link to Event Database query pattern
3. Assign milestone (M3 analytics or later)
4. Do **not** write Trading Engine code to answer an RQ — observe first (M2), analyze second (M3)

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [H001-daily-pivot-reversal.md](../hypotheses/H001-daily-pivot-reversal.md) | Overarching hypothesis |
| [MARKET-OBSERVATORY.md](../architecture/MARKET-OBSERVATORY.md) | Data collection (M2) |
| [EVENT-DATABASE.md](../architecture/EVENT-DATABASE.md) | Query surface |
| [EVIDENCE-FIRST-GATE.md](../architecture/EVIDENCE-FIRST-GATE.md) | RQ-001–004 required before M4 |

---

*End of Research Questions*
