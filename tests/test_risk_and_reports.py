"""Report parsing and risk-estimator tests."""

from __future__ import annotations

import math

import pytest

from floodroute.reports import (
    ClosureReport,
    DistressReport,
    DistressValidationError,
    ReportValidationError,
    filter_reports,
    parse_distress_report,
    parse_report,
    parse_reports,
)
from floodroute.risk import assess_risk, noisy_or, recency_weight


def _report(edge_id="A--B", status="closed", t=1000.0, reliability=0.8, report_id="R1"):
    return ClosureReport(
        report_id=report_id,
        edge_id=edge_id,
        status=status,
        report_time_s=t,
        reliability=reliability,
        channel="simulated_field_report",
    )


# ---------------------------------------------------------------------------
# Parsing / fail-closed input validation
# ---------------------------------------------------------------------------


def test_parse_report_accepts_valid_and_rejects_unknown_fields():
    parsed = parse_report(
        {
            "report_id": "r1",
            "edge_id": "A--B",
            "status": "closed",
            "report_time_s": 1000,
            "reliability": 0.8,
            "channel": "simulated_field_report",
        }
    )
    assert parsed.edge_id == "A--B"
    assert parsed.report_time_s == 1000.0

    raw = {
        "report_id": "r1",
        "edge_id": "A--B",
        "status": "closed",
        "report_time_s": 1000,
        "reliability": 0.8,
        "channel": "simulated_field_report",
        "true_closed": True,
    }
    with pytest.raises(ReportValidationError, match="unknown field"):
        parse_report(raw)


@pytest.mark.parametrize(
    "field,value",
    [
        ("status", "maybe"),
        ("report_time_s", -1.0),
        ("report_time_s", True),
        ("reliability", 1.2),
        ("reliability", -0.1),
        ("reliability", "high"),
        ("channel", ""),
        ("report_id", ""),
        ("edge_id", None),
    ],
)
def test_closure_report_validation_rejects_bad_values(field, value):
    raw = {
        "report_id": "r1",
        "edge_id": "A--B",
        "status": "closed",
        "report_time_s": 1000.0,
        "reliability": 0.8,
        "channel": "simulated_field_report",
    }
    raw[field] = value
    with pytest.raises(ReportValidationError):
        parse_report(raw)


def test_parse_report_rejects_missing_and_non_mapping():
    with pytest.raises(ReportValidationError, match="missing"):
        parse_report({"report_id": "r1"})
    with pytest.raises(ReportValidationError, match="object"):
        parse_report(["not", "an", "object"])  # type: ignore[arg-type]


def test_parse_distress_report_strict():
    valid = parse_distress_report(
        {
            "incident_id": "inc-1",
            "lat": 5.61,
            "lon": -0.21,
            "severity": "high",
            "reported_time_s": 1200.0,
        }
    )
    assert valid.severity == "high"
    for bad in (
        {"incident_id": "x", "lat": 5.6, "lon": -0.2, "severity": "catastrophic", "reported_time_s": 1.0},
        {"incident_id": "x", "lat": 95.0, "lon": -0.2, "severity": "high", "reported_time_s": 1.0},
        {"incident_id": "x", "lat": 5.6, "lon": -0.2, "severity": "high", "reported_time_s": -5.0},
        {
            "incident_id": "x",
            "lat": 5.6,
            "lon": -0.2,
            "severity": "high",
            "reported_time_s": 1.0,
            "is_real": True,
        },
    ):
        with pytest.raises(DistressValidationError):
            parse_distress_report(bad)


def test_parse_reports_partitions_valid_and_invalid():
    raw = [
        {
            "report_id": "ok",
            "edge_id": "A--B",
            "status": "reopened",
            "report_time_s": 10,
            "reliability": 0.5,
            "channel": "simulated_reopen_log",
        },
        {"report_id": "bad", "edge_id": "A--B", "status": "nonsense"},
        "not-a-dict",
    ]
    valid, rejected = parse_reports(raw)
    assert [r.report_id for r in valid] == ["ok"]
    assert [r.index for r in rejected] == [1, 2]


def test_filter_reports_is_inclusive_and_deterministic():
    future = _report(report_id="future", t=1000.1)
    now = _report(report_id="now", t=1000.0)
    past = _report(report_id="past", t=10.0)
    available, later = filter_reports([future, now, past], 1000.0)
    assert [r.report_id for r in available] == ["past", "now"]
    assert [r.report_id for r in later] == ["future"]
    with pytest.raises(ValueError):
        filter_reports([now], -1.0)


# ---------------------------------------------------------------------------
# Risk model
# ---------------------------------------------------------------------------


def test_noisy_or_and_recency_weight_bounds():
    assert noisy_or([]) == 0.0
    assert noisy_or([0.0, 0.0]) == 0.0
    assert noisy_or([1.0]) == 1.0
    assert math.isclose(noisy_or([0.5, 0.5]), 0.75)
    assert noisy_or([2.0, -1.0]) == 1.0
    assert math.isclose(recency_weight(_report(reliability=0.8), 1000.0, 300.0), 0.8)
    older = recency_weight(_report(t=700.0, reliability=0.8), 1000.0, 300.0)
    assert 0.0 < older < 0.8


def test_fresh_closure_is_impassable(configs):
    risk = assess_risk([_report(t=995.0, reliability=0.9)], 1000.0, configs.model)
    assert risk.is_impassable("A--B")
    edge = risk.edge_risk("A--B")
    assert edge is not None
    assert edge.status == "reported_closed"
    assert edge.impassable is True
    assert 0.0 <= edge.risk <= 1.0
    assert edge.report_ids == ("R1",)


def test_future_report_is_ignored_and_logged(configs):
    risk = assess_risk(
        [_report(report_id="future", t=1001.0, edge_id="C--D")], 1000.0, configs.model
    )
    assert risk.ignored_future_report_ids == ("future",)
    assert risk.considered_report_ids == ()
    assert not risk.is_impassable("C--D")
    assert risk.risk_for("C--D") == 0.0


def test_stale_report_is_ignored(configs):
    # age 1000 > report_stale_after_s (900)
    risk = assess_risk([_report(t=0.0, report_id="old")], 1000.0, configs.model)
    assert risk.stale_report_ids == ("old",)
    assert not risk.is_impassable("A--B")
    assert risk.risk_for("A--B") == 0.0
    edge = risk.edge_risk("A--B")
    assert edge is not None and edge.status == "stale_only"


def test_older_closure_becomes_residual_finite_risk(configs):
    # age 500: older than hard closure window (420) but newer than stale cutoff (900)
    risk = assess_risk([_report(t=500.0, reliability=0.9)], 1000.0, configs.model)
    edge = risk.edge_risk("A--B")
    assert edge is not None
    assert edge.status == "residual_risk"
    assert edge.impassable is False
    assert 0.0 < edge.risk < 1.0
    assert not risk.is_impassable("A--B")


def test_risk_decays_with_age_and_grows_with_reliability(configs):
    def risk_at(t, reliability):
        return assess_risk([_report(t=t, reliability=reliability)], 1000.0, configs.model).risk_for("A--B")

    # Keep age > hard window so all cases are finite residual risk.
    assert risk_at(400.0, 0.6) > risk_at(300.0, 0.6)
    assert risk_at(300.0, 0.6) < risk_at(300.0, 0.9)


def test_noisy_or_combines_multiple_closure_reports(configs):
    single = assess_risk([_report(report_id="r1", t=800.0, reliability=0.5)], 1000.0, configs.model)
    double = assess_risk(
        [
            _report(report_id="r1", t=800.0, reliability=0.5),
            _report(report_id="r2", t=900.0, reliability=0.5),
        ],
        1000.0,
        configs.model,
    )
    assert double.risk_for("A--B") > single.risk_for("A--B")
    assert double.edge_risk("A--B").report_ids == ("r1", "r2")


def test_reopened_report_discounts_prior_closure_risk(configs):
    # Reopened 200 s after the closure report: outside conflict_window_s (180).
    closed = _report(report_id="c1", t=700.0, reliability=0.9)
    reopened = _report(
        report_id="o1", t=900.0, status="reopened", reliability=0.8
    )
    risk = assess_risk([closed, reopened], 1000.0, configs.model)
    edge = risk.edge_risk("A--B")
    assert edge is not None
    assert edge.impassable is False
    assert edge.status == "reopened_residual"
    assert edge.risk > 0.0
    # risk is lower than ignoring the reopening report
    only_closed = assess_risk([closed], 1000.0, configs.model)
    assert edge.risk < only_closed.risk_for("A--B")


def test_reopened_report_without_prior_closure_is_clear(configs):
    risk = assess_risk(
        [_report(status="reopened", t=900.0, reliability=0.9)], 1000.0, configs.model
    )
    edge = risk.edge_risk("A--B")
    assert edge is not None
    assert edge.status == "clear"
    assert edge.risk == 0.0
    assert not edge.impassable


def test_conflicting_reports_make_segment_impassable(configs):
    closed = _report(report_id="c1", t=995.0, status="closed", reliability=0.9)
    reopened = _report(report_id="o1", t=1000.0, status="reopened", reliability=0.5)
    risk = assess_risk([closed, reopened], 1000.0, configs.model)
    assert risk.has_conflicts
    assert len(risk.conflicts) == 1
    conflict = risk.conflicts[0]
    assert conflict.segment_id == "A--B"
    assert conflict.closed_report_ids == ("c1",)
    assert conflict.reopened_report_ids == ("o1",)
    assert risk.is_impassable("A--B")
    edge = risk.edge_risk("A--B")
    assert edge is not None and edge.status == "conflict"


def test_opposing_reports_outside_conflict_window_are_resolved_by_chronology(configs):
    # 200 s apart > 180 s window: latest report (reopened) wins, no conflict.
    closed = _report(report_id="c1", t=700.0, status="closed", reliability=0.9)
    reopened = _report(report_id="o1", t=900.0, status="reopened", reliability=0.8)
    risk = assess_risk([closed, reopened], 1000.0, configs.model)
    assert not risk.has_conflicts
    assert not risk.is_impassable("A--B")


def test_risk_accepts_reversed_segment_ids(configs):
    risk = assess_risk(
        [_report(edge_id="Y--G", t=995.0, reliability=0.9)], 1000.0, configs.model
    )
    assert risk.is_impassable("G--Y")
    assert risk.is_impassable("Y--G")
    assert risk.edge_risk("G--Y") is not None
    assert risk.edge_risk("Y--G") is not None
    assert risk.edge_risk("G--Y").risk > 0.0
    assert risk.edge_risk("Y--G") == risk.edge_risk("G--Y")


def test_risk_is_deterministic_and_independent_of_input_order(configs):
    reports = [
        _report(report_id="b", edge_id="C--D", t=900.0, reliability=0.6),
        _report(report_id="a", edge_id="A--B", t=800.0, reliability=0.7),
        _report(report_id="c", edge_id="A--B", t=950.0, reliability=0.5),
    ]
    first = assess_risk(reports, 1000.0, configs.model)
    second = assess_risk(list(reversed(reports)), 1000.0, configs.model)
    assert first.to_dict() == second.to_dict()


def test_risk_rejects_invalid_decision_time(configs):
    with pytest.raises(ValueError):
        assess_risk([], -1.0, configs.model)
    with pytest.raises(ValueError):
        assess_risk([], float("nan"), configs.model)


def test_closed_report_blocks_both_directions_including_reversed_report(configs):
    # Reliability 0 still counts as a fresh reported closure under the
    # conservative hard-closure rule; risk weight itself is zero.
    risk = assess_risk([_report(edge_id="B--A", t=999.0, reliability=0.0)], 1000.0, configs.model)
    assert risk.is_impassable("A--B")
    assert risk.risk_for("A--B") == 0.0
