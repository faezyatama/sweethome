# Software Requirements Specification (SRS)

## Liquidity Pivot Reversal Framework (LPR Framework)

| Field | Value |
|-------|-------|
| **Document ID** | LPR-SRS-001 |
| **Version** | 3.0.0 |
| **Status** | Draft |
| **Date** | 2026-07-26 |
| **Author** | LPR Architecture Team |

---

## Table of Contents

1. [Vision](#01-vision) — [01.1 Mission](#011-mission) · [01.2 Vision](#012-vision)
2. [Scope](#02-scope) — [02.1 Goals](#021-primary-goals) · [02.3 Out of Scope](#023-out-of-scope-v1)
3. [Trading Theory](#03-trading-theory) — [03.1 Principles](#031-core-principles-binding) · [03.2 Priority](#032-engineering-priority-order-binding)
4. [Terminology](#04-terminology)
5. [Use Cases](#05-use-cases)
6. [Functional Requirements](#06-functional-requirements)
7. [Non-Functional Requirements](#07-non-functional-requirements)
8. [Constraints](#08-constraints) — [08.3 Coding](#083-coding-standards) · [08.4 Errors](#084-error-handling-strategy) · [08.5 Logging](#085-logging-strategy)
9. [Architecture](#09-architecture)
10. [Domain Model](#10-domain-model)
11. [Event Flow](#11-event-flow)
12. [Module Design](#12-module-design)
13. [Data Model](#13-data-model)
14. [Research Mode](#14-research-mode)
15. [Statistics Engine](#15-statistics-engine)
16. [Optimization Engine](#16-optimization-engine)
17. [Validation Pipeline](#17-validation-pipeline)
18. [Acceptance Criteria](#18-acceptance-criteria) — [18.3 Completion Checklist](#183-milestone-completion-checklist)
19. [Milestones](#19-milestones) — [19.2 Overview](#192-milestone-overview)
20. [Future Extensions](#20-future-extensions)

Appendices: [A Glossary](#appendix-a-glossary) · [B Referenced Documents](#appendix-b-referenced-documents) · [C History](#appendix-c-document-history)

Note: Policies §08 · Acceptance §18 · Roadmap §19.

**Anchor convention:** `## NN. Title` → `#nn-title` · `### NN.M Sub` → `#nnm-slug` · `### NN.M.P` → `#nnmp-slug` (dots omitted in slug).

---

## 01. Vision

The **Liquidity Pivot Reversal Framework (LPR Framework)** exists to **develop a statistically validated quantitative trading framework** — not to maximize short-term profit. See [Mission](MISSION.md).

It is a professional quantitative trading research platform designed to develop, validate, optimize, and deploy systematic trading strategies based on statistical evidence rather than discretionary opinion.

The framework treats the Expert Advisor (EA) as one execution component within a broader ecosystem that includes data management, backtesting, optimization, statistical validation, experiment tracking, and future AI integration. Version 1 (V1) implements and validates a single hypothesis: **Daily Pivot Reversal** using Daily Pivot Point, Adaptive Average Daily Range (ADR), Liquidity Zones, and limit order placement (Buy Limit / Sell Limit).

This SRS defines the complete functional and non-functional requirements, architectural constraints, module boundaries, data and event flows, and operational strategies required to implement the LPR Framework. No implementation code is included in this document.

**Primary stakeholders:** quantitative researchers, system architects, MQL5 developers, and future ML engineers.

**Success criterion for V1:** a reproducible, statistically auditable validation (or falsification) of the Daily Pivot Reversal hypothesis with full decision traceability from parameter set to trade outcome.

**Engineering priority:** Correctness → Reproducibility → Testability → Maintainability → Performance → Profitability. Profit never overrides correctness (see §03.2).

---



### 01.1 Mission
> **Develop a statistically validated quantitative trading framework.**

**The objective is NOT to maximize short-term profit.**

**The objective is to build a trading engine whose decisions are explainable, reproducible, measurable, and continuously improvable through research.**

| Property | Requirement |
|----------|-------------|
| **Explainable** | Every signal emits a structured decision record with full rule trace |
| **Reproducible** | Identical inputs (data, config, seed, commit) produce identical outputs |
| **Measurable** | Every hypothesis defines pass/fail criteria and falsification conditions |
| **Continuously improvable** | Experiment lineage enables iteration without architectural rewrite |

Full mission statement: [`docs/MISSION.md`](MISSION.md)

### 01.2 Vision
Create a long-term research platform where every trading hypothesis can be:

- **Formulated** as a measurable, documented claim
- **Tested** against historical and live market data
- **Optimized** within bounded, schema-defined parameter spaces
- **Validated** through rigorous statistical gates before promotion
- **Deployed** to live execution with parity to research results
- **Improved** iteratively with full experiment lineage

The LPR Framework will evolve from a single-strategy validation system (V1) into a multi-strategy, multi-asset, AI-augmented quantitative research platform — without architectural rewrites.

**Guiding vision statement:**

> *Every trading decision must be explainable. Every trading rule must be measurable. Every parameter must be optimizable.*

---


## 02. Scope

### 02.1 Primary Goals
| ID | Goal | Success Measure |
|----|------|-----------------|
| G-01 | Validate the Daily Pivot Reversal hypothesis (H001) | Completed experiment with full metrics and validation report |
| G-02 | Establish a reproducible research pipeline | Identical inputs produce identical outputs across runs |
| G-03 | Eliminate magic numbers and hidden logic | 100% of tunable values declared in parameter schema |
| G-04 | Achieve research–execution parity | Decision records match within defined tolerance |
| G-05 | Enable systematic optimization | Parameter sweeps and walk-forward analysis operational |

### 02.2 Secondary Goals
| ID | Goal | Success Measure |
|----|------|-----------------|
| G-06 | Build experiment registry for lineage tracking | Every run stored with config, data version, and metrics |
| G-07 | Design for future AI integration | Structured decision records and feature vectors exportable — **not** partial AI modules (see SCOPE-DISCIPLINE.md SD-06) |
| G-08 | Maintain modular strategy architecture | New strategy added without modifying core engines |
| G-09 | Support multi-environment workflows | Research, backtest, and live profiles operational |

### 02.3 Out of Scope (V1)
- Technical indicators (RSI, MACD, moving averages, etc.)
- AI / machine learning models
- Trend filters
- Multi-symbol portfolio management
- Web dashboard or REST API
- Tick-level microstructure modeling

---


## 03. Trading Theory

### 03.1 Core Principles (Binding)
These ten principles govern every design choice, milestone deliverable, and merge decision:

| ID | Principle |
|----|-----------|
| **CP-01** | Research before implementation. |
| **CP-02** | Every hypothesis must be testable. |
| **CP-03** | Every parameter must be configurable. |
| **CP-04** | Every feature must have measurable value. |
| **CP-05** | Domain logic must remain platform independent. |
| **CP-06** | No magic numbers. |
| **CP-07** | No hidden assumptions. |
| **CP-08** | Backtests must be reproducible. |
| **CP-09** | Architecture must evolve without rewrites. |
| **CP-10** | Simplicity is preferred over complexity. |

Full definitions, enforcement rules, and violation examples: [`docs/architecture/CORE-PRINCIPLES.md`](architecture/CORE-PRINCIPLES.md)

**Supporting research doctrine** (derived from CP-01–CP-10):

| Doctrine | Description |
|----------|-------------|
| **Data First** | All decisions derive from normalized, versioned market data |
| **Statistics First** | No strategy promotion without passing defined statistical gates |
| **Research First** | Backtesting and validation precede live deployment |
| **Optimization First** | Every threshold is a named, bounded, optimizable parameter |
| **Explainability** | Every signal emits a structured decision record with rule trace |
| **Falsifiability** | Hypotheses must define conditions under which they are rejected |

### 03.2 Engineering Priority Order (Binding)
> **The project is NOT allowed to optimize for profit before it optimizes for correctness.**

All work MUST respect this strict priority order:

| Rank | Priority |
|------|----------|
| 1 | **Correctness** |
| 2 | **Reproducibility** |
| 3 | **Testability** |
| 4 | **Maintainability** |
| 5 | **Performance** |
| 6 | **Profitability** |

When priorities conflict, the **higher rank wins**. Profitability metrics never override failed correctness, reproducibility, or validation gates.

Full policy: [`docs/architecture/ENGINEERING-PRIORITY.md`](architecture/ENGINEERING-PRIORITY.md) — rules EPO-01 through EPO-07.

### 03.3 V1 Hypothesis (H001)
**Claim:** Price exhibits reversal behavior at liquidity zones adjacent to the daily pivot point, where zone validity is contextualized by Adaptive ADR.

**V1 instruments:** limit orders only (Buy Limit below pivot zone, Sell Limit above pivot zone).

**V1 exclusions:** no indicators, no trend gates, no AI scoring.

### 03.4 Risk Philosophy

- Risk decisions are centralized in a dedicated Risk Engine, not embedded in strategy logic
- Position sizing, drawdown limits, and order caps are configurable parameters
- Live deployment requires a promoted configuration that passed validation gates
- **All foreseeable project risks are recorded from day one** in the [Risk Register](RISK-REGISTER.md) — each with impact and mitigation

| Concern | Example risks (see register) |
|---------|------------------------------|
| Market friction | Spread widens → spread filter (RR-001) |
| Zone geometry | Pivot too close/far → min/max ADR distance (RR-002, RR-003) |
| Research validity | Overfitting → walk-forward + OOS (RR-004) |
| Data quality | Broker data differs → multi-source test (RR-005) |

Full register: [`docs/RISK-REGISTER.md`](RISK-REGISTER.md)

### 03.6 Evidence-First Roadmap (Binding)

> **Observe before you trade. Measure before you optimize. Answer Research Questions before you write a Strategy.**

| Phase | Milestone | Purpose |
|-------|-----------|---------|
| Bootstrap | M0–M1 | Scaffold + Foundation Engine (pivot, ADR, zones) |
| **Observation** | **M2 Market Observatory** | Record events — **never entry** |
| **Analytics** | **M3 Research Analytics** | Answer RQ-001–004 from Event Database |
| **Trading** | M4+ | Only after [Evidence-First Gate](architecture/EVIDENCE-FIRST-GATE.md) (≥10k events) |

Full roadmap: [SRS §19](SRS.md#19-milestones) · Observatory: [MARKET-OBSERVATORY.md](architecture/MARKET-OBSERVATORY.md) · Questions: [RESEARCH-QUESTIONS.md](research/RESEARCH-QUESTIONS.md)

---

### 03.5 Parameter Philosophy

- No hardcoded trading thresholds in source code
- All parameters declared in JSON Schema with type, bounds, default, and step
- Environment-specific overrides follow a defined hierarchy (see Section 9)
- **Every strategy parameter change is recorded in the [Decision Log](decisions/README.md)** — Changed, From, To, Reason, Evidence, Approved

| Change type | Document |
|-------------|----------|
| Architecture (ports, fill model, session boundary) | [ADR](adr/README.md) |
| Strategy parameter or promotion config | [Decision Log](decisions/README.md) |

Full policy: [`docs/architecture/DECISION-LOG-POLICY.md`](architecture/DECISION-LOG-POLICY.md)

---


## 04. Terminology

### 04.1 General
| Element | Convention | Example |
|---------|------------|---------|
| Hypothesis ID | `H` + zero-padded number | `H001` |
| Experiment ID | `EXP-` + date + sequence | `EXP-20260725-001` |
| ADR ID | `ADR-` + number | `ADR-001` |
| Decision Log ID | `DECISION-` + number | `DECISION-014` |
| Research Question ID | `RQ-` + number | `RQ-001` |
| Research Report ID | `R-` + number | `R-007` |
| Parameter keys | snake_case | `zone_offset_adr_fraction` |
| Event names | PascalCase | `SignalGenerated` |
| Config files | kebab-case | `daily-pivot-reversal.v1.yaml` |

### 04.2 Python
| Element | Convention | Example |
|---------|------------|---------|
| Packages / modules | snake_case | `daily_pivot_reversal_v1.py` |
| Classes | PascalCase | `AdaptiveADREngine` |
| Functions / methods | snake_case | `compute_liquidity_zones()` |
| Constants | UPPER_SNAKE_CASE | `DEFAULT_ADR_LOOKBACK` |
| Private members | leading underscore | `_internal_state` |
| Type aliases | PascalCase | `BarSequence` |

### 04.3 MQL5
| Element | Convention | Example |
|---------|------------|---------|
| Classes / structs | PascalCase with `C` prefix for classes | `CPivotEngine`, `SLiquidityZone` |
| Interfaces | `I` prefix | `IStrategy`, `IRiskEngine` |
| Methods | PascalCase | `ComputePivot()` |
| Member variables | `m_` prefix | `m_pivot_value` |
| Input parameters | PascalCase with `Inp` prefix | `InpAdrLookbackDays` |
| Include files | PascalCase matching class | `PivotEngine.mqh` |
| Enums | PascalCase with `ENUM_` prefix | `ENUM_SIGNAL_TYPE` |

### 04.4 Database / Registry Fields
| Field | Type | Example |
|-------|------|---------|
| experiment_id | string | `EXP-20260725-001` |
| hypothesis_id | string | `H001` |
| strategy_version | semver string | `1.0.0` |
| data_version | string (hash) | `sha256:abc123...` |
| status | enum string | `validated` |
| created_at | ISO 8601 UTC | `2026-07-25T13:00:00Z` |

---



See [Appendix A: Glossary](#appendix-a-glossary) for full term definitions.

## 05. Use Cases

### 05.1 Application Use Cases

| ID | Use Case | Actor | Milestone |
|----|----------|-------|-----------|
| UC-01 | **Run Domain Compute** | Researcher | M1 |
| UC-02 | **Run Market Observatory** | Observatory EA / Researcher | M2 |
| UC-03 | **Analyze Events & Answer RQs** | Researcher | M3 |
| UC-04 | **Run Backtest (Trading Engine)** | Researcher | M4 |
| UC-05 | **Compute Metrics & Save Experiment** | Researcher | M4 |
| UC-06 | **Run Optimization** | Researcher | M5 |
| UC-07 | **Validate Production Candidate** | Researcher | M6 |
| UC-08 | **Generate Manifest** | Researcher | M7 |
| UC-09 | **Execute Live Validation** | EA / Operator | M7 |
| UC-10 | **Reproduce Experiment** | Researcher | M6–M7 |
| UC-11 | **Promote Configuration** | Researcher | M6+ |
| UC-12 | **AI Feature Extraction** | Researcher | M8 |

### 05.2 UC-03 Run Backtest

**Preconditions:** Valid experiment YAML, pinned data version, strategy spec loaded.

**Main flow:** Load bars → compute daily context → strategy signals → simulate fills → compute metrics → emit DecisionRecords.

**Postconditions:** Trade list, equity curve, experiment record; deterministic given seed.

**Requirements:** FR-BT-01 through FR-BT-06.

### 05.3 UC-06 Validate Experiment

**Preconditions:** Completed backtest with metrics in experiment registry.

**Main flow:** Load metrics → run validation gate pipeline → pass/fail per gate → update experiment status.

**Postconditions:** Validation report; promotion blocked on any gate failure.

**Requirements:** FR-SV-01, FR-SV-02 · Pipeline: §17


## 06. Functional Requirements

Requirements use the prefix **FR-** for functional requirements.

### 06.1 Data Management
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-DM-01 | System SHALL ingest OHLCV bar data for configured symbols and timeframes | Must |
| FR-DM-02 | System SHALL normalize ingested data to a canonical `Bar` entity format | Must |
| FR-DM-03 | System SHALL maintain dataset manifests with symbol, range, source, and content hash | Must |
| FR-DM-04 | System SHALL pin a `data_version` to every experiment for reproducibility | Must |
| FR-DM-05 | System SHALL validate bar data for gaps, duplicates, and OHLC consistency | Must |
| FR-DM-06 | System SHOULD support export from MetaTrader 5 historical data | Should |

### 06.2 Domain Computation
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-DC-01 | System SHALL compute Daily Pivot Point from prior session High, Low, Close | Must |
| FR-DC-02 | System SHALL compute Adaptive ADR from historical daily ranges | Must |
| FR-DC-03 | System SHALL derive Liquidity Zones from pivot and ADR using configurable rules | Must |
| FR-DC-04 | Pivot session boundary SHALL be configurable (not hardcoded) | Must |
| FR-DC-05 | ADR computation method (window, smoothing, outlier handling) SHALL be selectable via config | Must |
| FR-DC-06 | Domain engines SHALL be pure functions with no broker or I/O side effects | Must |

### 06.3 Strategy (V1 — Daily Pivot Reversal)
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-ST-01 | System SHALL generate Buy Limit signals within lower liquidity zone relative to pivot | Must |
| FR-ST-02 | System SHALL generate Sell Limit signals within upper liquidity zone relative to pivot | Must |
| FR-ST-03 | Strategy behavior SHALL be defined in a declarative strategy specification file | Must |
| FR-ST-04 | System SHALL support configurable exit policies (TP, SL, time stop) as named parameters | Must |
| FR-ST-05 | System SHALL cancel or expire stale pending orders per configurable TTL policy | Must |
| FR-ST-06 | System SHALL NOT apply trend filters or indicators in V1 | Must |

### 06.4 Backtesting
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-BT-01 | System SHALL run event-driven backtests with strict temporal ordering | Must |
| FR-BT-02 | System SHALL simulate limit order placement, fill, expiry, and cancellation | Must |
| FR-BT-03 | System SHALL apply configurable spread, slippage, and commission models | Must |
| FR-BT-04 | System SHALL prevent look-ahead bias in all computations | Must |
| FR-BT-05 | System SHALL produce trade list, equity curve, and summary metrics | Must |
| FR-BT-06 | Backtest runs SHALL be deterministic given identical inputs | Must |

### 06.5 Optimization
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-OP-01 | System SHALL optimize only parameters declared in the parameter schema | Must |
| FR-OP-02 | System SHALL enforce min/max/step bounds during optimization | Must |
| FR-OP-03 | System SHALL record every optimization run in the experiment registry | Must |
| FR-OP-04 | System SHALL support grid search optimization in V1 | Must |
| FR-OP-05 | System SHOULD support random search optimization | Should |
| FR-OP-06 | System SHOULD support walk-forward / out-of-sample validation | Should |

### 06.6 Statistical Validation
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-SV-01 | System SHALL compute standard performance metrics (expectancy, profit factor, max DD, etc.) | Must |
| FR-SV-02 | System SHALL run configurable validation gates before config promotion | Must |
| FR-SV-03 | System SHOULD support Monte Carlo trade-sequence reshuffling | Should |
| FR-SV-04 | System SHOULD support bootstrap confidence intervals on returns | Should |
| FR-SV-05 | System SHOULD produce parameter sensitivity analysis | Should |

### 06.7 Execution (Live / Demo)
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-EX-01 | System SHALL deploy validated configurations to MetaTrader 5 via MQL5 EA | Must |
| FR-EX-02 | EA SHALL act as thin orchestrator delegating to modular components | Must |
| FR-EX-03 | System SHALL route all orders through Order Management and Risk Engine | Must |
| FR-EX-04 | System SHALL emit DecisionRecords for every signal in live mode | Must |
| FR-EX-05 | System SHALL support demo and live account profiles via environment config | Must |

### 06.8 Configuration
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-CF-01 | System SHALL load configuration from hierarchical sources (schema → env → symbol → experiment) | Must |
| FR-CF-02 | All EA inputs SHALL map to parameter schema entries | Must |
| FR-CF-03 | System SHALL validate configuration against JSON Schema at load time | Must |
| FR-CF-04 | System SHALL reject invalid or out-of-bounds parameter values | Must |

### 06.9 Experiment Registry
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-ER-01 | System SHALL store experiment metadata: ID, hypothesis, strategy version, parameters, data version, metrics | Must |
| FR-ER-02 | System SHALL track experiment status: draft, validated, promoted, retired | Must |
| FR-ER-03 | System SHALL associate experiments with git commit hash | Should |
| FR-ER-04 | System SHALL never silently overwrite experiment results | Must |

### 06.10 Parity Verification
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-PV-01 | System SHALL provide a parity-check tool comparing research and MQL5 decision outputs | Must |
| FR-PV-02 | Parity failures SHALL block promotion to live | Must |
| FR-PV-03 | Floating-point tolerance policy SHALL be documented and configurable | Must |

---


## 07. Non-Functional Requirements

Requirements use the prefix **NFR-**.

### 07.1 Performance
| ID | Requirement |
|----|-------------|
| NFR-PF-01 | Domain engine computation SHALL complete in O(1) per bar after session initialization |
| NFR-PF-02 | ADR computation SHALL complete in O(window) once per daily session |
| NFR-PF-03 | Backtest of 5 years of H1 data for one symbol SHALL complete within 60 seconds on reference hardware |
| NFR-PF-04 | EA OnTick/OnBar handler SHALL not block terminal for more than 100 ms |

### 07.2 Reliability
| ID | Requirement |
|----|-------------|
| NFR-RL-01 | System SHALL recover gracefully from missing bars without silent signal generation |
| NFR-RL-02 | Live EA SHALL continue operating after non-fatal errors with logged degradation |
| NFR-RL-03 | Fatal configuration errors SHALL prevent EA startup |

### 07.3 Maintainability
| ID | Requirement |
|----|-------------|
| NFR-MT-01 | Each hypothesis SHALL map to one strategy module and one specification file |
| NFR-MT-02 | Domain logic changes SHALL not require changes to execution or analytics layers |
| NFR-MT-03 | All public interfaces SHALL be documented |

### 07.4 Scalability
| ID | Requirement |
|----|-------------|
| NFR-SC-01 | Architecture SHALL support additional strategies without core rewrites |
| NFR-SC-02 | Architecture SHALL support additional symbols via configuration |
| NFR-SC-03 | Data layer SHALL be swappable (bars → ticks) without strategy interface changes |

### 07.5 Security
| ID | Requirement |
|----|-------------|
| NFR-SE-01 | No broker credentials or API keys in source control |
| NFR-SE-02 | Live credentials managed exclusively via MT5 terminal or secure environment variables |

### 07.6 Observability
| ID | Requirement |
|----|-------------|
| NFR-OB-01 | All runs SHALL produce structured logs with experiment ID |
| NFR-OB-02 | DecisionRecords SHALL be exportable in JSON format |
| NFR-OB-03 | Metrics SHALL be exportable for external analysis tools |

### 07.7 Portability
| ID | Requirement |
|----|-------------|
| NFR-PT-01 | Research runtime SHALL run on macOS, Linux, and Windows |
| NFR-PT-02 | Execution runtime SHALL target MetaTrader 5 build 3000+ |

### 07.8 Determinism
| ID | Requirement |
|----|-------------|
| NFR-DT-01 | Identical data, config, and seed SHALL produce identical backtest results |
| NFR-DT-02 | Research and MQL5 runtimes SHALL produce matching signals within tolerance |

---


## 08. Constraints

### 08.1 Policy Stack (Binding)

| Layer | Document |
|-------|----------|
| Mission | [MISSION.md](MISSION.md) |
| Core Principles CP-01–CP-10 | [CORE-PRINCIPLES.md](architecture/CORE-PRINCIPLES.md) |
| Never Rules NV-01–NV-06 | [NEVER-RULES.md](architecture/NEVER-RULES.md) |
| Engineering Priority | [ENGINEERING-PRIORITY.md](architecture/ENGINEERING-PRIORITY.md) |
| Scope Discipline | [SCOPE-DISCIPLINE.md](architecture/SCOPE-DISCIPLINE.md) |
| Dependency Rules | [DEPENDENCY-RULES.md](architecture/DEPENDENCY-RULES.md) |
| Interface Freeze | [INTERFACE-FREEZE-POLICY.md](architecture/INTERFACE-FREEZE-POLICY.md) |
| Review Checklist RC-01–RC-06 | [REVIEW-CHECKLIST.md](architecture/REVIEW-CHECKLIST.md) |
| Risk Register RR-001–RR-010+ | [RISK-REGISTER.md](RISK-REGISTER.md) |
| Decision Log DECISION-XXX+ | [decisions/README.md](decisions/README.md) |
| Evidence-First Gate | [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md) |
| Market Observatory | [MARKET-OBSERVATORY.md](architecture/MARKET-OBSERVATORY.md) |
| Event Database | [EVENT-DATABASE.md](architecture/EVENT-DATABASE.md) |
| Research Questions RQ-XXX+ | [research/RESEARCH-QUESTIONS.md](research/RESEARCH-QUESTIONS.md) |

### 08.2 Design Decision Standards



### 08.2.1 Mandatory Decision Format

Every design decision in the LPR Framework MUST be documented using the following structure. This applies to architectural decisions (DD-XXX), assumptions (A-XXX), and future Architecture Decision Records (ADR-XXX).

| Field | Required | Description |
|-------|----------|-------------|
| **Reason** | Yes | Why this decision was made. What problem does it solve? What constraints drove the choice? |
| **Advantages** | Yes | Concrete benefits gained. Must be specific, not generic ("better performance" is insufficient — state what and how). |
| **Disadvantages** | Yes | Costs, risks, limitations, and trade-offs accepted. Every decision has disadvantages — omitting them indicates incomplete analysis. |
| **Future impact** | Yes | How this decision affects V2, V3, and beyond. Does it enable or constrain future work? |
| **Alternative approaches** | Yes | What else was considered. Why each alternative was rejected. |

### 08.2.2 Assumption Format

Assumptions MUST additionally include:

| Field | Required | Description |
|-------|----------|-------------|
| **Why this assumption** | Yes | Explicit justification — not "because it's common" but why it is appropriate for this project at this stage |
| **Validation criteria** | Yes | How and when the assumption will be tested |
| **Impact if wrong** | Yes | What breaks if the assumption is incorrect |
| **Revision trigger** | Yes | Under what conditions the assumption must be revisited or changed |

### 08.2.3 Rules

1. **No silent assumptions.** If a value, behavior, or constraint is not explicitly decided, it is an undocumented assumption — which is prohibited.
2. **No decisions without rejected alternatives.** A decision presented without alternatives is an assertion, not a decision.
3. **No advantages without disadvantages.** One-sided analysis is incomplete and rejected in review.
4. **Assumptions are not decisions.** Assumptions are placeholders pending validation. They must be tracked separately and have revision triggers.
5. **Status tracking.** Every decision has a status: Proposed, Accepted, Deprecated, or Superseded. Superseded decisions are preserved for historical context.
6. **ADR authority.** Major architectural decisions from M0 onward MUST be recorded as ADRs in `docs/adr/` using the format in [ADR-POLICY.md](architecture/ADR-POLICY.md). DD entries in `DESIGN-DECISIONS.md` are the bootstrap historical record; superseded DDs point to their ADR.
7. **Decision Log authority.** Strategy parameter changes MUST be recorded in `docs/decisions/` using the format in [DECISION-LOG-POLICY.md](architecture/DECISION-LOG-POLICY.md). Promoted configs without an **Approved** entry are merge blockers (M2+).

### 08.2.4 Architecture Decision Record (ADR) Format

Every ADR in `docs/adr/` MUST use this structure:

| Section | Required | Description |
|---------|----------|-------------|
| **Why [Question]?** | Yes | Context, problem, and constraints that force the decision |
| **Decision** | Yes | What was chosen — specific, actionable |
| **Consequences** | Yes | Positive and negative outcomes; operational and future-milestone impact |
| **Alternatives** | Yes | Rejected options with rationale |
| **Status** | Yes | Proposed, Accepted, Deprecated, or Superseded by ADR-YYY |

**Template reference:** [ADR-POLICY.md](architecture/ADR-POLICY.md) · **Index:** [docs/adr/README.md](adr/README.md)

Breaking changes to frozen interfaces require additional sections (migration path, rollback plan) per [EXTENSIBILITY-CONTRACT.md §6.3](architecture/EXTENSIBILITY-CONTRACT.md).

### 08.2.5 Review Gate

No implementation phase begins until all decisions marked **Accepted** for that phase have complete documentation. Assumptions for that phase must have defined validation criteria. Strategy parameter changes require **Approved** Decision Log entries before promotion.

### 08.2.6 Decision Log Format

Every strategy or parameter change in `docs/decisions/` MUST use this structure:

| Field | Required | Description |
|-------|----------|-------------|
| **Changed** | Yes | Parameter or rule name |
| **From** | Yes | Previous value (units included) |
| **To** | Yes | New value |
| **Reason** | Yes | Measurable basis for the change |
| **Evidence** | Yes | Research Report R-XXX, experiment, or walk-forward reference |
| **Approved** | Yes | Yes / No / Pending — only **Yes** unlocks promoted config |

**Template reference:** [DECISION-LOG-POLICY.md](architecture/DECISION-LOG-POLICY.md) · **Index:** [docs/decisions/README.md](decisions/README.md) · **Example:** [DECISION-014](decisions/DECISION-014-minimum-pivot-distance.md)

---



### 08.3 Coding Standards



### 08.3.1 General Principles

1. **Single Responsibility:** each module/class has one clearly defined purpose (see [MODULE-DESIGN.md](architecture/MODULE-DESIGN.md))
2. **Pure Domain Logic:** domain engines must not perform I/O, logging, or broker calls
3. **Dependency Injection:** services receive dependencies via constructor/`Init()` at composition root only — no service locator, no globals
4. **Dependency Inversion:** application and domain depend on port interfaces, not concrete adapters
5. **No Magic Numbers:** all tunable values come from configuration
6. **Explicit Over Implicit:** return types, error states, and side effects must be visible
7. **Testability:** all domain logic must be unit-testable with ≤ 3 mock dependencies
8. **No God Classes:** modules exceeding size limits or multiple responsibilities must be split (see Section 9 of MODULE-DESIGN.md)

### 08.3.2 Never Rules (Binding)

> **These six actions are never permitted.**

| ID | Never |
|----|-------|
| **NV-01** | Hardcode values |
| **NV-02** | Duplicate logic |
| **NV-03** | Access MT5 APIs from Domain |
| **NV-04** | Create God Classes |
| **NV-05** | Mix business logic with execution logic |
| **NV-06** | Ignore compiler warnings |

Full definitions and enforcement: [`docs/architecture/NEVER-RULES.md`](architecture/NEVER-RULES.md)

### 08.3.3 Review Checklist (Binding)

> **Every PR and architecture review MUST answer all six questions.**

| ID | Question |
|----|----------|
| **RC-01** | Apa yang berubah? — What changed? |
| **RC-02** | Kenapa berubah? — Why did it change? |
| **RC-03** | Risiko perubahan? — Risk of change? |
| **RC-04** | Dampak ke modul lain? — Impact on other modules? |
| **RC-05** | Test apa yang dilakukan? — What tests were performed? |
| **RC-06** | Apa yang sengaja ditunda? — What was intentionally deferred? |

PR template and reviewer rules: [`docs/architecture/REVIEW-CHECKLIST.md`](architecture/REVIEW-CHECKLIST.md)

### 08.3.4 Python Standards

| Rule | Standard |
|------|----------|
| Version | Python 3.11+ |
| Formatter | Black |
| Linter | Ruff |
| Type checking | mypy (strict mode for `domain/`, `strategy/`, `backtest/`) |
| Testing | pytest |
| Docstrings | Google style for public APIs |
| Imports | Absolute imports within `lpr` package |
| Max function length | 50 lines (guideline; refactor if exceeded) |
| Max file length | 400 lines (guideline; split modules if exceeded) |

### 08.3.5 MQL5 Standards

| Rule | Standard |
|------|----------|
| Build target | MT5 build 3000+ |
| File organization | One class per `.mqh` file |
| Include guards | `#ifndef LPR_MODULE_NAME_MQH` pattern |
| No global state | Except EA singleton orchestrator state |
| Input parameters | Map 1:1 to parameter schema entries |
| Error handling | Return structured result objects, not bare bool without context |
| Comments | Explain non-obvious business logic only; no narrating code |
| Warnings | Zero compiler warnings on LPR includes — NV-06; warnings treated as errors in CI |

### 08.3.6 Documentation Standards

- Every hypothesis documented in `docs/hypotheses/`
- Every architectural decision recorded in `docs/adr/`
- Every formula documented in `core/formulas/` before implementation
- Public interfaces documented with inputs, outputs, preconditions, and side effects

### 08.3.7 Testing Standards

| Layer | Required Coverage |
|-------|-------------------|
| Domain engines | Unit tests with table-driven fixtures |
| Strategy modules | Unit tests + integration tests with synthetic bars |
| Backtest engine | Integration tests with known outcome fixtures |
| MQL5 domain | Unit tests via MT5 test framework or parity-check |
| Parity | Cross-runtime equivalence tests on shared fixtures |

### 08.3.8 Version Control Standards

- Conventional Commits format: `type(scope): description`
- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
- One logical change per commit
- No secrets, credentials, or large binary datasets in repository

---



### 08.4 Error Handling Strategy



### 08.4.1 Error Classification

| Category | Code Prefix | Description | Response |
|----------|-------------|-------------|----------|
| Configuration | `CFG-` | Invalid or missing config | Fail fast; prevent startup |
| Data | `DAT-` | Missing, corrupt, or inconsistent data | Skip bar/session; log error |
| Domain | `DOM-` | Computation failure (insufficient history) | Return empty result; log warning |
| Strategy | `STR-` | Strategy logic error | Halt signal generation; log error |
| Risk | `RSK-` | Risk rejection | Reject order; log info |
| Execution | `EXE-` | Broker API failure | Retry with backoff; log error |
| System | `SYS-` | Unexpected internal error | Log fatal; safe shutdown |

### 08.4.2 Error Handling Rules

1. **Fail fast on configuration:** invalid config must prevent EA startup and CLI run initiation
2. **Never silent failures:** every error produces a structured log entry with code, message, and context
3. **Graceful degradation in live mode:** non-fatal data gaps skip processing; do not crash EA
4. **No exceptions across MQL5 broker calls:** wrap in result objects with error codes
5. **Domain engines return Result types:** `Result<T, Error>` pattern instead of ambiguous sentinel values
6. **Retry policy for execution errors:** configurable max retries with exponential backoff for transient broker errors
7. **Fatal errors trigger safe shutdown:** cancel pending orders if configured; log final state

### 08.4.3 Result Object Pattern

Both runtimes use a consistent result pattern:

```
Result {
    success: bool
    value: T | null
    error: {
        code: string       // e.g., "DAT-001"
        message: string
        context: object    // relevant state for debugging
    } | null
}
```

### 08.4.4 Error Code Registry

Maintained in `docs/architecture/error-codes.md` (to be created). Examples:

| Code | Message | Severity |
|------|---------|----------|
| CFG-001 | Parameter schema validation failed | Fatal |
| CFG-002 | Parameter value out of bounds | Fatal |
| DAT-001 | Insufficient bar history for ADR computation | Warning |
| DAT-002 | OHLC consistency check failed | Error |
| DOM-001 | Pivot computation skipped: missing prior day | Warning |
| EXE-001 | Order placement failed: broker rejected | Error |
| EXE-002 | Order placement failed: retry exhausted | Fatal |

---



### 08.5 Logging Strategy



### 08.5.1 Logging Principles

1. Every log entry is **structured** (JSON in research; JSON-like in MQL5)
2. Every run is tagged with **experiment_id** or **session_id**
3. Log levels are consistently applied across runtimes
4. DecisionRecords are a specialized log type, not generic debug output
5. Live logs are append-only and rotatable

### 08.5.2 Log Levels

| Level | Usage |
|-------|-------|
| DEBUG | Domain computation details, bar-by-bar state (research only) |
| INFO | Session events, signal generation, order lifecycle |
| WARNING | Recoverable errors, skipped computations, risk soft limits |
| ERROR | Failed operations, data integrity issues |
| FATAL | Unrecoverable errors requiring shutdown |

### 08.5.3 Log Entry Schema

```json
{
  "timestamp": "2026-07-25T13:00:00.123Z",
  "level": "INFO",
  "runtime": "research",
  "experiment_id": "EXP-20260725-001",
  "module": "lpr.domain.pivot",
  "event": "PivotComputed",
  "message": "Daily pivot computed for EURUSD",
  "context": {
    "symbol": "EURUSD",
    "session_date": "2026-07-25",
    "pivot": 1.08500,
    "prior_high": 1.09200,
    "prior_low": 1.07800,
    "prior_close": 1.08500
  }
}
```

### 08.5.4 Log Destinations

| Runtime | Destination | Retention |
|---------|-------------|-----------|
| Research | stdout + `results/experiments/{id}/run.log` | Permanent with experiment |
| MQL5 (live) | MT5 Experts log + optional file export | Rotating daily, 30-day retention |
| MQL5 (backtest) | MT5 tester journal + export | Permanent with experiment |

### 08.5.5 Decision Record Logging

DecisionRecords are emitted at INFO level with event type `DecisionRecord` and contain the full audit payload defined in `schemas/events/decision-record.schema.json`. They are never truncated.

### 08.5.6 Performance Logging

Backtest and optimization runs log timing metrics:

- Total run duration
- Bars processed per second
- Domain computation time vs order simulation time

---



### 08.6 Repository Layout



```
lpr-framework/
├── docs/
│   ├── SRS.md                              # This document
│   ├── MISSION.md                          # Binding mission
│   ├── RISK-REGISTER.md                    # Binding risk register (RR-001+)
│   ├── decisions/                          # Strategy decision log (DECISION-XXX+)
│   │   ├── README.md
│   │   └── DECISION-014-minimum-pivot-distance.md
│   ├── architecture/
│   │   └── ARCHITECTURE.md
│   ├── hypotheses/
│   │   └── H001-daily-pivot-reversal.md
│   ├── adr/                                # Architecture Decision Records
│   │   ├── README.md                       # ADR index
│   │   ├── ADR-001-clean-architecture.md
│   │   ├── ADR-002-session-boundary.md     # Planned
│   │   ├── ADR-003-adr-formula.md          # Planned
│   │   └── ADR-004-fill-model.md           # Planned
│   └── runbooks/
│       ├── backtest-runbook.md
│       ├── optimization-runbook.md
│       └── live-deployment-runbook.md
│
├── schemas/
│   ├── parameters/
│   │   └── lpr-v1.schema.json
│   ├── strategy/
│   │   └── daily-pivot-reversal.v1.yaml
│   └── events/
│       └── decision-record.schema.json
│
├── config/
│   ├── environments/
│   │   ├── research.default.yaml
│   │   ├── backtest.default.yaml
│   │   └── live.default.yaml
│   └── symbols/
│       └── EURUSD.yaml
│
├── core/
│   └── formulas/
│       ├── pivot.md
│       ├── adaptive-adr.md
│       └── liquidity-zone.md
│
├── research/
│   ├── pyproject.toml
│   ├── lpr/
│   │   ├── __init__.py
│   │   ├── cli/
│   │   │   └── main.py
│   │   ├── data/
│   │   │   ├── ingestion.py
│   │   │   ├── repository.py
│   │   │   └── manifest.py
│   │   ├── domain/
│   │   │   ├── pivot.py
│   │   │   ├── adr.py
│   │   │   ├── liquidity.py
│   │   │   └── signals.py
│   │   ├── strategy/
│   │   │   ├── base.py
│   │   │   └── daily_pivot_reversal_v1.py
│   │   ├── backtest/
│   │   │   ├── engine.py
│   │   │   ├── orders.py
│   │   │   └── friction.py
│   │   ├── optimization/
│   │   │   ├── optimizer.py
│   │   │   └── walk_forward.py
│   │   ├── statistics/
│   │   │   ├── metrics.py
│   │   │   ├── validation.py
│   │   │   └── monte_carlo.py
│   │   ├── experiments/
│   │   │   └── registry.py
│   │   ├── reporting/
│   │   │   └── reports.py
│   │   └── infrastructure/
│   │       ├── config.py
│   │       └── logging.py
│   ├── notebooks/
│   └── tests/
│       ├── unit/
│       ├── integration/
│       └── fixtures/
│
├── execution/
│   └── mql5/
│       ├── Experts/
│       │   └── LPR_EA.mq5
│       ├── Include/
│       │   └── LPR/
│       │       ├── Core/
│       │       │   ├── Types.mqh
│       │       │   ├── Parameters.mqh
│       │       │   └── DecisionRecord.mqh
│       │       ├── Infrastructure/
│       │       │   ├── ConfigLoader.mqh
│       │       │   ├── Logger.mqh
│       │       │   ├── TimeSession.mqh
│       │       │   └── EventBus.mqh
│       │       ├── Domain/
│       │       │   ├── PivotEngine.mqh
│       │       │   ├── AdaptiveADREngine.mqh
│       │       │   └── LiquidityZoneEngine.mqh
│       │       ├── Strategy/
│       │       │   ├── IStrategy.mqh
│       │       │   └── DailyPivotReversalV1.mqh
│       │       ├── Execution/
│       │       │   ├── OrderManager.mqh
│       │       │   ├── RiskEngine.mqh
│       │       │   └── PositionTracker.mqh
│       │       └── Adapters/
│       │           └── MT5BrokerAdapter.mqh
│       └── Tests/
│
├── datasets/                               # Gitignored data files
│   └── manifests/
│       └── .gitkeep
│
├── results/                                # Gitignored experiment outputs
│   └── experiments/
│       └── .gitkeep
│
├── tools/
│   ├── parity-check/
│   │   └── README.md
│   └── data-pipeline/
│       └── README.md
│
├── ci/
│   └── .github/
│       └── workflows/
│
├── .gitignore
└── README.md
```

---



## 09. Architecture

**Canonical reference:** [`docs/architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md)

The architecture is designed to **avoid large-scale refactoring**. Future milestones introduce **new modules** that plug into **stable interfaces** — they do not modify existing ones.

### 09.1 Four Architectural Pillars
| Pillar | Requirement | Enforcement |
|--------|-------------|-------------|
| **Stable Interfaces** | Port signatures frozen after introducing milestone | Contract tests, golden fixtures |
| **Extensible Modules** | New behavior via registries and composable pipelines — not module edits | Plugin architecture (ARCHITECTURE.md §4) |
| **Replaceable Implementations** | Swap concretions at composition root only | `IBarRepository`, `IOptimizer`, `IFillModel`, etc. |
| **Testable Components** | Every module testable in isolation with ≤ 3 mocks | Domain = pure; use cases mock Ports only |

**Governing principle:** [Built Once. Extended Forever.](architecture/EXTENSIBILITY-CONTRACT.md)

### 09.2 Architectural Style
The LPR Framework follows a **Single-Brain, Dual-Adapter** architecture within Clean Architecture rings:

- **Domain + Application (Single Brain):** Python — pivot, ADR, zones, strategies, use cases, port interfaces
- **Research Adapter:** Python CLI — optimization, validation, reporting
- **Sim Adapter:** Python — backtest simulation, fill models, friction
- **Exec Adapter:** MQL5 — manifest reader, order management, broker interface (no domain logic in V1)

Both runtimes share the **manifest contract** as the cross-runtime boundary. See [ARCHITECTURE.md §3](architecture/ARCHITECTURE.md#3-system-topology).

### 09.3 Layer Model
```
┌─────────────────────────────────────────────────────┐
│  Adapters (CLI, SimAdapter, MQL5ExecAdapter, Repos) │
├─────────────────────────────────────────────────────┤
│  Application — Use Cases + Port Interfaces          │
│  (RunBacktest, RunOptimization, ValidateExperiment) │
├─────────────────────────────────────────────────────┤
│  Domain — Entities, Value Objects, Domain Services  │
│  (PivotEngine, ADREngine, LiquidityZoneEngine)      │
└─────────────────────────────────────────────────────┘
         Frameworks: Parquet, SQLite, MT5 (outermost)
```

**Dependency rule:** dependencies point inward only. Domain has zero outward dependencies. New features plug in via Port implementations — see [Feature Integration Guide](architecture/ARCHITECTURE.md#7-feature-integration-guide).

**Binding dependency rules:** [DEPENDENCY-RULES.md](architecture/DEPENDENCY-RULES.md)

| Rule | Statement |
|------|-----------|
| Outer → Inner | Outer layers **may** depend on inner layers |
| Inner ↛ Outer | Inner layers **must never** depend on outer layers |
| Domain isolation | Domain knows nothing about MQL5, MT5, SQLite, CSV, Telegram, UI, Optimization, AI, or Broker APIs |

### 09.4 Key Architectural Decisions
All design decisions are documented in full in [`docs/architecture/DESIGN-DECISIONS.md`](architecture/DESIGN-DECISIONS.md). Each decision includes **Reason**, **Advantages**, **Disadvantages**, **Future impact**, and **Alternative approaches**. Assumptions are documented separately with validation criteria (see Assumptions A-001 through A-010 in that document).

Summary index:

| ID | Decision | Choice |
|----|----------|--------|
| DD-001 | Dual-runtime architecture | Python (research) + MQL5 (execution) |
| DD-002 | Research runtime | Python 3.11+ |
| DD-003 | Execution runtime | MQL5 / MetaTrader 5 |
| DD-004 | Architecture style | 5-layer with strict dependency rules |
| DD-005 | EA design | Thin orchestrator pattern |
| DD-006 | Repository | Monorepo |
| DD-007 | Strategy definition | YAML + JSON Schema |
| DD-008 | Domain logic | Both runtimes with parity verification |
| DD-009 | Parameters | Schema-driven, no magic numbers |
| DD-010 | Pivot formula (V1) | Standard daily pivot |
| DD-011 | ADR engine | Configurable lookback + smoothing |
| DD-012 | Liquidity zones | Pivot + ADR fraction-derived |
| DD-013 | Order type (V1) | Limit orders only |
| DD-014 | Filters (V1) | None — hypothesis isolation |
| DD-015 | Backtest engine | Event-driven, chronological |
| DD-016 | Promotion | Gated validation pipeline |
| DD-017 | Experiment tracking | Registry for all runs |
| DD-018 | Optimizer (V1) | Grid search primary |
| DD-019 | OOS validation | Walk-forward mandatory |
| DD-020 | Objective function | Expectancy (R-multiple) |
| DD-021 | Data storage | Apache Parquet |
| DD-022 | Configuration | Hierarchical override chain |
| DD-023 | Logging | Structured JSON + DecisionRecords |
| DD-024 | Error handling | Result object pattern |
| DD-025 | Risk management | Centralized Risk Engine |

**Do not treat this table as the authoritative record.** Consult `DESIGN-DECISIONS.md` for full rationale, rejected alternatives, and assumption validation criteria.

### 09.5 Configuration Hierarchy
Later sources override earlier:

1. Parameter schema defaults
2. Environment profile (`research`, `backtest`, `live`)
3. Symbol profile
4. Experiment / deployment manifest
5. Runtime overrides (live: approved manifest only)

### 09.6 Deployment Topology
```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Data Store  │────▶│   Research   │────▶│  Experiment  │
│  (Parquet)   │     │   Runtime    │     │   Registry   │
└──────────────┘     └──────┬───────┘     └──────┬───────┘
                            │                     │
                            ▼                     ▼
                     ┌──────────────┐     ┌──────────────┐
                     │  Validation  │────▶│  Promoted    │
                     │   Pipeline   │     │   Config     │
                     └──────────────┘     └──────┬───────┘
                                                 │
                                                 ▼
                                          ┌──────────────┐
                                          │  MQL5 EA     │
                                          │  (MT5 Live)  │
                                          └──────────────┘
```

---


## 10. Domain Model

### 10.1 Domain Layer

```mermaid
classDiagram
    class Bar {
        +datetime timestamp
        +string symbol
        +ENUM_TIMEFRAMES timeframe
        +double open
        +double high
        +double low
        +double close
        +long volume
    }

    class DailyContext {
        +datetime session_date
        +double prior_high
        +double prior_low
        +double prior_close
        +double pivot
    }

    class AdaptiveADR {
        +double value
        +double percentile
        +int lookback_days
        +string smoothing_method
    }

    class LiquidityZone {
        +double center
        +double upper
        +double lower
        +string side
        +double strength
    }

    class Signal {
        +SignalType type
        +double price
        +double volume
        +datetime expiry
    }

    class OrderIntent {
        +Signal signal
        +OrderType order_type
        +double stop_loss
        +double take_profit
        +string rationale
    }

    class DecisionRecord {
        +datetime timestamp
        +string symbol
        +DailyContext context
        +AdaptiveADR adr
        +LiquidityZone[] zones
        +Signal signal
        +string[] rule_trace
        +json parameters_snapshot
    }

    class PivotEngine {
        +Compute(DailyContext prior) double
    }

    class AdaptiveADREngine {
        +Compute(Bar[] daily_bars, Parameters params) AdaptiveADR
    }

    class LiquidityZoneEngine {
        +Compute(double pivot, AdaptiveADR adr, Parameters params) LiquidityZone[]
    }

    class SignalComposer {
        +Compose(DailyContext ctx, LiquidityZone[] zones, Parameters params) Signal[]
    }

    PivotEngine --> DailyContext
    AdaptiveADREngine --> AdaptiveADR
    LiquidityZoneEngine --> LiquidityZone
    SignalComposer --> Signal
    SignalComposer --> OrderIntent
    SignalComposer --> DecisionRecord
```

### 10.2 Strategy Layer

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +Initialize(Parameters params)
        +OnSessionOpen(DailyContext ctx)
        +OnBar(Bar bar)
        +GetIntents() OrderIntent[]
        +GetDecisionRecords() DecisionRecord[]
        +Shutdown()
    }

    class DailyPivotReversalV1 {
        -PivotEngine pivot_engine
        -AdaptiveADREngine adr_engine
        -LiquidityZoneEngine zone_engine
        -SignalComposer composer
        +OnSessionOpen(DailyContext ctx)
        +OnBar(Bar bar)
        +GetIntents() OrderIntent[]
    }

    class IFilter {
        <<interface>>
        +Apply(Signal[] signals, Context ctx) Signal[]
    }

    IStrategy <|.. DailyPivotReversalV1
    DailyPivotReversalV1 --> PivotEngine
    DailyPivotReversalV1 --> AdaptiveADREngine
    DailyPivotReversalV1 --> LiquidityZoneEngine
    IStrategy ..> IFilter : optional chain (future)
```

### 10.3 Execution Layer

```mermaid
classDiagram
    class IRiskEngine {
        <<interface>>
        +Approve(OrderIntent intent, PortfolioState state) bool
        +GetRejectReason() string
    }

    class RiskEngine {
        -Parameters risk_params
        -PortfolioState state
        +Approve(OrderIntent intent, PortfolioState state) bool
    }

    class IOrderManager {
        <<interface>>
        +Submit(OrderIntent intent)
        +CancelAll()
        +CancelExpired()
        +GetPendingOrders() Order[]
    }

    class OrderManager {
        -IBrokerAdapter broker
        +Submit(OrderIntent intent)
        +CancelAll()
        +CancelExpired()
    }

    class PositionTracker {
        +Update()
        +GetOpenPositions() Position[]
        +GetPortfolioState() PortfolioState
    }

    class IBrokerAdapter {
        <<interface>>
        +PlaceLimitOrder(request) OrderResult
        +CancelOrder(ticket) bool
        +GetOpenOrders() Order[]
    }

    class MT5BrokerAdapter {
        +PlaceLimitOrder(request) OrderResult
        +CancelOrder(ticket) bool
    }

    class PortfolioState {
        +double equity
        +double drawdown_pct
        +int open_positions
        +int pending_orders
    }

    IRiskEngine <|.. RiskEngine
    IOrderManager <|.. OrderManager
    IBrokerAdapter <|.. MT5BrokerAdapter
    OrderManager --> IBrokerAdapter
    OrderManager --> IRiskEngine
    RiskEngine --> PortfolioState
    PositionTracker --> PortfolioState
```

### 10.4 Application Layer

```mermaid
classDiagram
    class BacktestEngine {
        -IStrategy strategy
        -IOrderSimulator order_sim
        -IFrictionModel friction
        +Run(config) BacktestResult
    }

    class Optimizer {
        -BacktestEngine engine
        -ParameterSpace space
        +Optimize(method) OptimizationResult[]
    }

    class ValidationPipeline {
        +Run(backtest_result, gates) ValidationResult
    }

    class ExperimentRegistry {
        +Save(experiment) string
        +Get(id) Experiment
        +Promote(id) bool
    }

    class LPR_EA {
        -IStrategy strategy
        -IOrderManager oms
        -IRiskEngine risk
        +OnInit()
        +OnTick()
        +OnDeinit()
    }

    BacktestEngine --> IStrategy
    Optimizer --> BacktestEngine
    ValidationPipeline --> ExperimentRegistry
    LPR_EA --> IStrategy
    LPR_EA --> IOrderManager
    LPR_EA --> IRiskEngine
```

---



### 10.5 Module Catalog



### 10.6 Research Runtime (Python)

| Module | Package Path | Responsibility |
|--------|--------------|----------------|
| Data Ingestion | `research.lpr.data.ingestion` | Import and normalize market data |
| Data Repository | `research.lpr.data.repository` | Bar storage and retrieval |
| Dataset Manifest | `research.lpr.data.manifest` | Version pinning and metadata |
| Pivot Engine | `research.lpr.domain.pivot` | Daily pivot computation |
| Adaptive ADR Engine | `research.lpr.domain.adr` | Adaptive daily range computation |
| Liquidity Zone Engine | `research.lpr.domain.liquidity` | Zone derivation from pivot + ADR |
| Signal Composer | `research.lpr.domain.signals` | Combine domain outputs into signals |
| Strategy Base | `research.lpr.strategy.base` | Abstract strategy interface |
| Daily Pivot Reversal V1 | `research.lpr.strategy.daily_pivot_reversal_v1` | H001 implementation |
| Backtest Engine | `research.lpr.backtest.engine` | Event-driven simulation |
| Order Simulator | `research.lpr.backtest.orders` | Limit order fill modeling |
| Friction Model | `research.lpr.backtest.friction` | Spread, slippage, commission |
| Metrics Calculator | `research.lpr.statistics.metrics` | Performance metrics |
| Validation Pipeline | `research.lpr.statistics.validation` | Statistical gates |
| Monte Carlo | `research.lpr.statistics.monte_carlo` | Sequence robustness tests |
| Optimizer | `research.lpr.optimization.optimizer` | Parameter search |
| Walk-Forward | `research.lpr.optimization.walk_forward` | OOS validation |
| Experiment Registry | `research.lpr.experiments.registry` | Run tracking and lineage |
| Report Generator | `research.lpr.reporting.reports` | HTML/JSON experiment reports |
| Config Loader | `research.lpr.infrastructure.config` | Hierarchical config loading |
| Logger | `research.lpr.infrastructure.logging` | Structured logging |
| CLI | `research.lpr.cli` | Command-line entry points |

### 10.7 Execution Runtime (MQL5)

| Module | File Path | Responsibility |
|--------|-----------|----------------|
| LPR EA | `execution/mql5/Experts/LPR_EA.mq5` | Thin orchestrator |
| Types | `Include/LPR/Core/Types.mqh` | Shared type definitions |
| Parameters | `Include/LPR/Core/Parameters.mqh` | Parameter loading and validation |
| Decision Record | `Include/LPR/Core/DecisionRecord.mqh` | Audit log structure |
| Config Loader | `Include/LPR/Infrastructure/ConfigLoader.mqh` | Config ingestion |
| Logger | `Include/LPR/Infrastructure/Logger.mqh` | Structured logging |
| Time Session | `Include/LPR/Infrastructure/TimeSession.mqh` | Session boundary logic |
| Event Bus | `Include/LPR/Infrastructure/EventBus.mqh` | Internal event dispatch |
| Pivot Engine | `Include/LPR/Domain/PivotEngine.mqh` | Daily pivot computation |
| Adaptive ADR Engine | `Include/LPR/Domain/AdaptiveADREngine.mqh` | ADR computation |
| Liquidity Zone Engine | `Include/LPR/Domain/LiquidityZoneEngine.mqh` | Zone derivation |
| IStrategy | `Include/LPR/Strategy/IStrategy.mqh` | Strategy interface |
| Daily Pivot Reversal V1 | `Include/LPR/Strategy/DailyPivotReversalV1.mqh` | H001 implementation |
| Order Manager | `Include/LPR/Execution/OrderManager.mqh` | Pending and market order lifecycle |
| Risk Engine | `Include/LPR/Execution/RiskEngine.mqh` | Pre-trade risk checks |
| Position Tracker | `Include/LPR/Execution/PositionTracker.mqh` | Open position state |
| MT5 Broker Adapter | `Include/LPR/Adapters/MT5BrokerAdapter.mqh` | MT5 API wrapper |

### 10.8 Shared / Cross-Cutting

| Module | Path | Responsibility |
|--------|------|----------------|
| Parameter Schema | `schemas/parameters/lpr-v1.schema.json` | Parameter definitions and bounds |
| Strategy Spec | `schemas/strategy/daily-pivot-reversal.v1.yaml` | Declarative strategy config |
| Decision Record Schema | `schemas/events/decision-record.schema.json` | Signal audit format |
| Formula Docs | `core/formulas/` | Mathematical definitions |
| Parity Check Tool | `tools/parity-check/` | Research vs MQL5 equivalence |

---


## 11. Event Flow

### 11.1 Event Taxonomy

| Event | Emitter | Consumers | Payload |
|-------|---------|-----------|---------|
| `SessionOpen` | TimeSession | Strategy, Domain Engines | session_date, prior bars |
| `BarClosed` | Data Feed / Backtest | Strategy | Bar |
| `PivotComputed` | PivotEngine | EventBus, Logger | pivot value, inputs |
| `ADRComputed` | ADREngine | EventBus, Logger | adr value, window |
| `ZonesDerived` | LiquidityZoneEngine | Strategy, Logger | zone array |
| `SignalGenerated` | Strategy | RiskEngine, Logger | Signal, DecisionRecord |
| `OrderApproved` | RiskEngine | OrderManager | OrderIntent |
| `OrderRejected` | RiskEngine | Logger | OrderIntent, reason |
| `OrderSubmitted` | OrderManager | Logger, PositionTracker | order ticket |
| `OrderFilled` | BrokerAdapter | PositionTracker, Logger | fill details |
| `OrderExpired` | OrderManager | Logger | expired ticket |
| `OrderCancelled` | OrderManager | Logger | cancelled ticket |
| `PositionClosed` | PositionTracker | Logger, Metrics | trade result |
| `ExperimentCompleted` | BacktestEngine | ExperimentRegistry | metrics, config |
| `ValidationPassed` | ValidationPipeline | ExperimentRegistry | gate results |
| `ValidationFailed` | ValidationPipeline | Logger, CLI | failure reasons |
| `ConfigPromoted` | ExperimentRegistry | Live EA loader | promoted config |

### 11.2 V1 Session Event Sequence

```mermaid
sequenceDiagram
    participant TS as TimeSession
    participant ST as Strategy
    participant PE as PivotEngine
    participant AE as ADREngine
    participant LZ as LiquidityZoneEngine
    participant RE as RiskEngine
    participant OM as OrderManager
    participant LG as Logger

    TS->>ST: SessionOpen(prior_day_bars)
    ST->>PE: Compute(prior H/L/C)
    PE-->>ST: pivot
    PE->>LG: PivotComputed
    ST->>AE: Compute(daily_bars, params)
    AE-->>ST: AdaptiveADR
    AE->>LG: ADRComputed
    ST->>LZ: Compute(pivot, adr, params)
    LZ-->>ST: LiquidityZone[]
    LZ->>LG: ZonesDerived

    loop Each Bar
        TS->>ST: BarClosed(bar)
        ST->>ST: Evaluate signal conditions
        alt Signal generated
            ST->>LG: SignalGenerated(DecisionRecord)
            ST->>RE: Approve(OrderIntent)
            alt Approved
                RE->>OM: OrderApproved
                OM->>LG: OrderSubmitted
            else Rejected
                RE->>LG: OrderRejected(reason)
            end
        end
    end

    OM->>LG: OrderFilled / OrderExpired / OrderCancelled
```

### 11.3 Backtest Event Sequence

```mermaid
sequenceDiagram
    participant CLI as CLI
    participant BT as BacktestEngine
    participant ST as Strategy
    participant OS as OrderSimulator
    participant MC as MetricsCalculator
    participant VP as ValidationPipeline
    participant ER as ExperimentRegistry

    CLI->>BT: Run(config, data_version)
    BT->>ST: Initialize(params)

    loop Each bar chronologically
        BT->>ST: OnBar(bar)
        ST-->>BT: OrderIntent[]
        BT->>OS: ProcessIntents(intents, bar)
        OS-->>BT: fills, expiries
    end

    BT->>MC: Compute(trades, equity)
    MC-->>BT: metrics
    BT->>VP: Validate(metrics, gates)
    VP-->>BT: ValidationResult
    BT->>ER: Save(experiment)
    ER-->>CLI: experiment_id
```

---


## 12. Module Design

Full module specifications, port interfaces, dependency graphs, design patterns, and God Class prevention rules are defined in [`docs/architecture/MODULE-DESIGN.md`](architecture/MODULE-DESIGN.md).

### 12.1 Clean Architecture Rings
| Ring | Contents | Dependency Rule |
|------|----------|-----------------|
| **Domain** | Entities, value objects, domain services (Pivot, ADR, Zones, Strategy, Risk) | No outward dependencies |
| **Application** | Use cases (RunBacktest, RunOptimization, ValidateExperiment, GenerateManifest) | Depends on Domain + Ports only |
| **Interface Adapters** | SimAdapter, MQL5ExecAdapter, Repositories, Loggers | Implements Ports; translates to frameworks |
| **Frameworks & Drivers** | MT5, Parquet, SQLite, CLI | Leaf nodes |

### 12.2 SOLID Compliance Summary
| Principle | LPR Application |
|-----------|-----------------|
| **S** — Single Responsibility | One module, one reason to change; see module catalog |
| **O** — Open/Closed | Extend via `IStrategy`, `IFillModel`, `IOptimizer`, `IValidationGate` — not modification |
| **L** — Liskov Substitution | All interface implementations pass contract tests |
| **I** — Interface Segregation | Focused ports (`IPivotCalculator`, `IBacktestSink`, `IOrderExecutor`) — no fat interfaces |
| **D** — Dependency Inversion | Use cases depend on abstractions; concretions wired at composition root only |

### 12.3 Key Design Patterns (V1)
| Pattern | Application |
|---------|-------------|
| Strategy | `IStrategy`, `IFillModel`, `IOptimizer` |
| Adapter | `SimAdapter`, `MQL5ExecAdapter`, `ParquetBarRepository` |
| Repository | `IBarRepository`, `IExperimentRepository` |
| Command | `OrderIntent` (immutable, auditable before execution) |
| Specification | `IValidationGate`, `IRiskRule` |
| Value Object | `Bar`, `LiquidityZone`, `DecisionRecord` (immutable) |
| Factory | `StrategyFactory` at composition root only |

### 12.4 Prohibited Patterns (V1)
Singleton, Service Locator, EventBus, Active Record, God Facade.

**Never Rules (absolute prohibitions):** hardcode values · duplicate logic · MT5 APIs from Domain · God Classes · mix business/execution logic · ignore compiler warnings — see [NEVER-RULES.md](architecture/NEVER-RULES.md).

### 12.5 Module Review
Every new module must pass the checklist in MODULE-DESIGN.md Section 13 before merge.

---



Detailed specifications: [`MODULE-DESIGN.md`](architecture/MODULE-DESIGN.md)

## 13. Data Model

### 08.3.1 Research Pipeline Data Flow
```mermaid
flowchart LR
    A[Raw Market Data] --> B[Data Ingestion]
    B --> C[Normalized Bars]
    C --> D[Dataset Manifest]
    C --> E[Bar Repository]
    E --> F[Backtest Engine]
    G[Strategy Spec] --> F
    H[Parameter Config] --> F
    F --> I[Domain Engines]
    I --> J[Signals / Order Intents]
    J --> K[Order Simulator]
    K --> L[Trade List]
    L --> M[Metrics Calculator]
    M --> N[Validation Pipeline]
    N --> O[Experiment Registry]
    O --> P[Reports]
```

### 08.3.4 Live Execution Data Flow
```mermaid
flowchart LR
    A[MT5 Market Data] --> B[LPR EA]
    C[Promoted Config] --> B
    B --> D[Domain Engines]
    D --> E[Strategy Module]
    E --> F[Order Intents]
    F --> G[Risk Engine]
    G --> H[Order Manager]
    H --> I[MT5 Broker Adapter]
    I --> J[MT5 Terminal]
    E --> K[Decision Record Logger]
    K --> L[Log Files / Export]
```

### 08.3.5 Daily Session Data Flow (V1)
```mermaid
flowchart TB
    A[New Daily Session Detected] --> B[Load Prior Day Bars]
    B --> C[Pivot Engine: Compute Pivot]
    B --> D[ADR Engine: Compute Adaptive ADR]
    C --> E[Liquidity Zone Engine]
    D --> E
    E --> F[Signal Composer]
    F --> G{Valid Signals?}
    G -->|Yes| H[Risk Engine Approval]
    G -->|No| I[Wait / Cancel Stale Orders]
    H -->|Approved| J[Submit Limit Orders]
    H -->|Rejected| K[Log Rejection + Reason]
    J --> L[Decision Record Emitted]
```

### 08.3.6 Data Entity Relationships
| Source Entity | Target Entity | Relationship |
|---------------|---------------|--------------|
| Bar[] | DailyContext | Aggregated per session |
| DailyContext | Pivot | 1:1 computed |
| Bar[] (daily) | AdaptiveADR | 1:1 computed |
| Pivot + AdaptiveADR | LiquidityZone[] | 1:N derived |
| LiquidityZone[] | Signal[] | 1:N composed |
| Signal | OrderIntent | 1:1 mapped |
| OrderIntent | Trade | 1:1 on fill |
| Signal + Context | DecisionRecord | 1:1 audit |

---


## 14. Research Mode

### 14.1 Definition
Research Mode is the default operating mode of the LPR Framework. It encompasses all activities performed before a configuration is promoted to live execution.

### 14.2 Research Mode Workflow
```mermaid
flowchart TB
    A[Define Hypothesis] --> B[Document in hypotheses/]
    B --> C[Define Parameters in Schema]
    C --> D[Implement Domain + Strategy]
    D --> E[Unit Tests]
    E --> F[Backtest Run]
    F --> G[Compute Metrics]
    G --> H{Validation Gates}
    H -->|Fail| I[Iterate: Adjust Hypothesis or Parameters]
    I --> D
    H -->|Pass| J[Optimization]
    J --> K[Walk-Forward / OOS]
    K --> L{Robustness Gates}
    L -->|Fail| I
    L -->|Pass| M[Parity Check]
    M --> N{Parity OK?}
    N -->|Fail| D
    N -->|Pass| O[Promote Config]
    O --> P[Live Deployment]
```

### 14.3 Research Mode Characteristics
| Aspect | Research Mode Setting |
|--------|----------------------|
| Environment profile | `research.default.yaml` |
| Friction model | Configurable; default relaxed for exploration |
| Logging level | DEBUG enabled |
| Validation gates | Optional (informational) during exploration |
| Experiment registry | All runs saved, including failed |
| Parameter bounds | Full schema range allowed |
| Data | Any pinned dataset version |

### 14.4 Research Mode vs Backtest Mode vs Live Mode
| Feature | Research | Backtest | Live |
|---------|----------|----------|------|
| Purpose | Exploration | Realistic validation | Production trading |
| Friction | Relaxed (configurable) | Realistic | Broker-real |
| Validation gates | Optional | Required | Required (pre-promotion) |
| Logging | DEBUG | INFO | INFO |
| Parameter source | Any in bounds | Optimized set | Promoted manifest only |
| Parity check | Optional | Required | Required before deploy |
| Risk limits | Disabled / relaxed | Enabled | Strict |

### 14.5 Research Artifacts
Every research session produces:

- Experiment record in registry
- Full parameter snapshot
- Data version pin
- Metrics and validation results
- Decision record samples
- Reproducible CLI command to re-run

---


## 15. Statistics Engine

### 08.4.1 Objectives
Statistics are not a reporting afterthought — they are the **primary gate** for hypothesis validation and config promotion.

### 08.4.2 Core Metrics (V1)
| Metric | Formula / Definition | Gate (default) |
|--------|----------------------|----------------|
| Total trades | Count of completed round-trip trades | ≥ 100 |
| Win rate | Winning trades / total trades | Informational |
| Expectancy | Average R-multiple per trade | > 0 |
| Profit factor | Gross profit / gross loss | > 1.0 |
| Max drawdown (%) | Peak-to-trough equity decline | < 25% |
| Calmar ratio | Annual return / max drawdown | Informational |
| Average trade duration | Mean holding period | Informational |
| Sharpe ratio (daily) | Risk-adjusted return | Informational |

### 08.4.3 Robustness Tests
| Test | Method | Purpose | V1 Priority |
|------|--------|---------|-------------|
| Monte Carlo | Reshuffle trade sequence N times | Assess sequence luck dependency | Should |
| Bootstrap CI | Resample returns with replacement | Confidence interval on expectancy | Should |
| Walk-forward | Rolling IS/OOS windows | Overfit detection | Should |
| Parameter sensitivity | Heatmap across ±20% of optimal | Stability assessment | Should |
| Regime split | Quartile by ADR/volatility | Conditional edge analysis | Could |
| Subsample stability | Split data into halves/quarters | Temporal consistency | Could |

### 08.4.4 Validation Gates
Validation gates are defined in environment config and must all pass for promotion:

```yaml
validation_gates:
  min_trades: 100
  min_expectancy: 0.0
  min_profit_factor: 1.0
  max_drawdown_pct: 25.0
  min_walk_forward_efficiency: 0.5    # OOS/IS profit ratio
  max_parameter_sensitivity: 0.3      # Max metric degradation at ±20% params
  require_monte_carlo_95pct_positive: true
```

### 15.5 Statistical Reporting
Every experiment report includes:

1. Summary metrics table
2. Equity curve chart
3. Drawdown chart
4. Trade distribution histogram
5. Monte Carlo distribution (if run)
6. Walk-forward window results (if run)
7. Parameter sensitivity heatmap (if run)
8. Validation gate pass/fail matrix

### 15.6 Null Hypothesis Framework
H001 null hypothesis: **Daily Pivot Reversal with limit orders at ADR-derived liquidity zones has zero or negative expectancy after friction costs.**

The framework must be capable of **rejecting or failing to reject** this null hypothesis with documented evidence.

---


## 16. Optimization Engine

### 08.5.1 Objectives
Optimization finds **stable parameter regions**, not single peak values that overfit historical data.

### 08.5.2 Parameter Space Definition
All optimizable parameters are declared in `schemas/parameters/lpr-v1.schema.json`:

```yaml
# Conceptual parameter space for V1
parameters:
  adr.lookback_days:        { min: 5,  max: 60, step: 1,  default: 20 }
  adr.smoothing:            { enum: [sma, ema, median], default: ema }
  liquidity.zone_offset_adr_fraction:  { min: 0.1, max: 1.0, step: 0.05, default: 0.5 }
  liquidity.zone_width_adr_fraction:   { min: 0.05, max: 0.5, step: 0.05, default: 0.15 }
  execution.order_ttl_bars:  { min: 1, max: 96, step: 1, default: 24 }
  exit.stop_loss_adr_fraction:  { min: 0.1, max: 2.0, step: 0.1, default: 0.5 }
  exit.take_profit_adr_fraction: { min: 0.1, max: 3.0, step: 0.1, default: 1.0 }
```

### 08.5.3 Optimization Methods
| Method | V1 Priority | Description |
|--------|-------------|-------------|
| Grid Search | Must | Exhaustive search over discrete parameter grid |
| Random Search | Should | Random sampling for large parameter spaces |
| Walk-Forward | Should | Rolling in-sample optimize / out-of-sample test |
| Bayesian Optimization | Could (V2) | Surrogate-model guided search |

### 08.5.4 Optimization Workflow
1. **Define objective function:** primary = expectancy; secondary constraints = max DD, min trades
2. **Run grid/random search** over full parameter space on in-sample data
3. **Rank results** by objective function, not single metric
4. **Select top N candidates** (default N=10)
5. **Run walk-forward** on each candidate
6. **Compute parameter sensitivity** for top candidates
7. **Select stable region** — prefer broad plateau over sharp peak
8. **Validate on holdout** (final OOS period never used in optimization)
9. **Record all runs** in experiment registry
10. **Promote best validated config**

### 08.5.5 Overfit Prevention
| Technique | Implementation |
|-----------|----------------|
| Walk-forward analysis | Mandatory before promotion |
| Holdout set | Final 20% of data reserved, never used in optimization |
| Parameter stability check | Reject configs where ±20% param change degrades metric > 30% |
| Minimum trade count | Enforce ≥ 100 trades in OOS window |
| Complexity penalty | Prefer fewer active parameters (future: AIC/BIC) |

### 08.5.6 Optimization Output
Each optimization run stores:

- Method used and search space
- All evaluated parameter combinations and their metrics
- Best candidate(s) with full metrics
- Walk-forward results per candidate
- Sensitivity heatmaps
- Promotion recommendation (auto-generated, human-approved)

---


## 17. Validation Pipeline

### 17.1 Purpose

The validation pipeline is the **statistical gate** between research results and live promotion.

### 17.2 Pipeline Stages

| Order | Gate | Default Threshold |
|-------|------|-------------------|
| 1 | Minimum trades | ≥ 100 |
| 2 | Expectancy | > 0 |
| 3 | Profit factor | > 1.0 |
| 4 | Max drawdown | < 25% |
| 5 | Walk-forward efficiency | OOS/IS ≥ 0.5 |
| 6 | Parameter sensitivity | ≤ 30% degradation at ±20% params |
| 7 | Monte Carlo (V1.1+) | 95th percentile expectancy > 0 |

### 17.3 Gate Configuration

```yaml
validation_gates:
  min_trades: 100
  min_expectancy: 0.0
  min_profit_factor: 1.0
  max_drawdown_pct: 25.0
  min_walk_forward_efficiency: 0.5
  max_parameter_sensitivity: 0.3
  require_monte_carlo_95pct_positive: true
```

### 17.4 Promotion Protocol

1. Metrics computed (§15) → `ValidateExperiment` runs gate pipeline
2. All gates PASS → eligible for promotion (human approval required)
3. Any gate FAIL → experiment rejected
4. Parity check before MQL5 deployment (FR-PV-01)
5. Promoted config → manifest for Exec Adapter

**Implementation:** M6 · Port `IValidationGate` · Use case `ValidateExperiment`


## 18. Acceptance Criteria

### 18.1 Milestone Test Gate Rules

| Rule | Requirement |
|------|-------------|
| **MT-01** | Each milestone defines **4–7 independent pass/fail tests** (`Mx-T1` … `Mx-Tn`) |
| **MT-02** | Tests verify **only** functionality introduced in that milestone |
| **MT-03** | Milestone **cannot proceed** until all its tests pass |
| **MT-04** | Later milestones **must never break** earlier milestone tests (regression suite) |

**Gate protocol:**

```
Mx development complete
  → COMPLETION CHECKLIST (all 8 PASS — see §18.3)
  → Run Mx-T1…Tn (all PASS)
  → Run regression M0-T1…M(x-1)-Tn (all PASS)
  → Write sign-off → results/milestones/Mx-signoff.yaml
  → Mark Mx COMPLETE → Begin M(x+1)
```

Full test policy: [`MILESTONE-TEST-POLICY.md`](architecture/MILESTONE-TEST-POLICY.md) · Total V1 regression suite: **48 tests** across M0–M8.

### 18.2 Scope Discipline Rules

| Rule | Requirement |
|------|-------------|
| **SD-01** | Features explicitly deferred **must not appear** before their milestone |
| **SD-02** | **No premature optimization** — optimizer code is M5+ only |
| **SD-03** | **No hidden implementation** — all behavior explicit, tested, in deliverables |
| **SD-04** | **No experimental code** on main branch — exploration stays on feature branches |
| **SD-05** | **No placeholder classes** — no `NotImplementedError`, no empty stubs (M0: Protocols only) |
| **SD-06** | **No partial AI modules** — AI/ML code is M15+; AI-readiness = data export only |
| **SD-07** | **No unfinished features** — every merge is complete, wired, tested within milestone scope |

Full policy and deferred feature registry: [`SCOPE-DISCIPLINE.md`](architecture/SCOPE-DISCIPLINE.md)

### 18.3 Milestone Completion Checklist

> **A milestone is complete only if all eight criteria pass.**  
> **If one item fails — the milestone is not complete.**

| # | Criterion | Verifies |
|---|-----------|----------|
| 1 | **Compiles successfully** | Python import/mypy clean; MQL5 compile clean (M7+) |
| 2 | **Passes all milestone tests** | `Mx-T1`…`Tn`, unit, integration, regression, performance |
| 3 | **Documentation updated** | SRS deliverables, formulas, runbooks, README, ADRs current |
| 4 | **Logging implemented** | Structured logging per §08.5 on all new production code |
| 5 | **Error handling implemented** | Result types, error codes per §08.4 — no silent failures |
| 6 | **Architecture review passed** | DEPENDENCY-RULES, SCOPE-DISCIPLINE, CP-01–CP-10, MODULE-DESIGN |
| 7 | **No TODO in production code** | Zero TODO/FIXME/HACK in `research/lpr/`, MQL5 production paths |
| 8 | **No duplicated logic introduced** | Single-brain; no copy-pasted domain logic or parallel engines |

```
ALL 8 PASS  →  Mx COMPLETE  →  unlock M(x+1)
ANY FAIL    →  Mx NOT COMPLETE  →  next milestone LOCKED
```

Full policy, performance targets, sign-off template: [`MILESTONE-ACCEPTANCE-GATE.md`](architecture/MILESTONE-ACCEPTANCE-GATE.md)

### 18.4 Review Checklist

Every PR must answer RC-01–RC-06. See [REVIEW-CHECKLIST.md](architecture/REVIEW-CHECKLIST.md).

### 18.5 V1 Exit Criteria

V1 is complete when:

- [ ] H001 hypothesis documented and implemented in both runtimes
- [ ] Backtest pipeline produces reproducible results
- [ ] Optimization and walk-forward operational
- [ ] Validation gates enforce promotion workflow
- [ ] Parity check passes between research and MQL5
- [ ] EA runs on demo account with decision logging
- [ ] At least one experiment accepted or rejected with statistical evidence
- [ ] All documentation current (SRS, architecture, hypothesis, ADRs, runbooks)


## 19. Milestones

### 19.1 Roadmap Principles

| Principle | Application |
|-----------|-------------|
| **Research over features** | Each milestone answers a research question before adding infrastructure |
| **Independently testable** | Every milestone has explicit pass/fail tests — no dependency on later work to verify |
| **Working version** | Every milestone produces a runnable artifact that delivers value if development stops |
| **Minimize refactoring** | Ports, Clean Architecture rings, and domain modules built correctly upfront — adapters added, not rewritten |
| **Built Once, Extended Forever** | Milestones add capability only — never rewrite core; see [EXTENSIBILITY-CONTRACT.md](architecture/EXTENSIBILITY-CONTRACT.md) |
| **Interface stability** | Port signatures frozen after introducing milestone; breaking changes require ADR |
| **Fail fast** | H001 sub-claims (a → b → c → d) gate progression — stop if core hypothesis fails |
| **Single brain** | Domain logic written once in Python; MQL5 added only when research validates edge |
| **Milestone test gates** | 4–7 pass/fail tests per milestone; all pass before proceed; regression never breaks — see [MILESTONE-TEST-POLICY.md](architecture/MILESTONE-TEST-POLICY.md) |
| **Scope discipline** | Deferred features stay deferred; no stubs, no hidden code, no partial AI — see [SCOPE-DISCIPLINE.md](architecture/SCOPE-DISCIPLINE.md) |
| **Completion checklist** | All 8 criteria must PASS — any fail = milestone NOT COMPLETE — see [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md) |
| **Engineering priority** | Correctness → Reproducibility → Testability → Maintainability → Performance → Profitability — see [ENGINEERING-PRIORITY.md](architecture/ENGINEERING-PRIORITY.md) |
| **Core principles** | CP-01 through CP-10 — see [CORE-PRINCIPLES.md](architecture/CORE-PRINCIPLES.md) |



> Test gates, scope discipline, completion checklist: **§18 Acceptance Criteria**

### 19.2 Milestone Overview

> **Roadmap v3.0 — Evidence-First.** Trading Engine (M4) is blocked until Market Observatory + Research Analytics produce ≥10,000 quality events and answer core Research Questions. See [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md).

```mermaid
flowchart LR
    M0[M0: Bootstrap ✅] --> M1[M1: Foundation Engine]
    M1 --> M2[M2: Market Observatory ⭐]
    M2 --> M3[M3: Research Analytics]
    M3 -->|≥10k events + RQs| M4[M4: Trading Engine]
    M4 --> M5[M5: Optimization]
    M5 --> M6[M6: Production Candidate]
    M6 --> M7[M7: Live Validation]
    M7 --> M8[M8: AI Layer]

    M3 -.->|FAIL evidence| REVISE[Revise hypothesis / zones]
    M4 -.->|BLOCKED| M2
```

| Milestone | Name | Research Focus | Working Version |
|-----------|------|----------------|-----------------|
| **M0** | Framework Bootstrap | Can we validate config and import ports? | ✅ Scaffold + CLI |
| **M1** | Foundation Engine | Are pivot, ADR, zones correct? | Domain engines + unit tests |
| **M2** | **Market Observatory** ⭐ | What does price do at zones? | Event Database + CSV — **no trading** |
| **M3** | Research Analytics | Answer RQ-001–004 | Bounce/break rates by zone, session, ADR, spread |
| **M4** | Trading Engine | Evidence-based limit order edge | Backtest + strategy — **gated by M3** |
| **M5** | Optimization | Stable parameter regions | Random/grid search |
| **M6** | Production Candidate | OOS + walk-forward validation | Promotion gates |
| **M7** | Live Validation | Demo execution parity | MQL5 EA from manifest |
| **M8** | AI Layer | Feature providers, filters | `IFeatureProvider` implementations |

**Estimated duration:** M0–M3 ≈ 4–6 weeks (observation + analytics). M0–M8 ≈ 8–12 weeks.

#### 19.2.1 Roadmap Migration (v2.0 → v3.0)

| v2.0 Milestone | v3.0 Milestone | Notes |
|----------------|----------------|-------|
| M2 H001-a Reversal Study | **M2 Market Observatory** | Expanded — Event Database, bounce/breakout tracking |
| M3 Backtest Engine | **M4 Trading Engine** | Delayed until evidence gate |
| M4 Metrics & Registry | **M3 Analytics** + M4 persistence | Split observe/analyze from trade |
| M8 H001 Verdict | **M6 Production Candidate** | Verdict at validation milestone |
| — | **M8 AI Layer** | New — was V2 scope |

---

### 19.3 M0: Foundation

**Goal:** Establish reproducible project skeleton and hypothesis contract. No trading logic.

**Research question:** None — enables all subsequent research.

**Deliverables:**

| Item | Path |
|------|------|
| Repository scaffold (Clean Architecture folders) | `research/lpr/`, `execution/mql5/`, `schemas/`, `config/` |
| H001 hypothesis document with sub-claims H001-a/b/c/d | `docs/hypotheses/H001-daily-pivot-reversal.md` |
| Experiment config model (Pydantic) | `research/lpr/infrastructure/experiment_config.py` |
| Baseline experiment YAML | `config/experiments/H001-baseline.yaml` |
| Port interface definitions (stubs) | `research/lpr/domain/ports.py` |
| Manifest JSON schema | `schemas/events/session-manifest.schema.json` |
| Composition root skeleton | `research/lpr/cli/composition_root.py` |

**Working version:** CLI command loads experiment YAML, validates via Pydantic, prints config summary.

```bash
lpr validate-config config/experiments/H001-baseline.yaml
# Output: Config valid. hypothesis=H001, symbol=EURUSD, ...
```

**Independent tests (4–7 required — MT-01):** Scope limited to M0 deliverables only (MT-02).

| Test ID | Criterion | Pass Condition |
|---------|-----------|----------------|
| M0-T1 | Config validation | Invalid YAML rejected with explicit error code |
| M0-T2 | Config completeness | All H001 parameters present — no implicit defaults in code |
| M0-T3 | Project import | `from lpr.domain.ports import IStrategy` succeeds |
| M0-T4 | Hypothesis doc | H001-a/b/c/d each have metrics and pass/fail criteria defined |

**Milestone gate:** Completion Checklist (§18.3) ALL PASS + M0-T1–T4 PASS → M0 COMPLETE → M1 unlocked.

**Test scope (MT-02):** Config validation, project scaffold, port stubs, hypothesis doc only — no domain math or backtest.

**Regression (MT-04):** N/A — first milestone.

**Refactoring avoided:** Folder structure matches MODULE-DESIGN rings from day one. Port interfaces defined before implementations — no signature changes later.

**Does NOT include:** Backtest engine, MQL5 code, optimization, database, JSON Schema hierarchy.

---

### 19.4 M1: Foundation Engine

**Goal:** Implement pure domain engines — the permanent computational foundation for Observatory and Trading.

**Research question:** Are pivot, ADR, and liquidity zone values correct and deterministic?

**Deliverables:**

| Module | Responsibility |
|--------|----------------|
| `PivotEngine` | Standard daily pivot from prior H/L/C |
| `ADREngine` | Adaptive ADR with configurable smoothing |
| `LiquidityZoneEngine` | Zone bounds from pivot + ADR fractions |
| Value objects | `Bar`, `DailyContext`, `AdaptiveADR`, `LiquidityZone`, `Price` |
| Unit tests | Table-driven fixtures including edge cases |

**Working version:** Python modules compute pivot, ADR, and zones for any given bar history. CLI prints computed levels for a date range.

```bash
lpr compute-levels --experiment config/experiments/H001-baseline.yaml --date 2024-01-15
# Output: pivot=1.08500, adr=0.0065, upper_zone=[...], lower_zone=[...]
```

**Independent tests (6 tests — domain only, MT-02):**

| Test ID | Criterion | Pass Condition |
|---------|-----------|----------------|
| M1-T1 | Pivot correctness | 30 known H/L/C inputs match hand-calculated pivot |
| M1-T2 | ADR correctness | SMA/EMA/Median outputs match reference implementation |
| M1-T3 | Zone geometry | Zone bounds match formula in `core/formulas/liquidity-zone.md` |
| M1-T4 | Determinism | Identical inputs → identical outputs across 100 runs |
| M1-T5 | Edge cases | Holiday gaps, insufficient history return `Result` error — no crash |
| M1-T6 | No I/O in domain | Static analysis confirms domain modules import no adapter/framework code |

**Milestone gate (MT-03, MT-04):** All M1-T1–T6 pass AND regression M0-T1–T4 pass → M1 COMPLETE → M2 unlocked.

**Test scope (MT-02):** PivotEngine, ADREngine, LiquidityZoneEngine, value objects, domain purity only — no backtest or persistence.

**Regression (MT-04):** M0-T1–T4 must pass unchanged.

**Refactoring avoided:** These modules are final. All future work consumes them via interfaces — never rewrites pivot math.

**Gate:** M1 must pass before M2. Domain errors invalidate all downstream research.

---

### 19.5 M2: Market Observatory ⭐

**Goal:** Observe market behavior at pivot-adjacent zones. **Record events — never enter trades.**

**Research question:** What does price actually do when it touches S1, S2, R1, R2?

**Canonical reference:** [MARKET-OBSERVATORY.md](architecture/MARKET-OBSERVATORY.md) · [EVENT-DATABASE.md](architecture/EVENT-DATABASE.md)

**Deliverables:**

| Item | Description |
|------|-------------|
| `LPR_Observatory.mq5` | MQL5 EA — computes levels, watches price, **no OrderSend** |
| `IMarketObserver` / `IEventRepository` ports | Observation + append-only event store |
| Event schema | `schemas/events/market-event.schema.json` |
| Touch / bounce / breakout tracking | Milestones at +20/+40/+80/+120 pip bounce; +15/+30/+60 pip breakout |
| CSV export | Summary row per touch: Date, Pivot, Zone, ADR, Touch, Max_Bounce, Max_Break, Session |
| Event Database | SQLite adapter — target **80,000+ events** over multi-year observation |

**Daily flow:** Session open → compute Pivot → ADR → zones → wait → on touch record spread/session/ADR → track bounce and breakout → append events.

**Working version:**

```bash
# MQL5 Observatory EA on demo — records events live
# Python export:
lpr export-events --run OBS-20260726 --output results/events/touches.csv
# Output: events=1247, touches=89, csv_path=results/events/touches.csv
```

**Independent tests (MT-02):**

| Test ID | Criterion | Pass Condition |
|---------|-----------|----------------|
| M2-T1 | No trading | Static review — zero OrderSend in Observatory codebase |
| M2-T2 | Touch detection | Synthetic price path — touch event at expected bar |
| M2-T3 | Bounce/breakout math | Known path — max bounce/break pip match hand calculation |
| M2-T4 | Event schema | All events validate against market-event.schema.json |
| M2-T5 | CSV parity | CSV row count = touch event count in database |
| M2-T6 | Reproducibility | Replay observer → identical event stream |

**Milestone gate:** M2-T1–T6 PASS + M0–M1 regression PASS → M2 COMPLETE → M3 unlocked.

**Does NOT include:** Backtest, orders, PnL, optimization, analytics reports.

---

### 19.6 M3: Research Analytics

**Goal:** Python reads Event Database and answers [Research Questions](research/RESEARCH-QUESTIONS.md) RQ-001–RQ-004.

**Research question:** Which zones, sessions, spread levels, and ADR regimes show statistical edge?

**Deliverables:**

| Item | Description |
|------|-------------|
| `AnalyzeEvents` use case | Query Event Database — bounce rate, avg bounce pip, fake break rate |
| Zone report | R1, R2, S1, S2 bounce rates (e.g. R2=81%, S2=84%) |
| Session report | London vs Tokyo — RQ-003 |
| Spread report | Bounce rate by spread bucket — RQ-002 |
| ADR report | Reversal probability by ADR quartile — RQ-004 |
| RQ answer documents | Each RQ closed with Answer + Evidence + Confidence |

**Working version:**

```bash
lpr analyze-events --run OBS-20260726
# Output: R1=62%, S1=58%, R2=81%, S2=84%, avg_bounce=73pip, avg_fake_break=18pip
lpr answer-rq --id RQ-001 --report results/research/RQ-001.md
```

**Evidence-First Gate (M3 → M4):** See [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md)

| Criterion | Threshold |
|-----------|-----------|
| Quality events | ≥ **10,000** |
| Core RQs answered | RQ-001 through RQ-004 |
| Zone analysis | S1, S2, R1, R2 bounce/break documented |

**Milestone gate:** Gate criteria PASS + M3 analytics tests PASS → M3 COMPLETE → **M4 unlocked**.

**Does NOT include:** Trading logic, backtest engine, optimization.

---

### 19.7 M4: Trading Engine

**Goal:** Evidence-based limit order simulation — **only after M3 gate passes.**

**Research question:** Given observed bounce hierarchy (e.g. R2 > R1), do limit orders at evidence-selected zones produce tradable edge?

**Prerequisite:** [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md) — merge blocker if not satisfied.

**Deliverables:** (formerly M3 Backtest + M4 Metrics — combined trading milestone)

| Module | Responsibility |
|--------|----------------|
| `IBacktestSink`, `SimAdapter`, fill models | Bar-by-bar simulation |
| `DailyPivotReversalStrategy` | H001 — zone selection informed by M3 RQ answers |
| `RunBacktest` | Orchestrates backtest |
| `ComputeMetrics`, `SQLiteExperimentRepository` | Metrics + experiment lineage |
| `DecisionRecord` | Audit trail per signal |

**Working version:**

```bash
lpr backtest --experiment config/experiments/H001-baseline.yaml
# Output: trades=127, expectancy=0.12R, experiment_id=EXP-001
```

**Milestone gate:** M4 tests PASS + M0–M3 regression PASS + EFG sign-off → M5 unlocked.

**Does NOT include:** Optimization, live MQL5 orders.

---

### 19.8 M5: Optimization

**Goal:** Find stable parameter regions — not a single peak.

**Research question:** Does a parameter plateau exist where edge is stable, not an overfit spike?

**Deliverables:**

| Module | Responsibility |
|--------|----------------|
| `IOptimizer` port | Optimizer interface |
| `RandomSearchOptimizer` | Random sampling with early stopping |
| `LocalGridOptimizer` | Grid search on reduced space (top cluster from random search) |
| `RunOptimization` use case | Orchestrates search, saves all trials to repository |
| Parameter sensitivity report | Heatmap data for top candidates |

**Working version:** 500-trial random search completes, results ranked in SQLite, top 10 retrievable.

```bash
lpr optimize --experiment config/experiments/H001-baseline.yaml --trials 500
# Output: trials=500, best_expectancy=0.18R, best_experiment_id=EXP-042, top10=[...]
```

**Independent tests:**

| Test ID | Criterion | Pass Condition |
|---------|-----------|----------------|
| M5-T1 | Bounds enforcement | No parameter outside schema min/max evaluated |
| M5-T2 | All trials saved | 500 trials → 500 repository entries |
| M5-T3 | Ranking | Best trial has highest expectancy among trials |
| M5-T4 | Reproducibility | Same seed → identical search sequence |
| M5-T5 | Local grid | Grid search on reduced space completes in < 30 minutes |

**Milestone gate (MT-03):** All M5-T1–T5 PASS + M0–M4 regression PASS → M5 COMPLETE → unlock M6.

**Test scope (MT-02):** IOptimizer implementations, RunOptimization, trial ranking only — no walk-forward or MQL5.

**Regression (MT-04):** M0–M4 all tests must pass unchanged.

**Refactoring avoided:** `IOptimizer` port allows adding Bayesian optimizer (V2.1) without changing `RunOptimization`. All trials in repository — no rework of storage.

**Does NOT include:** Walk-forward, automated promotion, MQL5.

---

### 19.9 M6: Production Candidate

**Goal:** Validate evidence-based strategy survives OOS, walk-forward, and pessimistic fills — H001-d verdict input.

**Research question:** Is the optimized edge robust or overfit?

**Deliverables:**

| Module | Responsibility |
|--------|----------------|
| `IValidationGate` port | Gate interface |
| Gate implementations | `MinTradesGate`, `ExpectancyGate`, `MaxDrawdownGate`, `WalkForwardGate`, `FillSensitivityGate` |
| `ValidateExperiment` use case | Runs gate pipeline on experiment result |
| Walk-forward engine | Rolling IS/OOS windows |
| Fill sensitivity analysis | Penetration / half-penetration / touch comparison |
| Validation report | Gate pass/fail matrix + narrative |

**Working version:** Walk-forward on top 10 candidates from M5. Validation report shows which configs survive.

```bash
lpr validate --experiment EXP-042 --walk-forward
# Output: gates=[PASS, PASS, FAIL, PASS], wf_efficiency=0.62, fill_sensitivity=edge_survives_half_penetration
```

**Independent tests:**

| Test ID | Criterion | Pass Condition |
|---------|-----------|----------------|
| M6-T1 | Gate unit tests | Each gate passes/fails on known inputs |
| M6-T2 | Walk-forward | Known data split produces expected IS/OOS metrics |
| M6-T3 | Fill sensitivity | Edge direction consistent across penetration levels |
| M6-T4 | Overfit detection | Deliberately overfit config FAILS walk-forward gate |
| M6-T5 | H001-d gate | At least one candidate passes all mandatory gates OR all fail (valid research outcome) |

**Milestone gate (MT-03):** All M6-T1–T5 PASS + M0–M5 regression PASS → M6 COMPLETE → unlock M7 (if validation passes).

**H001-d gate:** Accept or reject H001 with full statistical evidence — document in research report.

**Does NOT include:** AI feature models (M8).

---

### 19.10 M7: Live Validation

**Goal:** Prove research translates to demo execution via manifest — infrastructure validation on demo account.

**Research question:** Does demo execution produce fills at manifest prices?

**Deliverables:**

| Module | Responsibility |
|--------|----------------|
| `GenerateManifest` use case (Python) | Computes session levels, writes promoted manifest |
| `ManifestReader` (MQL5) | Parses and validates manifest |
| `MT5BrokerAdapter` (MQL5) | Wraps OrderSend/OrderModify/PositionClose |
| `OrderManager` (MQL5) | Pending order lifecycle |
| `RiskPolicy` + rules (MQL5) | Pre-trade checks |
| `LPR_EA.mq5` | Thin orchestrator — Init, read manifest, delegate |
| Manifest delivery workflow | Documented runbook for VPS deployment |

**Working version:** Demo account receives limit orders at manifest prices. Fills logged.

```bash
# Python (before session):
lpr generate-manifest --experiment EXP-042 --output manifests/session-20260725.json

# MQL5 EA reads manifest on init, places orders
# Log: manifest_checksum=OK, buy_limit=1.0820, sell_limit=1.0880, orders_placed=2
```

**Independent tests:**

| Test ID | Criterion | Pass Condition |
|---------|-----------|----------------|
| M7-T1 | Manifest parity | Manifest prices identical to Python `compute-levels` output |
| M7-T2 | Checksum validation | Tampered manifest rejected by EA — no orders placed |
| M7-T3 | Demo order placement | Orders appear in MT5 terminal at manifest prices |
| M7-T4 | SL/TP set | Stop loss and take profit match manifest values |
| M7-T5 | Order TTL | Expired orders cancelled per manifest TTL |
| M7-T6 | Non-promoted rejected | EA refuses manifest without promoted status |
| M7-T7 | No domain in MQL5 | Static review confirms no PivotEngine/ADREngine in MQL5 codebase |

**Milestone gate (MT-03):** All M7-T1–T7 PASS + M0–M6 regression PASS → M7 COMPLETE → unlock M8.

**Does NOT include:** Automated promotion, AI scoring.

---

### 19.11 M8: AI Layer

**Goal:** Integrate AI and advanced feature extraction **without modifying Domain.**

**Research question:** Do AI-derived features improve filter accuracy or regime detection atop evidence-based strategy?

**Deliverables:**

| Item | Description |
|------|-------------|
| `IFeatureProvider` implementations | Regime classifier, indicator packs — adapter layer only |
| `IFilter` chain | Pre-strategy filtering in Application |
| Feature export pipeline | DecisionRecords + FeatureVectors for training corpus |
| AI integration runbook | Model versioning, reproducibility, no domain ML imports |

**Working version:**

```bash
lpr extract-features --experiment EXP-001 --provider regime-v1
# Output: features_exported=127, provider=regime-v1, path=results/features/
```

**Prerequisite:** M6 production candidate accepted OR explicit platform extension decision.

**Milestone gate:** M8 tests PASS + M0–M7 regression PASS → **V1 platform complete**.

**Does NOT include:** End-to-end autonomous trading AI — filters and features only.

---

### 19.12 Milestone Test Registry Summary (v3.0 — indicative)
| Milestone | Tests (indicative) | Focus |
|-----------|:------------------:|-------|
| M0 | 4+ | Bootstrap |
| M1 | 6 | Foundation Engine |
| M2 | 6 | Market Observatory |
| M3 | 5+ | Research Analytics + EFG gate |
| M4 | 12+ | Trading Engine + metrics |
| M5 | 5 | Optimization |
| M6 | 5 | Production Candidate |
| M7 | 7 | Live Validation |
| M8 | 4+ | AI Layer |

Test IDs will be assigned at each milestone kickoff per [MILESTONE-TEST-POLICY.md](architecture/MILESTONE-TEST-POLICY.md).

Test files: `research/tests/milestones/m{x}/test_m{x}_t{n}_*.py`  
Sign-off records: `results/milestones/M{x}-signoff.yaml`  
Full policy: [MILESTONE-TEST-POLICY.md](architecture/MILESTONE-TEST-POLICY.md)

---

### 19.13 Post-V1 Milestones (Research-Gated)
These milestones begin **only if M8 accepts H001** or if explicit decision to extend platform regardless of H001 outcome.

| Milestone | Name | Prerequisite | Research Focus |
|-----------|------|--------------|----------------|
| **M9** | Robustness Suite | M8 accept | Monte Carlo, bootstrap CI, regime splits |
| **M10** | Multi-Symbol | M8 accept | Does edge generalize beyond EURUSD? |
| **M11** | C++ Core | M8 accept + parity pain | Single computation core, eliminate manifest bridge |
| **M12** | H002 Strategy | M8 accept | Second hypothesis via `IStrategy` plugin — no core rewrite |
| **M13** | Filter Chain | M12 | Incremental filter value measurement vs M8 baseline |
| **M14** | Automated Promotion | M7 stable | Governance automation — not before live proof |
| **M15** | AI Features | M10 + corpus | Regime classifier trained on experiment registry |

**Rule:** No M9–M15 work begins until M8 verdict is documented. Research gates features, not the reverse.

---

### 19.14 Milestone Dependency Matrix
| Milestone | Depends On | Can Parallelize With |
|-----------|------------|---------------------|
| M0 | — | — |
| M1 | M0 | — |
| M2 | M1 | — |
| M3 | M1, M2 (gate pass) | — |
| M4 | M3 | — |
| M5 | M4 | — |
| M6 | M5 | — |
| M7 | M6 (gate pass) | — |
| M8 | M4, M6, M7 | — |

No milestone may be skipped. M2 gate failure triggers hypothesis revision loop (returns to M0 or M1), not M3.

---

### 19.15 Refactoring Prevention Map
Governed by the [Extensibility Contract](architecture/EXTENSIBILITY-CONTRACT.md): **Built Once. Extended Forever.** Milestones may only ADD — never rewrite.

| Built Correctly In | Module / Pattern | Never Rewritten — Only Extended |
|---------------------|------------------|--------------------------------|
| M0 | Port interfaces, folder structure | Add ports, never restructure rings |
| M1 | Domain engines, value objects | Add engines (V2), never change signatures |
| M3 | `IBacktestSink`, `IClock`, `IStrategy` | Swap adapters, not use cases |
| M3 | `DailyPivotReversalStrategy` | H002 adds sibling strategy, does not modify H001 |
| M4 | `ComputeMetrics`, `IExperimentRepository` | Add metrics, swap storage backend |
| M5 | `IOptimizer` | Add optimizers, not change orchestration |
| M6 | `IValidationGate` | Add gates, not change pipeline |
| M7 | Manifest schema, MQL5 adapters | C++ core changes Python internals, not manifest or MQL5 |
| M7 | `LPR_EA.mq5` orchestrator | Stable — only wiring changes |

---

### 19.16 What Each Milestone Explicitly Excludes
Scope discipline (SD-01): **features listed here MUST NOT appear in code before this milestone completes.**

Full deferred feature registry: [SCOPE-DISCIPLINE.md §2](architecture/SCOPE-DISCIPLINE.md#2-deferred-feature-registry)

| Milestone | Excluded (Deferred) |
|-----------|---------------------|
| M0 | Domain logic, backtest, MQL5 |
| M1 | Backtest, data pipeline, MQL5 |
| M2 | Orders, fills, optimization |
| M3 | Persistence, optimization, validation gates |
| M4 | Optimization, walk-forward, MQL5 |
| M5 | Walk-forward, MQL5, promotion |
| M6 | MQL5, automated promotion |
| M7 | Automated manifest delivery, AI, multi-symbol |
| M8 | H002, filters, AI, dashboard |

---

### 19.17 Success Criteria Summary
| Milestone | Minimum Success | Ideal Success |
|-----------|----------------|---------------|
| M0 | Config validates | Hypothesis doc approved |
| M1 | All unit tests pass | Edge case coverage ≥ 90% |
| M2 | Reversal study completes | H001-a gate passed |
| M3 | Backtest produces trades | H001-b fill rate ≥ 20% |
| M4 | Metrics saved to SQLite | H001-c expectancy > 0 (penetration) |
| M5 | 500 trials ranked | Stable parameter plateau found |
| M6 | Walk-forward completes | H001-d gate passed |
| M7 | Demo orders placed | Fills match manifest prices |
| M8 | Reproducible verdict | H001 accepted with demo confirmation |

**Project V1 success** = M8 complete with documented accept or reject verdict.

**Project V1 failure mode** = M2 or M6 gate fails → H001 rejected with evidence → still a successful project outcome.

### 19.18 Updated V1 Exit Criteria
Replaces Section 10.2 with milestone-aligned criteria:

- [ ] M0–M8 all complete with tests passing
- [ ] H001 sub-claims a/b/c/d each have documented results
- [ ] H001 accept or reject verdict published with reproducibility package
- [ ] If accepted: demo account confirms ≥ 5 trades matching research behavior
- [ ] If rejected: evidence documented, hypothesis retired, lessons captured in ADR
- [ ] All port interfaces stable — no breaking changes during V1
- [ ] No God classes introduced (MODULE-DESIGN checklist passed per milestone)
- [ ] Extensibility Contract compliance verified for M0–M8
- [ ] Milestone test policy compliance: 48/48 regression tests pass
- [ ] Completion checklist passed for M0–M8 (all 8 criteria per milestone)
- [ ] Scope discipline compliance verified (SD-01–SD-07)
- [ ] Documentation current (SRS, hypothesis, design decisions, runbooks)

### 19.19 Milestone Extension Compliance
Before marking any milestone complete, the [Extensibility Contract compliance checklist](architecture/EXTENSIBILITY-CONTRACT.md#10-compliance-checklist) must pass:

- All prior milestone tests pass unchanged
- No port signatures, value object fields, or config parameters modified
- New capability added via new module or new port implementation
- Old experiment YAML and manifest v1 artifacts run on current code

---


## 20. Future Extensions

Section 20 describes long-term product evolution. The **actionable development plan** with independently testable milestones is in [§19 Milestones](#19-milestones).

### 20.1 Version Plan (Long-Term)

| Version | Focus | Key Deliverables |
|---------|-------|------------------|
| **V1.0** | H001 validation | Daily Pivot Reversal, research pipeline, MQL5 EA, validation gates |
| **V1.1** | Robustness | Monte Carlo, bootstrap CI, walk-forward, parameter sensitivity |
| **V1.2** | Multi-symbol | Symbol profiles, parallel backtests, symbol-specific optimization |
| **V2.0** | Strategy framework | Strategy plugin system, additional hypotheses (H002+), filter chain |
| **V2.1** | Advanced optimization | Bayesian optimization, multi-objective (Pareto front) |
| **V2.2** | Trend filters | Pluggable `IFilter` implementations (MA, structure breaks) |
| **V3.0** | AI integration | Regime classifier, parameter suggestion, anomaly detection |
| **V3.1** | Portfolio | Multi-symbol risk allocation, correlation-aware sizing |
| **V3.2** | Infrastructure | REST API, web dashboard, real-time monitoring |
| **V4.0** | Platform | Multi-strategy portfolio, automated research loops, CI/CD for strategies |



### 20.2 Extensibility Contract



**Governing principle:** Built Once. Extended Forever.

Full specification: [`docs/architecture/EXTENSIBILITY-CONTRACT.md`](architecture/EXTENSIBILITY-CONTRACT.md)

### 20.3 Core Rules

| Rule | Requirement |
|------|-------------|
| **Never rewrite core architecture** | Domain engines, ports, use cases, value objects, ring structure — extend, do not replace |
| **Additive milestones only** | Each milestone adds modules, implementations, or parameters — never removes or renames |
| **Stable interfaces** | Port signatures frozen after introducing milestone — see [ARCHITECTURE.md §5](architecture/ARCHITECTURE.md#5-port-registry) |
| **Plugin, not patch** | New features implement existing Ports or register in composition root — host modules unchanged |
| **Replaceable implementations** | Swap concretions at composition root — consumers depend on Ports only |
| **Breaking changes** | Require ADR, migration path, deprecation period, architectural justification |
| **Backward compatibility** | Preferred always — old configs, manifests, and experiments must run on new code |

Full architecture: [ARCHITECTURE.md](architecture/ARCHITECTURE.md). Binding contract: [EXTENSIBILITY-CONTRACT.md](architecture/EXTENSIBILITY-CONTRACT.md).

### 20.4 Interface Freeze Policy

Once an interface is **accepted during a milestone**, it becomes **frozen**. Full policy: [`INTERFACE-FREEZE-POLICY.md`](architecture/INTERFACE-FREEZE-POLICY.md).

Future milestones may extend frozen interfaces **only** through:

| Mechanism | Description | Example |
|-----------|-------------|---------|
| **New implementations** | New class implementing frozen Port | `H002MomentumStrategy(IStrategy)` |
| **Optional methods** | Optional fields, default virtual methods, sibling Ports | `IFilter` port; `OrderIntent.metadata = {}` |
| **Adapters** | Translate between Port and foreign API | `NautilusTraderAdapter(IBacktestSink)` |
| **Decorators** | Wrap inner implementation, add cross-cutting behavior | `LoggingStrategyDecorator(IStrategy)` |

**Never modify existing contracts unless absolutely necessary** — requires breaking change ADR with all four mechanisms explicitly rejected.

### 20.5 Core vs Extension

| Core (Immutable) | Extension (Additive) |
|------------------|----------------------|
| `PivotEngine`, `ADREngine`, `LiquidityZoneEngine` | New strategies (`H002Strategy`) |
| Port interfaces (`IStrategy`, `IBacktestSink`, etc.) | New port implementations |
| Use cases (`RunBacktest`, `ValidateExperiment`) | New use cases (`RunMonteCarlo`) |
| Value objects (`OrderIntent`, `Bar`, etc.) | Optional fields with defaults |
| Manifest schema v1 fields | Manifest v1.1 additive fields |
| Clean Architecture rings | New adapters, gates, optimizers |

### 20.6 Breaking Change Protocol

Breaking changes permitted only when extension is insufficient AND:

1. ADR document approved (`docs/adr/`)
2. Migration path defined for all affected artifacts
3. Minimum one milestone deprecation period
4. Rollback plan documented

### 20.7 Required Compatibility Tests

| Test | When |
|------|------|
| Prior milestone regression suite | Every commit |
| Golden config (M0 baseline YAML) | Every commit |
| Golden manifest (v1) | M7+ every commit |
| Golden backtest fixture (M3) | Every commit |
| SQLite additive migration | M4+ schema changes |

---



> **Development plan:** §19 Milestones (M0–M8)

## Appendix A: Glossary

| Term | Definition |
|------|------------|
| ADR | Average Daily Range — mean of daily High-Low ranges |
| Adaptive ADR | ADR with configurable window, smoothing, and adaptation rules |
| DecisionRecord | Structured audit log explaining why a signal was generated |
| Experiment Registry | Persistent store of all research runs with full lineage |
| H001 | Hypothesis 001: Daily Pivot Reversal |
| Liquidity Zone | Price band derived from pivot and ADR where limit orders are placed |
| Parity | Equivalence of outputs between research and MQL5 runtimes |
| Pivot Point | `(Prior High + Prior Low + Prior Close) / 3` |
| Promotion | Elevating an experiment config to live-eligible status |
| Validation Gate | Statistical threshold that must pass before promotion |

## Appendix B: Referenced Documents

| Document | Path | Status |
|----------|------|--------|
| **Mission** | **`docs/MISSION.md`** | **Binding** |
| **Core Principles** | **`docs/architecture/CORE-PRINCIPLES.md`** | **Binding** |
| **Never Rules** | **`docs/architecture/NEVER-RULES.md`** | **Binding** |
| **Review Checklist** | **`docs/architecture/REVIEW-CHECKLIST.md`** | **Binding** |
| **Research Questions** | **`docs/research/RESEARCH-QUESTIONS.md`** | **Binding** |
| **Evidence-First Gate** | **`docs/architecture/EVIDENCE-FIRST-GATE.md`** | **Binding** |
| **Market Observatory** | **`docs/architecture/MARKET-OBSERVATORY.md`** | **Binding** |
| **Event Database** | **`docs/architecture/EVENT-DATABASE.md`** | **Binding** |
| **Roadmap v3.0** | **`docs/ROADMAP.md`** | **Binding** |
| **Decision Log Policy** | **`docs/architecture/DECISION-LOG-POLICY.md`** | **Binding** |
| **Strategy Decision Log** | **`docs/decisions/`** | **Binding (Approved entries)** |
| Design Decisions Record | `docs/architecture/DESIGN-DECISIONS.md` | Draft |
| **System Architecture** | **`docs/architecture/ARCHITECTURE.md`** | **Binding** |
| **Interface Freeze Policy** | **`docs/architecture/INTERFACE-FREEZE-POLICY.md`** | **Binding** |
| **Dependency Rules** | **`docs/architecture/DEPENDENCY-RULES.md`** | **Binding** |
| **Milestone Test Policy** | **`docs/architecture/MILESTONE-TEST-POLICY.md`** | **Binding** |
| **Scope Discipline Policy** | **`docs/architecture/SCOPE-DISCIPLINE.md`** | **Binding** |
| **Milestone Acceptance Gate** | **`docs/architecture/MILESTONE-ACCEPTANCE-GATE.md`** | **Binding** |
| **Engineering Priority Order** | **`docs/architecture/ENGINEERING-PRIORITY.md`** | **Binding** |
| **ADR Policy** | **`docs/architecture/ADR-POLICY.md`** | **Binding** |
| **Architecture Decision Records** | **`docs/adr/`** | **Binding (Accepted ADRs)** |
| Extensibility Contract | `docs/architecture/EXTENSIBILITY-CONTRACT.md` | Binding |
| Module Design & SOLID | `docs/architecture/MODULE-DESIGN.md` | Draft |
| Architecture Review | `docs/architecture/ARCHITECTURE-REVIEW.md` | Draft |
| Hypothesis H001 | `docs/hypotheses/H001-daily-pivot-reversal.md` | Planned |
| Parameter Schema | `schemas/parameters/lpr-v1.schema.json` | Planned |
| Strategy Specification | `schemas/strategy/daily-pivot-reversal.v1.yaml` | Planned |
| Decision Record Schema | `schemas/events/decision-record.schema.json` | Planned |

## Appendix C: Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-25 | LPR Architecture Team | Initial SRS release |
| 1.1.0 | 2026-07-25 | LPR Architecture Team | Added Section 21 (Design Decision Standards); linked to DESIGN-DECISIONS.md |
| 1.2.0 | 2026-07-25 | LPR Architecture Team | Added Section 22 (Module Design & SOLID); linked to MODULE-DESIGN.md |
| 1.3.0 | 2026-07-25 | LPR Architecture Team | Added Section 23 (Project Development Roadmap) with milestones M0–M8 |
| 1.4.0 | 2026-07-25 | LPR Architecture Team | Added Section 24 (Extensibility Contract); linked EXTENSIBILITY-CONTRACT.md |
| 1.5.0 | 2026-07-25 | LPR Architecture Team | Section 7 updated — four pillars, Single-Brain Dual-Adapter; linked ARCHITECTURE.md |
| 1.6.0 | 2026-07-25 | LPR Architecture Team | Section 24.2 — Interface Freeze Policy; linked INTERFACE-FREEZE-POLICY.md |
| 1.7.0 | 2026-07-25 | LPR Architecture Team | Section 7 — dependency rules; linked DEPENDENCY-RULES.md |
| 1.8.0 | 2026-07-25 | LPR Architecture Team | Section 23.1.1, 23.10 — milestone test policy; linked MILESTONE-TEST-POLICY.md |
| 1.9.0 | 2026-07-26 | LPR Architecture Team | Section 23.1.2 — scope discipline rules; linked SCOPE-DISCIPLINE.md |
| 1.10.0 | 2026-07-26 | LPR Architecture Team | Section 23.1.3 — Milestone Acceptance Gate; linked MILESTONE-ACCEPTANCE-GATE.md |
| 1.11.0 | 2026-07-26 | LPR Architecture Team | Section 21.4 — ADR format; linked ADR-POLICY.md; ADR-001 Clean Architecture |
| 1.12.0 | 2026-07-26 | LPR Architecture Team | Section 4.2 — Engineering Priority Order; linked ENGINEERING-PRIORITY.md |
| 1.13.0 | 2026-07-26 | LPR Architecture Team | Section 2.1 — Mission; linked MISSION.md |
| 1.14.0 | 2026-07-26 | LPR Architecture Team | Section 4.1 — Core Principles CP-01–CP-10; linked CORE-PRINCIPLES.md |
| 1.15.0 | 2026-07-26 | LPR Architecture Team | Section 23.1.3 — revised milestone completion checklist (8 criteria) |
| 1.16.0 | 2026-07-26 | LPR Architecture Team | Section 13.1.1 — Never Rules NV-01–NV-06; linked NEVER-RULES.md |
| 1.17.0 | 2026-07-26 | LPR Architecture Team | Section 13.1.2 — Review Checklist RC-01–RC-06; linked REVIEW-CHECKLIST.md |
| 2.0.0 | 2026-07-26 | LPR Architecture Team | Major restructure — 20-section layout (§01–§20) |
| 2.0.1 | 2026-07-26 | LPR Architecture Team | Anchor normalization — consistent §NN.M subsection numbering |
| 2.0.2 | 2026-07-26 | LPR Architecture Team | Risk Register; §03.4 + §08.1 linked RISK-REGISTER.md |
| 2.0.3 | 2026-07-26 | LPR Architecture Team | Decision Log; §03.5 + §08.2.6; DECISION-014 example |
| 3.0.0 | 2026-07-26 | LPR Architecture Team | Evidence-First roadmap — M2 Market Observatory, M3 Analytics, EFG gate, RQ registry |

---

*End of Software Requirements Specification*
