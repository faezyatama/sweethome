# ADR-001: Why Clean Architecture?

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-26 |
| **Deciders** | LPR Architecture Team |
| **Related** | DD-004, [MODULE-DESIGN.md](../architecture/MODULE-DESIGN.md), [DEPENDENCY-RULES.md](../architecture/DEPENDENCY-RULES.md), M0 |

---

## Why Clean Architecture?

The LPR Framework must validate trading hypotheses with statistical rigor while eventually executing live orders through MetaTrader 5. These concerns pull in opposite directions:

- **Research** needs fast iteration, rich libraries, reproducible experiments, and testable domain logic.
- **Execution** needs broker-native order routing with minimal latency and operational reliability.

Without explicit architectural boundaries, domain logic (pivot, ADR, zones, signals) leaks into backtest adapters, CLI scripts, SQLite repositories, and MQL5 Expert Advisors. That coupling makes unit testing impossible, causes research–execution drift, and turns every infrastructure change into a domain rewrite.

The project also commits to **Built Once, Extended Forever** — port interfaces frozen after their introducing milestone. That requires **Dependency Inversion**: use cases depend on abstractions, not concretions. Clean Architecture is the structural pattern that enforces this.

---

## Decision

Adopt **Clean Architecture** (Uncle Bob) with four concentric rings. Dependencies point **inward only**.

| Ring | Contents | May Depend On |
|------|----------|---------------|
| **Domain** | Entities, value objects, domain services (`PivotEngine`, `ADREngine`, `LiquidityZoneEngine`, `DailyPivotReversalStrategy`, `OrderIntent`) | Nothing external |
| **Application** | Use cases (`RunBacktest`, `RunOptimization`, `PromoteExperiment`, `GenerateManifest`) | Domain + port interfaces |
| **Interface Adapters** | Port implementations (`SimAdapter`, `MQL5ExecAdapter`, repositories, loggers) | Domain, Application, frameworks |
| **Frameworks & Drivers** | MT5, Parquet, SQLite, CLI, file system | Nothing (leaf nodes) |

**Single-Brain, Dual-Adapter topology (V1):**

- Python owns **all** domain and application logic.
- MQL5 is an **Exec Adapter only** — reads promoted manifest, manages orders. No pivot/ADR/zone computation in MQL5 V1.
- Backtest runs through `SimAdapter`; live runs through `MQL5ExecAdapter`.

Port interfaces (`IPivotCalculator`, `IStrategy`, `IBacktestSink`, etc.) are defined in the Application layer and implemented by adapters. Wiring happens at the composition root only.

---

## Consequences

### Positive

- **Domain is fully unit-testable** without MT5, SQLite, or file I/O.
- **Research–execution alignment** — one brain computes levels; MQL5 only executes what the manifest says.
- **Interface freeze is enforceable** — ports are the stable boundary; adapters are replaceable.
- **Hypothesis isolation** — new strategies extend `IStrategy`; domain engines remain unchanged.
- **Clear onboarding** — every module has an assigned ring; dependency violations are detectable in review and CI.

### Negative

- **More files and indirection** than a monolithic script — acceptable trade for a multi-milestone platform.
- **Composition root complexity** — DI wiring must be explicit; no hidden globals or service locators.
- **Learning curve** — contributors must understand ring rules before adding modules.
- **MQL5 cannot self-compute** in V1 — requires manifest pipeline; offline/disconnected EA behavior depends on manifest freshness.

### Future Impact

- **M1–M8:** All modules classified by ring from day one; no retrofit needed.
- **V1.5 (C++ core):** Domain ring can migrate to C++ without changing port contracts — adapters swap implementation, not interface.
- **M13+ (filters, tick backtest):** New ports alongside frozen ones — Clean Architecture enables additive extension.
- **Breaking changes:** Require ADR with proof that extension mechanisms are insufficient.

---

## Alternatives

| Alternative | Why Rejected |
|-------------|--------------|
| **Monolithic Python script** | No separation of domain from I/O; untestable; blocks multi-hypothesis extension |
| **Dual-runtime duplicated domain (DD-008)** | Guaranteed research–execution drift; parity tests detect failure after damage ([ARCHITECTURE-REVIEW C-01](../architecture/ARCHITECTURE-REVIEW.md)) |
| **Traditional 3-tier (UI / Service / Data)** | "Service" layer becomes a God class; no dependency inversion; domain knows about DB and broker |
| **Hexagonal Architecture only (no ring hierarchy)** | Compatible in spirit but lacks explicit Application vs Domain split; Clean Architecture adds use-case clarity LPR needs |
| **Framework-first (backtest library owns domain)** | Domain logic coupled to backtest engine API; cannot swap engines or test pivot math in isolation |
| **Event-driven microservices** | Massive operational overhead for a single-researcher V1 hypothesis test |

---

## Status

**Accepted** — binding for all M0–M8 implementation.

---

*End of ADR-001*
