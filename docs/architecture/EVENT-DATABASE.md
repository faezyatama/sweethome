# LPR Framework — Event Database

| Field | Value |
|-------|-------|
| **Document ID** | LPR-EDB-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [MARKET-OBSERVATORY.md](MARKET-OBSERVATORY.md), [SRS.md §13](../SRS.md#13-data-model) |

---

## Design Decision

> **Store Events — not Trades.**

Trades answer: *"Did we make money?"*

Events answer: *"What did the market do?"*

With an event database we can query:

```sql
-- Conceptual — implementation M2/M3
SELECT * FROM market_events
WHERE zone_id = 'S2'
  AND session = 'London'
  AND adr_pips > 170
  AND event_type = 'zone_touch';
```

This depth of analysis is **impossible** with a trade-only ledger.

---

## Event Types

| Type | Trigger | Parent Event |
|------|---------|--------------|
| `pivot_computed` | Session open — pivot calculated | — |
| `zones_built` | S1/S2/R1/R2 bounds finalized | `pivot_computed` |
| `zone_touch` | Price enters zone boundary | `zones_built` |
| `spread_snapshot` | Spread recorded at touch or interval | `zone_touch` |
| `bounce_milestone` | Price reverses +N pip from touch | `zone_touch` |
| `breakout_milestone` | Price continues through zone +N pip | `zone_touch` |
| `observation_closed` | Window ended for touch | `zone_touch` |

---

## Event Record (Canonical)

| Field | Type | Description |
|-------|------|-------------|
| `event_id` | UUID | Unique event identifier |
| `event_type` | enum | See table above |
| `timestamp` | ISO-8601 | Event time (UTC) |
| `symbol` | string | e.g. EURUSD |
| `session_date` | date | Trading session date |
| `session` | enum | Asia, London, New_York, … |
| `zone_id` | string | S1, S2, R1, R2, PIVOT |
| `pivot` | decimal | Pivot at session |
| `adr_pips` | decimal | ADR at session |
| `spread_pips` | decimal | Spread at event time |
| `price` | decimal | Price at event |
| `pip_delta` | decimal | For bounce/breakout milestones |
| `volume` | decimal | Optional |
| `parent_event_id` | UUID | Links child to touch |
| `observatory_run_id` | string | Groups events from one deployment |
| `data_version` | string | Pinned dataset / live feed version |

Schema: [`schemas/events/market-event.schema.json`](../../schemas/events/market-event.schema.json)

---

## Storage Architecture

```
Market Observatory (M2)
        │
        ▼ append-only
┌───────────────────┐
│  Event Database   │  ← SQLite (M2) → Postgres (V3) via IEventRepository
│  market_events    │
└─────────┬─────────┘
          │
          ▼ read
Research Analytics (M3)
          │
          ▼
   Bounce Rate / RQ Reports
          │
          ▼ evidence gate
   Trading Engine (M4)
```

| Layer | Responsibility |
|-------|----------------|
| **Port** | `IEventRepository` — append, query, export CSV |
| **Adapter M2** | `SQLiteEventRepository` |
| **Adapter future** | `PostgresEventRepository`, `ParquetEventArchive` |

Domain defines `MarketEvent` value object — **no SQL in domain**.

---

## CSV Export (Human Archive)

Aggregated **one row per zone touch** for spreadsheet review:

| Column | Description |
|--------|-------------|
| Date | Session date |
| Pivot | Daily pivot |
| Zone | S1, S2, R1, R2 |
| ADR | ADR in pips |
| Touch | Touch timestamp |
| Max_Bounce | Max reversal pip |
| Max_Break | Max continuation pip |
| Session | Session name |
| Spread | Spread at touch |

Full event stream remains in database for drill-down.

---

## Query Patterns (M3 Analytics)

| Analysis | Event filter |
|----------|--------------|
| Bounce rate by zone | `zone_touch` → `observation_closed` with max_bounce > 0 |
| Avg bounce pip | Mean of max bounce per zone_id |
| Fake break rate | breakout_milestone before bounce threshold |
| Spread impact | Group touches by spread bucket |
| Session edge | Group by session enum |
| ADR regime | Group by adr_pips quartile |

---

## Retention & Scale

| Horizon | Expected volume |
|---------|-----------------|
| 1 year | ~16,000 touch events (1 symbol, H1 observation) |
| 5 years | **80,000+** events |
| Multi-symbol V2 | 400k+ — Postgres migration via port swap |

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [EVIDENCE-FIRST-GATE.md](EVIDENCE-FIRST-GATE.md) | 10k event minimum before M4 |
| [RESEARCH-QUESTIONS.md](../research/RESEARCH-QUESTIONS.md) | Queries events must answer |
| [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) | Event repo in adapter layer only |

---

*End of Event Database*
