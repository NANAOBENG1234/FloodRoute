"""Simulated trip execution: recommend -> human confirm -> travel -> replan.

This module is simulation infrastructure around the agent, not agent code.  It
never receives generator ground truth.  Reports that arrive during travel are
made visible to the agent only at the next simulated node arrival, so the
agent can never act on a report "from the future".

Only P2 acts on closure reports after departure.  B0, B1 and P1 keep their
initial route for the whole trip (they perform no replanning in this
prototype).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Protocol, Sequence

from floodroute.agent import (
    AgentDecision,
    AgentInput,
    FloodRouteAgent,
    OverrideError,
    Referral,
    ReplanRequest,
    ReplanResult,
    route_remaining_segments,
)
from floodroute.config import ModelConfig
from floodroute.graph.model import Graph
from floodroute.human import HumanDecision, draft_simulated_alert, scripted_confirm
from floodroute.reports import ClosureReport, DistressReport
from floodroute.search import RouteResult
from floodroute.simulator import Traversal
from floodroute.units import Unit


class Dispatcher(Protocol):
    """A (simulated) human dispatcher decision policy."""

    def decide_initial(self, decision: AgentDecision) -> HumanDecision: ...

    def decide_replan(self, decision: AgentDecision, replan_number: int) -> HumanDecision: ...


class ConfirmingDispatcher:
    """Scripted simulated dispatcher that confirms every recommendation.

    Used by automated evaluation and demo runs.  It is explicitly a simulation,
    never a real dispatch officer or notification channel.
    """

    label = "scripted simulated dispatcher"

    def decide_initial(self, decision: AgentDecision) -> HumanDecision:
        return scripted_confirm()

    def decide_replan(self, decision: AgentDecision, replan_number: int) -> HumanDecision:
        return scripted_confirm()


@dataclass(frozen=True)
class TripEvent:
    time_s: float
    kind: str
    details: Mapping[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {"time_s": self.time_s, "kind": self.kind, "details": dict(self.details)}


@dataclass(frozen=True)
class ReplanRecord:
    replan_number: int
    triggered_at_s: float
    node: str
    trigger_report_ids: tuple[str, ...]
    old_route: RouteResult
    new_route: RouteResult | None
    action: str  # "replan_recommend" | "abstain"
    reason_code: str | None
    evidence: Mapping[str, Any]
    rationale: str | None
    risk_summary: Mapping[str, Any] | None
    human_decision: HumanDecision | None
    human_action_effective: str | None
    alert_drafted: Mapping[str, Any] | None
    executed_route_after: RouteResult | None
    replan_count_after: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "replan_number": self.replan_number,
            "triggered_at_s": self.triggered_at_s,
            "node": self.node,
            "trigger_report_ids": list(self.trigger_report_ids),
            "reason": self.rationale,
            "action": self.action,
            "reason_code": self.reason_code,
            "evidence": dict(self.evidence),
            "risk_summary": dict(self.risk_summary) if self.risk_summary is not None else None,
            "old_route": self.old_route.to_dict(),
            "new_route": self.new_route.to_dict() if self.new_route is not None else None,
            "human_decision": self.human_decision.to_dict() if self.human_decision else None,
            "human_action_effective": self.human_action_effective,
            "alert_drafted": dict(self.alert_drafted) if self.alert_drafted is not None else None,
            "executed_route_after": (
                self.executed_route_after.to_dict() if self.executed_route_after is not None else None
            ),
            "replan_count_after": self.replan_count_after,
        }


@dataclass(frozen=True)
class TripResult:
    case_id: str
    method: str
    decision_time_s: float
    initial_decision: AgentDecision
    initial_human_decision: HumanDecision | None
    initial_override_decision: AgentDecision | None
    alert: Mapping[str, Any] | None
    executed_unit_id: str | None
    executed_route: RouteResult | None
    departure_time_s: float | None
    final_time_s: float | None
    traversals: tuple[Traversal, ...]
    replans: tuple[ReplanRecord, ...]
    replan_count: int
    abstained: bool
    human_rejected: bool
    referral: Referral | None
    arrived: bool
    reports_available_at_decision: tuple[str, ...]
    reports_seen_after_decision: tuple[str, ...]
    nodes_expanded_total: int
    events: tuple[TripEvent, ...]

    @property
    def effective_recommendation_decision(self) -> AgentDecision | None:
        """The decision whose route was actually executed (override aware)."""
        if self.initial_override_decision is not None:
            return self.initial_override_decision
        if self.initial_decision.status == "recommend":
            return self.initial_decision
        return None

    def to_dict(self) -> dict[str, Any]:
        effective = self.effective_recommendation_decision
        return {
            "case_id": self.case_id,
            "method": self.method,
            "decision_time_s": self.decision_time_s,
            "initial_decision": self.initial_decision.to_dict(),
            "initial_human_decision": (
                self.initial_human_decision.to_dict() if self.initial_human_decision else None
            ),
            "initial_override_decision": (
                self.initial_override_decision.to_dict() if self.initial_override_decision else None
            ),
            "effective_decision": effective.to_dict() if effective else None,
            "alert": dict(self.alert) if self.alert is not None else None,
            "executed_unit_id": self.executed_unit_id,
            "executed_route": self.executed_route.to_dict() if self.executed_route else None,
            "departure_time_s": self.departure_time_s,
            "final_time_s": self.final_time_s,
            "traversals": [t.to_dict() for t in self.traversals],
            "replans": [r.to_dict() for r in self.replans],
            "replan_count": self.replan_count,
            "abstained": self.abstained,
            "human_rejected": self.human_rejected,
            "referral": self.referral.to_dict() if self.referral else None,
            "arrived": self.arrived,
            "reports_available_at_decision": list(self.reports_available_at_decision),
            "reports_seen_after_decision": list(self.reports_seen_after_decision),
            "nodes_expanded_total": self.nodes_expanded_total,
            "events": [e.to_dict() for e in self.events],
        }


def run_trip(
    *,
    case_id: str,
    method: str,
    graph: Graph,
    units: Sequence[Unit],
    distress_report: DistressReport | None,
    closure_reports: Sequence[ClosureReport],
    decision_time_s: float,
    config: ModelConfig,
    dispatcher: Dispatcher | None = None,
    input_error: str | None = None,
    referral_override: HumanDecision | None = None,
) -> TripResult:
    """Run one simulated response trip for one method.

    ``closure_reports`` may contain reports with timestamps later than
    ``decision_time_s`` (the full stream for the event).  The engine only passes
    reports with ``report_time_s <= decision_time_s`` into the initial agent
    input, and exposes later reports to P2 only at the first simulated node
    arrival at or after each report's timestamp.

    ``referral_override`` optionally records an explicit dispatcher override
    after the agent abstained before departure.  It must be an ``override``
    :class:`~floodroute.human.HumanDecision`; the override is re-validated by
    the agent, and without it abstention still returns immediately without
    asking the dispatcher for a decision.
    """
    if dispatcher is None:
        dispatcher = ConfirmingDispatcher()
    agent = FloodRouteAgent()
    events: list[TripEvent] = []
    t0 = float(decision_time_s)

    stream = tuple(sorted(closure_reports, key=lambda r: (r.report_time_s, r.report_id)))
    seen_ids: set[str] = {r.report_id for r in stream if r.report_time_s <= t0}
    available_initial = tuple(r for r in stream if r.report_time_s <= t0)

    inp = AgentInput(
        case_id=case_id,
        distress_report=distress_report,
        closure_reports=available_initial,
        decision_time_s=t0,
        graph=graph,
        units=tuple(units),
        config=config,
        method=method,
        input_error=input_error,
    )
    decision = agent.initial_decision(inp)
    events.append(
        TripEvent(
            time_s=t0,
            kind="observation",
            details={
                "distress_report": distress_report.to_dict() if distress_report else None,
                "reports_available": sorted(r.report_id for r in available_initial),
                "method": method,
            },
        )
    )
    events.append(
        TripEvent(
            time_s=t0,
            kind="initial_decision",
            details={
                "status": decision.status,
                "unit_id": decision.recommendation.unit_id
                if decision.recommendation
                else None,
                "referral_reason": decision.referral.reason_code if decision.referral else None,
            },
        )
    )

    if decision.status == "abstain" and referral_override is None:
        return TripResult(
            case_id=case_id,
            method=method,
            decision_time_s=t0,
            initial_decision=decision,
            initial_human_decision=None,
            initial_override_decision=None,
            alert=None,
            executed_unit_id=None,
            executed_route=None,
            departure_time_s=None,
            final_time_s=None,
            traversals=(),
            replans=(),
            replan_count=0,
            abstained=True,
            human_rejected=False,
            referral=decision.referral,
            arrived=False,
            reports_available_at_decision=tuple(
                sorted(r.report_id for r in available_initial)
            ),
            reports_seen_after_decision=(),
            nodes_expanded_total=decision.nodes_expanded_total,
            events=tuple(events),
        )

    if decision.status == "abstain":
        if referral_override is None or referral_override.action != "override":
            raise ValueError("referral_override must be an override HumanDecision")
        if distress_report is None:
            raise OverrideError("cannot override a case with a malformed distress report")
        human_decision = referral_override
    else:
        human_decision = dispatcher.decide_initial(decision)
    events.append(
        TripEvent(
            time_s=t0,
            kind="human_decision",
            details=human_decision.to_dict(),
        )
    )

    if human_decision.action == "reject":
        return TripResult(
            case_id=case_id,
            method=method,
            decision_time_s=t0,
            initial_decision=decision,
            initial_human_decision=human_decision,
            initial_override_decision=None,
            alert=None,
            executed_unit_id=None,
            executed_route=None,
            departure_time_s=None,
            final_time_s=None,
            traversals=(),
            replans=(),
            replan_count=0,
            abstained=False,
            human_rejected=True,
            referral=None,
            arrived=False,
            reports_available_at_decision=tuple(
                sorted(r.report_id for r in available_initial)
            ),
            reports_seen_after_decision=(),
            nodes_expanded_total=decision.nodes_expanded_total,
            events=tuple(events),
        )

    override_decision: AgentDecision | None = None
    if human_decision.action == "override":
        assert human_decision.override_unit_id is not None
        override_decision = agent.override_decision(
            inp, human_decision.override_unit_id, human_decision.reason
        )
        active_decision = override_decision
    else:
        active_decision = decision

    assert active_decision.recommendation is not None
    recommendation = active_decision.recommendation
    unit = next(u for u in units if u.unit_id == recommendation.unit_id)
    route = recommendation.route
    assert route.found
    alert = draft_simulated_alert(
        unit.unit_id,
        route.node_path,
        human_decision,
        incident_id=case_id,
        dispatch_officer_label=getattr(dispatcher, "label", "simulated dispatcher"),
    )
    events.append(
        TripEvent(
            time_s=t0,
            kind="alert_drafted",
            details={
                "simulated": True,
                "unit_id": unit.unit_id,
                "route_node_path": list(route.node_path),
            },
        )
    )
    # The initial human decision may have been an override; in that case the
    # alert is drafted only after the override was selected.
    assert distress_report is not None
    goal_node = active_decision.incident_node
    assert goal_node is not None

    traversals: list[Traversal] = []
    replans: list[ReplanRecord] = []
    replan_count = 0
    nodes_expanded_total = decision.nodes_expanded_total
    if override_decision is not None:
        nodes_expanded_total += override_decision.nodes_expanded_total
    reports_seen_after: list[str] = []
    current_node = unit.node_id
    now = t0
    abstained = False
    human_rejected = False
    arrived = False
    final_time: float | None = None
    referral: Referral | None = None
    departure_time = t0
    initial_alert: Mapping[str, Any] | None = alert

    while True:
        if current_node == goal_node:
            arrived = True
            final_time = now
            events.append(
                TripEvent(
                    time_s=now,
                    kind="arrived",
                    details={"node": current_node, "unit_id": unit.unit_id},
                )
            )
            break

        node_path = route.node_path
        index = node_path.index(current_node)
        edge = graph.edge(route.edge_path[index])
        enter = now
        exit_time = enter + edge.travel_time_s
        traversals.append(
            Traversal(
                edge_id=edge.id,
                segment_id=edge.segment_id,
                from_node=edge.u,
                to_node=edge.v,
                enter_time_s=enter,
                exit_time_s=exit_time,
            )
        )
        now = exit_time
        current_node = edge.v
        events.append(
            TripEvent(
                time_s=now,
                kind="node_arrived",
                details={"node": current_node, "edge_id": edge.id, "segment_id": edge.segment_id},
            )
        )
        if current_node == goal_node:
            arrived = True
            final_time = now
            events.append(
                TripEvent(
                    time_s=now,
                    kind="arrived",
                    details={"node": current_node, "unit_id": unit.unit_id},
                )
            )
            break

        if method != "P2":
            continue

        new_reports = [
            report
            for report in stream
            if report.report_id not in seen_ids and report.report_time_s <= now
        ]
        if not new_reports:
            continue
        seen_ids.update(report.report_id for report in new_reports)
        reports_seen_after.extend(report.report_id for report in new_reports)
        events.append(
            TripEvent(
                time_s=now,
                kind="reports_observed",
                details={"report_ids": sorted(r.report_id for r in new_reports)},
            )
        )
        available_now = tuple(r for r in stream if r.report_time_s <= now)
        request = ReplanRequest(
            case_id=case_id,
            method=method,
            graph=graph,
            current_unit=unit,
            current_node=current_node,
            goal_node=goal_node,
            current_route=route,
            reports=available_now,
            trigger_reports=tuple(new_reports),
            decision_time_s=now,
            replan_count=replan_count,
            config=config,
        )
        result: ReplanResult = agent.replan(request)
        if not result.triggered or result.decision is None:
            continue

        replan_count = result.replan_count
        nodes_expanded_total += result.decision.nodes_expanded_total
        rep_decision = result.decision
        rep_rec = rep_decision.recommendation
        rep_ref = rep_decision.referral

        events.append(
            TripEvent(
                time_s=now,
                kind="replan_decision",
                details={
                    "replan_number": replan_count,
                    "action": result.action,
                    "trigger_report_ids": list(result.trigger_report_ids),
                    "new_node_path": list(rep_rec.route.node_path) if rep_rec else None,
                    "referral_reason": rep_ref.reason_code if rep_ref else None,
                },
            )
        )

        if result.action == "abstain":
            refer = rep_ref
            replans.append(
                ReplanRecord(
                    replan_number=replan_count,
                    triggered_at_s=now,
                    node=current_node,
                    trigger_report_ids=result.trigger_report_ids,
                    old_route=result.old_route or route,
                    new_route=None,
                    action="abstain",
                    reason_code=refer.reason_code if refer else None,
                    evidence=dict(refer.evidence) if refer else {},
                    rationale=refer.message if refer else None,
                    risk_summary=None,
                    human_decision=None,
                    human_action_effective=None,
                    alert_drafted=None,
                    executed_route_after=None,
                    replan_count_after=replan_count,
                )
            )
            abstained = True
            referral = refer
            final_time = now
            events.append(
                TripEvent(
                    time_s=now,
                    kind="trip_abstained",
                    details={
                        "node": current_node,
                        "reason_code": refer.reason_code if refer else None,
                    },
                )
            )
            break

        assert rep_rec is not None
        human_rep = dispatcher.decide_replan(rep_decision, replan_count)
        events.append(
            TripEvent(
                time_s=now,
                kind="replan_human_decision",
                details={"replan_number": replan_count, **human_rep.to_dict()},
            )
        )
        if human_rep.action == "confirm":
            pending_rep_alert = draft_simulated_alert(
                rep_rec.unit_id,
                rep_rec.route.node_path,
                human_rep,
                incident_id=case_id,
                dispatch_officer_label=getattr(dispatcher, "label", "simulated dispatcher"),
            )
            old_route = route
            route = rep_rec.route
            replans.append(
                ReplanRecord(
                    replan_number=replan_count,
                    triggered_at_s=now,
                    node=current_node,
                    trigger_report_ids=result.trigger_report_ids,
                    old_route=old_route,
                    new_route=route,
                    action="replan_recommend",
                    reason_code=None,
                    evidence={"trigger_report_ids": list(result.trigger_report_ids)},
                    rationale=rep_rec.rationale,
                    risk_summary=rep_rec.risk_summary,
                    human_decision=human_rep,
                    human_action_effective="confirmed",
                    alert_drafted=pending_rep_alert,
                    executed_route_after=route,
                    replan_count_after=replan_count,
                )
            )
            events.append(
                TripEvent(
                    time_s=now,
                    kind="replan_confirmed",
                    details={
                        "replan_number": replan_count,
                        "new_node_path": list(route.node_path),
                        "alert_simulated": True,
                    },
                )
            )
            continue

        # The dispatcher rejected (or chose to handle) the revised route.
        replans.append(
            ReplanRecord(
                replan_number=replan_count,
                triggered_at_s=now,
                node=current_node,
                trigger_report_ids=result.trigger_report_ids,
                old_route=route,
                new_route=rep_rec.route,
                action="replan_recommend",
                reason_code="dispatcher_rejected_replan",
                evidence={"trigger_report_ids": list(result.trigger_report_ids)},
                rationale=rep_rec.rationale,
                risk_summary=rep_rec.risk_summary,
                human_decision=human_rep,
                human_action_effective="rejected",
                alert_drafted=None,
                executed_route_after=None,
                replan_count_after=replan_count,
            )
        )
        human_rejected = True
        final_time = now
        events.append(
            TripEvent(
                time_s=now,
                kind="replan_rejected",
                details={"replan_number": replan_count, "node": current_node},
            )
        )
        break

    return TripResult(
        case_id=case_id,
        method=method,
        decision_time_s=t0,
        initial_decision=decision,
        initial_human_decision=human_decision,
        initial_override_decision=override_decision,
        alert=initial_alert,
        executed_unit_id=unit.unit_id,
        executed_route=route,
        departure_time_s=departure_time,
        final_time_s=final_time,
        traversals=tuple(traversals),
        replans=tuple(replans),
        replan_count=replan_count,
        abstained=abstained,
        human_rejected=human_rejected,
        referral=referral if referral is not None else (None if decision.status == "recommend" else decision.referral),
        arrived=arrived,
        reports_available_at_decision=tuple(sorted(r.report_id for r in available_initial)),
        reports_seen_after_decision=tuple(sorted(reports_seen_after)),
        nodes_expanded_total=nodes_expanded_total,
        events=tuple(events),
    )
