from __future__ import annotations

from floodroute.incident import FloodIncident, ScenarioState
from floodroute.reports import ClosureReport
from floodroute.vertical_slice import default_scenario, load_assets, run_vertical_slice
from floodroute.risk import assess_risk
from floodroute.search import run_search


def test_graph_loads_and_has_directed_edges():
    graph, units, configs, summary = load_assets()
    assert len(graph.nodes) > 0
    assert len(graph.edges) > 0
    # directed: at least one edge has distinct u->v
    e = next(iter(graph.edges.values()))
    assert e.u != e.v
    assert e.segment_id


def test_incident_apply_and_reset_without_mutating_graph():
    graph, units, configs, _ = load_assets()
    scenario = default_scenario(graph, units, configs)
    state = ScenarioState()
    before = len(graph.edges)
    applied = state.apply_incident(scenario.incident, report_time_s=600.0, reliability=1.0)
    assert applied.status == "applied"
    assert len(state.applied_reports) == 1
    assert state.applied_reports[0].edge_id == scenario.incident.affected_segment_ids[0]
    assert len(graph.edges) == before
    state.reset()
    assert state.status == "clear"
    assert state.applied_reports == ()
    assert len(graph.edges) == before


def test_route_before_and_after_closure_respects_closed_segment():
    graph, units, configs, _ = load_assets()
    scenario = default_scenario(graph, units, configs)
    selected = next(u for u in units if u.unit_id == scenario.selected_unit_id)
    before = run_search("B1", graph, selected.node_id, scenario.goal_node)
    assert before.found
    assert scenario.incident.affected_segment_ids[0] in before.segment_path

    report = ClosureReport(report_id="t1", edge_id=scenario.incident.affected_segment_ids[0], status="closed", report_time_s=0.0, reliability=1.0, channel="sim")
    risk = assess_risk([report], decision_time_s=0.0, config=configs.model)
    after = run_search("P1", graph, selected.node_id, scenario.goal_node, risk=risk, config=configs.model)
    assert after.found
    assert scenario.incident.affected_segment_ids[0] not in after.segment_path


def test_unreachable_destination_handled():
    graph, units, configs, _ = load_assets()
    # close all outgoing edges from a node by closing segments touching it
    # use isolated synthetic goal by blocking all edges around D4
    target = "D4"
    segments = []
    for e in graph.edges.values():
        if e.u == target or e.v == target:
            segments.append(e.segment_id)
    segments = sorted(set(segments))
    reports = [ClosureReport(report_id=f"r{i}", edge_id=s, status="closed", report_time_s=0.0, reliability=1.0, channel="sim") for i, s in enumerate(segments)]
    risk = assess_risk(reports, decision_time_s=0.0, config=configs.model)
    res = run_search("P1", graph, "A0", target, risk=risk, config=configs.model)
    assert not res.found
    assert res.reason == "no_path"


def test_vertical_slice_confirm_records_dispatch():
    r = run_vertical_slice(dispatcher_action="confirm", method="P1")
    assert r["graph"]["synthetic"] is True
    assert r["incident_created"]["incident_id"] == "INC-VS-001"
    assert len(r["closure_applied"]["reports"]) == 1
    assert r["closure_applied"]["original_graph_unchanged"] is True
    assert any(u["available"] for u in r["responder_units"])
    rec = r["recommendation"]
    assert rec["status"] == "recommend"
    assert rec["recommendation"]["unit_id"]
    assert r["recommendation_explanation"]
    trip = r["trip_result"]
    assert trip["initial_human_decision"]["action"] == "confirm"
    assert trip["executed_unit_id"] is not None
    assert trip["arrived"] is True
    assert trip["human_rejected"] is False
    assert r["reset_demo"]["reports_after_reset"] == 0


def test_vertical_slice_reject_does_not_dispatch():
    r = run_vertical_slice(dispatcher_action="reject", reason="unsafe", method="P1")
    trip = r["trip_result"]
    assert trip["initial_human_decision"]["action"] == "reject"
    assert trip["human_rejected"] is True
    assert trip["executed_unit_id"] is None
    assert trip["alert"] is None


def test_vertical_slice_override_records_selected_unit():
    r = run_vertical_slice(dispatcher_action="override", override_unit_id="U1", reason="dispatcher_preference", method="P1")
    trip = r["trip_result"]
    assert trip["initial_human_decision"]["action"] == "override"
    assert trip["initial_human_decision"]["override_unit_id"] == "U1"
    assert trip["executed_unit_id"] == "U1"
    assert trip["arrived"] is True
    assert trip["alert"] is not None
