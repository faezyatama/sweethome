# LPR Framework — Evidence-First Gate

| Field | Value |
|-------|-------|
| **Document ID** | LPR-EFG-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §19.2](../SRS.md#192-milestone-overview), [MISSION.md](../MISSION.md) |

---

## Policy Statement

> **The Trading Engine MUST NOT be implemented before the Market Observatory produces sufficient evidence.**

> **Strategy is built from statistics — not imposed on the market.**

This gate prevents overfitting and premature trading logic. It is a **merge blocker** for M4 (Trading Engine) and all downstream milestones.

---

## Hard Gate (M3 → M4)

M4 unlock requires **ALL** of the following:

| # | Criterion | Threshold | Verification |
|---|-----------|-----------|--------------|
| **EFG-01** | Quality market events recorded | **≥ 10,000** events | Event Database count query |
| **EFG-02** | Core zone behavior analyzed | S1, S2, R1, R2 bounce/break rates computed | M3 analytics report |
| **EFG-03** | ADR relationship analyzed | High vs low ADR reversal probability | RQ-004 report |
| **EFG-04** | Session relationship analyzed | London vs Tokyo (and other sessions) | RQ-003 report |
| **EFG-05** | Spread impact analyzed | Bounce rate vs spread buckets | RQ-002 report |
| **EFG-06** | All core Research Questions answered | RQ-001 through RQ-004 documented | [RESEARCH-QUESTIONS.md](../research/RESEARCH-QUESTIONS.md) |
| **EFG-07** | Evidence sign-off | Human review + `results/milestones/M3-signoff.yaml` | Acceptance Gate |

**Quality event definition:** An event row with mandatory fields populated (`event_id`, `event_type`, `timestamp`, `symbol`, `zone_id`, `pivot`, `adr`, `session`) and linked touch/bounce/breakout chain where applicable. Duplicates and malformed rows do not count.

---

## What M2–M3 Produce (Not Profit)

| Output | Description |
|--------|-------------|
| **Event Database** | Append-only store of market observations |
| **CSV export** | Human-readable archive (80k+ events over years) |
| **Analytics reports** | Bounce rate, avg bounce pip, avg fake break by zone |
| **RQ answers** | Statistical answers to every core Research Question |

---

## What M4 May NOT Start Without

- Limit order simulation
- `IStrategy` implementation for live trading
- Backtest engine with PnL focus
- Optimization
- MQL5 order placement (`OrderSend`)

**M2 Market Observatory EA:** observe and record only — **never entry**.

---

## If Evidence Contradicts H001

| Outcome | Action |
|---------|--------|
| S2 bounces more than S1 (RQ-001) | Update strategy design via Decision Log — trade S2 not S1 |
| Spread > 2 pip kills bounce (RQ-002) | Set `max_spread_pips` from evidence, not assumption |
| London >> Tokyo (RQ-003) | Session filter in Trading Engine — evidence-based |
| High ADR changes reversal (RQ-004) | ADR-normalized zones validated or revised |
| All zones fail bounce thresholds | **Reject H001** before M4 — mission success |

---

## Compliance Checklist (Before M4 Merge)

- [ ] Event count ≥ 10,000 (EFG-01)
- [ ] M3 analytics report for all zones S1/S2/R1/R2 (EFG-02)
- [ ] RQ-001–RQ-004 each have Answer + Evidence + Confidence (EFG-06)
- [ ] M3 sign-off committed
- [ ] No trading logic merged in M2/M3 PRs
- [ ] Decision Log updated if evidence changes parameter defaults

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [MARKET-OBSERVATORY.md](MARKET-OBSERVATORY.md) | M2 — how events are captured |
| [EVENT-DATABASE.md](EVENT-DATABASE.md) | Event schema and query model |
| [RESEARCH-QUESTIONS.md](../research/RESEARCH-QUESTIONS.md) | RQ registry |
| [ENGINEERING-PRIORITY.md](ENGINEERING-PRIORITY.md) | Correctness before profitability |
| [RISK-REGISTER.md](../RISK-REGISTER.md) | RR-004 overfitting prevention |

---

*End of Evidence-First Gate*
