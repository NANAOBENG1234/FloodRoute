"""Tests for the offline FloodRoute request portal and dispatch console.

The app is a simulation-only, loopback-only presentation layer over the
synthetic fixtures.  These tests never contact real emergency services, the
internet or any external data source; they cover request validation, queue
tracking, human decision flows, override/referral handling, snapshot privacy
boundaries, static assets and the local HTTP API.
"""

from __future__ import annotations

import http.client
import json
import re
import threading
import time
from pathlib import Path

import pytest

from floodroute import webapp as webapp_module
from floodroute.agent import OverrideError
from floodroute.cli import main as cli_main
from floodroute.engine import run_trip
from floodroute.human import HumanDecision, HumanDecisionError
from floodroute.webapp import (
    DEFAULT_PORT,
    EMERGENCY_TYPES,
    LOOPBACK_HOST,
    REQUEST_DEFAULT_METHOD,
    REQUEST_SEVERITIES,
    SCENARIO_ORDER,
    SIMULATION_DISCLAIMER,
    WEB_DIR,
    ConsoleSession,
    ConsoleSessionError,
    ConsoleStore,
    _locality_label,
    _request_tracking,
    build_scenario,
    create_server,
)

# Prohibited claim wording, assembled from fragments so the literal phrases do
# not appear in the source tree either.
BANNED_PHRASES = ("sa" "fe route", "guaran" "teed", "no " "risk")
TRACKING_KEYS = {
    "status",
    "status_label",
    "status_tone",
    "phase",
    "method",
    "unit_id",
    "route_node_path",
    "travel_time_s",
    "decision_status",
}
SNAPSHOT_TOP_LEVEL_KEYS = {
    "session_id",
    "phase",
    "scenario",
    "request",
    "method",
    "method_description",
    "data_notice",
    "graph",
    "units",
    "incident",
    "config",
    "reports",
    "visible_reports_until_s",
    "decision",
    "initial_decision",
    "risk_overlay",
    "pending_replan",
    "referral",
    "human_actions",
    "alerts",
    "trip",
    "outcome",
    "metrics",
    "error",
}


# ---------------------------------------------------------------------------
# Helpers and fixtures
# ---------------------------------------------------------------------------


def _completed(session: ConsoleSession, timeout: float = 15.0) -> dict:
    assert session.wait_for_phase("completed", timeout=timeout), (
        f"session stuck in phase {session.phase!r}"
    )
    return session.snapshot()


@pytest.fixture()
def store(configs):
    instance = ConsoleStore(configs=configs)
    try:
        yield instance
    finally:
        instance.close_all()


@pytest.fixture(scope="session")
def web_files() -> dict[str, str]:
    return {
        name: (WEB_DIR / name).read_text(encoding="utf-8")
        for name in ("index.html", "styles.css", "app.js", "favicon.svg")
    }


def http_request(
    host: str,
    port: int,
    method: str,
    path: str,
    *,
    payload: object | None = None,
    raw_body: bytes | None = None,
) -> tuple[int, dict[str, str], bytes]:
    if raw_body is not None:
        body = raw_body
    elif payload is not None:
        body = json.dumps(payload).encode("utf-8")
    else:
        body = None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    connection = http.client.HTTPConnection(host, port, timeout=10)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read()
        lower_headers = {name.lower(): value for name, value in response.getheaders()}
        return response.status, lower_headers, data
    finally:
        connection.close()


def http_json(data: bytes) -> object:
    return json.loads(data.decode("utf-8"))


def wait_http_completed(host: str, port: int, session_id: str, timeout: float = 15.0) -> dict:
    deadline = time.monotonic() + timeout
    last: dict | None = None
    while time.monotonic() < deadline:
        status, _headers, data = http_request(host, port, "GET", f"/api/sessions/{session_id}")
        assert status == 200
        last = http_json(data)  # type: ignore[assignment]
        if last is not None and last["phase"] == "completed":
            return last
        time.sleep(0.02)
    raise AssertionError(f"session did not complete in time (last phase {last and last['phase']!r})")


@pytest.fixture()
def live_server(configs):
    server = create_server(port=0, configs=configs)
    thread = threading.Thread(
        target=server.serve_forever,
        kwargs={"poll_interval": 0.02},
        daemon=True,
    )
    thread.start()
    host = server.server_address[0]
    port = server.server_address[1]
    try:
        yield host, port, server.store
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


# ---------------------------------------------------------------------------
# Metadata and portal request handling
# ---------------------------------------------------------------------------


def test_meta_describes_offline_simulation_and_request_form(store):
    meta = store.meta()
    assert meta["product"] == "FloodRoute"
    assert meta["simulation_only"] is True
    assert meta["disclaimer"] == SIMULATION_DISCLAIMER
    assert "Simulation only" in meta["disclaimer"]
    assert "not an operational" in meta["disclaimer"]
    assert "no real alert" in meta["disclaimer"]
    assert "Synthetic fixture" in meta["data_notice"]

    assert [item["key"] for item in meta["scenarios"]] == list(SCENARIO_ORDER)
    assert [item["id"] for item in meta["methods"]] == ["B0", "B1", "P1", "P2"]

    request_form = meta["request_form"]
    assert [item["id"] for item in request_form["emergency_types"]] == list(EMERGENCY_TYPES)
    assert [item["id"] for item in request_form["severities"]] == list(REQUEST_SEVERITIES)
    assert request_form["severities"] == [
        {"id": "low", "label": "Low"},
        {"id": "medium", "label": "Medium"},
        {"id": "high", "label": "High"},
    ]
    assert len(request_form["localities"]) == 30
    node_ids = [item["node_id"] for item in request_form["localities"]]
    assert node_ids == sorted(node_ids)
    assert {"A0", "D1", "E5", "C3"} <= set(node_ids)
    for item in request_form["localities"]:
        assert item["label"] == _locality_label(item["node_id"])
        assert item["label"].startswith(f"Row {item['row']} ")
        assert "Accra" not in item["label"]
    assert request_form["defaults"] == {
        "node_id": "D1",
        "emergency_type": "flood",
        "severity": "high",
    }
    assert "not real" in request_form["source_note"]
    assert "no address lookup" in request_form["source_note"]
    assert meta["defaults"] == {
        "scenario": "normal",
        "method": REQUEST_DEFAULT_METHOD,
        "view": "portal",
    }


def test_create_request_places_request_on_synthetic_fixture_grid(store):
    request, session = store.create_request(
        {
            "node_id": "D1",
            "emergency_type": "flood",
            "severity": "high",
            "requester_name": "  Ama   Mensah ",
            "contact": " radio   channel 4 ",
            "description": "Water is rising around the junction; two people are on a roof.  ",
            "people_affected": "4",
        }
    )
    assert request.request_id == "REQ-0001"
    assert request.requester_name == "Ama Mensah"
    assert request.contact == "radio channel 4"
    assert (
        request.description
        == "Water is rising around the junction; two people are on a roof."
    )
    assert request.people_affected == 4
    assert request.emergency_type == "flood"
    assert request.emergency_label == EMERGENCY_TYPES["flood"]
    assert request.severity == "high"
    assert request.method == REQUEST_DEFAULT_METHOD
    assert request.locality_label == _locality_label("D1")
    assert "D1" in request.locality_label
    assert request.created_at_utc.endswith("Z")
    assert request.session_id == session.session_id

    snapshot = session.snapshot()
    assert set(snapshot) == SNAPSHOT_TOP_LEVEL_KEYS
    assert snapshot["phase"] == "awaiting_human"
    assert snapshot["scenario"]["key"] == "request"
    assert snapshot["scenario"]["frozen"] is False
    assert snapshot["scenario"]["case_id"] == "request-req-0001"
    assert "SYNTHETIC LOCALITY REQUEST" in snapshot["data_notice"]
    assert len(snapshot["graph"]["nodes"]) == 30
    assert snapshot["request"]["request_id"] == "REQ-0001"
    assert snapshot["request"]["node_id"] == "D1"
    assert snapshot["request"]["locality_label"] == _locality_label("D1")
    assert snapshot["request"]["session_id"] == session.session_id
    assert snapshot["method"] == REQUEST_DEFAULT_METHOD
    assert snapshot["outcome"] is None
    assert snapshot["trip"] is None
    assert snapshot["alerts"] == []
    assert snapshot["human_actions"] == []
    assert snapshot["error"] is None

    decision = snapshot["decision"]
    assert decision["status"] == "recommend"
    recommendation = decision["recommendation"]
    assert recommendation["route"]["found"] is True
    assert recommendation["route"]["node_path"][-1] == "D1"
    assert recommendation["route"]["node_path"][0] == "C3"
    assert recommendation["unit_id"] == "U3"


def test_create_request_defaults_and_anonymous_name(store):
    first, _session = store.create_request({"node_id": "A0"})
    second, _session2 = store.create_request({"node_id": "E5", "people_affected": ""})
    assert first.request_id == "REQ-0001"
    assert second.request_id == "REQ-0002"
    assert first.requester_name == "Anonymous resident"
    assert first.emergency_type == "flood"
    assert first.severity == "high"
    assert first.method == REQUEST_DEFAULT_METHOD
    assert first.contact is None
    assert first.description is None
    assert first.people_affected is None
    assert second.people_affected is None


@pytest.mark.parametrize(
    ("payload", "message_part"),
    [
        (None, "JSON object"),
        (["node_id", "D1"], "JSON object"),
        ({}, "node_id"),
        ({"node_id": "Z9"}, "node_id"),
        ({"node_id": "D1", "emergency_type": "zombie"}, "emergency_type"),
        ({"node_id": "D1", "severity": "critical"}, "severity"),
        ({"node_id": "D1", "method": "Dijkstra"}, "method"),
        ({"node_id": "D1", "people_affected": 0}, "people_affected"),
        ({"node_id": "D1", "people_affected": 1001}, "people_affected"),
        ({"node_id": "D1", "people_affected": "three"}, "people_affected"),
        ({"node_id": "D1", "people_affected": True}, "people_affected"),
        ({"node_id": "D1", "people_affected": 2.5}, "people_affected"),
        ({"node_id": "D1", "people_affected": [2]}, "people_affected"),
        ({"node_id": "D1", "requester_name": "x" * 81}, "requester_name"),
        ({"node_id": "D1", "requester_name": 42}, "requester_name"),
        ({"node_id": "D1", "contact": "x" * 61}, "contact"),
        ({"node_id": "D1", "description": "x" * 501}, "description"),
        ({"node_id": "D1", "description": {"text": "flood"}}, "description"),
    ],
)
def test_create_request_rejects_invalid_payloads(store, payload, message_part):
    with pytest.raises(ConsoleSessionError, match=message_part):
        store.create_request(payload)  # type: ignore[arg-type]
    listing = store.list_requests()
    assert listing == {"requests": [], "count": 0}
    # Invalid payloads never consume a request id.
    request, _session = store.create_request({"node_id": "D1"})
    assert request.request_id == "REQ-0001"


def test_people_affected_string_is_accepted_as_whole_number(store):
    request, _session = store.create_request({"node_id": "B2", "people_affected": "12"})
    assert request.people_affected == 12


def test_list_requests_is_newest_first_and_hides_hidden_truth(store):
    store.create_request({"node_id": "D1", "emergency_type": "flood", "severity": "high"})
    store.create_request(
        {"node_id": "E4", "emergency_type": "medical", "severity": "medium"}
    )
    listing = store.list_requests()
    assert listing["count"] == 2
    assert [item["request_id"] for item in listing["requests"]] == ["REQ-0002", "REQ-0001"]

    newest = listing["requests"][0]
    assert newest["node_id"] == "E4"
    assert newest["locality_label"] == _locality_label("E4")
    assert newest["emergency_label"] == "Medical emergency"
    tracking = newest["tracking"]
    assert set(tracking) == TRACKING_KEYS
    assert tracking["status"] == "awaiting_review"
    assert tracking["status_tone"] == "mint"
    assert tracking["phase"] == "awaiting_human"
    assert tracking["method"] == REQUEST_DEFAULT_METHOD
    assert tracking["decision_status"] == "recommend"
    assert tracking["unit_id"] == "U2"
    assert tracking["route_node_path"][-1] == "E4"
    assert tracking["travel_time_s"] > 0

    serialised = json.dumps(listing)
    for forbidden in (
        "outcome_status",
        "evaluator_only",
        "arrived_safe",
        "arrived_unsafe",
        "safe_arrival",
        "unsafe_segments",
        "has_passable_route_at_dispatch",
    ):
        assert forbidden not in serialised


def test_request_tracking_is_derived_only_from_public_session_state():
    recommendation = {
        "unit_id": "U3",
        "route": {"node_path": ["C3", "C2", "C1", "D1"], "travel_time_s": 99.5},
    }
    awaiting = _request_tracking(
        {
            "phase": "awaiting_human",
            "method": "P2",
            "decision": {"status": "recommend", "recommendation": recommendation},
            "pending_replan": None,
            "trip": None,
            "outcome": None,
        }
    )
    assert awaiting == {
        "status": "awaiting_review",
        "status_label": "Awaiting dispatcher review",
        "status_tone": "mint",
        "phase": "awaiting_human",
        "method": "P2",
        "unit_id": "U3",
        "route_node_path": ["C3", "C2", "C1", "D1"],
        "travel_time_s": 99.5,
        "decision_status": "recommend",
    }

    pending_decision = {
        "status": "recommend",
        "recommendation": {
            "unit_id": "U1",
            "route": {"node_path": ["A0", "A1"], "travel_time_s": 12.0},
        },
    }
    pending = _request_tracking(
        {
            "phase": "pending_replan",
            "method": "P2",
            "decision": pending_decision,
            "pending_replan": {"decision": pending_decision},
            "trip": None,
            "outcome": None,
        }
    )
    assert pending["status"] == "revision_review"
    assert pending["status_tone"] == "amber"
    assert pending["unit_id"] == "U1"
    assert pending["route_node_path"] == ["A0", "A1"]

    traveling = _request_tracking(
        {
            "phase": "traveling",
            "method": "P2",
            "decision": {"status": "recommend", "recommendation": recommendation},
            "pending_replan": None,
            "trip": None,
            "outcome": None,
        }
    )
    assert traveling["status"] == "en_route"
    assert traveling["status_tone"] == "mint"

    abstained = _request_tracking(
        {
            "phase": "abstain",
            "method": "P2",
            "decision": {"status": "abstain", "recommendation": None},
            "pending_replan": None,
            "trip": None,
            "outcome": {"status": "abstained", "evaluator_only": True},
        }
    )
    assert abstained["status"] == "referred"
    assert abstained["status_tone"] == "coral"
    assert abstained["decision_status"] == "abstain"
    assert abstained["unit_id"] is None
    assert abstained["route_node_path"] == []

    errored = _request_tracking(
        {
            "phase": "error",
            "method": "P2",
            "decision": {"status": "recommend", "recommendation": recommendation},
            "pending_replan": None,
            "trip": None,
            "outcome": None,
        }
    )
    assert errored["status"] == "error"
    assert errored["status_tone"] == "coral"


def test_request_tracking_maps_both_arrival_verdicts_to_the_same_requester_status():
    base = {
        "phase": "completed",
        "method": "P2",
        "decision": {"status": "recommend"},
        "pending_replan": None,
        "trip": {
            "executed_unit_id": "U3",
            "executed_route": {"node_path": ["C3", "C1", "D1"]},
            "traversals": [{"edge_id": "e"}],
            "human_rejected": False,
            "abstained": False,
        },
    }
    arrived_safe = _request_tracking(
        {**base, "outcome": {"status": "arrived_safe", "evaluator_only": True}}
    )
    arrived_unsafe = _request_tracking(
        {**base, "outcome": {"status": "arrived_unsafe", "evaluator_only": True}}
    )
    assert arrived_safe == arrived_unsafe
    assert arrived_safe["status"] == "arrived"
    assert arrived_safe["status_tone"] == "mint"
    assert arrived_safe["status_label"] == "Simulated responder arrived"
    assert arrived_safe["unit_id"] == "U3"
    assert arrived_safe["route_node_path"] == ["C3", "C1", "D1"]
    assert arrived_safe["travel_time_s"] is None
    assert set(arrived_safe) == TRACKING_KEYS
    dumped = json.dumps(arrived_safe)
    assert "arrived_safe" not in dumped
    assert "arrived_unsafe" not in dumped
    assert "evaluator_only" not in dumped
    assert "verdict" not in dumped

    rejected = _request_tracking(
        {
            **base,
            "trip": {
                "executed_unit_id": None,
                "executed_route": None,
                "traversals": [],
                "human_rejected": True,
                "abstained": False,
                "replan_count": 0,
            },
            "outcome": {"status": "rejected", "evaluator_only": True},
        }
    )
    assert rejected["status"] == "rejected"
    assert rejected["status_tone"] == "amber"
    assert rejected["unit_id"] is None
    assert rejected["route_node_path"] == []

    paused = _request_tracking(
        {
            **base,
            "trip": {
                "executed_unit_id": "U3",
                "executed_route": {"node_path": ["C3", "C1"]},
                "traversals": [{"edge_id": "e"}],
                "human_rejected": False,
                "abstained": True,
            },
            "outcome": {"status": "mid_trip_abstention", "evaluator_only": True},
        }
    )
    assert paused["status"] == "referred"
    assert paused["status_tone"] == "amber"
    assert "paused" in paused["status_label"]

    referred_without_trip = _request_tracking(
        {
            **base,
            "trip": {
                "executed_unit_id": None,
                "executed_route": None,
                "traversals": [],
                "human_rejected": False,
                "abstained": True,
            },
            "outcome": {"status": "abstained", "evaluator_only": True},
        }
    )
    assert referred_without_trip["status"] == "referred"
    assert referred_without_trip["status_tone"] == "amber"
    assert referred_without_trip["unit_id"] is None
    assert referred_without_trip["route_node_path"] == []


# ---------------------------------------------------------------------------
# Request decision flows
# ---------------------------------------------------------------------------


def test_confirming_request_runs_simulated_trip_and_tracker_hides_verdict(store):
    request, session = store.create_request(
        {
            "node_id": "D1",
            "emergency_type": "flood",
            "severity": "high",
            "description": "Water is rising around the junction; two people are on a roof.",
            "people_affected": 4,
        }
    )
    before = session.snapshot()
    assert before["alerts"] == []
    assert before["trip"] is None
    assert before["outcome"] is None
    recommended_unit = before["decision"]["recommendation"]["unit_id"]

    after_confirm = session.submit_decision(
        "confirm", reason="Dispatch simulated unit for request REQ-0001"
    )
    assert after_confirm["phase"] == "traveling"
    assert after_confirm["alerts"] == []
    assert after_confirm["trip"] is None
    assert after_confirm["outcome"] is None
    assert after_confirm["human_actions"][0]["action"] == "confirm"
    assert after_confirm["human_actions"][0]["stage"] == "initial"
    assert after_confirm["human_actions"][0]["accepted"] is True
    assert after_confirm["human_actions"][0]["recorded_at_utc"].endswith("Z")

    traveling_tracking = _request_tracking(after_confirm)
    assert traveling_tracking["status"] == "en_route"
    assert traveling_tracking["unit_id"] == recommended_unit
    assert traveling_tracking["route_node_path"][-1] == "D1"

    final = _completed(session)
    assert final["phase"] == "completed"
    assert final["trip"]["executed_unit_id"] == recommended_unit
    assert final["trip"]["human_rejected"] is False
    assert final["trip"]["abstained"] is False
    assert final["trip"]["traversals"]
    assert final["trip"]["executed_route"]["node_path"][-1] == "D1"
    assert len(final["alerts"]) == 1
    alert = final["alerts"][0]
    assert alert["stage"] == "initial"
    assert alert["simulated"] is True
    assert alert["non_authoritative"] is True
    assert "NOT FOR REAL DISPATCH" in alert["banner"]
    assert alert["recommended_unit_id"] == recommended_unit
    assert alert["confirmation_action"] == "confirm"
    assert alert["confirmation_reason"] == "Dispatch simulated unit for request REQ-0001"
    assert final["outcome"]["evaluator_only"] is True
    assert final["outcome"]["status"] in ("arrived_safe", "arrived_unsafe")
    assert "note" in final["outcome"]
    assert [action["action"] for action in final["human_actions"]] == ["confirm"]

    # The requester/queue tracker still only says the simulated responder arrived.
    listing = store.list_requests()
    assert listing["count"] == 1
    assert listing["requests"][0]["request_id"] == request.request_id
    tracking = listing["requests"][0]["tracking"]
    assert set(tracking) == TRACKING_KEYS
    assert tracking["status"] == "arrived"
    assert tracking["status_tone"] == "mint"
    assert tracking["unit_id"] == final["trip"]["executed_unit_id"]
    assert tracking["route_node_path"] == final["trip"]["executed_route"]["node_path"]
    dumped_tracking = json.dumps(tracking)
    for forbidden in (
        "arrived_safe",
        "arrived_unsafe",
        "evaluator_only",
        "safe_arrival",
        "unsafe_segments",
        "outcome",
    ):
        assert forbidden not in dumped_tracking


def test_rejecting_request_sends_no_unit_and_marks_tracker_rejected(store):
    request, session = store.create_request(
        {"node_id": "D1", "emergency_type": "fire", "severity": "medium"}
    )
    snapshot = session.submit_decision("reject", reason="No unit available for this test")
    assert snapshot["phase"] == "traveling"
    final = _completed(session)
    assert final["trip"]["human_rejected"] is True
    assert final["trip"]["executed_unit_id"] is None
    assert final["trip"]["executed_route"] is None
    assert final["trip"]["traversals"] == []
    assert final["alerts"] == []
    assert final["outcome"]["evaluator_only"] is True
    assert final["outcome"]["status"] == "rejected"
    assert final["human_actions"][0]["action"] == "reject"
    assert final["human_actions"][0]["accepted"] is True
    assert final["human_actions"][0]["reason"] == "No unit available for this test"

    listing = store.list_requests()
    tracking = listing["requests"][0]["tracking"]
    assert listing["requests"][0]["request_id"] == request.request_id
    assert tracking["status"] == "rejected"
    assert tracking["status_tone"] == "amber"
    assert tracking["unit_id"] is None
    assert tracking["route_node_path"] == []
    assert tracking["travel_time_s"] is None
    assert "evaluator_only" not in json.dumps(tracking)


def test_request_method_switch_creates_fresh_session_and_evicts_old(store):
    request, first = store.create_request({"node_id": "D1"})
    assert first.method == "P2"
    assert store.session_for_request(request.request_id, "P2") is first

    switched = store.session_for_request(request.request_id, "B1")
    assert switched is not first
    assert switched.session_id != first.session_id
    assert switched.method == "B1"
    snapshot = switched.snapshot()
    assert snapshot["phase"] == "awaiting_human"
    assert snapshot["method"] == "B1"
    assert snapshot["request"]["request_id"] == request.request_id
    assert snapshot["request"]["method"] == "B1"
    assert snapshot["decision"]["recommendation"]["unit_id"] == "U3"
    assert snapshot["outcome"] is None

    # The previous session is closed and no longer reachable.
    with pytest.raises(KeyError):
        store.get_session(first.session_id)
    with pytest.raises(ConsoleSessionError, match="closed"):
        first.submit_decision("confirm")
    assert store.get_request(request.request_id).session_id == switched.session_id
    assert store.get_request(request.request_id).method == "B1"

    listing = store.list_requests()
    assert listing["count"] == 1
    assert listing["requests"][0]["method"] == "B1"
    assert listing["requests"][0]["tracking"]["method"] == "B1"
    assert listing["requests"][0]["tracking"]["status"] == "awaiting_review"

    # Same method again reuses the existing session object.
    assert store.session_for_request(request.request_id, "B1") is switched

    # The fresh B1 session is fully usable.
    switched.submit_decision("confirm", reason="Run B1 for the request")
    final = _completed(switched)
    assert final["phase"] == "completed"
    assert final["method"] == "B1"
    assert final["trip"]["executed_unit_id"] == "U3"

    with pytest.raises(ConsoleSessionError, match="method"):
        store.session_for_request(request.request_id, "Z9")
    with pytest.raises(KeyError):
        store.session_for_request("REQ-9999", "P2")


def test_override_before_dispatch_reassigns_unit(store):
    request, session = store.create_request({"node_id": "D1"})
    initial = session.snapshot()
    assert initial["decision"]["recommendation"]["unit_id"] == "U3"

    snapshot = session.submit_decision(
        "override", override_unit_id="U2", reason="Closest radio caller"
    )
    assert snapshot["phase"] == "traveling"
    assert snapshot["decision"]["status"] == "recommend"
    assert snapshot["decision"]["recommendation"]["unit_id"] == "U2"
    assert snapshot["decision"]["recommendation"]["route"]["node_path"][-1] == "D1"
    assert "Dispatcher override" in snapshot["decision"]["recommendation"]["rationale"]
    assert snapshot["human_actions"][0]["action"] == "override"
    assert snapshot["human_actions"][0]["stage"] == "initial"
    assert snapshot["human_actions"][0]["override_unit_id"] == "U2"
    assert snapshot["human_actions"][0]["accepted"] is True

    final = _completed(session)
    assert final["trip"]["executed_unit_id"] == "U2"
    assert final["alerts"][0]["recommended_unit_id"] == "U2"
    assert final["alerts"][0]["confirmation_action"] == "override"
    assert final["alerts"][0]["confirmation_reason"] == "Closest radio caller"
    assert final["outcome"]["evaluator_only"] is True

    tracking = store.list_requests()["requests"][0]["tracking"]
    assert tracking["unit_id"] == "U2"
    assert tracking["status"] == "arrived"
    assert _locality_label(request.node_id) == request.locality_label


def test_invalid_override_is_recorded_as_rejected_attempt(store):
    session = store.create_session("normal", "P2")
    initial = session.snapshot()
    assert initial["phase"] == "awaiting_human"
    proposed_unit = initial["decision"]["recommendation"]["unit_id"]

    with pytest.raises(ConsoleSessionError, match="not available"):
        session.submit_decision("override", override_unit_id="U4", reason="Try U4")

    after_failed = session.snapshot()
    assert after_failed["phase"] == "awaiting_human"
    assert after_failed["decision"]["recommendation"]["unit_id"] == proposed_unit
    assert len(after_failed["human_actions"]) == 1
    attempt = after_failed["human_actions"][0]
    assert attempt["stage"] == "attempt"
    assert attempt["action"] == "override"
    assert attempt["accepted"] is False
    assert attempt["override_unit_id"] == "U4"
    assert "not available" in attempt["note"]
    assert attempt["recorded_at_utc"].endswith("Z")

    # Unknown units are rejected the same way; a missing unit fails validation.
    with pytest.raises(ConsoleSessionError, match="unknown override unit"):
        session.submit_decision("override", override_unit_id="U9")
    with pytest.raises(HumanDecisionError, match="override requires"):
        session.submit_decision("override")
    assert len(session.snapshot()["human_actions"]) == 2

    # The original recommendation can still be confirmed afterwards.
    session.submit_decision("confirm", reason="Proceed with the original proposal")
    final = _completed(session)
    assert final["trip"]["executed_unit_id"] == proposed_unit
    assert [action["accepted"] for action in final["human_actions"]] == [
        False,
        False,
        True,
    ]


# ---------------------------------------------------------------------------
# Scripted demo scenarios
# ---------------------------------------------------------------------------


def test_ambiguous_demo_abstains_then_runs_accepted_override(store):
    session = store.create_session("ambiguous", "P2")
    snapshot = session.snapshot()
    assert snapshot["phase"] == "abstain"
    assert snapshot["request"] is None
    assert snapshot["decision"]["status"] == "abstain"
    assert snapshot["decision"]["recommendation"] is None
    assert snapshot["referral"]["reason_code"] == "conflicting_reports"
    assert snapshot["alerts"] == []
    assert snapshot["outcome"]["evaluator_only"] is True
    assert snapshot["outcome"]["status"] == "abstained"
    assert snapshot["trip"]["abstained"] is True
    assert snapshot["trip"]["executed_unit_id"] is None

    with pytest.raises(ConsoleSessionError, match="only an override"):
        session.submit_decision("confirm")
    with pytest.raises(ConsoleSessionError, match="only an override"):
        session.submit_decision("reject")
    assert session.phase == "abstain"

    accepted = session.submit_decision(
        "override", override_unit_id="U1", reason="Manual override after referral"
    )
    assert accepted["phase"] == "traveling"
    assert accepted["decision"]["status"] == "recommend"
    assert accepted["decision"]["recommendation"]["unit_id"] == "U1"
    assert accepted["alerts"] == []
    assert accepted["outcome"] is None
    assert accepted["trip"] is None
    assert accepted["human_actions"][-1]["stage"] == "referral"
    assert accepted["human_actions"][-1]["action"] == "override"
    assert accepted["human_actions"][-1]["accepted"] is True

    final = _completed(session)
    assert final["phase"] == "completed"
    assert final["trip"]["abstained"] is False
    assert final["trip"]["executed_unit_id"] == "U1"
    assert final["trip"]["executed_route"]["node_path"][-1] == final["incident"]["snapped_node"]
    assert final["trip"]["replan_count"] == 0
    assert len(final["alerts"]) == 1
    assert final["alerts"][0]["simulated"] is True
    assert final["alerts"][0]["confirmation_action"] == "override"
    assert final["alerts"][0]["recommended_unit_id"] == "U1"
    assert final["outcome"]["evaluator_only"] is True
    assert final["outcome"]["status"] in ("arrived_safe", "arrived_unsafe")
    assert [action["action"] for action in final["human_actions"]] == ["override"]


def test_ambiguous_demo_rejected_override_leaves_referral_untouched(store):
    session = store.create_session("ambiguous", "P2")
    with pytest.raises(ConsoleSessionError, match="not available"):
        session.submit_decision("override", override_unit_id="U4")
    snapshot = session.snapshot()
    assert snapshot["phase"] == "abstain"
    assert snapshot["decision"]["status"] == "abstain"
    assert snapshot["referral"]["reason_code"] == "conflicting_reports"
    assert snapshot["alerts"] == []
    attempt = snapshot["human_actions"][-1]
    assert attempt["stage"] == "attempt"
    assert attempt["accepted"] is False
    assert "not available" in attempt["note"]


def test_failure_demo_override_is_rejected_after_snap_distance_referral(store):
    session = store.create_session("failure", "B1")
    snapshot = session.snapshot()
    assert snapshot["phase"] == "abstain"
    assert snapshot["request"] is None
    assert snapshot["referral"]["reason_code"] == "snap_distance_exceeded"
    assert snapshot["incident"]["snapped"] is False
    assert snapshot["alerts"] == []

    with pytest.raises(ConsoleSessionError, match="snap distance"):
        session.submit_decision("override", override_unit_id="U1", reason="Try U1")
    after = session.snapshot()
    assert after["phase"] == "abstain"
    assert after["decision"]["status"] == "abstain"
    assert after["referral"]["reason_code"] == "snap_distance_exceeded"
    assert after["alerts"] == []
    attempt = after["human_actions"][-1]
    assert attempt["stage"] == "attempt"
    assert attempt["accepted"] is False
    assert attempt["override_unit_id"] == "U1"
    assert "snap distance" in attempt["note"]


def test_blocked_demo_override_is_rejected_when_no_route_exists(store):
    session = store.create_session("blocked", "P2")
    snapshot = session.snapshot()
    assert snapshot["phase"] == "abstain"
    assert snapshot["request"] is None
    assert snapshot["scenario"]["key"] == "blocked"
    assert snapshot["referral"]["reason_code"] == "no_route"
    assert {node["id"] for node in snapshot["graph"]["nodes"]} == {"X0", "X1", "X2"}
    assert snapshot["alerts"] == []

    with pytest.raises(ConsoleSessionError, match="no finite-cost route"):
        session.submit_decision("override", override_unit_id="R1", reason="Try R1")
    after = session.snapshot()
    assert after["phase"] == "abstain"
    assert after["decision"]["status"] == "abstain"
    assert after["referral"]["reason_code"] == "no_route"
    assert after["alerts"] == []
    assert after["human_actions"][-1]["accepted"] is False
    assert "no finite-cost route" in after["human_actions"][-1]["note"]


def test_replan_demo_waits_for_dispatcher_confirmation(store):
    session = store.create_session("replan", "P2")
    session.submit_decision("confirm", reason="Start the trip")
    assert session.wait_for_phase("pending_replan", timeout=15)
    pending = session.snapshot()
    assert pending["phase"] == "pending_replan"
    assert pending["alerts"] == []
    assert pending["trip"] is None
    assert pending["outcome"] is None
    assert pending["pending_replan"] is not None
    assert pending["pending_replan"]["replan_number"] == 1
    assert pending["pending_replan"]["previous_route"]
    assert pending["pending_replan"]["trigger_report_ids"]
    revised = pending["pending_replan"]["decision"]
    assert revised["status"] == "recommend"
    assert revised["recommendation"]["unit_id"] == "U1"
    assert (
        revised["recommendation"]["route"]["node_path"]
        != pending["pending_replan"]["previous_route"]
    )
    assert pending["decision"]["recommendation"]["route"]["node_path"] == (
        revised["recommendation"]["route"]["node_path"]
    )

    with pytest.raises(ConsoleSessionError, match="Mid-trip reassignment"):
        session.submit_decision("override", override_unit_id="U2")
    assert session.phase == "pending_replan"

    after_confirm = session.submit_decision("confirm", reason="Accept revised route")
    assert after_confirm["phase"] == "traveling"
    assert after_confirm["pending_replan"] is None
    final = _completed(session)
    assert final["phase"] == "completed"
    assert final["trip"]["replan_count"] == 1
    assert final["trip"]["human_rejected"] is False
    assert final["trip"]["executed_unit_id"] == "U1"
    assert final["trip"]["replans"][0]["action"] == "replan_recommend"
    assert final["trip"]["replans"][0]["human_decision"]["action"] == "confirm"
    assert len(final["alerts"]) == 2
    assert [alert["stage"] for alert in final["alerts"]] == ["initial", "replan_1"]
    assert all(alert["simulated"] is True for alert in final["alerts"])
    assert all("NOT FOR REAL DISPATCH" in alert["banner"] for alert in final["alerts"])
    assert final["outcome"]["evaluator_only"] is True

    with pytest.raises(ConsoleSessionError, match="complete"):
        session.submit_decision("confirm")


def test_replan_demo_rejecting_revision_halts_trip_and_flags_human_rejected(store):
    session = store.create_session("replan", "P2")
    session.submit_decision("confirm", reason="Start the trip")
    assert session.wait_for_phase("pending_replan", timeout=15)
    after_reject = session.submit_decision("reject", reason="Stop the trip here")
    assert after_reject["phase"] == "traveling"
    assert after_reject["pending_replan"] is None
    final = _completed(session)
    assert final["trip"]["human_rejected"] is True
    assert final["trip"]["replan_count"] == 1
    assert final["trip"]["arrived"] is False
    assert final["trip"]["replans"][0]["human_decision"]["action"] == "reject"
    assert final["trip"]["replans"][0]["human_action_effective"] == "rejected"
    assert len(final["alerts"]) == 1
    assert final["outcome"]["evaluator_only"] is True
    assert final["outcome"]["status"] == "rejected"
    assert [action["action"] for action in final["human_actions"]] == ["confirm", "reject"]
    assert [action["stage"] for action in final["human_actions"]] == ["initial", "replan"]


def test_demo_session_validation_and_request_field_is_none(store):
    session = store.create_session("normal", "P1")
    snapshot = session.snapshot()
    assert snapshot["request"] is None
    assert snapshot["scenario"]["key"] == "normal"
    assert snapshot["scenario"]["frozen"] is False
    assert snapshot["method"] == "P1"
    assert snapshot["phase"] == "awaiting_human"
    assert snapshot["outcome"] is None
    assert snapshot["alerts"] == []

    with pytest.raises(ConsoleSessionError, match="unknown scenario"):
        store.create_session("nope", "P2")
    with pytest.raises(ConsoleSessionError, match="unknown method"):
        store.create_session("normal", "Z9")
    with pytest.raises(ConsoleSessionError, match="unknown method"):
        ConsoleSession(build_scenario("normal", store.configs), store.configs, method="Z9")


# ---------------------------------------------------------------------------
# Engine and store boundary behaviour
# ---------------------------------------------------------------------------


def test_engine_referral_override_is_validated_and_runs_when_accepted(configs):
    bundle = build_scenario("ambiguous", configs)
    kwargs = dict(
        case_id=str(bundle.case_meta["case_id"]),
        method="P2",
        graph=bundle.graph,
        units=bundle.units,
        distress_report=bundle.distress_report,
        closure_reports=bundle.report_stream,
        decision_time_s=bundle.decision_time_s,
        config=configs.model,
    )
    without_override = run_trip(**kwargs)
    assert without_override.abstained is True
    assert without_override.referral is not None
    assert without_override.referral.reason_code == "conflicting_reports"
    assert without_override.executed_unit_id is None
    assert without_override.alert is None
    assert without_override.traversals == ()

    for bad_action in ("confirm", "reject"):
        with pytest.raises(ValueError, match="referral_override must be an override"):
            run_trip(**kwargs, referral_override=HumanDecision(action=bad_action))

    with pytest.raises(OverrideError, match="unknown override unit"):
        run_trip(
            **kwargs,
            referral_override=HumanDecision(action="override", override_unit_id="U9"),
        )

    override = HumanDecision(
        action="override", override_unit_id="U1", reason="Manual override"
    )
    accepted = run_trip(**kwargs, referral_override=override)
    assert accepted.abstained is False
    assert accepted.human_rejected is False
    assert accepted.executed_unit_id == "U1"
    assert accepted.arrived is True
    assert accepted.alert is not None
    assert accepted.alert["simulated"] is True
    assert accepted.alert["confirmation_action"] == "override"
    assert accepted.alert["recommended_unit_id"] == "U1"
    assert accepted.alert["confirmation_reason"] == "Manual override"
    human_events = [event for event in accepted.events if event.kind == "human_decision"]
    assert len(human_events) == 1
    assert human_events[0].details["action"] == "override"


def test_console_store_evicts_oldest_session_and_marks_request_expired(configs):
    small = ConsoleStore(configs=configs, max_sessions=2)
    try:
        first, first_session = small.create_request({"node_id": "D1"})
        small.create_request({"node_id": "C1"})
        small.create_request({"node_id": "E4"})
        listing = small.list_requests()
        assert listing["count"] == 3
        by_id = {item["request_id"]: item for item in listing["requests"]}
        expired = by_id[first.request_id]["tracking"]
        assert expired == {
            "status": "expired",
            "status_label": "Session no longer in memory",
            "status_tone": "muted",
            "phase": None,
            "method": REQUEST_DEFAULT_METHOD,
            "unit_id": None,
            "route_node_path": [],
            "travel_time_s": None,
            "decision_status": None,
        }
        with pytest.raises(KeyError):
            small.get_session(first_session.session_id)
        assert by_id["REQ-0002"]["tracking"]["status"] == "awaiting_review"
        assert by_id["REQ-0003"]["tracking"]["status"] == "awaiting_review"
    finally:
        small.close_all()

    # After closing everything, requests stay listed as expired but hold no truth.
    listing = small.list_requests()
    assert listing["count"] == 3
    assert all(item["tracking"]["status"] == "expired" for item in listing["requests"])
    assert "outcome" not in json.dumps(listing)


def test_close_session_and_closed_session_errors(store):
    session = store.create_session("normal", "P2")
    assert store.close_session(session.session_id) is True
    assert store.close_session(session.session_id) is False
    with pytest.raises(ConsoleSessionError, match="closed"):
        session.submit_decision("confirm")


def test_server_snapshot_never_exposes_outcome_before_completion(store):
    session = store.create_session("normal", "P2")
    snapshot = session.snapshot()
    assert snapshot["outcome"] is None
    assert snapshot["trip"] is None
    assert snapshot["alerts"] == []
    assert snapshot["human_actions"] == []
    assert snapshot["pending_replan"] is None


# ---------------------------------------------------------------------------
# Static web assets (offline, simulation-only, no banned claims)
# ---------------------------------------------------------------------------


def test_web_assets_exist_and_declare_offline_simulation(web_files):
    index = web_files["index.html"]
    app = web_files["app.js"]
    css = web_files["styles.css"]

    assert "FloodRoute" in index
    assert "Simulation only" in index
    assert "not for real dispatch" in index.lower()
    assert "not an emergency service" in index.lower()
    assert "/assets/styles.css" in index
    assert "/assets/app.js" in index
    assert "/favicon.svg" in index

    low_app = app.lower()
    assert "request emergency" in low_app
    assert "dispatch team" in low_app
    assert "route guidance" in low_app
    assert "simulation only" in low_app
    assert "not a real emergency service" in low_app
    assert "nothing leaves this computer" in low_app
    assert "no call or sms is placed" in low_app
    assert "not gps" in low_app
    assert "synthetic" in low_app
    assert "portal" in low_app
    assert "localStorage" not in app
    assert "sessionStorage" not in app
    assert "document.cookie" not in app
    assert "indexedDB" not in app
    assert "WebSocket" not in app
    assert "EventSource" not in app
    assert "sendBeacon" not in app
    assert "navigator.geolocation" not in app
    assert "XMLHttpRequest" not in app
    assert "serviceWorker" not in app
    assert ".portal-" in css
    assert ".queue-card" in css
    assert ".guide-panel" in css


def test_web_assets_have_no_external_urls_or_banned_claims(web_files):
    index = web_files["index.html"]
    assert "http://" not in index
    assert "https://" not in index
    assert "//cdn" not in index.lower()
    assert "@import" not in index

    app = web_files["app.js"]
    assert "http://" not in app
    assert "https://" not in app
    assert "//cdn" not in app.lower()
    assert "@import" not in app

    css = web_files["styles.css"]
    assert "https://" not in css
    assert "url(http" not in css.lower()
    assert "@import" not in css.lower()
    assert "//cdn" not in css.lower()

    combined = "\n".join(web_files.values()).lower()
    for phrase in BANNED_PHRASES:
        assert phrase not in combined

    webapp_source = Path(webapp_module.__file__).read_text(encoding="utf-8")
    lowered_source = webapp_source.lower()
    for phrase in BANNED_PHRASES:
        assert phrase not in lowered_source
    assert "https://" not in webapp_source


def test_web_assets_only_reference_local_files_and_local_api(web_files):
    index = web_files["index.html"]
    references = re.findall(r'(?:src|href)="([^"]+)"', index)
    assert references
    for reference in references:
        assert reference.startswith("/") or reference.startswith("#"), reference

    app = web_files["app.js"]
    api_calls = re.findall(r"\bapi\(\s*([\"'`])(.*?)\1", app)
    assert api_calls
    for _quote, target in api_calls:
        assert target.startswith("/api/"), target
    fetch_calls = re.findall(r"\bfetch\(\s*([\"'`])(.*?)\1", app)
    assert fetch_calls == [("`", "/api/sessions/${id}/close")]
    # Dynamic paths are only ever built under the local /api/sessions/ prefix
    # from ids returned by the local server.
    assert "/api/sessions/" in app


def test_cli_serve_help_exposes_loopback_options(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli_main(["serve", "--help"])
    assert excinfo.value.code == 0
    output = capsys.readouterr().out
    assert "--port" in output
    assert "--no-open" in output
    assert "8765" in output
    normalized = " ".join(output.lower().split())
    assert "simulation only" in normalized
    assert "synthetic fixture data only" in normalized
    assert "no real alerts" in normalized


# ---------------------------------------------------------------------------
# Loopback HTTP API
# ---------------------------------------------------------------------------


def test_create_server_accepts_loopback_only(configs):
    with pytest.raises(ValueError, match="loopback"):
        create_server(port=0, host="0.0.0.0", configs=configs)
    with pytest.raises(ValueError, match="loopback"):
        create_server(port=0, host="192.168.1.10", configs=configs)
    for bad_port in (-1, 65536, True, "8765"):
        with pytest.raises(ValueError, match="port"):
            create_server(port=bad_port, host=LOOPBACK_HOST, configs=configs)  # type: ignore[arg-type]

    server = create_server(port=0, configs=configs)
    try:
        assert server.server_address[0] == "127.0.0.1"
        assert server.server_address[1] > 0
        assert isinstance(server.store, ConsoleStore)
    finally:
        server.server_close()
    assert DEFAULT_PORT == 8765


def test_http_static_assets_security_headers_and_unknown_paths(live_server):
    host, port, _store = live_server

    status, headers, body = http_request(host, port, "GET", "/")
    assert status == 200
    assert headers["content-type"] == "text/html; charset=utf-8"
    assert headers["cache-control"] == "no-cache"
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["referrer-policy"] == "no-referrer"
    assert headers["x-frame-options"] == "DENY"
    csp = headers["content-security-policy"]
    for directive in (
        "default-src 'self'",
        "script-src 'self'",
        "connect-src 'self'",
        "img-src 'self' data:",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "frame-ancestors 'none'",
    ):
        assert directive in csp
    text = body.decode("utf-8")
    assert "FloodRoute" in text
    assert "Simulation only" in text
    assert "/assets/app.js" in text

    for path, content_type, cache_control in (
        ("/index.html", "text/html; charset=utf-8", "no-cache"),
        ("/assets/styles.css", "text/css; charset=utf-8", "no-store"),
        ("/assets/app.js", "text/javascript; charset=utf-8", "no-store"),
        ("/favicon.svg", "image/svg+xml", "no-store"),
    ):
        status, headers, body = http_request(host, port, "GET", path)
        assert status == 200, path
        assert headers["content-type"] == content_type
        assert headers["cache-control"] == cache_control
        assert headers["x-content-type-options"] == "nosniff"
        assert "default-src 'self'" in headers["content-security-policy"]
        assert body

    for path in (
        "/assets/../webapp.py",
        "/assets/unknown.js",
        "/api/unknown",
        "/api/sessions/not-a-session",
        "/api/sessions/" + "0" * 32,
        "/api/sessions/" + "0" * 32 + "/decision",
    ):
        status, headers, body = http_request(host, port, "GET", path)
        assert status == 404, path
        assert headers["content-type"] == "application/json; charset=utf-8"
        assert "error" in http_json(body)  # type: ignore[operator]


def test_http_meta_and_request_lifecycle(live_server):
    host, port, _store = live_server

    status, headers, data = http_request(host, port, "GET", "/api/meta")
    assert status == 200
    assert headers["cache-control"] == "no-store"
    assert "default-src 'self'" in headers["content-security-policy"]
    meta = http_json(data)
    assert meta["simulation_only"] is True  # type: ignore[index]
    assert meta["defaults"]["view"] == "portal"  # type: ignore[index]
    assert "request_form" in meta  # type: ignore[operator]

    status, _headers, data = http_request(host, port, "GET", "/api/requests")
    assert status == 200
    assert http_json(data) == {"requests": [], "count": 0}

    # Invalid payloads are rejected without creating a request.
    for bad in (
        {},
        {"node_id": "Z9"},
        {"node_id": "D1", "emergency_type": "zombie"},
        {"node_id": "D1", "people_affected": 0},
    ):
        status, _headers, data = http_request(host, port, "POST", "/api/requests", payload=bad)
        assert status == 400
        assert "error" in http_json(data)  # type: ignore[operator]
    status, _headers, data = http_request(
        host, port, "POST", "/api/requests", raw_body=b"{not json"
    )
    assert status == 400
    status, _headers, data = http_request(
        host, port, "POST", "/api/requests", payload=["not", "an", "object"]
    )
    assert status == 400
    status, _headers, data = http_request(
        host, port, "POST", "/api/requests", raw_body=b"x" * 17000
    )
    assert status == 400
    assert "at most 16384 bytes" in http_json(data)["error"]  # type: ignore[index]

    status, _headers, data = http_request(host, port, "GET", "/api/requests")
    assert http_json(data) == {"requests": [], "count": 0}

    # Valid synthetic request.
    status, _headers, data = http_request(
        host,
        port,
        "POST",
        "/api/requests",
        payload={
            "node_id": "D1",
            "emergency_type": "flood",
            "severity": "high",
            "requester_name": "  Ama   Mensah ",
            "contact": "radio channel 4",
            "description": "Water is rising around the junction.",
            "people_affected": 4,
        },
    )
    assert status == 201
    created = http_json(data)
    assert set(created) == {"request", "tracking", "session"}  # type: ignore[arg-type]
    request = created["request"]  # type: ignore[index]
    assert request["request_id"] == "REQ-0001"
    assert request["requester_name"] == "Ama Mensah"
    assert request["emergency_label"] == "Flood / trapped by water"
    assert request["locality_label"] == _locality_label("D1")
    assert request["people_affected"] == 4
    tracking = created["tracking"]  # type: ignore[index]
    assert set(tracking) == TRACKING_KEYS
    assert tracking["status"] == "awaiting_review"
    assert "arrived_safe" not in data.decode("utf-8")
    assert "evaluator_only" not in data.decode("utf-8")
    session = created["session"]  # type: ignore[index]
    first_session_id = session["session_id"]
    assert re.fullmatch(r"[a-f0-9]{32}", first_session_id)
    assert session["phase"] == "awaiting_human"
    assert session["scenario"]["key"] == "request"
    assert session["request"]["request_id"] == "REQ-0001"
    assert session["outcome"] is None
    assert session["alerts"] == []
    assert "D1" in {node["id"] for node in session["graph"]["nodes"]}

    status, _headers, data = http_request(host, port, "GET", "/api/requests")
    listing = http_json(data)
    assert listing["count"] == 1  # type: ignore[index]
    assert listing["requests"][0]["request_id"] == "REQ-0001"  # type: ignore[index]
    assert set(listing["requests"][0]["tracking"]) == TRACKING_KEYS  # type: ignore[index]

    # Opening the same method returns the same session; a new method replaces it.
    status, _headers, data = http_request(
        host, port, "POST", "/api/sessions", payload={"request_id": "REQ-0001", "method": "P2"}
    )
    assert status == 201
    assert http_json(data)["session_id"] == first_session_id  # type: ignore[index]

    status, _headers, data = http_request(
        host, port, "POST", "/api/sessions", payload={"request_id": "REQ-0001", "method": "B1"}
    )
    assert status == 201
    switched = http_json(data)
    assert switched["session_id"] != first_session_id  # type: ignore[index]
    assert switched["method"] == "B1"  # type: ignore[index]
    assert switched["request"]["request_id"] == "REQ-0001"  # type: ignore[index]
    second_session_id = switched["session_id"]  # type: ignore[index]

    status, _headers, data = http_request(
        host, port, "GET", f"/api/sessions/{first_session_id}"
    )
    assert status == 404

    # Decision errors return 409 with the current session snapshot.
    status, _headers, data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{second_session_id}/decision",
        payload={"action": "override", "override_unit_id": "U4"},
    )
    assert status == 409
    conflict = http_json(data)
    assert "error" in conflict  # type: ignore[operator]
    assert conflict["session"]["phase"] == "awaiting_human"  # type: ignore[index]
    assert conflict["session"]["human_actions"][-1]["accepted"] is False  # type: ignore[index]
    assert conflict["session"]["alerts"] == []  # type: ignore[index]

    status, _headers, data = http_request(
        host, port, "POST", f"/api/sessions/{second_session_id}/decision", payload={"action": "bogus"}
    )
    assert status == 409

    # Confirm and wait for the simulated trip to finish.
    status, _headers, data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{second_session_id}/decision",
        payload={"action": "confirm", "reason": "Dispatch for REQ-0001"},
    )
    assert status == 200
    traveling = http_json(data)
    assert traveling["phase"] == "traveling"  # type: ignore[index]
    assert traveling["alerts"] == []  # type: ignore[index]
    final = wait_http_completed(host, port, second_session_id)
    assert final["phase"] == "completed"
    assert final["outcome"]["evaluator_only"] is True
    assert final["outcome"]["status"] in ("arrived_safe", "arrived_unsafe")
    assert len(final["alerts"]) == 1
    assert final["alerts"][0]["simulated"] is True
    assert final["trip"]["executed_unit_id"] == "U3"

    # Queue/requester projection never leaks the hidden verdict.
    status, _headers, data = http_request(host, port, "GET", "/api/requests")
    assert status == 200
    listing_text = data.decode("utf-8")
    listing = json.loads(listing_text)
    tracking = listing["requests"][0]["tracking"]
    assert listing["requests"][0]["method"] == "B1"
    assert tracking["status"] == "arrived"
    assert tracking["status_tone"] == "mint"
    assert tracking["unit_id"] == "U3"
    assert tracking["method"] == "B1"
    for forbidden in ("arrived_safe", "arrived_unsafe", "evaluator_only", "safe_arrival"):
        assert forbidden not in listing_text

    # A completed session refuses further decisions with 409 and a snapshot.
    status, _headers, data = http_request(
        host, port, "POST", f"/api/sessions/{second_session_id}/decision", payload={"action": "confirm"}
    )
    assert status == 409
    assert http_json(data)["session"]["phase"] == "completed"  # type: ignore[index]

    # Closing a session removes it; closing again is a 404.
    status, _headers, data = http_request(
        host, port, "POST", f"/api/sessions/{second_session_id}/close"
    )
    assert status == 200
    assert http_json(data) == {"closed": True}
    status, _headers, _data = http_request(
        host, port, "GET", f"/api/sessions/{second_session_id}"
    )
    assert status == 404
    status, _headers, _data = http_request(
        host, port, "POST", f"/api/sessions/{second_session_id}/close"
    )
    assert status == 404


def test_http_session_creation_errors_and_demo_flow(live_server):
    host, port, _store = live_server

    status, _headers, data = http_request(
        host, port, "POST", "/api/sessions", payload={"request_id": "REQ-9999"}
    )
    assert status == 404
    assert "unknown request" in http_json(data)["error"]  # type: ignore[index]

    for payload in (
        {"scenario": "unknown"},
        {"scenario": "normal", "method": "Q9"},
        {"request_id": 123},
        {"request_id": "REQ-0001", "method": "Q9"},
    ):
        status, _headers, data = http_request(host, port, "POST", "/api/sessions", payload=payload)
        assert status in (400, 404), payload
        assert "error" in http_json(data)  # type: ignore[operator]

    status, _headers, data = http_request(
        host, port, "POST", "/api/sessions", raw_body=b"[]"
    )
    assert status == 400

    status, _headers, data = http_request(
        host, port, "POST", "/api/sessions", payload={"scenario": "ambiguous", "method": "P2"}
    )
    assert status == 201
    ambiguous = http_json(data)
    assert ambiguous["phase"] == "abstain"  # type: ignore[index]
    assert ambiguous["request"] is None  # type: ignore[index]
    assert ambiguous["referral"]["reason_code"] == "conflicting_reports"  # type: ignore[index]
    session_id = ambiguous["session_id"]  # type: ignore[index]

    status, _headers, data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{session_id}/decision",
        payload={"action": "override", "override_unit_id": "U4"},
    )
    assert status == 409
    assert http_json(data)["session"]["phase"] == "abstain"  # type: ignore[index]

    status, _headers, data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{session_id}/decision",
        payload={
            "action": "override",
            "override_unit_id": "U1",
            "reason": "Manual override after referral",
        },
    )
    assert status == 200
    assert http_json(data)["phase"] == "traveling"  # type: ignore[index]
    final = wait_http_completed(host, port, session_id)
    assert final["phase"] == "completed"
    assert final["trip"]["executed_unit_id"] == "U1"
    assert final["trip"]["abstained"] is False
    assert final["outcome"]["evaluator_only"] is True
    assert final["outcome"]["status"] in ("arrived_safe", "arrived_unsafe")
    assert len(final["alerts"]) == 1
    assert final["alerts"][0]["confirmation_action"] == "override"

    # Replanning demo over HTTP: confirm initial proposal, then the revision.
    status, _headers, data = http_request(
        host, port, "POST", "/api/sessions", payload={"scenario": "replan", "method": "P2"}
    )
    assert status == 201
    replan_id = http_json(data)["session_id"]  # type: ignore[index]
    status, _headers, _data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{replan_id}/decision",
        payload={"action": "confirm"},
    )
    assert status == 200
    deadline = time.monotonic() + 15
    pending = None
    while time.monotonic() < deadline:
        status, _headers, data = http_request(host, port, "GET", f"/api/sessions/{replan_id}")
        assert status == 200
        pending = http_json(data)
        if pending["phase"] == "pending_replan":  # type: ignore[index]
            break
        time.sleep(0.02)
    assert pending is not None and pending["phase"] == "pending_replan"  # type: ignore[index]
    assert pending["pending_replan"]["replan_number"] == 1  # type: ignore[index]
    assert pending["alerts"] == []  # type: ignore[index]

    status, _headers, data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{replan_id}/decision",
        payload={"action": "override", "override_unit_id": "U2"},
    )
    assert status == 409
    assert "Mid-trip reassignment" in http_json(data)["error"]  # type: ignore[index]

    status, _headers, _data = http_request(
        host,
        port,
        "POST",
        f"/api/sessions/{replan_id}/decision",
        payload={"action": "confirm", "reason": "Accept revised route"},
    )
    assert status == 200
    replanned = wait_http_completed(host, port, replan_id)
    assert replanned["trip"]["replan_count"] == 1
    assert len(replanned["alerts"]) == 2
    assert all("NOT FOR REAL DISPATCH" in alert["banner"] for alert in replanned["alerts"])

    status, _headers, data = http_request(
        host,
        port,
        "POST",
        "/api/sessions/" + "f" * 32 + "/decision",
        payload={"action": "confirm"},
    )
    assert status == 404
    status, _headers, _data = http_request(
        host, port, "POST", "/api/sessions/" + "f" * 32 + "/close"
    )
    assert status == 404
    status, _headers, _data = http_request(host, port, "GET", "/api/does-not-exist")
    assert status == 404


def test_live_server_reports_loopback_address(live_server):
    host, port, store = live_server
    assert host == "127.0.0.1"
    assert port > 0
    assert isinstance(store, ConsoleStore)
