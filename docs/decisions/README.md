# Strategy Decision Log

| Field | Value |
|-------|-------|
| **Policy** | [DECISION-LOG-POLICY.md](../architecture/DECISION-LOG-POLICY.md) |
| **Format** | Changed → From → To → Reason → Evidence → Approved |

> Every strategy or parameter change is recorded here.  
> **No evidence → change is not approved.**

---

## Index

| ID | Changed | From → To | Status | Date |
|----|---------|-----------|--------|------|
| [DECISION-014](DECISION-014-minimum-pivot-distance.md) | Minimum Pivot Distance | 25% → 30% | **Example** | 2026-07-26 |

*Next available ID: **DECISION-015***

---

## ADR vs Decision Log

| Write an **ADR** when… | Write a **Decision Log** entry when… |
|------------------------|--------------------------------------|
| Architecture, ports, fill model changes | Parameter default or bound changes |
| Runtime topology (Python/MQL5 boundary) | Zone geometry, spread filter, TTL tuning |
| Session boundary definition | Promotion config value changes |

See [DECISION-LOG-POLICY.md §Decision Log vs ADR](../architecture/DECISION-LOG-POLICY.md#decision-log-vs-adr-vs-dd).

---

## Creating a New Entry

1. Copy format from [DECISION-LOG-POLICY.md §Decision Log Format](../architecture/DECISION-LOG-POLICY.md#decision-log-format-mandatory)
2. Assign next ID from this index
3. Write as **Proposed** with evidence link
4. Complete Review Checklist RC-01–RC-06 in PR
5. Set **Approved: Yes** after review
6. Update this index
7. Apply **To** value in config/YAML in the same PR (or linked PR)

---

*End of Decision Log Index*
