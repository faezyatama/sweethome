# LPR Framework — Market Observatory

| Field | Value |
|-------|-------|
| **Document ID** | LPR-OBS-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Milestone** | M2 |
| **Parent Documents** | [SRS.md §19.5](../SRS.md#195-m2-market-observatory), [EVIDENCE-FIRST-GATE.md](EVIDENCE-FIRST-GATE.md) |

---

## Mission

> **Observe the market like a scientist — never enter a trade.**

The Market Observatory is the **most important milestone** in the LPR Framework. It exists to answer one question with data:

**What does price actually do at pivot-adjacent liquidity zones?**

Not what we hope it does. Not what backtest optimizes. **What happened.**

---

## Principles

| Principle | Meaning |
|-----------|---------|
| **Observe** | Watch price relative to computed levels |
| **Measure** | Record touch, spread, bounce, breakout with timestamps |
| **Record** | Append events to Event Database — not trades |
| **Never entry** | No `OrderSend`, no pending orders, no simulated fills for PnL |

---

## Daily Session Flow

```
08:00  Session open
  │
  ▼
Compute Pivot (from M1 Foundation Engine)
  │
  ▼
Compute Adaptive ADR
  │
  ▼
Build Liquidity Zones (S1, S2, R1, R2, Pivot)
  │
  ▼
EVENT: pivot_computed, zones_built
  │
  ▼
Wait ─────────────────────────────────────────┐
  │                                            │
  ▼                                            │
Price touches S1                               │
  │                                            │
  ▼                                            │
EVENT: zone_touch (zone=S1, spread, adr, ...)  │
  │                                            │
  ▼                                            │
Track subsequent price movement                │
  ├── +20 pip bounce  → EVENT: bounce_milestone│
  ├── +40 pip bounce  → EVENT: bounce_milestone│
  ├── +80 pip bounce  → EVENT: bounce_milestone│
  ├── +120 pip bounce → EVENT: bounce_milestone│
  └── breakout +15/30/60 pip → EVENT: breakout_milestone
  │                                            │
  └────────────────────────────────────────────┘
  (repeat for all zones, all sessions)
```

---

## What Gets Recorded (Per Touch)

| Field | Example | Required |
|-------|---------|----------|
| Date / timestamp | 2026-07-26 09:17 UTC | Yes |
| Zone | S1 | Yes |
| Pivot | 1.08500 | Yes |
| ADR | 65 pip | Yes |
| Touch price | 1.08230 | Yes |
| Spread at touch | 2.1 pip | Yes |
| Session | London | Yes |
| Volume at touch | 1,240 | Optional |
| Max bounce (pip) | 73 | After observation window |
| Max breakout (pip) | 18 | After observation window |
| Observation window end | 09:45 | Yes |

**Export row (CSV summary per touch event):**

```
Date,Pivot,Zone,ADR,Touch,Max_Bounce,Max_Break,Session,Spread
2026-07-26,1.08500,S1,65,09:17,73,18,London,2.1
```

Over 5 years: **80,000+ events** — the raw material for all research.

---

## Runtime Split (M2)

| Component | Role |
|-----------|------|
| **MQL5 Observatory EA** | Live/demo observation on MT5 — computes levels (or reads manifest from Python in parity mode), records events |
| **Python replay observer** (optional) | Historical bar replay producing identical event schema for backfill |
| **Event Database** | Append-only store — see [EVENT-DATABASE.md](EVENT-DATABASE.md) |

**V1 priority:** MQL5 EA on demo account observing live ticks + Python replay for historical bulk.

---

## Outputs (M2 Deliverables)

| Deliverable | Path |
|-------------|------|
| Observatory EA (no trading) | `execution/mql5/Experts/LPR_Observatory.mq5` |
| Event schema | `schemas/events/market-event.schema.json` |
| Event Database adapter | `research/lpr/infrastructure/event_repository.py` (M2) |
| CSV exporter | `research/lpr/application/export_events.py` (M2) |
| `IEventRepository` port | `research/lpr/domain/ports/events.py` |
| Observation config | `config/observatory/default.yaml` |

---

## Explicit Prohibitions (M2)

- ❌ `OrderSend`, pending orders, position management
- ❌ Backtest PnL, expectancy, optimization
- ❌ Strategy signals for trading
- ❌ "Placeholder" trades or simulated entries

---

## Success Criteria

| ID | Criterion |
|----|-----------|
| OBS-01 | EA runs 24h on demo without placing orders |
| OBS-02 | Touch events match manual chart review on sample days |
| OBS-03 | Bounce/breakout milestones recorded with correct pip math |
| OBS-04 | Events export to CSV and Event Database with identical counts |
| OBS-05 | Event stream reproducible from pinned config + data version |

---

## Handoff to M3 (Research Analytics)

M3 consumes Event Database / CSV — **not live EA**. Analytics answers [Research Questions](../research/RESEARCH-QUESTIONS.md).

M4 (Trading Engine) unlocks only after [Evidence-First Gate](EVIDENCE-FIRST-GATE.md) passes.

---

*End of Market Observatory*
