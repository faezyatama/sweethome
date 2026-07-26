# M2 — Market Observatory Implementation Report

| Field | Value |
|-------|-------|
| **Milestone** | M2 — Market Observatory |
| **Version** | 1.0.0 |
| **Date** | 2026-07-26 |
| **Status** | Implementation Complete (replay + export + MQL5 skeleton) |

---

## 1. Architecture Changes

| Layer | Change | Type |
|-------|--------|------|
| Domain | M1 engines: `PivotEngine`, `ADREngine`, `LiquidityZoneEngine` | **New** |
| Domain | `ObservatoryEngine`, `ZoneTracker` | **New** |
| Domain | `MarketEvent`, `ZoneObservationRecord` | **New** |
| Domain | `IEventExporter`, `IResearchAnalyzer` ports | **Additive** |
| Application | `RunObservatoryReplay`, `ExportObservationData` | **New** |
| Infrastructure | `InMemoryEventRepository`, `CsvJsonEventExporter`, `bar_csv_loader` | **New** |
| Research | `AnalyzerRegistry`, `BounceRateAnalyzer` (RQ-001) | **New** |
| MQL5 | `LPR_Observatory.mq5` + chart debug | **New** |

**No stable M0 ports modified destructively.** `IEventRepository` extended additively at M2 (first implementation).

---

## 2. New Modules

```
research/lpr/
├── domain/
│   ├── bars.py
│   ├── engines/           # M1 Foundation
│   │   ├── pivot_engine.py
│   │   ├── adr_engine.py
│   │   └── zone_engine.py
│   ├── events/
│   │   └── market_event.py
│   ├── observatory/       # M2 core
│   │   ├── observatory_engine.py
│   │   ├── zone_tracker.py
│   │   └── session_rules.py
│   └── ports/
│       ├── events.py      # IEventRepository, IEventExporter
│       └── research.py    # IResearchAnalyzer
├── application/
│   ├── run_observatory.py
│   └── export_observation.py
├── infrastructure/
│   ├── memory_event_repository.py
│   ├── event_exporter.py
│   └── bar_csv_loader.py
└── research/analyzers/
    ├── registry.py
    └── bounce_rate_analyzer.py

execution/mql5/
├── Experts/LPR_Observatory.mq5
└── Include/LPR/Observatory/
    ├── ObservatoryState.mqh
    └── ChartDebug.mqh
```

---

## 3. Sequence Diagram — Daily Observation

```mermaid
sequenceDiagram
    participant Bars as Intraday Bars
    participant OE as ObservatoryEngine
    participant PE as PivotEngine
    participant AE as ADREngine
    participant ZE as LiquidityZoneEngine
    participant ZT as ZoneTracker
    participant ER as IEventRepository

    Bars->>OE: run_replay(daily, intraday)
    OE->>PE: compute(prior daily)
    PE-->>OE: PivotLevels S1/S2/R1/R2
    OE->>AE: compute(history, lookback)
    AE-->>OE: adr_pips
    OE->>ZE: build_zones(levels, adr)
    ZE-->>OE: ZoneBand map
    OE->>ER: append pivot_calculated, zones_created

    loop Each bar
        Bars->>OE: bar OHLC
        OE->>ZT: on_bar(high, low, close)
        ZT-->>OE: new_touches, closed_records
        OE->>ER: append zone_touched, zone_rejected/broken
    end

    OE->>ER: append end_of_day
```

---

## 4. Class Diagram (Core)

```mermaid
classDiagram
    class ObservatoryEngine {
        +run_replay(daily, intraday) Result~events~
        +zone_records ZoneObservationRecord[]
    }
    class ZoneTracker {
        +on_bar() closed, new_touches
        +close_session()
    }
    class PivotEngine {
        +compute(prior) PivotLevels
    }
    class ADREngine {
        +compute(history) adr_pips
    }
    class LiquidityZoneEngine {
        +build_zones() ZoneBand map
    }
    class IEventRepository {
        <<interface>>
        +append(event)
        +list_events()
        +list_zone_records()
    }
    class IEventExporter {
        <<interface>>
        +export_events_json()
        +export_zone_records_csv()
    }
    class IResearchAnalyzer {
        <<interface>>
        +analyze(events, records)
    }
    class RunObservatoryReplay {
        +execute(bars_csv, experiment, run_id)
    }

    ObservatoryEngine --> PivotEngine
    ObservatoryEngine --> ADREngine
    ObservatoryEngine --> LiquidityZoneEngine
    ObservatoryEngine --> ZoneTracker
    RunObservatoryReplay --> ObservatoryEngine
    RunObservatoryReplay --> IEventRepository
    RunObservatoryReplay --> IResearchAnalyzer
```

---

## 5. Research Pipeline

```
Historical CSV / Live MT5 ticks
        │
        ▼
ObservatoryEngine (observe only)
        │
        ├── Events → IEventRepository
        └── ZoneObservationRecord summaries
                │
                ▼
        IEventExporter (CSV + JSON)
                │
                ▼
        AnalyzerRegistry (M2 framework / M3 answers)
                │
                ├── RQ-001 BounceRateAnalyzer ✅
                ├── RQ-002 SpreadAnalyzer (M3)
                ├── RQ-003 SessionAnalyzer (M3)
                └── RQ-004 AdrRegimeAnalyzer (M3)
                │
                ▼
        Evidence-First Gate → M4 Trading Engine
```

---

## 6. CSV Schema

**Raw events:** `results/observatory/events.csv` — one row per event (see `CsvJsonEventExporter.EVENT_CSV_FIELDS`)

**Research summary:** `results/observatory/zone_records.csv`

| Column | Description |
|--------|-------------|
| Date | Trading day |
| Symbol | Instrument |
| Zone | S1, S2, R1, R2, PIVOT |
| Pivot | Daily pivot |
| ADR_Pips | Adaptive ADR |
| Touch_Number | 1st, 2nd, 3rd touch |
| First_Touch | ISO timestamp |
| Second_Touch | ISO timestamp |
| Spread_Pips | At first touch |
| Session | Asia, London, … |
| Max_Rejection_Pips | Bounce magnitude |
| Max_Breakout_Pips | Break magnitude |
| MFE_Pips / MAE_Pips | Excursion |
| Time_To_Rejection_Sec | Latency |
| Time_To_Breakout_Sec | Latency |
| Zone_Lifetime_Sec | Observation window |
| Outcome | rejected / broken / open |

Schema: [`schemas/events/zone-record.schema.json`](../../schemas/events/zone-record.schema.json)

---

## 7. Event Model

| Event | When |
|-------|------|
| `pivot_calculated` | Session open |
| `adr_calculated` | After ADR compute |
| `liquidity_zone_created` | Per S1/S2/R1/R2/PIVOT band |
| `zone_touched` | Price enters band |
| `zone_rejected` | Bounce ≥ threshold |
| `zone_broken` | Breakout ≥ threshold |
| `session_changed` | Session bucket change |
| `spread_updated` | Each bar |
| `end_of_day` | Session close |

---

## 8. Visual Debug (MQL5)

`LPR_Observatory.mq5` draws:

- Pivot (gold horizontal line)
- S1/S2 (blue), R1/R2 (red)
- Labels: ADR, Session, Touch counter, Research status

**No trading objects.** No `OrderSend`.

---

## 9. CLI

```bash
cd research
lpr observe-replay tests/fixtures/sample_month_h1.csv \
  --experiment ../config/experiments/H001-baseline.yaml \
  --run-id OBS-20260726 \
  --output-dir ../results/observatory
```

---

## 10. Unit Test Plan

| ID | Test | File |
|----|------|------|
| M2-T1 | No trading code in observatory | `test_m2_observatory.py` |
| M2-T2 | Pivot + ADR engines | `test_m2_observatory.py` |
| M2-T3 | Replay produces events | `test_m2_observatory.py` |
| M2-T4 | Deterministic replay | `test_m2_observatory.py` |
| M2-T5 | CSV/JSON export | `test_m2_observatory.py` |
| M2-T6 | RQ-001 analyzer framework | `test_m2_observatory.py` |

---

## 11. Integration Test Plan

| ID | Scenario | Pass |
|----|----------|------|
| M2-I1 | 1-month CSV replay end-to-end | events.json + zone_records.csv exist |
| M2-I2 | MQL5 Observatory compiles | MetaEditor 0 errors |
| M2-I3 | MQL5 24h demo — zero orders | Account history empty |
| M2-I4 | Event count matches manual touch count (sample day) | Chart review |
| M2-I5 | Regression M0–M1 tests unchanged | CI green |

---

## 12. Future Extension Points

| Extension | Mechanism |
|-----------|-----------|
| SQLite event store | New `IEventRepository` impl — swap at composition root |
| Live MT5 event stream | `IMarketObserver` MQL5 → Python bridge |
| RQ-002–004 analyzers | Register in `AnalyzerRegistry` — no host edits |
| Postgres / 80k+ events | `IEventRepository` adapter |
| M3 analytics CLI | `lpr analyze-events` reads repository |
| Penetration vs touch | Not in M2 — observation only |

---

## 13. Success Criteria Checklist

- [x] Observe one month historical data without trading
- [x] All event types recorded
- [x] CSV + JSON export via interfaces
- [x] Visual debug MQL5 skeleton
- [x] No trading code in Python observatory path
- [x] Deterministic replay
- [x] Analyzer plugin framework (RQ-001 sample)
- [ ] 10,000 quality events (requires live/long-history run — M2 ops)
- [ ] MQL5 demo 24h validation (manual)

---

*End of M2 Implementation Report*
