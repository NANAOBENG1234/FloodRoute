"""Deterministic end-to-end vertical-slice demo for the FloodRoute prototype.

This module uses the existing synthetic fixture graph/units and the existing
agent/engine. It is simulation-only and non-authoritative.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from floodroute.agent import AgentInput, FloodRouteAgent
from floodroute.config import ConfigBundle, load_configs
from floodroute.engine import run_trip
from floodroute.graph.loader import load_graph
from floodroute.graph.model import Graph
from floodroute.human import HumanDecision
from floodroute.incident import FloodIncident, ScenarioState
from floodroute.reports import ClosureReport, DistressReport
from floodroute.risk import assess_risk
from floodroute.search import run_search
from floodroute.units import Unit, build_units_from_data

FIXTURE_DIR = Path(__file__).resolve().parents[2] / "data" / "fixtures"
GRAPH_PATH = FIXTURE_DIR / "fixture_graph.json"
UNITS_PATH = FIXTURE_DIR / "fixture_units.json"
CONFIG_DIR = Path(__file__).resolve().parents[2] / "configs"


@dataclass(frozen=True)
class VerticalSliceScenario:
    name: str
    case_id: str
    incident: FloodIncident
    distress_report: DistressReport
    decision_time_s: float
    start_note: str
    selected_unit_id: str
    goal_node: str


def load_assets() -> tuple[Graph, tuple[Unit, ...], ConfigBundle, dict[str, Any]]:
    configs = load_configs(CONFIG_DIR)
    result = load_graph(GRAPH_PATH, configs.speed_table)
    graph = result.graph
    units_doc = json.loads(UNITS_PATH.read_text(encoding="utf-8"))
    units = build_units_from_data(units_doc, graph)
    return graph, units, configs, result.summary.to_dict()


def default_scenario(graph: Graph, units: Sequence[Unit], configs: ConfigBundle) -> VerticalSliceScenario:
    # Deterministic synthetic case: nearest available unit to goal D4.
    distress = DistressReport(
        incident_id="INC-VS-001",
        lat=5.6075,
        lon=-0.21,
        severity="high",
        reported_time_s=600.0,
    )
    goal_node, _ = graph.nearest_node(distress.lat, distress.lon)
    candidates = [u for u in units if u.available]
    best = None
    for u in candidates:
        r = run_search("B1", graph, u.node_id, goal_node)
        if not r.found or r.travel_time_s is None:
            continue
        key = (r.travel_time_s, r.cost or 0.0, len(r.edge_path), u.unit_id)
        if best is None or key < best[0]:
            best = (key, u, r)
    assert best is not None
    _, chosen_unit, baseline = best
    chosen_segment = None
    for seg in baseline.segment_path:
        risk = assess_risk([ClosureReport(report_id="tmp", edge_id=seg, status="closed", report_time_s=0.0, reliability=1.0, channel="sim")], decision_time_s=0.0, config=configs.model)
        alt = run_search("P1", graph, chosen_unit.node_id, goal_node, risk=risk, config=configs.model)
        if alt.found and seg not in alt.segment_path:
            chosen_segment = seg
            break
    if chosen_segment is None:
        chosen_segment = baseline.segment_path[0] if baseline.segment_path else next(iter(graph.edges.values())).segment_id
    incident = FloodIncident(
        incident_id="INC-VS-001",
        affected_segment_ids=(chosen_segment,),
        severity="high",
        description=f"Simulated flood closes segment {chosen_segment}; road impassable (synthetic).",
        status="reported",
        location_node=goal_node,
    )
    return VerticalSliceScenario(
        name="synthetic-vertical-slice",
        case_id="vs-001",
        incident=incident,
        distress_report=distress,
        decision_time_s=600.0,
        start_note="Synthetic controlled scenario for demonstration only. Not real Accra data.",
        selected_unit_id=chosen_unit.unit_id,
        goal_node=goal_node,
    )


class FixedDispatcher:
    """Deterministic dispatcher for demo/tests."""

    label = "scripted simulated dispatcher (fixed action)"

    def __init__(self, action: str = "confirm", reason: str | None = None, override_unit_id: str | None = None):
        self._decision = HumanDecision(action=action, reason=reason, override_unit_id=override_unit_id)

    def decide_initial(self, decision):  # type: ignore[no-untyped-def]
        return self._decision

    def decide_replan(self, decision, replan_number):  # type: ignore[no-untyped-def]
        return self._decision


def run_vertical_slice(
    *,
    dispatcher_action: str = "confirm",
    override_unit_id: str | None = None,
    reason: str | None = None,
    method: str = "P1",
) -> dict[str, Any]:
    graph, units, configs, graph_summary = load_assets()
    scenario = default_scenario(graph, units, configs)
    state = ScenarioState()

    # 1. load graph
    # 2. create incident
    incident = scenario.incident
    # 3. apply closure (without mutating graph)
    applied = state.apply_incident(incident, report_time_s=scenario.decision_time_s, reliability=1.0)
    closure_reports = state.applied_reports

    # 4. available responder units
    available_units = [{"unit_id": u.unit_id, "type": u.kind, "current_location": u.node_id, "available": u.available} for u in units]

    # 5/6/7. recommendation
    agent = FloodRouteAgent()
    decision = agent.initial_decision(
        AgentInput(
            case_id=scenario.case_id,
            distress_report=scenario.distress_report,
            closure_reports=closure_reports,
            decision_time_s=scenario.decision_time_s,
            graph=graph,
            units=units,
            config=configs.model,
            method=method,
        )
    )

    selected_unit = next(u for u in units if u.unit_id == scenario.selected_unit_id)
    before = run_search("B1", graph, selected_unit.node_id, scenario.goal_node)
    after_risk = assess_risk(closure_reports, decision_time_s=scenario.decision_time_s, config=configs.model)
    after = run_search("P1", graph, selected_unit.node_id, scenario.goal_node, risk=after_risk, config=configs.model)

    # 8/9/10 dispatcher decision + record
    dispatcher = FixedDispatcher(action=dispatcher_action, reason=reason, override_unit_id=override_unit_id)
    trip = run_trip(
        case_id=scenario.case_id,
        method=method,
        graph=graph,
        units=units,
        distress_report=scenario.distress_report,
        closure_reports=closure_reports,
        decision_time_s=scenario.decision_time_s,
        config=configs.model,
        dispatcher=dispatcher,
    )

    # reset
    reset_state = ScenarioState()
    reset_state.apply_incident(incident, report_time_s=scenario.decision_time_s)
    before_reset = len(reset_state.applied_reports)
    reset_state.reset()

    rec = decision.recommendation
    explanation = rec.rationale if rec else (decision.referral.message if decision.referral else None)

    return {
        "scenario": {"name": scenario.name, "synthetic": True, "note": scenario.start_note, "case_id": scenario.case_id},
        "graph": {"graph_id": graph.graph_id, "version": graph.version, "nodes": len(graph.nodes), "edges": len(graph.edges), "synthetic": True, "summary": graph_summary},
        "incident_created": incident.to_dict(),
        "closure_applied": {
            "status": applied.status,
            "reports": [r.to_dict() for r in closure_reports],
            "original_graph_unchanged": len(graph.edges) == len(load_graph(GRAPH_PATH, configs.speed_table).graph.edges),
        },
        "responder_units": available_units,
        "route_before_closure": {
            "method": "B1", "from": selected_unit.node_id, "to": scenario.goal_node,
            "found": before.found, "node_path": list(before.node_path), "segment_path": list(before.segment_path),
            "travel_time_s": before.travel_time_s, "cost": before.cost,
        },
        "route_after_closure": {
            "method": "P1", "from": selected_unit.node_id, "to": scenario.goal_node,
            "found": after.found, "node_path": list(after.node_path), "segment_path": list(after.segment_path),
            "travel_time_s": after.travel_time_s, "cost": after.cost,
            "respects_closure": incident.affected_segment_ids[0] not in after.segment_path,
        },
        "recommendation": decision.to_dict(),
        "recommendation_explanation": explanation,
        "dispatcher_decision": {"action": dispatcher_action, "reason": reason, "override_unit_id": override_unit_id},
        "trip_result": trip.to_dict(),
        "reset_demo": {"reports_before_reset": before_reset, "reports_after_reset": len(reset_state.applied_reports), "status": reset_state.status},
    }
