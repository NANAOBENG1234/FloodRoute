"""Command-line interface for the offline FloodRoute prototype.

Commands
--------
``validate-graph``  validate a local graph JSON and print its summary
``demo``            run traced synthetic demo cases and append decision-log records
``evaluate``        run the paired comparison harness on a case manifest
``serve``           run the local offline request portal and dispatch console (simulation only)

There is no network access, no real alerting, and no personal data handling.
The local console binds to loopback only and uses synthetic fixtures only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from floodroute import __version__
from floodroute.cases import ManifestError, load_manifest, validate_manifest_profiles
from floodroute.config import ConfigBundle, ConfigError, default_config_dir, load_configs
from floodroute.decision_log import DecisionLogError, append_record
from floodroute.demo import DEMO_NAMES, FIXTURE_DIR, run_demo, format_trace
from floodroute.evaluation import (
    DEFAULT_DATA_LABEL,
    DEFAULT_GRAPH_SOURCE,
    evaluate_manifest,
    format_report,
)
from floodroute.generator import load_susceptibility
from floodroute.graph.loader import GraphValidationError, load_graph
from floodroute.search import METHODS
from floodroute.units import UnitValidationError, load_units

DEFAULT_GRAPH = FIXTURE_DIR / "fixture_graph.json"
DEFAULT_UNITS = FIXTURE_DIR / "fixture_units.json"
DEFAULT_SUSCEPTIBILITY = FIXTURE_DIR / "fixture_susceptibility.json"
DEFAULT_MANIFEST = FIXTURE_DIR / "fixture_manifest.json"
DEFAULT_DEMO_LOG = Path("results") / "demo" / "decision_log.jsonl"
DEFAULT_SMOKE_LOG = Path("results") / "fixture_smoke" / "decision_log.jsonl"
DEFAULT_SMOKE_OUT = Path("results") / "fixture_smoke" / "evaluation.json"


def _configs(args: argparse.Namespace) -> ConfigBundle:
    return load_configs(args.config_dir) if args.config_dir else load_configs()


def cmd_validate_graph(args: argparse.Namespace) -> int:
    configs = _configs(args)
    result = load_graph(args.graph, configs.speed_table, prune_disconnected=not args.no_prune)
    print(json.dumps(result.summary.to_dict(), indent=2))
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    configs = _configs(args)
    names = list(DEMO_NAMES) if args.name == "all" else [args.name]
    for index, name in enumerate(names):
        demo = run_demo(name, configs, method=args.method)
        print(format_trace(demo))
        if not args.no_log and args.log:
            record = demo.to_log_record(args.run_id)
            append_record(args.log, record)
            print(f"  decision-log record appended: {args.log}")
        if index < len(names) - 1:
            print()
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    configs = _configs(args)
    graph_result = load_graph(args.graph, configs.speed_table)
    units = load_units(args.units, graph_result.graph)
    susceptibility = load_susceptibility(args.susceptibility)
    manifest = load_manifest(args.manifest)
    profile_errors = validate_manifest_profiles(manifest, configs.generator.profiles)
    if profile_errors:
        raise ManifestError(profile_errors)
    methods = tuple(m.strip() for m in args.methods.split(",") if m.strip())
    unknown = [m for m in methods if m not in METHODS]
    if unknown:
        raise ValueError(f"unknown method(s): {', '.join(unknown)}; expected subset of {METHODS}")

    defaults_used = (
        Path(args.manifest).resolve() == DEFAULT_MANIFEST.resolve()
        and Path(args.graph).resolve() == DEFAULT_GRAPH.resolve()
    )
    data_label = args.data_label or (
        DEFAULT_DATA_LABEL if defaults_used else "LOCAL GRAPH RUN - CHECK DATA LABEL"
    )
    graph_source = args.graph_source or (
        DEFAULT_GRAPH_SOURCE if defaults_used else str(args.graph)
    )

    result = evaluate_manifest(
        manifest,
        graph=graph_result.graph,
        units=units,
        susceptibility=susceptibility,
        configs=configs,
        methods=methods,
        run_id=args.run_id,
        log_path=None if args.no_write else args.log,
        data_label=data_label,
        graph_source=graph_source,
        n_resamples=args.bootstrap_resamples,
    )
    print(format_report(result))
    if not args.no_write:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        payload = result.to_dict()
        payload["warning"] = (
            "FIXTURE SMOKE ONLY - NOT FINAL EXPERIMENTAL RESULTS"
            if result.is_fixture
            else "Simulated evaluation results; see data_label and manifest status"
        )
        out_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"\nDecision log appended: {args.log}")
        print(f"Evaluation JSON written: {out_path}")
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    from floodroute.webapp import serve

    try:
        serve(port=args.port, open_browser=not args.no_open, configs=_configs(args))
    except OSError as exc:
        raise ValueError(f"cannot start the local console: {exc}") from exc
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="floodroute",
        description=(
            "FloodRoute offline human-in-the-loop flood route and unit recommender "
            "(DCIT 313 prototype). All demo/evaluation data are simulated and "
            "non-authoritative."
        ),
    )
    parser.add_argument("--version", action="version", version=f"floodroute {__version__}")
    parser.add_argument(
        "--config-dir",
        default=None,
        help=f"directory containing speeds.json, model.json, generator.json (default: {default_config_dir()})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_graph = sub.add_parser("validate-graph", help="validate a local graph JSON and print its summary")
    p_graph.add_argument("--graph", default=str(DEFAULT_GRAPH), help="local graph JSON path")
    p_graph.add_argument(
        "--no-prune",
        action="store_true",
        help="do not prune nodes outside the largest weakly connected component",
    )
    p_graph.set_defaults(func=cmd_validate_graph)

    p_demo = sub.add_parser("demo", help="run traced synthetic demo cases and append log records")
    p_demo.add_argument(
        "name",
        nargs="?",
        default="normal",
        choices=[*DEMO_NAMES, "all"],
        help="demo case to run (default: normal)",
    )
    p_demo.add_argument(
        "--method",
        default="P2",
        choices=list(METHODS),
        help="method to run the demo with (default: P2)",
    )
    p_demo.add_argument(
        "--log",
        default=str(DEFAULT_DEMO_LOG),
        help=f"append-only decision-log JSONL path (default: {DEFAULT_DEMO_LOG})",
    )
    p_demo.add_argument(
        "--no-log", action="store_true", help="do not write any decision-log record (console trace only)"
    )
    p_demo.add_argument("--run-id", default="fixture-demo", help="run identifier recorded in the log")
    p_demo.set_defaults(func=cmd_demo)

    p_eval = sub.add_parser(
        "evaluate",
        help="run the paired comparison harness (defaults to the synthetic fixture smoke manifest)",
    )
    p_eval.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p_eval.add_argument("--graph", default=str(DEFAULT_GRAPH))
    p_eval.add_argument("--units", default=str(DEFAULT_UNITS))
    p_eval.add_argument("--susceptibility", default=str(DEFAULT_SUSCEPTIBILITY))
    p_eval.add_argument("--methods", default=",".join(METHODS), help="comma-separated subset of B0,B1,P1,P2")
    p_eval.add_argument("--log", default=str(DEFAULT_SMOKE_LOG))
    p_eval.add_argument("--out", default=str(DEFAULT_SMOKE_OUT))
    p_eval.add_argument("--run-id", default=None)
    p_eval.add_argument("--data-label", default=None)
    p_eval.add_argument("--graph-source", default=None)
    p_eval.add_argument("--bootstrap-resamples", type=int, default=2000)
    p_eval.add_argument(
        "--no-write",
        action="store_true",
        help="print the report only; do not append the decision log or write evaluation JSON",
    )
    p_eval.set_defaults(func=cmd_evaluate)

    p_serve = sub.add_parser(
        "serve",
        help=(
            "run the local offline request portal and dispatch console "
            "(simulation only; loopback only)"
        ),
        description=(
            "Run the offline FloodRoute request portal and dispatch console. "
            "Simulation only: loopback only, synthetic fixture data only, no real alerts "
            "and no emergency-service integration."
        ),
    )
    p_serve.add_argument(
        "--port",
        type=int,
        default=8765,
        help="loopback port for the local console (default: 8765)",
    )
    p_serve.add_argument(
        "--no-open",
        action="store_true",
        help="do not open the console URL in the default browser",
    )
    p_serve.set_defaults(func=cmd_serve)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (
        ConfigError,
        GraphValidationError,
        UnitValidationError,
        ManifestError,
        DecisionLogError,
        ValueError,
        KeyError,
        FileNotFoundError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
