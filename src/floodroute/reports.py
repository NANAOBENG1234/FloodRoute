"""Agent-visible report objects and strict report parsing.

Closure reports describe a physical road *segment* (both travel directions),
identified by ``edge_id`` (for example ``"B--C"``).  Reports never carry
generator/ground-truth fields: unknown fields are rejected by the parser so a
stray ``true_closed`` or ``is_true`` key cannot cross the agent boundary.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

CLOSURE_REPORT_FIELDS = frozenset(
    {"report_id", "edge_id", "status", "report_time_s", "reliability", "channel"}
)
DISTRESS_REPORT_FIELDS = frozenset(
    {"incident_id", "lat", "lon", "severity", "reported_time_s"}
)
REPORT_STATUSES = frozenset({"closed", "reopened"})
DISTRESS_SEVERITIES = frozenset({"low", "medium", "high"})


class ReportValidationError(ValueError):
    """Raised when a raw closure report fails validation."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(reason)


class DistressValidationError(ValueError):
    """Raised when a raw distress report fails validation."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(reason)


@dataclass(frozen=True)
class DistressReport:
    incident_id: str
    lat: float
    lon: float
    severity: str
    reported_time_s: float

    def __post_init__(self) -> None:
        if not isinstance(self.incident_id, str) or not self.incident_id.strip():
            raise DistressValidationError("incident_id must be a non-empty string")
        if not _is_number(self.lat) or not (-90.0 <= float(self.lat) <= 90.0):
            raise DistressValidationError("lat must be a finite number in [-90, 90]")
        if not _is_number(self.lon) or not (-180.0 <= float(self.lon) <= 180.0):
            raise DistressValidationError("lon must be a finite number in [-180, 180]")
        if self.severity not in DISTRESS_SEVERITIES:
            raise DistressValidationError(
                f"severity must be one of {sorted(DISTRESS_SEVERITIES)}"
            )
        if not _is_number(self.reported_time_s) or float(self.reported_time_s) < 0.0:
            raise DistressValidationError("reported_time_s must be a finite number >= 0")

    def to_dict(self) -> dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "lat": self.lat,
            "lon": self.lon,
            "severity": self.severity,
            "reported_time_s": self.reported_time_s,
        }


@dataclass(frozen=True)
class ClosureReport:
    report_id: str
    edge_id: str
    status: str
    report_time_s: float
    reliability: float
    channel: str

    def __post_init__(self) -> None:
        if not isinstance(self.report_id, str) or not self.report_id.strip():
            raise ReportValidationError("report_id must be a non-empty string")
        if not isinstance(self.edge_id, str) or not self.edge_id.strip():
            raise ReportValidationError("edge_id must be a non-empty string")
        if self.status not in REPORT_STATUSES:
            raise ReportValidationError(f"status must be one of {sorted(REPORT_STATUSES)}")
        if not _is_number(self.report_time_s) or float(self.report_time_s) < 0.0:
            raise ReportValidationError("report_time_s must be a finite number >= 0")
        if not _is_number(self.reliability) or not (0.0 <= float(self.reliability) <= 1.0):
            raise ReportValidationError("reliability must be a finite number in [0, 1]")
        if not isinstance(self.channel, str) or not self.channel.strip():
            raise ReportValidationError("channel must be a non-empty string")

    def to_dict(self) -> dict[str, Any]:
        return {
            "report_id": self.report_id,
            "edge_id": self.edge_id,
            "status": self.status,
            "report_time_s": self.report_time_s,
            "reliability": self.reliability,
            "channel": self.channel,
        }


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def parse_report(raw: Mapping[str, Any]) -> ClosureReport:
    """Validate one raw closure report and return a structured report."""
    if not isinstance(raw, Mapping):
        raise ReportValidationError("report must be an object")
    keys = set(raw.keys())
    missing = CLOSURE_REPORT_FIELDS - keys
    if missing:
        raise ReportValidationError(f"missing required field(s): {', '.join(sorted(missing))}")
    unknown = keys - CLOSURE_REPORT_FIELDS
    if unknown:
        raise ReportValidationError(
            f"unknown field(s) rejected: {', '.join(sorted(str(k) for k in unknown))}"
        )
    try:
        return ClosureReport(
            report_id=raw["report_id"],  # type: ignore[arg-type]
            edge_id=raw["edge_id"],  # type: ignore[arg-type]
            status=raw["status"],  # type: ignore[arg-type]
            report_time_s=raw["report_time_s"],  # type: ignore[arg-type]
            reliability=raw["reliability"],  # type: ignore[arg-type]
            channel=raw["channel"],  # type: ignore[arg-type]
        )
    except ReportValidationError:
        raise
    except Exception as exc:  # defensive: expose a specific validation reason
        raise ReportValidationError(f"invalid report: {exc}") from exc


@dataclass(frozen=True)
class RejectedReport:
    index: int
    reason: str


def parse_reports(
    raw_reports: Iterable[Mapping[str, Any]],
) -> tuple[list[ClosureReport], list[RejectedReport]]:
    """Parse a stream of raw reports, returning valid reports and rejection reasons."""
    valid: list[ClosureReport] = []
    rejected: list[RejectedReport] = []
    for index, raw in enumerate(raw_reports):
        try:
            valid.append(parse_report(raw))
        except ReportValidationError as exc:
            rejected.append(RejectedReport(index=index, reason=exc.reason))
    return valid, rejected


def parse_distress_report(raw: Mapping[str, Any]) -> DistressReport:
    """Validate one raw distress report."""
    if not isinstance(raw, Mapping):
        raise DistressValidationError("distress report must be an object")
    keys = set(raw.keys())
    missing = DISTRESS_REPORT_FIELDS - keys
    if missing:
        raise DistressValidationError(
            f"missing required field(s): {', '.join(sorted(missing))}"
        )
    unknown = keys - DISTRESS_REPORT_FIELDS
    if unknown:
        raise DistressValidationError(
            f"unknown field(s) rejected: {', '.join(sorted(str(k) for k in unknown))}"
        )
    return DistressReport(
        incident_id=raw["incident_id"],  # type: ignore[arg-type]
        lat=raw["lat"],  # type: ignore[arg-type]
        lon=raw["lon"],  # type: ignore[arg-type]
        severity=raw["severity"],  # type: ignore[arg-type]
        reported_time_s=raw["reported_time_s"],  # type: ignore[arg-type]
    )


def filter_reports(
    reports: Sequence[ClosureReport], decision_time_s: float
) -> tuple[tuple[ClosureReport, ...], tuple[ClosureReport, ...]]:
    """Split reports into those available at ``decision_time_s`` and future ones.

    A report is available only when ``report_time_s <= decision_time_s``.
    Future reports are returned separately so callers can log/audit them
    without ever letting them influence a decision.
    """
    if not _is_number(decision_time_s) or float(decision_time_s) < 0.0:
        raise ValueError("decision_time_s must be a finite number >= 0")
    t = float(decision_time_s)
    available: list[ClosureReport] = []
    future: list[ClosureReport] = []
    for report in reports:
        if report.report_time_s <= t:
            available.append(report)
        else:
            future.append(report)
    available.sort(key=lambda r: (r.report_time_s, r.report_id))
    future.sort(key=lambda r: (r.report_time_s, r.report_id))
    return tuple(available), tuple(future)
