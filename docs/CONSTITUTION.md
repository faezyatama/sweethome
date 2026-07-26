# LPR Quant Platform — Project Constitution

| Field | Value |
|-------|-------|
| **Document ID** | LPR-CONSTITUTION-001 |
| **Version** | 1.0.0 |
| **Status** | **Supreme Authority — Binding** |
| **Effective Date** | 2026-07-26 |
| **Ratification** | CTO / Architecture Team |
| **Amendment** | Requires Constitution version bump + formal approval (see §Amendment Protocol) |
| **Agent OS** | [MASTER_PROMPT.md](../MASTER_PROMPT.md) — read before every agent task |
| **AI Team** | [AI_TEAM_CHARTER.md](AI_TEAM_CHARTER.md) — roles, RACI, workflow |

---

## Preamble

This Constitution is the **highest authority** of the Liquidity Pivot Reversal (LPR) Quant Platform.

Every architecture decision, implementation, optimization, experiment, research activity, and feature development **must comply** with this document.

If any request, milestone plan, pull request, or executive directive conflicts with this Constitution, **the Constitution wins**.

This project is engineered for **decades of maintainability**, not quarters of velocity. We optimize for:

**Correctness · Reproducibility · Maintainability · Research · Statistics · Scalability · Clean Architecture**

We **never** optimize for short-term development speed at the expense of these values.

---

## Authority Hierarchy

```
┌─────────────────────────────────────────────────────────────┐
│  CONSTITUTION (this document)          ← supreme authority  │
├─────────────────────────────────────────────────────────────┤
│  MASTER_PROMPT.md                      ← agent operating OS │
├─────────────────────────────────────────────────────────────┤
│  Mission · Core Principles · Never Rules                    │
├─────────────────────────────────────────────────────────────┤
│  Engineering Priority Order · Evidence-First Gate           │
├─────────────────────────────────────────────────────────────┤
│  Architecture Policies (ADR, Dependency, Interface Freeze)  │
├─────────────────────────────────────────────────────────────┤
│  Milestone Policies · Research Registry · Risk Register     │
├─────────────────────────────────────────────────────────────┤
│  SRS · Roadmap · Hypotheses · Research Questions            │
├─────────────────────────────────────────────────────────────┤
│  Implementation (code, configs, experiments)                │
└─────────────────────────────────────────────────────────────┘
```

Lower documents may ** elaborate** but may **not contradict** this Constitution.

---

## Table of Contents

1. [Mission](#1-mission)
2. [Vision](#2-vision)
3. [Engineering Principles](#3-engineering-principles)
4. [Research Principles](#4-research-principles)
5. [Architecture Principles](#5-architecture-principles)
6. [Development Principles](#6-development-principles)
7. [Quality Principles](#7-quality-principles)
8. [Testing Principles](#8-testing-principles)
9. [Documentation Principles](#9-documentation-principles)
10. [Validation Principles](#10-validation-principles)
11. [Optimization Principles](#11-optimization-principles)
12. [Versioning Principles](#12-versioning-principles)
13. [Git Workflow](#13-git-workflow)
14. [Branch Policy](#14-branch-policy)
15. [Code Review Policy](#15-code-review-policy)
16. [Definition of Ready](#16-definition-of-ready)
17. [Definition of Done](#17-definition-of-done)
18. [Acceptance Criteria](#18-acceptance-criteria)
19. [Refactoring Prevention Rules](#19-refactoring-prevention-rules)
20. [Milestone Governance](#20-milestone-governance)
21. [Experiment Governance](#21-experiment-governance)
22. [Architecture Decision Records](#22-architecture-decision-records)
23. [Coding Standards](#23-coding-standards)
24. [Dependency Rules](#24-dependency-rules)
25. [Risk Register](#25-risk-register)
26. [Technical Debt Policy](#26-technical-debt-policy)
27. [Future AI Integration Rules](#27-future-ai-integration-rules)
28. [Platform Independence Rules](#28-platform-independence-rules)
29. [Performance Rules](#29-performance-rules)
30. [Long-Term Maintenance Policy](#30-long-term-maintenance-policy)

---

## 1. Mission

> **Develop a statistically validated quantitative trading framework whose decisions are explainable, reproducible, measurable, and continuously improvable through research.**

The mission is **permanent**. It does not change with market conditions, milestones, or profitability.

**We are not optimizing for short-term profit.** Profitability is evaluated **last** — only after correctness, reproducibility, testability, maintainability, and performance are satisfied.

**Mission success includes honest falsification.** Rejecting a hypothesis with evidence is success, not failure.

**Reference:** [MISSION.md](MISSION.md)

---

## 2. Vision

> **A multi-hypothesis, multi-asset, multi-platform quantitative research and execution platform that survives platform changes, broker changes, and team changes without architectural rewrites.**

| Horizon | Target |
|---------|--------|
| **V1** | Validate or falsify H001 (Daily Pivot Reversal) with full audit trail |
| **V2+** | Multiple hypotheses, multiple brokers, alternative execution platforms |
| **10-year** | 100+ strategies, replaceable adapters, stable Domain layer untouched for years |

The vision evolves. The mission does not.

**Reference:** [SRS.md §01](SRS.md#01-vision) · [LONGEVITY-PRINCIPLES.md](architecture/LONGEVITY-PRINCIPLES.md)

---

## 3. Engineering Principles

The **Engineering Priority Order** is binding. When priorities conflict, the higher tier wins automatically:

```
1. Correctness          ← never trade away
2. Reproducibility
3. Testability
4. Maintainability
5. Performance
6. Profitability        ← earned only after 1–5
```

The **Ten Core Principles** (CP-01–CP-10) govern every design choice:

1. Research before implementation
2. Every hypothesis must be testable
3. Every parameter must be configurable
4. Every feature must have measurable value
5. Domain logic must remain platform independent
6. No magic numbers
7. No hidden assumptions
8. Backtests must be reproducible
9. Architecture must evolve without rewrites
10. Simplicity is preferred over complexity

**Never Rules** (NV-01–NV-06) are absolute — no ADR may authorize them:

- Never hardcode values
- Never duplicate logic
- Never access MT5 APIs from Domain
- Never create God Classes
- Never mix business logic with execution logic
- Never ignore compiler warnings

**Reference:** [ENGINEERING-PRIORITY.md](architecture/ENGINEERING-PRIORITY.md) · [CORE-PRINCIPLES.md](architecture/CORE-PRINCIPLES.md) · [NEVER-RULES.md](architecture/NEVER-RULES.md)

---

## 4. Research Principles

> **The market is observed. The strategy adapts to evidence — never the reverse.**

| Principle | Rule |
|-----------|------|
| **Observe before trade** | Market Observatory (M2) precedes Trading Engine (M4) |
| **Statistics before promotion** | Validation gates precede live capital |
| **Evidence before parameters** | Parameter changes require Decision Log entry with evidence |
| **Questions before code** | Every research activity maps to a documented RQ or hypothesis sub-claim |
| **Sample before conclusion** | Research Quality Gate: minimum 1,000 quality events per RID before trusting conclusions |
| **Consistency before trust** | Year-by-year breakdown required; multi-broker comparison when configured |
| **Falsifiability** | Every hypothesis defines explicit reject conditions |

**Evidence-First Gate (M3 → M4):** Trading Engine is blocked until ≥10,000 quality events and RQ-001–004 are answered.

**Reference:** [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md) · [RESEARCH-QUESTIONS.md](research/RESEARCH-QUESTIONS.md) · [RESEARCH-REGISTRY.md](research/RESEARCH-REGISTRY.md)

---

## 5. Architecture Principles

> **Design for replacement, not permanence. The Domain layer must remain untouched for years.**

| Principle | Implementation |
|-----------|----------------|
| **Clean Architecture** | Domain → Application → Adapters; dependencies point inward |
| **Ports and adapters** | All I/O behind interfaces; swap without touching Domain |
| **Built Once, Extended Forever** | New capability = new module + registry entry, not edit existing |
| **Single brain** | Python Domain is authoritative; execution runtimes read manifests |
| **Interface freeze** | Frozen ports require Accepted ADR for breaking changes |
| **Additive milestones** | Host use cases frozen after introducing milestone |
| **No God classes** | SRP enforced; ≤400 lines Python; ≤3 mocks per unit test |

**Reference:** [ADR-001](adr/ADR-001-clean-architecture.md) · [ARCHITECTURE.md](architecture/ARCHITECTURE.md) · [EXTENSIBILITY-CONTRACT.md](architecture/EXTENSIBILITY-CONTRACT.md) · [INTERFACE-FREEZE-POLICY.md](architecture/INTERFACE-FREEZE-POLICY.md)

---

## 6. Development Principles

| Rule | Requirement |
|------|-------------|
| **Milestone scope only** | Work on main aligns with current milestone deliverables |
| **No scope creep** | Features not in milestone SRS deliverables are deferred |
| **No trading before evidence** | No `OrderSend`, no PnL engine, no optimization in M2/M3 |
| **Composition root wiring** | Dependencies injected at CLI/composition root — no hidden singletons |
| **Result types** | Domain and application return `Result[T, Error]` — no sentinel values |
| **Config over code** | Tunable values in YAML/schema — not source literals |
| **One change, one purpose** | PRs are focused; unrelated refactors rejected |
| **Working version always** | Every milestone leaves a runnable, testable system |

**Reference:** [SCOPE-DISCIPLINE.md](architecture/SCOPE-DISCIPLINE.md) · [MODULE-DESIGN.md](architecture/MODULE-DESIGN.md)

---

## 7. Quality Principles

Quality is **defined by gates**, not by opinion.

| Gate | Standard |
|------|----------|
| **Compile gate** | Zero errors; zero warnings (NV-06) |
| **Test gate** | All milestone + regression tests pass |
| **Architecture gate** | Dependency rules, CP-01–CP-10, NV-01–NV-06 verified |
| **Documentation gate** | Docs match merged code |
| **Research gate** | Quality events, sample size, year consistency |
| **Milestone gate** | All 8 completion criteria PASS |

**Partial quality is not quality.** 7 of 8 criteria = NOT COMPLETE.

**Reference:** [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md)

---

## 8. Testing Principles

| Principle | Rule |
|-----------|------|
| **Testability precedes velocity** | Untested code does not merge |
| **Milestone tests** | Every milestone delivers 4–7 scoped pass/fail tests |
| **Regression never weakens** | Prior milestone tests must pass unchanged |
| **Golden fixtures** | Formula outputs pinned; change requires ADR |
| **Determinism tests** | Identical inputs → identical outputs |
| **Isolation** | Domain tests run without MT5, network, or live broker |
| **Honest tests** | Tests are not weakened to greenwash CI |
| **Performance subordinate** | Benchmarks must not pass by removing tests or audit trails |

**Reference:** [MILESTONE-TEST-POLICY.md](architecture/MILESTONE-TEST-POLICY.md)

---

## 9. Documentation Principles

| Rule | Requirement |
|------|-------------|
| **No code without docs** | New modules, CLI commands, ports documented before milestone sign-off |
| **Docs match reality** | Documentation drift is a merge blocker |
| **Formulas documented** | Domain math in `core/formulas/` with golden fixtures |
| **Decisions recorded** | Architecture → ADR; parameters → Decision Log |
| **Reproduce commands** | Every published result includes reproduction instructions |
| **Living registry** | Research IDs, experiments, risks maintained as first-class documents |
| **Hierarchy respected** | Constitution > Mission > Policies > SRS > Code |

Documents are **contracts**, not afterthoughts.

---

## 10. Validation Principles

> **Promotion requires proof, not promise.**

| Stage | Validation Required |
|-------|---------------------|
| **M2 observation** | Event schema valid; deterministic replay; no trading code |
| **M3 analytics** | RQ answers with statistics, sample size, confidence |
| **M4 backtest** | Reproducible fills; penetration-fill default; min trades gate |
| **M5 optimization** | Holdout never touched; seed pinned; walk-forward planned |
| **M6 production candidate** | Walk-forward efficiency; parameter stability ±20%; validation pipeline |
| **M7 live** | Demo validation; spread log vs assumption; zero unvalidated orders |
| **M8 verdict** | H001 accept/reject with full evidence chain |

**Validation gates are merge blockers.** High Sharpe does not override failed reproducibility.

**Reference:** [SRS.md §17](SRS.md#17-validation-pipeline) · [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md)

---

## 11. Optimization Principles

> **Optimize parameters only after the pipeline is correct and reproducible.**

| Rule | Requirement |
|------|-------------|
| **Order of operations** | Correctness → Reproducibility → Validation → Optimization → Profitability |
| **No premature optimization** | Performance work after milestone tests pass |
| **No profit-first tuning** | Parameter search blocked until evidence gate passes |
| **Holdout sacred** | 20% holdout never used in optimization |
| **Sensitivity required** | ±20% parameter stability check before promotion |
| **Optimization recorded** | Every optimization run in experiment registry with lineage |
| **Optimization ≠ research** | Optimization finds best params within valid space; research validates the space |

**Reference:** [ENGINEERING-PRIORITY.md §4.4](architecture/ENGINEERING-PRIORITY.md#44-optimization--promotion)

---

## 12. Versioning Principles

| Artifact | Version Scheme | Rule |
|----------|----------------|------|
| **Constitution** | Semver major | Immutable unless formal amendment |
| **SRS** | Semver | Breaking scope changes bump minor/major |
| **Policies** | Semver | Document ID + version in header |
| **ADR** | Sequential ADR-XXX | Accepted ADRs immutable; supersede with new ADR |
| **Decision Log** | DECISION-XXX | Append-only; never delete |
| **Research ID** | RID-XXX | Append-only registry |
| **Hypothesis** | H001, H002… | Version in hypothesis doc |
| **Python package** | Semver PEP 440 | Tag releases at milestone completion |
| **Data** | `data_version` string | Pinned to every experiment and RID |
| **Engine** | `engine_version` | Recorded in every RID |

**Rule:** Every published result states: git commit, data version, experiment/RID, engine version, random seed.

---

## 13. Git Workflow

```
main          ← protected; milestone-complete code only
  ↑
feature/*     ← one milestone deliverable or one RID per branch
  ↑
local dev     ← never commit secrets; never force-push main
```

| Rule | Requirement |
|------|-------------|
| **Protected main** | Direct push prohibited |
| **PR required** | All merges via pull request |
| **CI green** | All checks pass before merge |
| **Sign-off committed** | Milestone sign-off YAML in merge commit |
| **Atomic commits** | Logical units; no "WIP" on main |
| **No secrets in git** | `.env`, credentials, API keys gitignored |
| **Reproducible tags** | `milestone/Mx-complete` at milestone sign-off |
| **Lineage in commits** | Reference RID, ADR, or milestone in commit message |

---

## 14. Branch Policy

| Branch Type | Naming | Lifetime | Merge Target |
|-------------|--------|----------|--------------|
| **main** | `main` | Permanent | — |
| **Feature** | `feature/m{x}-{short-desc}` | Delete after merge | `main` |
| **Research** | `research/rid-{xxx}-{short-desc}` | Delete after RID complete | `main` |
| **Hotfix** | `hotfix/{issue-id}-{desc}` | Delete after merge | `main` |
| **Experiment** | Never on shared branches | Local or tagged artifact | Results exported, not merged raw |

**Rules:**

- One primary purpose per branch
- No long-lived divergent branches (>2 weeks without merge plan)
- Milestone M(x+1) work does not begin on `main` until Mx sign-off merged
- Research branches must tag events with RID before export

---

## 15. Code Review Policy

Every PR requires **architecture review approval** before merge.

### Reviewer Obligations

| Check | Source |
|-------|--------|
| Constitution compliance | This document |
| Core Principles CP-01–CP-10 | [CORE-PRINCIPLES.md](architecture/CORE-PRINCIPLES.md) |
| Never Rules NV-01–NV-06 | [NEVER-RULES.md](architecture/NEVER-RULES.md) |
| Dependency rules | [DEPENDENCY-RULES.md](architecture/DEPENDENCY-RULES.md) |
| Scope discipline | Current milestone deliverables only |
| Test coverage | New behavior has tests; regression passes |
| Documentation | Updated if public surface changed |
| ADR | Accepted ADR exists for architectural decisions |
| Risk register | New risks documented if discovered |

### Review Checklist

All six items of [REVIEW-CHECKLIST.md](architecture/REVIEW-CHECKLIST.md) (RC-01–RC-06) must be completed in PR description.

**Automatic reject:** Trading code in M2/M3 PR; hardcoded parameters; domain imports adapter; TODO in production code; tests removed or weakened; Constitution violation.

---

## 16. Definition of Ready

Work may enter development only when **all** Ready criteria are met:

| # | Criterion |
|---|-----------|
| R-01 | Mapped to current milestone deliverable or registered RID |
| R-02 | Research question or hypothesis sub-claim documented |
| R-03 | Pass/fail acceptance criteria defined |
| R-04 | No conflict with Constitution, Evidence-First Gate, or frozen ports |
| R-05 | Required ADRs in **Accepted** state (if architectural) |
| R-06 | Dependencies and ports identified; no new God class design |
| R-07 | Test plan sketched (unit + integration scope) |
| R-08 | Risk register checked for applicable RR-XXX entries |

**Not Ready examples:** "Build optimizer because backtest looks good"; "Add live trading to finish M2 faster"; "Skip ADR to ship this week".

---

## 17. Definition of Done

Work is **Done** only when **all** criteria are met:

| # | Criterion |
|---|-----------|
| D-01 | Implements exactly the Ready scope — no more, no less |
| D-02 | All new and regression tests pass |
| D-03 | mypy + Ruff clean on touched production paths |
| D-04 | MQL5 compile clean if MQL5 touched (M7+) |
| D-05 | Structured logging and Result-based error handling on new paths |
| D-06 | Documentation updated |
| D-07 | No TODO/FIXME/HACK in production code |
| D-08 | No duplicated logic introduced |
| D-09 | Architecture review approved |
| D-10 | CI green |
| D-11 | Experiment/RID lineage recorded if research output produced |

**Done ≠ merged.** Merge additionally requires milestone gate compliance when on critical path.

---

## 18. Acceptance Criteria

Acceptance operates at three levels:

### 18.1 Pull Request Acceptance

- Code review approved (§15)
- Definition of Done met (§17)
- CI green

### 18.2 Milestone Acceptance

All **8 completion criteria** PASS — see [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md):

1. Compiles successfully
2. Passes all milestone tests
3. Documentation updated
4. Logging implemented
5. Error handling implemented
6. Architecture review passed
7. No TODO in production code
8. No duplicated logic introduced

### 18.3 Hypothesis Acceptance (H001)

| Sub-claim | Acceptance requires |
|-----------|---------------------|
| H001-a | Statistically significant reversal rate at zones |
| H001-b | Limit order fill rate within bounds |
| H001-c | Positive expectancy after friction |
| H001-d | Walk-forward efficiency ≥ threshold |

**Hypothesis rejection is valid acceptance** if evidence supports falsification.

---

## 19. Refactoring Prevention Rules

> **The best refactor is the one that never needs to happen.**

Refactoring is **not** a default activity. It is permitted only under strict conditions.

| Rule | Requirement |
|------|-------------|
| **RP-01 No speculative refactor** | No "cleanup while we're here" without tracked cause |
| **RP-02 Milestone boundary** | Large refactors only at milestone boundaries with ADR |
| **RP-03 Test-first** | Regression suite green before and after |
| **RP-04 Scope limit** | Refactor PR contains refactor only — no feature mix |
| **RP-05 Port preservation** | Refactor must not break frozen contracts without ADR |
| **RP-06 Measure need** | God class, duplication, or failed architecture review are valid triggers |
| **RP-07 No rewrite** | Replace via new adapter/module — not wholesale rewrite |
| **RP-08 Document** | ADR required if refactor changes module boundaries |

**Prohibited:** Rewriting Domain to "simplify" M4; merging modules to reduce file count; deleting tests to enable refactor.

---

## 20. Milestone Governance

Milestones are **sequential gates**, not parallel workstreams.

```
M0 Bootstrap → M1 Foundation → M2 Observatory → M3 Analytics
    → [Evidence Gate] → M4 Trading → M5 Optimization → M6 Validation
    → M7 Live → M8 AI Layer
```

| Rule | Requirement |
|------|-------------|
| **MG-01 Sequential unlock** | M(x+1) locked until Mx sign-off on `main` |
| **MG-02 Working version** | Each milestone produces runnable, tested artifact |
| **MG-03 Sign-off required** | `results/milestones/Mx-signoff.yaml` committed |
| **MG-04 No skip** | Evidence Gate cannot be bypassed |
| **MG-05 Scope frozen** | Milestone deliverables defined in SRS §19 — changes require ADR |
| **MG-06 Regression sacred** | Prior milestone tests count only increases |
| **MG-07 Honest status** | NOT_COMPLETE is valid; false COMPLETE is prohibited |

**Reference:** [ROADMAP.md](ROADMAP.md) · [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md)

---

## 21. Experiment Governance

Every research and trading experiment is governed by lineage.

### 21.1 Research ID (RID)

| Field | Required |
|-------|----------|
| `research_id` | RID-XXX |
| Objective, hypothesis, symbol, period | Yes |
| `engine_version`, status | Yes |
| Linked experiment config | Yes |
| Quality gate config | Yes |

All events, zone records, and analyses reference `research_id`.

### 21.2 Experiment Registry

| Registry | Purpose |
|----------|---------|
| `config/research/registry.yaml` | Master RID index |
| `config/research/experiments/RID-XXX.yaml` | RID definitions |
| `IExperimentRepository` | Trading experiment lineage (M4+) |
| `results/research/RID-XXX/` | Exported observation artifacts |

### 21.3 Research Quality Gate

| Rule | Default |
|------|---------|
| Minimum quality events | 1,000 |
| Year breakdown | Required |
| Multi-broker | When configured in RID |
| Conclusions blocked | Until gate PASS |

**Rule:** Parameter changes produce new RID or updated Decision Log entry — never silent drift.

**Reference:** [RESEARCH-REGISTRY.md](research/RESEARCH-REGISTRY.md)

---

## 22. Architecture Decision Records

> **No ADR → decision is not binding.**

| Write ADR | Write Decision Log |
|-----------|-------------------|
| Architecture, ports, topology | Strategy parameter values |
| Breaking interface changes | Promotion tuning |
| Fill model, session boundary | Default/bound changes with evidence |

ADR lifecycle: `Proposed → Accepted → Deprecated → Superseded`

**Implementation of Proposed ADRs is prohibited.**

**Reference:** [ADR-POLICY.md](architecture/ADR-POLICY.md) · [docs/adr/](adr/)

---

## 23. Coding Standards

| Standard | Rule |
|----------|------|
| **Language** | Python 3.11+ (research), MQL5 (execution adapters) |
| **Typing** | Type hints on all public functions; mypy strict on domain/application |
| **Linting** | Ruff zero errors on `research/lpr/` |
| **Formatting** | Consistent with project defaults; no style-only mega-PRs |
| **Naming** | `snake_case` Python; domain language in value objects |
| **File size** | ≤400 lines Python production modules |
| **Function size** | ≤50 lines; extract when exceeded |
| **Comments** | Explain non-obvious business logic only — code should be self-documenting |
| **Error codes** | Registered prefixes: `CFG-`, `DAT-`, `DOM-`, `EXE-`, etc. |
| **Magic numbers** | Prohibited (NV-01) |
| **MQL5** | Zero warnings on LPR includes (NV-06) |

**Reference:** [SRS.md §08.3](SRS.md#083-coding-standards) · [NEVER-RULES.md](architecture/NEVER-RULES.md)

---

## 24. Dependency Rules

```
Domain        →  nothing external (no I/O, no platform, no ML)
Application   →  Domain only
Adapters      →  Application + Domain ports
CLI           →  Composition root wires all
```

**Domain forbidden imports:** MT5, MQL5, SQLite, Parquet, CSV parsers, HTTP, Telegram, UI, broker SDKs, ML libraries.

**Violation is automatic merge blocker.**

**Reference:** [DEPENDENCY-RULES.md](architecture/DEPENDENCY-RULES.md)

---

## 25. Risk Register

> **Every known risk MUST be recorded from day one.**

| Requirement | Rule |
|-------------|------|
| **Registration** | New risks added to [RISK-REGISTER.md](RISK-REGISTER.md) |
| **Mitigation mapping** | Every RR-XXX maps to parameter, gate, test, or ADR |
| **Review** | Risk register reviewed at every milestone architecture gate |
| **Open status** | Open risks are not ignored — they are tracked |
| **Silent risks** | Undocumented foreseeable risks are merge blockers at M6+ |

Current register: RR-001 through RR-010 (spread, zone geometry, overfitting, broker data, fill model, research-execution drift, sample size, session boundary, regime change).

---

## 26. Technical Debt Policy

> **Technical debt is a loan against future correctness. Default: do not borrow.**

| Category | Policy |
|----------|--------|
| **Permitted debt** | None on Domain; none on frozen ports |
| **Tracked debt** | If unavoidable, GitHub issue + milestone target + ADR |
| **Repayment trigger** | Before next milestone sign-off on affected module |
| **Prohibited debt** | TODO in production; skipped tests; disabled lint rules without ADR |
| **Debt ceiling** | Zero open TODO/FIXME on main |
| **Interest** | Debt that blocks reproducibility or correctness is repaid immediately |

**Schedule pressure does not justify debt on tiers 1–4 of Engineering Priority.**

---

## 27. Future AI Integration Rules

AI is a **feature provider**, not an architect.

| Rule | Requirement |
|------|-------------|
| **AI-01 Domain purity** | No ML imports in Domain — ever |
| **AI-02 Port boundary** | AI via `IFeatureProvider` returning `FeatureVector` |
| **AI-03 No black box trading** | Strategies consume numeric features — not model handles |
| **AI-04 Evidence first** | AI features require same validation pipeline as rules |
| **AI-05 Optional filter** | AI may pre-filter via `IFilter` chain — not replace hypothesis |
| **AI-06 Milestone M8** | AI layer locked until M7 live validation complete |
| **AI-07 Explainability** | Every AI-influenced decision traceable in DecisionRecord |
| **AI-08 No training in EA** | Model inference in adapter; never in MQL5 Domain path |

**Reference:** [LONGEVITY-PRINCIPLES.md §AI Integration](architecture/LONGEVITY-PRINCIPLES.md#ai-integration-path-domain-untouched)

---

## 28. Platform Independence Rules

| Rule | Requirement |
|------|-------------|
| **PI-01 Domain zero platform** | Pivot, ADR, zones, signals platform-agnostic |
| **PI-02 Adapter swap** | MT5 today; Nautilus, FIX, REST tomorrow — via ports |
| **PI-03 Single brain** | No formula duplication in MQL5 |
| **PI-04 Manifest contract** | Execution reads precomputed levels from manifest |
| **PI-05 Multi-broker** | `IBrokerRegistry` — N brokers coexist |
| **PI-06 Multi-strategy** | `IStrategyRegistry` — 100+ strategies without host edits |
| **PI-07 No platform `#ifdef` in Domain** | Platform branching only in adapters |

**Reference:** [LONGEVITY-PRINCIPLES.md](architecture/LONGEVITY-PRINCIPLES.md) · [ADR-001](adr/ADR-001-clean-architecture.md)

---

## 29. Performance Rules

Performance is priority **5** — never above correctness, reproducibility, testability, or maintainability.

| Rule | Requirement |
|------|-------------|
| **PF-01 Test first** | Optimize only after milestone tests pass |
| **PF-02 NFR targets** | Documented per milestone in SRS |
| **PF-03 No audit removal** | DecisionRecords, logging, fixtures not removed for speed |
| **PF-04 Benchmark recorded** | Performance results in milestone sign-off |
| **PF-05 Domain clarity first** | Vectorization/C++ only after golden fixtures pass + ADR |
| **PF-06 Observable** | Performance regressions caught in CI benchmarks |

| Milestone | Target (reference) |
|-----------|-------------------|
| M1 | 1000 pivot+ADR+zone cycles < 1s |
| M2 | 5yr H1 study < 5 min |
| M3 | 5yr H1 backtest < 60s |
| M8 | Full reproduce < 5 min |

---

## 30. Long-Term Maintenance Policy

This platform must remain maintainable in **2036** by engineers who were not present in **2026**.

| Policy | Rule |
|--------|------|
| **LT-01 Oral history forbidden** | If it is not documented, it does not exist |
| **LT-02 Replaceability** | Every adapter swappable; Domain stable |
| **LT-03 Additive evolution** | Extend, do not rewrite |
| **LT-04 Lineage forever** | RID, experiment registry, ADR, Decision Log preserved |
| **LT-05 Onboarding path** | README → Constitution → Mission → Roadmap → SRS |
| **LT-06 Dependency hygiene** | Minimal dependencies; pin versions; audit quarterly |
| **LT-07 No orphan code** | Dead code removed at milestone boundary — not accumulated |
| **LT-08 Constitution review** | Annual review; amendment if reality diverges |
| **LT-09 Bus factor** | Two reviewers minimum for architecture changes |
| **LT-10 Honest archaeology** | Superseded docs preserved with pointer — never deleted |

---

## Amendment Protocol

This Constitution is **immutable** except through formal amendment.

### Amendment Requirements

1. Written proposal with rationale and impact analysis
2. Review by Architecture Team + CTO
3. Version bump (semver):
   - **Major:** Changes mission, priority order, or Never Rules
   - **Minor:** Adds/clarifies governance sections
   - **Patch:** Typographical or reference fixes only
4. All dependent documents updated within one milestone
5. Amendment recorded as ADR referencing old and new Constitution version
6. Effective date declared; no retroactive weakening of quality gates

**Emergency exception:** None for NV-01–NV-06, Evidence-First Gate, or Engineering Priority Order.

---

## Compliance Oath (Engineering Team)

Before merging to `main`, the author affirms:

- [ ] This work complies with the Constitution
- [ ] Engineering Priority Order respected (profit last)
- [ ] Never Rules not violated
- [ ] Current milestone scope only
- [ ] Tests pass; docs updated
- [ ] Research lineage recorded if applicable

Before milestone sign-off, the Architecture Team affirms:

- [ ] All 8 completion criteria PASS
- [ ] Evidence-First Gate respected (if M3→M4 boundary)
- [ ] Risk register reviewed
- [ ] No Constitution violations deferred

---

## Document Index

| Document | Role |
|----------|------|
| [CONSTITUTION.md](CONSTITUTION.md) | **This document — supreme authority** |
| [MASTER_PROMPT.md](../MASTER_PROMPT.md) | Agent operating system — read before every task |
| [MISSION.md](MISSION.md) | Permanent mission statement |
| [CORE-PRINCIPLES.md](architecture/CORE-PRINCIPLES.md) | CP-01–CP-10 |
| [NEVER-RULES.md](architecture/NEVER-RULES.md) | NV-01–NV-06 absolute prohibitions |
| [ENGINEERING-PRIORITY.md](architecture/ENGINEERING-PRIORITY.md) | Priority stack |
| [EVIDENCE-FIRST-GATE.md](architecture/EVIDENCE-FIRST-GATE.md) | M3→M4 hard gate |
| [MILESTONE-ACCEPTANCE-GATE.md](architecture/MILESTONE-ACCEPTANCE-GATE.md) | 8 completion criteria |
| [RESEARCH-REGISTRY.md](research/RESEARCH-REGISTRY.md) | RID governance |
| [RISK-REGISTER.md](RISK-REGISTER.md) | RR-001–RR-010 |
| [ADR-POLICY.md](architecture/ADR-POLICY.md) | Architecture decisions |
| [ROADMAP.md](ROADMAP.md) | Milestone sequence |
| [SRS.md](SRS.md) | Software requirements |

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-07-26 | LPR Architecture Team / CTO | Initial Constitution ratified |

---

*This Constitution governs the LPR Quant Platform until formally superseded by a new Constitution version.*

*Correctness before profit. Evidence before trading. The Constitution before everything else.*

---

*End of Constitution*
