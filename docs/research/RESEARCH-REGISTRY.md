# LPR Framework — Research ID & Experiment Registry

| Field | Value |
|-------|-------|
| **Document ID** | LPR-RID-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [MARKET-OBSERVATORY.md](../architecture/MARKET-OBSERVATORY.md), [RESEARCH-QUESTIONS.md](RESEARCH-QUESTIONS.md) |

---

## Policy Statement

> **Every observatory run MUST be tagged with a Research ID (RID).**

> **No research conclusion is trusted without passing the Research Quality Gate.**

When parameters change, results remain traceable to the exact experiment that produced them.

---

## Research ID (RID)

Each experiment receives a stable identifier:

```
RID-001
```

### Required Metadata

| Field | Example |
|-------|---------|
| **research_id** | RID-001 |
| **objective** | Measure S1 reversal probability |
| **hypothesis** | S1 Bounce |
| **symbol** | GBPJPY |
| **period_start / period_end** | 2018-01-01 → 2025-12-31 |
| **engine_version** | research-engine-v1 |
| **status** | draft / running / complete / inconclusive / failed |
| **experiment_config** | Linked strategy YAML |
| **question_id** | RQ-001 (optional) |
| **focus_zone** | S1 (optional) |

Config location: `config/research/experiments/RID-XXX.yaml`

All exported events and zone records include `research_id` for lineage.

---

## Experiment Registry

Master index: `config/research/registry.yaml`

| RID | Hypothesis | Status | Sample | Result |
|-----|------------|--------|--------|--------|
| RID-001 | S1 Bounce | running | — | — |
| RID-002 | S2 Bounce | complete | 8,120 | 82% |
| RID-003 | ADR Impact | running | 31,200 | — |

### CLI

```bash
# List all experiments
lpr research list

# Show one RID
lpr research show RID-001

# Run observatory under a RID (updates registry)
lpr research run RID-001 tests/fixtures/sample_month_h1.csv

# Evaluate quality gate on last replay
lpr research gate RID-001
```

Output directory: `results/research/RID-XXX/`

---

## Research Quality Gate

Results are **not trusted** until the gate passes.

| Rule | Default | Purpose |
|------|---------|---------|
| **Minimum events** | 1,000 quality events | Prevent conclusions from tiny samples |
| **Year breakdown** | Required | Detect year-to-year inconsistency |
| **Multi-broker** | Optional (RID-003) | Compare feeds when daily candles differ |

### Quality Event Definition

Same as Evidence-First Gate: `zone_touched`, `zone_rejected`, or `zone_broken` with zone, pivot, and ADR populated.

### Gate Verdicts

| Verdict | Meaning |
|---------|---------|
| **pass** | Conclusions allowed |
| **fail** | Sample or consistency check failed |
| **inconclusive** | No data |

When gate fails, analyzers still compute raw statistics but narratives are prefixed with `[GATE BLOCKED]`.

---

## Lineage Flow

```
RID YAML → RunResearchExperiment → ObservatoryEngine
    │                                      │
    ├── events tagged research_id          ├── Quality Gate
    ├── registry updated (sample, result)  └── Analysis (blocked if gate fails)
    └── export to results/research/RID-XXX/
```

---

## Adding a New Experiment

1. Copy `config/research/experiments/RID-001.yaml` → `RID-004.yaml`
2. Assign next RID number
3. Add path to `config/research/registry.yaml`
4. Run: `lpr research run RID-004 <bars.csv>`
5. Document answer in [RESEARCH-QUESTIONS.md](RESEARCH-QUESTIONS.md) when gate passes

---

## Extension Points

| Extension | Mechanism |
|-----------|-----------|
| SQLite registry | Implement `IResearchRegistry` |
| Postgres lineage | Same port, new adapter |
| Custom gate rules | Extend `ResearchQualityGateConfig` in RID YAML |
| Broker comparison data | Pass `broker_event_counts` to gate evaluator |

---

*End of Research ID Policy*
