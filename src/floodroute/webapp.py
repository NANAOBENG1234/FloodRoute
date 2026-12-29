"""Offline local web app for the FloodRoute synthetic prototype.

The app is a thin, local-only presentation layer over the existing FloodRoute
agent, risk estimator, search, trip engine and outcome simulator.  It has two
linked views: a resident request portal that queues synthetic locality
emergencies, and a dispatch console that guides a human dispatcher through a
proposed route, decision gate, simulated trip and evaluation-only outcome.
It never contacts real emergency services and it never sends real alerts.
Every graph, unit, locality request, closure report and alert in this module
is a synthetic fixture.  FloodRoute is a simulation and not an operational
emergency tool or a real emergency channel.

Design boundaries
-----------------
* The HTTP server binds to ``127.0.0.1`` only and serves bundled static files.
  There are no CDNs, remote fonts, external APIs or outbound network calls.
* The agent still receives only :class:`~floodroute.agent.AgentInput`: a
  distress report, agent-visible closure reports, the read-only graph, units
  and versioned configuration.  Hidden ground truth stays inside the session
  and is used only by the evaluation-side outcome simulator after a trip.
* A locality request is placed on a junction of the synthetic fixture grid.
  It is not real Accra geocoding, and the requester tracking summary never
  exposes hidden truth or the evaluator-only verdict.
* A simulated alert exists only after an explicit confirm or override action.
* The console adds a UTC wall-clock timestamp to each recorded human action so
  the audit trail shows when the officer acted.  The core engine's
  :class:`~floodroute.human.HumanDecision` objects are otherwise unchanged.
"""

from __future__ import annotations

import argparse
import json
import re
import threading
import time
import uuid
import webbrowser
from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Mapping, Sequence
from urllib.parse import urlparse

from floodroute import __version__
from floodroute.agent import AgentDecision, AgentInput, FloodRouteAgent, OverrideError
from floodroute.cases import CaseDefinition
from floodroute.config import ConfigBundle, load_configs
from floodroute.demo import (
    GENERATED_DEMO_SPECS,
    FIXTURE_GRAPH_PATH,
    FIXTURE_SUSCEPTIBILITY_PATH,
    FIXTURE_UNITS_PATH,
)
from floodroute.engine import TripResult, run_trip
from floodroute.evaluation import DEFAULT_DATA_LABEL, DEFAULT_GRAPH_SOURCE, generate_case_scenario
from floodroute.generator import (
    ClosureInterval,
    all_reports,
    ground_truth_for_evaluation,
    load_susceptibility,
)
from floodroute.graph.loader import build_graph_from_data, load_graph
from floodroute.graph.model import Graph
from floodroute.human import HUMAN_ACTIONS, HumanDecision, HumanDecisionError
from floodroute.reports import ClosureReport, DistressReport
from floodroute.risk import RiskAssessment, assess_risk
from floodroute.search import METHOD_DESCRIPTIONS, METHODS
from floodroute.simulator import Outcome, has_passable_route_at_dispatch, simulate_outcome
from floodroute.units import Unit, build_units_from_data, load_units

WEB_DIR = Path(__file__).resolve().parent / "web"
LOOPBACK_HOST = "127.0.0.1"
DEFAULT_PORT = 8765

SIMULATION_DISCLAIMER = (
    "Simulation only. FloodRoute is a research prototype and not an operational "
    "emergency tool. All graphs, units, incidents, closures and alerts are synthetic; "
    "no real alert is sent and no emergency service is contacted."
)

SCENARIO_ORDER: tuple[str, ...] = ("normal", "replan", "ambiguous", "failure", "blocked")

EMERGENCY_TYPES: dict[str, str] = {
    "flood": "Flood / trapped by water",
    "medical": "Medical emergency",
    "fire": "Fire / smoke",
    "collapse": "Building collapse",
    "other": "Other emergency",
}
REQUEST_SEVERITIES: tuple[str, ...] = ("low", "medium", "high")
REQUEST_TEXT_LIMITS = {
    "requester_name": 80,
    "contact": 60,
    "description": 500,
}
REQUEST_DEFAULT_METHOD = "P2"

SCENARIO_META: dict[str, dict[str, Any]] = {
    "normal": {
        "key": "normal",
        "title": "Clear corridor",
        "subtitle": "Low rainfall · clear-route normal case",
        "tag": "S1",
        "expectation": "Recommendation expected on the fixture",
        "tone": "mint",
    },
    "replan": {
        "key": "replan",
        "title": "Sudden closure",
        "subtitle": "Onset after dispatch · P2 replans mid-trip",
        "tag": "S4",
        "expectation": "P2 replanning stress test",
        "tone": "amber",
    },
    "ambiguous": {
        "key": "ambiguous",
        "title": "Conflicting field reports",
        "subtitle": "Closed vs reopened · abstain and refer",
        "tag": "S5",
        "expectation": "Abstention and referral test",
        "tone": "coral",
    },
    "failure": {
        "key": "failure",
        "title": "Off-graph incident",
        "subtitle": "Snap distance exceeded · refer to officer",
        "tag": "S2",
        "expectation": "Snap-distance referral test",
        "tone": "coral",
    },
    "blocked": {
        "key": "blocked",
        "title": "Severed corridor",
        "subtitle": "Hand-built 3-node line · no finite-cost route",
        "tag": "DEMO",
        "expectation": "No-route referral test",
        "tone": "coral",
    },
    # Not part of SCENARIO_ORDER: created only by the locality request portal.
    "request": {
        "key": "request",
        "title": "Locality request",
        "subtitle": "Citizen-submitted synthetic emergency",
        "tag": "REQUEST",
        "expectation": "Locality request routed on the S1 fixture conditions",
        "tone": "mint",
    },
}

METHOD_LABELS: dict[str, str] = {
    "B0": "Uniform-cost",
    "B1": "A* travel time",
    "P1": "Risk-aware A*",
    "P2": "Risk-aware + replan",
}

_MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
}


class ConsoleSessionError(ValueError):
    """Raised when an officer action is not valid for the current session state."""


class SessionClosedError(RuntimeError):
    """Internal signal used to unblock a simulation thread when a session closes."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _canonical_segment(edge_id: str) -> str:
    parts = edge_id.split("--")
    if len(parts) == 2 and all(part.strip() for part in parts):
        return "--".join(sorted(parts))
    return edge_id


@dataclass(frozen=True)
class ScenarioBundle:
    """All synthetic inputs for one scripted demo scenario."""

    key: str
    graph: Graph
    units: tuple[Unit, ...]
    distress_report: DistressReport | None
    input_error: str | None
    report_stream: tuple[ClosureReport, ...]
    ground_truth: tuple[ClosureInterval, ...]
    decision_time_s: float
    scenario_meta: Mapping[str, Any]
    case_meta: Mapping[str, Any]
    data_label: str
    graph_source: str
    source_description: str
    request_info: Mapping[str, Any] | None = None


@dataclass
class EmergencyRequest:
    """One synthetic locality emergency request submitted through the portal."""

    request_id: str
    created_at_utc: str
    requester_name: str
    contact: str | None
    node_id: str
    locality_label: str
    emergency_type: str
    emergency_label: str
    severity: str
    description: str | None
    people_affected: int | None
    method: str = REQUEST_DEFAULT_METHOD
    session_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "request_id": self.request_id,
            "created_at_utc": self.created_at_utc,
            "requester_name": self.requester_name,
            "contact": self.contact,
            "node_id": self.node_id,
            "locality_label": self.locality_label,
            "emergency_type": self.emergency_type,
            "emergency_label": self.emergency_label,
            "severity": self.severity,
            "description": self.description,
            "people_affected": self.people_affected,
            "method": self.method,
            "session_id": self.session_id,
        }


@dataclass(frozen=True)
class HumanActionRecord:
    """One human-confirmation action recorded by the console."""

    stage: str
    action: str
    reason: str | None
    override_unit_id: str | None
    recorded_at_utc: str
    simulated_time_s: float
    accepted: bool
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "stage": self.stage,
            "action": self.action,
            "reason": self.reason,
            "override_unit_id": self.override_unit_id,
            "recorded_at_utc": self.recorded_at_utc,
            "simulated_time_s": self.simulated_time_s,
            "accepted": self.accepted,
            "note": self.note,
        }


@dataclass(frozen=True)
class _PendingReplan:
    replan_number: int
    decision: AgentDecision
    previous_route: tuple[str, ...]
    trigger_report_ids: tuple[str, ...]
    triggered_at_s: float


def _blocked_demo_bundle(configs: ConfigBundle, key: str) -> ScenarioBundle:
    """Build the hand-built three-node blocked-corridor demo fixture."""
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
    return ScenarioBundle(
        key=key,
        graph=graph,
        units=units,
        distress_report=distress,
        input_error=None,
        report_stream=(report,),
        ground_truth=(ClosureInterval(segment_id="X1--X2", start_s=900.0, end_s=None),),
        decision_time_s=decision_time,
        scenario_meta={
            "profile": "hand_built_blocked",
            "seed": 0,
            "generator_version": "hand-built-synthetic-fixture",
            "decision_time_s": decision_time,
            "event_window_s": 2400.0,
            "scenario_id": "demo-failure-blocked-route",
            "note": "hand-built 3-node synthetic graph; a single reported closure cuts the only path",
        },
        case_meta={
            "case_id": "demo-failure-blocked-route",
            "split": "fixture_smoke",
            "case_class": "failure",
            "lat": distress.lat,
            "lon": distress.lon,
            "purpose": "no finite-cost route; abstain and refer",
        },
        data_label="SYNTHETIC HAND-BUILT DEMO - NOT OSM DATA",
        graph_source="hand-built graph in floodroute/demo.py",
        source_description="fresh closure report removes the only finite-cost route",
    )


def build_scenario(
    key: str,
    configs: ConfigBundle,
    *,
    fixture_graph: Graph | None = None,
    fixture_units: Sequence[Unit] | None = None,
    susceptibility: Mapping[str, float] | None = None,
) -> ScenarioBundle:
    """Build one scripted synthetic demo scenario by key."""
    if key not in SCENARIO_ORDER:
        raise ConsoleSessionError(
            f"unknown scenario {key!r}; expected one of {', '.join(SCENARIO_ORDER)}"
        )
    if key == "blocked":
        return _blocked_demo_bundle(configs, key)

    graph = fixture_graph or load_graph(FIXTURE_GRAPH_PATH, configs.speed_table).graph
    units = tuple(fixture_units) if fixture_units is not None else load_units(FIXTURE_UNITS_PATH, graph)
    exposure = (
        susceptibility
        if susceptibility is not None
        else load_susceptibility(FIXTURE_SUSCEPTIBILITY_PATH)
    )
    spec = GENERATED_DEMO_SPECS[key]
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
    scenario = generate_case_scenario(case, graph, exposure, configs)
    t0 = float(scenario.decision_time_s)
    distress = DistressReport(
        incident_id=case.case_id,
        lat=case.lat,
        lon=case.lon,
        severity=case.severity,
        reported_time_s=t0,
    )
    return ScenarioBundle(
        key=key,
        graph=graph,
        units=units,
        distress_report=distress,
        input_error=None,
        report_stream=all_reports(scenario),
        ground_truth=ground_truth_for_evaluation(scenario),
        decision_time_s=t0,
        scenario_meta={
            "profile": case.profile,
            "seed": case.seed,
            "generator_version": scenario.generator_version,
            "decision_time_s": t0,
            "event_window_s": scenario.event_window_s,
            "scenario_id": scenario.scenario_id,
            "note": "synthetic fixture scenario; demo seed chosen on the fixture only",
        },
        case_meta=case.to_dict(),
        data_label=DEFAULT_DATA_LABEL,
        graph_source=DEFAULT_GRAPH_SOURCE,
        source_description=spec["purpose"],
    )


def _locality_label(node_id: str) -> str:
    """Human-readable label for a synthetic fixture junction (never a real place)."""
    row = node_id[:1] if node_id else "?"
    return f"Row {row} · junction {node_id}"


def build_request_scenario(
    request: EmergencyRequest,
    configs: ConfigBundle,
    *,
    fixture_graph: Graph | None = None,
    fixture_units: Sequence[Unit] | None = None,
    susceptibility: Mapping[str, float] | None = None,
) -> ScenarioBundle:
    """Place one synthetic locality request onto the S1 fixture conditions.

    The graph, units, report stream and hidden truth are synthetic fixtures.
    Only the incident node, severity and metadata come from the request.
    """
    spec = GENERATED_DEMO_SPECS["normal"]
    graph = fixture_graph or load_graph(FIXTURE_GRAPH_PATH, configs.speed_table).graph
    units = (
        tuple(fixture_units)
        if fixture_units is not None
        else load_units(FIXTURE_UNITS_PATH, graph)
    )
    exposure = (
        susceptibility
        if susceptibility is not None
        else load_susceptibility(FIXTURE_SUSCEPTIBILITY_PATH)
    )
    node = graph.nodes.get(request.node_id)
    if node is None:
        raise ConsoleSessionError(f"unknown locality node: {request.node_id!r}")
    t0 = float(spec["decision_time_s"])
    case_id = f"request-{request.request_id.lower()}"
    case = CaseDefinition(
        case_id=case_id,
        split="locality_request",
        location_id=f"request-{request.node_id.lower()}",
        profile=spec["profile"],
        seed=spec["seed"],
        lat=node.lat,
        lon=node.lon,
        decision_time_s=t0,
        case_class="normal",
        severity=request.severity,
        purpose=f"locality request: {request.emergency_label} at junction {request.node_id}",
    )
    scenario = generate_case_scenario(case, graph, exposure, configs)
    distress = DistressReport(
        incident_id=case_id,
        lat=node.lat,
        lon=node.lon,
        severity=request.severity,
        reported_time_s=t0,
    )
    return ScenarioBundle(
        key="request",
        graph=graph,
        units=units,
        distress_report=distress,
        input_error=None,
        report_stream=all_reports(scenario),
        ground_truth=ground_truth_for_evaluation(scenario),
        decision_time_s=t0,
        scenario_meta={
            "profile": case.profile,
            "seed": case.seed,
            "generator_version": scenario.generator_version,
            "decision_time_s": t0,
            "event_window_s": scenario.event_window_s,
            "scenario_id": scenario.scenario_id,
            "note": "synthetic locality request on S1 fixture conditions; not a frozen evaluation case",
        },
        case_meta=case.to_dict(),
        data_label="SYNTHETIC LOCALITY REQUEST - FIXTURE GRID, NOT REAL ACCRA DATA",
        graph_source=DEFAULT_GRAPH_SOURCE,
        source_description=(
            f"locality request in row {request.node_id[:1]} at junction {request.node_id}"
        ),
        request_info=request.to_dict(),
    )


def _request_tracking(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    """Derive requester/queue-facing tracking fields from a session snapshot.

    This deliberately exposes only whether a simulated trip is queued, running,
    arrived or referred. Evaluator-only outcome details (including any hidden
    truth verdict) stay in the session snapshot for the dispatch console, never
    in this summary, and arrival status does not reveal the evaluator verdict.
    """
    phase = snapshot.get("phase")
    trip = snapshot.get("trip") or {}
    outcome = snapshot.get("outcome") or {}
    decision = snapshot.get("decision") or {}
    pending = snapshot.get("pending_replan")
    active = pending["decision"] if pending else decision
    rec = active.get("recommendation") if active else None

    status = "starting"
    label = "Preparing simulated route"
    tone = "mint"
    if phase == "awaiting_human":
        status, label, tone = "awaiting_review", "Awaiting dispatcher review", "mint"
    elif phase == "pending_replan":
        status, label, tone = "revision_review", "Revised route awaiting review", "amber"
    elif phase == "traveling":
        status, label, tone = "en_route", "Simulated responder en route", "mint"
    elif phase == "abstain":
        status, label, tone = "referred", "Referred to a dispatcher", "coral"
    elif phase == "error":
        status, label, tone = "error", "Simulation session error", "coral"
    elif phase == "completed":
        outcome_status = outcome.get("status")
        traversed = bool(trip.get("traversals"))
        if trip.get("human_rejected"):
            status, label, tone = "rejected", "Recommendation rejected - no unit sent", "amber"
        elif outcome_status in ("arrived_safe", "arrived_unsafe"):
            # Both arrival verdicts look identical to the requester tracker;
            # the evaluator-only truth is never surfaced through this summary.
            status, label, tone = "arrived", "Simulated responder arrived", "mint"
        elif outcome_status == "mid_trip_abstention" or (trip.get("abstained") and traversed):
            status, label, tone = "referred", "Simulated trip paused - referred to dispatcher", "amber"
        else:
            status, label, tone = "referred", "Referred to a dispatcher", "amber"

    unit_id = None
    route = None
    if trip.get("executed_unit_id"):
        unit_id = trip["executed_unit_id"]
        route = trip.get("executed_route")
    elif phase in ("awaiting_human", "pending_replan", "traveling") and rec:
        # Before a human decision this is a proposed unit, not an assigned one.
        # Once the case completes without an executed trip (rejected/referred),
        # no unit or route is shown so the queue does not imply a dispatch.
        unit_id = rec.get("unit_id")
        route = rec.get("route")
    return {
        "status": status,
        "status_label": label,
        "status_tone": tone,
        "phase": phase,
        "method": snapshot.get("method"),
        "unit_id": unit_id,
        "route_node_path": list(route.get("node_path", [])) if route else [],
        "travel_time_s": route.get("travel_time_s") if route else None,
        "decision_status": (decision or {}).get("status"),
    }


def _serialize_decision(decision: AgentDecision) -> dict[str, Any]:
    payload = decision.to_dict()
    payload["risk_assessment"] = (
        decision.risk_assessment.to_dict() if decision.risk_assessment is not None else None
    )
    return payload


def _serialize_graph(graph: Graph) -> dict[str, Any]:
    return {
        "graph_id": graph.graph_id,
        "version": graph.version,
        "v_max_mps": graph.v_max_mps,
        "node_count": len(graph.nodes),
        "directed_edge_count": len(graph.edges),
        "segment_count": len(graph.segment_ids()),
        "nodes": [
            {"id": node.id, "lat": node.lat, "lon": node.lon}
            for node in sorted(graph.nodes.values(), key=lambda item: item.id)
        ],
        "edges": [
            {
                "id": edge.id,
                "u": edge.u,
                "v": edge.v,
                "segment_id": edge.segment_id,
                "length_m": edge.length_m,
                "road_class": edge.road_class,
                "travel_time_s": edge.travel_time_s,
                "geometry": [list(point) for point in edge.geometry],
            }
            for edge in sorted(graph.edges.values(), key=lambda item: item.id)
        ],
    }


def _serialize_units(units: Sequence[Unit]) -> list[dict[str, Any]]:
    return [
        {
            "unit_id": unit.unit_id,
            "node_id": unit.node_id,
            "available": unit.available,
            "kind": unit.kind,
        }
        for unit in sorted(units, key=lambda item: item.unit_id)
    ]


def _serialize_report(report: ClosureReport, visible_until_s: float | None) -> dict[str, Any]:
    payload = report.to_dict()
    payload["segment_id"] = _canonical_segment(report.edge_id)
    payload["age_s"] = (
        max(0.0, float(visible_until_s) - report.report_time_s)
        if visible_until_s is not None
        else None
    )
    return payload


def _model_config_dict(configs: ConfigBundle) -> dict[str, Any]:
    model = configs.model
    return {
        "config_version": model.version,
        "lambda": model.lam,
        "cost_threshold_s": model.cost_threshold_s,
        "snap_distance_m": model.snap_distance_m,
        "risk_tau_s": model.risk_tau_s,
        "hard_closure_max_age_s": model.hard_closure_max_age_s,
        "report_stale_after_s": model.report_stale_after_s,
        "conflict_window_s": model.conflict_window_s,
        "max_replans": model.max_replans,
        "speed_table_version": configs.speed_table.version,
        "speeds_mps": {
            road_class: configs.speed_table.classes[road_class]
            for road_class in sorted(configs.speed_table.classes)
        },
        "status": "Untuned prototype defaults. Dev-set tuning has not been performed.",
    }


class ConsoleSession:
    """One interactive simulation session for a scenario and method.

    The agent and trip engine run in a small daemon thread using the existing
    ``run_trip`` and ``Dispatcher`` protocol.  When the engine needs a human
    decision, the dispatcher blocks on this session's condition variable until
    the HTTP handler records an explicit officer action.
    """

    def __init__(
        self,
        bundle: ScenarioBundle,
        configs: ConfigBundle,
        *,
        method: str = "P2",
        session_id: str | None = None,
    ) -> None:
        if method not in METHODS:
            raise ConsoleSessionError(
                f"unknown method {method!r}; expected one of {', '.join(METHODS)}"
            )
        self.session_id = session_id or uuid.uuid4().hex
        self.bundle = bundle
        self.configs = configs
        self.method = method
        self.scenario_key = bundle.key

        self._cond = threading.Condition()
        self._closed = False
        self._thread: threading.Thread | None = None

        self._agent = FloodRouteAgent()
        self._t0 = float(bundle.decision_time_s)
        self._initial_reports = tuple(
            sorted(
                (report for report in bundle.report_stream if report.report_time_s <= self._t0),
                key=lambda report: (report.report_time_s, report.report_id),
            )
        )
        self._visible_report_ids: set[str] = {
            report.report_id for report in self._initial_reports
        }
        self._agent_input = AgentInput(
            case_id=str(bundle.case_meta["case_id"]),
            distress_report=bundle.distress_report,
            closure_reports=self._initial_reports,
            decision_time_s=self._t0,
            graph=bundle.graph,
            units=tuple(bundle.units),
            config=configs.model,
            method=method,
            input_error=bundle.input_error,
        )
        self._initial_decision = self._agent.initial_decision(self._agent_input)
        self._display_decision = self._initial_decision
        self._override_decision: AgentDecision | None = None
        self._replan_nodes_expanded = 0
        self._active_route_path: tuple[str, ...] | None = (
            tuple(self._initial_decision.recommendation.route.node_path)
            if self._initial_decision.recommendation is not None
            else None
        )

        self._initial_human: HumanDecision | None = None
        self._replan_human: HumanDecision | None = None
        self._referral_override: HumanDecision | None = None
        self._pending_replan: _PendingReplan | None = None
        self._human_actions: list[HumanActionRecord] = []

        self._trip: TripResult | None = None
        self._outcome: Outcome | None = None
        self._passable_at_dispatch: bool | None = None
        self._runtime_s: float | None = None
        self._error: str | None = None

        if self._initial_decision.status == "abstain":
            # run_trip returns immediately for a pre-dispatch abstention.  The
            # session stays in the "abstain" phase so the officer can still try
            # an override, which is validated and run through the engine.
            try:
                self._run_sync_trip()
            except Exception as exc:  # pragma: no cover - defensive boundary
                self._error = f"{type(exc).__name__}: {exc}"
                self._phase = "error"
            else:
                self._phase = "abstain"
        else:
            self._phase = "awaiting_human"
            self._start_thread()

    # ------------------------------------------------------------------
    # Engine thread and dispatcher handshake
    # ------------------------------------------------------------------

    def _dispatcher(self) -> "_InteractiveDispatcher":
        return _InteractiveDispatcher(self)

    def _run_trip_kwargs(self) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "case_id": str(self.bundle.case_meta["case_id"]),
            "method": self.method,
            "graph": self.bundle.graph,
            "units": self.bundle.units,
            "distress_report": self.bundle.distress_report,
            "closure_reports": self.bundle.report_stream,
            "decision_time_s": self._t0,
            "config": self.configs.model,
            "input_error": self.bundle.input_error,
        }
        if self._referral_override is not None:
            kwargs["referral_override"] = self._referral_override
        return kwargs

    def _start_thread(self) -> None:
        with self._cond:
            self._start_thread_locked()

    def _start_thread_locked(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._thread = threading.Thread(
            target=self._thread_main,
            name=f"floodroute-console-{self.session_id[:8]}",
            daemon=True,
        )
        self._thread.start()

    def _compute_outcome(self, trip: TripResult) -> tuple[Outcome, bool]:
        outcome = simulate_outcome(
            self.bundle.ground_truth,
            trip.traversals,
            arrived=trip.arrived,
            departure_time_s=(
                trip.departure_time_s if trip.departure_time_s is not None else self._t0
            ),
            final_time_s=trip.final_time_s,
            rejected=trip.human_rejected,
        )
        incident_node = trip.initial_decision.incident_node
        passable = False
        if incident_node is not None and incident_node in self.bundle.graph.nodes:
            passable = has_passable_route_at_dispatch(
                self.bundle.graph,
                self.bundle.units,
                incident_node,
                self.bundle.ground_truth,
                self._t0,
            )
        return outcome, passable

    def _run_sync_trip(self) -> None:
        started = time.perf_counter()
        trip = run_trip(**self._run_trip_kwargs())
        outcome, passable = self._compute_outcome(trip)
        with self._cond:
            self._trip = trip
            self._outcome = outcome
            self._passable_at_dispatch = passable
            self._runtime_s = time.perf_counter() - started

    def _thread_main(self) -> None:
        started = time.perf_counter()
        try:
            trip = run_trip(dispatcher=self._dispatcher(), **self._run_trip_kwargs())
            outcome, passable = self._compute_outcome(trip)
        except Exception as exc:  # pragma: no cover - unexpected engine failure path
            with self._cond:
                self._error = f"{type(exc).__name__}: {exc}"
                self._phase = "error"
                self._cond.notify_all()
            return
        with self._cond:
            self._trip = trip
            self._outcome = outcome
            self._passable_at_dispatch = passable
            self._runtime_s = time.perf_counter() - started
            self._phase = "completed"
            self._cond.notify_all()

    def _wait_for_initial(self) -> HumanDecision:
        with self._cond:
            while self._initial_human is None:
                if self._closed:
                    raise SessionClosedError("session closed before an initial officer decision")
                self._cond.wait(timeout=0.25)
            return self._initial_human

    def _wait_for_replan(self, decision: AgentDecision, replan_number: int) -> HumanDecision:
        with self._cond:
            now = float(decision.decision_time_s)
            trigger_ids = tuple(
                sorted(
                    report.report_id
                    for report in self.bundle.report_stream
                    if report.report_id not in self._visible_report_ids
                    and report.report_time_s <= now
                )
            )
            self._visible_report_ids.update(trigger_ids)
            self._replan_nodes_expanded += decision.nodes_expanded_total
            self._pending_replan = _PendingReplan(
                replan_number=replan_number,
                decision=decision,
                previous_route=tuple(self._active_route_path or ()),
                trigger_report_ids=trigger_ids,
                triggered_at_s=now,
            )
            self._display_decision = decision
            self._replan_human = None
            self._phase = "pending_replan"
            self._cond.notify_all()
            while self._replan_human is None:
                if self._closed:
                    raise SessionClosedError("session closed while waiting for replan review")
                self._cond.wait(timeout=0.25)
            return self._replan_human

    def _prepare_override(self, human: HumanDecision) -> AgentDecision:
        """Validate an override through the agent before unblocking the engine."""
        try:
            decision = self._agent.override_decision(
                self._agent_input, human.override_unit_id or "", human.reason
            )
        except OverrideError as exc:
            self._human_actions.append(
                HumanActionRecord(
                    stage="attempt",
                    action="override",
                    reason=human.reason,
                    override_unit_id=human.override_unit_id,
                    recorded_at_utc=_utc_now(),
                    simulated_time_s=self._t0,
                    accepted=False,
                    note=str(exc),
                )
            )
            raise ConsoleSessionError(f"Override not recorded: {exc}") from exc
        self._override_decision = decision
        self._display_decision = decision
        self._active_route_path = (
            tuple(decision.recommendation.route.node_path)
            if decision.recommendation is not None
            else None
        )
        return decision

    # ------------------------------------------------------------------
    # Public actions
    # ------------------------------------------------------------------

    @property
    def phase(self) -> str:
        with self._cond:
            return self._phase

    def submit_decision(
        self,
        action: str,
        *,
        reason: str | None = None,
        override_unit_id: str | None = None,
    ) -> dict[str, Any]:
        """Record an officer action and advance the simulation.

        Raises :class:`ConsoleSessionError` or
        :class:`~floodroute.human.HumanDecisionError` for invalid actions.
        Returns the new snapshot.
        """
        if not isinstance(action, str) or action not in HUMAN_ACTIONS:
            raise ConsoleSessionError(f"action must be one of {HUMAN_ACTIONS}")
        clean_reason = None
        if reason is not None:
            if not isinstance(reason, str):
                raise ConsoleSessionError("reason must be text or null")
            clean_reason = reason.strip()[:400] or None
        clean_unit = None
        if override_unit_id is not None:
            if not isinstance(override_unit_id, str):
                raise ConsoleSessionError("override_unit_id must be text or null")
            clean_unit = override_unit_id.strip() or None
        human = HumanDecision(
            action=action, reason=clean_reason, override_unit_id=clean_unit
        )
        now_iso = _utc_now()

        with self._cond:
            if self._closed:
                raise ConsoleSessionError("This session has been closed.")
            if self._phase == "awaiting_human":
                if action == "override":
                    self._prepare_override(human)
                self._human_actions.append(
                    HumanActionRecord(
                        stage="initial",
                        action=action,
                        reason=human.reason,
                        override_unit_id=human.override_unit_id,
                        recorded_at_utc=now_iso,
                        simulated_time_s=self._t0,
                        accepted=True,
                        note=(
                            "override after referral"
                            if action == "override"
                            else None
                        ),
                    )
                )
                self._initial_human = human
                self._phase = "traveling"
                self._cond.notify_all()
                return self._snapshot_locked()

            if self._phase == "pending_replan":
                pending = self._pending_replan
                if pending is None:  # pragma: no cover - defensive
                    raise ConsoleSessionError("No revised route is waiting for review.")
                if action == "override":
                    raise ConsoleSessionError(
                        "Mid-trip reassignment to another unit is not implemented in this "
                        "prototype. Confirm the revised route or stop the trip."
                    )
                self._human_actions.append(
                    HumanActionRecord(
                        stage="replan",
                        action=action,
                        reason=human.reason,
                        override_unit_id=None,
                        recorded_at_utc=now_iso,
                        simulated_time_s=pending.triggered_at_s,
                        accepted=True,
                        note=f"revised route {pending.replan_number} "
                        + ("confirmed" if action == "confirm" else "rejected; trip halted"),
                    )
                )
                if action == "confirm" and pending.decision.recommendation is not None:
                    self._active_route_path = tuple(
                        pending.decision.recommendation.route.node_path
                    )
                self._pending_replan = None
                self._replan_human = human
                self._phase = "traveling"
                self._cond.notify_all()
                return self._snapshot_locked()

            if self._phase == "abstain":
                if action != "override":
                    raise ConsoleSessionError(
                        "The case was referred without a route; only an override can be recorded."
                    )
                self._prepare_override(human)
                self._human_actions.append(
                    HumanActionRecord(
                        stage="referral",
                        action="override",
                        reason=human.reason,
                        override_unit_id=human.override_unit_id,
                        recorded_at_utc=now_iso,
                        simulated_time_s=self._t0,
                        accepted=True,
                        note="override recorded after referral",
                    )
                )
                self._referral_override = human
                self._trip = None
                self._outcome = None
                self._passable_at_dispatch = None
                self._runtime_s = None
                self._error = None
                self._phase = "traveling"
                self._start_thread_locked()
                self._cond.notify_all()
                return self._snapshot_locked()

            if self._phase == "traveling":
                raise ConsoleSessionError(
                    "The simulated trip is still in progress; wait for the next update."
                )
            if self._phase == "completed":
                raise ConsoleSessionError(
                    "This session is complete. Start a new session to run another case."
                )
            if self._phase == "error":
                raise ConsoleSessionError(f"The session is in an error state: {self._error}")
            raise ConsoleSessionError(f"Cannot record a decision in phase {self._phase!r}.")

    def wait_for_phase(self, phase: str, timeout: float = 5.0) -> bool:
        """Block until the session reaches ``phase`` (test helper)."""
        deadline = time.monotonic() + timeout
        with self._cond:
            while self._phase != phase:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                self._cond.wait(timeout=min(0.1, remaining))
            return True

    def close(self) -> None:
        """Release any blocked engine thread; the session becomes unusable."""
        with self._cond:
            self._closed = True
            if self._initial_human is None:
                self._initial_human = HumanDecision(
                    action="reject", reason="session closed by console"
                )
            if self._replan_human is None:
                self._replan_human = HumanDecision(
                    action="reject", reason="session closed by console"
                )
            self._cond.notify_all()
            thread = self._thread
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2.0)

    # ------------------------------------------------------------------
    # Snapshot for the browser UI
    # ------------------------------------------------------------------

    def _risk_for_display_locked(self, active: AgentDecision) -> RiskAssessment | None:
        if active.risk_assessment is not None:
            return active.risk_assessment
        if (
            self._phase == "completed"
            and self._trip is not None
            and self._trip.abstained
            and self.method in ("P1", "P2")
        ):
            trip = self._trip
            ids = set(trip.reports_available_at_decision) | set(
                trip.reports_seen_after_decision
            )
            final_time = trip.final_time_s if trip.final_time_s is not None else self._t0
            reports = tuple(
                report
                for report in self.bundle.report_stream
                if report.report_id in ids and report.report_time_s <= final_time
            )
            if reports:
                return assess_risk(reports, final_time, self.configs.model)
        return None

    def _build_alerts(self, trip: TripResult) -> list[dict[str, Any]]:
        alerts: list[dict[str, Any]] = []
        if trip.alert is not None:
            alerts.append({"stage": "initial", **dict(trip.alert)})
        for record in trip.replans:
            if record.alert_drafted is not None:
                alerts.append(
                    {
                        "stage": f"replan_{record.replan_number}",
                        **dict(record.alert_drafted),
                    }
                )
        return alerts

    def _snapshot_locked(self) -> dict[str, Any]:
        pending = self._pending_replan
        active = pending.decision if pending is not None else self._display_decision
        trip = self._trip
        outcome = self._outcome

        if trip is not None:
            visible_ids = (
                set(self._visible_report_ids)
                | set(trip.reports_available_at_decision)
                | set(trip.reports_seen_after_decision)
            )
        else:
            visible_ids = set(self._visible_report_ids)

        if trip is not None:
            visible_until = (
                trip.final_time_s if trip.final_time_s is not None else self._t0
            )
        elif pending is not None:
            visible_until = pending.triggered_at_s
        else:
            visible_until = float(active.decision_time_s)

        visible_reports = sorted(
            (r for r in self.bundle.report_stream if r.report_id in visible_ids),
            key=lambda report: (report.report_time_s, report.report_id),
        )
        reports_payload = [
            _serialize_report(report, visible_until) for report in visible_reports
        ]
        report_lookup = {item["report_id"]: item for item in reports_payload}

        risk = self._risk_for_display_locked(active)
        referral: dict[str, Any] | None = None
        if trip is not None and trip.abstained and trip.referral is not None:
            referral = trip.referral.to_dict()
        elif active.status == "abstain" and active.referral is not None:
            referral = active.referral.to_dict()

        pending_payload: dict[str, Any] | None = None
        if pending is not None:
            pending_payload = {
                "replan_number": pending.replan_number,
                "triggered_at_s": pending.triggered_at_s,
                "trigger_report_ids": list(pending.trigger_report_ids),
                "trigger_reports": [
                    report_lookup[report_id]
                    for report_id in pending.trigger_report_ids
                    if report_id in report_lookup
                ],
                "previous_route": list(pending.previous_route),
                "decision": _serialize_decision(pending.decision),
                "max_replans": self.configs.model.max_replans,
            }

        if trip is not None:
            nodes_expanded = trip.nodes_expanded_total
            replan_count = trip.replan_count
        else:
            nodes_expanded = (
                self._initial_decision.nodes_expanded_total
                + (
                    self._override_decision.nodes_expanded_total
                    if self._override_decision is not None
                    else 0
                )
                + self._replan_nodes_expanded
            )
            replan_count = pending.replan_number if pending is not None else 0

        incident: dict[str, Any] | None = None
        distress = self.bundle.distress_report
        if distress is not None:
            snap_limit = self.configs.model.snap_distance_m
            snap_distance = self._initial_decision.snap_distance_m
            incident = {
                "lat": distress.lat,
                "lon": distress.lon,
                "severity": distress.severity,
                "reported_time_s": distress.reported_time_s,
                "snapped_node": self._initial_decision.incident_node,
                "snap_distance_m": snap_distance,
                "snap_distance_limit_m": snap_limit,
                "snapped": bool(
                    snap_distance is not None and snap_distance <= snap_limit
                ),
            }

        scenario = {
            **SCENARIO_META.get(self.scenario_key, SCENARIO_META["request"]),
            "case_id": self.bundle.case_meta.get("case_id"),
            "case_class": self.bundle.case_meta.get("case_class"),
            "profile": self.bundle.scenario_meta.get("profile"),
            "seed": self.bundle.scenario_meta.get("seed"),
            "decision_time_s": self._t0,
            "event_window_s": self.bundle.scenario_meta.get("event_window_s"),
            "generator_version": self.bundle.scenario_meta.get("generator_version"),
            "purpose": self.bundle.case_meta.get("purpose"),
            "source_description": self.bundle.source_description,
            "data_label": self.bundle.data_label,
            "graph_source": self.bundle.graph_source,
            "frozen": False,
            "cases_note": "Scripted fixture demo case - not part of the frozen evaluation manifest.",
        }

        outcome_payload: dict[str, Any] | None = None
        if outcome is not None:
            outcome_payload = {
                **outcome.to_dict(),
                "evaluator_only": True,
                "has_passable_route_at_dispatch": self._passable_at_dispatch,
                "note": (
                    "Evaluator-only view of the hidden simulation truth. The agent never "
                    "reads this outcome or the true closure intervals."
                ),
            }

        return {
            "session_id": self.session_id,
            "phase": self._phase,
            "scenario": scenario,
            "request": (
                dict(self.bundle.request_info)
                if self.bundle.request_info is not None
                else None
            ),
            "method": self.method,
            "method_description": METHOD_DESCRIPTIONS[self.method],
            "data_notice": self.bundle.data_label,
            "graph": _serialize_graph(self.bundle.graph),
            "units": _serialize_units(self.bundle.units),
            "incident": incident,
            "config": _model_config_dict(self.configs),
            "reports": reports_payload,
            "visible_reports_until_s": visible_until,
            "decision": _serialize_decision(active),
            "initial_decision": _serialize_decision(self._initial_decision),
            "risk_overlay": risk.to_dict() if risk is not None else None,
            "pending_replan": pending_payload,
            "referral": referral,
            "human_actions": [action.to_dict() for action in self._human_actions],
            "alerts": self._build_alerts(trip) if trip is not None else [],
            "trip": trip.to_dict() if trip is not None else None,
            "outcome": outcome_payload,
            "metrics": {
                "nodes_expanded_total": nodes_expanded,
                "replan_count": replan_count,
                "runtime_s": self._runtime_s,
            },
            "error": self._error,
        }

    def snapshot(self) -> dict[str, Any]:
        """Return a JSON-serialisable view of the session for the console UI."""
        with self._cond:
            return self._snapshot_locked()


class _InteractiveDispatcher:
    """Blocking dispatcher that connects ``run_trip`` to the browser session."""

    label = "simulated console dispatcher"

    def __init__(self, session: ConsoleSession) -> None:
        self._session = session

    def decide_initial(self, decision: AgentDecision) -> HumanDecision:
        return self._session._wait_for_initial()

    def decide_replan(self, decision: AgentDecision, replan_number: int) -> HumanDecision:
        return self._session._wait_for_replan(decision, replan_number)


class ConsoleStore:
    """In-memory session store and scenario metadata for one local server."""

    def __init__(
        self,
        configs: ConfigBundle | None = None,
        *,
        max_sessions: int = 80,
    ) -> None:
        self.configs = configs or load_configs()
        self.max_sessions = max_sessions
        self._fixture_graph = load_graph(
            FIXTURE_GRAPH_PATH, self.configs.speed_table
        ).graph
        self._fixture_units = load_units(FIXTURE_UNITS_PATH, self._fixture_graph)
        self._susceptibility = load_susceptibility(FIXTURE_SUSCEPTIBILITY_PATH)
        self._sessions: "OrderedDict[str, ConsoleSession]" = OrderedDict()
        self._requests: "OrderedDict[str, EmergencyRequest]" = OrderedDict()
        self._request_counter = 0
        self._lock = threading.Lock()
        self._localities = [
            {
                "node_id": node.id,
                "row": node.id[:1],
                "label": _locality_label(node.id),
                "lat": node.lat,
                "lon": node.lon,
            }
            for node in sorted(self._fixture_graph.nodes.values(), key=lambda item: item.id)
        ]

    def meta(self) -> dict[str, Any]:
        """Return static metadata for the console shell."""
        default_node = "D1" if "D1" in self._fixture_graph.nodes else self._localities[0]["node_id"]
        return {
            "product": "FloodRoute",
            "version": __version__,
            "simulation_only": True,
            "disclaimer": SIMULATION_DISCLAIMER,
            "data_notice": "Synthetic fixture data only. No OSM extract, real Accra roads or real units are loaded.",
            "methods": [
                {
                    "id": method,
                    "label": METHOD_LABELS[method],
                    "description": METHOD_DESCRIPTIONS[method],
                }
                for method in METHODS
            ],
            "scenarios": [SCENARIO_META[key] for key in SCENARIO_ORDER],
            "request_form": {
                "emergency_types": [
                    {"id": key, "label": label} for key, label in EMERGENCY_TYPES.items()
                ],
                "severities": [
                    {"id": sev, "label": sev.capitalize()} for sev in REQUEST_SEVERITIES
                ],
                "localities": self._localities,
                "defaults": {
                    "node_id": default_node,
                    "emergency_type": "flood",
                    "severity": "high",
                },
                "source_note": (
                    "Synthetic locality junctions on the fixture grid. They are not real "
                    "Accra places and no address lookup or geocoding is performed."
                ),
            },
            "defaults": {
                "scenario": "normal",
                "method": REQUEST_DEFAULT_METHOD,
                "view": "portal",
            },
            "config": _model_config_dict(self.configs),
        }

    # ------------------------------------------------------------------
    # Locality emergency requests
    # ------------------------------------------------------------------

    @staticmethod
    def _clean_request_text(value: Any, field: str, limit: int) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ConsoleSessionError(f"{field} must be text or null")
        clean = " ".join(value.split())
        if len(clean) > limit:
            raise ConsoleSessionError(f"{field} must be at most {limit} characters")
        return clean or None

    def create_request(self, payload: Mapping[str, Any]) -> tuple[EmergencyRequest, ConsoleSession]:
        """Validate a synthetic locality request and create its dispatch session.

        Nothing leaves the process: the request is placed on a fixture graph
        node and routed with the normal FloodRoute agent and trip engine.
        """
        if not isinstance(payload, Mapping):
            raise ConsoleSessionError("request body must be a JSON object")
        node_id = payload.get("node_id")
        if not isinstance(node_id, str) or node_id not in self._fixture_graph.nodes:
            raise ConsoleSessionError("node_id must name a junction on the synthetic fixture map")
        emergency_type = payload.get("emergency_type", "flood")
        if not isinstance(emergency_type, str) or emergency_type not in EMERGENCY_TYPES:
            raise ConsoleSessionError(
                f"emergency_type must be one of {', '.join(EMERGENCY_TYPES)}"
            )
        severity = payload.get("severity", "high")
        if not isinstance(severity, str) or severity not in REQUEST_SEVERITIES:
            raise ConsoleSessionError(
                f"severity must be one of {', '.join(REQUEST_SEVERITIES)}"
            )
        method = payload.get("method", REQUEST_DEFAULT_METHOD)
        if not isinstance(method, str) or method not in METHODS:
            raise ConsoleSessionError(f"method must be one of {', '.join(METHODS)}")

        people_raw = payload.get("people_affected")
        people_affected: int | None = None
        if people_raw is not None and people_raw != "":
            if isinstance(people_raw, bool) or not isinstance(people_raw, (int, str)):
                raise ConsoleSessionError("people_affected must be a whole number or null")
            try:
                people_affected = int(people_raw)
            except ValueError as exc:
                raise ConsoleSessionError("people_affected must be a whole number or null") from exc
            if not (1 <= people_affected <= 1000):
                raise ConsoleSessionError("people_affected must be between 1 and 1000")

        requester = self._clean_request_text(
            payload.get("requester_name"), "requester_name", REQUEST_TEXT_LIMITS["requester_name"]
        ) or "Anonymous resident"
        contact = self._clean_request_text(
            payload.get("contact"), "contact", REQUEST_TEXT_LIMITS["contact"]
        )
        description = self._clean_request_text(
            payload.get("description"), "description", REQUEST_TEXT_LIMITS["description"]
        )

        with self._lock:
            self._request_counter += 1
            request_id = f"REQ-{self._request_counter:04d}"
            request = EmergencyRequest(
                request_id=request_id,
                created_at_utc=_utc_now(),
                requester_name=requester,
                contact=contact,
                node_id=node_id,
                locality_label=_locality_label(node_id),
                emergency_type=emergency_type,
                emergency_label=EMERGENCY_TYPES[emergency_type],
                severity=severity,
                description=description,
                people_affected=people_affected,
                method=method,
                session_id=uuid.uuid4().hex,
            )
        session = self._open_request_session(request, method)
        evicted: list[ConsoleSession] = []
        with self._lock:
            self._requests[request.request_id] = request
            if len(self._sessions) > self.max_sessions:
                _old_id, old = self._sessions.popitem(last=False)
                if old.session_id != session.session_id:
                    evicted.append(old)
        for old in evicted:
            old.close()
        return request, session

    def _open_request_session(self, request: EmergencyRequest, method: str) -> ConsoleSession:
        request.method = method
        bundle = build_request_scenario(
            request,
            self.configs,
            fixture_graph=self._fixture_graph,
            fixture_units=self._fixture_units,
            susceptibility=self._susceptibility,
        )
        session = ConsoleSession(bundle, self.configs, method=method, session_id=request.session_id)
        with self._lock:
            self._sessions[request.session_id] = session
            if len(self._sessions) > self.max_sessions:
                _old_id, old = self._sessions.popitem(last=False)
                if old.session_id != session.session_id:
                    old.close()
        return session

    def get_request(self, request_id: str) -> EmergencyRequest:
        with self._lock:
            request = self._requests.get(request_id)
        if request is None:
            raise KeyError(f"unknown request id: {request_id!r}")
        return request

    def list_requests(self) -> dict[str, Any]:
        """Return locality requests, newest first, with queue tracking state."""
        with self._lock:
            requests = list(reversed(self._requests.values()))
            sessions = dict(self._sessions)
        items: list[dict[str, Any]] = []
        for request in requests:
            data = request.to_dict()
            session = sessions.get(request.session_id or "")
            if session is None:
                data["method"] = request.method
                data["tracking"] = {
                    "status": "expired",
                    "status_label": "Session no longer in memory",
                    "status_tone": "muted",
                    "phase": None,
                    "method": request.method,
                    "unit_id": None,
                    "route_node_path": [],
                    "travel_time_s": None,
                    "decision_status": None,
                }
            else:
                snapshot = session.snapshot()
                data["method"] = snapshot["method"]
                data["tracking"] = _request_tracking(snapshot)
            items.append(data)
        return {"requests": items, "count": len(items)}

    def session_for_request(self, request_id: str, method: str) -> ConsoleSession:
        """Return the request's current session or restart it under ``method``."""
        if not isinstance(method, str) or method not in METHODS:
            raise ConsoleSessionError(f"method must be one of {', '.join(METHODS)}")
        with self._lock:
            request = self._requests.get(request_id)
        if request is None:
            raise KeyError(f"unknown request id: {request_id!r}")
        old_session: ConsoleSession | None = None
        with self._lock:
            current = self._sessions.get(request.session_id or "")
            if current is not None and request.method == method:
                return current
            old_session = self._sessions.pop(request.session_id or "", None)
            request.session_id = uuid.uuid4().hex
        if old_session is not None:
            old_session.close()
        session = self._open_request_session(request, method)
        with self._lock:
            current = self._sessions.get(request.session_id or "")
        if current is None:  # pragma: no cover - defensive
            raise ConsoleSessionError("could not register the request session")
        return current

    def create_session(self, scenario: str = "normal", method: str = "P2") -> ConsoleSession:
        """Create and store a new session on the synthetic fixtures only."""
        if not isinstance(scenario, str) or scenario not in SCENARIO_ORDER:
            raise ConsoleSessionError(
                f"unknown scenario {scenario!r}; expected one of {', '.join(SCENARIO_ORDER)}"
            )
        if not isinstance(method, str) or method not in METHODS:
            raise ConsoleSessionError(
                f"unknown method {method!r}; expected one of {', '.join(METHODS)}"
            )
        bundle = build_scenario(
            scenario,
            self.configs,
            fixture_graph=self._fixture_graph,
            fixture_units=self._fixture_units,
            susceptibility=self._susceptibility,
        )
        session = ConsoleSession(bundle, self.configs, method=method)
        evicted: list[ConsoleSession] = []
        with self._lock:
            if len(self._sessions) >= self.max_sessions:
                _old_id, old = self._sessions.popitem(last=False)
                evicted.append(old)
            self._sessions[session.session_id] = session
        for old in evicted:
            old.close()
        return session

    def get_session(self, session_id: str) -> ConsoleSession:
        with self._lock:
            session = self._sessions.get(session_id)
        if session is None:
            raise KeyError(f"unknown session id: {session_id!r}")
        return session

    def close_session(self, session_id: str) -> bool:
        with self._lock:
            session = self._sessions.pop(session_id, None)
        if session is None:
            return False
        session.close()
        return True

    def close_all(self) -> None:
        with self._lock:
            sessions = list(self._sessions.values())
            self._sessions.clear()
        for session in sessions:
            session.close()


_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; connect-src 'self'; font-src 'self'; object-src 'none'; "
        "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    ),
}


class ConsoleRequestHandler(BaseHTTPRequestHandler):
    """Serve the offline console shell and its JSON API on loopback."""

    server_version = "FloodRouteConsole/0.1"
    protocol_version = "HTTP/1.1"

    @property
    def store(self) -> ConsoleStore:
        return self.server.store  # type: ignore[attr-defined]

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        """Keep the console quiet; errors are still returned as JSON responses."""

    # ------------------------------------------------------------------
    # Response helpers
    # ------------------------------------------------------------------

    def _send_common_headers(self) -> None:
        for name, value in _SECURITY_HEADERS.items():
            self.send_header(name, value)

    def _send_bytes(self, status: int, body: bytes, content_type: str, *, cache: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self._send_common_headers()
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):  # browser cancelled request
            pass

    def _send_json(self, status: int, payload: Mapping[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, body, "application/json; charset=utf-8", cache="no-store")

    def _send_error_json(self, status: int, message: str, **extra: Any) -> None:
        self._send_json(status, {"error": message, **extra})

    def _serve_asset(self, filename: str) -> None:
        # Only a fixed name list is exposed; no user-controlled path reaches disk.
        allowed = {"index.html", "styles.css", "app.js", "favicon.svg"}
        if filename not in allowed:
            self._send_error_json(404, "asset not found")
            return
        path = WEB_DIR / filename
        try:
            body = path.read_bytes()
        except FileNotFoundError:
            self._send_error_json(404, "asset not found")
            return
        content_type = _MIME_TYPES.get(path.suffix, "application/octet-stream")
        cache = "no-cache" if filename == "index.html" else "no-store"
        self._send_bytes(200, body, content_type, cache=cache)

    def _read_json_body(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length")
        try:
            length = int(raw_length) if raw_length is not None else 0
        except ValueError as exc:
            raise ValueError("invalid Content-Length") from exc
        if length < 0 or length > 16_384:
            raise ValueError("request body must be at most 16384 bytes")
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("request body must be valid UTF-8 JSON") from exc
        if not isinstance(data, dict):
            raise ValueError("request body must be a JSON object")
        return data

    # ------------------------------------------------------------------
    # Routes
    # ------------------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler convention
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._serve_asset("index.html")
            return
        if path == "/favicon.svg":
            self._serve_asset("favicon.svg")
            return
        if path == "/assets/styles.css":
            self._serve_asset("styles.css")
            return
        if path == "/assets/app.js":
            self._serve_asset("app.js")
            return
        if path == "/api/meta":
            self._send_json(200, self.store.meta())
            return
        if path == "/api/requests":
            self._send_json(200, self.store.list_requests())
            return
        match = re.fullmatch(r"/api/sessions/([a-f0-9]{32})", path)
        if match:
            try:
                session = self.store.get_session(match.group(1))
            except KeyError as exc:
                self._send_error_json(404, str(exc))
                return
            self._send_json(200, session.snapshot())
            return
        self._send_error_json(404, "not found")

    def do_POST(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler convention
        path = urlparse(self.path).path
        if path == "/api/requests":
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc))
                return
            try:
                request, session = self.store.create_request(body)
            except (ConsoleSessionError, HumanDecisionError, ValueError) as exc:
                self._send_error_json(400, str(exc))
                return
            snapshot = session.snapshot()
            self._send_json(
                201,
                {
                    "request": request.to_dict(),
                    "tracking": _request_tracking(snapshot),
                    "session": snapshot,
                },
            )
            return
        if path == "/api/sessions":
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc))
                return
            method = body.get("method", "P2")
            request_id = body.get("request_id")
            try:
                if request_id is not None:
                    if not isinstance(request_id, str):
                        raise ConsoleSessionError("request_id must be text or null")
                    session = self.store.session_for_request(request_id, method)
                else:
                    scenario = body.get("scenario", "normal")
                    session = self.store.create_session(scenario=scenario, method=method)
            except KeyError as exc:
                self._send_error_json(404, str(exc))
                return
            except (ConsoleSessionError, HumanDecisionError, ValueError) as exc:
                self._send_error_json(400, str(exc))
                return
            self._send_json(201, session.snapshot())
            return

        match = re.fullmatch(r"/api/sessions/([a-f0-9]{32})/decision", path)
        if match:
            try:
                session = self.store.get_session(match.group(1))
            except KeyError as exc:
                self._send_error_json(404, str(exc))
                return
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_error_json(400, str(exc))
                return
            try:
                snapshot = session.submit_decision(
                    body.get("action", ""),
                    reason=body.get("reason"),
                    override_unit_id=body.get("override_unit_id"),
                )
            except (ConsoleSessionError, HumanDecisionError) as exc:
                self._send_error_json(409, str(exc), session=session.snapshot())
                return
            except ValueError as exc:
                self._send_error_json(400, str(exc), session=session.snapshot())
                return
            self._send_json(200, snapshot)
            return

        match = re.fullmatch(r"/api/sessions/([a-f0-9]{32})/close", path)
        if match:
            closed = self.store.close_session(match.group(1))
            if not closed:
                self._send_error_json(404, "unknown session id")
                return
            self._send_json(200, {"closed": True})
            return

        self._send_error_json(404, "not found")


class ConsoleHTTPServer(ThreadingHTTPServer):
    """Loopback-only threaded HTTP server that owns a :class:`ConsoleStore`."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], store: ConsoleStore) -> None:
        self.store = store
        super().__init__(address, ConsoleRequestHandler)

    def server_close(self) -> None:
        try:
            super().server_close()
        finally:
            self.store.close_all()


def create_server(
    *,
    port: int = 0,
    host: str = LOOPBACK_HOST,
    configs: ConfigBundle | None = None,
) -> ConsoleHTTPServer:
    """Create a loopback-only console server (port 0 chooses a free port)."""
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("the console server binds to loopback addresses only")
    if isinstance(port, bool) or not isinstance(port, int) or not (0 <= port <= 65535):
        raise ValueError("port must be an integer in 0..65535")
    store = ConsoleStore(configs=configs)
    return ConsoleHTTPServer((host, port), store)


def serve(
    *,
    port: int = DEFAULT_PORT,
    open_browser: bool = True,
    configs: ConfigBundle | None = None,
) -> None:
    """Run the local console until interrupted (blocking)."""
    server = create_server(port=port, configs=configs)
    actual_port = server.server_address[1]
    url = f"http://{LOOPBACK_HOST}:{actual_port}/"
    print("FloodRoute request portal and dispatch console - SIMULATION ONLY - NOT FOR REAL DISPATCH")
    print("Synthetic fixture data only; no OSM/Accra data, no real alerts, no network feeds.")
    print(f"Local URL: {url}")
    print("Press Ctrl+C to stop.")
    if open_browser:
        timer = threading.Timer(0.35, lambda: webbrowser.open(url))
        timer.daemon = True
        timer.start()
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\nStopping console.")
    finally:
        server.server_close()


def _main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m floodroute.webapp",
        description=(
            "Run the offline FloodRoute request portal and dispatch console "
            "(simulation only)."
        ),
    )
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="loopback port (default: 8765)")
    parser.add_argument("--no-open", action="store_true", help="do not open the default browser")
    parser.add_argument(
        "--config-dir",
        default=None,
        help="directory containing speeds.json, model.json and generator.json",
    )
    args = parser.parse_args(argv)
    configs = load_configs(args.config_dir) if args.config_dir else load_configs()
    try:
        serve(port=args.port, open_browser=not args.no_open, configs=configs)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
