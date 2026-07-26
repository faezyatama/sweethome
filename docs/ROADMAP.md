# LPR Framework — Roadmap (Evidence-First)

| Version | 3.0.0 | Date | 2026-07-26 |

---

## Philosophy

> **Observe → Measure → Answer Questions → Trade**

Not: *Build EA → Optimize → Hope*

---

## Milestones

```
M0  Framework Bootstrap     ✅ Done
 ↓
M1  Foundation Engine        Pivot · ADR · Zones
 ↓
M2  Market Observatory ⭐    Observe · Record · Never Entry
 ↓
M3  Research Analytics       Bounce Rate · RQ Answers
 ↓
    ═══ Evidence Gate ═══    ≥10,000 events · RQ-001–004 answered
 ↓
M4  Trading Engine           Limit Orders · Backtest
 ↓
M5  Optimization
 ↓
M6  Production Candidate
 ↓
M7  Live Validation
 ↓
M8  AI Layer
```

---

## M2 — Market Observatory ⭐⭐⭐⭐⭐

**The most important milestone.**

| Does | Does NOT |
|------|----------|
| Compute pivot, ADR, zones | Place orders |
| Record touch, spread, bounce, breakout | Optimize parameters |
| Append to Event Database | Maximize profit |
| Export CSV | Backtest |

**Output:** 80,000+ events over years — the gold.

---

## M3 — Research Analytics

Python reads Event Database:

| Metric | Example |
|--------|---------|
| Bounce rate R1 | 62% |
| Bounce rate S2 | 84% |
| Avg bounce | 73 pip |
| Avg fake break | 18 pip |

Answers [Research Questions](research/RESEARCH-QUESTIONS.md):

- **RQ-001:** S2 vs S1 bounce?
- **RQ-002:** Spread > 2 pip impact?
- **RQ-003:** London vs Tokyo?
- **RQ-004:** High ADR reversal?

---

## Hard Gate (M3 → M4)

**Trading Engine blocked until:**

1. ≥ **10,000** quality events
2. All core RQs analyzed
3. M3 sign-off

Policy: [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md)

---

## Event Database

Store **events**, not trades:

```
08:00  pivot_computed
09:17  zone_touch S1
09:18  spread_snapshot 2.1 pip
09:23  bounce_milestone +38 pip
10:04  breakout_milestone +15 pip
```

Query: *"All S2 touches in London with ADR > 170 pip"*

Design: [EVENT-DATABASE.md](architecture/EVENT-DATABASE.md)

---

## Documents

| Doc | Purpose |
|-----|---------|
| [SRS §19](SRS.md#19-milestones) | Full milestone spec |
| [MARKET-OBSERVATORY.md](architecture/MARKET-OBSERVATORY.md) | M2 design |
| [RESEARCH-QUESTIONS.md](research/RESEARCH-QUESTIONS.md) | RQ registry |
| [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md) | M4 blocker rules |

---

*Strategy from statistics — not feeling.*
