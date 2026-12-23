"""Agent decision-policy and unit-selection tests (T5, T6, T11 and referral paths)."""

from __future__ import annotations

import pytest

from floodroute.agent import (
    AgentInput,
    FloodRouteAgent,
    OverrideError,
    route_remaining_segments,
)
from floodroute.reports import ClosureReport, DistressReport
from floodroute.search import RouteResult, run_search
from floodroute.units import Candidate, Unit, build_units_from_data, select_unit

G_LAT, G_LON = 5.6000, -0.1960  # node G on the diamond graph


def _distress(lat=G_LAT, lon=G_LON, t=1000.0):
    return DistressReport(
        incident_id="inc-1", lat=lat, lon=lon, severity="high", reported_time_s=t
    )


def _report(edge_id="G--Y", status="closed", t=995.0, reliability=0.9, report_id="r1"):
    return ClosureReport(
        report_id=report_id,
        edge_id=edge_id,
        status=status,
        report_time_s=t,
        reliability=reliability,
        channel="simulated_field_report",
    )


def _agent_input(
    graph,
    units,
    configs,
    *,
    reports=(),
    distress="default",
    method="P1",
    t=1000.0,
    input_error=None,
    overrides=None,
):
    if distress == "default":
        distress = _distress(t=t)
    params = dict(
        case_id="case-1",
        distress_report=distress,
        closure_reports=tuple(reports),
        decision_time_s=t,
        graph=graph,
        units=tuple(units),
        config=configs.model,
        method=method,
        input_error=input_error,
    )
    if overrides:
        params.update(overrides)
    return AgentInput(**params)


# ---------------------------------------------------------------------------
# Unit selection / T11
# ---------------------------------------------------------------------------


def test_t11_unit_ranking_tie_breaks_by_cost_then_time_then_unit_id():
    def candidate(unit_id, cost, travel_time):
        route = RouteResult(
            method="P1",
            found=True,
            node_path=("S", "G"),
            edge_path=("e1",),
            segment_path=("S--G",),
            cost=cost,
            travel_time_s=travel_time,
            nodes_expanded=1,
            frontier_peak=1,
            reason="ok",
        )
        return Candidate(Unit(unit_id, "S"), route)

    # Same cost: lower travel time wins.
    expensive_time = candidate("U1", 10.0, 20.0)
    faster = candidate("U9", 10.0, 10.0)
    assert sorted([expensive_time, faster], key=lambda c: c.rank_key)[0].unit.unit_id == "U9"
    # Same cost and travel time: lower unit ID wins.
    low_id = candidate("U2", 10.0, 10.0)
    high_id = candidate("U1", 10.0, 10.0)
    assert sorted([low_id, high_id], key=lambda c: c.rank_key)[0].unit.unit_id == "U1"
    # Lower cost always wins over shorter travel time.
    cheaper_slower = candidate("U5", 9.0, 50.0)
    assert sorted([faster, cheaper_slower], key=lambda c: c.rank_key)[0].unit.unit_id == "U5"


def test_t11_select_unit_is_deterministic_and_ignores_unavailable(
    diamond_graph, configs
):
    units = [
        Unit("U9", "S", available=True),
        Unit("U2", "S", available=True),
        Unit("U0", "S", available=False),
    ]
    result = select_unit(diamond_graph, units, "G", "B1")
    assert result.selected is not None
    assert result.selected.unit.unit_id == "U2"
    assert [c.unit.unit_id for c in result.ranked] == ["U2", "U9"]
    assert [u.unit_id for u in result.unavailable] == ["U0"]
    # Re-ordering the input units does not change the selection.
    again = select_unit(diamond_graph, list(reversed(units)), "G", "B1")
    assert [c.unit.unit_id for c in again.ranked] == ["U2", "U9"]
    # Unavailable units are never searched, so they contribute zero expansions.
    assert again.nodes_expanded_total == sum(c.route.nodes_expanded for c in again.ranked)


def test_select_unit_ranks_by_lower_cost_and_skips_failed_units(diamond_graph, configs):
    from floodroute.risk import assess_risk

    reports = [_report(edge_id="G--Y", t=999.0)]
    risk = assess_risk(reports, 1000.0, configs.model)
    units = [
        Unit("U1", "S"),
        Unit("U2", "X"),
        Unit("U3", "G"),
    ]
    result = select_unit(diamond_graph, units, "G", "P1", risk=risk, config=configs.model)
    # U3 is already at the goal (zero cost) and wins; U2 is closer than U1 detour.
    assert [c.unit.unit_id for c in result.ranked] == ["U3", "U2", "U1"]
    assert result.selected.unit.unit_id == "U3"


def test_select_unit_rejects_unknown_goal(diamond_graph):
    with pytest.raises(ValueError):
        select_unit(diamond_graph, [Unit("U1", "S")], "NOPE", "B0")


def test_build_units_from_fixture_rejects_bad_units(diamond_graph):
    from floodroute.units import UnitValidationError

    bad_sets = [
        {"units": []},
        {"units": [{"unit_id": "U1", "node_id": "MISSING"}]},
        {"units": [{"unit_id": "U1", "node_id": "S"}, {"unit_id": "U1", "node_id": "G"}]},
        {"units": [{"unit_id": "U1", "node_id": "S", "available": "yes"}]},
        {"units": [{"unit_id": "U1", "node_id": "S", "secret": "x"}]},
    ]
    for data in bad_sets:
        with pytest.raises(UnitValidationError):
            build_units_from_data(data, diamond_graph)


# ---------------------------------------------------------------------------
# T5: finite safe route yields a recommendation (and baselines ignore reports)
# ---------------------------------------------------------------------------


def test_t5_finite_safe_route_recommends_risk_aware_detour(
    diamond_graph, diamond_units, configs
):
    agent = FloodRouteAgent()
    closure = _report(edge_id="G--Y", t=995.0)
    inp = _agent_input(diamond_graph, diamond_units, configs, reports=[closure], method="P1")
    decision = agent.initial_decision(inp)
    assert decision.status == "recommend"
    assert decision.referral is None
    assert decision.recommendation is not None
    rec = decision.recommendation
    assert rec.unit_id == "U1"
    assert rec.route.node_path == ("S", "X", "G")
    assert "G--Y" not in rec.route.segment_path
    assert rec.risk_summary is not None
    assert rec.risk_summary["conflict_count"] == 0
    # Both directions of the closed physical segment carry infinite cost, and
    # the risk-aware route never uses it.
    assert decision.risk_assessment is not None
    assert decision.risk_assessment.is_impassable("Y--G")
    assert all(seg != "G--Y" for seg in rec.route.segment_path)


def test_t5_baselines_do_not_read_closure_reports(diamond_graph, diamond_units, configs):
    agent = FloodRouteAgent()
    closure = _report(edge_id="G--Y", t=995.0)
    for method in ("B0", "B1"):
        inp = _agent_input(
            diamond_graph, diamond_units, configs, reports=[closure], method=method
        )
        decision = agent.initial_decision(inp)
        assert decision.status == "recommend"
        assert decision.recommendation is not None
        assert decision.recommendation.route.node_path == ("S", "Y", "G")
        assert decision.recommendation.risk_summary is None
        assert decision.risk_assessment is None
        assert decision.reports_considered == ()
        assert "closure reports not used" in decision.recommendation.rationale


def test_t5_bseline_costs_are_travel_time_only(diamond_graph, diamond_units, configs):
    agent = FloodRouteAgent()
    closure = _report(edge_id="S--Y", t=999.0)
    inp = _agent_input(diamond_graph, diamond_units, configs, reports=[closure], method="B1")
    decision = agent.initial_decision(inp)
    assert decision.recommendation is not None
    assert decision.recommendation.route.cost == pytest.approx(
        decision.recommendation.route.travel_time_s
    )


def test_future_closure_report_does_not_change_initial_decision(
    diamond_graph, diamond_units, configs
):
    agent = FloodRouteAgent()
    future = _report(edge_id="G--Y", t=1000.5, report_id="future")
    inp = _agent_input(diamond_graph, diamond_units, configs, reports=[future], method="P1")
    decision = agent.initial_decision(inp)
    assert decision.status == "recommend"
    assert decision.recommendation is not None
    assert decision.recommendation.route.node_path == ("S", "Y", "G")
    assert "future" not in decision.reports_considered


def test_p1_picks_cheaper_alternative_when_only_residual_risk_on_fast_route(
    diamond_graph, diamond_units, configs, make_model_config
):
    # Closure report 500 s old: beyond hard-closure window, finite residual risk.
    # With a high lambda the residual penalty makes the longer detour cheaper.
    agent = FloodRouteAgent()
    residual = _report(edge_id="S--Y", t=500.0, reliability=0.95)
    high_lambda = make_model_config(lam=50.0)
    inp = _agent_input(
        diamond_graph,
        diamond_units,
        configs,
        reports=[residual],
        method="P1",
        overrides={"config": high_lambda},
    )
    decision = agent.initial_decision(inp)
    assert decision.status == "recommend"
    assert decision.recommendation is not None
    assert decision.recommendation.route.node_path == ("S", "X", "G")


# ---------------------------------------------------------------------------
# T6 and other abstention / referral triggers
# ---------------------------------------------------------------------------


def test_t6_location_outside_map_produces_snap_referral(
    diamond_graph, diamond_units, configs
):
    agent = FloodRouteAgent()
    distress = _distress(lat=5.72, lon=-0.05)
    decision = agent.initial_decision(
        _agent_input(diamond_graph, diamond_units, configs, distress=distress)
    )
    assert decision.status == "abstain"
    assert decision.recommendation is None
    assert decision.referral is not None
    assert decision.referral.reason_code == "snap_distance_exceeded"
    assert decision.referral.evidence["threshold_m"] == configs.model.snap_distance_m
    assert decision.referral.evidence["snap_distance_m"] > configs.model.snap_distance_m
    assert decision.referral.recommended_human_action


def test_missing_distress_report_produces_structured_referral(
    diamond_graph, diamond_units, configs
):
    agent = FloodRouteAgent()
    decision = agent.initial_decision(
        _agent_input(
            diamond_graph,
            diamond_units,
            configs,
            distress=None,
            input_error="malformed report: missing lat",
        )
    )
    assert decision.status == "abstain"
    assert decision.referral is not None
    assert decision.referral.reason_code == "malformed_distress_report"
    assert "missing lat" in decision.referral.evidence["input_error"]


def test_no_available_units_produces_referral(diamond_graph, configs):
    units = [Unit("U1", "S", available=False), Unit("U2", "X", available=False)]
    decision = FloodRouteAgent().initial_decision(
        _agent_input(diamond_graph, units, configs, method="P1")
    )
    assert decision.status == "abstain"
    assert decision.referral is not None
    assert decision.referral.reason_code == "no_available_units"
    assert decision.referral.evidence["available_unit_ids"] == []
    assert sorted(decision.referral.evidence["unavailable_unit_ids"]) == ["U1", "U2"]


def test_no_finite_route_produces_no_route_referral(diamond_graph, diamond_units, configs):
    reports = [
        _report(edge_id="G--Y", report_id="r1", t=999.0),
        _report(edge_id="S--X", report_id="r2", t=999.0),
        _report(edge_id="G--X", report_id="r3", t=999.0),
    ]
    decision = FloodRouteAgent().initial_decision(
        _agent_input(diamond_graph, diamond_units, configs, reports=reports, method="P1")
    )
    assert decision.status == "abstain"
    assert decision.referral is not None
    assert decision.referral.reason_code == "no_route"
    assert decision.referral.evidence["available_units_searched"] == ["U1"]
    assert decision.referral.evidence["failed"]


def test_b1_with_no_physical_path_produces_no_route(
    diamond_graph, diamond_units, configs
):
    # Removing all outgoing edges from S makes the route impossible even for B1.
    from floodroute.graph.model import Graph

    nodes = list(diamond_graph.nodes.values())
    edges = [e for e in diamond_graph.edges.values() if e.u != "S"]
    graph = Graph("no-outgoing", "test", nodes, edges, diamond_graph.v_max_mps)
    decision = FloodRouteAgent().initial_decision(
        _agent_input(graph, diamond_units, configs, method="B1")
    )
    assert decision.status == "abstain"
    assert decision.referral is not None
    assert decision.referral.reason_code == "no_route"


def test_conflicting_reports_trigger_abstention(diamond_graph, diamond_units, configs):
    reports = [
        _report(edge_id="G--Y", status="closed", t=999.0, report_id="c1"),
        _report(edge_id="Y--G", status="reopened", t=1000.0, report_id="o1"),
    ]
    decision = FloodRouteAgent().initial_decision(
        _agent_input(diamond_graph, diamond_units, configs, reports=reports, method="P2")
    )
    assert decision.status == "abstain"
    assert decision.referral is not None
    assert decision.referral.reason_code == "conflicting_reports"
    assert len(decision.referral.evidence["conflicts"]) == 1
    conflict = decision.referral.evidence["conflicts"][0]
    assert conflict["segment_id"] == "G--Y"
    assert conflict["closed_report_ids"] == ["c1"]
    assert conflict["reopened_report_ids"] == ["o1"]


def test_conflict_on_unrelated_segment_still_abstains_conservative_rule(
    diamond_graph, diamond_units, configs
):
    reports = [
        _report(edge_id="S--X", status="closed", t=900.0, report_id="c1"),
        _report(edge_id="S--X", status="reopened", t=901.0, report_id="o1"),
    ]
    decision = FloodRouteAgent().initial_decision(
        _agent_input(diamond_graph, diamond_units, configs, reports=reports, method="P1")
    )
    assert decision.status == "abstain"
    assert decision.referral.reason_code == "conflicting_reports"


def test_cost_threshold_exceeded_produces_referral(
    diamond_graph, diamond_units, configs, make_model_config
):
    strict = make_model_config(cost_threshold_s=10.0)
    agent = FloodRouteAgent()
    decision = agent.initial_decision(
        _agent_input(
            diamond_graph,
            diamond_units,
            configs,
            method="P1",
            overrides={"config": strict},
        )
    )
    assert decision.status == "abstain"
    assert decision.referral is not None
    assert decision.referral.reason_code == "cost_threshold_exceeded"
    assert decision.referral.best_available is not None
    assert decision.referral.best_available["cost"] > 10.0
    assert decision.referral.best_available["unit_id"] == "U1"


def test_all_referrals_have_required_structured_fields(
    diamond_graph, diamond_units, configs
):
    # A representative referral from each family: snap, conflict, no route, cost.
    strict = configs.model.__class__(
        version="strict",
        lam=configs.model.lam,
        cost_threshold_s=1.0,
        snap_distance_m=configs.model.snap_distance_m,
        risk_tau_s=configs.model.risk_tau_s,
        hard_closure_max_age_s=configs.model.hard_closure_max_age_s,
        report_stale_after_s=configs.model.report_stale_after_s,
        conflict_window_s=configs.model.conflict_window_s,
        max_replans=configs.model.max_replans,
    )
    agent = FloodRouteAgent()
    referrals = [
        agent.initial_decision(
            _agent_input(
                diamond_graph,
                diamond_units,
                configs,
                distress=_distress(lat=5.72, lon=-0.05),
            )
        ).referral,
        agent.initial_decision(
            _agent_input(
                diamond_graph,
                diamond_units,
                configs,
                reports=[
                    _report(edge_id="G--Y", report_id="c", status="closed"),
                    _report(edge_id="G--Y", report_id="o", status="reopened", t=996.0),
                ],
                method="P2",
            )
        ).referral,
        agent.initial_decision(
            _agent_input(
                diamond_graph,
                diamond_units,
                configs,
                method="P1",
                overrides={"config": strict},
            )
        ).referral,
    ]
    for referral in referrals:
        assert referral is not None
        assert referral.reason_code
        assert referral.message
        assert isinstance(referral.evidence, dict) and referral.evidence
        assert referral.recommended_human_action
        payload = referral.to_dict()
        assert payload["reason_code"] == referral.reason_code


# ---------------------------------------------------------------------------
# Dispatcher override support
# ---------------------------------------------------------------------------


def test_override_selects_dispatcher_unit_and_records_reason(
    diamond_graph, configs
):
    units = [
        Unit("U1", "S"),
        Unit("U2", "X"),
        Unit("U3", "Y", available=False),
    ]
    reports = [
        _report(edge_id="G--Y", report_id="r1", t=999.0),
        _report(edge_id="S--X", report_id="r2", t=999.0),
    ]
    inp = _agent_input(diamond_graph, units, configs, reports=reports, method="P1")
    agent = FloodRouteAgent()
    initial = agent.initial_decision(inp)
    assert initial.status == "recommend"
    assert initial.recommendation.unit_id == "U2"
    # With S--X closed and G--Y closed there is no route from S, so overriding
    # to U1 must fail rather than invent a route.
    with pytest.raises(OverrideError, match="no finite-cost route"):
        agent.override_decision(inp, "U1", reason="unit already on scene")
    # Use an open scenario to test valid override and invalid unit handling.
    open_inp = _agent_input(diamond_graph, units, configs, method="P1")
    chosen = agent.override_decision(open_inp, "U1", reason="dispatcher preference")
    assert chosen.recommendation is not None
    assert chosen.recommendation.unit_id == "U1"
    assert "Dispatcher override" in chosen.recommendation.rationale
    assert "dispatcher preference" in chosen.recommendation.rationale
    with pytest.raises(OverrideError, match="unknown override unit"):
        agent.override_decision(open_inp, "U404")
    with pytest.raises(OverrideError, match="not available"):
        agent.override_decision(open_inp, "U3")


def test_override_rejects_malformed_or_unsnappable_case(diamond_graph, configs):
    units = [Unit("U1", "S")]
    agent = FloodRouteAgent()
    missing = _agent_input(diamond_graph, units, configs, distress=None)
    with pytest.raises(OverrideError, match="malformed"):
        agent.override_decision(missing, "U1")
    far = _agent_input(
        diamond_graph, units, configs, distress=_distress(lat=5.72, lon=-0.05)
    )
    with pytest.raises(OverrideError, match="snap"):
        agent.override_decision(far, "U1")


def test_route_remaining_segments_helper(diamond_graph):
    route = run_search("B1", diamond_graph, "S", "G")
    assert route.node_path == ("S", "Y", "G")
    assert route_remaining_segments(route, "S") == route.segment_path
    assert route_remaining_segments(route, "Y") == route.segment_path[1:]
    assert route_remaining_segments(route, "G") == ()
    with pytest.raises(ValueError):
        route_remaining_segments(route, "X")


def test_agent_rejects_invalid_method_and_config(diamond_graph, diamond_units, configs):
    agent = FloodRouteAgent()
    with pytest.raises(ValueError):
        agent.initial_decision(
            _agent_input(diamond_graph, diamond_units, configs, method="B9")
        )
    with pytest.raises(ValueError):
        agent.initial_decision(
            _agent_input(
                diamond_graph,
                diamond_units,
                configs,
                overrides={"config": {"lam": 1.0}},
            )
        )
    with pytest.raises(ValueError):
        agent.initial_decision(
            _agent_input(diamond_graph, diamond_units, configs, t=-1.0)
        )
