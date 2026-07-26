"""LPR Framework CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from lpr import __version__
from lpr.application.export_observation import ExportObservationData, ExportPaths
from lpr.application.research_registry import EvaluateResearchQuality, ListResearchExperiments
from lpr.application.run_observatory import RunObservatoryReplay
from lpr.application.run_research import RunResearchExperiment
from lpr.infrastructure.config_loader import config_summary, load_experiment_config
from lpr.infrastructure.event_exporter import CsvJsonEventExporter
from lpr.infrastructure.memory_event_repository import InMemoryEventRepository
from lpr.infrastructure.yaml_research_registry import YamlResearchRegistry
from lpr.research.analyzers.bounce_rate_analyzer import BounceRateAnalyzer

DEFAULT_REGISTRY = Path("config/research")
DEFAULT_OUTPUT = Path("results/research")


def _project_paths() -> tuple[Path, Path]:
    """Resolve registry and output dirs from CWD or repo layout."""
    cwd = Path.cwd()
    registry = cwd / "config" / "research"
    if not registry.is_dir():
        registry = cwd.parent / "config" / "research"
    output = cwd / "results" / "research"
    if cwd.name == "research":
        output = cwd.parent / "results" / "research"
    return registry, output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lpr",
        description="Liquidity Pivot Reversal Framework CLI",
    )
    parser.add_argument("--version", action="version", version=f"lpr {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate-config", help="Validate experiment YAML")
    validate.add_argument("path", type=Path)

    observe = sub.add_parser(
        "observe-replay",
        help="Replay historical bars through Market Observatory (no trading)",
    )
    observe.add_argument("bars_csv", type=Path, help="Intraday OHLC CSV")
    observe.add_argument(
        "--experiment",
        type=Path,
        default=Path("config/experiments/H001-baseline.yaml"),
    )
    observe.add_argument("--run-id", default="OBS-LOCAL-001")
    observe.add_argument("--rid", default=None, help="Research ID (RID-XXX) tag for events")
    observe.add_argument("--output-dir", type=Path, default=Path("results/observatory"))

    export = sub.add_parser("export-events", help="Export events from in-memory replay store")
    export.add_argument("--output-dir", type=Path, default=Path("results/observatory"))

    research = sub.add_parser("research", help="Research ID registry and quality gate")
    research_sub = research.add_subparsers(dest="research_command", required=True)

    research_sub.add_parser("list", help="List all registered RIDs")

    show = research_sub.add_parser("show", help="Show one RID detail")
    show.add_argument("research_id")

    run = research_sub.add_parser("run", help="Run observatory under a RID")
    run.add_argument("research_id")
    run.add_argument("bars_csv", type=Path)
    run.add_argument("--registry", type=Path, default=None)
    run.add_argument("--output-dir", type=Path, default=None)

    gate = research_sub.add_parser("gate", help="Evaluate quality gate for current replay")
    gate.add_argument("research_id")

    return parser


_CLI_REPO = InMemoryEventRepository()


def _print_registry_table(experiments: tuple) -> None:
    header = f"{'RID':<10} {'Hypothesis':<16} {'Status':<14} {'Sample':>8} {'Result':>8}"
    print(header)
    print("-" * len(header))
    for exp in experiments:
        sample = str(exp.sample_count) if exp.sample_count else "-"
        result = exp.primary_result or "-"
        print(
            f"{exp.research_id:<10} {exp.hypothesis:<16} {exp.status.value:<14} "
            f"{sample:>8} {result:>8}"
        )


def _print_rid_detail(exp) -> None:
    print(f"Research ID:  {exp.research_id}")
    print(f"Objective:    {exp.objective}")
    print(f"Hypothesis:   {exp.hypothesis}")
    print(f"Dataset:      {exp.symbol}")
    print(f"Period:       {exp.period_start} → {exp.period_end}")
    print(f"Engine:       {exp.engine_version}")
    print(f"Status:       {exp.status.value}")
    print(f"Question:     {exp.question_id or '-'}")
    print(f"Focus zone:   {exp.focus_zone or '-'}")
    print(f"Sample:       {exp.sample_count or '-'}")
    print(f"Result:       {exp.primary_result or '-'}")
    print(f"Quality gate: min_events={exp.quality_gate.min_events}, "
          f"year_breakdown={exp.quality_gate.require_year_breakdown}, "
          f"multi_broker={exp.quality_gate.require_multi_broker}")


def main(argv: list[str] | None = None) -> int:
    global _CLI_REPO
    args = build_parser().parse_args(argv)
    registry_root, default_output = _project_paths()

    if args.command == "validate-config":
        result = load_experiment_config(args.path)
        if result.is_err:
            assert result.error is not None
            print(f"ERROR [{result.error.code}]: {result.error.message}", file=sys.stderr)
            return 1
        assert result.value is not None
        print(config_summary(result.value))
        return 0

    if args.command == "observe-replay":
        _CLI_REPO = InMemoryEventRepository()
        use_case = RunObservatoryReplay(
            event_repo=_CLI_REPO,
            analyzers=[BounceRateAnalyzer()],
        )
        result = use_case.execute(
            args.bars_csv, args.experiment, args.run_id, research_id=args.rid
        )
        if result.is_err:
            assert result.error is not None
            print(f"ERROR [{result.error.code}]: {result.error.message}", file=sys.stderr)
            return 1
        assert result.value is not None
        out = args.output_dir
        exporter = ExportObservationData(_CLI_REPO, CsvJsonEventExporter())
        export_result = exporter.execute(
            ExportPaths(
                events_json=out / "events.json",
                events_csv=out / "events.csv",
                zone_records_csv=out / "zone_records.csv",
            )
        )
        if export_result.is_err:
            assert export_result.error is not None
            print(f"ERROR [{export_result.error.code}]: {export_result.error.message}", file=sys.stderr)
            return 1

        rid_tag = f", rid={args.rid}" if args.rid else ""
        print(
            f"Observatory complete. events={result.value.event_count}, "
            f"zone_records={result.value.zone_record_count}, "
            f"quality_events={result.value.quality_event_count}, "
            f"run_id={args.run_id}{rid_tag}"
        )
        for analysis in result.value.analyses:
            gate_note = ""
            if analysis.quality_gate_verdict:
                gate_note = f" [gate={analysis.quality_gate_verdict}]"
            print(f"  {analysis.question_id}: {analysis.narrative}{gate_note}")
        return 0

    if args.command == "export-events":
        exporter = ExportObservationData(_CLI_REPO, CsvJsonEventExporter())
        out = args.output_dir
        export_result = exporter.execute(
            ExportPaths(
                events_json=out / "events.json",
                events_csv=out / "events.csv",
                zone_records_csv=out / "zone_records.csv",
            )
        )
        if export_result.is_err:
            assert export_result.error is not None
            print(f"ERROR [{export_result.error.code}]: {export_result.error.message}", file=sys.stderr)
            return 1
        assert export_result.value is not None
        print(f"Exported: {export_result.value}")
        return 0

    if args.command == "research":
        reg_path = args.registry if getattr(args, "registry", None) else registry_root
        registry = YamlResearchRegistry(reg_path)

        if args.research_command == "list":
            result = ListResearchExperiments(registry).execute()
            if result.is_err:
                assert result.error is not None
                print(f"ERROR [{result.error.code}]: {result.error.message}", file=sys.stderr)
                return 1
            exps = result.value or ()
            if not exps:
                print("No research experiments registered.")
                return 0
            _print_registry_table(exps)
            return 0

        if args.research_command == "show":
            found = registry.find_by_id(args.research_id)
            if found.is_err:
                assert found.error is not None
                print(f"ERROR [{found.error.code}]: {found.error.message}", file=sys.stderr)
                return 1
            assert found.value is not None
            _print_rid_detail(found.value)
            return 0

        if args.research_command == "run":
            _CLI_REPO = InMemoryEventRepository()
            out_dir = args.output_dir or default_output
            use_case = RunResearchExperiment(
                registry,
                _CLI_REPO,
                analyzers=[BounceRateAnalyzer()],
            )
            result = use_case.execute(
                args.research_id,
                args.bars_csv,
                reg_path,
                out_dir,
            )
            if result.is_err:
                assert result.error is not None
                print(f"ERROR [{result.error.code}]: {result.error.message}", file=sys.stderr)
                return 1
            assert result.value is not None
            rid_out = result.value.output_dir
            rid_out.mkdir(parents=True, exist_ok=True)
            exporter = ExportObservationData(_CLI_REPO, CsvJsonEventExporter())
            export_result = exporter.execute(
                ExportPaths(
                    events_json=rid_out / "events.json",
                    events_csv=rid_out / "events.csv",
                    zone_records_csv=rid_out / "zone_records.csv",
                )
            )
            gate = result.value.quality_gate
            print(
                f"{args.research_id} complete. "
                f"events={result.value.replay.event_count}, "
                f"quality={result.value.replay.quality_event_count}, "
                f"gate={gate.verdict.value}"
            )
            if gate.messages:
                for msg in gate.messages:
                    print(f"  gate: {msg}")
            for analysis in result.value.analyses:
                print(f"  {analysis.question_id}: {analysis.narrative}")
            if export_result.is_ok:
                print(f"  exported: {rid_out}")
            return 0

        if args.research_command == "gate":
            eval_result = EvaluateResearchQuality(registry, _CLI_REPO).execute(args.research_id)
            if eval_result.is_err:
                assert eval_result.error is not None
                print(f"ERROR [{eval_result.error.code}]: {eval_result.error.message}", file=sys.stderr)
                return 1
            assert eval_result.value is not None
            g = eval_result.value.gate
            print(f"{args.research_id}: {g.verdict.value}")
            print(f"  events={g.event_count}, quality={g.quality_event_count}, "
                  f"required={g.min_events_required}")
            print(f"  conclusions_allowed={g.conclusions_allowed}")
            for msg in g.messages:
                print(f"  - {msg}")
            if g.year_breakdown:
                print("  year breakdown:")
                for yb in g.year_breakdown:
                    print(
                        f"    {yb.year}: events={yb.event_count}, "
                        f"touches={yb.zone_touch_count}, "
                        f"bounces={yb.bounce_count}, breakouts={yb.breakout_count}"
                    )
            return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
