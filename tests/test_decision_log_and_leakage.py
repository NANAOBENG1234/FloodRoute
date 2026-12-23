"""T12 decision-log schema tests and data-leakage boundary tests."""

from __future__ import annotations

import copy
import dataclasses
import json
from pathlib import Path

import pytest

from floodroute.agent import AgentInput, FloodRouteAgent
from floodroute.decision_log import (
    SCHEMA_VERSION,
    DecisionLogError,
    append_record,
    build_case_record,
    code_metadata,
    graph_metadata,
    load_decision_log,
    make_speed_metadata,
    model_config_metadata,
    read_decision_log,
    validate_record,
)
from floodroute.engine import run_trip
from floodroute.generator import (
    all_reports,
    generate_scenario,
    ground_truth_for_evaluation,
    reports_for_agent,
)
from floodroute.reports import ClosureReport, DistressReport
from floodroute.simulator import simulate_outcome
from floodroute.units import Unit

DATA_LABEL = "SYNTHETIC TEST FIXTURE - NOT OSM DATA"


def _distress(t=1000.0):
    return DistressReport(
        incident_id="inc-log", lat=5.6000, lon=-0.1960, severity="high", reported_time_s=t
    )


def _run(diamond_graph, configs, *, method="B1", units=None, reports=(), dispatcher=None):
    return run_trip(
        case_id="log-case-1",
        method=method,
        graph=diamond_graph,
        units=units if units is not None else [Unit("U1", "S")],
        distress_report=_distress(),
        closure_reports=reports,
        decision_time_s=1000.0,
        config=configs.model,
        dispatcher=dispatcher,
    )


def _outcome(trip, truth=()):
    return simulate_outcome(
        truth,
        trip.traversals,
        arrived=trip.arrived,
        departure_time_s=trip.departure_time_s if trip.departure_time_s is not None else 1000.0,
        final_time_s=trip.final_time_s,
        rejected=trip.human_rejected,
    )


def _record(diamond_graph, configs, *, method="B1", reports=(), units=None, truth=()):
    trip = _run(diamond_graph, configs, method=method, reports=reports, units=units)
    outcome = _outcome(trip, truth)
    return build_case_record(
        run_id="test-run",
        case_id="log-case-1",
        case_class="normal",
        split="fixture_smoke",
        method=method,
        scenario={
            "profile": "S1",
            "seed": 1,
            "generator_version": configs.generator.version,
            "decision_time_s": 1000.0,
            "event_window_s": 2400.0,
            "scenario_id": "test-scenario",
        },
        graph=graph_metadata(
            diamond_graph, data_label=DATA_LABEL, source="tests/conftest.py synthetic diamond"
        ),
        config={**model_config_metadata(configs.model), **make_speed_metadata(configs.speed_table)},
        trip=trip,
        outcome=outcome,
        runtime_s=0.0123,
        data_label=DATA_LABEL,
    )


# ---------------------------------------------------------------------------
# T12: schema and append-only storage
# ---------------------------------------------------------------------------


def test_t12_built_record_matches_schema(diamond_graph, configs):
    record = _record(diamond_graph, configs, method="B1")
    assert validate_record(record) == []
    assert record["schema_version"] == SCHEMA_VERSION
    assert record["record_type"] == "case_decision"
    assert record["run_id"] == "test-run"
    assert record["case_id"] == "log-case-1"
    assert record["method"] == "B1"
    # Reproducibility metadata
    assert record["scenario"]["seed"] == 1
    assert record["scenario"]["generator_version"] == configs.generator.version
    assert record["graph"]["data_label"] == DATA_LABEL
    assert record["config"]["config_version"] == configs.model.version
    assert "lambda" in record["config"]["parameters"]
    assert "package_version" in record["code"] and "commit" in record["code"]
    # Decision, human confirmation, alert, outcome, metrics, labels
    assert record["decision"]["status"] == "recommend"
    assert record["decision"]["recommendation"]["unit_id"] == "U1"
    assert record["human"]["initial"]["action"] == "confirm"
    assert record["alert"]["drafted"] is True
    assert record["alert"]["alert"]["simulated"] is True
    assert record["replans"] == []
    assert record["outcome"]["status"] == "arrived_safe"
    assert record["metrics"]["safe_arrival"] is True
    assert record["metrics"]["travel_time_min"] == pytest.approx(
        record["outcome"]["travel_time_s"] / 60.0
    )
    assert record["labels"] == {
        "simulated": True,
        "non_authoritative": True,
        "data_label": DATA_LABEL,
        "real_alert_sent": False,
    }
    # Must be strict JSON serializable.
    json.dumps(record, allow_nan=False)


def test_t12_abstention_record_shape(diamond_graph, configs):
    record = _record(
        diamond_graph,
        configs,
        method="P2",
        units=[Unit("U1", "S", available=False)],
    )
    assert validate_record(record) == []
    assert record["decision"]["status"] == "abstain"
    assert record["decision"]["recommendation"] is None
    assert record["decision"]["referral"]["reason_code"] == "no_available_units"
    assert record["human"]["initial"] is None
    assert record["alert"]["drafted"] is False
    assert record["outcome"]["status"] == "abstained"
    assert record["metrics"]["abstained"] is True


def test_t12_rejected_record_shape(diamond_graph, configs):
    from floodroute.human import HumanDecision

    class RejectDispatcher:
        label = "rejecting test dispatcher"

        def decide_initial(self, decision):
            return HumanDecision(action="reject", reason="not this unit")

        def decide_replan(self, decision, replan_number):
            return HumanDecision(action="confirm")

    trip = run_trip(
        case_id="log-case-reject",
        method="B1",
        graph=diamond_graph,
        units=[Unit("U1", "S")],
        distress_report=_distress(),
        closure_reports=[],
        decision_time_s=1000.0,
        config=configs.model,
        dispatcher=RejectDispatcher(),
    )
    outcome = _outcome(trip)
    record = build_case_record(
        run_id="test-run",
        case_id="log-case-reject",
        case_class="failure",
        split="fixture_smoke",
        method="B1",
        scenario={
            "profile": "S1",
            "seed": 2,
            "generator_version": configs.generator.version,
            "decision_time_s": 1000.0,
        },
        graph=graph_metadata(diamond_graph, data_label=DATA_LABEL, source="test"),
        config=model_config_metadata(configs.model),
        trip=trip,
        outcome=outcome,
        runtime_s=0.001,
        data_label=DATA_LABEL,
    )
    assert validate_record(record) == []
    assert record["human"]["initial"]["action"] == "reject"
    assert record["alert"]["drafted"] is False
    assert record["outcome"]["status"] == "rejected"
    assert record["decision"]["referral"] is None
    assert record["metrics"]["human_rejected"] is True


def test_t12_append_only_roundtrip_and_schema_validation(diamond_graph, configs, tmp_path):
    log_path = tmp_path / "logs" / "decision_log.jsonl"
    record_a = _record(diamond_graph, configs, method="B1")
    record_b = _record(diamond_graph, configs, method="P2")
    record_b["case_id"] = "log-case-2"
    append_record(log_path, record_a)
    append_record(log_path, record_b)
    # Append-only: two lines, each one complete JSON object, original intact.
    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    loaded = load_decision_log(log_path)
    assert [r["case_id"] for r in loaded] == ["log-case-1", "log-case-2"]
    assert loaded[0] == json.loads(json.dumps(record_a))
    # Reading is an iterator that validates every record.
    assert len(list(read_decision_log(log_path))) == 2
    # Appending does not truncate earlier records.
    record_c = copy.deepcopy(record_a)
    record_c["case_id"] = "log-case-3"
    append_record(log_path, record_c)
    assert [r["case_id"] for r in load_decision_log(log_path)] == [
        "log-case-1",
        "log-case-2",
        "log-case-3",
    ]


def test_t12_invalid_record_is_not_appended(diamond_graph, configs, tmp_path):
    log_path = tmp_path / "log.jsonl"
    record = _record(diamond_graph, configs)
    bad = copy.deepcopy(record)
    del bad["decision"]
    with pytest.raises(DecisionLogError):
        append_record(log_path, bad)
    assert not log_path.exists()

    broken = copy.deepcopy(record)
    broken["schema_version"] = "floodroute-decision-log/0.1"
    with pytest.raises(DecisionLogError):
        append_record(log_path, broken)
    assert not log_path.exists()

    nan_record = copy.deepcopy(record)
    nan_record["metrics"]["runtime_s"] = float("nan")
    with pytest.raises(DecisionLogError):
        append_record(log_path, nan_record)
    assert not log_path.exists()


def test_t12_reader_reports_malformed_jsonl(diamond_graph, configs, tmp_path):
    record = _record(diamond_graph, configs)
    path = tmp_path / "bad_json.jsonl"
    path.write_text("{not json}\n", encoding="utf-8")
    with pytest.raises(DecisionLogError, match="invalid JSON"):
        list(read_decision_log(path))

    invalid = copy.deepcopy(record)
    invalid["labels"]["simulated"] = False
    path.write_text(json.dumps(invalid) + "\n", encoding="utf-8")
    with pytest.raises(DecisionLogError, match="invalid record"):
        list(read_decision_log(path))

    path.write_text(json.dumps(record) + '\n{"broken": true}\n', encoding="utf-8")
    with pytest.raises(DecisionLogError):
        list(read_decision_log(path))


@pytest.mark.parametrize(
    "forbidden_key",
    [
        "password",
        "api_key",
        "secret",
        "email",
        "phone",
        "ground_truth",
        "true_closed",
        "true_closure",
        "closure_interval",
        "real_name",
        "name",
        "address",
        "contact",
    ],
)
def test_t12_forbidden_keys_are_rejected(diamond_graph, configs, forbidden_key):
    record = _record(diamond_graph, configs)
    record["extra"] = {forbidden_key: "should not be logged"}
    errors = validate_record(record)
    assert any("forbidden field name" in error for error in errors), errors
    with pytest.raises(DecisionLogError):
        append_record(Path("unused.jsonl"), record)


def test_t12_build_rejects_forbidden_nested_scenario_metadata(diamond_graph, configs):
    trip = _run(diamond_graph, configs, method="B1")
    outcome = _outcome(trip)
    with pytest.raises(DecisionLogError, match="forbidden"):
        build_case_record(
            run_id="r",
            case_id="c",
            case_class="normal",
            split="fixture_smoke",
            method="B1",
            scenario={
                "profile": "S1",
                "seed": 1,
                "generator_version": "x",
                "decision_time_s": 1000.0,
                "email": "person@example.com",
            },
            graph=graph_metadata(diamond_graph, data_label=DATA_LABEL, source="test"),
            config=model_config_metadata(configs.model),
            trip=trip,
            outcome=outcome,
            runtime_s=0.01,
            data_label=DATA_LABEL,
        )


def test_t12_record_contains_no_truth_or_unsafe_fields(diamond_graph, configs):
    record = _record(diamond_graph, configs)
    text = json.dumps(record)
    # Ground truth must never enter the decision log.
    for token in (
        "ground_truth",
        "has_passable_route",
        "truly_closed",
        "closure_interval",
        "true_closed",
    ):
        assert token not in text
    # No personal/secret fields anywhere in the key tree.
    def keys(value):
        if isinstance(value, dict):
            for key, item in value.items():
                yield key
                yield from keys(item)
        elif isinstance(value, list):
            for item in value:
                yield from keys(item)

    for key in keys(record):
        lowered = key.lower()
        assert "password" not in lowered
        assert "secret" not in lowered
        assert "email" not in lowered
        assert "ground_truth" not in lowered


def test_code_and_speed_metadata_helpers(configs, tmp_path):
    code = code_metadata()
    assert code["package_version"] == "0.1.0"
    assert isinstance(code["commit"], str) and code["commit"]
    assert code["worktree_dirty"] in (True, False, None)
    speed = make_speed_metadata(configs.speed_table)
    assert speed["speed_table_version"] == configs.speed_table.version
    assert speed["speeds_mps"]["primary"] == 13.9
    # Missing file for reader propagates FileNotFoundError (no silent success).
    with pytest.raises(FileNotFoundError):
        list(read_decision_log(tmp_path / "missing.jsonl"))


# ---------------------------------------------------------------------------
# Leakage boundary tests
# ---------------------------------------------------------------------------


def test_agent_input_has_only_agent_visible_fields():
    fields = {field.name for field in dataclasses.fields(AgentInput)}
    assert fields == {
        "case_id",
        "distress_report",
        "closure_reports",
        "decision_time_s",
        "graph",
        "units",
        "config",
        "method",
        "input_error",
    }
    for forbidden in (
        "ground_truth",
        "truth",
        "generator",
        "generator_output",
        "seed",
        "scenario",
        "outcome",
        "params",
    ):
        assert forbidden not in fields
    assert "ground_truth" not in ClosureReport.__dataclass_fields__
    assert "is_true" not in ClosureReport.__dataclass_fields__


def test_changing_hidden_truth_does_not_change_agent_reports_or_trip(
    fixture_graph, fixture_units, fixture_susceptibility, configs
):
    scenario = generate_scenario(
        fixture_graph,
        "S4",
        seed=3059,
        susceptibility_by_segment=fixture_susceptibility,
        config=configs.generator,
        scenario_id="leak-check",
        decision_time_s=1200.0,
    )
    from floodroute.generator import ClosureInterval

    # Replace hidden truth with "everything floods from t=0" while keeping the
    # agent-visible report stream byte-for-byte identical.
    altered_truth = tuple(
        ClosureInterval(segment_id=segment_id, start_s=0.0, end_s=None)
        for segment_id in fixture_graph.segment_ids()
    )
    altered = dataclasses.replace(scenario, _ground_truth=altered_truth)
    assert all_reports(scenario) == all_reports(altered)
    assert reports_for_agent(scenario) == reports_for_agent(altered)
    assert ground_truth_for_evaluation(scenario) != ground_truth_for_evaluation(altered)

    distress = DistressReport(
        incident_id="leak-1", lat=5.6008, lon=-0.2077, severity="medium", reported_time_s=1200.0
    )

    def run_and_score(output, truth):
        trip = run_trip(
            case_id="leak-1",
            method="P2",
            graph=fixture_graph,
            units=fixture_units,
            distress_report=distress,
            closure_reports=all_reports(output),
            decision_time_s=1200.0,
            config=configs.model,
        )
        outcome = simulate_outcome(
            truth,
            trip.traversals,
            arrived=trip.arrived,
            departure_time_s=trip.departure_time_s or 1200.0,
            final_time_s=trip.final_time_s,
            rejected=trip.human_rejected,
        )
        return trip, outcome

    trip_a, outcome_a = run_and_score(scenario, ground_truth_for_evaluation(scenario))
    trip_b, outcome_b = run_and_score(altered, ground_truth_for_evaluation(altered))
    # Agent + simulated trip are completely unaffected by hidden truth.
    assert trip_a.to_dict() == trip_b.to_dict()
    # Outcome evaluation does change, proving truth is used only by the simulator.
    assert outcome_a.status == "arrived_safe"
    assert outcome_b.status == "arrived_unsafe"
    assert outcome_b.unsafe_segments != ()


def test_baseline_decisions_do_not_change_with_reports(diamond_graph, configs):
    agent = FloodRouteAgent()
    units = (Unit("U1", "S"),)
    distress = _distress()
    reports = (
        ClosureReport("c1", "S--Y", "closed", 999.0, 0.95, "simulated_field_report"),
        ClosureReport("o1", "S--Y", "reopened", 999.5, 0.9, "simulated_reopen_log"),
    )
    for method in ("B0", "B1"):
        plain = agent.initial_decision(
            AgentInput(
                case_id="b",
                distress_report=distress,
                closure_reports=(),
                decision_time_s=1000.0,
                graph=diamond_graph,
                units=units,
                config=configs.model,
                method=method,
            )
        )
        with_reports = agent.initial_decision(
            AgentInput(
                case_id="b",
                distress_report=distress,
                closure_reports=reports,
                decision_time_s=1000.0,
                graph=diamond_graph,
                units=units,
                config=configs.model,
                method=method,
            )
        )
        assert plain.to_dict() == with_reports.to_dict()
        assert plain.status == "recommend"
        assert plain.recommendation.route.node_path == ("S", "Y", "G")


def test_agent_does_not_accept_generator_output_type(diamond_graph, configs):
    # The agent boundary requires explicit primitive/report fields; passing a
    # generator output as closure_reports fails before any decision is made.
    from floodroute.generator import GeneratorOutput

    scenario = GeneratorOutput(
        scenario_id="s",
        profile="S1",
        seed=1,
        generator_version="v",
        decision_time_s=1000.0,
        event_window_s=2400.0,
        closure_probabilities={},
        _ground_truth=(),
        _reports=(),
    )
    with pytest.raises((TypeError, AttributeError)):
        FloodRouteAgent().initial_decision(
            AgentInput(
                case_id="b",
                distress_report=_distress(),
                closure_reports=scenario,  # type: ignore[arg-type]
                decision_time_s=1000.0,
                graph=diamond_graph,
                units=(Unit("U1", "S"),),
                config=configs.model,
                method="P1",
            )
        )
    # The sanctioned accessor yields only plain report objects.
    assert reports_for_agent(scenario) == ()


def test_unknown_report_fields_cannot_smuggle_truth():
    from floodroute.reports import ReportValidationError, parse_report

    with pytest.raises(ReportValidationError):
        parse_report(
            {
                "report_id": "r1",
                "edge_id": "A--B",
                "status": "closed",
                "report_time_s": 10.0,
                "reliability": 0.9,
                "channel": "simulated_field_report",
                "ground_truth_closed": True,
            }
        )
