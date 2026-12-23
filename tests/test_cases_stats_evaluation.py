"""Statistics helpers, manifest validation, and evaluation-harness tests."""

from __future__ import annotations

import copy
import json
import math

import pytest

from floodroute.cases import (
    CaseDefinition,
    CaseManifest,
    IncidentLocation,
    ManifestError,
    build_manifest,
    check_frozen_test_set,
    load_manifest,
    parse_manifest,
    validate_manifest_data,
    validate_manifest_profiles,
    write_manifest,
)
from floodroute.decision_log import load_decision_log
from floodroute.evaluation import (
    CaseRun,
    EvaluationResult,
    compare_methods,
    evaluate_manifest,
    format_metrics_table,
    format_report,
    generate_case_scenario,
    run_case,
    summarize_runs,
)
from floodroute.generator import generate_scenario, load_susceptibility
from floodroute.stats import (
    bootstrap_ci,
    holm_bonferroni,
    mcnemar_exact,
    mean,
    percentile,
    wilcoxon_signed_rank,
)


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------


def test_mean_and_percentile():
    assert mean([1.0, 2.0, 3.0]) == pytest.approx(2.0)
    with pytest.raises(ValueError):
        mean([])
    assert percentile([10.0], 0.25) == 10.0
    assert percentile([1.0, 2.0, 3.0, 4.0], 0.0) == 1.0
    assert percentile([1.0, 2.0, 3.0, 4.0], 0.5) == pytest.approx(2.5)
    assert percentile([1.0, 2.0, 3.0, 4.0], 1.0) == 4.0
    with pytest.raises(ValueError):
        percentile([1.0, 2.0], 1.5)
    with pytest.raises(ValueError):
        percentile([], 0.5)


def test_bootstrap_ci_deterministic_and_bounded():
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    first = bootstrap_ci(values, n_resamples=300, seed=123)
    second = bootstrap_ci(values, n_resamples=300, seed=123)
    assert first == second
    assert first is not None
    low, high = first
    assert low <= mean(values) <= high
    assert bootstrap_ci([], n_resamples=100) is None
    assert bootstrap_ci([4.2], n_resamples=10) == (4.2, 4.2)
    with pytest.raises(ValueError):
        bootstrap_ci(values, n_resamples=0)
    with pytest.raises(ValueError):
        bootstrap_ci(values, confidence=1.0, n_resamples=10)


def test_mcnemar_exact_known_values():
    # b=1, c=9: two-sided exact p = 2 * (C(10,0)+C(10,1)) / 2^10
    a = [True] * 1 + [False] * 9 + [True] * 10 + [False] * 10
    b = [False] * 1 + [True] * 9 + [True] * 10 + [False] * 10
    result = mcnemar_exact(a, b)
    assert result["discordant_a_only"] == 1
    assert result["discordant_b_only"] == 9
    assert result["n_discordant"] == 10
    assert result["p_value"] == pytest.approx(22 / 1024)
    # No discordant pairs -> p = 1
    none = mcnemar_exact([True, False], [True, False])
    assert none["n_discordant"] == 0 and none["p_value"] == 1.0
    # All 5 discordant in one direction -> p = 2/32 = 0.0625
    five = mcnemar_exact([True] * 5, [False] * 5)
    assert five["p_value"] == pytest.approx(2 / 32)
    with pytest.raises(ValueError):
        mcnemar_exact([True], [True, False])


def test_wilcoxon_signed_rank_exact_and_degenerate():
    # All five differences positive: W+ = 15, exact two-sided p = 2/32.
    result = wilcoxon_signed_rank([1.0, 2.0, 3.0, 4.0, 5.0])
    assert result["n_nonzero"] == 5
    assert result["w_plus"] == pytest.approx(15.0)
    assert result["w_minus"] == 0.0
    assert result["p_value"] == pytest.approx(0.0625)
    assert result["rank_biserial"] == pytest.approx(1.0)
    assert result["method"] == "exact_enumeration"
    # Zero differences are discarded.
    zeros = wilcoxon_signed_rank([0.0, 0.0, 1.0])
    assert zeros["n_nonzero"] == 1
    assert zeros["p_value"] == pytest.approx(1.0)
    # All zeros is degenerate.
    degenerate = wilcoxon_signed_rank([0.0, 0.0, 0.0])
    assert degenerate["p_value"] == 1.0
    assert degenerate["method"] == "degenerate_all_zero_differences"


def test_wilcoxon_ties_and_normal_approximation():
    # Tied absolute differences receive average ranks; still exact for n<=16.
    tied = wilcoxon_signed_rank([1.0, 1.0, 1.0, 1.0, 1.0])
    assert tied["n_nonzero"] == 5
    assert tied["w_plus"] == pytest.approx(15.0)
    assert tied["p_value"] == pytest.approx(2 / 32)
    # 17 positive differences use the normal approximation.
    larger = wilcoxon_signed_rank([float(i) for i in range(1, 18)])
    assert larger["n_nonzero"] == 17
    assert larger["method"] == "normal_approximation_tie_corrected"
    assert larger["w_plus"] == pytest.approx(153.0)
    assert 0.0 <= larger["p_value"] < 0.01
    # Balanced large differences are not significant.
    balanced = wilcoxon_signed_rank([i if i % 2 else -i for i in range(1, 18)])
    assert balanced["method"] == "normal_approximation_tie_corrected"
    assert balanced["p_value"] > 0.5


def test_holm_bonferroni():
    adjusted = holm_bonferroni({"a": 0.01, "b": 0.02, "c": 0.03, "d": 0.04})
    assert adjusted["a"] == pytest.approx(0.04)
    assert adjusted["b"] == pytest.approx(0.06)
    assert adjusted["c"] == pytest.approx(0.06)
    assert adjusted["d"] == pytest.approx(0.06)
    # Monotonicity and clipping at 1.
    for value in holm_bonferroni({"x": 0.9, "y": 0.95, "z": 0.99}).values():
        assert 0.0 <= value <= 1.0
    assert holm_bonferroni({}) == {}


# ---------------------------------------------------------------------------
# Manifest validation
# ---------------------------------------------------------------------------


def _valid_manifest_data() -> dict:
    return {
        "manifest_id": "unit-manifest",
        "status": "unit test manifest",
        "frozen": False,
        "description": "synthetic unit test manifest",
        "generator_version": "floodgen-0.1.0",
        "graph_id": "graph-x",
        "cases": [
            {
                "case_id": "dev-1",
                "split": "dev",
                "location_id": "L1",
                "profile": "S1",
                "seed": 1,
                "lat": 5.6,
                "lon": -0.2,
                "decision_time_s": 1200.0,
                "case_class": "normal",
                "severity": "medium",
                "purpose": "unit test",
            },
            {
                "case_id": "test-1",
                "split": "test",
                "location_id": "L1",
                "profile": "S2",
                "seed": 2,
                "lat": 5.6,
                "lon": -0.2,
                "decision_time_s": None,
                "case_class": "unclassified",
                "severity": "low",
                "purpose": "",
            },
        ],
    }


def test_fixture_manifest_loads_and_is_honestly_labelled(root):
    manifest = load_manifest(root / "data/fixtures/fixture_manifest.json")
    assert manifest.manifest_id == "fixture-smoke-0.1.0"
    assert manifest.frozen is False
    assert "FIXTURE SMOKE" in manifest.status.upper()
    assert "not the frozen 200-case test set" in manifest.status
    assert len(manifest.cases) == 11
    assert all(case.split == "fixture_smoke" for case in manifest.cases)
    assert len({case.case_id for case in manifest.cases}) == 11
    assert len({case.seed for case in manifest.cases}) == 11
    assert {case.profile for case in manifest.cases} == {"S1", "S2", "S3", "S4", "S5"}
    offmap = manifest.by_id("fixture-failure-offmap")
    assert offmap.case_class == "failure"
    assert offmap.lat == pytest.approx(5.72)
    with pytest.raises(KeyError):
        manifest.by_id("missing")


def test_manifest_parse_roundtrip(tmp_path):
    data = _valid_manifest_data()
    manifest = parse_manifest(data)
    assert [case.case_id for case in manifest.cases] == ["dev-1", "test-1"]
    assert manifest.cases[1].decision_time_s is None
    path = tmp_path / "manifest.json"
    write_manifest(path, manifest)
    reloaded = load_manifest(path)
    assert reloaded == manifest
    assert validate_manifest_data(json.loads(path.read_text(encoding="utf-8"))) == []


def test_manifest_validation_errors():
    data = _valid_manifest_data()
    data["cases"].append(copy.deepcopy(data["cases"][0]))
    errors = validate_manifest_data(data)
    assert any("duplicate case_id" in error for error in errors)

    data = _valid_manifest_data()
    data["cases"][0]["unexpected"] = True
    assert any("unknown field" in error for error in validate_manifest_data(data))

    data = _valid_manifest_data()
    data["cases"][0]["split"] = "validation"
    assert any("split must be" in error for error in validate_manifest_data(data))

    data = _valid_manifest_data()
    data["cases"][0]["seed"] = -1
    assert any("seed must be" in error for error in validate_manifest_data(data))

    data = _valid_manifest_data()
    data["cases"][0]["seed"] = True  # bool is not an integer seed
    assert any("seed must be" in error for error in validate_manifest_data(data))

    data = _valid_manifest_data()
    data["cases"][0]["lat"] = 100.0
    data["cases"][0]["lon"] = -200.0
    errors = validate_manifest_data(data)
    assert any("lat must be" in error for error in errors)
    assert any("lon must be" in error for error in errors)

    data = _valid_manifest_data()
    data["cases"][0]["decision_time_s"] = 0.0
    assert any("decision_time_s" in error for error in validate_manifest_data(data))

    data = _valid_manifest_data()
    data["cases"][0]["case_class"] = "unknown"
    data["cases"][0]["severity"] = "extreme"
    errors = validate_manifest_data(data)
    assert any("case_class" in error for error in errors)
    assert any("severity" in error for error in errors)

    data = _valid_manifest_data()
    data["cases"][0]["purpose"] = 1
    assert any("purpose" in error for error in validate_manifest_data(data))

    data = _valid_manifest_data()
    data["cases"] = []
    assert any("cases must be" in error for error in validate_manifest_data(data))

    assert validate_manifest_data("not a mapping") == ["manifest must be a JSON object"]


def test_manifest_rejects_seed_overlap_between_splits():
    data = _valid_manifest_data()
    data["cases"][1]["seed"] = data["cases"][0]["seed"]
    errors = validate_manifest_data(data)
    assert any("seed overlap" in error for error in errors)
    with pytest.raises(ManifestError, match="seed overlap"):
        parse_manifest(data)


def test_manifest_builders_and_frozen_test_shape(configs):
    locations = [
        IncidentLocation(f"L{i}", 5.60 + i * 0.001, -0.20 + i * 0.001, f"loc {i}")
        for i in range(40)
    ]
    profiles = ["S1", "S2", "S3", "S4", "S5"]
    test_manifest = build_manifest(
        manifest_id="frozen-test",
        status="frozen",
        description="shape test only",
        frozen=True,
        generator_version=configs.generator.version,
        graph_id="graph-x",
        locations=locations,
        profiles=profiles,
        split="test",
        seed_start=10_000,
        seed_step=1,
        decision_time_s=1200.0,
    )
    assert len(test_manifest.cases) == 200
    assert len({case.location_id for case in test_manifest.cases}) == 40
    for profile in profiles:
        assert sum(1 for case in test_manifest.cases if case.profile == profile) == 40
    assert check_frozen_test_set(test_manifest, profiles) == []
    assert validate_manifest_profiles(test_manifest, profiles) == []

    dev_manifest = build_manifest(
        manifest_id="dev",
        status="dev",
        description="dev",
        frozen=False,
        generator_version=configs.generator.version,
        graph_id="graph-x",
        locations=locations[:20],
        profiles=profiles,
        split="dev",
        seed_start=1,
        seed_step=1,
    )
    assert len(dev_manifest.cases) == 100
    dev_seeds = {case.seed for case in dev_manifest.cases}
    test_seeds = {case.seed for case in test_manifest.cases}
    assert dev_seeds.isdisjoint(test_seeds)
    combined = parse_manifest(
        {
            **dev_manifest.to_dict(),
            "cases": [*dev_manifest.to_dict()["cases"], *test_manifest.to_dict()["cases"]],
        }
    )
    assert len(combined.cases) == 300

    # Frozen-set shape violations.
    not_frozen = copy.deepcopy(test_manifest.to_dict())
    not_frozen["frozen"] = False
    assert any("frozen flag" in error for error in check_frozen_test_set(parse_manifest(not_frozen), profiles))
    truncated = parse_manifest({**test_manifest.to_dict(), "cases": test_manifest.to_dict()["cases"][:-1]})
    errors = check_frozen_test_set(truncated, profiles)
    assert any("expected 200 test cases" in error for error in errors)
    # Extra non-test split in a frozen manifest is rejected.
    mixed_cases = list(test_manifest.to_dict()["cases"])
    mixed_cases.append(dev_manifest.to_dict()["cases"][0])
    mixed = parse_manifest({**test_manifest.to_dict(), "cases": mixed_cases})
    assert any("only 'test' split" in error for error in check_frozen_test_set(mixed, profiles))
    # Unknown profile is reported by profile validation.
    assert validate_manifest_profiles(test_manifest, ["S1"]) != []


def test_build_manifest_validation_errors(configs):
    with pytest.raises(ManifestError):
        build_manifest(
            manifest_id="x",
            status="x",
            description="x",
            frozen=False,
            generator_version="v",
            graph_id="g",
            locations=[],
            profiles=["S1"],
            split="dev",
            seed_start=0,
        )
    with pytest.raises(ManifestError):
        build_manifest(
            manifest_id="x",
            status="x",
            description="x",
            frozen=False,
            generator_version="v",
            graph_id="g",
            locations=[IncidentLocation("L", 5.6, -0.2)],
            profiles=[],
            split="dev",
            seed_start=0,
        )
    with pytest.raises(ManifestError):
        build_manifest(
            manifest_id="x",
            status="x",
            description="x",
            frozen=False,
            generator_version="v",
            graph_id="g",
            locations=[IncidentLocation("L", 5.6, -0.2)],
            profiles=["S1"],
            split="test",
            seed_start=0,
            seed_step=0,
        )
    with pytest.raises(ManifestError):
        load_manifest("does/not/exist.json")


# ---------------------------------------------------------------------------
# Evaluation harness
# ---------------------------------------------------------------------------


@pytest.fixture()
def subset_manifest(configs, fixture_graph):
    """Three fixture cases chosen to exercise safe arrival, abstention and replanning."""
    cases = (
        CaseDefinition(
            case_id="t-normal",
            split="fixture_smoke",
            location_id="L1",
            profile="S1",
            seed=2000,
            lat=5.6104,
            lon=-0.2097,
            decision_time_s=1200.0,
            case_class="normal",
        ),
        CaseDefinition(
            case_id="t-no-passable",
            split="fixture_smoke",
            location_id="L2",
            profile="S5",
            seed=1001,
            lat=5.6053,
            lon=-0.2096,
            decision_time_s=1200.0,
            case_class="ambiguous",
        ),
        CaseDefinition(
            case_id="t-replan",
            split="fixture_smoke",
            location_id="L3",
            profile="S4",
            seed=3059,
            lat=5.6008,
            lon=-0.2077,
            decision_time_s=1200.0,
            case_class="unclassified",
        ),
    )
    return CaseManifest(
        manifest_id="unit-subset",
        status="SYNTHETIC FIXTURE UNIT-TEST SUBSET",
        frozen=False,
        description="3 fixture cases; not final results",
        generator_version=configs.generator.version,
        graph_id=fixture_graph.graph_id,
        cases=cases,
    )


def test_evaluate_manifest_metrics_and_logs(
    subset_manifest, fixture_graph, fixture_units, fixture_susceptibility, configs, tmp_path
):
    log_path = tmp_path / "decision_log.jsonl"
    result = evaluate_manifest(
        subset_manifest,
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("B0", "P2"),
        run_id="unit-run",
        log_path=log_path,
        n_resamples=100,
    )
    assert isinstance(result, EvaluationResult)
    assert result.is_fixture is True
    assert result.run_id == "unit-run"
    assert result.methods == ("B0", "P2")
    assert len(result.runs) == 6
    assert result.manifest_status == subset_manifest.status
    assert result.frozen is False
    assert "NOT OSM" in result.data_label or "SYNTHETIC" in result.data_label

    # Metrics for P2: one clear safe arrival, one correct abstention, one safe replan.
    p2 = result.summaries["P2"]
    assert p2["n_cases"] == 3
    assert p2["safe_arrivals"] == 2
    assert p2["safe_arrival_rate"] == pytest.approx(2 / 3)
    assert p2["abstention_rate"] == pytest.approx(1 / 3)
    assert p2["n_cases_without_passable_route"] == 1
    assert p2["correct_abstention_rate"] == pytest.approx(1.0)
    assert p2["n_cases_with_passable_route"] == 2
    assert p2["unnecessary_abstention_rate"] == pytest.approx(0.0)
    assert p2["replans_per_trip"] == pytest.approx(1 / 3)
    assert p2["mean_travel_time_min_safe"] is not None
    assert p2["mean_travel_time_min_safe"] > 0.0
    assert p2["safe_arrival_rate_ci95"] is not None

    # Baseline ignores reports and never abstains in these cases.
    b0 = result.summaries["B0"]
    assert b0["safe_arrival_rate"] == pytest.approx(1 / 3)
    assert b0["abstention_rate"] == 0.0
    assert b0["correct_abstention_rate"] == 0.0
    assert b0["replans_per_trip"] == 0.0
    assert b0["unsafe_arrivals"] == 2

    # Paired comparisons exist only for the requested methods that form a pair.
    assert "B0_vs_P2" in result.comparisons
    assert "B0_vs_B1" not in result.comparisons
    comparison = result.comparisons["B0_vs_P2"]
    assert comparison["n_paired_cases"] == 3
    assert comparison["primary"]["rate_a"] == pytest.approx(1 / 3)
    assert comparison["primary"]["rate_b"] == pytest.approx(2 / 3)
    assert comparison["primary"]["mcnemar"]["discordant_a_only"] == 0
    assert comparison["primary"]["mcnemar"]["discordant_b_only"] == 1
    assert set(comparison["secondary"]) == {
        "mean_nodes_expanded",
        "mean_runtime_s",
        "replans_per_trip",
        "mean_travel_time_min",
    }
    for metric in comparison["secondary"].values():
        assert "holm_adjusted_p_value" in metric
        assert metric["wilcoxon"]["test"] == "wilcoxon_signed_rank_two_sided"

    # Decision-log: one valid record per case x method in case-major order.
    records = load_decision_log(log_path)
    assert len(records) == 6
    assert [r["case_id"] for r in records] == [
        "t-normal",
        "t-normal",
        "t-no-passable",
        "t-no-passable",
        "t-replan",
        "t-replan",
    ]
    assert [r["method"] for r in records] == ["B0", "P2", "B0", "P2", "B0", "P2"]
    assert all(r["run_id"] == "unit-run" for r in records)
    assert all(r["labels"]["simulated"] is True for r in records)
    replan_record = next(r for r in records if r["case_id"] == "t-replan" and r["method"] == "P2")
    assert replan_record["metrics"]["replans"] == 1
    assert replan_record["outcome"]["status"] == "arrived_safe"
    abstain_record = next(
        r for r in records if r["case_id"] == "t-no-passable" and r["method"] == "P2"
    )
    assert abstain_record["decision"]["referral"]["reason_code"] == "conflicting_reports"
    assert abstain_record["alert"]["drafted"] is False

    # Human-readable table and report carry the fixture warning.
    table = format_metrics_table(result)
    assert "B0" in table and "P2" in table
    report = format_report(result)
    assert "FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS" in report
    assert "B0 vs P2" in report

    payload = result.to_dict()
    assert payload["fixture_smoke_only"] is True
    assert payload["manifest_id"] == "unit-subset"
    assert len(payload["runs"]) == 6
    json.dumps(payload, allow_nan=False)


def test_evaluate_manifest_is_deterministic_in_metrics(
    subset_manifest, fixture_graph, fixture_units, fixture_susceptibility, configs
):
    kwargs = dict(
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("B0", "P1", "P2"),
        run_id="determinism",
        n_resamples=50,
    )
    first = evaluate_manifest(subset_manifest, **kwargs)
    second = evaluate_manifest(subset_manifest, **kwargs)
    assert first.runs == second.runs or [
        (r.case_id, r.method, r.outcome.status, r.trip.replan_count) for r in first.runs
    ] == [(r.case_id, r.method, r.outcome.status, r.trip.replan_count) for r in second.runs]
    for method in first.methods:
        a = dict(first.summaries[method])
        b = dict(second.summaries[method])
        for key in ("mean_runtime_s", "total_runtime_s", "mean_runtime_s_ci95"):
            a.pop(key, None)
            b.pop(key, None)
        assert a == b
    # Scenario generation is deterministic for the same case.
    case = subset_manifest.cases[2]
    scenario_a = generate_case_scenario(case, fixture_graph, fixture_susceptibility, configs)
    scenario_b = generate_case_scenario(case, fixture_graph, fixture_susceptibility, configs)
    assert scenario_a == scenario_b


def test_evaluate_manifest_validation(
    subset_manifest, fixture_graph, fixture_units, fixture_susceptibility, configs
):
    base = dict(
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
    )
    with pytest.raises(ValueError, match="unknown method"):
        evaluate_manifest(subset_manifest, methods=("B0", "B9"), **base)
    with pytest.raises(ValueError, match="at least one method"):
        evaluate_manifest(subset_manifest, methods=(), **base)
    bad_susc = dict(fixture_susceptibility)
    first_segment = next(iter(bad_susc))
    del bad_susc[first_segment]
    with pytest.raises(ValueError, match="missing susceptibility"):
        evaluate_manifest(subset_manifest, **{**base, "susceptibility": bad_susc})
    bad_manifest = copy.deepcopy(subset_manifest.to_dict())
    bad_manifest["cases"][0]["profile"] = "S9"
    from floodroute.cases import parse_manifest

    with pytest.raises(ValueError, match="unknown generator profile"):
        evaluate_manifest(parse_manifest(bad_manifest), **base)


def test_evaluate_manifest_with_custom_dispatcher_rejecting_all(
    subset_manifest, fixture_graph, fixture_units, fixture_susceptibility, configs
):
    from floodroute.human import HumanDecision

    class RejectAll:
        label = "reject-all dispatcher"

        def decide_initial(self, decision):
            return HumanDecision(action="reject", reason="unit test rejection")

        def decide_replan(self, decision, replan_number):
            return HumanDecision(action="reject", reason="unit test rejection")

    result = evaluate_manifest(
        subset_manifest,
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("P2",),
        dispatcher=RejectAll(),
        run_id="reject-run",
        n_resamples=50,
    )
    summary = result.summaries["P2"]
    # Two cases receive a recommendation and are rejected by the human; the
    # third (no passable route) abstains before any human decision is requested.
    assert summary["human_rejections"] == 2
    assert summary["safe_arrivals"] == 0
    assert summary["abstentions"] == 1
    assert summary["safe_arrival_rate"] == 0.0
    assert sum(1 for run in result.runs if run.outcome.status == "rejected") == 2
    assert all(run.trip.alert is None for run in result.runs)


def test_run_case_rejects_unknown_method(
    subset_manifest, fixture_graph, fixture_units, fixture_susceptibility, configs
):
    case = subset_manifest.cases[0]
    scenario = generate_case_scenario(case, fixture_graph, fixture_susceptibility, configs)
    with pytest.raises(ValueError):
        run_case(case, "B9", scenario, fixture_graph, fixture_units, configs)


def test_summarize_runs_empty_raises():
    with pytest.raises(ValueError):
        summarize_runs([])


def test_compare_methods_requires_paired_case_sets(
    subset_manifest, fixture_graph, fixture_units, fixture_susceptibility, configs
):
    result = evaluate_manifest(
        subset_manifest,
        graph=fixture_graph,
        units=fixture_units,
        susceptibility=fixture_susceptibility,
        configs=configs,
        methods=("B0", "P2"),
        run_id="compare",
        n_resamples=50,
    )
    b0 = result.runs_for_method("B0")
    p2 = result.runs_for_method("P2")
    assert len(b0) == len(p2) == 3
    with pytest.raises(ValueError):
        compare_methods(b0[:-1], p2, method_a="B0", method_b="P2")
    identical = compare_methods(b0, b0, method_a="B0", method_b="B0", n_resamples=50)
    assert identical["primary"]["rate_a"] == identical["primary"]["rate_b"]
    assert identical["primary"]["mcnemar"]["p_value"] == 1.0
    assert identical["primary"]["risk_difference_b_minus_a"] == 0.0
