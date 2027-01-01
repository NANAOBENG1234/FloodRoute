from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from floodroute.api import ScenarioService, create_server, reset_service
from floodroute.reports import ClosureReport
from floodroute.risk import assess_risk
from floodroute.search import run_search


@pytest.fixture()
def svc():
    # fresh service for each test
    s = ScenarioService()
    return s


def test_unavailable_responder_cannot_be_confirmed(svc):
    svc.recommend({"method": "P1"})
    # make recommended unit unavailable by direct mutation of in-memory fixture state for test
    rec_unit = svc.last_recommendation["decision"]["recommendation"]["unit_id"]
    for u in svc.units:
        if u.unit_id == rec_unit:
            # dataclass frozen? create modified object
            object.__setattr__(u, "available", False)
    with pytest.raises(ValueError):
        svc.dispatch("confirm", {})


def test_unavailable_responder_cannot_be_overridden_to(svc):
    svc.recommend({"method": "P1"})
    # U4 is unavailable in fixture
    with pytest.raises(ValueError):
        svc.dispatch("override", {"override_unit_id": "U4", "reason": "test"})


def test_closed_route_cannot_be_confirmed(svc):
    svc.recommend({"method": "P1"})
    rec = svc.last_recommendation["decision"]["recommendation"]
    # close every segment on recommended route
    for i, seg in enumerate(rec["route"]["segment_path"], start=1):
        svc.state.applied_reports = tuple(list(svc.state.applied_reports) + [
            ClosureReport(report_id=f"x{i}", edge_id=seg, status="closed", report_time_s=0.0, reliability=1.0, channel="test")
        ])
    with pytest.raises(ValueError):
        svc.dispatch("confirm", {})


def test_override_cannot_bypass_graph_directionality(svc):
    svc.recommend({"method": "P1"})
    # override to an available unit; recomputed route must be valid directed path
    result = svc.dispatch("override", {"override_unit_id": "U1", "reason": "operator choice"})
    route = result["trip_result"]["executed_route"]
    assert route is not None
    nodes = route["node_path"]
    # verify each hop is a real directed edge in graph
    for a, b in zip(nodes, nodes[1:]):
        assert any(e.u == a and e.v == b for e in svc.graph.edges.values())


def test_unreachable_destination_cannot_be_dispatched(svc):
    svc.recommend({"method": "P1"})
    # close all segments touching goal node
    goal = svc.scenario.goal_node
    segs = sorted({e.segment_id for e in svc.graph.edges.values() if e.u == goal or e.v == goal})
    for i, seg in enumerate(segs, start=1):
        svc.state.applied_reports = tuple(list(svc.state.applied_reports) + [
            ClosureReport(report_id=f"g{i}", edge_id=seg, status="closed", report_time_s=0.0, reliability=1.0, channel="test")
        ])
    with pytest.raises(ValueError):
        svc.dispatch("confirm", {})


def test_rejected_recommendation_does_not_create_successful_dispatch(svc):
    svc.recommend({"method": "P1"})
    result = svc.dispatch("reject", {"reason": "not safe"})
    trip = result["trip_result"]
    assert trip["human_rejected"] is True
    assert trip["executed_unit_id"] is None
    assert trip["alert"] is None
    assert result["status"] == "rejected"


def test_invalid_decisions_do_not_corrupt_history(svc):
    svc.recommend({"method": "P1"})
    before = len(svc.history)
    with pytest.raises(ValueError):
        svc.dispatch("override", {"override_unit_id": "U4", "reason": "bad"})
    with pytest.raises(ValueError):
        svc.dispatch("reject", {})  # missing reason
    # history should only contain successful dispatches
    assert len(svc.history) == before
    # valid confirm still works after failed invalid attempts
    ok = svc.dispatch("confirm", {})
    assert len(svc.history) == before + 1
    assert ok["status"] == "dispatched"


def test_reset_does_not_mutate_original_graph_or_erase_history_semantics(svc):
    graph_edges_before = len(svc.graph.edges)
    svc.create_incident({"segment_id": svc.scenario.incident.affected_segment_ids[0], "severity": "high", "description": "x"})
    svc.recommend({"method": "P1"})
    svc.dispatch("confirm", {})
    assert len(svc.history) == 1
    # reset scenario state
    status = svc.reset()
    assert status["incident"] is None
    assert status["applied_reports"] == []
    assert len(svc.graph.edges) == graph_edges_before
    # reset creates fresh service state; history cleared by reset() by design (new scenario session)
    assert svc.history == []
    # graph fixture file unchanged / reload same
    s2 = ScenarioService()
    assert len(s2.graph.edges) == graph_edges_before


def _http_json(method, url, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, method=method, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))


def test_api_http_smoke():
    reset_service()
    server = create_server("127.0.0.1", 0)
    port = server.server_address[1]
    th = threading.Thread(target=server.serve_forever)
    th.daemon = True
    th.start()
    base = f"http://127.0.0.1:{port}"
    try:
        status, body = _http_json('GET', base + '/health')
        assert status == 200 and body['status'] == 'ok'
        status, body = _http_json('GET', base + '/api/v1/units')
        assert status == 200 and len(body['units']) >= 1
        status, body = _http_json('POST', base + '/api/v1/incidents', {'segment_id': 'E4--E5', 'severity': 'high', 'description': 'sim'})
        assert status == 201
        status, body = _http_json('POST', base + '/api/v1/recommendations', {'method': 'P1'})
        assert status == 200 and body['decision']['status'] == 'recommend'
        status, body = _http_json('POST', base + '/api/v1/dispatch/override', {'override_unit_id': 'U4', 'reason': 'bad'})
        assert status == 400
        status, body = _http_json('POST', base + '/api/v1/dispatch/confirm', {})
        assert status == 200 and body['status'] == 'dispatched'
        status, body = _http_json('GET', base + '/api/v1/dispatch/history')
        assert status == 200 and body['count'] == 1
        status, body = _http_json('POST', base + '/api/v1/scenario/reset', {})
        assert status == 200 and body['reset'] is True
    finally:
        server.shutdown()
        server.server_close()
        th.join(timeout=2)
