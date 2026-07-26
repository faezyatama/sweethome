# LPR Framework — Dependency Rules

| Field | Value |
|-------|-------|
| **Document ID** | LPR-DEP-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-25 |
| **Parent Documents** | [ARCHITECTURE.md](ARCHITECTURE.md), [MODULE-DESIGN.md](MODULE-DESIGN.md) |

---

## Rule

> **Outer layers may depend on inner layers.**  
> **Inner layers must never depend on outer layers.**

> **Never access MT5 APIs from Domain.** See [NEVER-RULES.md](NEVER-RULES.md) NV-03.

The Domain layer is the innermost ring. It has **zero outward dependencies**.

---

## Table of Contents

1. [Dependency Direction](#1-dependency-direction)
2. [Layer Dependency Matrix](#2-layer-dependency-matrix)
3. [Domain Isolation — Forbidden Knowledge](#3-domain-isolation--forbidden-knowledge)
4. [What Domain May Contain](#4-what-domain-may-contain)
5. [Application Layer Boundaries](#5-application-layer-boundaries)
6. [Adapter Layer Responsibilities](#6-adapter-layer-responsibilities)
7. [Import Rules by Package](#7-import-rules-by-package)
8. [Violation Detection](#8-violation-detection)
9. [Compliance Checklist](#9-compliance-checklist)

---

## 1. Dependency Direction

```
┌─────────────────────────────────────────────────────────┐
│  OUTERMOST — Frameworks & Drivers                       │
│  MT5 │ MQL5 │ SQLite │ Parquet │ CSV │ Telegram │ UI    │
├─────────────────────────────────────────────────────────┤
│  Interface Adapters                                     │
│  SimAdapter │ MQL5ExecAdapter │ Repositories │ Loggers    │
├─────────────────────────────────────────────────────────┤
│  Application (Use Cases)                                │
│  RunBacktest │ RunOptimization │ ValidateExperiment     │
├─────────────────────────────────────────────────────────┤
│  INNERMOST — Domain                                       │
│  PivotEngine │ ADREngine │ Strategy │ Value Objects     │
└─────────────────────────────────────────────────────────┘

        ──── allowed dependency direction ────▶
                    (inward only)
```

| Rule | Statement |
|------|-----------|
| **DR-01** | Outer layers **may** depend on inner layers |
| **DR-02** | Inner layers **must never** depend on outer layers |
| **DR-03** | Domain **must never** import from Application, Adapters, or Frameworks |
| **DR-04** | Application **may** import Domain and Port interfaces — **not** concrete adapters |
| **DR-05** | Adapters **may** import Domain, Application ports, and Frameworks |
| **DR-06** | Frameworks are leaf nodes — they import nothing from LPR |

**Violation of DR-01 through DR-06 is a merge blocker** — no ADR can override without restructuring the change.

---

## 2. Layer Dependency Matrix

|  | Domain | Application | Adapters | Frameworks |
|--|:------:|:-----------:|:--------:|:----------:|
| **Domain** | ✅ internal | ❌ | ❌ | ❌ |
| **Application** | ✅ | ✅ internal | ❌ | ❌ |
| **Adapters** | ✅ | ✅ ports only | ✅ internal | ✅ |
| **Frameworks** | ❌ | ❌ | ❌ | ✅ internal |

**Legend:** ✅ permitted · ❌ prohibited

### Dependency Examples

```
✅ ALLOWED
  RunBacktest (Application)  →  IStrategy (Port)
  RunBacktest (Application)  →  PivotEngine (Domain)
  SimAdapter (Adapter)       →  IBacktestSink (Port, self)
  SimAdapter (Adapter)       →  PenetrationFill (Domain/Adapter)
  ParquetBarRepository       →  sqlite3 / pyarrow (Framework)
  composition_root           →  everything (wiring only)

❌ PROHIBITED
  PivotEngine (Domain)       →  sqlite3
  PivotEngine (Domain)       →  MetaTrader5
  DailyPivotReversalStrategy →  RunBacktest
  ADREngine (Domain)         →  optuna
  OrderIntent (Domain)       →  telegram
  RiskPolicy (Domain)        →  OrderSend (MQL5)
  RunBacktest (Application)  →  ParquetBarRepository (concrete)
```

---

## 3. Domain Isolation — Forbidden Knowledge

The Domain layer **knows nothing about** the following. Not by convention — by **architectural enforcement**.

### 3.1 Forbidden Dependencies

| Category | Forbidden In Domain | Why | Belongs In |
|----------|---------------------|-----|------------|
| **MQL5** | `#include`, MQL5 types, EA lifecycle | Execution language — not domain | Exec Adapter (M7) |
| **MT5** | `OrderSend`, `SymbolInfo*`, `TimeCurrent`, terminal APIs | Broker platform — not domain | `MT5BrokerAdapter` |
| **SQLite** | `sqlite3`, SQL queries, connection strings | Storage — not domain | `SQLiteExperimentRepository` |
| **CSV** | `csv`, `pandas.read_csv`, file paths | Data format — not domain | `ParquetBarRepository`, ingestion adapter |
| **Parquet** | `pyarrow`, `parquet` | Data format — not domain | `ParquetBarRepository` |
| **Telegram** | Bot APIs, notifications, webhooks | External service — not domain | Notification adapter (future) |
| **UI** | CLI rendering, web, dashboard, charts | Presentation — not domain | Research CLI, dashboard (V3.2) |
| **Optimization** | Optuna, grid search, parameter sweeps | Research process — not domain | `RunOptimization`, `IOptimizer` impls |
| **AI / ML** | PyTorch, scikit-learn, ONNX, model inference | External intelligence — not domain | `IFeatureProvider`, AI adapter (V3) |
| **Broker APIs** | FIX, REST broker endpoints, order routing | Execution — not domain | `IBrokerAdapter` implementations |

### 3.2 Extended Forbidden List

Domain also must not reference:

| Category | Examples | Belongs In |
|----------|----------|------------|
| File I/O | `open()`, `Path.read_text()`, `os.path` | Adapters |
| Network | `requests`, `httpx`, sockets | Adapters |
| Logging frameworks | `logging.getLogger`, `Print()` | Adapter decorators, `ILogger` impl |
| Configuration files | YAML/JSON loading, env vars | Composition root, config adapter |
| Time sources | `datetime.now()`, `TimeCurrent()` | `IClock` adapter — inject into Application, not Domain |
| Database ORMs | SQLAlchemy, Peewee | Repository adapters |
| Process/threading | `multiprocessing`, `threading` | Application orchestration |
| Serialization | `json.dump`, pickle | Adapters |
| Plotting | Matplotlib, Plotly | Report generator adapter |

### 3.3 The Domain Purity Rule

> **If removing MT5, SQLite, MQL5, and Python from the project would break a Domain module, that module is in the wrong layer.**

Domain modules must be expressible as pure logic over value objects and configuration structs — with no runtime environment assumed.

---

## 4. What Domain May Contain

Domain is restricted to:

| Allowed | Examples |
|---------|----------|
| **Value objects** | `Bar`, `Price`, `OrderIntent`, `LiquidityZone`, `DecisionRecord` |
| **Domain services** | `PivotEngine`, `ADREngine`, `LiquidityZoneEngine` |
| **Strategy logic** | `DailyPivotReversalStrategy` — composes domain services |
| **Risk rules (pure evaluation)** | `MaxPendingOrdersRule.check()` — receives snapshot, returns decision |
| **Configuration structs** | `ADRConfig`, `ZoneConfig`, `H001Config` — typed dataclasses, not loaded from files |
| **Result types** | `Result[T, Error]`, `DomainError` |
| **Enums** | `SignalType`, `OrderSide` |
| **Pure functions** | Metric formulas if used by domain (prefer Application for aggregate metrics) |

### Domain Module Import Allowlist

Python Domain packages (`research/lpr/domain/`) may import **only**:

```python
# ALLOWED in domain/
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum, auto
from typing import Sequence, Optional, Protocol
from decimal import Decimal          # if needed for precision

# Other domain modules
from lpr.domain.value_objects import Bar, Price
from lpr.domain.result import Result, DomainError
from lpr.domain.ports import IPivotCalculator   # Port definitions live WITH domain

# PROHIBITED in domain/ — merge blocker
import sqlite3                          # ❌
import csv                              # ❌
import json                             # ❌
import pandas                           # ❌
import pyarrow                          # ❌
import optuna                           # ❌
import MetaTrader5                      # ❌
import requests                         # ❌
from pathlib import Path                # ❌ file I/O
from lpr.adapters.* import *            # ❌ adapter layer
from lpr.application.* import *         # ❌ application layer
```

MQL5 Domain includes (`Include/LPR/Domain/`) may **not** import:

```cpp
// PROHIBITED in Domain/
#include <Trade/Trade.mqh>              // ❌ broker API
#include "LPR/Adapters/MT5BrokerAdapter.mqh"  // ❌
#include "LPR/Execution/OrderManager.mqh"     // ❌
#include "LPR/Infrastructure/Logger.mqh"      // ❌
```

---

## 5. Application Layer Boundaries

Application (use cases) sits between Domain and Adapters.

### May Depend On

- Domain modules and value objects
- Port interfaces (`IStrategy`, `IBacktestSink`, `IExperimentRepository`, etc.)
- Other use cases (sparingly)

### Must NOT Depend On

| Forbidden | Example Violation |
|-----------|-------------------|
| Concrete adapters | `from lpr.adapters.parquet_repository import ParquetBarRepository` in `RunBacktest` |
| Frameworks | `import sqlite3` in `RunOptimization` |
| MQL5 / MT5 | Any broker or terminal API |
| Optimization libraries | `import optuna` in use case — inject `IOptimizer` instead |
| AI libraries | `import torch` in use case — inject `IFeatureProvider` instead |
| UI / Telegram | Notification or rendering in use case |

### Application Receives Dependencies Via Injection

```python
# CORRECT — Application depends on Port, not concrete class
class RunOptimization:
    def __init__(
        self,
        optimizer: IOptimizer,              # Port — not OptunaOptimizer
        backtest_factory: BacktestFactory, # factory at composition root
        experiment_repo: IExperimentRepository,  # Port — not SQLite
    ) -> None: ...
```

---

## 6. Adapter Layer Responsibilities

Adapters are the **only** layer that may touch forbidden technologies.

| Adapter | May Import | Translates To/From |
|---------|------------|-------------------|
| `ParquetBarRepository` | pyarrow, pathlib | `IBarRepository` ↔ Parquet files |
| `SQLiteExperimentRepository` | sqlite3 | `IExperimentRepository` ↔ SQLite |
| `SimAdapter` | (internal state only) | `IBacktestSink` ↔ simulated fills |
| `MQL5ExecAdapter` | MQL5 Trade API | `IOrderExecutor` ↔ MT5 orders |
| `MT5BrokerAdapter` | OrderSend, SymbolInfo | `IBrokerAdapter` ↔ MT5 |
| `JsonManifestReader` | json, pathlib | `IManifestReader` ↔ manifest file |
| `RandomSearchOptimizer` | (stdlib only) | `IOptimizer` ↔ parameter space |
| `TelegramNotifier` (future) | telegram API | notification ↔ external service |
| `ReportGenerator` (future) | matplotlib | metrics ↔ HTML/PDF |

**Adapter rule:** All foreign technology coupling is **contained and replaceable** within adapter modules.

---

## 7. Import Rules by Package

```
research/lpr/
├── domain/           →  domain/ ONLY (+ stdlib + typing)
├── application/      →  domain/, ports (interfaces)
├── adapters/         →  domain/, application/ports, frameworks
├── cli/              →  everything (composition root)
│   └── composition_root.py  →  ONLY file that imports concretions
└── ports.py          →  lives in domain/ or shared; no implementations
```

### MQL5 Include Structure

```
Include/LPR/
├── Domain/           →  Domain/ ONLY (no Adapters, no Execution)
├── Ports/            →  abstract interfaces ONLY
├── Application/      →  Domain/, Ports/
├── Adapters/         →  Domain/, Ports/, MT5 API
├── Execution/        →  Adapters/, Ports/ (NOT Domain engines)
└── Experts/LPR_EA.mq5 →  composition root ONLY
```

**M7 rule:** MQL5 `Domain/` folder from Python domain is **not replicated**. MQL5 ExecAdapter reads manifest — it does not contain pivot/ADR computation (V1).

---

## 8. Violation Detection

### 8.1 Static Analysis (CI)

```bash
# Python — domain must not import adapters or application
lint-imports -- forbidden \
  "lpr.domain.* -> lpr.adapters.*" \
  "lpr.domain.* -> lpr.application.*" \
  "lpr.application.* -> lpr.adapters.*"

# Forbidden modules in domain
lint-imports -- forbidden \
  "lpr.domain.* -> sqlite3" \
  "lpr.domain.* -> pandas" \
  "lpr.domain.* -> pyarrow" \
  "lpr.domain.* -> optuna" \
  "lpr.domain.* -> MetaTrader5"
```

### 8.2 Code Review Smells

| Smell | Layer Violation |
|-------|-----------------|
| `import sqlite3` in `pivot.py` | Domain → SQLite |
| `OrderSend()` in strategy | Domain → MT5 |
| `pd.read_csv()` in ADR engine | Domain → CSV/Pandas |
| `optuna.create_study()` in use case | Application → Optimization (concrete) |
| `requests.post(telegram_url)` in domain | Domain → Telegram |
| `matplotlib.pyplot` in strategy | Domain → UI |
| `torch.load(model)` in pivot engine | Domain → AI |
| `open("config.yaml")` in domain service | Domain → File I/O |

### 8.3 Test Verification

Domain tests run with **no fixtures requiring filesystem, network, or database**:

```bash
# Domain tests must pass in isolated environment
pytest research/tests/unit/domain/ --no-cov
# No conftest.py in domain/ may create SQLite or temp file dependencies
```

---

## 9. Compliance Checklist

Every pull request:

### Domain Purity

- [ ] No imports from `adapters/`, `application/`, or framework packages in `domain/`
- [ ] No MQL5 broker API calls in Domain includes
- [ ] No file I/O, network, database, or logging in domain modules
- [ ] Domain modules importable without MT5, SQLite, or Optuna installed
- [ ] Domain tests pass with zero external service dependencies

### Dependency Direction

- [ ] Application imports only Domain + Port interfaces — no concrete adapters
- [ ] Adapters contain all framework coupling
- [ ] New concretion wired in `composition_root.py` / `LPR_EA.mq5` only
- [ ] No inward layer imports from outer layer (see matrix §2)

### Forbidden Knowledge

- [ ] Domain knows nothing about: MQL5, MT5, SQLite, CSV, Telegram, UI, Optimization, AI, Broker APIs
- [ ] Optimization logic in `IOptimizer` implementation — not in use case internals
- [ ] AI inference in `IFeatureProvider` adapter — not in strategy domain logic

---

## Appendix: Quick Reference

```
OUTER  →  may depend on  →  INNER     ✅
INNER  →  depends on     →  OUTER     ❌  merge blocker

Domain knows:
  ✅ pivot math, ADR, zones, signals, value objects, pure risk rules
  ❌ MQL5, MT5, SQLite, CSV, Telegram, UI, Optimization, AI, Broker APIs
```

---

## Related Documents

| Document | Scope |
|----------|-------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System topology, four pillars |
| [MODULE-DESIGN.md](MODULE-DESIGN.md) | Module catalog, coupling rules LC-01 |
| [INTERFACE-FREEZE-POLICY.md](INTERFACE-FREEZE-POLICY.md) | Port stability |
| [EXTENSIBILITY-CONTRACT.md](EXTENSIBILITY-CONTRACT.md) | Extension and breaking change rules |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial dependency rules and domain isolation |

---

*Outer depends on inner. Inner never depends on outer. Domain knows pure logic only.*
