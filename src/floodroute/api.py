"""Minimal stdlib HTTP API for the FloodRoute synthetic vertical slice.

Simulation-only, local development server. No authentication.
"""

from __future__ import annotations

import argparse
import json
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from floodroute.agent import AgentInput, FloodRouteAgent
from floodroute.engine import run_trip
from floodroute.human import HumanDecision
from floodroute.incident import FloodIncident, ScenarioState
from floodroute.reports import ClosureReport
from floodroute.risk import assess_risk
from floodroute.search import run_search
from floodroute.vertical_slice import FixedDispatcher, default_scenario, load_assets

STATIC_DIR = Path(__file__).resolve().parent / "web"


class ScenarioService:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> dict[str, Any]:
        with self._lock:
            self.graph, self.units, self.configs, self.graph_summary = load_assets()
            self.scenario = default_scenario(self.graph, self.units, self.configs)
            self.state = ScenarioState()
            self.last_recommendation: dict[str, Any] | None = None
            self.last_incident: dict[str, Any] | None = None
            self.history: list[dict[str, Any]] = []
            return self.status()

    def status(self) -> dict[str, Any]:
        return {
            "synthetic": True,
            "scenario_name": self.scenario.name,
            "case_id": self.scenario.case_id,
            "incident": self.state.incident.to_dict() if self.state.incident else None,
            "applied_reports": [r.to_dict() for r in self.state.applied_reports],
            "history_count": len(self.history),
            "has_recommendation": self.last_recommendation is not None,
            "recommendation_method": (self.last_recommendation or {}).get("method"),
        }

    def graph_payload(self) -> dict[str, Any]:
        nodes = [{"id": n.id, "lat": n.lat, "lon": n.lon} for n in self.graph.nodes.values()]
        edges = [{"id": e.id, "segment_id": e.segment_id, "u": e.u, "v": e.v, "length_m": e.length_m, "travel_time_s": e.travel_time_s, "road_class": e.road_class} for e in self.graph.edges.values()]
        closed = {r.edge_id for r in self.state.applied_reports}
        return {"synthetic": True, "graph_id": self.graph.graph_id, "version": self.graph.version, "nodes": nodes, "edges": edges, "closed_segment_ids": sorted(closed), "summary": self.graph_summary}

    def units_payload(self) -> dict[str, Any]:
        return {"units": [{"unit_id": u.unit_id, "type": u.kind, "current_location": u.node_id, "available": u.available} for u in self.units]}

    def create_incident(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            affected = payload.get("affected_segment_ids")
            if not affected:
                seg = payload.get("segment_id")
                if seg:
                    affected = [seg]
            if not isinstance(affected, list) or not affected:
                raise ValueError("affected_segment_ids (or segment_id) is required")
            severity = str(payload.get("severity", "high"))
            description = str(payload.get("description") or f"Simulated flood incident affecting {affected}")
            incident_id = str(payload.get("incident_id") or f"INC-API-{len(self.history)+1:03d}")
            unknown = [s for s in affected if not isinstance(s, str) or s not in self.graph.segment_ids()]
            if unknown:
                raise KeyError(f"unknown segment_id(s): {unknown}")
            incident = FloodIncident(
                incident_id=incident_id,
                affected_segment_ids=tuple(str(s) for s in affected),
                severity=severity,
                description=description,
                status="reported",
                location_node=self.scenario.goal_node,
            )
            applied = self.state.apply_incident(incident, report_time_s=self.scenario.decision_time_s, reliability=1.0)
            self.last_incident = applied.to_dict()
            self.last_recommendation = None  # stale after topology/closure change
            return {"incident": applied.to_dict(), "applied_reports": [r.to_dict() for r in self.state.applied_reports]}

    def recommend(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            payload = payload or {}
            method = str(payload.get("method") or "P1")
            if method not in ("B0", "B1", "P1", "P2"):
                raise ValueError("method must be one of B0,B1,P1,P2")
            agent = FloodRouteAgent()
            decision = agent.initial_decision(AgentInput(
                case_id=self.scenario.case_id,
                distress_report=self.scenario.distress_report,
                closure_reports=self.state.applied_reports,
                decision_time_s=self.scenario.decision_time_s,
                graph=self.graph,
                units=self.units,
                config=self.configs.model,
                method=method,
            ))
            rec = decision.to_dict()
            explanation = None
            if decision.recommendation:
                explanation = decision.recommendation.rationale
            elif decision.referral:
                explanation = decision.referral.message
            self.last_recommendation = {"method": method, "decision": rec, "explanation": explanation}
            return self.last_recommendation

    def _require_recommendation(self) -> dict[str, Any]:
        if not self.last_recommendation:
            raise ValueError("no recommendation available; request /api/v1/recommendations first")
        return self.last_recommendation

    def _validate_dispatch_target(self, action: str, override_unit_id: str | None) -> None:
        rec = self._require_recommendation()
        decision = rec["decision"]
        if decision.get("status") != "recommend":
            raise ValueError("cannot dispatch when no recommendation exists")
        # determine target unit
        if action == "confirm":
            target = (decision.get("recommendation") or {}).get("unit_id")
        elif action == "override":
            target = override_unit_id
        else:
            return
        if not target:
            raise ValueError("missing target unit")
        unit = next((u for u in self.units if u.unit_id == target), None)
        if unit is None:
            raise KeyError(f"unknown unit: {target}")
        if not unit.available:
            raise ValueError(f"unit {target} is unavailable")
        # validate route reachability/closure/directionality using search on current state
        risk = assess_risk(self.state.applied_reports, decision_time_s=self.scenario.decision_time_s, config=self.configs.model)
        route = run_search("P1", self.graph, unit.node_id, self.scenario.goal_node, risk=risk, config=self.configs.model)
        if not route.found:
            raise ValueError(f"unit {target} has no valid route to destination under current closures")
        # ensure no closed segment in route (defense in depth)
        closed = {r.edge_id for r in self.state.applied_reports}
        if any(seg in closed for seg in route.segment_path):
            raise ValueError("route contains a closed segment")
        # directionality is enforced by graph/search; override cannot bypass because we recompute via graph outgoing edges

    def dispatch(self, action: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            payload = payload or {}
            reason = payload.get("reason")
            override_unit_id = payload.get("override_unit_id")
            if action not in ("confirm", "reject", "override"):
                raise ValueError("invalid action")
            if action in ("reject", "override"):
                if not isinstance(reason, str) or not reason.strip():
                    raise ValueError("reason is required for reject/override")
            if action == "override":
                if not isinstance(override_unit_id, str) or not override_unit_id.strip():
                    raise ValueError("override_unit_id is required for override")
            rec = self._require_recommendation()
            if action != "reject":
                self._validate_dispatch_target(action, override_unit_id)
            method = rec["method"]
            dispatcher = FixedDispatcher(action=action, reason=reason, override_unit_id=override_unit_id)
            trip = run_trip(
                case_id=self.scenario.case_id,
                method=method,
                graph=self.graph,
                units=self.units,
                distress_report=self.scenario.distress_report,
                closure_reports=self.state.applied_reports,
                decision_time_s=self.scenario.decision_time_s,
                config=self.configs.model,
                dispatcher=dispatcher,
            )
            record = {
                "id": f"DEC-{len(self.history)+1:03d}",
                "sequence": len(self.history)+1,
                "timestamp": self.scenario.decision_time_s,
                "case_id": self.scenario.case_id,
                "incident_id": self.state.incident.incident_id if self.state.incident else None,
                "action": action,
                "reason": reason,
                "override_unit_id": override_unit_id,
                "recommendation": rec["decision"],
                "trip_result": trip.to_dict(),
                "status": "rejected" if action == "reject" else "dispatched",
            }
            # reject must not create successful dispatch
            if action == "reject" and trip.executed_unit_id is not None:
                raise ValueError("internal error: rejected recommendation executed a dispatch")
            self.history.append(record)
            return record

    def history_payload(self) -> dict[str, Any]:
        return {"history": self.history, "count": len(self.history)}


SERVICE = ScenarioService()


def get_service() -> ScenarioService:
    return SERVICE


def reset_service() -> ScenarioService:
    global SERVICE
    SERVICE = ScenarioService()
    return SERVICE


def _json(handler: BaseHTTPRequestHandler, status: int, payload: dict[str, Any]) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def _read_json(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length) if length else b"{}"
    if not raw:
        return {}
    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise ValueError(f"invalid JSON body: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("JSON body must be an object")
    return data


class Handler(BaseHTTPRequestHandler):
    server_version = "FloodRouteAPI/0.1"

    def log_message(self, fmt: str, *args: Any) -> None:  # quieter
        return

    def _serve_static(self, path: str) -> bool:
        if path == "/":
            path = "/index.html"
        file_path = (STATIC_DIR / path.lstrip("/")).resolve()
        if STATIC_DIR.resolve() not in file_path.parents and file_path != STATIC_DIR.resolve():
            return False
        if not file_path.exists() or not file_path.is_file():
            return False
        ctype = "text/plain; charset=utf-8"
        if file_path.suffix == ".html":
            ctype = "text/html; charset=utf-8"
        elif file_path.suffix == ".css":
            ctype = "text/css; charset=utf-8"
        elif file_path.suffix == ".js":
            ctype = "application/javascript; charset=utf-8"
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        return True

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            if path == "/health":
                return _json(self, 200, {"status": "ok", "synthetic": True})
            if path == "/api/v1/scenario":
                return _json(self, 200, SERVICE.status())
            if path == "/api/v1/graph":
                return _json(self, 200, SERVICE.graph_payload())
            if path == "/api/v1/units":
                return _json(self, 200, SERVICE.units_payload())
            if path == "/api/v1/dispatch/history":
                return _json(self, 200, SERVICE.history_payload())
            if self._serve_static(path):
                return
            return _json(self, 404, {"error": "not_found"})
        except KeyError as exc:
            return _json(self, 404, {"error": str(exc)})
        except ValueError as exc:
            return _json(self, 400, {"error": str(exc)})
        except Exception:
            return _json(self, 500, {"error": "internal_error"})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            payload = _read_json(self)
            if path == "/api/v1/incidents":
                return _json(self, 201, SERVICE.create_incident(payload))
            if path == "/api/v1/scenario/reset":
                return _json(self, 200, {"reset": True, "scenario": SERVICE.reset()})
            if path == "/api/v1/recommendations":
                return _json(self, 200, SERVICE.recommend(payload))
            if path == "/api/v1/dispatch/confirm":
                return _json(self, 200, SERVICE.dispatch("confirm", payload))
            if path == "/api/v1/dispatch/reject":
                return _json(self, 200, SERVICE.dispatch("reject", payload))
            if path == "/api/v1/dispatch/override":
                return _json(self, 200, SERVICE.dispatch("override", payload))
            return _json(self, 404, {"error": "not_found"})
        except KeyError as exc:
            return _json(self, 404, {"error": str(exc)})
        except ValueError as exc:
            return _json(self, 400, {"error": str(exc)})
        except Exception:
            return _json(self, 500, {"error": "internal_error"})


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="FloodRoute synthetic API server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = create_server(args.host, args.port)
    print(f"FloodRoute API serving on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
