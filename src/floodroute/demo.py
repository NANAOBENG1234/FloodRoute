"""Scripted, clearly-labelled synthetic demo scenarios and trace formatter.

The demo scenarios exercise the visible agent loop:

    observation -> state/knowledge -> decision policy -> action -> human
    confirmation -> outcome

All scenarios are simulated and non-authoritative.  Seeds for the fixture demo
cases were chosen on the synthetic fixture so that each traced case exhibits
its intended behaviour (clear route, mid-trip replan, conflicting reports,
unsnappable location, blocked route).  They are demonstration fixtures, not
experimental test cases.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from floodroute.agent import AgentDecision
from floodroute.cases import CaseDefinition
from floodroute.config import ConfigBundle, load_configs
from floodroute.decision_log import (
    build_case_record,
    code_metadata,
    graph_metadata,
    model_config_metadata,
)
from floodroute.engine import ConfirmingDispatcher, TripResult, run_trip
from floodroute.evaluation import (
    DEFAULT_DATA_LABEL,
    DEFAULT_GRAPH_SOURCE,
    generate_case_scenario,
    run_case,
)
from floodroute.generator import (
    ClosureInterval,
    load_susceptibility,
    reports_for_agent,
)
from floodroute.graph.loader import build_graph_from_data
from floodroute.graph.model import Graph
from floodroute.reports import ClosureReport, DistressReport
from floodroute.simulator import Outcome, has_passable_route_at_dispatch, simulate_outcome
from floodroute.units import Unit, build_units_from_data

FIXTURE_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"
FIXTURE_GRAPH_PATH = FIXTURE_DIR / "fixture_graph.json"
FIXTURE_UNITS_PATH = FIXTURE_DIR / "fixture_units.json"
FIXTURE_SUSCEPTIBILITY_PATH = FIXTURE_DIR / "fixture_susceptibility.json"

GENERATED_DEMO_SPECS: dict[str, dict[str, Any]] = {
    "normal": {
        "case_id": "demo-normal-clear-route",
        "profile": "S1",
        "seed": 2000,
        "location_id": "demo-L1",
        "lat": 5.6104,
        "lon": -0.2097,
        "decision_time_s": 1200.0,
        "case_class": "normal",
        "purpose": "clear-route normal case on the synthetic fixture",
    },
    "replan": {
        "case_id": "demo-replan-sudden-onset",
        "profile": "S4",
        "seed": 3059,
        "location_id": "demo-L3",
        "lat": 5.6008,
        "lon": -0.2077,
        "decision_time_s": 1200.0,
        "case_class": "unclassified",
        "purpose": "sudden-onset closure report triggers P2 replanning mid-trip",
    },
    "ambiguous": {
        "case_id": "demo-ambiguous-conflicting-reports",
        "profile": "S5",
        "seed": 4002,
        "location_id": "demo-L1",
        "lat": 5.6104,
        "lon": -0.2097,
        "decision_time_s": 1200.0,
        "case_class": "ambiguous",
        "purpose": "conflicting closure/reopening reports prompt abstention and referral",
    },
    "failure": {
        "case_id": "demo-failure-unsnappable",
        "profile": "S2",
        "seed": 1099,
        "location_id": "demo-L_offmap",
        "lat": 5.72,
        "lon": -0.05,
        "decision_time_s": 1200.0,
        "case_class": "failure",
        "purpose": "incident location far outside the fixture graph; snapping referral",
    },
}

DEMO_NAMES = ("normal", "replan", "ambiguous", "failure", "blocked")


@dataclass(frozen=True)
class DemoResult:
    demo_name: str
    case_id: str
    case_class: str
    method: str
    graph: Graph
    configs: ConfigBundle
    trip: TripResult
    outcome: Outcome
    scenario_meta: Mapping[str, Any]
    case_meta: Mapping[str, Any]
    has_passable_route_at_dispatch: bool
    runtime_s: float
    data_label: str
    graph_source: str
    source_description: str

    def to_log_record(self, run_id: str) -> dict[str, Any]:
        config_meta: dict[str, Any] = dict(model_config_metadata(self.configs.model))
        config_meta["speed_table_version"] = self.configs.speed_table.version
        graph_meta = graph_metadata(
            self.graph, data_label=self.data_label, source=self.graph_source
        )
        return build_case_record(
            run_id=run_id,
            case_id=self.case_id,
            case_class=self.case_class,
            split="fixture_smoke",
            method=self.method,
            scenario=self.scenario_meta,
            graph=graph_meta,
            config=config_meta,
            trip=self.trip,
            outcome=self.outcome,
            runtime_s=self.runtime_s,
            data_label=self.data_label,
        )


def _load_fixture_assets(configs: ConfigBundle):
    from floodroute.graph.loader import load_graph
    from floodroute.units import load_units

    loaded = load_graph(FIXTURE_GRAPH_PATH, configs.speed_table)
    units = load_units(FIXTURE_UNITS_PATH, loaded.graph)
    susceptibility = load_susceptibility(FIXTURE_SUSCEPTIBILITY_PATH)
    return loaded.graph, units, susceptibility


def run_generated_demo(
    name: str, configs: ConfigBundle | None = None, *, method: str = "P2"
) -> DemoResult:
    if name not in GENERATED_DEMO_SPECS:
        raise KeyError(f"unknown generated demo {name!r}")
    configs = configs or load_configs()
    spec = GENERATED_DEMO_SPECS[name]
    graph, units, susceptibility = _load_fixture_assets(configs)
    case = CaseDefinition(
        case_id=spec["case_id"],
        split="fixture_smoke",
        location_id=spec["location_id"],
        profile=spec["profile"],
        seed=spec["seed"],
        lat=spec["lat"],
        lon=spec["lon"],
        decision_time_s=spec["decision_time_s"],
        case_class=spec["case_class"],
        severity="medium",
        purpose=spec["purpose"],
    )
    scenario = generate_case_scenario(case, graph, susceptibility, configs)
    run = run_case(case, method, scenario, graph, units, configs)
    return DemoResult(
        demo_name=name,
        case_id=case.case_id,
        case_class=case.case_class,
        method=method,
        graph=graph,
        configs=configs,
        trip=run.trip,
        outcome=run.outcome,
        scenario_meta={
            "profile": case.profile,
            "seed": case.seed,
            "generator_version": scenario.generator_version,
            "decision_time_s": scenario.decision_time_s,
            "event_window_s": scenario.event_window_s,
            "scenario_id": scenario.scenario_id,
            "note": "synthetic fixture scenario; demo seed chosen on the fixture only",
        },
        case_meta=case.to_dict(),
        has_passable_route_at_dispatch=run.has_passable_route_at_dispatch,
        runtime_s=run.runtime_s,
        data_label=DEFAULT_DATA_LABEL,
        graph_source=DEFAULT_GRAPH_SOURCE,
        source_description=spec["purpose"],
    )


def run_blocked_demo(
    configs: ConfigBundle | None = None, *, method: str = "P2"
) -> DemoResult:
    """Hand-built 3-node line graph where a fresh closure cuts the only road."""
    configs = configs or load_configs()
    data = {
        "graph_id": "demo-blocked-line-0.1.0",
        "version": "demo-blocked-graph-0.1.0",
        "crs": "EPSG:4326",
        "nodes": [
            {"id": "X0", "lat": 5.6000, "lon": -0.2200},
            {"id": "X1", "lat": 5.6000, "lon": -0.2175},
            {"id": "X2", "lat": 5.6000, "lon": -0.2150},
        ],
        "edges": [
            {"id": "e-X0-X1", "u": "X0", "v": "X1", "length_m": 276.0, "road_class": "residential"},
            {"id": "e-X1-X0", "u": "X1", "v": "X0", "length_m": 276.0, "road_class": "residential"},
            {"id": "e-X1-X2", "u": "X1", "v": "X2", "length_m": 276.0, "road_class": "residential"},
            {"id": "e-X2-X1", "u": "X2", "v": "X1", "length_m": 276.0, "road_class": "residential"},
        ],
    }
    graph = build_graph_from_data(data, configs.speed_table).graph
    units = build_units_from_data(
        {"units": [{"unit_id": "R1", "node_id": "X0", "available": True, "kind": "responder"}]},
        graph,
    )
    decision_time = 1200.0
    report = ClosureReport(
        report_id="blocked-demo-0001",
        edge_id="X1--X2",
        status="closed",
        report_time_s=decision_time,
        reliability=0.9,
        channel="simulated_field_report",
    )
    distress = DistressReport(
        incident_id="demo-failure-blocked-route",
        lat=5.6002,
        lon=-0.2150,
        severity="high",
        reported_time_s=decision_time,
    )
    import time as _time

    started = _time.perf_counter()
    trip = run_trip(
        case_id="demo-failure-blocked-route",
        method=method,
        graph=graph,
        units=units,
        distress_report=distress,
        closure_reports=(report,),
        decision_time_s=decision_time,
        config=configs.model,
        dispatcher=ConfirmingDispatcher(),
    )
    runtime_s = _time.perf_counter() - started
    truth = (ClosureInterval(segment_id="X1--X2", start_s=900.0, end_s=None),)
    outcome = simulate_outcome(
        truth,
        trip.traversals,
        arrived=trip.arrived,
        departure_time_s=decision_time,
        final_time_s=trip.final_time_s,
        rejected=trip.human_rejected,
    )
    passable = has_passable_route_at_dispatch(
        graph, units, "X2", truth, decision_time
    )
    return DemoResult(
        demo_name="blocked",
        case_id="demo-failure-blocked-route",
        case_class="failure",
        method=method,
        graph=graph,
        configs=configs,
        trip=trip,
        outcome=outcome,
        scenario_meta={
            "profile": "hand_built_blocked",
            "seed": 0,
            "generator_version": "hand-built-synthetic-fixture",
            "decision_time_s": decision_time,
            "event_window_s": 2400.0,
            "scenario_id": "demo-failure-blocked-route",
            "note": "hand-built 3-node synthetic graph; single closure cuts the only path",
        },
        case_meta={
            "case_id": "demo-failure-blocked-route",
            "split": "fixture_smoke",
            "case_class": "failure",
            "lat": distress.lat,
            "lon": distress.lon,
            "purpose": "no finite-cost route; abstain and refer",
        },
        has_passable_route_at_dispatch=passable,
        runtime_s=runtime_s,
        data_label="SYNTHETIC HAND-BUILT DEMO - NOT OSM DATA",
        graph_source="hand-built graph in floodroute/demo.py",
        source_description="no finite-cost route after a fresh closure report",
    )


def run_demo(
    name: str, configs: ConfigBundle | None = None, *, method: str = "P2"
) -> DemoResult:
    if name == "blocked":
        return run_blocked_demo(configs, method=method)
    return run_generated_demo(name, configs, method=method)


def _print_decision_block(title: str, decision: AgentDecision) -> list[str]:
    lines = [f"{title}: {decision.status.upper()}"]
    lines.append(
        f"  snap: incident_node={decision.incident_node} distance="
        f"{decision.snap_distance_m:.1f} m" if decision.snap_distance_m is not None else "  snap: n/a"
    )
    if decision.recommendation is not None:
        rec = decision.recommendation
        lines.append(f"  recommended unit: {rec.unit_id}")
        lines.append(f"  route: {' -> '.join(rec.route.node_path)}")
        lines.append(
            f"  cost={rec.route.cost:.1f}s travel_time={rec.route.travel_time_s:.1f}s "
            f"nodes_expanded={rec.route.nodes_expanded}"
        )
        lines.append(f"  rationale: {rec.rationale}")
    if decision.referral is not None:
        ref = decision.referral
        lines.append(f"  referral reason code: {ref.reason_code}")
        lines.append(f"  message: {ref.message}")
        lines.append(f"  recommended human action: {ref.recommended_human_action}")
        lines.append(f"  evidence keys: {', '.join(sorted(ref.evidence))}")
    return lines


def format_trace(demo: DemoResult) -> str:
    """Format the visible agent-loop trace for a demo result."""
    trip = demo.trip
    decision = trip.initial_decision
    lines: list[str] = []
    lines.append("=" * 78)
    lines.append("FLOODROUTE SIMULATED DEMO - NOT FOR REAL DISPATCH")
    lines.append(
        "Synthetic fixture data only; no real alerts, no OSM/Accra data, no human participants."
    )
    lines.append("=" * 78)
    lines.append(f"Demo: {demo.demo_name} | case: {demo.case_id} | class: {demo.case_class}")
    lines.append(f"Method: {demo.method} | {demo.source_description}")
    lines.append("")
    lines.append("1) INPUT / OBSERVATION")
    obs = trip.events[0].details if trip.events else {}
    lines.append(f"  distress report: {obs.get('distress_report')}")
    lines.append(
        f"  closure reports available at decision time: {len(trip.reports_available_at_decision)}"
    )
    if trip.reports_available_at_decision:
        lines.append(f"  report ids: {', '.join(trip.reports_available_at_decision[:12])}"
                     + (" ..." if len(trip.reports_available_at_decision) > 12 else ""))
    lines.append("")
    lines.append("2) STATE / KNOWLEDGE")
    risk = decision.risk_assessment
    if risk is None:
        if demo.method in ("P1", "P2"):
            lines.append(
                "  risk assessment not performed (abstained during intake before the risk stage)."
            )
        else:
            lines.append(
                f"  closure reports not read by baseline {demo.method} (travel-time only)."
            )
    else:
        lines.append(
            f"  risk assessment at t={risk.decision_time_s:g}s: considered={len(risk.considered_report_ids)} "
            f"stale_ignored={len(risk.stale_report_ids)} conflicts={len(risk.conflicts)}"
        )
        impassable = [
            f"{key}({value.status})"
            for key, value in risk.edges.items()
            if value.impassable
        ]
        if impassable:
            lines.append(f"  reported-closed / conflicting segments: {', '.join(impassable)}")
        risky = [
            f"{key}: r={value.risk:.2f} ({value.status})"
            for key, value in risk.edges.items()
            if value.risk > 0.0 and not value.impassable
        ]
        if risky:
            lines.append(f"  residual-risk segments: {', '.join(risky)}")
        for conflict in risk.conflicts:
            lines.append(
                f"  conflict on {conflict.segment_id}: closed={list(conflict.closed_report_ids)} "
                f"vs reopened={list(conflict.reopened_report_ids)}"
            )
    lines.append("")
    lines.append("3) DECISION POLICY")
    lines.append(
        f"  method={demo.method} ({demo.configs.model.version}); lambda={demo.configs.model.lam:g}; "
        f"cost_threshold_s={demo.configs.model.cost_threshold_s:g}; "
        f"max_replans={demo.configs.model.max_replans}"
    )
    if not decision.candidates:
        lines.append("  no candidate searches performed at this stage.")
    for candidate in decision.candidates:
        if candidate.get("note") == "unavailable":
            lines.append(f"  candidate {candidate['unit_id']}: unavailable (not searched)")
        elif candidate.get("found"):
            lines.append(
                f"  candidate {candidate['unit_id']} from {candidate['start_node']}: "
                f"cost={candidate['cost']:.1f}s time={candidate['travel_time_s']:.1f}s "
                f"nodes={candidate['nodes_expanded']} selected={candidate['selected']}"
            )
        else:
            lines.append(
                f"  candidate {candidate['unit_id']} from {candidate['start_node']}: no finite-cost route"
            )
    lines.append("")
    lines.append("4) ACTION / RECOMMENDATION")
    lines.extend(_print_decision_block("  initial decision", decision))
    lines.append("")
    lines.append("5) HUMAN-IN-THE-LOOP CONFIRMATION")
    if trip.initial_human_decision is None:
        lines.append("  no recommendation to confirm (abstained -> referral only).")
        lines.append("  simulated alert drafted: NO (no confirmation exists).")
    else:
        hd = trip.initial_human_decision
        lines.append(f"  dispatcher decision: {hd.action} (reason: {hd.reason})")
        if trip.alert is not None:
            lines.append(
                f"  simulated alert drafted AFTER confirmation: unit={trip.alert['recommended_unit_id']} "
                f"route={' -> '.join(trip.alert['route_node_path'])}"
            )
            lines.append(f"  alert banner: {trip.alert['banner']}")
        else:
            lines.append("  simulated alert drafted: NO")
    lines.append("")
    lines.append("6) EXECUTION / REPLANNING / OUTCOME")
    if trip.executed_unit_id is not None:
        lines.append(f"  dispatched unit: {trip.executed_unit_id}")
    if trip.traversals:
        lines.append(
            "  traversed: "
            + ", ".join(
                f"{t.segment_id}@{t.enter_time_s:.1f}s"
                for t in trip.traversals
            )
        )
    else:
        lines.append("  traversed: nothing (no departure)")
    if trip.replans:
        for rep in trip.replans:
            lines.append(
                f"  replan #{rep.replan_number} at t={rep.triggered_at_s:.1f}s node={rep.node} "
                f"trigger={list(rep.trigger_report_ids)} action={rep.action} "
                f"human={rep.human_decision.action if rep.human_decision else None} "
                f"effective={rep.human_action_effective} "
                f"alert_drafted_after_confirmation={rep.alert_drafted is not None}"
            )
            if rep.new_route is not None:
                lines.append(
                    f"    old route: {' -> '.join(rep.old_route.node_path)}"
                )
                lines.append(
                    f"    new route: {' -> '.join(rep.new_route.node_path)} (cost {rep.new_route.cost:.1f}s)"
                )
    else:
        lines.append("  replans: 0")
    lines.append(f"  reports observed after decision: {list(trip.reports_seen_after_decision)}")
    lines.append(
        f"  outcome: {demo.outcome.status} | safe_arrival={demo.outcome.safe_arrival} | "
        f"travel_time_min="
        + (
            f"{demo.outcome.travel_time_s / 60.0:.2f}"
            if demo.outcome.travel_time_s is not None
            else "n/a"
        )
        + f" | nodes_expanded_total={trip.nodes_expanded_total} | replans={trip.replan_count}"
    )
    if trip.referral is not None:
        lines.append(
            f"  final referral: {trip.referral.reason_code} -> {trip.referral.recommended_human_action}"
        )
    lines.append(
        f"  outcome check (evaluation side only): has_passable_route_at_dispatch="
        f"{demo.has_passable_route_at_dispatch}"
    )
    return "\n".join(lines)
