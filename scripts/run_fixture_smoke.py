"""Regenerate the committed SYNTHETIC FIXTURE SMOKE artifacts under ``results/``.

Everything this script writes is a reproducibility / demonstration artifact on
the synthetic fixture graph.  It is NOT the final experiment: there is no real
OSM extract, no real Accra study area and no frozen 200-case test set yet.

The script overwrites only the generated files it owns:
``results/fixture_smoke/*`` and ``results/demo/*``.  It is deterministic for
all algorithmic fields (fixed case seeds and bootstrap seed); wall-clock
runtime fields naturally vary between runs.

Usage (from the repository root):

    python scripts/run_fixture_smoke.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from floodroute.cases import load_manifest  # noqa: E402
from floodroute.config import load_configs  # noqa: E402
from floodroute.decision_log import append_record  # noqa: E402
from floodroute.demo import DEMO_NAMES, format_trace, run_demo  # noqa: E402
from floodroute.evaluation import (  # noqa: E402
    DEFAULT_BOOTSTRAP_RESAMPLES,
    DEFAULT_BOOTSTRAP_SEED,
    DEFAULT_DATA_LABEL,
    DEFAULT_GRAPH_SOURCE,
    evaluate_manifest,
    format_report,
)
from floodroute.generator import load_susceptibility  # noqa: E402
from floodroute.graph.loader import load_graph  # noqa: E402
from floodroute.units import load_units  # noqa: E402

FIXTURE_DIR = REPO_ROOT / "data" / "fixtures"
RESULTS_DIR = REPO_ROOT / "results"
SMOKE_DIR = RESULTS_DIR / "fixture_smoke"
DEMO_DIR = RESULTS_DIR / "demo"
RUN_ID = "fixture-smoke-0.1.0-sample"


def main() -> int:
    configs = load_configs(REPO_ROOT / "configs")
    graph_result = load_graph(FIXTURE_DIR / "fixture_graph.json", configs.speed_table)
    graph = graph_result.graph
    units = load_units(FIXTURE_DIR / "fixture_units.json", graph)
    susceptibility = load_susceptibility(FIXTURE_DIR / "fixture_susceptibility.json")
    manifest = load_manifest(FIXTURE_DIR / "fixture_manifest.json")

    SMOKE_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Graph validation summary.
    (SMOKE_DIR / "graph_validation.json").write_text(
        json.dumps(graph_result.summary.to_dict(), indent=2) + "\n", encoding="utf-8"
    )

    # 2. Traced demos + demo decision log.
    demo_log = DEMO_DIR / "decision_log.jsonl"
    if demo_log.exists():
        demo_log.unlink()
    traces: list[str] = []
    for name in DEMO_NAMES:
        demo = run_demo(name, configs, method="P2")
        traces.append(format_trace(demo))
        append_record(demo_log, demo.to_log_record("fixture-demo-smoke"))
    (DEMO_DIR / "traces.txt").write_text("\n\n".join(traces) + "\n", encoding="utf-8")

    # 3. Fixture smoke evaluation (NOT final results).
    smoke_log = SMOKE_DIR / "decision_log.jsonl"
    if smoke_log.exists():
        smoke_log.unlink()
    result = evaluate_manifest(
        manifest,
        graph=graph,
        units=units,
        susceptibility=susceptibility,
        configs=configs,
        methods=("B0", "B1", "P1", "P2"),
        run_id=RUN_ID,
        log_path=smoke_log,
        data_label=DEFAULT_DATA_LABEL,
        graph_source=DEFAULT_GRAPH_SOURCE,
        bootstrap_seed=DEFAULT_BOOTSTRAP_SEED,
        n_resamples=DEFAULT_BOOTSTRAP_RESAMPLES,
    )
    payload = result.to_dict()
    payload["warning"] = "FIXTURE SMOKE ONLY - NOT FINAL EXPERIMENTAL RESULTS"
    (SMOKE_DIR / "evaluation.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (SMOKE_DIR / "report.txt").write_text(format_report(result) + "\n", encoding="utf-8")

    print("Regenerated synthetic-fixture smoke artifacts:")
    print(f"  fixture graph: {graph.graph_id} ({len(graph.nodes)} nodes, {len(graph.edges)} directed edges)")
    print(f"  fixture manifest cases: {len(manifest.cases)} (fixture smoke only, not frozen test set)")
    print(f"  demo records: {len(DEMO_NAMES)} -> {demo_log.relative_to(REPO_ROOT)}")
    print(
        f"  evaluation records: {len(result.runs)} "
        f"({len(manifest.cases)} cases x {len(result.methods)} methods) -> "
        f"{smoke_log.relative_to(REPO_ROOT)}"
    )
    print("WARNING: all outputs are synthetic fixture smoke/demo artifacts; NOT final results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
