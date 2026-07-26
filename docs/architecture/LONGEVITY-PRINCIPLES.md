# LPR Framework — Longevity Principles

| Field | Value |
|-------|-------|
| **Document ID** | LPR-LONG-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent** | [ARCHITECTURE.md](ARCHITECTURE.md), [ADR-001](../adr/ADR-001-clean-architecture.md) |

---

## Design Mandate

> **Design for replacement, not permanence.**  
> **The Domain layer must remain untouched for years.**

The framework is a **product**, not a single Expert Advisor. Assume:

- Future developers will join without oral history
- The codebase will exceed **100,000 lines**
- **100+ strategies** will coexist
- **Every implementation** will eventually be replaced
- **MT5 today** does not mean MT5 forever

---

## Self-Review (M0 Bootstrap)

| Question | Answer | Architectural Mechanism |
|----------|--------|-------------------------|
| Can this support **100 future strategies**? | **Yes** | `IStrategy` + `IStrategyRegistry`; one package per strategy; composition-root registration only |
| Can this support **multiple brokers**? | **Yes** | `IBrokerAdapter` + `IBrokerRegistry` + `BrokerIdentity`; N adapters coexist |
| Can this support **MT5 today and another platform tomorrow**? | **Yes** | `IPlatformAdapter` + `IExecutionAdapter`; `ExecutionPlatform` enum; Domain has zero platform imports |
| Can **AI modules** integrate **without changing Domain**? | **Yes** | `IFeatureProvider` + `FeatureVector` value object; ML stays in adapters; strategies consume data only |
| Can **new strategies** be added **without modifying existing ones**? | **Yes** | Open/closed via ports; new `strategies/<id>/` package; registry line in composition root |
| Can the project **survive five years** of development? | **Yes** | Frozen ports, additive milestones, ADR/Decision Log discipline, no God classes |

If any answer becomes **No** in a future review, **stop feature work** and fix the boundary before proceeding.

---

## Replaceability Matrix

| Component | Port | Swap Without Touching |
|-----------|------|------------------------|
| Strategy | `IStrategy` | Other strategies, RunBacktest, Domain |
| Broker | `IBrokerAdapter` | Other brokers, strategies, Domain |
| Platform | `IPlatformAdapter`, `IExecutionAdapter` | MT5 → Nautilus → FIX; Domain |
| Backtest fill | `IFillModel` | SimAdapter internals |
| Optimizer | `IOptimizer` | RunOptimization |
| Validation gate | `IValidationGate` | ValidationPipeline |
| Data store | `IBarRepository`, `IExperimentRepository` | All use cases |
| AI features | `IFeatureProvider` | Strategies (consume `FeatureVector` only) |
| Pre-signal filter | `IFilter` | Filter chain in Application |
| Multi-symbol | `IPortfolioProvider` | Single-symbol strategies unchanged |

**Domain engines** (Pivot, ADR, Zone) swap via `IPivotProvider`, `IADRProvider`, `ILiquidityZoneCalculator` — not by editing consumers.

---

## What Domain Knows (Permanent)

- Value objects: `Price`, `LiquidityZone`, `TradeSignal`, `FeatureVector`, …
- Port **definitions** (Protocol types)
- Pure formulas in domain services (M1+) — **no I/O, no platform, no ML**

## What Domain Never Knows

- MT5, MQL5, FIX, REST broker APIs
- SQLite, Parquet, Postgres
- PyTorch, ONNX, scikit-learn
- Strategy count, broker count, or which platform is active

---

## Plugin Registration Rule

```
New capability = new implementation + registry entry
               ≠ edit existing implementation
               ≠ edit Domain
               ≠ edit frozen port signature
```

Host modules (`RunBacktest`, `ValidateExperiment`, …) are written once and frozen after their introducing milestone.

---

## Scaling to 100+ Strategies

| Concern | Solution |
|---------|----------|
| Discovery | `IStrategyRegistry.list_metadata()` |
| Isolation | One Python package per `strategy_id` |
| Config | Per-strategy YAML under `schemas/strategy/` |
| Testing | Contract tests on `IStrategy`; per-strategy unit tests |
| Optimization | `IOptimizerRegistry` — same pipeline for all strategies |
| Live | Manifest carries `strategy_id`; MQL5 ExecAdapter unchanged |

---

## Scaling to Multiple Brokers / Platforms

```
                    ┌─────────────────┐
                    │  Application    │
                    │  (use cases)    │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
     IExecutionAdapter  IBrokerRegistry  IPlatformAdapter
              │              │              │
     ┌────────┴───┐   ┌──────┴─────┐  ┌─────┴──────┐
     │ Sim (M3)   │   │ MT5 (M7)   │  │ MT5 term   │
     │ Nautilus   │   │ IB (V2)    │  │ FIX (V2)   │
     └────────────┘   └────────────┘  └────────────┘
```

Use cases depend on **ports only**. Adding broker #5 = new adapter class + one registry entry.

---

## AI Integration Path (Domain Untouched)

1. Adapter implements `IFeatureProvider` (loads model, calls API)
2. Returns `FeatureVector` — plain `dict[str, Decimal]`
3. Optional `IFilter` chain applies AI scores before strategy
4. Strategy reads features from `StrategyContext.parameters` or injected provider
5. **Domain never imports ML libraries**

---

## Anti-Patterns (Merge Blockers)

| Anti-pattern | Why it kills longevity |
|--------------|------------------------|
| `if strategy_id == "H001":` in use case | Breaks at strategy #2 |
| Pivot math in MQL5 (V1+) | Research/live drift (RR-007) |
| ML import in Domain | Domain can never stay stable |
| Fat `ITradingSystem` interface | God port — unmaintainable at 100k LOC |
| Editing frozen port for one strategy | Forces cascade refactor |

---

## Related Documents

| Document | Scope |
|----------|-------|
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Built Once. Extended Forever. |
| [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md) | Port immutability |
| [DEPENDENCY-RULES.md](DEPENDENCY-RULES.md) | Domain isolation |
| [strategies/README.md](../research/lpr/strategies/README.md) | Strategy plugin layout |

---

*Optimize for longevity, not speed.*
