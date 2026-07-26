# LPR Framework — Architecture Decision Record Policy

| Field | Value |
|-------|-------|
| **Document ID** | LPR-ADR-POLICY-001 |
| **Version** | 1.0.0 |
| **Status** | Binding |
| **Date** | 2026-07-26 |
| **Parent Documents** | [SRS.md §08.2.4](../SRS.md#0824-architecture-decision-record-adr-format), [DESIGN-DECISIONS.md](DESIGN-DECISIONS.md) |

---

## Policy Statement

> **Every major architectural decision MUST be recorded as an Architecture Decision Record (ADR).**  
> **No ADR → decision is not binding.**

An ADR captures **why** a choice was made, what was rejected, and what follows from the choice. ADRs are immutable once **Accepted** — superseded decisions get a new ADR that references the old one.

---

## When to Write an ADR

| Trigger | ADR Required |
|---------|--------------|
| New architectural pattern or layer boundary | Yes |
| New or modified port interface | Yes |
| Breaking change to frozen contract | Yes |
| Runtime topology change (Python/MQL5/C++ boundary) | Yes |
| Fill model, session boundary, or domain formula choice | Yes |
| Technology substitution (backtest engine, DB, optimizer) | Yes |
| Bug fix preserving I/O contract | No |
| New strategy implementation behind existing `IStrategy` | No |
| Additive config field (non-breaking) | No |

**Rule of thumb:** If the decision affects **what other modules may depend on** or **how dependencies flow**, write an ADR.

---

## ADR Format (Mandatory)

Every ADR uses exactly this structure:

```markdown
# ADR-XXX: [Short Title]

| Field | Value |
|-------|-------|
| **Status** | Proposed \| Accepted \| Deprecated \| Superseded by ADR-YYY |
| **Date** | YYYY-MM-DD |
| **Deciders** | Names or roles |
| **Related** | DD-XXX, ADR-YYY, milestone Mx |

---

## Why [Question]?

[Context and problem. What forces this decision? What happens if we don't decide?]

## Decision

[What was chosen. Be specific — names, boundaries, modules affected.]

## Consequences

[What follows from this decision — positive AND negative. Include operational, testing, and future-milestone impact.]

## Alternatives

[What else was considered and why each was rejected.]

## Status

[Proposed | Accepted | Deprecated | Superseded by ADR-YYY]
```

### Field Mapping

| ADR Section | Purpose |
|-------------|---------|
| **Why?** | Context, problem, constraints (maps to DD *Reason* + *Context*) |
| **Decision** | The chosen approach |
| **Consequences** | Advantages, disadvantages, and future impact combined |
| **Alternatives** | Rejected options with rationale |
| **Status** | Lifecycle state |

---

## ADR vs Design Decisions (DD)

| Aspect | DD-XXX (`DESIGN-DECISIONS.md`) | ADR-XXX (`docs/adr/`) |
|--------|-------------------------------|------------------------|
| **Scope** | Bootstrap decisions from initial architecture phase | All major decisions from M0 onward |
| **Format** | Reason, Advantages, Disadvantages, Future impact, Alternatives | Why, Decision, Consequences, Alternatives, Status |
| **Authority** | Historical record; some superseded by ADRs | **Binding** for implementation |
| **New decisions** | No new DD entries after M0 | All new major decisions as ADRs |

When an ADR supersedes a DD entry, the DD entry status becomes **Superseded by ADR-XXX** with a one-line pointer. Full rationale lives in the ADR.

---

## ADR vs Decision Log

| Write an **ADR** | Write a **Decision Log** entry |
|------------------|-------------------------------|
| Architecture, ports, runtime topology | Strategy parameter value changes |
| Fill model, session boundary | Promotion config tuning |
| Breaking interface changes | Default or bound changes with research evidence |

Full Decision Log policy: [DECISION-LOG-POLICY.md](DECISION-LOG-POLICY.md) · Index: [docs/decisions/README.md](../decisions/README.md)

---

## Lifecycle

```
Proposed → (review) → Accepted
                          ↓
                    Deprecated  (still valid history)
                          ↓
                    Superseded by ADR-YYY  (replaced, not deleted)
```

| Status | Meaning |
|--------|---------|
| **Proposed** | Under discussion; not binding |
| **Accepted** | Approved; binding for all implementation |
| **Deprecated** | No longer recommended; not yet replaced |
| **Superseded** | Replaced by a newer ADR; preserved for history |

---

## Numbering & Location

| Rule | Value |
|------|-------|
| **ID format** | `ADR-` + zero-padded 3-digit number |
| **File path** | `docs/adr/ADR-XXX-kebab-case-title.md` |
| **Index** | `docs/adr/README.md` — maintained on every new ADR |
| **Next available** | See index; do not reuse numbers |

---

## Review Gate

An ADR must be **Accepted** before:

1. Implementation of the decision begins
2. A milestone Acceptance Gate **Architecture Review** (Gate 1) passes for work relying on that decision
3. A breaking change merges to main

**Proposed ADRs do not unlock implementation.**

---

## Breaking Change ADRs

Breaking changes to frozen interfaces require an ADR with additional sections:

| Extra Section | Required |
|---------------|----------|
| **Breaking Change** | Exactly what changes and what breaks |
| **Why Extension Is Insufficient** | Proof that all four extension mechanisms were rejected |
| **Migration Path** | Configs, manifests, DB, adapters |
| **Backward Compatibility Period** | Minimum one milestone |
| **Rollback Plan** | How to revert |

See [EXTENSIBILITY-CONTRACT.md §5.3](EXTENSIBILITY-CONTRACT.md#53-adr-required-contents-for-breaking-changes).

---

## Milestone Completion Integration

Criterion 6 (Architecture review passed) verifies:

- [ ] Every architectural choice in the milestone has a corresponding **Accepted** ADR
- [ ] No **Proposed** ADRs block merge
- [ ] Superseded ADRs are not referenced by new code
- [ ] `docs/adr/README.md` index is current

Criterion 3 (Documentation updated) verifies:

- [ ] New ADRs committed under `docs/adr/`
- [ ] Index updated

---

## Compliance Checklist

Before marking an ADR **Accepted**:

- [ ] **Why?** states the problem and constraints
- [ ] **Decision** is specific and actionable
- [ ] **Consequences** include both gains and costs
- [ ] **Alternatives** lists at least one rejected option with rationale
- [ ] **Status** is set
- [ ] Related DD entries updated if superseded
- [ ] `docs/adr/README.md` index updated
- [ ] Reviewed in Architecture Review gate

---

*End of Architecture Decision Record Policy*
