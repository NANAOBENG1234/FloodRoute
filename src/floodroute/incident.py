"""Deterministic flood-incident model for the synthetic vertical slice.

This is simulation-only. It creates closure reports (the existing report model)
from a named incident and can "reset" by simply discarding applied state.
The original graph fixture is never mutated.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from floodroute.reports import ClosureReport


INCIDENT_STATUSES = ("reported", "applied", "cleared")


@dataclass(frozen=True)
class FloodIncident:
    """A simulated flood incident affecting one or more road segments."""

    incident_id: str
    affected_segment_ids: tuple[str, ...]
    severity: str
    description: str
    status: str = "reported"
    location_node: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.incident_id, str) or not self.incident_id.strip():
            raise ValueError("incident_id must be a non-empty string")
        if not self.affected_segment_ids:
            raise ValueError("affected_segment_ids must not be empty")
        if len(set(self.affected_segment_ids)) != len(self.affected_segment_ids):
            raise ValueError("affected_segment_ids must be unique")
        for seg in self.affected_segment_ids:
            if not isinstance(seg, str) or not seg.strip():
                raise ValueError("affected segment ids must be non-empty strings")
        if not isinstance(self.severity, str) or not self.severity.strip():
            raise ValueError("severity must be a non-empty string")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("description must be a non-empty string")
        if self.status not in INCIDENT_STATUSES:
            raise ValueError(f"status must be one of {INCIDENT_STATUSES}")

    def with_status(self, status: str) -> "FloodIncident":
        return FloodIncident(
            incident_id=self.incident_id,
            affected_segment_ids=self.affected_segment_ids,
            severity=self.severity,
            description=self.description,
            status=status,
            location_node=self.location_node,
        )

    def to_closure_reports(
        self,
        *,
        report_time_s: float = 0.0,
        reliability: float = 1.0,
    ) -> tuple[ClosureReport, ...]:
        """Convert the incident into deterministic closure reports.

        Reports are the existing agent-facing observation format. Applying an
        incident means passing these reports to the agent/engine; resetting means
        using no reports (the immutable graph fixture is unchanged).
        """
        reports = []
        for idx, seg in enumerate(self.affected_segment_ids, start=1):
            reports.append(
                ClosureReport(
                    report_id=f"{self.incident_id}-closure-{idx}",
                    edge_id=seg,
                    status="closed",
                    report_time_s=float(report_time_s),
                    reliability=reliability,
                    channel=f"simulated_flood_incident:{self.incident_id}",
                )
            )
        return tuple(reports)

    def to_dict(self) -> dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "affected_segment_ids": list(self.affected_segment_ids),
            "severity": self.severity,
            "description": self.description,
            "status": self.status,
            "location_node": self.location_node,
        }


@dataclass
class ScenarioState:
    """Mutable scenario state for a demo; original fixture remains unchanged."""

    incident: FloodIncident | None = None
    applied_reports: tuple[ClosureReport, ...] = ()
    status: str = "clear"

    def apply_incident(
        self,
        incident: FloodIncident,
        *,
        report_time_s: float = 0.0,
        reliability: float = 1.0,
    ) -> FloodIncident:
        reports = incident.to_closure_reports(report_time_s=report_time_s, reliability=reliability)
        existing = {r.edge_id for r in self.applied_reports}
        merged = list(self.applied_reports)
        for r in reports:
            if r.edge_id not in existing:
                merged.append(r)
                existing.add(r.edge_id)
        self.applied_reports = tuple(merged)
        self.incident = incident.with_status("applied")
        self.status = "incident_applied"
        return self.incident

    def reset(self) -> None:
        if self.incident is not None:
            self.incident = self.incident.with_status("cleared")
        self.applied_reports = ()
        self.status = "clear"

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "incident": self.incident.to_dict() if self.incident else None,
            "applied_report_ids": [r.report_id for r in self.applied_reports],
            "applied_segment_ids": [r.segment_id for r in self.applied_reports],
        }
