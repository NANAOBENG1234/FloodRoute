"""Human-dispatcher gate, simulated alert safety, and engine execution tests."""

from __future__ import annotations

import pytest

from floodroute.agent import FloodRouteAgent
from floodroute.engine import ConfirmingDispatcher, run_trip
from floodroute.human import (
    AlertNotConfirmedError,
    HumanDecision,
    HumanDecisionError,
    draft_simulated_alert,
    scripted_confirm,
)
from floodroute.reports import ClosureReport, DistressReport
from floodroute.units import Unit


def _distress(t=1000.0):
    return DistressReport(
        incident_id="inc-1", lat=5.6000, lon=-0.1960, severity="high", reported_time_s=t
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


# ---------------------------------------------------------------------------
# Human decision object + alert gate
# ---------------------------------------------------------------------------


def test_human_decision_validation():
    assert scripted_confirm().action == "confirm"
    HumanDecision(action="reject")
    HumanDecision(action="reject", reason="not safe")
    HumanDecision(action="override", override_unit_id="U2", reason="local knowledge")
    with pytest.raises(HumanDecisionError):
        HumanDecision(action="approve")
    with pytest.raises(HumanDecisionError):
        HumanDecision(action="override")
    with pytest.raises(HumanDecisionError):
        HumanDecision(action="confirm", override_unit_id="U2")
    with pytest.raises(HumanDecisionError):
        HumanDecision(action="reject", reason=123)  # type: ignore[arg-type]


def test_alert_gate_blocks_rejection():
    reject = HumanDecision(action="reject", reason="no")
    with pytest.raises(AlertNotConfirmedError):
        draft_simulated_alert(
            "U1", ("S", "G"), reject, incident_id="case-1"
        )


def test_alert_gate_accepts_confirmation_and_override_and_is_labelled():
    for decision in (
        HumanDecision(action="confirm", reason="ok"),
        HumanDecision(action="override", override_unit_id="U2", reason="choose U2"),
    ):
        alert = draft_simulated_alert(
            "U2",
            ("S", "X", "G"),
            decision,
            incident_id="case-1",
            dispatch_officer_label="scripted test dispatcher",
        )
        assert alert["simulated"] is True
        assert alert["non_authoritative"] is True
        assert "SIMULATED" in alert["banner"]
        assert "NOT FOR REAL DISPATCH" in alert["banner"]
        assert alert["recommended_unit_id"] == "U2"
        assert alert["route_node_path"] == ["S", "X", "G"]
        assert alert["confirmation_action"] == decision.action
        assert alert["confirmed_by"] == "scripted test dispatcher"


# ---------------------------------------------------------------------------
# Engine: confirmation / rejection / override / abstention
# ---------------------------------------------------------------------------


class _RecordingDispatcher:
    def __init__(self, initial_action="confirm", replan_action="confirm"):
        self.initial_action = initial_action
        self.replan_action = replan_action
        self.calls = []

    label = "recording simulated dispatcher"

    def decide_initial(self, decision):
        self.calls.append(("initial", decision.case_id))
        if self.initial_action == "confirm":
            return HumanDecision(action="confirm", reason="test confirm")
        if self.initial_action == "reject":
            return HumanDecision(action="reject", reason="test reject")
        raise AssertionError("override requires a unit id")

    def decide_replan(self, decision, replan_number):
        self.calls.append(("replan", replan_number))
        return HumanDecision(action="confirm", reason="test replan confirm")


class _OverrideDispatcher:
    label = "override simulated dispatcher"

    def __init__(self, unit_id, reason="dispatcher chooses a different unit"):
        self.unit_id = unit_id
        self.reason = reason

    def decide_initial(self, decision):
        return HumanDecision(action="override", override_unit_id=self.unit_id, reason=self.reason)

    def decide_replan(self, decision, replan_number):
        return HumanDecision(action="confirm", reason="test confirm")


def _run(
    diamond_graph,
    configs,
    *,
    units=None,
    reports=(),
    method="P2",
    dispatcher=None,
    distress="default",
    config=None,
):
    units = units if units is not None else [Unit("U1", "S")]
    if distress == "default":
        distress = _distress()
    return run_trip(
        case_id="engine-case",
        method=method,
        graph=diamond_graph,
        units=units,
        distress_report=distress,
        closure_reports=reports,
        decision_time_s=1000.0,
        config=config or configs.model,
        dispatcher=dispatcher,
    )


def test_engine_confirm_orders_events_and_drafts_alert_after_confirmation(
    diamond_graph, configs
):
    trip = _run(diamond_graph, configs, method="B1")
    kinds = [event.kind for event in trip.events]
    assert kinds[:4] == ["observation", "initial_decision", "human_decision", "alert_drafted"]
    assert kinds[-1] == "arrived"
    assert trip.initial_human_decision is not None
    assert trip.initial_human_decision.action == "confirm"
    assert trip.alert is not None
    assert trip.alert["simulated"] is True
    assert trip.alert["confirmed_by"] == ConfirmingDispatcher.label
    assert trip.alert["recommended_unit_id"] == "U1"
    assert trip.arrived is True
    assert trip.abstained is False
    assert trip.human_rejected is False
    assert trip.referral is None
    assert [t.segment_id for t in trip.traversals] == ["S--Y", "G--Y"]
    assert trip.executed_unit_id == "U1"
    assert trip.final_time_s == pytest.approx(1000.0 + 2 * 230.0 / 13.9)


def test_engine_confirmation_required_before_any_alert(diamond_graph, configs):
    dispatcher = _RecordingDispatcher(initial_action="confirm")
    trip = _run(diamond_graph, configs, dispatcher=dispatcher, method="B1")
    assert dispatcher.calls == [("initial", "engine-case")]
    human_event = next(e for e in trip.events if e.kind == "human_decision")
    alert_event = next(e for e in trip.events if e.kind == "alert_drafted")
    assert human_event.time_s <= alert_event.time_s
    assert trip.alert["confirmation_reason"] == "test confirm"


def test_engine_reject_initial_means_no_alert_no_execution(diamond_graph, configs):
    dispatcher = _RecordingDispatcher(initial_action="reject")
    trip = _run(diamond_graph, configs, dispatcher=dispatcher, method="B1")
    assert trip.human_rejected is True
    assert trip.abstained is False
    assert trip.alert is None
    assert trip.executed_unit_id is None
    assert trip.executed_route is None
    assert trip.traversals == ()
    assert trip.arrived is False
    assert trip.referral is None
    assert trip.final_time_s is None
    assert trip.replan_count == 0
    assert [e.kind for e in trip.events] == ["observation", "initial_decision", "human_decision"]
    assert all(e.kind != "alert_drafted" for e in trip.events)


def test_engine_abstention_makes_no_human_decision_and_no_alert(diamond_graph, configs):
    dispatcher = _RecordingDispatcher()
    trip = _run(
        diamond_graph,
        configs,
        units=[Unit("U1", "S", available=False)],
        dispatcher=dispatcher,
    )
    assert trip.abstained is True
    assert trip.alert is None
    assert trip.initial_human_decision is None
    assert trip.executed_unit_id is None
    assert trip.referral is not None
    assert trip.referral.reason_code == "no_available_units"
    assert dispatcher.calls == []
    assert [e.kind for e in trip.events] == ["observation", "initial_decision"]


def test_engine_malformed_distress_abstains_without_alert(diamond_graph, configs):
    dispatcher = _RecordingDispatcher()
    trip = run_trip(
        case_id="malformed",
        method="P2",
        graph=diamond_graph,
        units=[Unit("U1", "S")],
        distress_report=None,
        closure_reports=[],
        decision_time_s=1000.0,
        config=configs.model,
        dispatcher=dispatcher,
        input_error="missing fields",
    )
    assert trip.abstained is True
    assert trip.alert is None
    assert trip.referral.reason_code == "malformed_distress_report"
    assert dispatcher.calls == []


def test_engine_override_replaces_recommendation_and_logs_it(diamond_graph, configs):
    units = [Unit("U1", "S"), Unit("U2", "X"), Unit("U3", "Y", available=False)]
    # Close the direct fast path: U2 (at X) is nearest, initial agent picks U2.
    reports = [_report(edge_id="G--Y", t=995.0)]
    dispatcher = _OverrideDispatcher("U1")
    trip = _run(
        diamond_graph,
        configs,
        units=units,
        reports=reports,
        method="P1",
        dispatcher=dispatcher,
    )
    assert trip.initial_decision.recommendation.unit_id == "U2"
    assert trip.initial_override_decision is not None
    assert trip.effective_recommendation_decision is trip.initial_override_decision
    assert trip.effective_recommendation_decision.recommendation.unit_id == "U1"
    assert trip.initial_human_decision.action == "override"
    assert trip.initial_human_decision.override_unit_id == "U1"
    assert trip.executed_unit_id == "U1"
    assert trip.executed_route.node_path == ("S", "X", "G")
    assert trip.alert is not None
    assert trip.alert["recommended_unit_id"] == "U1"
    assert trip.alert["route_node_path"] == ["S", "X", "G"]
    assert trip.alert["confirmation_action"] == "override"
    assert [t.segment_id for t in trip.traversals] == ["S--X", "G--X"]
    assert trip.arrived is True
    # Both the initial search and the override search are counted.
    assert trip.nodes_expanded_total == (
        trip.initial_decision.nodes_expanded_total
        + trip.initial_override_decision.nodes_expanded_total
    )


def test_engine_override_to_unavailable_unit_raises(diamond_graph, configs):
    from floodroute.agent import OverrideError

    units = [Unit("U1", "S"), Unit("U3", "Y", available=False)]
    dispatcher = _OverrideDispatcher("U3")
    with pytest.raises(OverrideError, match="not available"):
        _run(diamond_graph, configs, units=units, dispatcher=dispatcher, method="B1")


def test_engine_b0_and_b1_ignore_closure_stream(diamond_graph, configs):
    reports = [
        _report(edge_id="G--Y", t=995.0, report_id="before"),
        _report(edge_id="G--Y", t=1005.0, report_id="after"),
    ]
    for method in ("B0", "B1"):
        trip = _run(diamond_graph, configs, reports=reports, method=method)
        assert trip.arrived is True
        assert [t.segment_id for t in trip.traversals] == ["S--Y", "G--Y"]
        assert trip.replan_count == 0
        assert trip.reports_seen_after_decision == ()
