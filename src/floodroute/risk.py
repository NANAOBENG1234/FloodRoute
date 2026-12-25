"""Report-based flood-risk estimation for the agent.

The estimator consumes only agent-visible closure reports.  It never reads the
generator's hidden ground truth.  Risk is a *bounded cost penalty* in [0, 1],
not a calibrated flood probability.

Model (documented in docs/DATASHEET_DRAFT.md):

* Reports with ``report_time_s > decision_time_s`` are ignored (temporal
  leakage guard).
* Reports older than ``report_stale_after_s`` are stale and ignored.
* Opposing ``closed`` / ``reopened`` reports on the same segment within
  ``conflict_window_s`` of each other are an unresolved conflict; the segment is
  marked impassable and the agent must abstain.
* A fresh closure report (latest closure age <= ``hard_closure_max_age_s``)
  makes the segment impassable ("reported closed -> infinite cost").
* Otherwise risk is a recency-weighted noisy-OR:
  ``r(e,t) = 1 - prod_i (1 - w_i)`` with
  ``w_i = reliability_i * exp(-(t - report_time_i) / tau)``, clipped to [0, 1].
  For a segment whose latest report is a reopening, earlier closure evidence is
  discounted by ``(1 - reliability_of_reopening)``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping, Sequence

from floodroute.config import ModelConfig
from floodroute.reports import ClosureReport, filter_reports


def _segment_key(edge_id: str) -> str:
    """Canonical undirected segment key for reports/risk lookups."""
    parts = edge_id.split("--")
    if len(parts) == 2 and all(part.strip() for part in parts):
        return "--".join(sorted(parts))
    return edge_id


@dataclass(frozen=True)
class Conflict:
    segment_id: str
    closed_report_ids: tuple[str, ...]
    reopened_report_ids: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "segment_id": self.segment_id,
            "closed_report_ids": list(self.closed_report_ids),
            "reopened_report_ids": list(self.reopened_report_ids),
        }


@dataclass(frozen=True)
class EdgeRisk:
    segment_id: str
    risk: float
    impassable: bool
    status: str
    report_ids: tuple[str, ...]
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "segment_id": self.segment_id,
            "risk": self.risk,
            "impassable": self.impassable,
            "status": self.status,
            "report_ids": list(self.report_ids),
            "rationale": self.rationale,
        }


@dataclass(frozen=True)
class RiskAssessment:
    decision_time_s: float
    edges: Mapping[str, EdgeRisk]
    conflicts: tuple[Conflict, ...]
    stale_report_ids: tuple[str, ...]
    ignored_future_report_ids: tuple[str, ...]
    considered_report_ids: tuple[str, ...]
    tau_s: float

    def risk_for(self, segment_id: str) -> float:
        edge = self.edges.get(_segment_key(segment_id))
        return 0.0 if edge is None else edge.risk

    def is_impassable(self, segment_id: str) -> bool:
        edge = self.edges.get(_segment_key(segment_id))
        return bool(edge is not None and edge.impassable)

    def edge_risk(self, segment_id: str) -> EdgeRisk | None:
        return self.edges.get(_segment_key(segment_id))

    @property
    def has_conflicts(self) -> bool:
        return bool(self.conflicts)

    def to_dict(self) -> dict[str, Any]:
        return {
            "decision_time_s": self.decision_time_s,
            "tau_s": self.tau_s,
            "edges": {key: value.to_dict() for key, value in self.edges.items()},
            "conflicts": [conflict.to_dict() for conflict in self.conflicts],
            "stale_report_ids": list(self.stale_report_ids),
            "ignored_future_report_ids": list(self.ignored_future_report_ids),
            "considered_report_ids": list(self.considered_report_ids),
        }


def _clip01(value: float) -> float:
    return min(1.0, max(0.0, value))


def noisy_or(weights: Sequence[float]) -> float:
    """Return ``1 - prod(1 - w_i)`` clipped to [0, 1]."""
    survival = 1.0
    for weight in weights:
        w = _clip01(float(weight))
        survival *= 1.0 - w
    return _clip01(1.0 - survival)


def recency_weight(report: ClosureReport, decision_time_s: float, tau_s: float) -> float:
    age = max(0.0, decision_time_s - report.report_time_s)
    return _clip01(report.reliability * math.exp(-age / tau_s))


def assess_risk(
    reports: Sequence[ClosureReport], decision_time_s: float, config: ModelConfig
) -> RiskAssessment:
    """Build per-segment risk from the reports available at decision time."""
    if isinstance(decision_time_s, bool) or not isinstance(decision_time_s, (int, float)):
        raise ValueError("decision_time_s must be a number")
    t = float(decision_time_s)
    if not math.isfinite(t) or t < 0.0:
        raise ValueError("decision_time_s must be finite and >= 0")

    available, future = filter_reports(reports, t)
    ignored_future_ids = tuple(sorted(report.report_id for report in future))

    by_segment: dict[str, list[ClosureReport]] = {}
    for report in available:
        # Reports denote physical road segments.  Accept either endpoint order
        # ("Y--G" or "G--Y") and group by the canonical sorted segment id.
        by_segment.setdefault(_segment_key(report.edge_id), []).append(report)

    edge_assessments: dict[str, EdgeRisk] = {}
    conflicts: list[Conflict] = []
    stale_ids: list[str] = []
    considered_ids: list[str] = []

    for segment_id in sorted(by_segment):
        segment_reports = sorted(by_segment[segment_id], key=lambda r: (r.report_time_s, r.report_id))
        fresh: list[ClosureReport] = []
        for report in segment_reports:
            age = t - report.report_time_s
            if age > config.report_stale_after_s:
                stale_ids.append(report.report_id)
            else:
                fresh.append(report)
        if not fresh:
            edge_assessments[segment_id] = EdgeRisk(
                segment_id=segment_id,
                risk=0.0,
                impassable=False,
                status="stale_only",
                report_ids=(),
                rationale="all reports for this segment are stale and were ignored",
            )
            continue

        considered_ids.extend(report.report_id for report in fresh)
        closed = [r for r in fresh if r.status == "closed"]
        reopened = [r for r in fresh if r.status == "reopened"]

        # Unresolved conflict: opposing reports close together in time.
        conflict_pairs = [
            (c, r)
            for c in closed
            for r in reopened
            if abs(c.report_time_s - r.report_time_s) <= config.conflict_window_s
        ]
        if conflict_pairs:
            closed_ids = tuple(sorted({pair[0].report_id for pair in conflict_pairs}))
            reopened_ids = tuple(sorted({pair[1].report_id for pair in conflict_pairs}))
            conflicts.append(
                Conflict(
                    segment_id=segment_id,
                    closed_report_ids=closed_ids,
                    reopened_report_ids=reopened_ids,
                )
            )
            edge_assessments[segment_id] = EdgeRisk(
                segment_id=segment_id,
                risk=1.0,
                impassable=True,
                status="conflict",
                report_ids=tuple(sorted(report.report_id for report in fresh)),
                rationale=(
                    "unresolved conflict: opposing closure and reopening reports within "
                    f"{config.conflict_window_s:g}s"
                ),
            )
            continue

        latest = max(fresh, key=lambda r: (r.report_time_s, r.report_id))
        if latest.status == "closed":
            reopen_times = [r.report_time_s for r in reopened]
            last_reopen = max(reopen_times) if reopen_times else None
            active_closed = [
                r for r in closed if last_reopen is None or r.report_time_s > last_reopen
            ]
            if not active_closed:  # defensive; latest is closed so this cannot happen
                active_closed = [latest]
            weights = [recency_weight(r, t, config.risk_tau_s) for r in active_closed]
            risk = noisy_or(weights)
            age_latest = t - latest.report_time_s
            if age_latest <= config.hard_closure_max_age_s:
                status = "reported_closed"
                impassable = True
                rationale = (
                    f"reported closed by {latest.report_id} at t={latest.report_time_s:g}s "
                    f"(age {age_latest:g}s <= hard window {config.hard_closure_max_age_s:g}s)"
                )
            else:
                status = "residual_risk"
                impassable = False
                rationale = (
                    f"latest closure report {latest.report_id} is older than the hard closure "
                    f"window ({age_latest:g}s > {config.hard_closure_max_age_s:g}s); "
                    "treated as elevated residual risk"
                )
            edge_assessments[segment_id] = EdgeRisk(
                segment_id=segment_id,
                risk=risk,
                impassable=impassable,
                status=status,
                report_ids=tuple(sorted(r.report_id for r in active_closed)),
                rationale=rationale,
            )
        else:  # latest.status == "reopened"
            prior_closed = [r for r in closed if r.report_time_s < latest.report_time_s]
            discount = 1.0 - _clip01(latest.reliability)
            weights = [
                recency_weight(r, t, config.risk_tau_s) * discount for r in prior_closed
            ]
            risk = noisy_or(weights)
            if risk <= 1e-12:
                status = "clear"
                rationale = (
                    f"reopened by {latest.report_id}; no residual closure risk remains"
                )
            else:
                status = "reopened_residual"
                rationale = (
                    f"reopened by {latest.report_id} (reliability {latest.reliability:.2f}); "
                    "earlier closure evidence leaves discounted residual risk"
                )
            contributing = tuple(sorted(r.report_id for r in prior_closed)) + (latest.report_id,)
            edge_assessments[segment_id] = EdgeRisk(
                segment_id=segment_id,
                risk=risk,
                impassable=False,
                status=status,
                report_ids=contributing,
                rationale=rationale,
            )

    conflicts.sort(key=lambda c: c.segment_id)
    return RiskAssessment(
        decision_time_s=t,
        edges=MappingProxyType(edge_assessments),
        conflicts=tuple(conflicts),
        stale_report_ids=tuple(sorted(stale_ids)),
        ignored_future_report_ids=ignored_future_ids,
        considered_report_ids=tuple(sorted(considered_ids)),
        tau_s=config.risk_tau_s,
    )
