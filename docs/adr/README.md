# Architecture Decision Records (ADR)

| Field | Value |
|-------|-------|
| **Policy** | [ADR-POLICY.md](../architecture/ADR-POLICY.md) |
| **Format** | Why → Decision → Consequences → Alternatives → Status |

> Every major architectural decision is recorded here.  
> **No ADR → decision is not binding.**

---

## Index

| ID | Title | Status | Date |
|----|-------|--------|------|
| [ADR-001](ADR-001-clean-architecture.md) | Why Clean Architecture? | **Accepted** | 2026-07-26 |
| ADR-002 | Session Boundary Definition | *Planned* | — |
| ADR-003 | Adaptive ADR Formula (V1) | *Planned* | — |
| ADR-004 | Fill Model (Penetration vs Touch) | *Planned* | — |

---

## Creating a New ADR

1. Copy the template from [ADR-POLICY.md §ADR Format](../architecture/ADR-POLICY.md#adr-format-mandatory)
2. Assign the next ID from this index
3. Write as **Proposed**; get Architecture Review approval
4. Set status to **Accepted**
5. Update this index
6. If superseding a DD entry, mark the DD as **Superseded by ADR-XXX**

---

## Supersession Chain

```
DD-004 (Layered Architecture)  →  superseded by  →  ADR-001 (Clean Architecture)
DD-008 (Dual domain logic)     →  superseded by  →  ADR-001 (Single-Brain, Dual-Adapter)
```

---

## Related: Strategy Decision Log

Parameter value changes (not architecture) belong in [`docs/decisions/`](../decisions/README.md) — see [DECISION-LOG-POLICY.md](../architecture/DECISION-LOG-POLICY.md).

---

*End of ADR Index*
