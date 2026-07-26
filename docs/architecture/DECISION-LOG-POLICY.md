# LPR Framework — Decision Log Policy

| Field | Value |
|-------|-------|
| **Document ID** | LPR-DL-POLICY-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §03.5](../SRS.md#035-parameter-philosophy), [SRS.md §08.2.6](../SRS.md#0826-decision-log-format), [ADR-POLICY.md](ADR-POLICY.md) |

---

## Policy Statement

> **Every strategy or parameter change MUST be recorded in the Decision Log before it merges to a promoted configuration.**  
> **No evidence → change is not approved.**

The Decision Log captures **what** changed, **from → to**, **why**, and **evidence** — the audit trail for research-driven tuning. ADRs answer architectural *why*; Decision Log entries answer strategy *what changed and on what basis*.

---

## Decision Log vs ADR vs DD

| Aspect | ADR (`docs/adr/`) | Decision Log (`docs/decisions/`) | DD (`DESIGN-DECISIONS.md`) |
|--------|-------------------|----------------------------------|----------------------------|
| **Scope** | Architecture, ports, runtime topology, fill model | Strategy rules, parameter values, defaults, promotion configs | Bootstrap historical record |
| **Question answered** | *Why this architecture?* | *What parameter changed and why?* | *Why was V1 designed this way?* |
| **Typical trigger** | New layer, breaking port change, session boundary | Min pivot distance 25% → 30% | Initial framework design |
| **Evidence** | Alternatives analysis | Research report, experiment, walk-forward | Design rationale |
| **Authority** | Binding for structure | Binding for promoted parameter values | Historical |

**Rule of thumb:** If the change affects **module boundaries or dependencies**, write an ADR. If it changes **a tunable strategy parameter or rule**, write a Decision Log entry.

---

## When to Write a Decision Log Entry

| Trigger | Decision Log Required |
|---------|----------------------|
| Change to strategy parameter default or bounds | Yes |
| Change to promoted / live-eligible configuration | Yes |
| Change to zone geometry, ADR fraction, spread filter, TTL, etc. | Yes |
| Change to validation gate threshold driven by research | Yes |
| One-off experiment sweep (not changing defaults) | No — experiment registry only |
| Bug fix restoring documented spec | No |
| Architectural pattern change | No — ADR instead |
| Additive schema field with unchanged defaults | No |

---

## Decision Log Format (Mandatory)

Every entry in `docs/decisions/` uses exactly this structure:

```markdown
# DECISION-XXX: [Short Title]

| Field | Value |
|-------|-------|
| **Status** | Proposed \| Approved \| Rejected \| Superseded by DECISION-YYY |
| **Date** | YYYY-MM-DD |
| **Category** | Strategy parameter \| Validation gate \| Risk parameter \| Promotion config |
| **Hypothesis** | H001 (or applicable) |
| **Related** | RR-XXX, ADR-XXX, EXP-XXX |

---

## Changed

[Parameter or rule name — human-readable]

## From

[Previous value — include units: %, pips, bars, days]

## To

[New value]

## Reason

[Why this change improves or tests the hypothesis — cite metric if available]

## Evidence

[Research Report R-XXX, experiment EXP-XXX, walk-forward WFA-XXX, or ADR reference]

## Approved

Yes \| No \| Pending
```

### Field Rules

| Field | Rule |
|-------|------|
| **Changed** | Exact parameter path or rule name (e.g. `liquidity.min_zone_adr_fraction`, "Minimum Pivot Distance") |
| **From / To** | Both required; use `—` (em dash) only for initial baseline with no prior value |
| **Reason** | Must state measurable basis — not "felt better" without metric |
| **Evidence** | Must link to reproducible artifact (`results/research/R-XXX.md`, experiment registry row, or Accepted ADR) |
| **Approved** | `Yes` only after review; `Pending` for Proposed entries |

---

## Evidence Types

| ID Pattern | Location | Use When |
|------------|----------|----------|
| `R-XXX` | `results/research/R-XXX.md` | Formal research report (backtest study, sensitivity analysis) |
| `EXP-YYYYMMDD-NNN` | Experiment registry | Single reproducible run supporting the change |
| `WFA-XXX` | Walk-forward report | Parameter stability or OOS confirmation |
| `ADR-XXX` | `docs/adr/` | Change mandated by architectural decision |

**Overfitting guard (RR-004):** Parameter changes that improve in-sample metrics MUST cite OOS or walk-forward evidence before `Approved: Yes` on promotion candidates.

---

## Lifecycle

```
Proposed → (review + evidence verified) → Approved
                ↓
            Rejected  (preserved — documents what was tried)
                ↓
         Superseded by DECISION-YYY  (new value replaces old)
```

| Status | Meaning |
|--------|---------|
| **Proposed** | Change documented; evidence under review — not applied to promoted config |
| **Approved** | Review passed; value may merge to default YAML or promotion manifest |
| **Rejected** | Evidence insufficient or OOS failed — entry kept for audit |
| **Superseded** | Replaced by newer decision; historical record preserved |
| **Example** | Canonical format reference only — not binding |

---

## Numbering & Location

| Rule | Value |
|------|-------|
| **ID format** | `DECISION-` + zero-padded 3-digit number |
| **File path** | `docs/decisions/DECISION-XXX-kebab-case-title.md` |
| **Index** | `docs/decisions/README.md` — updated on every new entry |
| **Next available** | See index; do not reuse numbers |

---

## Approval Gate

A Decision Log entry must be **Approved** before:

1. Default value changes in `config/` or strategy YAML
2. A configuration is marked **promoted** in the experiment registry
3. M6+ validation uses the new value as the candidate baseline
4. Live manifest (M7+) reflects the changed parameter

**Proposed entries do not change promoted defaults.**

---

## Integration

| System | Requirement |
|--------|-------------|
| **Parameter schema** | `Changed` field must match schema path in `schemas/parameters/lpr-v1.schema.json` |
| **Experiment registry** | Approved decisions link `experiment_id` in metadata |
| **Review Checklist** | RC-02 links Decision Log for parameter PRs; RC-03 assesses RR-004 overfit risk |
| **Risk Register** | Parameter tuning without OOS evidence triggers RR-004 review |
| **Milestone Criterion 3** | New `docs/decisions/DECISION-*.md` when strategy params change in Mx |

---

## Compliance Checklist

Before marking **Approved**:

- [ ] **Changed**, **From**, **To**, **Reason**, **Evidence**, **Approved** all populated
- [ ] Evidence artifact exists and is reproducible (pinned `data_version`, commit hash)
- [ ] OOS or walk-forward cited for promotion-bound changes (RR-004)
- [ ] `docs/decisions/README.md` index updated
- [ ] Config/YAML diff matches **To** value exactly
- [ ] Review Checklist RC-01–RC-06 complete in PR

---

## Related Documents

| Document | Relationship |
|----------|--------------|
| [ADR-POLICY.md](ADR-POLICY.md) | ADR vs Decision Log boundary |
| [RISK-REGISTER.md](../RISK-REGISTER.md) | RR-004 overfitting on parameter changes |
| [REVIEW-CHECKLIST.md](REVIEW-CHECKLIST.md) | RC-02 evidence link for parameter PRs |
| [CORE-PRINCIPLES.md](CORE-PRINCIPLES.md) | CP-03 configurable parameters |
| [docs/decisions/README.md](../decisions/README.md) | Entry index |

---

*End of Decision Log Policy*
