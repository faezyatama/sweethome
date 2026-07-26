# LPR Framework — Design Decisions Record

| Field | Value |
|-------|-------|
| **Document ID** | LPR-DD-001 |
| **Version** | 1.0.0 |
| **Status** | Draft |
| **Date** | 2026-07-25 |
| **Parent Document** | [SRS.md](../SRS.md) |

---

## Purpose

This document records every significant design decision for the Liquidity Pivot Reversal Framework (LPR Framework). Each decision follows a mandatory structure:

1. **Reason** — why this decision was made
2. **Advantages** — what we gain
3. **Disadvantages** — what we sacrifice or risk
4. **Future impact** — how this decision affects later versions
5. **Alternative approaches** — what was considered and rejected

**Assumptions** are documented separately with explicit justification and validation criteria. No assumption is treated as implicit.

---

## Table of Contents

### Architectural Decisions
- [DD-001: Dual-Runtime Architecture](#dd-001-dual-runtime-architecture)
- [DD-002: Python as Research Runtime](#dd-002-python-as-research-runtime)
- [DD-003: MQL5 as Execution Runtime](#dd-003-mql5-as-execution-runtime)
- [DD-004: Layered Architecture with Strict Dependency Rules](#dd-004-layered-architecture-with-strict-dependency-rules)
- [DD-005: Thin EA Orchestrator Pattern](#dd-005-thin-ea-orchestrator-pattern)
- [DD-006: Monorepo Structure](#dd-006-monorepo-structure)

### Strategy & Domain Decisions
- [DD-007: Declarative Strategy Specification (YAML + JSON Schema)](#dd-007-declarative-strategy-specification-yaml--json-schema)
- [DD-008: Domain Logic in Both Runtimes with Parity Verification](#dd-008-domain-logic-in-both-runtimes-with-parity-verification)
- [DD-009: Schema-Driven Parameter Management](#dd-009-schema-driven-parameter-management)
- [DD-010: Standard Daily Pivot Formula (V1)](#dd-010-standard-daily-pivot-formula-v1)
- [DD-011: Adaptive ADR Engine Design](#dd-011-adaptive-adr-engine-design)
- [DD-012: Liquidity Zones Derived from Pivot + ADR](#dd-012-liquidity-zones-derived-from-pivot--adr)
- [DD-013: Limit Orders Only in V1](#dd-013-limit-orders-only-in-v1)
- [DD-014: No Indicators or Trend Filters in V1](#dd-014-no-indicators-or-trend-filters-in-v1)

### Research & Validation Decisions
- [DD-015: Event-Driven Backtest Engine](#dd-015-event-driven-backtest-engine)
- [DD-016: Gated Promotion Pipeline](#dd-016-gated-promotion-pipeline)
- [DD-017: Experiment Registry for All Runs](#dd-017-experiment-registry-for-all-runs)
- [DD-018: Grid Search as Primary Optimizer (V1)](#dd-018-grid-search-as-primary-optimizer-v1)
- [DD-019: Walk-Forward as Mandatory Promotion Gate](#dd-019-walk-forward-as-mandatory-promotion-gate)
- [DD-020: Expectancy as Primary Optimization Objective](#dd-020-expectancy-as-primary-optimization-objective)

### Infrastructure Decisions
- [DD-021: Parquet as Research Data Storage Format](#dd-021-parquet-as-research-data-storage-format)
- [DD-022: Hierarchical Configuration with Override Rules](#dd-022-hierarchical-configuration-with-override-rules)
- [DD-023: Structured JSON Logging and DecisionRecords](#dd-023-structured-json-logging-and-decisionrecords)
- [DD-024: Result Object Error Handling Pattern](#dd-024-result-object-error-handling-pattern)
- [DD-025: Centralized Risk Engine (Not Embedded in Strategy)](#dd-025-centralized-risk-engine-not-embedded-in-strategy)

### Documented Assumptions
- [A-001 through A-010](#documented-assumptions)

---

## Decision Template Reference

**Bootstrap decisions (DD-XXX)** in this document use the extended format (Reason, Advantages, Disadvantages, Future impact, Alternatives).

**All new major decisions from M0 onward** MUST be recorded as ADRs in `docs/adr/` using the mandatory format defined in [ADR-POLICY.md](ADR-POLICY.md):

```
# ADR-XXX: [Short Title]

## Why [Question]?
## Decision
## Consequences
## Alternatives
## Status
```

See [ADR-001: Why Clean Architecture?](../adr/ADR-001-clean-architecture.md) for the reference example.

---

## Architectural Decisions

### DD-001: Dual-Runtime Architecture

**Status:** Accepted

**Context:** The framework must support heavy statistical research AND live broker execution. These workloads have fundamentally different runtime requirements.

**Decision:** Split the system into two runtimes:
- **Research Runtime** (Python) — backtesting, optimization, statistics
- **Execution Runtime** (MQL5) — live/demo trading on MetaTrader 5

Both runtimes share a common strategy specification and parameter schema but execute independently.

**Reason:** Research workloads require libraries for statistics (SciPy, NumPy), optimization (Optuna, scikit-optimize), and data processing (Pandas, Polars) that do not exist in MQL5. Live execution requires native MT5 broker integration, which Python can only achieve through brittle bridges (MetaTrader5 Python package) that add latency, failure modes, and deployment complexity. Separating runtimes lets each environment use its strengths.

**Advantages:**
- Research iteration speed is unconstrained by MQL5 compilation and tester limitations
- Live execution uses native MT5 order routing with minimal latency
- Statistical tooling ecosystem is fully available in Python
- Each runtime can be tested, deployed, and scaled independently
- Clear boundary prevents research code from leaking into production paths

**Disadvantages:**
- Domain logic must exist in two languages (maintenance burden)
- Parity between runtimes must be actively verified — drift is a real risk
- Two sets of tests, tooling, and developer expertise required
- Configuration synchronization between runtimes adds operational complexity
- Bug fixes may need to be applied in two places

**Future impact:**
- V2+ multi-strategy support requires both runtimes to implement the `IStrategy` contract
- V3 AI integration lives exclusively in the research runtime; execution receives pre-computed features or promoted models
- A future unified runtime (e.g., C++ core with Python and MQL5 bindings) becomes possible if parity cost exceeds tolerance — this decision does not foreclose that path
- REST API (V3.2) sits above both runtimes as a third interface layer

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **MQL5-only** (all research in Strategy Tester) | MT5 tester lacks optimization sophistication (no walk-forward framework, no Monte Carlo, no custom metrics pipeline). Tester reports are not machine-readable without export hacks. Research speed is 10–50× slower than Python for parameter sweeps. |
| **Python-only** (MetaTrader5 Python package for live) | Python-to-MT5 bridge is not designed for low-latency order execution. Connection drops require reconnection logic. Cannot run as a native EA on VPS without Python runtime. Most MT5 VPS providers expect EAs, not Python scripts. |
| **C++ core with bindings** | Correct long-term architecture but excessive V1 scope. Requires building domain engines, backtest engine, and broker adapter in C++ before any hypothesis can be tested. Delays H001 validation by months. |
| **External platform (QuantConnect, Zipline)** | Locks strategy into third-party execution model. MQL5 deployment path is non-trivial. Less control over fill models, session boundaries, and MT5-specific behavior. |

---

### DD-002: Python as Research Runtime

**Status:** Accepted

**Context:** The research runtime must support backtesting, optimization, statistical validation, and experiment tracking.

**Decision:** Use Python 3.11+ as the sole research runtime language.

**Reason:** Python is the de facto standard for quantitative research. The libraries required for this project — statistical testing, numerical computation, data manipulation, optimization, and reporting — are mature and well-maintained in Python. No other language offers this breadth with comparable developer availability.

**Advantages:**
- Rich ecosystem: NumPy, Pandas, SciPy, statsmodels, Optuna, Matplotlib
- Fast prototyping — hypothesis changes can be tested in minutes
- Jupyter notebooks for exploratory analysis
- Large pool of quant developers familiar with Python
- pytest ecosystem for comprehensive testing
- Easy integration with future ML frameworks (scikit-learn, PyTorch)

**Disadvantages:**
- Performance ceiling lower than compiled languages for tick-level backtests
- GIL limits true parallelism (mitigated by multiprocessing for optimization sweeps)
- Dependency management complexity (virtual environments, pyproject.toml)
- Not the language used for live execution — creates the dual-runtime maintenance cost (see DD-001)

**Future impact:**
- V2 tick-level backtesting may require Polars or Rust extensions for performance — Python remains the orchestration layer
- V3 AI/ML modules integrate natively (PyTorch, scikit-learn)
- V3.2 REST API can be built with FastAPI in the same runtime
- If performance becomes critical, hot paths can be extracted to Cython/Rust while keeping Python interface

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **R** | Strong statistics but weak software engineering tooling. Smaller developer pool. Poor broker integration story. |
| **Julia** | Excellent numerical performance but immature quant finance ecosystem. Smaller community. Hiring difficulty. |
| **Java/Kotlin** | Good performance but slower research iteration. Quant finance libraries (Apache Commons Math) less suited to interactive research than Python. |
| **MQL5 for research** | See DD-001 — insufficient statistical and optimization tooling. |

---

### DD-003: MQL5 as Execution Runtime

**Status:** Accepted

**Context:** Validated strategies must execute live orders on a broker connected through MetaTrader 5.

**Decision:** Use MQL5 as the exclusive execution runtime. The EA is a thin orchestrator (see DD-005).

**Reason:** MetaTrader 5 is the target deployment platform. MQL5 is the only language that runs natively inside MT5 with direct, synchronous access to broker order functions (`OrderSend`, `OrderModify`, `PositionClose`), account state, and tick/bar feeds without intermediary processes.

**Advantages:**
- Native broker integration — no bridge, no latency overhead, no connection failure modes
- Runs on standard MT5 VPS infrastructure (widely available, low cost)
- Direct access to `OnTick`, `OnTrade`, `OnTimer` event handlers
- Strategy Tester available for sanity-check backtests (parity verification)
- Industry-standard deployment path for retail/institutional MT5 users

**Disadvantages:**
- Limited language features (no generics, limited collections, no package manager)
- Compilation required for every change (slow iteration vs Python)
- Debugging is harder than Python (limited REPL, print-based debugging)
- No built-in statistical or optimization libraries
- String handling and JSON parsing are cumbersome
- Single-threaded event model constrains concurrent operations

**Future impact:**
- V2 multi-strategy may require multiple EAs or a strategy router EA — MQL5 module system supports this via includes
- V3 AI inference in live mode would require ONNX model loading (MQL5 supports ONNX since build 3280) or external signal feed
- V3.2 monitoring dashboard reads DecisionRecords exported from MQL5, not live API calls
- If MT5 is ever replaced as execution platform, only the Execution Runtime layer changes — domain and strategy logic in Python remain valid

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **MQL4** | Legacy language. MT5 is the current platform. MQL4 lacks advanced order types and hedging support. |
| **Python via MetaTrader5 package** | See DD-001 — not suitable for production live execution due to bridge reliability and VPS incompatibility. Acceptable only for data export. |
| **FIX protocol direct** | Bypasses MT5 entirely. Requires FIX-enabled broker. Adds infrastructure complexity (FIX engine, connection management). Most retail/Prop MT5 brokers do not expose FIX. Excessive for V1. |
| **cTrader cAlgo (C#)** | Different platform. Would require abandoning MT5 target. No justification unless project scope changes. |

---

### DD-004: Layered Architecture with Strict Dependency Rules

**Status:** Superseded by [ADR-001](../adr/ADR-001-clean-architecture.md)

**Context:** The framework must remain maintainable as strategies, data sources, and execution targets grow over multiple versions.

**Decision:** Organize the system into five layers with a strict downward dependency rule:

1. Interfaces (CLI, MT5 Inputs, future API)
2. Application Services (Backtest, Optimization, Validation, Live, Reports)
3. Strategy & Domain (Strategy Modules, Pivot, ADR, Liquidity, Signals)
4. Execution & Risk (OMS, Risk Engine, Position Tracker, Broker)
5. Infrastructure (Data, Config, Logging, Events, Time/Session)

Upper layers may depend on lower layers. Lower layers never depend on upper layers. Strategy modules never call broker APIs directly.

**Reason:** Without layer boundaries, strategy logic inevitably embeds broker calls, logging, and configuration loading — making it impossible to backtest without a live terminal, impossible to swap strategies without modifying execution code, and impossible to test domain logic in isolation. Layered architecture is the simplest pattern that enforces separation of concerns for a system of this complexity.

**Advantages:**
- Domain engines are pure functions — testable without any infrastructure
- New strategies plug into Layer 3 without touching Layers 4 or 5
- Backtest engine replaces broker adapter with order simulator at Layer 4 boundary — no strategy changes needed
- Future API (V3.2) adds a new interface at Layer 1 without modifying domain logic
- Clear ownership boundaries for code review and testing

**Disadvantages:**
- More files and indirection than a monolithic EA script
- Initial development slower due to interface definitions before implementation
- Risk of over-abstraction if interfaces are designed for hypothetical future needs rather than current ones
- MQL5 lacks native interface support — must be simulated with abstract classes and virtual methods

**Future impact:**
- V2 strategy plugin system formalizes Layer 3 as a registry of `IStrategy` implementations
- V2.2 filter chain inserts between Domain and Strategy layers without breaking existing strategies
- V3.0 AI `RegimeClassifier` lives in Layer 3 as a `FeatureProvider`, feeding optional inputs to strategy composers
- V3.1 portfolio management adds a Layer 4.5 (Portfolio) between Execution and Application Services

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Monolithic EA** (all logic in one .mq5 file) | Standard for simple EAs but fails all maintainability goals. Cannot backtest in Python. Cannot add strategies without rewriting. Cannot test domain logic in isolation. Becomes unmaintainable beyond ~500 lines. |
| **Hexagonal (Ports & Adapters)** | More flexible than layered but adds complexity (port definitions, adapter registry) disproportionate to V1 scope. Layered architecture is a subset of hexagonal — can evolve toward it in V2 if needed. |
| **Microservices** | Separate services for backtest, optimization, execution. Excessive infrastructure for a single-strategy V1. Network latency between services adds no value when all run on one machine. Consider for V4.0 platform scale. |
| **Event Sourcing** | All state changes as immutable events. Powerful for audit but adds storage and replay complexity. DecisionRecords (DD-023) capture the audit benefit without full event sourcing overhead. Revisit for V3.2 dashboard. |

---

### DD-005: Thin EA Orchestrator Pattern

**Status:** Accepted

**Context:** The EA is one component of the framework, not the framework itself. Business logic must not live in the EA entry point.

**Decision:** `LPR_EA.mq5` acts as a thin orchestrator (~100–200 lines) that:
1. Loads configuration
2. Initializes strategy, OMS, and risk engine
3. Dispatches market events (`OnTick`, `OnTimer`) to the strategy module
4. Routes resulting order intents through risk engine → order manager
5. Logs DecisionRecords

All domain logic, strategy logic, and execution logic live in included `.mqh` modules.

**Reason:** In the initial architecture review, the most common failure mode for quant EA projects was identified: all logic embedded in `OnTick()` of a single file. This makes backtesting impossible outside MT5, makes strategy iteration require EA recompilation, and makes it impossible to run multiple strategies. The thin orchestrator pattern is the MQL5 equivalent of a dependency injection container.

**Advantages:**
- EA file is stable — strategy changes do not require modifying the orchestrator
- Strategy modules are independently testable (via MT5 test framework or parity-check)
- Multiple strategies can be swapped by changing one initialization line
- Orchestrator logic is simple enough to audit in a single review
- Matches the Python research runtime structure (CLI orchestrator → strategy module)

**Disadvantages:**
- More files to manage than a single-script EA
- MQL5 `#include` has no version control or dependency resolution (manual management)
- Initialization order matters — incorrect wiring causes subtle runtime errors
- Slightly higher call-stack overhead on each tick (negligible in practice)

**Future impact:**
- V2 multi-strategy: orchestrator loads strategy from config instead of hardcoded class
- V3.2: orchestrator could be generated from promoted experiment manifest
- If execution platform changes (e.g., FIX), only the orchestrator and broker adapter change

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Fat EA** (all logic in Experts file) | See DD-004 monolithic alternative. Prevents modular testing and strategy swapping. |
| **Multiple EAs** (one per strategy) | Works for V1 but does not scale — shared risk engine and portfolio state require cross-EA communication (GlobalVariables hack). Thin orchestrator with swappable strategy is cleaner. |
| **DLL-based logic** (C++ in DLL, MQL5 calls DLL) | Shared code between Python and MQL5 via C++ DLL. Eliminates parity issue. But: MQL5 DLL interface is C-only (no classes), debugging is hard, platform-specific compilation (Windows only for MT5). Premature for V1. Revisit if parity cost is too high. |

---

### DD-006: Monorepo Structure

**Status:** Accepted

**Context:** The project spans Python research code, MQL5 execution code, schemas, configs, and documentation. Repository organization affects collaboration, CI, and deployment.

**Decision:** Single monorepo containing all runtimes, schemas, configs, docs, and tools under one version control root.

**Reason:** The strategy specification, parameter schema, and domain formulas are shared contracts between Python and MQL5. Splitting into separate repositories would require cross-repo synchronization for every parameter change, schema update, or formula revision. A monorepo ensures atomic commits across all affected artifacts.

**Advantages:**
- Single commit can update schema + Python + MQL5 + docs atomically
- Parity-check tool lives alongside both runtimes it compares
- CI can run Python tests, MQL5 compilation, and parity checks in one pipeline
- Experiment registry references a single git commit hash
- Simplified onboarding — one clone, one repo

**Disadvantages:**
- Repository grows over time (mitigated by gitignoring datasets and results)
- Python and MQL5 developers see each other's code (may be confusing but promotes cross-runtime awareness)
- CI pipeline must handle two language ecosystems

**Future impact:**
- V2+ may use monorepo tools (Nx, Bazel) if build complexity grows
- V3.2 web dashboard could live in the same repo under `dashboard/`
- If team grows significantly, selective checkout (sparse clone) mitigates size concerns

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Multi-repo** (research repo + execution repo) | Schema/parameter sync becomes a manual cross-repo dependency. Version mismatch between research and execution is a deployment risk. |
| **Git submodules** | Adds clone complexity. Submodule pointer updates are error-prone. Team feedback consistently negative on submodule workflows. |
| **Separate docs repo** | Documentation drift from code. ADRs and SRS must version alongside the code they describe. |

---

## Strategy & Domain Decisions

### DD-007: Declarative Strategy Specification (YAML + JSON Schema)

**Status:** Accepted

**Context:** Strategy behavior must be defined once and interpreted by both runtimes. EA input parameters alone are insufficient as a specification layer.

**Decision:** Strategy behavior is declared in a YAML specification file (`schemas/strategy/daily-pivot-reversal.v1.yaml`). Parameter types, bounds, and defaults are defined in a JSON Schema (`schemas/parameters/lpr-v1.schema.json`). Both runtimes load and validate against these files.

**Reason:** EA input parameters in MQL5 are flat, untyped, and have no validation beyond compile-time types. They cannot express hierarchical relationships (e.g., ADR parameters nested under an ADR group), enum constraints, or cross-parameter validation rules. A declarative spec provides a single source of truth that both runtimes and future tooling (optimizer, UI, AI) can consume.

**Advantages:**
- Single source of truth — no parameter duplication between Python and MQL5
- Schema validation catches invalid configs before any runtime starts
- Optimizer reads bounds directly from schema — no hardcoded search spaces
- Future UI/AI can render parameter forms from schema
- Strategy specification is human-readable and version-controllable
- New strategy = new YAML file + new schema extension — no core code changes

**Disadvantages:**
- Two files to maintain per strategy (YAML spec + JSON schema)
- MQL5 has no native YAML/JSON Schema parser — requires custom loader or code generation
- Schema changes require updating both runtimes' config loaders
- Initial setup cost before any strategy can run

**Future impact:**
- V2 strategy plugin registry reads available strategies from `schemas/strategy/` directory
- V3 AI parameter suggestion reads schema bounds to constrain recommendations
- V3.2 UI auto-generates parameter forms from JSON Schema
- Code generation (schema → MQL5 input declarations) may be added to reduce manual mapping

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **EA inputs only** | No validation, no hierarchy, no enum constraints. Parameters duplicated in Python config. No single source of truth. |
| **Python config only** (MQL5 hardcodes defaults) | MQL5 runtime cannot load Python configs. Creates guaranteed drift between runtimes. |
| **Database-driven config** | Requires database infrastructure. Overkill for V1. Config files are simpler, version-controllable, and work offline. Revisit for V3.2 multi-user platform. |
| **Protobuf / FlatBuffers** | Binary serialization. Not human-readable. No ecosystem advantage over YAML for this use case. |

---

### DD-008: Domain Logic in Both Runtimes with Parity Verification

**Status:** Superseded by [ADR-001](../adr/ADR-001-clean-architecture.md) (Single-Brain, Dual-Adapter)

**Context:** DD-001 established dual runtimes. Domain logic (pivot, ADR, liquidity zones) must produce identical results in both.

**Decision:** Implement domain engines independently in Python and MQL5. Maintain a parity-check tool that runs identical inputs through both implementations and diffs the outputs. Parity failures block config promotion to live.

**Reason:** A shared library (C++ DLL) would eliminate duplication but adds platform-specific compilation, MQL5 C-only DLL interface constraints, and Python binding complexity (see DD-005 DLL alternative). For V1, independent implementations with automated parity verification are faster to build and sufficient if the parity tool runs in CI.

**Advantages:**
- Each runtime uses idiomatic code (Python classes, MQL5 structs)
- No cross-language compilation toolchain required
- Parity tests catch drift immediately in CI
- Domain logic is simple enough (arithmetic, comparisons) that duplication is manageable
- Parity tool doubles as a specification compliance test

**Disadvantages:**
- Every domain logic change must be implemented twice
- Floating-point differences between Python (float64) and MQL5 (double) may cause false parity failures
- Parity tool itself must be maintained
- Risk of "fix in one runtime only" bugs if developer forgets to update both

**Future impact:**
- If parity maintenance cost exceeds tolerance (estimated at V2 with 5+ domain engines), migrate to C++ shared core with Python (pybind11) and MQL5 (DLL) bindings
- V3 AI features may only exist in Python — parity scope narrows to signal generation, not feature computation
- Parity tolerance policy (see A-006) may need versioning as engines grow

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **C++ shared library** | Correct but excessive V1 scope. See DD-005. Revisit at V2. |
| **Python-only domain** (MQL5 calls Python via socket/file) | Latency and reliability unacceptable for live tick processing. |
| **Research-only domain** (MQL5 reimplements from spec document) | Manual spec interpretation is error-prone. Automated parity is strictly better. |
| **Code generation** (Python → MQL5 transpiler) | No mature Python-to-MQL5 transpiler exists. Custom build tool is a project in itself. |

---

### DD-009: Schema-Driven Parameter Management

**Status:** Accepted

**Context:** Project philosophy mandates "no magic numbers." Every tunable value must be named, bounded, and optimizable.

**Decision:** All parameters are defined in `schemas/parameters/lpr-v1.schema.json` with:
- `type` (number, integer, enum, boolean)
- `min` / `max` bounds
- `default` value
- `step` (for optimization grid)
- `description` (human-readable)

No tunable value exists in source code. Optimizer, EA inputs, and config loader all read from this schema.

**Reason:** Hardcoded parameters are the primary source of untestable, non-reproducible trading logic in retail EA development. By making the schema the authoritative parameter source, we guarantee that every value is documentable, optimizable, and auditable. This directly supports project goals G-03 and G-05.

**Advantages:**
- Optimizer search space is automatically derived — no manual sync
- Invalid parameters caught at load time, not at runtime
- Parameter changes are config changes, not code changes
- Full parameter snapshot in every DecisionRecord enables exact reproduction
- Future AI reads bounds to constrain suggestions

**Disadvantages:**
- Schema must be updated before any new parameter can be used
- MQL5 config loader must parse JSON Schema (custom implementation needed)
- Schema versioning required when parameters are added/removed across versions
- Slight indirection between "I want to change X" and "edit schema, regenerate, reload"

**Future impact:**
- V2 multi-strategy: schema extends with strategy-specific parameter groups
- V2.1 Bayesian optimization reads schema for bound constraints automatically
- V3 AI: parameter suggestion engine uses schema as action space definition
- Schema migration tool needed at V2 when parameter breaking changes occur

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Hardcoded constants with comments** | Not optimizable. Not auditable. Comments drift from code. Violates project philosophy. |
| **EA inputs without schema** | Flat, untyped, no bounds validation. See DD-007. |
| **Environment variables** | Not suitable for 20+ trading parameters. No type safety. Not version-controllable in experiment registry. |
| **Database parameter store** | Overkill for V1. Adds infrastructure dependency. Config files are sufficient. |

---

### DD-010: Standard Daily Pivot Formula (V1)

**Status:** Accepted

**Context:** The Daily Pivot Point is a core input to H001. Multiple pivot formulas exist (Standard, Fibonacci, Camarilla, Woodie, DeMark).

**Decision:** V1 uses the **Standard Pivot Point** formula:

```
Pivot = (Prior High + Prior Low + Prior Close) / 3
```

Support levels S1–S3 and resistance levels R1–R3 are computed but not used for order placement in V1 (only the central pivot is used for zone anchoring).

**Reason:** The Standard pivot is the most widely recognized and documented pivot formula. Using it for V1 minimizes formula debate and maximizes comparability with external pivot tools and charts. H001 tests whether price reverses at pivot-adjacent liquidity zones — the pivot formula itself is not the hypothesis under test. Standard pivot is the simplest valid starting point.

**Advantages:**
- Universally understood — easy to verify manually on any charting platform
- Simplest formula — minimal computation, minimal parity risk
- S1–S3/R1–R3 computed as extension for future use without V1 complexity
- External validation possible (compare pivot values with TradingView, MT5 built-in)

**Disadvantages:**
- May not be the optimal pivot type for the instrument or session
- Fibonacci and Camarilla pivots produce different levels — H001 results are specific to Standard pivot
- If Standard pivot shows no edge, we cannot conclude "pivots don't work" — only "Standard pivot doesn't work for this setup"

**Future impact:**
- V2.0: `PivotEngine` accepts a `pivot_type` enum parameter (standard, fibonacci, camarilla, woodie)
- Each pivot type becomes a separate experiment variant — not a code change
- H001 may be re-run with alternative pivot types as H001-b, H001-c etc.

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Fibonacci Pivot** | More complex formula. Not the hypothesis under test. Can be added in V2 as enum option. |
| **Camarilla Pivot** | Produces 8 levels instead of 7. Adds complexity without V1 justification. |
| **Custom pivot formula** | Non-standard — cannot be verified against external tools. Violates "no hidden logic" principle. |
| **Test all pivot types in V1** | Scope creep. Multiplies experiment space before core hypothesis is validated. |

---

### DD-011: Adaptive ADR Engine Design

**Status:** Accepted

**Context:** Average Daily Range (ADR) contextualizes whether liquidity zones are meaningful relative to recent volatility. "Adaptive" means the computation method is configurable, not fixed.

**Decision:** Adaptive ADR is computed as:

```
daily_range[i] = High[i] - Low[i]
ADR = SmoothingFunction(daily_range, lookback_days)
```

Where:
- `lookback_days` is a schema parameter (default: 20, range: 5–60)
- `SmoothingFunction` is selectable: SMA, EMA, or Median (default: EMA)
- Optional outlier clamp: exclude daily ranges beyond `N` standard deviations from mean (parameter, default: disabled in V1)

The result is a single ADR value refreshed once per daily session.

**Reason:** A fixed 14-day SMA ADR (common in retail trading) is a magic number that may not suit all instruments or market regimes. By making lookback, smoothing method, and outlier handling configurable parameters, ADR becomes optimizable and its impact on H001 measurable. The "adaptive" label reflects configurability, not a proprietary adaptation algorithm — avoiding hidden logic.

**Advantages:**
- All ADR components are optimizable parameters
- Smoothing method selection allows testing whether EMA (recent-biased) or Median (outlier-resistant) produces better zones
- Outlier clamp is optional — can be enabled in V1.1 without code changes
- Simple enough for parity between Python and MQL5
- ADR value is fully explainable in DecisionRecord

**Disadvantages:**
- Three smoothing methods triple the optimization search space
- Median requires sorting — O(n log n) vs O(n) for SMA/EMA (negligible for n ≤ 60)
- "Adaptive" may imply sophisticated regime detection to external reviewers — documentation must clarify it means "configurable"
- Does not adapt intra-day — refreshed only at session open

**Future impact:**
- V1.1: enable outlier clamp parameter, test impact on H001
- V2.0: true adaptive ADR with regime detection (expanding/contracting) as a separate `RegimeLabel` feature
- V2.2: intra-day ADR adjustment based on partial day range
- V3.0: AI model may replace or augment ADR as volatility estimator

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Fixed 14-day SMA** | Magic number. Not optimizable without code change. Common but unjustified for this framework. |
| **ATR (Average True Range)** | ATR accounts for gaps (uses prior close). More complex. H001 hypothesis references ADR specifically, not ATR. ATR can be added as alternative in V2. |
| **Realized volatility (std of returns)** | Statistically rigorous but less intuitive for zone placement. ADR is price-level based; volatility is return-based. Different units complicate zone math. |
| **Proprietary adaptive algorithm** | Hidden logic. Violates project philosophy. Every adaptation rule must be a named parameter. |

---

### DD-012: Liquidity Zones Derived from Pivot + ADR

**Status:** Accepted

**Context:** H001 requires "Liquidity Zones" where limit orders are placed. The zone geometry must be defined by configurable rules, not arbitrary price levels.

**Decision:** Liquidity zones are derived from pivot and ADR:

```
zone_offset = pivot ± (zone_offset_adr_fraction × ADR)
zone_width  = zone_width_adr_fraction × ADR

Upper zone: [zone_offset_upper - zone_width/2, zone_offset_upper + zone_width/2]
Lower zone: [zone_offset_lower - zone_width/2, zone_offset_lower + zone_width/2]
```

Where:
- `zone_offset_adr_fraction` (default: 0.5) — how far from pivot the zone center sits, in ADR units
- `zone_width_adr_fraction` (default: 0.15) — zone band width, in ADR units
- Buy Limit placed at lower zone center; Sell Limit at upper zone center

Both parameters are schema-defined and optimizable.

**Reason:** Zones must be grounded in measurable, reproducible quantities (pivot and ADR) rather than fixed pip distances. Fixed pip zones fail across instruments (50 pips on EURUSD ≠ 50 pips on USDJPY). ADR-normalized zones scale automatically. The hypothesis is that institutional liquidity clusters near pivot-adjacent levels — ADR provides the ruler for "near."

**Advantages:**
- Instrument-independent zone sizing (scales with volatility)
- Fully parameterized — no fixed pip values
- Zone geometry is explainable in DecisionRecord (pivot, ADR, fractions → zone bounds)
- Symmetric by default — can be made asymmetric in V2 by splitting upper/lower fraction parameters
- Simple arithmetic — easy parity between runtimes

**Disadvantages:**
- ADR-normalized zones may be too wide in high-volatility periods and too narrow in low-volatility periods
- Does not account for structural levels (prior day H/L, round numbers, order book density)
- Symmetric offset assumes equal reversal probability above and below pivot — may not hold
- Zone placement at center ignores intra-zone price optimization

**Future impact:**
- V2.0: asymmetric zone offsets (separate upper/lower fraction parameters)
- V2.1: zone placement at zone edges instead of center (buy at lower edge, sell at upper edge)
- V2.2: incorporate prior day H/L as additional zone anchors
- V3.0: order book data or volume profile may redefine zone placement logic

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Fixed pip distance from pivot** | Not instrument-independent. Magic number in disguise. |
| **Percentage of price** | Does not adapt to volatility regime. 0.5% on EURUSD at 1.08 ≠ 0.5% during Brexit spike. |
| **Support/Resistance from swing points** | Requires swing detection algorithm — adds indicator-like logic excluded from V1 scope. |
| **Volume Profile POC/VAH/VAL** | Requires tick volume data and profile computation. Excluded from V1 (no indicators rule). Valid V2+ extension. |

---

### DD-013: Limit Orders Only in V1

**Status:** Accepted

**Context:** H001 specifies Buy Limit and Sell Limit as entry mechanisms. Order type affects fill modeling, slippage, and strategy behavior.

**Decision:** V1 uses **limit orders only** for entry. No market orders, stop orders, or stop-limit orders in V1.

**Reason:** The H001 hypothesis explicitly tests whether price reverses at pivot-adjacent liquidity zones. Limit orders test this directly — they assume price comes to the level. Market orders would test momentum, not reversal. Stop orders would test breakout, which is the opposite hypothesis. Limit orders also produce more conservative backtest results (may miss fills) which aligns with the "statistics first" philosophy — if edge exists with limit fills, it is stronger evidence.

**Advantages:**
- Directly tests the stated hypothesis (reversal at level)
- Conservative fill assumption — no slippage on entry
- Simpler backtest fill model (price touches limit → fill)
- No spread cost on entry (limit orders filled at specified price)
- Order TTL and expiry logic is straightforward

**Disadvantages:**
- Misses trades where price approaches but does not reach the limit price
- Fill model sensitivity: touch-fill vs penetration-fill produces different results (see A-005)
- Cannot enter on gap through the level
- Limit orders may not fill in fast markets — live results may underperform backtest

**Future impact:**
- V2.0: add Stop Limit and Market order types as configurable entry modes
- V2.1: fill model sensitivity analysis (touch vs penetration vs volume-threshold)
- V3.0: AI may suggest optimal order type per regime

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Market orders** | Tests momentum, not reversal. Contradicts H001 hypothesis. |
| **Stop orders** | Tests breakout. Opposite of reversal hypothesis. |
| **Stop-Limit orders** | Combines complexity of both. No V1 justification. |
| **Hybrid (limit + market fallback)** | Two entry modes complicate V1 analysis. Cannot isolate limit order edge. V2 feature. |

---

### DD-014: No Indicators or Trend Filters in V1

**Status:** Accepted

**Context:** V1 must validate the core H001 hypothesis in isolation. Indicators and trend filters introduce confounding variables.

**Decision:** V1 excludes all technical indicators (RSI, MACD, moving averages, Bollinger Bands, etc.) and all trend filters (directional gates, higher-timeframe bias, etc.).

**Reason:** If V1 includes a trend filter and H001 succeeds, we cannot determine whether the edge comes from the pivot reversal or the trend filter. If V1 includes a trend filter and H001 fails, we cannot determine whether the core hypothesis is wrong or the filter is poorly tuned. Isolation is a scientific requirement, not a feature limitation. The framework architecture supports filters (via `IFilter` interface) — they are deliberately not activated in V1.

**Advantages:**
- Clean experiment — edge or no edge is attributable to pivot + ADR + zones alone
- Minimal parameter space — faster optimization, less overfit risk
- Minimal code — faster V1 delivery
- Clear baseline for V2 filter additions (measure incremental value of each filter)
- Architecture preserves filter insertion point for V2.2

**Disadvantages:**
- Strategy may have lower win rate or expectancy without trend confirmation
- Live drawdown may be larger without trend filter protection
- Stakeholders may perceive V1 as "incomplete" compared to typical EAs
- Cannot test indicator-pivot interaction effects

**Future impact:**
- V2.2: `IFilter` chain inserted between domain and strategy layers
- Each filter addition becomes a separate experiment (H001 + MA filter = H001-a)
- Incremental value of each filter is measurable against V1 baseline
- V3.0: AI regime classifier replaces manual trend filters

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Include MA trend filter in V1** | Confounds H001 results. Adds 3+ parameters (period, timeframe, direction logic). Delays core hypothesis validation. |
| **Include RSI overbought/oversold gate** | Same confounding issue. RSI is an indicator explicitly excluded from V1 scope. |
| **Higher-timeframe bias** | Requires multi-timeframe data loading. Adds complexity. V2 feature. |
| **No filter architecture at all** | Short-sighted. V2 would require strategy rewrite to add filters. `IFilter` interface costs nothing in V1 but preserves extensibility. |

---

## Research & Validation Decisions

### DD-015: Event-Driven Backtest Engine

**Status:** Accepted

**Context:** Backtest engine design determines whether look-ahead bias, fill timing, and order state management are handled correctly.

**Decision:** Backtest engine processes bars in strict chronological order, emitting events (`BarClosed`, `SessionOpen`) to the strategy module. The strategy returns order intents; the order simulator processes fills, expiries, and cancellations against the current and subsequent bars.

**Reason:** Vectorized backtesting (compute signals on entire array, then simulate) is faster but hides look-ahead bias bugs and makes limit order fill timing ambiguous. Event-driven backtesting matches live execution semantics — the strategy sees only past and current data, never future bars. This is the industry standard for systematic strategy validation.

**Advantages:**
- Look-ahead bias is structurally impossible (strategy API does not expose future bars)
- Limit order fill logic matches live behavior (check each bar's range against pending limits)
- Order state (pending, filled, expired, cancelled) managed bar-by-bar
- Same strategy code runs in backtest and live (identical event dispatch)
- Easy to add intra-bar events (tick data) in V2 without architecture change

**Disadvantages:**
- Slower than vectorized backtesting (Python loop over bars vs NumPy array operations)
- More complex to implement correctly (order state machine, session boundaries)
- Performance target (5 years H1 in 60 seconds) requires efficient bar iteration, not vectorization shortcuts

**Future impact:**
- V2.0 tick-level backtesting extends event model with `TickReceived` events
- V2.1 multi-symbol backtesting adds parallel event streams with synchronized timestamps
- V3.2 walk-forward orchestration wraps event-driven engine in rolling windows

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Vectorized backtest** | Look-ahead risk. Limit order fill timing ambiguous. Cannot model order expiry bar-by-bar. |
| **MT5 Strategy Tester only** | Not scriptable for optimization sweeps. Cannot integrate with validation pipeline. Report export is manual. See DD-001. |
| **Bar-by-bar with vectorized signals** | Hybrid — signals computed vectorized, fills simulated event-driven. Look-ahead risk on signal computation if not carefully isolated. |
| **Monte Carlo path simulation** | Simulates price paths, not historical bars. Different methodology — valid for robustness testing (V1.1) but not primary backtest engine. |

---

### DD-016: Gated Promotion Pipeline

**Status:** Accepted

**Context:** Research produces many experiment results. Not all should reach live execution. A formal gate prevents overfit configs from trading real capital.

**Decision:** Configurations progress through statuses: `draft → validated → promoted → retired`. Transition to `promoted` requires passing all validation gates defined in the environment config (min trades, min expectancy, max drawdown, walk-forward efficiency, parameter stability). Live EA loads only `promoted` configs.

**Reason:** Without gates, the best backtest result automatically goes live — this is the single most common cause of live trading failure in quantitative systems. Overfit configs produce impressive backtests and catastrophic live results. A gated pipeline enforces statistical discipline before capital is at risk.

**Advantages:**
- Overfit configs cannot reach live execution
- Promotion is an explicit, auditable decision with gate results
- Research mode allows free exploration without gate enforcement
- Gate thresholds are configurable — can tighten as system matures
- Retired configs are preserved for historical analysis

**Disadvantages:**
- Adds workflow overhead (research → validate → promote → deploy)
- Gate thresholds are themselves parameters that could be overfit (meta-overfitting)
- May reject configs that would have been profitable live
- Requires human approval step (auto-promotion is dangerous)

**Future impact:**
- V2.0: automated promotion suggestion with human confirmation
- V3.0: AI evaluates gate results and recommends promote/reject/iterate
- V3.2: promotion dashboard with gate visualization
- Gate thresholds themselves should be validated in V2 (meta-validation)

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **No gates (best backtest goes live)** | Guaranteed overfit deployment. Unacceptable for a research framework. |
| **Manual-only promotion** | No systematic criteria. Relies on human judgment without structured evidence. |
| **Paper trading gate** | Valid additional step but insufficient alone — paper trading can also overfit. Combine with statistical gates in V2. |
| **Fixed gate thresholds in code** | Magic numbers. Gates must be configurable per environment profile. |

---

### DD-017: Experiment Registry for All Runs

**Status:** Accepted

**Context:** Reproducibility and lineage tracking require persistent storage of every experiment, not just successful ones.

**Decision:** Every backtest, optimization, and validation run is stored in an experiment registry with: experiment ID, hypothesis ID, strategy version, full parameter snapshot, data version, metrics, validation results, git commit hash, runtime, status, and timestamp. Failed experiments are stored alongside successful ones.

**Reason:** Discarding failed experiments loses information about what does not work — equally valuable for research. Without a registry, results exist only in ephemeral log files or memory. Reproducing a past experiment requires manual reconstruction of parameters, data, and code version. The registry makes every experiment a first-class, queryable artifact.

**Advantages:**
- Full reproducibility — any past experiment can be re-run from registry entry
- Failed experiments inform future hypothesis design
- Lineage tracking: H001 → EXP-001 (fail) → EXP-002 (parameter adjust) → EXP-003 (pass)
- Future AI training data corpus (V3.0)
- Audit trail for live configs (which experiment produced this promoted config?)

**Disadvantages:**
- Storage grows over time (mitigated: metrics are small; trade lists can be large)
- Registry schema must evolve with new metrics/features
- Requires registry query tooling for useful analysis
- Duplicate experiments (same params, same data) should be detected but not blocked

**Future impact:**
- V2.0: registry query API for cross-experiment analysis
- V3.0: registry feeds AI training pipeline
- V3.2: registry is the backend for web dashboard
- V4.0: automated research loops read registry to decide next experiment

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **File-based results only** | No structured query. No lineage. Manual comparison between runs. |
| **Database (PostgreSQL/SQLite)** | Valid for V2+. Excessive infrastructure for V1. JSON/file-based registry is sufficient initially. Migration path exists. |
| **Git-only tracking** | Git tracks code, not experiment parameters/metrics. Commits ≠ experiments. |
| **Store only successful experiments** | Loses failure information. Survivorship bias in research history. |

---

### DD-018: Grid Search as Primary Optimizer (V1)

**Status:** Accepted

**Context:** V1 requires parameter optimization. Multiple optimization algorithms exist with different trade-offs.

**Decision:** V1 primary optimizer is **grid search** — exhaustive evaluation of all parameter combinations within schema-defined bounds and steps. Random search is a secondary option.

**Reason:** Grid search is deterministic, exhaustive within the defined grid, and requires no tuning of its own hyperparameters (unlike Bayesian optimization which requires acquisition function selection, surrogate model choice, and exploration/exploitation balance). For V1's small parameter space (~7 parameters), grid search is computationally feasible and produces complete sensitivity data (every grid point has metrics).

**Advantages:**
- Deterministic and reproducible
- Produces complete parameter sensitivity map (heatmap)
- No optimizer hyperparameters to tune (no meta-optimization problem)
- Simple to implement and verify
- Every grid point becomes an experiment in the registry

**Disadvantages:**
- Curse of dimensionality — impractical beyond ~8 parameters or fine step sizes
- Wastes compute on clearly poor parameter regions
- Cannot intelligently focus search on promising areas
- Total runs = product of all parameter steps (can explode)

**Future impact:**
- V1.1: add random search for exploratory sweeps
- V2.1: Bayesian optimization (Optuna/TPE) for larger parameter spaces
- V2.1: multi-objective optimization (Pareto front for expectancy vs drawdown)
- Grid search remains available as baseline and validation for advanced optimizers

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Bayesian optimization (Optuna)** | Requires surrogate model tuning. Non-deterministic. Overkill for V1's 7-parameter space. Adopt in V2.1. |
| **Genetic algorithm** | Non-deterministic. Requires population size, mutation rate tuning. Harder to reproduce. |
| **Manual parameter selection** | Not systematic. Not reproducible. Violates optimization-first philosophy. |
| **MT5 built-in optimizer** | Genetic algorithm only. Not scriptable. Cannot integrate with validation pipeline. No experiment registry. |

---

### DD-019: Walk-Forward as Mandatory Promotion Gate

**Status:** Accepted

**Context:** In-sample optimization inevitably overfits. Out-of-sample validation is required before promotion.

**Decision:** Walk-forward analysis (WFA) is mandatory before config promotion. Default WFA configuration: rolling windows with 70% in-sample (IS) for optimization and 30% out-of-sample (OOS) for validation, stepped forward by one window period. Minimum walk-forward efficiency (OOS profit / IS profit) = 0.5.

**Reason:** A config that performs well in-sample but fails out-of-sample is the definition of an overfit strategy. WFA is the industry standard method for detecting this. Making it a promotion gate (not optional) enforces the discipline automatically.

**Advantages:**
- Primary defense against overfit configs reaching live
- Walk-forward efficiency is a single metric summarizing OOS robustness
- Rolling windows test parameter stability across different market periods
- WFA results stored in experiment registry for audit

**Disadvantages:**
- Reduces usable data (OOS portions not used for optimization)
- WFA configuration itself has parameters (window size, step) that could be overfit
- May reject configs that are profitable but have OOS/IS ratio below threshold
- Computationally expensive (full optimization per window)

**Future impact:**
- V2.0: combinatorial purged cross-validation (CPCV) as advanced alternative
- V2.1: adaptive window sizing based on data length
- V3.0: AI may detect optimal window configuration per instrument

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Single train/test split** | One OOS period may not represent diverse market conditions. WFA is strictly more robust. |
| **K-fold cross-validation** | Standard k-fold violates temporal ordering (future data leaks into training). Purged k-fold is valid but more complex. WFA is simpler and sufficient for V1. |
| **No OOS validation** | Guaranteed overfit deployment. Unacceptable. |
| **Monte Carlo only** | Tests sequence luck, not parameter overfit. Complementary to WFA, not a replacement. |

---

### DD-020: Expectancy as Primary Optimization Objective

**Status:** Accepted

**Context:** Optimization requires a single primary objective function to rank parameter sets.

**Decision:** Primary optimization objective is **expectancy** (average R-multiple per trade). Secondary constraints (not objectives): minimum trade count ≥ 100, maximum drawdown ≤ 25%.

**Reason:** Expectancy measures the average edge per trade independent of trade frequency or account size. A strategy with high win rate but poor risk/reward may have negative expectancy. Profit factor and total return are confounded by trade count and position sizing. Expectancy is the most direct measure of "does this parameter set produce edge per trade."

**Advantages:**
- Directly measures edge per trade
- Independent of position sizing and trade frequency
- Well-understood in quantitative trading literature
- Single number for ranking parameter sets
- Secondary constraints prevent selecting high-expectancy configs with insufficient sample size or excessive drawdown

**Disadvantages:**
- Ignores trade frequency (high expectancy but 5 trades/year may not be useful)
- Ignores drawdown path (two configs with same expectancy may have very different DD profiles)
- R-multiple calculation requires defined stop loss (see A-004)
- Single objective may miss Pareto-optimal configs that balance multiple goals

**Future impact:**
- V2.1: multi-objective optimization (Pareto front: expectancy vs drawdown vs frequency)
- V3.0: AI may recommend objective function based on instrument and regime
- Expectancy remains the primary metric even with multi-objective — it is the baseline

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Total return** | Confounded by trade count and position sizing. A config with 1000 trades and 1% return beats 10 trades with 5% return. |
| **Profit factor** | Asymmetric (ignores magnitude of losses beyond gross loss total). Can be gamed by few large winners. |
| **Sharpe ratio** | Requires return time series. Confounded by trade frequency. Better as reporting metric than optimization objective. |
| **Calmar ratio** | Good for risk-adjusted ranking but requires annualized return (needs sufficient data length). Secondary metric, not primary. |

---

## Infrastructure Decisions

### DD-021: Parquet as Research Data Storage Format

**Status:** Accepted

**Context:** Research runtime needs efficient storage and retrieval of OHLCV bar data.

**Decision:** Normalized bar data is stored in **Apache Parquet** format with dataset manifests tracking version, source, and content hash.

**Reason:** Parquet provides columnar storage with compression (5–10× smaller than CSV), schema enforcement, and fast column-selective reads (load only OHLC, not volume). It is the standard format in Python data pipelines (Pandas, Polars, DuckDB all read Parquet natively). CSV is human-readable but slow and unschemaed. Database storage is overkill for V1.

**Advantages:**
- Compressed storage — years of H1 data in megabytes, not gigabytes
- Schema enforcement — column types validated on write
- Fast partial reads — load only required columns and date ranges
- Universal Python library support
- Dataset manifests enable reproducible data versioning

**Disadvantages:**
- Not human-readable without tooling (Parquet viewer required)
- Not natively supported in MQL5 (MQL5 uses its own history or CSV import)
- Binary format — git cannot diff Parquet files (manifests track changes instead)
- Requires PyArrow or fastparquet dependency

**Future impact:**
- V2.0 tick data in Parquet with identical manifest system
- V2.1 DuckDB for SQL queries over Parquet files without loading into memory
- MQL5 continues to use MT5 native history for live; Parquet is research-only

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **CSV files** | No compression. No schema. Slow to parse. Error-prone (delimiter issues, encoding). |
| **SQLite database** | Valid but adds query layer complexity. Parquet + DuckDB achieves same with simpler files. Revisit if relational queries become critical. |
| **HDF5** | Less ecosystem support than Parquet in modern Python data stack. |
| **MT5 native history only** | Not portable outside MT5. Cannot run research without terminal. No manifest versioning. |

---

### DD-022: Hierarchical Configuration with Override Rules

**Status:** Accepted

**Context:** Multiple environments (research, backtest, live) and symbols require different parameter values without duplicating entire configs.

**Decision:** Configuration follows a strict override hierarchy (later overrides earlier):

1. Parameter schema defaults
2. Environment profile (`research.default.yaml`, `backtest.default.yaml`, `live.default.yaml`)
3. Symbol profile (`EURUSD.yaml`)
4. Experiment / deployment manifest
5. Runtime overrides (live: approved manifest only)

**Reason:** Without hierarchy, each environment-symbol combination requires a complete config file. Changes to shared parameters must be replicated across all files. Hierarchy allows setting shared defaults once and overriding only what differs — reducing duplication and drift.

**Advantages:**
- Single schema defines all defaults
- Environment differences isolated to profile files
- Symbol-specific overrides (spread, session) without touching strategy params
- Experiment manifests capture exact promoted config
- Override chain is auditable (which layer set each parameter value)

**Disadvantages:**
- Override resolution must be deterministic and logged
- Deep hierarchy can make it unclear which layer set a value (requires config dump on startup)
- Accidental override at wrong layer can cause unexpected behavior
- MQL5 config loader must implement same hierarchy

**Future impact:**
- V2.0 multi-symbol: symbol profile layer becomes critical
- V3.2 UI: visual config editor showing override chain
- V4.0: config versioning and rollback

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Flat config per environment** | Duplication. Drift between environments. Every shared change requires updating all files. |
| **Environment variables** | Not suitable for 20+ structured parameters. No hierarchy. Not version-controllable. |
| **Database config store** | Overkill for V1. No file-based version control. |
| **Single config file** | No environment differentiation. Research and live would use same friction model. |

---

### DD-023: Structured JSON Logging and DecisionRecords

**Status:** Accepted

**Context:** Logs must be machine-parseable for analysis, parity debugging, and future AI training.

**Decision:** All log output uses structured JSON format with fixed fields (timestamp, level, module, event, experiment_id, context). DecisionRecords are a specialized log event type containing the full audit payload (pivot, ADR, zones, signal, parameters, rule trace).

**Reason:** Unstructured text logs (e.g., `Print("Pivot: ", pivot)`) are human-readable but not machine-parseable. Research requires aggregating thousands of decision records for statistical analysis. Future AI requires structured feature vectors. JSON is universal, schema-validatable, and supported in both Python and MQL5 (via JSON serialization libraries).

**Advantages:**
- Machine-parseable — enables automated analysis pipelines
- DecisionRecords are first-class audit artifacts, not debug output
- Same format across both runtimes
- Schema-validatable (decision-record.schema.json)
- Future AI training data format established from V1

**Disadvantages:**
- More verbose than plain text logs
- MQL5 JSON serialization is manual (no native JSON library in older builds)
- Log file size larger than plain text (mitigated by log rotation)
- Human readability requires JSON viewer or pretty-print

**Future impact:**
- V2.0: log aggregation pipeline (parse JSON logs → analysis database)
- V3.0: DecisionRecords feed AI feature engineering pipeline
- V3.2: real-time log streaming to dashboard

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Plain text logs** | Not machine-parseable. Cannot aggregate for analysis. |
| **CSV logs** | Flat structure cannot represent nested context (zones array, rule trace). |
| **Binary protobuf logs** | Not human-readable. No advantage over JSON for this scale. |
| **MT5 Print() only** | Not structured. Not exportable. Lost when terminal closes. |

---

### DD-024: Result Object Error Handling Pattern

**Status:** Accepted

**Context:** Error handling must be consistent across runtimes and must never fail silently.

**Decision:** All domain and service functions return a `Result<T, Error>` object:

```
Result {
    success: bool
    value: T | null
    error: { code: string, message: string, context: object } | null
}
```

Exceptions are caught at application boundaries only. Error codes follow a registry (CFG-, DAT-, DOM-, STR-, RSK-, EXE-, SYS-).

**Reason:** MQL5 has no exception mechanism for broker calls. Python exceptions across module boundaries make error propagation inconsistent. A Result type makes every failure explicit, loggable, and auditable. Callers must check `success` before using `value` — the compiler/linter can enforce this.

**Advantages:**
- Consistent error handling across Python and MQL5
- Every error has a code, message, and context — no silent failures
- Error codes enable automated monitoring and alerting (V3.2)
- Callers explicitly handle failure paths
- Domain functions never throw — backtest can continue after non-fatal errors

**Disadvantages:**
- More verbose than exception-based flow (every call site checks success)
- Result type must be implemented in both runtimes
- Developers may skip success check (linting rule required)
- Error code registry must be maintained

**Future impact:**
- V2.0: error code registry becomes automated monitoring input
- V3.2: dashboard shows error rates by code and module
- Result type enables railway-oriented programming for complex pipelines

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Exceptions everywhere** | MQL5 doesn't support exceptions. Python exceptions across boundaries are inconsistent. |
| **Return null on failure** | Ambiguous — null may be valid result. No error context. |
| **Return bool + output parameter** | MQL5 pattern but no error context. Caller doesn't know why it failed. |
| **Error codes only (no Result type)** | Separate error code variable is easy to forget to check. Result bundles value + error atomically. |

---

### DD-025: Centralized Risk Engine (Not Embedded in Strategy)

**Status:** Accepted

**Context:** Risk management (position sizing, drawdown limits, order caps) must be enforced consistently regardless of which strategy is active.

**Decision:** All order intents pass through a centralized `RiskEngine` before reaching the `OrderManager`. The strategy module has no knowledge of account equity, drawdown, or position limits. Risk parameters are configurable via the parameter schema.

**Reason:** When risk logic is embedded in strategy code, each strategy implements its own risk rules — leading to inconsistent enforcement, duplicated logic, and strategies that bypass risk checks. A centralized risk engine guarantees that no order reaches the broker without passing risk validation, regardless of strategy behavior.

**Advantages:**
- Risk rules enforced uniformly across all strategies
- Strategy modules are simpler — they generate intents, not sized orders
- Risk parameters changed without touching strategy code
- Risk rejections logged with reason — auditable
- V2 multi-strategy: shared risk engine prevents aggregate exposure breaches

**Disadvantages:**
- Additional latency between signal and order (one function call — negligible)
- Strategy cannot override risk for "high conviction" trades (by design)
- Risk engine must be configured correctly — incorrect limits block all trading silently

**Future impact:**
- V2.0 multi-strategy: portfolio-level risk (aggregate exposure, correlation)
- V3.1: dynamic risk adjustment based on regime or AI confidence score
- V3.2: risk dashboard with real-time limit monitoring

**Alternative approaches:**

| Alternative | Why rejected |
|-------------|--------------|
| **Risk in strategy module** | Duplicated per strategy. Inconsistent enforcement. Strategy can bypass checks. |
| **Risk in OrderManager** | Conflates order lifecycle with risk decisions. OrderManager should execute, not judge. |
| **Broker-side risk only** | Insufficient — broker checks margin, not strategy drawdown limits or order caps. |
| **No risk engine in V1** | Dangerous even in demo. Risk habits must be established from V1. Parameters can be relaxed in research mode. |

---

## Documented Assumptions

Every assumption below is explicit, justified, and includes validation criteria. Assumptions are revisited when validation fails or context changes.

---

### A-001: FX Daily Session Boundary at 00:00 Broker Server Time

**Assumption:** A new daily session begins at 00:00 broker server time. Prior day H/L/C for pivot computation uses bars from the completed session.

**Why this assumption:** MT5 daily bars align to broker server midnight. Using broker server time ensures pivot computation matches MT5 chart daily bars exactly, which is critical for parity and manual verification. Alternative session boundaries (17:00 NY, 08:00 UTC) would produce different daily bars than MT5 displays.

**Validation criteria:** Compare computed pivot values against MT5 daily bar H/L/C for 30 consecutive days on target symbol. Must match exactly.

**Impact if wrong:** Pivot values diverge from chart-visible levels. Manual verification fails. Traders lose confidence in system.

**Revision trigger:** If target broker uses non-standard daily bar alignment, or if H001 results suggest session boundary affects edge.

---

### A-002: Primary Research Symbol is EURUSD

**Assumption:** V1 research, optimization, and validation use EURUSD as the primary (and initially only) symbol.

**Why this assumption:** EURUSD is the most liquid FX pair with the tightest spreads, most available historical data, and widest external research for comparison. Starting with one symbol isolates H001 validation from cross-symbol variability.

**Validation criteria:** Sufficient tick/bar history available (minimum 5 years H1 data). Spread profile documented in symbol config.

**Impact if wrong:** Results may not generalize. V1.2 multi-symbol testing required before broader deployment.

**Revision trigger:** V1.2 multi-symbol phase, or if EURUSD data quality is insufficient.

---

### A-003: Primary Bar Timeframe is H1 for Signal Evaluation

**Assumption:** Strategy evaluates signals on H1 bar close events. Daily context (pivot, ADR, zones) is computed once per session. Limit orders are managed on H1 bar events.

**Why this assumption:** H1 provides sufficient granularity for daily pivot reversal (not intra-day scalping) while keeping backtest bar count manageable (~87,600 bars for 10 years). Daily bars are too coarse for limit order fill simulation. M5/M15 would 12–48× bar count without proportional benefit for a daily-level hypothesis.

**Validation criteria:** Backtest completes within performance target (5 years in 60 seconds). Limit order fill rate is reasonable (> 30% of placed orders fill).

**Impact if wrong:** Signal timing may miss optimal entry/exit points. Fill rate may be too low (orders expire) or too high (look-ahead risk).

**Revision trigger:** V1.1 sensitivity analysis on M30/H4 timeframes. If H1 fill rate is below 20%, evaluate M30.

---

### A-004: Stop Loss and Take Profit Defined as ADR Fractions

**Assumption:** V1 exit policy uses ADR-normalized stop loss and take profit:

```
stop_loss_distance  = stop_loss_adr_fraction × ADR
take_profit_distance = take_profit_adr_fraction × ADR
```

Defaults: SL = 0.5 × ADR, TP = 1.0 × ADR (optimizable).

**Why this assumption:** ADR-normalized exits scale with volatility (consistent with zone sizing philosophy). Fixed pip exits are magic numbers. R-multiple calculation (needed for expectancy) requires defined SL distance. These defaults provide a 2:1 reward-to-risk ratio as starting point — common in reversal strategies but not assumed optimal.

**Validation criteria:** Optimization must include SL and TP fractions in search space. If optimized values cluster at search space boundaries, expand bounds.

**Impact if wrong:** Expectancy metric is meaningless without defined R-multiple. Exit policy dominates results more than entry hypothesis.

**Revision trigger:** If optimization pushes SL/TP to boundary values, or if exit dominates entry in sensitivity analysis.

---

### A-005: Limit Order Fill Model — Touch = Fill

**Assumption:** In backtesting, a limit order fills when the bar's price range touches or penetrates the limit price (bid/ask side adjusted for spread).

**Why this assumption:** Touch-fill is the optimistic fill model (assumes fill at exact limit price). It is the industry default for limit order backtesting when tick data is unavailable. Conservative alternatives (penetration required, volume threshold) can be tested in V1.1 sensitivity analysis.

**Validation criteria:** V1.1 sensitivity analysis comparing touch-fill vs penetration-fill. If live demo fill rate is significantly below backtest fill rate, switch to penetration model.

**Impact if wrong:** Backtest overestimates fill rate and strategy performance. Live results underperform backtest.

**Revision trigger:** Live demo fill rate < 70% of backtest fill rate. V1.1 fill model sensitivity analysis.

---

### A-006: Floating-Point Parity Tolerance of 1e-8

**Assumption:** Research (Python float64) and MQL5 (double) runtime outputs are considered matching if absolute difference ≤ 1e-8 for price values and ≤ 1e-10 for ratio values.

**Why this assumption:** Python and MQL5 both use IEEE 754 double-precision arithmetic. Differences arise from operation ordering, not precision. 1e-8 is approximately 0.001 pips on EURUSD — far below any trading-relevant threshold. Tighter tolerance (1e-15) causes false failures from benign floating-point artifacts.

**Validation criteria:** Parity-check tool passes on 1000 synthetic test cases covering edge cases (very small ADR, very large prices, EMA convergence).

**Impact if wrong:** False parity failures block promotion unnecessarily, or missed drift allows research/live divergence.

**Revision trigger:** If parity failures occur on values where difference is trading-relevant (> 0.1 pips).

---

### A-007: Spread Modeled as Fixed Configurable Value in Backtest

**Assumption:** V1 backtest uses a fixed spread value per symbol (from symbol config, e.g., EURUSD = 1.0 pip) rather than historical variable spread data.

**Why this assumption:** Historical tick-level spread data is often unavailable or unreliable for retail brokers. Fixed spread is conservative (real spread varies, sometimes wider). Variable spread requires tick data infrastructure excluded from V1 scope.

**Validation criteria:** Document assumed spread vs typical live spread for target broker. If assumed spread is significantly below live average, backtest is optimistic.

**Impact if wrong:** Backtest profitability overestimated. Live results underperform.

**Revision trigger:** V2.0 tick data availability. If live demo shows consistent spread wider than assumed, update symbol config.

---

### A-008: Single Position per Direction at a Time

**Assumption:** V1 allows maximum one open buy position and one open sell position simultaneously. Maximum two pending limit orders (one buy, one sell).

**Why this assumption:** H001 tests whether pivot-adjacent zones produce reversal edge — not pyramiding or scaling strategies. Single position simplifies backtest fill logic, risk calculation, and performance attribution. Multiple positions require position netting logic and complicate expectancy calculation.

**Validation criteria:** Sufficient trade count (≥ 100) achieved with single-position constraint over 5-year backtest.

**Impact if wrong:** If trade count is insufficient, relax to allow re-entry after exit within same session (V1.1).

**Revision trigger:** Trade count below 100 over 5 years. V2.0 scaling/pyramiding as separate hypothesis.

---

### A-009: No Overnight / Weekend Position Holding (Optional, Default Off)

**Assumption:** V1 default configuration closes all open positions at session end (configurable via `close_at_session_end` parameter, default: false for V1 to avoid premature exit bias). Positions may be held overnight unless explicitly configured otherwise.

**Why this assumption:** Closing at session end avoids gap risk but may cut profitable trades short. For a daily pivot strategy, holding through the session where the reversal occurs is logical. Gap risk is managed by stop loss. Making this a parameter (not hardcoded) allows testing both behaviors.

**Validation criteria:** Compare metrics with `close_at_session_end = true` vs `false` in V1 sensitivity analysis.

**Impact if wrong:** Gap events may cause SL slippage beyond expected ADR fraction.

**Revision trigger:** If overnight gap losses exceed 20% of total losses, test session-end close.

---

### A-010: Minimum 5 Years of Historical Data Required

**Assumption:** H001 validation requires minimum 5 years of H1 bar data (~43,800 bars) to ensure statistical significance and cover diverse market regimes.

**Why this assumption:** Fewer than 5 years may not include sufficient volatility regimes (low-vol 2017–2019, high-vol 2020, rate-hike 2022–2023). With target of ≥ 100 trades, 5 years at ~1 trade/week provides ~260 trades — adequate sample. Shorter periods risk regime-specific overfit.

**Validation criteria:** Actual trade count ≥ 100 over full data range. If < 100, extend data range or relax entry conditions (within schema bounds).

**Impact if wrong:** Results may be regime-specific and not robust.

**Revision trigger:** If 5 years produces < 100 trades, extend to 10 years or adjust zone parameters.

---

## Appendix: Decision Index

| ID | Decision | Status | Section |
|----|----------|--------|---------|
| DD-001 | Dual-Runtime Architecture | Accepted | Architectural |
| DD-002 | Python as Research Runtime | Accepted | Architectural |
| DD-003 | MQL5 as Execution Runtime | Accepted | Architectural |
| DD-004 | Layered Architecture | Accepted | Architectural |
| DD-005 | Thin EA Orchestrator | Accepted | Architectural |
| DD-006 | Monorepo Structure | Accepted | Architectural |
| DD-007 | Declarative Strategy Spec | Accepted | Strategy & Domain |
| DD-008 | Domain Logic with Parity | Accepted | Strategy & Domain |
| DD-009 | Schema-Driven Parameters | Accepted | Strategy & Domain |
| DD-010 | Standard Daily Pivot (V1) | Accepted | Strategy & Domain |
| DD-011 | Adaptive ADR Engine | Accepted | Strategy & Domain |
| DD-012 | Liquidity Zones from Pivot + ADR | Accepted | Strategy & Domain |
| DD-013 | Limit Orders Only (V1) | Accepted | Strategy & Domain |
| DD-014 | No Indicators/Filters (V1) | Accepted | Strategy & Domain |
| DD-015 | Event-Driven Backtest | Accepted | Research & Validation |
| DD-016 | Gated Promotion Pipeline | Accepted | Research & Validation |
| DD-017 | Experiment Registry | Accepted | Research & Validation |
| DD-018 | Grid Search Optimizer (V1) | Accepted | Research & Validation |
| DD-019 | Walk-Forward Mandatory | Accepted | Research & Validation |
| DD-020 | Expectancy as Primary Objective | Accepted | Research & Validation |
| DD-021 | Parquet Data Storage | Accepted | Infrastructure |
| DD-022 | Hierarchical Configuration | Accepted | Infrastructure |
| DD-023 | Structured JSON Logging | Accepted | Infrastructure |
| DD-024 | Result Object Error Handling | Accepted | Infrastructure |
| DD-025 | Centralized Risk Engine | Accepted | Infrastructure |
| A-001 | Session Boundary 00:00 Broker | Assumed | Assumptions |
| A-002 | Primary Symbol EURUSD | Assumed | Assumptions |
| A-003 | H1 Timeframe | Assumed | Assumptions |
| A-004 | ADR-Fraction Exits | Assumed | Assumptions |
| A-005 | Touch = Fill | Assumed | Assumptions |
| A-006 | Parity Tolerance 1e-8 | Assumed | Assumptions |
| A-007 | Fixed Spread in Backtest | Assumed | Assumptions |
| A-008 | Single Position per Direction | Assumed | Assumptions |
| A-009 | Session-End Close (Default Off) | Assumed | Assumptions |
| A-010 | Minimum 5 Years Data | Assumed | Assumptions |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial design decisions record |

---

*End of Design Decisions Record*
