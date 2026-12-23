"""Evaluation harness: paired comparison of B0, B1, P1 and P2 on a manifest.

The harness generates each case scenario once, then runs every method on the
same graph, units, incident and generator output.  Ground truth from the
generator is used only by the outcome simulator and the truth-derived
evaluation fields (``has_passable_route_at_dispatch`` and
``truly_closed_segments_at_dispatch``).  It is never passed to the agent.

**Important status:** the only bundled graph is a synthetic fixture.  Running
this harness on the fixture manifest is a smoke test, not the final
experiment.  The final frozen 200-case test set requires the real OSM extract
and 40 selected incident locations, which are still outstanding.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from floodroute.cases import CaseDefinition, CaseManifest
from floodroute.config import ConfigBundle
from floodroute.decision_log import (
    append_record,
    build_case_record,
    code_metadata,
    graph_metadata,
    model_config_metadata,
)
from floodroute.engine import Dispatcher, TripResult, run_trip
from floodroute.generator import (
    GeneratorOutput,
    all_reports,
    generate_scenario,
    ground_truth_for_evaluation,
    is_closed_at,
)
from floodroute.graph.model import Graph
from floodroute.reports import DistressReport
from floodroute.search import METHODS
from floodroute.simulator import (
    Outcome,
    has_passable_route_at_dispatch,
    simulate_outcome,
    truly_closed_segments_at,
)
from floodroute.stats import (
    bootstrap_ci,
    holm_bonferroni,
    mcnemar_exact,
    mean,
    percentile,
    wilcoxon_signed_rank,
)
from floodroute.units import Unit

DEFAULT_DATA_LABEL = "SYNTHETIC FIXTURE - NOT OSM DATA, NOT REAL ACCRA DATA"
DEFAULT_GRAPH_SOURCE = "scripts/make_fixture_graph.py (synthetic grid fixture)"
DEFAULT_BOOTSTRAP_SEED = 20260101
DEFAULT_BOOTSTRAP_RESAMPLES = 2000


@dataclass(frozen=True)
class CaseRun:
    case_id: str
    method: str
    split: str
    case_class: str
    profile: str
    seed: int
    decision_time_s: float
    event_window_s: float
    generator_version: str
    trip: TripResult
    outcome: Outcome
    has_passable_route_at_dispatch: bool
    truly_closed_at_dispatch: tuple[str, ...]
    runtime_s: float

    @property
    def selected_unit_id(self) -> str | None:
        effective = self.trip.effective_recommendation_decision
        if effective is not None and effective.recommendation is not None:
            return effective.recommendation.unit_id
        return None

    @property
    def referral_reason(self) -> str | None:
        if self.trip.referral is not None:
            return self.trip.referral.reason_code
        return None

    def summary_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "method": self.method,
            "split": self.split,
            "case_class": self.case_class,
            "profile": self.profile,
            "seed": self.seed,
            "decision_time_s": self.decision_time_s,
            "initial_status": self.trip.initial_decision.status,
            "selected_unit_id": self.selected_unit_id,
            "referral_reason": self.referral_reason,
            "human_rejected": self.trip.human_rejected,
            "abstained": self.trip.abstained,
            "alert_drafted": self.trip.alert is not None,
            "outcome_status": self.outcome.status,
            "arrived": self.outcome.arrived,
            "safe_arrival": self.outcome.safe_arrival,
            "travel_time_s": self.outcome.travel_time_s,
            "travel_time_min": (
                self.outcome.travel_time_s / 60.0
                if self.outcome.travel_time_s is not None
                else None
            ),
            "unsafe_segments": list(self.outcome.unsafe_segments),
            "replans": self.trip.replan_count,
            "nodes_expanded": self.trip.nodes_expanded_total,
            "runtime_s": self.runtime_s,
            "has_passable_route_at_dispatch": self.has_passable_route_at_dispatch,
            "truly_closed_segments_at_dispatch": list(self.truly_closed_at_dispatch),
        }


def incident_node_for_case(
    case: CaseDefinition, graph: Graph, decision_time_s: float, configs: ConfigBundle
) -> str:
    return graph.nearest_node(case.lat, case.lon)[0]


def generate_case_scenario(
    case: CaseDefinition,
    graph: Graph,
    susceptibility: Mapping[str, float],
    configs: ConfigBundle,
) -> GeneratorOutput:
    t_decision = (
        case.decision_time_s
        if case.decision_time_s is not None
        else configs.generator.default_decision_time_s
    )
    return generate_scenario(
        graph,
        case.profile,
        case.seed,
        susceptibility,
        configs.generator,
        scenario_id=case.case_id,
        decision_time_s=t_decision,
    )


def run_case(
    case: CaseDefinition,
    method: str,
    scenario: GeneratorOutput,
    graph: Graph,
    units: Sequence[Unit],
    configs: ConfigBundle,
    dispatcher: Dispatcher | None = None,
) -> CaseRun:
    """Run one method on one generated scenario and evaluate the outcome."""
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}")
    t0 = scenario.decision_time_s
    distress = DistressReport(
        incident_id=case.case_id,
        lat=case.lat,
        lon=case.lon,
        severity=case.severity,
        reported_time_s=t0,
    )
    truth = ground_truth_for_evaluation(scenario)
    started = time.perf_counter()
    trip = run_trip(
        case_id=case.case_id,
        method=method,
        graph=graph,
        units=units,
        distress_report=distress,
        closure_reports=all_reports(scenario),
        decision_time_s=t0,
        config=configs.model,
        dispatcher=dispatcher,
    )
    runtime_s = time.perf_counter() - started
    outcome = simulate_outcome(
        truth,
        trip.traversals,
        arrived=trip.arrived,
        departure_time_s=trip.departure_time_s if trip.departure_time_s is not None else t0,
        final_time_s=trip.final_time_s,
        rejected=trip.human_rejected,
    )
    incident_node = trip.initial_decision.incident_node
    if incident_node is None:
        incident_node = graph.nearest_node(case.lat, case.lon)[0]
    passable = has_passable_route_at_dispatch(
        graph, units, incident_node, truth, t0
    )
    return CaseRun(
        case_id=case.case_id,
        method=method,
        split=case.split,
        case_class=case.case_class,
        profile=case.profile,
        seed=case.seed,
        decision_time_s=t0,
        event_window_s=scenario.event_window_s,
        generator_version=scenario.generator_version,
        trip=trip,
        outcome=outcome,
        has_passable_route_at_dispatch=passable,
        truly_closed_at_dispatch=truly_closed_segments_at(truth, t0),
        runtime_s=runtime_s,
    )


def _safe_ci(
    values: Sequence[float], *, seed: int, n_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES
) -> list[float] | None:
    interval = bootstrap_ci(values, seed=seed, n_resamples=n_resamples)
    return list(interval) if interval is not None else None


def summarize_runs(
    runs: Sequence[CaseRun],
    *,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
    n_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
) -> dict[str, Any]:
    """Compute the proposal's per-method metrics with bootstrap 95% CIs."""
    if not runs:
        raise ValueError("cannot summarise an empty run set")
    n = len(runs)
    safe = [run for run in runs if run.outcome.status == "arrived_safe"]
    unsafe = [run for run in runs if run.outcome.status == "arrived_unsafe"]
    abstained = [run for run in runs if run.trip.abstained]
    initial_abstained = [run for run in runs if run.trip.initial_decision.status == "abstain"]
    no_passable = [run for run in runs if not run.has_passable_route_at_dispatch]
    passable = [run for run in runs if run.has_passable_route_at_dispatch]
    correct_abstentions = [run for run in no_passable if run.trip.abstained]
    unnecessary_abstentions = [run for run in passable if run.trip.abstained]
    travel_times_s = [
        float(run.outcome.travel_time_s)
        for run in safe
        if run.outcome.travel_time_s is not None
    ]
    travel_times_min = [value / 60.0 for value in travel_times_s]
    nodes = [float(run.trip.nodes_expanded_total) for run in runs]
    replans = [float(run.trip.replan_count) for run in runs]
    runtimes = [float(run.runtime_s) for run in runs]

    def proportion(values: list[bool]) -> float | None:
        return (sum(1 for value in values if value) / len(values)) if values else None

    safe_flags = [float(run.outcome.status == "arrived_safe") for run in runs]
    abstained_flags = [1.0 if run.trip.abstained else 0.0 for run in runs]
    correct_flags = [1.0 if run.trip.abstained else 0.0 for run in no_passable]

    return {
        "n_cases": n,
        "safe_arrivals": len(safe),
        "unsafe_arrivals": len(unsafe),
        "abstentions": len(abstained),
        "initial_abstentions": len(initial_abstained),
        "mid_trip_abstentions": sum(
            1
            for run in runs
            if run.trip.abstained and run.trip.initial_decision.status == "recommend"
        ),
        "human_rejections": sum(1 for run in runs if run.trip.human_rejected),
        "safe_arrival_rate": len(safe) / n,
        "safe_arrival_rate_ci95": _safe_ci(safe_flags, seed=bootstrap_seed + 1, n_resamples=n_resamples),
        "unsafe_arrival_rate": len(unsafe) / n,
        "mean_travel_time_min_safe": mean(travel_times_min) if travel_times_min else None,
        "mean_travel_time_min_safe_ci95": _safe_ci(
            travel_times_min, seed=bootstrap_seed + 2, n_resamples=n_resamples
        ),
        "mean_nodes_expanded": mean(nodes),
        "mean_nodes_expanded_ci95": _safe_ci(nodes, seed=bootstrap_seed + 3, n_resamples=n_resamples),
        "replans_per_trip": mean(replans),
        "replans_per_trip_ci95": _safe_ci(replans, seed=bootstrap_seed + 4, n_resamples=n_resamples),
        "abstention_rate": len(abstained) / n,
        "abstention_rate_ci95": _safe_ci(
            abstained_flags, seed=bootstrap_seed + 5, n_resamples=n_resamples
        ),
        "initial_abstention_rate": len(initial_abstained) / n,
        "n_cases_without_passable_route": len(no_passable),
        "correct_abstention_rate": (
            len(correct_abstentions) / len(no_passable) if no_passable else None
        ),
        "correct_abstention_rate_ci95": (
            _safe_ci(correct_flags, seed=bootstrap_seed + 6, n_resamples=n_resamples)
            if no_passable
            else None
        ),
        "n_cases_with_passable_route": len(passable),
        "unnecessary_abstention_rate": (
            len(unnecessary_abstentions) / len(passable) if passable else None
        ),
        "mean_runtime_s": mean(runtimes),
        "mean_runtime_s_ci95": _safe_ci(
            runtimes, seed=bootstrap_seed + 7, n_resamples=n_resamples
        ),
        "total_runtime_s": sum(runtimes),
    }


def _paired_bootstrap_diff(
    a_values: Sequence[float],
    b_values: Sequence[float],
    *,
    seed: int,
    n_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
) -> tuple[float, list[float]]:
    """Mean paired difference ``b - a`` and its percentile bootstrap CI."""
    n = len(a_values)
    if n != len(b_values) or n == 0:
        raise ValueError("paired bootstrap needs equal non-empty sequences")
    diffs = [float(b) - float(a) for a, b in zip(a_values, b_values)]
    rng = random.Random(seed)
    estimates: list[float] = []
    for _ in range(n_resamples):
        total = 0.0
        for _ in range(n):
            total += diffs[rng.randrange(n)]
        estimates.append(total / n)
    estimates.sort()
    return mean(diffs), [percentile(estimates, 0.025), percentile(estimates, 0.975)]


def compare_methods(
    runs_a: Sequence[CaseRun],
    runs_b: Sequence[CaseRun],
    *,
    method_a: str,
    method_b: str,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
    n_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
) -> dict[str, Any]:
    """Paired comparison of method B against method A on the same case IDs."""
    map_a = {run.case_id: run for run in runs_a}
    map_b = {run.case_id: run for run in runs_b}
    if set(map_a) != set(map_b):
        raise ValueError("methods must be evaluated on the same set of case IDs")
    case_ids = sorted(map_a)
    if not case_ids:
        raise ValueError("no paired cases to compare")
    ordered_a = [map_a[cid] for cid in case_ids]
    ordered_b = [map_b[cid] for cid in case_ids]

    safe_a = [run.outcome.status == "arrived_safe" for run in ordered_a]
    safe_b = [run.outcome.status == "arrived_safe" for run in ordered_b]
    mcnemar = mcnemar_exact(safe_a, safe_b)
    risk_diff, risk_diff_ci = _paired_bootstrap_diff(
        [1.0 if value else 0.0 for value in safe_a],
        [1.0 if value else 0.0 for value in safe_b],
        seed=bootstrap_seed + 11,
        n_resamples=n_resamples,
    )

    def nodes(run: CaseRun) -> float:
        return float(run.trip.nodes_expanded_total)

    def runtime(run: CaseRun) -> float:
        return float(run.runtime_s)

    def replans(run: CaseRun) -> float:
        return float(run.trip.replan_count)

    def travel_min(run: CaseRun) -> float | None:
        if run.outcome.travel_time_s is None:
            return None
        return run.outcome.travel_time_s / 60.0

    secondary_specs: dict[str, tuple[Callable[[CaseRun], float | None], str]] = {
        "mean_nodes_expanded": (nodes, "lower_is_better"),
        "mean_runtime_s": (runtime, "lower_is_better"),
        "replans_per_trip": (replans, "context_dependent"),
        "mean_travel_time_min": (travel_min, "lower_is_better"),
    }
    secondary: dict[str, Any] = {}
    p_values: dict[str, float] = {}
    for name, (extractor, direction) in secondary_specs.items():
        pairs = [
            (extractor(a), extractor(b))
            for a, b in zip(ordered_a, ordered_b)
            if extractor(a) is not None and extractor(b) is not None
        ]
        a_vals = [float(a) for a, _ in pairs]
        b_vals = [float(b) for _, b in pairs]
        diffs = [b - a for a, b in zip(a_vals, b_vals)]
        if pairs:
            diff_mean, diff_ci = _paired_bootstrap_diff(
                a_vals, b_vals, seed=bootstrap_seed + 21, n_resamples=n_resamples
            )
            wilcoxon = wilcoxon_signed_rank(diffs)
        else:
            diff_mean, diff_ci = None, None
            wilcoxon = {
                "test": "wilcoxon_signed_rank_two_sided",
                "n_nonzero": 0,
                "w_plus": 0.0,
                "w_minus": 0.0,
                "p_value": 1.0,
                "rank_biserial": 0.0,
                "method": "no_pairs_available",
            }
        secondary[name] = {
            "n_pairs": len(pairs),
            "mean_a": mean(a_vals) if a_vals else None,
            "mean_b": mean(b_vals) if b_vals else None,
            "mean_paired_difference_b_minus_a": diff_mean,
            "mean_paired_difference_ci95": diff_ci,
            "direction": direction,
            "wilcoxon": wilcoxon,
        }
        p_values[name] = float(wilcoxon["p_value"])
    adjusted = holm_bonferroni(p_values)
    for name in secondary:
        secondary[name]["holm_adjusted_p_value"] = adjusted[name]

    return {
        "method_a": method_a,
        "method_b": method_b,
        "n_paired_cases": len(case_ids),
        "primary": {
            "metric": "safe_arrival_rate",
            "rate_a": sum(safe_a) / len(safe_a),
            "rate_b": sum(safe_b) / len(safe_b),
            "risk_difference_b_minus_a": risk_diff,
            "risk_difference_ci95": risk_diff_ci,
            "mcnemar": mcnemar,
        },
        "secondary": secondary,
        "alpha": 0.05,
        "notes": (
            "Secondary p-values are Holm-Bonferroni adjusted across the four secondary metrics. "
            "Travel-time pairs use only cases where both methods produced a travel time (safe arrivals). "
            "Bootstrap intervals use a fixed seed."
        ),
    }


@dataclass(frozen=True)
class EvaluationResult:
    manifest_id: str
    manifest_status: str
    frozen: bool
    data_label: str
    run_id: str
    methods: tuple[str, ...]
    runs: tuple[CaseRun, ...]
    summaries: Mapping[str, Mapping[str, Any]]
    comparisons: Mapping[str, Mapping[str, Any]]

    @property
    def is_fixture(self) -> bool:
        return any(run.split == "fixture_smoke" for run in self.runs)

    def runs_for_method(self, method: str) -> tuple[CaseRun, ...]:
        return tuple(run for run in self.runs if run.method == method)

    def to_dict(self) -> dict[str, Any]:
        return {
            "manifest_id": self.manifest_id,
            "manifest_status": self.manifest_status,
            "frozen": self.frozen,
            "data_label": self.data_label,
            "run_id": self.run_id,
            "methods": list(self.methods),
            "fixture_smoke_only": self.is_fixture,
            "summaries": {method: dict(summary) for method, summary in self.summaries.items()},
            "comparisons": {
                key: dict(value) for key, value in self.comparisons.items()
            },
            "runs": [run.summary_dict() for run in self.runs],
        }


def evaluate_manifest(
    manifest: CaseManifest,
    *,
    graph: Graph,
    units: Sequence[Unit],
    susceptibility: Mapping[str, float],
    configs: ConfigBundle,
    methods: Sequence[str] = METHODS,
    dispatcher: Dispatcher | None = None,
    run_id: str | None = None,
    log_path: Path | str | None = None,
    data_label: str = DEFAULT_DATA_LABEL,
    graph_source: str = DEFAULT_GRAPH_SOURCE,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
    n_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
) -> EvaluationResult:
    """Run every case x method pair, appending one decision-log record per run."""
    method_list = tuple(methods)
    for method in method_list:
        if method not in METHODS:
            raise ValueError(f"unknown method {method!r}")
    if not method_list:
        raise ValueError("at least one method is required")
    for case in manifest.cases:
        if case.profile not in configs.generator.profiles:
            raise ValueError(f"case {case.case_id}: unknown generator profile {case.profile!r}")
    missing_susceptibility = [
        segment for segment in graph.segment_ids() if segment not in susceptibility
    ]
    if missing_susceptibility:
        raise ValueError(
            "missing susceptibility scores for segments: " + ", ".join(missing_susceptibility[:5])
        )

    resolved_run_id = run_id or (
        f"{manifest.manifest_id}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    )
    graph_meta = graph_metadata(graph, data_label=data_label, source=graph_source)
    config_meta = model_config_metadata(configs.model)
    config_meta["speed_table_version"] = configs.speed_table.version

    runs: list[CaseRun] = []
    for case in manifest.cases:
        scenario = generate_case_scenario(case, graph, susceptibility, configs)
        for method in method_list:
            run = run_case(case, method, scenario, graph, units, configs, dispatcher=dispatcher)
            runs.append(run)
            if log_path is not None:
                record = build_case_record(
                    run_id=resolved_run_id,
                    case_id=case.case_id,
                    case_class=case.case_class,
                    split=case.split,
                    method=method,
                    scenario={
                        "profile": case.profile,
                        "seed": case.seed,
                        "generator_version": scenario.generator_version,
                        "decision_time_s": scenario.decision_time_s,
                        "event_window_s": scenario.event_window_s,
                        "scenario_id": scenario.scenario_id,
                    },
                    graph=graph_meta,
                    config=config_meta,
                    trip=run.trip,
                    outcome=run.outcome,
                    runtime_s=run.runtime_s,
                    data_label=data_label,
                )
                append_record(log_path, record)

    runs_tuple = tuple(runs)
    summaries: dict[str, dict[str, Any]] = {}
    for method in method_list:
        method_runs = [run for run in runs_tuple if run.method == method]
        summaries[method] = summarize_runs(
            method_runs, bootstrap_seed=bootstrap_seed, n_resamples=n_resamples
        )

    comparison_pairs: list[tuple[str, str]] = []
    for pair in (("B0", "B1"), ("B1", "P1"), ("P1", "P2"), ("B0", "P2")):
        if pair[0] in method_list and pair[1] in method_list:
            comparison_pairs.append(pair)
    comparisons: dict[str, dict[str, Any]] = {}
    for method_a, method_b in comparison_pairs:
        comparisons[f"{method_a}_vs_{method_b}"] = compare_methods(
            [run for run in runs_tuple if run.method == method_a],
            [run for run in runs_tuple if run.method == method_b],
            method_a=method_a,
            method_b=method_b,
            bootstrap_seed=bootstrap_seed,
            n_resamples=n_resamples,
        )

    return EvaluationResult(
        manifest_id=manifest.manifest_id,
        manifest_status=manifest.status,
        frozen=manifest.frozen,
        data_label=data_label,
        run_id=resolved_run_id,
        methods=method_list,
        runs=runs_tuple,
        summaries=summaries,
        comparisons=comparisons,
    )


def format_metrics_table(result: EvaluationResult) -> str:
    """Human-readable metrics table for CLI output."""
    headers = [
        "Method",
        "N",
        "Safe arrival rate",
        "Mean safe travel (min)",
        "Nodes expanded",
        "Replans/trip",
        "Abstention rate",
        "Correct abstention",
        "Runtime (s/case)",
    ]
    rows: list[list[str]] = []
    for method in result.methods:
        summary = result.summaries[method]
        travel = summary["mean_travel_time_min_safe"]
        correct = summary["correct_abstention_rate"]
        rows.append(
            [
                method,
                str(summary["n_cases"]),
                f"{summary['safe_arrival_rate']:.3f}",
                "n/a" if travel is None else f"{travel:.2f}",
                f"{summary['mean_nodes_expanded']:.1f}",
                f"{summary['replans_per_trip']:.2f}",
                f"{summary['abstention_rate']:.3f}",
                "n/a (0 no-route cases)" if correct is None else f"{correct:.3f}",
                f"{summary['mean_runtime_s']:.4f}",
            ]
        )
    widths = [len(h) for h in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))
    lines = ["  ".join(h.ljust(widths[i]) for i, h in enumerate(headers))]
    lines.append("  ".join("-" * widths[i] for i in range(len(headers))))
    for row in rows:
        lines.append("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)))
    return "\n".join(lines)


def format_report(result: EvaluationResult) -> str:
    """Render a compact text report (metrics + paired comparisons)."""
    lines: list[str] = []
    if result.is_fixture:
        lines.append("=" * 78)
        lines.append("FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS")
        lines.append(
            "Synthetic grid graph only; not OpenStreetMap data and not real Accra "
            "roads, incidents or floods."
        )
        lines.append("=" * 78)
    lines.append(f"Manifest: {result.manifest_id} ({result.manifest_status})")
    lines.append(f"Run ID: {result.run_id}")
    lines.append(f"Data label: {result.data_label}")
    lines.append("")
    lines.append(format_metrics_table(result))
    if result.comparisons:
        lines.append("")
        lines.append("Paired comparisons:")
        for key, comparison in result.comparisons.items():
            primary = comparison["primary"]
            mcnemar = primary["mcnemar"]
            lines.append(
                f"  {comparison['method_a']} vs {comparison['method_b']} "
                f"(n={comparison['n_paired_cases']}): "
                f"safe-arrival rate {primary['rate_a']:.3f} -> {primary['rate_b']:.3f}; "
                f"risk difference {primary['risk_difference_b_minus_a']:+.3f} "
                f"CI95 [{primary['risk_difference_ci95'][0]:+.3f}, "
                f"{primary['risk_difference_ci95'][1]:+.3f}]; "
                f"McNemar p={mcnemar['p_value']:.4g} "
                f"(discordant pairs b={mcnemar['discordant_a_only']}, c={mcnemar['discordant_b_only']})"
            )
    return "\n".join(lines)
