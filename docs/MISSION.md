# LPR Framework — Mission

| Field | Value |
|-------|-------|
| **Document ID** | LPR-MISSION-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Document** | [CONSTITUTION.md](CONSTITUTION.md) · [SRS.md §01.1](SRS.md#011-mission) |

---

## Mission

> **Develop a statistically validated quantitative trading framework.**

---

## What We Are Not Optimizing For

> **The objective is NOT to maximize short-term profit.**

Short-term P&L, in-sample Sharpe, or cherry-picked backtest windows are **not** success criteria. A profitable result that cannot be explained, reproduced, or validated statistically **does not advance the mission**.

Profitability is evaluated **last** — only after correctness, reproducibility, testability, maintainability, and performance are satisfied. See [ENGINEERING-PRIORITY.md](architecture/ENGINEERING-PRIORITY.md).

---

## What We Are Building

> **The objective is to build a trading engine whose decisions are explainable, reproducible, measurable, and continuously improvable through research.**

| Property | Meaning | How LPR Delivers |
|----------|---------|------------------|
| **Explainable** | Every trading decision has a documented rule trace | Structured `DecisionRecord` per signal; hypothesis docs; formula specs |
| **Evidence-based** | Trading logic follows observation, not assumption | Market Observatory (M2) → Research Analytics (M3) → Trading Engine (M4) |
| **Reproducible** | Identical inputs produce identical outputs | Experiment registry; data version pinning; git commit + seed in every run |
| **Measurable** | Every claim is a testable, falsifiable hypothesis | H001 sub-claims (a→b→c→d); milestone pass/fail tests; validation gates |
| **Continuously improvable** | Research lineage enables iteration without rewrite | Built Once Extended Forever; additive milestones; experiment lineage |

---

## Mission vs Vision vs V1

| Layer | Statement |
|-------|-----------|
| **Mission** (this document) | *Why the project exists* — statistically validated, research-driven trading framework |
| **Vision** ([SRS §01](../SRS.md#01-vision)) | *Where the platform goes* — multi-hypothesis, multi-asset research platform |
| **V1 scope** ([SRS §02](../SRS.md#02-scope)) | *First proof* — validate or falsify H001 (Daily Pivot Reversal) with full audit trail |

The mission is **permanent**. Vision and scope evolve across versions; the mission does not.

---

## Decision Filter

Before any feature, optimization, or promotion decision, ask:

```
Does this advance statistical validation and research quality?
        ↓
   YES → Proceed (subject to scope discipline and milestone gates)
        ↓
   NO  → Does it only improve short-term profit?
        ↓
   YES → Reject or defer
```

---

## Non-Negotiables

These follow directly from the mission:

1. **No promotion without validation gates** — statistics before live capital
2. **No hidden logic** — every threshold is a named, bounded parameter
3. **No irreproducible results** — every published metric must be reproducible on command
4. **No untested merges** — testability is not optional
5. **Honest falsification** — rejecting H001 with evidence is mission success, not failure

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [ENGINEERING-PRIORITY.md](architecture/ENGINEERING-PRIORITY.md) | Operational priority stack — profit last |
| [CORE-PRINCIPLES.md](architecture/CORE-PRINCIPLES.md) | Ten binding principles CP-01–CP-10 |
| [NEVER-RULES.md](architecture/NEVER-RULES.md) | Absolute prohibitions — hardcode, duplication, MT5 in domain, God classes |
| [SRS.md §03](../SRS.md#03-trading-theory) | Trading theory — Research First, Statistics First |
| [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md) | Quality gates before milestone completion |
| [SCOPE-DISCIPLINE.md](architecture/SCOPE-DISCIPLINE.md) | No shortcuts that compromise research integrity |
| [RISK-REGISTER.md](RISK-REGISTER.md) | Foreseeable risks with impact and mitigation from day one |
| [ROADMAP.md](ROADMAP.md) | Evidence-First milestone roadmap v3.0 |
| [RESEARCH-QUESTIONS.md](research/RESEARCH-QUESTIONS.md) | RQ registry — code must answer documented questions |
| [decisions/README.md](decisions/README.md) | Strategy parameter changes with evidence trail |

---

*End of Mission*
