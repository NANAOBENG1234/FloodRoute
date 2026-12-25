"""FloodRoute decision agent: intake, risk, search, selection, abstention, replanning.

The agent is a deterministic goal-based planning agent with utility-based
elements and a human supervisor.  It reads only:

* the distress report,
* closure reports available at decision time,
* the static road graph,
* simulated unit positions/availability,
* versioned agent policy configuration.

It never reads generator seeds, generator parameters, ground truth, or outcome
simulator results.  It does not draft an alert; drafting happens only after a
dispatcher decision (see :mod:`floodroute.human`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from floodroute.config import ModelConfig
from floodroute.graph.model import Graph
from floodroute.reports import ClosureReport, DistressReport
from floodroute.risk import RiskAssessment, _segment_key, assess_risk
from floodroute.search import METHODS, RouteResult, run_search
from floodroute.units import Candidate, SelectionResult, Unit, select_unit

AGENT_METHODS = METHODS


@dataclass(frozen=True)
class AgentInput:
    """The complete agent-visible observation for one decision time.

    Forbidden by contract: ground truth, generator seed, generator parameters,
    outcome simulator results.  ``tests/test_leakage.py`` asserts these fields
    are absent and that future reports have no effect.
    """

    case_id: str
    distress_report: DistressReport | None
    closure_reports: tuple[ClosureReport, ...]
    decision_time_s: float
    graph: Graph
    units: tuple[Unit, ...]
    config: ModelConfig
    method: str = "P2"
    input_error: str | None = None


@dataclass(frozen=True)
class Recommendation:
    unit_id: str
    route: RouteResult
    rationale: str
    risk_summary: Mapping[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "unit_id": self.unit_id,
            "rationale": self.rationale,
            "route": self.route.to_dict(),
            "risk_summary": dict(self.risk_summary) if self.risk_summary is not None else None,
        }
        return payload


@dataclass(frozen=True)
class Referral:
    reason_code: str
    message: str
    evidence: Mapping[str, Any]
    best_available: Mapping[str, Any] | None
    recommended_human_action: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "reason_code": self.reason_code,
            "message": self.message,
            "evidence": dict(self.evidence),
            "best_available": dict(self.best_available) if self.best_available is not None else None,
            "recommended_human_action": self.recommended_human_action,
        }


@dataclass(frozen=True)
class AgentDecision:
    case_id: str
    method: str
    decision_time_s: float
    status: str  # "recommend" | "abstain"
    recommendation: Recommendation | None
    referral: Referral | None
    candidates: tuple[Mapping[str, Any], ...]
    reports_considered: tuple[str, ...]
    incident_node: str | None
    snap_distance_m: float | None
    nodes_expanded_total: int
    risk_assessment: RiskAssessment | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "method": self.method,
            "decision_time_s": self.decision_time_s,
            "status": self.status,
            "incident_node": self.incident_node,
            "snap_distance_m": self.snap_distance_m,
            "nodes_expanded_total": self.nodes_expanded_total,
            "reports_considered": list(self.reports_considered),
            "candidates": [dict(candidate) for candidate in self.candidates],
            "recommendation": self.recommendation.to_dict() if self.recommendation else None,
            "referral": self.referral.to_dict() if self.referral else None,
        }


@dataclass(frozen=True)
class ReplanRequest:
    case_id: str
    method: str
    graph: Graph
    current_unit: Unit
    current_node: str
    goal_node: str
    current_route: RouteResult
    reports: tuple[ClosureReport, ...]
    trigger_reports: tuple[ClosureReport, ...]
    decision_time_s: float
    replan_count: int
    config: ModelConfig


@dataclass(frozen=True)
class ReplanResult:
    triggered: bool
    action: str  # "no_change" | "replan_recommend" | "abstain"
    decision: AgentDecision | None
    trigger_report_ids: tuple[str, ...]
    old_route: RouteResult | None
    replan_count: int


class OverrideError(ValueError):
    """Raised when a dispatcher override names an invalid unit or route."""


REFERRAL_TEXT: Mapping[str, tuple[str, str]] = {
    "malformed_distress_report": (
        "The distress report is malformed or missing.",
        "request a corrected distress report with incident id, location, severity and time.",
    ),
    "snap_distance_exceeded": (
        "The incident location cannot be snapped within the configured distance of the road graph.",
        "request a location clarification or dispatch manual verification of the incident location.",
    ),
    "conflicting_reports": (
        "Closure reports conflict irreconcilably at decision time.",
        "verify the conflicting closure reports with the field team before dispatch.",
    ),
    "no_available_units": (
        "No responder unit is available.",
        "escalate to the dispatcher to confirm unit availability and choose an alternative response.",
    ),
    "no_route": (
        "No finite-cost route exists from any available unit to the incident.",
        "refer to the dispatcher for manual route planning or request updated road status.",
    ),
    "cost_threshold_exceeded": (
        "The best route cost exceeds the abstention threshold.",
        "review the case manually or wait for updated road information before dispatch.",
    ),
    "replan_limit_reached": (
        "The replan limit for this trip has been reached and the current route can no longer be certified.",
        "escalate immediately to the dispatcher for manual route selection.",
    ),
    "replan_no_route": (
        "No finite-cost route exists after replanning from the unit's current position.",
        "instruct the unit to hold at a safe location and refer to the dispatcher for manual route planning.",
    ),
    "replan_cost_threshold_exceeded": (
        "The best route after replanning exceeds the abstention threshold.",
        "instruct the unit to hold and refer to the dispatcher for manual route selection.",
    ),
}


def _referral(
    reason_code: str,
    evidence: Mapping[str, Any],
    *,
    best_available: Mapping[str, Any] | None = None,
    message_override: str | None = None,
) -> Referral:
    message, action = REFERRAL_TEXT[reason_code]
    return Referral(
        reason_code=reason_code,
        message=message_override or message,
        evidence=evidence,
        best_available=best_available,
        recommended_human_action=action,
    )


def _candidate_summary(
    unit_id: str, start_node: str, route: RouteResult, *, selected: bool
) -> dict[str, Any]:
    return {
        "unit_id": unit_id,
        "start_node": start_node,
        "found": route.found,
        "cost": route.cost,
        "travel_time_s": route.travel_time_s,
        "nodes_expanded": route.nodes_expanded,
        "node_path": list(route.node_path),
        "segment_path": list(route.segment_path),
        "selected": selected,
    }


def _risk_summary(
    risk: RiskAssessment | None, route: RouteResult, config: ModelConfig
) -> dict[str, Any] | None:
    if risk is None:
        return None
    seen: set[str] = set()
    risked_segments: list[dict[str, Any]] = []
    max_risk = 0.0
    for segment_id in route.segment_path:
        value = risk.risk_for(segment_id)
        max_risk = max(max_risk, value)
        if segment_id in seen:
            continue
        seen.add(segment_id)
        edge_risk = risk.edge_risk(segment_id)
        if edge_risk is not None and (edge_risk.risk > 0.0 or edge_risk.status != "clear"):
            risked_segments.append(edge_risk.to_dict())
    penalty: float | None = None
    if route.cost is not None and route.travel_time_s is not None:
        penalty = max(0.0, route.cost - route.travel_time_s)
    return {
        "lambda": config.lam,
        "total_risk_penalty_s": penalty,
        "max_risk_on_route": max_risk,
        "segments_on_route_with_risk": risked_segments,
        "reports_considered": list(risk.considered_report_ids),
        "stale_report_ids": list(risk.stale_report_ids),
        "conflict_count": len(risk.conflicts),
        "assessment_time_s": risk.decision_time_s,
    }


def _rationale(
    unit_id: str,
    start_node: str,
    route: RouteResult,
    risk: RiskAssessment | None,
    config: ModelConfig,
    *,
    prefix: str = "Recommended",
) -> str:
    assert route.cost is not None and route.travel_time_s is not None
    path_text = " -> ".join(route.node_path)
    base = (
        f"{prefix} {unit_id} from {start_node}: route {path_text}; "
        f"travel time {route.travel_time_s:.1f}s; total method cost {route.cost:.1f}s"
    )
    if risk is None:
        return base + " (distance/travel-time only; closure reports not used by this baseline)."
    penalty = max(0.0, route.cost - route.travel_time_s)
    on_route = sorted({seg for seg in route.segment_path if risk.risk_for(seg) > 0.0})
    if on_route:
        detail = ", ".join(f"{seg}={risk.risk_for(seg):.2f}" for seg in on_route)
        return (
            f"{base}; risk penalty {penalty:.1f}s (lambda={config.lam:g}); "
            f"residual risk on route: {detail}."
        )
    return f"{base}; no reported-risk segments on the route (lambda={config.lam:g})."


class FloodRouteAgent:
    """Stateless decision policy; all state lives in the caller's case record."""

    def _validate(self, method: str, config: ModelConfig) -> None:
        if method not in AGENT_METHODS:
            raise ValueError(f"unknown method {method!r}; expected one of {AGENT_METHODS}")
        if not isinstance(config, ModelConfig):
            raise ValueError("config must be a ModelConfig")

    def initial_decision(self, inp: AgentInput) -> AgentDecision:
        self._validate(inp.method, inp.config)
        if (
            isinstance(inp.decision_time_s, bool)
            or not isinstance(inp.decision_time_s, (int, float))
            or not math.isfinite(float(inp.decision_time_s))
            or float(inp.decision_time_s) < 0.0
        ):
            raise ValueError("decision_time_s must be a finite number >= 0")
        base = dict(
            case_id=inp.case_id,
            method=inp.method,
            decision_time_s=float(inp.decision_time_s),
            candidates=(),
            reports_considered=(),
            incident_node=None,
            snap_distance_m=None,
            nodes_expanded_total=0,
        )
        if inp.distress_report is None:
            reason = inp.input_error or "missing distress report"
            referral = _referral("malformed_distress_report", {"input_error": reason})
            return AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )

        distress = inp.distress_report
        incident_node, snap_distance = inp.graph.nearest_node(distress.lat, distress.lon)
        base["incident_node"] = incident_node
        base["snap_distance_m"] = snap_distance
        if snap_distance > inp.config.snap_distance_m:
            referral = _referral(
                "snap_distance_exceeded",
                {
                    "snap_distance_m": snap_distance,
                    "threshold_m": inp.config.snap_distance_m,
                    "nearest_node": incident_node,
                    "incident_lat": distress.lat,
                    "incident_lon": distress.lon,
                },
            )
            return AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )

        risk: RiskAssessment | None = None
        reports_considered: tuple[str, ...] = ()
        if inp.method in ("P1", "P2"):
            risk = assess_risk(inp.closure_reports, float(inp.decision_time_s), inp.config)
            reports_considered = risk.considered_report_ids
            base["reports_considered"] = reports_considered
            base["risk_assessment"] = risk
            if risk.has_conflicts:
                referral = _referral(
                    "conflicting_reports",
                    {
                        "conflicts": [conflict.to_dict() for conflict in risk.conflicts],
                        "reports_considered": list(risk.considered_report_ids),
                        "stale_report_ids": list(risk.stale_report_ids),
                        "ignored_future_report_ids": list(risk.ignored_future_report_ids),
                        "incident_node": incident_node,
                    },
                )
                return AgentDecision(
                    status="abstain", recommendation=None, referral=referral, **base
                )

        selection: SelectionResult = select_unit(
            inp.graph,
            inp.units,
            incident_node,
            inp.method,
            risk=risk,
            config=inp.config,
        )
        candidates = tuple(
            [c.summary(selected=(i == 0)) for i, c in enumerate(selection.ranked)]
            + [c.summary() for c in selection.failed]
            + [
                {
                    "unit_id": unit.unit_id,
                    "start_node": unit.node_id,
                    "found": False,
                    "cost": None,
                    "travel_time_s": None,
                    "nodes_expanded": 0,
                    "node_path": [],
                    "segment_path": [],
                    "selected": False,
                    "note": "unavailable",
                }
                for unit in selection.unavailable
            ]
        )
        base["candidates"] = candidates
        base["nodes_expanded_total"] = selection.nodes_expanded_total

        selected: Candidate | None = selection.selected
        if selected is None:
            if not any(unit.available for unit in inp.units):
                referral = _referral(
                    "no_available_units",
                    {
                        "available_unit_ids": [],
                        "unavailable_unit_ids": [u.unit_id for u in selection.unavailable],
                        "goal_node": incident_node,
                    },
                )
            else:
                referral = _referral(
                    "no_route",
                    {
                        "available_units_searched": [
                            c.unit.unit_id for c in (*selection.ranked, *selection.failed)
                        ],
                        "failed": [c.summary() for c in selection.failed],
                        "goal_node": incident_node,
                    },
                )
            return AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )

        best_summary = selected.summary(selected=True)
        assert selected.route.cost is not None
        if selected.route.cost > inp.config.cost_threshold_s:
            referral = _referral(
                "cost_threshold_exceeded",
                {
                    "unit_id": selected.unit.unit_id,
                    "cost_s": selected.route.cost,
                    "threshold_s": inp.config.cost_threshold_s,
                    "travel_time_s": selected.route.travel_time_s,
                    "route": selected.route.to_dict(),
                },
                best_available=best_summary,
            )
            return AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )

        recommendation = Recommendation(
            unit_id=selected.unit.unit_id,
            route=selected.route,
            rationale=_rationale(
                selected.unit.unit_id,
                selected.unit.node_id,
                selected.route,
                risk,
                inp.config,
            ),
            risk_summary=_risk_summary(risk, selected.route, inp.config),
        )
        return AgentDecision(
            status="recommend",
            recommendation=recommendation,
            referral=None,
            **base,
        )

    def replan(self, request: ReplanRequest) -> ReplanResult:
        self._validate(request.method, request.config)
        if request.method != "P2":
            return ReplanResult(
                triggered=False,
                action="no_change",
                decision=None,
                trigger_report_ids=(),
                old_route=request.current_route,
                replan_count=request.replan_count,
            )
        node_path = request.current_route.node_path
        if request.current_node not in node_path:
            raise ValueError("current_node is not on the current route")
        index = node_path.index(request.current_node)
        remaining_segments = tuple(request.current_route.segment_path[index:])
        available_triggers = [
            report
            for report in request.trigger_reports
            if report.report_time_s <= request.decision_time_s
        ]

        def _is_relevant(report: ClosureReport) -> bool:
            report_segment = _segment_key(report.edge_id)
            if report_segment not in remaining_segments:
                return False
            if request.decision_time_s - report.report_time_s > request.config.report_stale_after_s:
                return False
            if report.status == "closed":
                return True
            # A reopening report is relevant when it conflicts with a closure
            # report on the remaining route: the agent must not silently average
            # opposing reports, so the conflict is escalated to the dispatcher.
            if report.status == "reopened":
                for other in request.reports:
                    if (
                        _segment_key(other.edge_id) == report_segment
                        and other.status == "closed"
                        and other.report_id != report.report_id
                        and other.report_time_s <= request.decision_time_s
                        and request.decision_time_s - other.report_time_s
                        <= request.config.report_stale_after_s
                        and abs(other.report_time_s - report.report_time_s)
                        <= request.config.conflict_window_s
                    ):
                        return True
            return False

        relevant = [report for report in available_triggers if _is_relevant(report)]
        if not relevant:
            return ReplanResult(
                triggered=False,
                action="no_change",
                decision=None,
                trigger_report_ids=(),
                old_route=request.current_route,
                replan_count=request.replan_count,
            )

        trigger_ids = tuple(sorted(report.report_id for report in relevant))
        new_count = request.replan_count + 1
        evidence_base: dict[str, Any] = {
            "trigger_report_ids": list(trigger_ids),
            "replan_count": new_count,
            "max_replans": request.config.max_replans,
            "current_node": request.current_node,
            "remaining_segments": list(remaining_segments),
            "goal_node": request.goal_node,
        }
        base = dict(
            case_id=request.case_id,
            method=request.method,
            decision_time_s=float(request.decision_time_s),
            candidates=(),
            reports_considered=(),
            incident_node=request.goal_node,
            snap_distance_m=None,
            nodes_expanded_total=0,
        )

        if request.replan_count >= request.config.max_replans:
            referral = _referral("replan_limit_reached", evidence_base)
            decision = AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )
            return ReplanResult(
                triggered=True,
                action="abstain",
                decision=decision,
                trigger_report_ids=trigger_ids,
                old_route=request.current_route,
                replan_count=new_count,
            )

        risk = assess_risk(request.reports, float(request.decision_time_s), request.config)
        base["reports_considered"] = risk.considered_report_ids
        base["risk_assessment"] = risk
        if risk.has_conflicts:
            evidence = dict(evidence_base)
            evidence.update(
                {
                    "conflicts": [conflict.to_dict() for conflict in risk.conflicts],
                    "reports_considered": list(risk.considered_report_ids),
                }
            )
            referral = _referral("conflicting_reports", evidence)
            decision = AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )
            return ReplanResult(
                triggered=True,
                action="abstain",
                decision=decision,
                trigger_report_ids=trigger_ids,
                old_route=request.current_route,
                replan_count=new_count,
            )

        route = run_search(
            "P2",
            request.graph,
            request.current_node,
            request.goal_node,
            risk=risk,
            config=request.config,
        )
        base["nodes_expanded_total"] = route.nodes_expanded
        candidate_summary = _candidate_summary(
            request.current_unit.unit_id, request.current_node, route, selected=route.found
        )
        base["candidates"] = (candidate_summary,)

        if not route.found:
            evidence = dict(evidence_base)
            evidence["search"] = route.to_dict()
            referral = _referral("replan_no_route", evidence)
            decision = AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )
            return ReplanResult(
                triggered=True,
                action="abstain",
                decision=decision,
                trigger_report_ids=trigger_ids,
                old_route=request.current_route,
                replan_count=new_count,
            )
        assert route.cost is not None
        if route.cost > request.config.cost_threshold_s:
            referral = _referral(
                "replan_cost_threshold_exceeded",
                {
                    **evidence_base,
                    "unit_id": request.current_unit.unit_id,
                    "cost_s": route.cost,
                    "threshold_s": request.config.cost_threshold_s,
                    "travel_time_s": route.travel_time_s,
                    "route": route.to_dict(),
                },
                best_available=candidate_summary,
            )
            decision = AgentDecision(
                status="abstain", recommendation=None, referral=referral, **base
            )
            return ReplanResult(
                triggered=True,
                action="abstain",
                decision=decision,
                trigger_report_ids=trigger_ids,
                old_route=request.current_route,
                replan_count=new_count,
            )

        recommendation = Recommendation(
            unit_id=request.current_unit.unit_id,
            route=route,
            rationale=_rationale(
                request.current_unit.unit_id,
                request.current_node,
                route,
                risk,
                request.config,
                prefix="Replanned for",
            )
            + f" Triggered by report(s): {', '.join(trigger_ids)}.",
            risk_summary=_risk_summary(risk, route, request.config),
        )
        decision = AgentDecision(
            status="recommend",
            recommendation=recommendation,
            referral=None,
            **base,
        )
        return ReplanResult(
            triggered=True,
            action="replan_recommend",
            decision=decision,
            trigger_report_ids=trigger_ids,
            old_route=request.current_route,
            replan_count=new_count,
        )

    def override_decision(
        self, inp: AgentInput, override_unit_id: str, reason: str | None = None
    ) -> AgentDecision:
        """Build a recommendation for the unit explicitly chosen by the dispatcher."""
        self._validate(inp.method, inp.config)
        if inp.distress_report is None:
            raise OverrideError("cannot override a case with a malformed distress report")
        unit = next((u for u in inp.units if u.unit_id == override_unit_id), None)
        if unit is None:
            raise OverrideError(f"unknown override unit: {override_unit_id!r}")
        if not unit.available:
            raise OverrideError(f"override unit {override_unit_id!r} is not available")
        incident_node, snap_distance = inp.graph.nearest_node(
            inp.distress_report.lat, inp.distress_report.lon
        )
        if snap_distance > inp.config.snap_distance_m:
            raise OverrideError("incident location is beyond the snap distance; cannot override")
        risk: RiskAssessment | None = None
        reports_considered: tuple[str, ...] = ()
        if inp.method in ("P1", "P2"):
            risk = assess_risk(inp.closure_reports, float(inp.decision_time_s), inp.config)
            reports_considered = risk.considered_report_ids
        route = run_search(
            inp.method,
            inp.graph,
            unit.node_id,
            incident_node,
            risk=risk,
            config=inp.config,
        )
        if not route.found:
            raise OverrideError(
                f"override unit {override_unit_id!r} has no finite-cost route to the incident"
            )
        prefix = "Dispatcher override:"
        rationale = _rationale(
            unit.unit_id, unit.node_id, route, risk, inp.config, prefix=prefix
        )
        if reason:
            rationale += f" Dispatcher reason: {reason}."
        recommendation = Recommendation(
            unit_id=unit.unit_id,
            route=route,
            rationale=rationale,
            risk_summary=_risk_summary(risk, route, inp.config),
        )
        return AgentDecision(
            case_id=inp.case_id,
            method=inp.method,
            decision_time_s=float(inp.decision_time_s),
            status="recommend",
            recommendation=recommendation,
            referral=None,
            candidates=(
                _candidate_summary(unit.unit_id, unit.node_id, route, selected=True),
            ),
            reports_considered=reports_considered,
            incident_node=incident_node,
            snap_distance_m=snap_distance,
            nodes_expanded_total=route.nodes_expanded,
            risk_assessment=risk,
        )


def route_remaining_segments(route: RouteResult, current_node: str) -> tuple[str, ...]:
    """Segments of ``route`` that the unit has not yet traversed at ``current_node``."""
    if current_node not in route.node_path:
        raise ValueError("current_node is not on the route")
    index = route.node_path.index(current_node)
    return tuple(route.segment_path[index:])
