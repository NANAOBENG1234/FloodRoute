"""End-to-end demo, CLI, and performance-smoke tests (T14).

All graphs and scenarios here are synthetic fixtures.  These tests exercise
the visible agent loop and the command-line entry points; they do not produce
final experimental results.
"""

from __future__ import annotations

import json
import time

import pytest

from floodroute import __version__
from floodroute.cases import load_manifest
from floodroute.cli import main
from floodroute.config import load_configs
from floodroute.decision_log import load_decision_log, validate_record
from floodroute.demo import DEMO_NAMES, format_trace, run_demo
from floodroute.evaluation import evaluate_manifest
from floodroute.generator import load_susceptibility
from floodroute.graph.loader import load_graph
from floodroute.units import load_units

PERFORMANCE_BUDGET_S = 15.0


# ---------------------------------------------------------------------------
# Traced demo scenarios
# ---------------------------------------------------------------------------


def test_demo_normal_clear_route():
    demo = run_demo("normal")
    trip = demo.trip
    assert trip.initial_decision.status == "recommend"
    assert trip.referral is None
    assert trip.initial_human_decision is not None
    assert trip.initial_human_decision.action == "confirm"
    assert trip.alert is not None
    assert trip.alert["simulated"] is True
    assert "NOT FOR REAL DISPATCH" in trip.alert["banner"]
    assert trip.replan_count == 0
    assert trip.arrived is True
    assert trip.abstained is False
    assert demo.outcome.status == "arrived_safe"
    assert demo.outcome.safe_arrival is True
    assert demo.has_passable_route_at_dispatch is True


def test_demo_replan_trace_has_mid_trip_revision():
    demo = run_demo("replan", method="P2")
    trip = demo.trip
    assert trip.initial_decision.status == "recommend"
    assert trip.replan_count == 1
    assert trip.arrived is True
    assert demo.outcome.status == "arrived_safe"
    assert len(trip.replans) == 1
    record = trip.replans[0]
    assert record.action == "replan_recommend"
    assert record.old_route.node_path != record.new_route.node_path
    assert record.human_decision is not None
    assert record.human_decision.action == "confirm"
    assert record.alert_drafted is not None
    assert record.alert_drafted["simulated"] is True
    assert record.alert_drafted["confirmation_action"] == "confirm"
    assert record.trigger_report_ids
    assert record.triggered_at_s > 1200.0


def test_demo_ambiguous_conflicting_reports_abstains_without_alert():
    demo = run_demo("ambiguous")
    trip = demo.trip
    assert trip.initial_decision.status == "abstain"
    assert trip.referral is not None
    assert trip.referral.reason_code == "conflicting_reports"
    assert trip.initial_human_decision is None
    assert trip.alert is None
    assert trip.traversals == ()
    assert trip.replan_count == 0
    assert trip.abstained is True
    assert demo.outcome.status == "abstained"
    assert demo.outcome.safe_arrival is False
    assert demo.has_passable_route_at_dispatch is False


def test_demo_failure_unsnappable_location_refers_to_human():
    demo = run_demo("failure")
    trip = demo.trip
    assert trip.initial_decision.status == "abstain"
    assert trip.referral is not None
    assert trip.referral.reason_code == "snap_distance_exceeded"
    assert trip.referral.evidence["snap_distance_m"] > trip.referral.evidence["threshold_m"]
    assert trip.referral.recommended_human_action
    assert trip.alert is None
    assert trip.initial_human_decision is None
    assert demo.outcome.status == "abstained"


def test_demo_blocked_route_refers_to_human():
    demo = run_demo("blocked")
    trip = demo.trip
    assert trip.initial_decision.status == "abstain"
    assert trip.referral is not None
    assert trip.referral.reason_code == "no_route"
    assert trip.alert is None
    assert trip.traversals == ()
    assert demo.outcome.status == "abstained"
    assert demo.has_passable_route_at_dispatch is False


def test_demo_names_and_format_trace_show_visible_agent_loop():
    assert set(DEMO_NAMES) == {"normal", "replan", "ambiguous", "failure", "blocked"}
    text = format_trace(run_demo("replan"))
    assert "FLOODROUTE SIMULATED DEMO - NOT FOR REAL DISPATCH" in text
    assert "Synthetic fixture data only" in text
    for stage in (
        "1) INPUT / OBSERVATION",
        "2) STATE / KNOWLEDGE",
        "3) DECISION POLICY",
        "4) ACTION / RECOMMENDATION",
        "5) HUMAN-IN-THE-LOOP CONFIRMATION",
        "6) EXECUTION / REPLANNING / OUTCOME",
    ):
        assert stage in text
    assert "simulated alert drafted AFTER confirmation" in text
    assert "old route:" in text and "new route:" in text
    assert "outcome check (evaluation side only)" in text

    abstain_text = format_trace(run_demo("ambiguous"))
    assert "no recommendation to confirm (abstained -> referral only)." in abstain_text
    assert "simulated alert drafted: NO (no confirmation exists)." in abstain_text
    assert "final referral: conflicting_reports" in abstain_text

    failure_text = format_trace(run_demo("failure"))
    assert "risk assessment not performed" in failure_text
    assert "no candidate searches performed at this stage." in failure_text
    assert "closure reports not read by this baseline" not in failure_text


def test_demo_unknown_name_rejected():
    with pytest.raises(KeyError):
        run_demo("not-a-demo")


def test_demo_records_validate_and_append(tmp_path):
    from floodroute.decision_log import append_record

    log_path = tmp_path / "demo.jsonl"
    for name in DEMO_NAMES:
        demo = run_demo(name)
        record = demo.to_log_record("demo-test-run")
        assert validate_record(record) == []
        assert record["labels"]["simulated"] is True
        assert record["labels"]["real_alert_sent"] is False
        assert record["schema_version"] == "floodroute-decision-log/1.0"
        assert "NOT OSM" in record["graph"]["data_label"]
        assert record["outcome"]["status"] in {
            "arrived_safe",
            "arrived_unsafe",
            "abstained",
            "mid_trip_abstention",
            "rejected",
        }
        append_record(log_path, record)
    loaded = load_decision_log(log_path)
    assert [r["case_id"] for r in loaded] == [
        run_demo(name).case_id for name in DEMO_NAMES
    ]
    replan = next(r for r in loaded if r["case_id"] == "demo-replan-sudden-onset")
    assert replan["metrics"]["replans"] == 1
    assert replan["replans"][0]["alert_drafted"]["simulated"] is True
    ambiguous = next(
        r for r in loaded if r["case_id"] == "demo-ambiguous-conflicting-reports"
    )
    assert ambiguous["alert"]["drafted"] is False
    assert ambiguous["alert"]["alert"] is None
    assert ambiguous["decision"]["referral"]["reason_code"] == "conflicting_reports"


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def test_cli_version_is_registered():
    assert __version__


def test_cli_validate_graph_reports_fixture_counts(capsys):
    assert main(["validate-graph"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["graph_id"] == "fixture-accra-grid-0.1.0"
    assert summary["node_count"] == 30
    assert summary["edge_count"] == 98
    assert summary["pruned_node_count"] == 0


def test_cli_validate_graph_bad_path_returns_error_code(tmp_path, capsys):
    code = main(["validate-graph", "--graph", str(tmp_path / "missing.json")])
    assert code == 2
    assert "error:" in capsys.readouterr().err


def test_cli_demo_no_log_prints_trace_without_writing(capsys, tmp_path):
    log_path = tmp_path / "should_not_exist.jsonl"
    code = main(
        [
            "demo",
            "normal",
            "--method",
            "P2",
            "--log",
            str(log_path),
            "--no-log",
        ]
    )
    assert code == 0
    assert not log_path.exists()
    out = capsys.readouterr().out
    assert "FLOODROUTE SIMULATED DEMO - NOT FOR REAL DISPATCH" in out
    assert "1) INPUT / OBSERVATION" in out
    assert "6) EXECUTION / REPLANNING / OUTCOME" in out


def test_cli_demo_all_appends_one_record_per_demo(capsys, tmp_path):
    log_path = tmp_path / "logs" / "demo.jsonl"
    code = main(
        [
            "demo",
            "all",
            "--log",
            str(log_path),
            "--run-id",
            "cli-demo-test",
        ]
    )
    assert code == 0
    out = capsys.readouterr().out
    assert out.count("FLOODROUTE SIMULATED DEMO - NOT FOR REAL DISPATCH") == len(DEMO_NAMES)
    records = load_decision_log(log_path)
    assert len(records) == len(DEMO_NAMES)
    assert {r["run_id"] for r in records} == {"cli-demo-test"}
    assert all(r["labels"]["simulated"] is True for r in records)


def test_cli_evaluate_fixture_smoke_writes_logs_and_warns(capsys, tmp_path):
    log_path = tmp_path / "smoke.jsonl"
    out_path = tmp_path / "evaluation.json"
    code = main(
        [
            "evaluate",
            "--methods",
            "B0,P2",
            "--log",
            str(log_path),
            "--out",
            str(out_path),
            "--run-id",
            "cli-smoke-test",
            "--bootstrap-resamples",
            "50",
        ]
    )
    assert code == 0
    output = capsys.readouterr().out
    assert "FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS" in output
    assert "B0 vs P2" in output
    records = load_decision_log(log_path)
    manifest = load_manifest("data/fixtures/fixture_manifest.json")
    assert len(records) == len(manifest.cases) * 2
    assert {r["run_id"] for r in records} == {"cli-smoke-test"}
    payload = json.loads(out_path.read_text(encoding="utf-8"))
    assert payload["fixture_smoke_only"] is True
    assert payload["frozen"] is False
    assert "NOT FINAL EXPERIMENTAL RESULTS" in payload["warning"]
    assert payload["methods"] == ["B0", "P2"]
    assert len(payload["runs"]) == len(manifest.cases) * 2


def test_cli_evaluate_no_write_creates_no_files(capsys, tmp_path):
    log_path = tmp_path / "none.jsonl"
    out_path = tmp_path / "none.json"
    code = main(
        [
            "evaluate",
            "--methods",
            "P2",
            "--log",
            str(log_path),
            "--out",
            str(out_path),
            "--no-write",
            "--bootstrap-resamples",
            "20",
        ]
    )
    assert code == 0
    assert "FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS" in capsys.readouterr().out
    assert not log_path.exists()
    assert not out_path.exists()


def test_cli_evaluate_unknown_method_returns_error_code(capsys):
    code = main(["evaluate", "--methods", "B0,B9", "--no-write"])
    assert code == 2
    assert "unknown method" in capsys.readouterr().err


def test_cli_evaluate_missing_manifest_returns_error_code(tmp_path, capsys):
    code = main(["evaluate", "--manifest", str(tmp_path / "missing.json"), "--no-write"])
    assert code == 2
    assert "error:" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# T14: performance smoke and determinism
# ---------------------------------------------------------------------------


def test_t14_fixture_smoke_performance_budget_and_determinism(
    configs, fixture_graph, fixture_units, fixture_susceptibility
):
    manifest = load_manifest("data/fixtures/fixture_manifest.json")
    started = time.perf_counter()
    first = evaluate_manifest(
        manifest,
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("B0", "B1", "P1", "P2"),
        run_id="t14-first",
        n_resamples=100,
    )
    elapsed = time.perf_counter() - started
    assert elapsed < PERFORMANCE_BUDGET_S, (
        f"fixture smoke evaluation took {elapsed:.2f}s, budget is {PERFORMANCE_BUDGET_S:.1f}s"
    )
    assert len(first.runs) == len(manifest.cases) * 4
    assert first.is_fixture is True

    second = evaluate_manifest(
        manifest,
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("B0", "B1", "P1", "P2"),
        run_id="t14-second",
        n_resamples=100,
    )
    signature_first = [
        (
            run.case_id,
            run.method,
            run.trip.initial_decision.status,
            run.trip.referral.reason_code if run.trip.referral else None,
            run.outcome.status,
            run.trip.replan_count,
            run.trip.nodes_expanded_total,
        )
        for run in first.runs
    ]
    signature_second = [
        (
            run.case_id,
            run.method,
            run.trip.initial_decision.status,
            run.trip.referral.reason_code if run.trip.referral else None,
            run.outcome.status,
            run.trip.replan_count,
            run.trip.nodes_expanded_total,
        )
        for run in second.runs
    ]
    assert signature_first == signature_second
    # Deterministic metrics (all except wall-clock runtimes).
    for method in first.methods:
        a = dict(first.summaries[method])
        b = dict(second.summaries[method])
        for key in (
            "mean_runtime_s",
            "total_runtime_s",
            "mean_runtime_s_ci95",
        ):
            a.pop(key, None)
            b.pop(key, None)
        assert a == b


def test_committed_fixture_smoke_artifacts_are_labelled_and_valid(root):
    smoke_dir = root / "results" / "fixture_smoke"
    demo_dir = root / "results" / "demo"

    report = (smoke_dir / "report.txt").read_text(encoding="utf-8")
    assert "FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS" in report
    assert "SYNTHETIC FIXTURE - NOT OSM DATA, NOT REAL ACCRA DATA" in report
    payload = json.loads((smoke_dir / "evaluation.json").read_text(encoding="utf-8"))
    assert payload["fixture_smoke_only"] is True
    assert payload["frozen"] is False
    assert "NOT FINAL EXPERIMENTAL RESULTS" in payload["warning"]
    assert len(payload["runs"]) == 44

    for path, expected_count in (
        (smoke_dir / "decision_log.jsonl", 44),
        (demo_dir / "decision_log.jsonl", 5),
    ):
        raw = path.read_text(encoding="utf-8")
        records = load_decision_log(path)
        assert len(records) == expected_count
        assert all(validate_record(record) == [] for record in records)
        assert all(record["labels"]["simulated"] is True for record in records)
        assert all(record["labels"]["real_alert_sent"] is False for record in records)
        assert all(record["schema_version"] == "floodroute-decision-log/1.0" for record in records)
        # Evaluation-only truth fields must not be present in the decision log.
        assert "has_passable_route_at_dispatch" not in raw
        assert "truth" not in raw.lower()

    traces = (demo_dir / "traces.txt").read_text(encoding="utf-8")
    assert traces.count("FLOODROUTE SIMULATED DEMO - NOT FOR REAL DISPATCH") == len(DEMO_NAMES)
    assert "risk assessment not performed" in traces


def test_fixture_evaluation_has_all_four_methods_and_paired_comparisons(
    configs, fixture_graph, fixture_units, fixture_susceptibility
):
    manifest = load_manifest("data/fixtures/fixture_manifest.json")
    result = evaluate_manifest(
        manifest,
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("B0", "B1", "P1", "P2"),
        run_id="fixture-all",
        n_resamples=50,
    )
    for method in ("B0", "B1", "P1", "P2"):
        summary = result.summaries[method]
        assert summary["n_cases"] == len(manifest.cases)
        assert 0.0 <= summary["safe_arrival_rate"] <= 1.0
        assert 0.0 <= summary["abstention_rate"] <= 1.0
        assert summary["safe_arrival_rate_ci95"] is not None
        assert summary["mean_nodes_expanded"] > 0.0
        assert summary["replans_per_trip"] >= 0.0
        assert summary["mean_runtime_s"] >= 0.0
    assert set(result.comparisons) == {
        "B0_vs_B1",
        "B1_vs_P1",
        "P1_vs_P2",
        "B0_vs_P2",
    }
    assert result.frozen is False
    assert result.is_fixture is True
