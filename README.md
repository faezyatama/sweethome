# Liquidity Pivot Reversal Framework (LPR Framework)

Professional quantitative trading research platform — **M0 Bootstrap** complete.

**Supreme authority:** [docs/CONSTITUTION.md](docs/CONSTITUTION.md) — all work must comply.

**Agent brain:** [MASTER_PROMPT.md](MASTER_PROMPT.md) — read before every Cursor task.

**AI Team:** [docs/AI_TEAM_CHARTER.md](docs/AI_TEAM_CHARTER.md) — roles, RACI, workflow.

## Status

| Milestone | State |
|-----------|-------|
| **M0** | Framework Bootstrap ✅ |
| **M1** | Foundation Engine — next |
| **M2** | Market Observatory ⭐ — observe, never trade |
| **M3–M8** | Blocked by evidence-first sequence |

**Roadmap v3.0:** [docs/ROADMAP.md](docs/ROADMAP.md) — Trading Engine (M4) requires ≥10,000 events + RQ answers.

## Quick Start

```bash
cd research
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
lpr validate-config ../config/experiments/H001-baseline.yaml
```

Expected output:

```
Config valid. hypothesis=H001, symbol=EURUSD, strategy=daily-pivot-reversal-v1, experiment=EXP-H001-BASELINE-001
```

## Repository Layout

| Path | Purpose |
|------|---------|
| `docs/` | SRS, architecture policies, hypotheses, ADRs, bootstrap report |
| `research/lpr/` | Python package — Clean Architecture rings |
| `execution/mql5/` | MQL5 compilable skeleton (no trading logic) |
| `config/` | Experiment and environment YAML |
| `schemas/` | JSON Schema definitions |
| `results/` | Experiment outputs (gitignored) |

## Architecture

Clean Architecture with **Single-Brain, Dual-Adapter** (ADR-001). Domain layer is platform-independent. See [`docs/bootstrap/BOOTSTRAP-REPORT.md`](docs/bootstrap/BOOTSTRAP-REPORT.md).

## Documentation

- [SRS](docs/SRS.md)
- [Mission](docs/MISSION.md)
- [Architecture](docs/architecture/ARCHITECTURE.md)
- [M0 Bootstrap Report](docs/bootstrap/BOOTSTRAP-REPORT.md)
- [Longevity Principles](docs/architecture/LONGEVITY-PRINCIPLES.md)
- [H001 Hypothesis](docs/hypotheses/H001-daily-pivot-reversal.md)

## MQL5

Open `execution/mql5/Experts/LPR_EA.mq5` in MetaEditor. M0 EA compiles with no trading logic — `OnInit` returns `INIT_SUCCEEDED` only.

## License

Proprietary — internal research use.
