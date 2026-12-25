"""Replanning tests (T10): agent-level relevance and simulated trip integration."""

from __future__ import annotations

import pytest

from floodroute.agent import (
    FloodRouteAgent,
    ReplanRequest,
    route_remaining_segments,
)
from floodroute.engine import run_trip
from floodroute.human import HumanDecision
from floodroute.reports import ClosureReport, DistressReport
from floodroute.search import run_search
from floodroute.units import Unit


def _report(edge_id="G--Y", status="closed", t=1000.0, reliability=0.9, report_id="r1"):
    return ClosureReport(
        report_id=report_id,
        edge_id=edge_id,
        status=status,
        report_time_s=t,
        reliability=reliability,
        channel="simulated_field_report",
    )


def _distress(t=1000.0):
    return DistressReport(
        incident_id="inc-1", lat=5.6000, lon=-0.1960, severity="high", reported_time_s=t
    )


def _route(diamond_graph, *, start="S", goal="G", method="B1", reports=(), risk=None, config=None):
    return run_search(method, diamond_graph, start, goal, risk=risk, config=config)


def _request(
    diamond_graph,
    configs,
    *,
    current_node="S",
    reports=(),
    triggers=(),
    method="P2",
    t=1000.0,
    replan_count=0,
    current_route=None,
    config=None,
    goal_node="G",
    unit=None,
):
    route = current_route or _route(diamond_graph, start="S", goal=goal_node)
    unit = unit or Unit("U1", "S")
    return ReplanRequest(
        case_id="case-replan",
        method=method,
        graph=diamond_graph,
        current_unit=unit,
        current_node=current_node,
        goal_node=goal_node,
        current_route=route,
        reports=tuple(reports),
        trigger_reports=tuple(triggers),
        decision_time_s=t,
        replan_count=replan_count,
        config=config or configs.model,
    )


# ---------------------------------------------------------------------------
# Agent-level replan policy
# ---------------------------------------------------------------------------


def test_non_p2_methods_never_replan(diamond_graph, configs):
    report = _report(t=995.0)
    for method in ("B0", "B1", "P1"):
        result = FloodRouteAgent().replan(
            _request(
                diamond_graph,
                configs,
                method=method,
                reports=[report],
                triggers=[report],
            )
        )
        assert result.triggered is False
        assert result.action == "no_change"
        assert result.decision is None
        assert result.trigger_report_ids == ()
        assert result.old_route.node_path == ("S", "Y", "G")


def test_replan_requires_current_node_on_route(diamond_graph, configs):
    with pytest.raises(ValueError, match="current_node"):
        FloodRouteAgent().replan(
            _request(diamond_graph, configs, current_node="X")
        )


def test_relevant_closure_triggers_replan_from_current_node(diamond_graph, configs):
    closure = _report(edge_id="G--Y", t=995.0, report_id="closure-1")
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            current_node="Y",
            reports=[closure],
            triggers=[closure],
        )
    )
    assert result.triggered is True
    assert result.action == "replan_recommend"
    assert result.trigger_report_ids == ("closure-1",)
    assert result.replan_count == 1
    assert result.old_route.node_path == ("S", "Y", "G")
    assert result.decision is not None
    assert result.decision.status == "recommend"
    rec = result.decision.recommendation
    assert rec is not None
    assert rec.unit_id == "U1"
    # The revised route starts at the unit's current node and avoids G--Y.
    assert rec.route.node_path[0] == "Y"
    assert rec.route.node_path[-1] == "G"
    assert "G--Y" not in rec.route.segment_path
    assert "closure-1" in rec.rationale
    assert rec.route.nodes_expanded == result.decision.nodes_expanded_total


def test_relevant_closure_with_reversed_endpoint_order_triggers_replan(diamond_graph, configs):
    # Graph segment ids are canonical ("G--Y"); a report written as "Y--G"
    # refers to the same physical road and must still trigger replanning.
    closure = _report(edge_id="Y--G", t=995.0, report_id="reversed-closure")
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            current_node="Y",
            reports=[closure],
            triggers=[closure],
        )
    )
    assert result.triggered is True
    assert result.action == "replan_recommend"
    assert result.trigger_report_ids == ("reversed-closure",)
    rec = result.decision.recommendation
    assert rec is not None
    assert "G--Y" not in rec.route.segment_path
    assert all(seg != "G--Y" for seg in rec.route.segment_path)


def test_replan_at_start_replaces_whole_route(diamond_graph, configs):
    closure = _report(edge_id="S--Y", t=995.0)
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, reports=[closure], triggers=[closure])
    )
    assert result.action == "replan_recommend"
    assert result.decision is not None and result.decision.recommendation is not None
    assert result.decision.recommendation.route.node_path == ("S", "X", "G")


@pytest.mark.parametrize(
    "trigger",
    [
        _report(edge_id="S--X", t=995.0, report_id="non-route"),
        _report(edge_id="X--G", t=995.0, report_id="non-route-2"),
    ],
)
def test_closure_off_current_remaining_route_is_ignored(diamond_graph, configs, trigger):
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, reports=[trigger], triggers=[trigger])
    )
    assert result.triggered is False
    assert result.action == "no_change"


def test_closure_on_already_traversed_segment_is_ignored(diamond_graph, configs):
    closure = _report(edge_id="S--Y", t=995.0)
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            current_node="Y",
            reports=[closure],
            triggers=[closure],
        )
    )
    assert result.triggered is False
    assert result.action == "no_change"
    assert result.old_route.node_path == ("S", "Y", "G")


def test_future_report_is_not_a_replan_trigger(diamond_graph, configs):
    future = _report(edge_id="G--Y", t=1000.5)
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, reports=[future], triggers=[future])
    )
    assert result.triggered is False


def test_stale_report_is_not_a_replan_trigger(diamond_graph, configs):
    stale = _report(edge_id="G--Y", t=99.0)  # age 901 > 900
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, reports=[stale], triggers=[stale])
    )
    assert result.triggered is False


def test_reopened_report_alone_is_not_a_trigger(diamond_graph, configs):
    reopened = _report(edge_id="G--Y", status="reopened", t=995.0, report_id="o1")
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, reports=[reopened], triggers=[reopened])
    )
    assert result.triggered is False


def test_reopened_report_conflicting_only_with_stale_closure_is_not_a_trigger(
    diamond_graph, configs
):
    # The closure is older than report_stale_after_s (900s), so risk assessment
    # discards it; a reopening report must not become a conflict trigger on the
    # strength of a stale opposing report.
    stale_closure = _report(edge_id="G--Y", status="closed", t=10.0, report_id="stale-c")
    reopened = _report(edge_id="G--Y", status="reopened", t=150.0, report_id="fresh-o")
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            current_node="Y",
            reports=[stale_closure, reopened],
            triggers=[reopened],
        )
    )
    assert result.triggered is False
    assert result.action == "no_change"


def test_reopened_report_conflicting_with_closure_triggers_abstention(
    diamond_graph, configs
):
    closure = _report(edge_id="G--Y", status="closed", t=950.0, report_id="c1")
    reopened = _report(edge_id="G--Y", status="reopened", t=1000.0, report_id="o1")
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            current_node="Y",
            reports=[closure, reopened],
            triggers=[reopened],
        )
    )
    assert result.triggered is True
    assert result.action == "abstain"
    assert result.decision is not None
    assert result.decision.referral is not None
    assert result.decision.referral.reason_code == "conflicting_reports"
    assert result.trigger_report_ids == ("o1",)


def test_replan_limit_reached_produces_referral(diamond_graph, configs):
    closure = _report(edge_id="G--Y", t=995.0)
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            reports=[closure],
            triggers=[closure],
            replan_count=configs.model.max_replans,
        )
    )
    assert result.triggered is True
    assert result.action == "abstain"
    assert result.replan_count == configs.model.max_replans + 1
    assert result.decision is not None and result.decision.referral is not None
    referral = result.decision.referral
    assert referral.reason_code == "replan_limit_reached"
    assert referral.evidence["replan_count"] == configs.model.max_replans + 1
    assert referral.evidence["max_replans"] == configs.model.max_replans
    assert referral.evidence["trigger_report_ids"] == ["r1"]


def test_replan_no_route_referral(diamond_graph, configs):
    reports = [
        _report(edge_id="G--Y", t=995.0, report_id="trigger"),
        _report(edge_id="S--X", t=995.0, report_id="block-detour"),
    ]
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, current_node="Y", reports=reports, triggers=reports[:1])
    )
    # Check geometry: at Y with G--Y closed and S--X closed there is no way to X/G.
    assert result.triggered is True
    assert result.action == "abstain"
    assert result.decision is not None and result.decision.referral is not None
    assert result.decision.referral.reason_code == "replan_no_route"
    assert result.decision.referral.evidence["search"]["found"] is False


def test_replan_cost_threshold_exceeded_referral(
    diamond_graph, configs, make_model_config
):
    strict = make_model_config(cost_threshold_s=5.0)
    closure = _report(edge_id="G--Y", t=995.0)
    result = FloodRouteAgent().replan(
        _request(
            diamond_graph,
            configs,
            reports=[closure],
            triggers=[closure],
            config=strict,
        )
    )
    assert result.action == "abstain"
    assert result.decision is not None and result.decision.referral is not None
    assert result.decision.referral.reason_code == "replan_cost_threshold_exceeded"
    assert result.decision.referral.best_available is not None
    assert result.decision.referral.best_available["cost"] > 5.0


def test_conflict_anywhere_in_active_reports_abstains_on_triggered_replan(
    diamond_graph, configs
):
    reports = [
        _report(edge_id="G--Y", t=995.0, report_id="trigger"),
        _report(edge_id="S--X", status="closed", t=996.0, report_id="x-closed"),
        _report(edge_id="S--X", status="reopened", t=997.0, report_id="x-open"),
    ]
    result = FloodRouteAgent().replan(
        _request(diamond_graph, configs, reports=reports, triggers=[reports[0]])
    )
    assert result.action == "abstain"
    assert result.decision.referral.reason_code == "conflicting_reports"


# ---------------------------------------------------------------------------
# Engine-level P2 replanning during a simulated trip
# ---------------------------------------------------------------------------


def _trip(
    diamond_graph,
    configs,
    reports,
    *,
    method="P2",
    dispatcher=None,
    decision_time=1000.0,
    config=None,
):
    return run_trip(
        case_id="trip-replan",
        method=method,
        graph=diamond_graph,
        units=[Unit("U1", "S")],
        distress_report=_distress(decision_time),
        closure_reports=reports,
        decision_time_s=decision_time,
        config=config or configs.model,
        dispatcher=dispatcher,
    )


def test_engine_p2_replans_mid_trip_on_new_closure(diamond_graph, configs):
    # Report occurs 10 s after dispatch, observed only when the unit reaches Y.
    closure = _report(edge_id="G--Y", t=1010.0, report_id="late-closure")
    trip = _trip(diamond_graph, configs, [closure], method="P2")
    assert trip.initial_decision.status == "recommend"
    assert trip.initial_decision.recommendation.route.node_path == ("S", "Y", "G")
    assert trip.replan_count == 1
    assert trip.arrived is True
    assert trip.abstained is False
    assert len(trip.replans) == 1
    record = trip.replans[0]
    assert record.node == "Y"
    assert record.action == "replan_recommend"
    assert record.trigger_report_ids == ("late-closure",)
    assert record.old_route.node_path == ("S", "Y", "G")
    assert record.new_route is not None
    assert record.new_route.node_path == ("Y", "S", "X", "G")
    # Trigger time is the node arrival time, never the earlier report time.
    assert record.triggered_at_s == pytest.approx(1000.0 + 230.0 / 13.9)
    assert record.triggered_at_s > closure.report_time_s
    assert record.human_action_effective == "confirmed"
    assert record.alert_drafted is not None
    assert record.alert_drafted["simulated"] is True
    assert trip.reports_seen_after_decision == ("late-closure",)
    # First traversal S->Y entered before closure; reroute never uses G--Y.
    assert trip.traversals[0].segment_id == "S--Y"
    assert all(t.segment_id != "G--Y" for t in trip.traversals)
    assert trip.traversals[-1].to_node == "G"
    assert trip.final_time_s > record.triggered_at_s


def test_engine_p1_has_no_replan_and_keeps_route(diamond_graph, configs):
    closure = _report(edge_id="G--Y", t=1010.0, report_id="late-closure")
    trip = _trip(diamond_graph, configs, [closure], method="P1")
    assert trip.replan_count == 0
    assert trip.replans == ()
    assert [t.segment_id for t in trip.traversals] == ["S--Y", "G--Y"]
    assert "late-closure" not in trip.reports_seen_after_decision


def test_engine_ignores_irrelevant_or_already_traversed_reports(diamond_graph, configs):
    reports = [
        _report(edge_id="S--Y", t=1010.0, report_id="already-traversed"),
        _report(edge_id="S--X", t=1010.0, report_id="off-route"),
    ]
    trip = _trip(diamond_graph, configs, reports, method="P2")
    assert trip.replan_count == 0
    assert [t.segment_id for t in trip.traversals] == ["S--Y", "G--Y"]
    assert set(trip.reports_seen_after_decision) == {"already-traversed", "off-route"}
    assert trip.abstained is False


def test_engine_report_at_decision_time_is_initial_not_replan(diamond_graph, configs):
    closure = _report(edge_id="G--Y", t=1000.0, report_id="initial-closure")
    trip = _trip(diamond_graph, configs, [closure], method="P2")
    assert trip.initial_decision.recommendation.route.node_path == ("S", "X", "G")
    assert trip.replan_count == 0
    assert trip.reports_available_at_decision == ("initial-closure",)
    assert trip.reports_seen_after_decision == ()


def test_engine_mid_trip_conflict_abstains(diamond_graph, configs):
    reports = [
        _report(edge_id="G--Y", status="closed", t=1005.0, report_id="c1"),
        _report(edge_id="G--Y", status="reopened", t=1010.0, report_id="o1"),
    ]
    trip = _trip(diamond_graph, configs, reports, method="P2")
    assert trip.abstained is True
    assert trip.arrived is False
    assert trip.replan_count == 1
    assert trip.referral is not None
    assert trip.referral.reason_code == "conflicting_reports"
    record = trip.replans[0]
    assert record.action == "abstain"
    assert record.new_route is None
    assert record.human_decision is None
    assert record.alert_drafted is None
    # Unit stopped at Y; did not continue on the uncertified route.
    assert [t.segment_id for t in trip.traversals] == ["S--Y"]
    assert trip.final_time_s == pytest.approx(1000.0 + 230.0 / 13.9)


def test_engine_mid_trip_replan_limit_abstains(diamond_graph, configs, make_model_config):
    no_replans = make_model_config(max_replans=0)
    closure = _report(edge_id="G--Y", t=1010.0)
    trip = _trip(diamond_graph, configs, [closure], method="P2", config=no_replans)
    assert trip.abstained is True
    assert trip.replan_count == 1
    assert trip.referral is not None
    assert trip.referral.reason_code == "replan_limit_reached"
    assert trip.replans[0].action == "abstain"
    assert [t.segment_id for t in trip.traversals] == ["S--Y"]


class _RejectReplanDispatcher:
    label = "test dispatcher (rejects replans)"

    def decide_initial(self, decision):
        return HumanDecision(action="confirm", reason="confirm initial")

    def decide_replan(self, decision, replan_number):
        return HumanDecision(action="reject", reason="dispatcher rejects revised route")


def test_engine_human_rejection_of_replan_halts_trip_without_alert(diamond_graph, configs):
    closure = _report(edge_id="G--Y", t=1010.0)
    trip = _trip(
        diamond_graph,
        configs,
        [closure],
        method="P2",
        dispatcher=_RejectReplanDispatcher(),
    )
    assert trip.human_rejected is True
    assert trip.abstained is False
    assert trip.arrived is False
    assert trip.referral is None
    assert trip.final_time_s == pytest.approx(1000.0 + 230.0 / 13.9)
    assert len(trip.replans) == 1
    record = trip.replans[0]
    assert record.action == "replan_recommend"
    assert record.human_decision is not None
    assert record.human_decision.action == "reject"
    assert record.human_action_effective == "rejected"
    assert record.alert_drafted is None
    assert record.executed_route_after is None
    # Initial alert existed (confirmed initial decision); no revised alert drafted.
    assert trip.alert is not None
    assert [t.segment_id for t in trip.traversals] == ["S--Y"]


def test_engine_no_reports_after_departure_is_simple_arrival(diamond_graph, configs):
    trip = _trip(diamond_graph, configs, [], method="P2")
    assert trip.arrived is True
    assert trip.replan_count == 0
    assert trip.final_time_s == pytest.approx(1000.0 + 2 * 230.0 / 13.9)
    assert trip.alert is not None
    assert trip.departure_time_s == 1000.0
    assert trip.nodes_expanded_total >= 1


def test_engine_reports_never_visible_before_node_arrival(diamond_graph, configs):
    # Report happens 1 s after dispatch but the first node arrival is ~16.5 s later.
    closure = _report(edge_id="S--X", t=1001.0, report_id="early-1")
    trip = _trip(diamond_graph, configs, [closure], method="P2")
    observed_event = next(e for e in trip.events if e.kind == "reports_observed")
    assert observed_event.time_s == pytest.approx(1000.0 + 230.0 / 13.9)
    # Not relevant to route, so no replan.
    assert trip.replan_count == 0
    assert trip.reports_seen_after_decision == ("early-1",)


def test_route_helper_matches_engine_remaining_segments(diamond_graph):
    route = _route(diamond_graph)
    assert route_remaining_segments(route, "S") == ("S--Y", "G--Y")
    assert route_remaining_segments(route, "Y") == ("G--Y",)
