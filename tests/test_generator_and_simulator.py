"""Generator and outcome-simulator tests (T7, invariants, separation, safety)."""

from __future__ import annotations

import dataclasses
import math

import pytest

from floodroute.config import GeneratorConfig
from floodroute.generator import (
    ClosureInterval,
    GeneratorOutput,
    all_reports,
    closure_probability,
    generate_scenario,
    ground_truth_for_evaluation,
    is_closed_at,
    load_susceptibility,
    reports_for_agent,
    susceptibility_from_distance,
    validate_scenario,
)
from floodroute.reports import ClosureReport
from floodroute.simulator import (
    Outcome,
    Traversal,
    has_passable_route_at_dispatch,
    simulate_outcome,
    truly_closed_segments_at,
)
from floodroute.units import Unit

SEED = 12345


def _scenario(fixture_graph, fixture_susceptibility, configs, profile="S2", seed=SEED, t=None):
    return generate_scenario(
        fixture_graph,
        profile,
        seed,
        fixture_susceptibility,
        configs.generator,
        scenario_id=f"test-{profile}-{seed}",
        decision_time_s=t,
    )


# ---------------------------------------------------------------------------
# Determinism / T7
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("profile", ["S1", "S2", "S3", "S4", "S5"])
def test_t7_same_seed_gives_identical_scenario(
    fixture_graph, fixture_susceptibility, configs, profile
):
    first = _scenario(fixture_graph, fixture_susceptibility, configs, profile=profile)
    second = _scenario(fixture_graph, fixture_susceptibility, configs, profile=profile)
    assert first == second
    assert first.to_metadata_dict() == second.to_metadata_dict()
    assert reports_for_agent(first) == reports_for_agent(second)
    assert ground_truth_for_evaluation(first) == ground_truth_for_evaluation(second)
    assert all_reports(first) == all_reports(second)
    assert validate_scenario(first) == []


def test_t7_same_seed_gives_identical_trip_and_outcome(
    fixture_graph, fixture_units, fixture_susceptibility, configs
):
    from floodroute.engine import run_trip
    from floodroute.reports import DistressReport
    from floodroute.simulator import simulate_outcome

    scenario = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S4", seed=3059)
    distress = DistressReport(
        incident_id="inc", lat=5.6008, lon=-0.2077, severity="medium", reported_time_s=1200.0
    )

    def once():
        trip = run_trip(
            case_id="case-3059",
            method="P2",
            graph=fixture_graph,
            units=fixture_units,
            distress_report=distress,
            closure_reports=all_reports(scenario),
            decision_time_s=1200.0,
            config=configs.model,
        )
        outcome = simulate_outcome(
            ground_truth_for_evaluation(scenario),
            trip.traversals,
            arrived=trip.arrived,
            departure_time_s=trip.departure_time_s or 1200.0,
            final_time_s=trip.final_time_s,
            rejected=trip.human_rejected,
        )
        return trip.to_dict(), outcome.to_dict()

    assert once() == once()


def test_different_seeds_give_different_scenarios(
    fixture_graph, fixture_susceptibility, configs
):
    a = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S3", seed=1)
    b = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S3", seed=2)
    assert a.to_metadata_dict() != b.to_metadata_dict()
    assert (a._ground_truth, a._reports) != (b._ground_truth, b._reports)


# ---------------------------------------------------------------------------
# Separation and metadata
# ---------------------------------------------------------------------------


def test_generator_metadata_and_agent_report_boundary(
    fixture_graph, fixture_susceptibility, configs
):
    scenario = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S5", seed=77)
    meta = scenario.to_metadata_dict()
    assert meta["profile"] == "S5"
    assert meta["seed"] == 77
    assert meta["generator_version"] == configs.generator.version
    assert meta["decision_time_s"] == 1200.0
    assert meta["event_window_s"] == configs.generator.event_window_s
    assert "ground_truth" not in meta
    assert "reports" not in meta
    # Agent-facing helper returns report objects only, never truth intervals.
    agent_reports = reports_for_agent(scenario)
    assert all(isinstance(report, ClosureReport) for report in agent_reports)
    assert all(report.report_time_s <= scenario.decision_time_s for report in agent_reports)
    assert all(not isinstance(item, ClosureInterval) for item in agent_reports)
    assert set(ClosureReport.__dataclass_fields__) == {
        "report_id",
        "edge_id",
        "status",
        "report_time_s",
        "reliability",
        "channel",
    }
    # Future reports exist in the full stream but are hidden from the initial view.
    full = all_reports(scenario)
    if any(r.report_time_s > scenario.decision_time_s for r in full):
        assert len(agent_reports) < len(full)
    # Truth is available only through the evaluation accessor.
    truth = ground_truth_for_evaluation(scenario)
    assert all(isinstance(interval, ClosureInterval) for interval in truth)
    assert all(interval.segment_id in fixture_graph.segment_ids() for interval in truth)


def test_agent_reports_can_be_requested_at_later_time(
    fixture_graph, fixture_susceptibility, configs
):
    scenario = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S2", seed=42)
    t = scenario.decision_time_s
    assert len(reports_for_agent(scenario, t + 600.0)) >= len(reports_for_agent(scenario))
    assert all(r.report_time_s <= t + 600.0 for r in reports_for_agent(scenario, t + 600.0))


# ---------------------------------------------------------------------------
# Susceptibility / closure probability
# ---------------------------------------------------------------------------


def test_closure_probability_increases_with_intensity_and_susceptibility(configs):
    gen = configs.generator
    for s in (0.0, 0.3, 0.7, 1.0):
        low = closure_probability("low", s, gen)
        medium = closure_probability("medium", s, gen)
        high = closure_probability("high", s, gen)
        assert 0.0 <= low <= medium <= high <= gen.max_closure_prob
    for intensity in ("low", "medium", "high"):
        values = [closure_probability(intensity, s, gen) for s in (0.0, 0.25, 0.5, 0.75, 1.0)]
        assert values == sorted(values)
    assert closure_probability("high", 1.0, gen) == pytest.approx(
        min(gen.max_closure_prob, gen.base_closure_prob["high"] * (gen.susceptibility_floor + gen.susceptibility_weight))
    )
    with pytest.raises(ValueError):
        closure_probability("extreme", 0.5, gen)
    with pytest.raises(ValueError):
        closure_probability("low", 1.5, gen)


def test_susceptibility_from_distance_proxy():
    assert susceptibility_from_distance(0.0) == pytest.approx(1.0)
    assert susceptibility_from_distance(200.0) == pytest.approx(math.exp(-1.0))
    assert susceptibility_from_distance(100.0) > susceptibility_from_distance(300.0)
    assert 0.0 < susceptibility_from_distance(10_000.0) < 1e-10
    assert susceptibility_from_distance(1_000_000.0) == 0.0
    for bad in (-1.0, float("nan"), float("inf"), True):
        with pytest.raises(ValueError):
            susceptibility_from_distance(bad)
    with pytest.raises(ValueError):
        susceptibility_from_distance(10.0, scale_m=0.0)


def test_load_susceptibility_fixture_and_invalid_files(root, tmp_path):
    scores = load_susceptibility(root / "data/fixtures/fixture_susceptibility.json")
    assert len(scores) == 49
    assert all(0.0 <= value <= 1.0 for value in scores.values())

    bad = tmp_path / "bad.json"
    bad.write_text('{"scores": {"A--B": 1.5}}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_susceptibility(bad)
    bad.write_text('{"not_scores": {}}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_susceptibility(bad)
    bad.write_text("not json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_susceptibility(bad)
    with pytest.raises(ValueError):
        load_susceptibility(tmp_path / "missing.json")


# ---------------------------------------------------------------------------
# Generated-scenario invariants
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("profile", ["S1", "S2", "S3", "S4", "S5"])
def test_generated_scenarios_satisfy_invariants(
    fixture_graph, fixture_susceptibility, configs, profile
):
    scenario = _scenario(fixture_graph, fixture_susceptibility, configs, profile=profile, seed=321)
    assert validate_scenario(scenario) == []
    assert scenario.profile == profile
    assert scenario.generator_version == configs.generator.version
    assert scenario.event_window_s == configs.generator.event_window_s
    assert set(scenario.closure_probabilities) == set(fixture_graph.segment_ids())

    truth_segments = {interval.segment_id for interval in scenario._ground_truth}
    assert truth_segments <= set(fixture_graph.segment_ids())
    for interval in scenario._ground_truth:
        assert interval.start_s >= 0.0
        assert interval.start_s <= scenario.event_window_s
        if interval.end_s is not None:
            assert interval.end_s > interval.start_s

    reports = all_reports(scenario)
    assert [r.report_time_s for r in reports] == sorted(r.report_time_s for r in reports)
    assert len({r.report_id for r in reports}) == len(reports)
    for report in reports:
        assert report.edge_id in fixture_graph.segment_ids()
        assert report.status in ("closed", "reopened")
        assert report.report_time_s >= 0.0
        assert 0.0 <= report.reliability <= 1.0
        assert report.channel.startswith("simulated_")


def test_s4_closures_start_after_dispatch_while_s1_does_not(
    fixture_graph, fixture_susceptibility, configs
):
    # Across several seeds S4 produces post-dispatch closures.
    s4_intervals = []
    for seed in range(50):
        scenario = _scenario(
            fixture_graph, fixture_susceptibility, configs, profile="S4", seed=seed
        )
        s4_intervals.extend(scenario._ground_truth)
        assert validate_scenario(scenario) == []
        for interval in scenario._ground_truth:
            assert interval.start_s >= scenario.decision_time_s + configs.generator.profiles["S4"].onset_min_s
            assert interval.start_s <= scenario.decision_time_s + configs.generator.profiles["S4"].onset_max_s
    assert s4_intervals, "expected S4 to produce some closures across 50 seeds"

    s1_before = 0
    for seed in range(50):
        scenario = _scenario(
            fixture_graph, fixture_susceptibility, configs, profile="S1", seed=seed
        )
        for interval in scenario._ground_truth:
            assert interval.start_s <= scenario.decision_time_s
            s1_before += 1
    assert s1_before > 0


def test_high_intensity_profile_closes_more_segments_than_low_on_fixture(
    fixture_graph, fixture_susceptibility, configs
):
    low_total = 0
    high_total = 0
    for seed in range(30):
        low = _scenario(
            fixture_graph, fixture_susceptibility, configs, profile="S1", seed=seed + 5000
        )
        high = _scenario(
            fixture_graph, fixture_susceptibility, configs, profile="S3", seed=seed + 5000
        )
        low_total += len(low._ground_truth)
        high_total += len(high._ground_truth)
    assert low_total > 0
    assert high_total > low_total


def test_s5_generates_conflicting_opposing_reports(fixture_graph, fixture_susceptibility, configs):
    found = False
    for seed in range(200, 250):
        scenario = _scenario(
            fixture_graph, fixture_susceptibility, configs, profile="S5", seed=seed
        )
        by_segment = {}
        for report in all_reports(scenario):
            by_segment.setdefault(report.edge_id, []).append(report)
        for reports in by_segment.values():
            closed = [r for r in reports if r.status == "closed"]
            reopened = [r for r in reports if r.status == "reopened"]
            if closed and reopened:
                for c in closed:
                    for o in reopened:
                        if abs(c.report_time_s - o.report_time_s) <= configs.generator.conflict_time_offset_s:
                            found = True
    assert found, "S5 should generate at least one conflicting report pair"


def test_generated_reliability_respects_configured_ranges(
    fixture_graph, fixture_susceptibility, configs
):
    # Reliability is generated from one of the configured ranges.
    gen = configs.generator
    allowed = [
        tuple(bounds)
        for bounds in (
            gen.reliability_closed,
            gen.reliability_reopened,
            gen.reliability_false_positive,
            gen.reliability_conflict,
            gen.reliability_stale,
        )
    ]
    for seed in range(10, 20):
        scenario = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S5", seed=seed)
        for report in all_reports(scenario):
            assert any(low - 1e-4 <= report.reliability <= high + 1e-4 for low, high in allowed)


def test_generator_input_validation(fixture_graph, fixture_susceptibility, configs):
    with pytest.raises(ValueError):
        generate_scenario(fixture_graph, "S1", -1, fixture_susceptibility, configs.generator)
    with pytest.raises(ValueError):
        generate_scenario(fixture_graph, "S1", True, fixture_susceptibility, configs.generator)
    with pytest.raises(ValueError):
        generate_scenario(fixture_graph, "S9", 1, fixture_susceptibility, configs.generator)
    with pytest.raises(ValueError):
        generate_scenario(fixture_graph, "S1", 1, {}, configs.generator)
    with pytest.raises(ValueError):
        generate_scenario(
            fixture_graph, "S1", 1, fixture_susceptibility, configs.generator, decision_time_s=0.0
        )
    with pytest.raises(ValueError):
        generate_scenario(
            fixture_graph,
            "S1",
            1,
            fixture_susceptibility,
            configs.generator,
            decision_time_s=configs.generator.event_window_s + 1.0,
        )
    bad_susceptibility = dict(fixture_susceptibility)
    first = next(iter(bad_susceptibility))
    bad_susceptibility[first] = 1.5
    with pytest.raises(ValueError):
        generate_scenario(fixture_graph, "S1", 1, bad_susceptibility, configs.generator)
    bad_susceptibility[first] = float("nan")
    with pytest.raises(ValueError):
        generate_scenario(fixture_graph, "S1", 1, bad_susceptibility, configs.generator)


def test_validate_scenario_detects_injected_problems(
    fixture_graph, fixture_susceptibility, configs
):
    scenario = _scenario(fixture_graph, fixture_susceptibility, configs, profile="S2", seed=3)
    report = scenario._reports[0] if scenario._reports else ClosureReport(
        "r", "A0--A1", "closed", 1.0, 0.5, "simulated_field_report"
    )
    broken = dataclasses.replace(scenario, _reports=(report, report))
    assert any("duplicate report ids" in problem for problem in validate_scenario(broken))
    assert validate_scenario("not a scenario") == ["output is not a GeneratorOutput"]


# ---------------------------------------------------------------------------
# Closure intervals and closing semantics
# ---------------------------------------------------------------------------


def test_closure_interval_boundaries_and_validation():
    interval = ClosureInterval("A--B", 100.0, 200.0)
    assert interval.is_closed_at(100.0)
    assert interval.is_closed_at(150.0)
    assert not interval.is_closed_at(99.9)
    assert not interval.is_closed_at(200.0)
    open_ended = ClosureInterval("A--B", 100.0, None)
    assert open_ended.is_closed_at(100.0)
    assert open_ended.is_closed_at(10_000.0)
    with pytest.raises(ValueError):
        ClosureInterval("A--B", -1.0, None)
    with pytest.raises(ValueError):
        ClosureInterval("A--B", 100.0, 100.0)
    with pytest.raises(ValueError):
        ClosureInterval("", 0.0, None)
    truth = [ClosureInterval("A--B", 100.0, 200.0)]
    assert is_closed_at(truth, "A--B", 150.0)
    assert not is_closed_at(truth, "A--B", 250.0)
    assert not is_closed_at(truth, "C--D", 150.0)
    assert truly_closed_segments_at(truth, 150.0) == ("A--B",)
    assert truly_closed_segments_at(truth, 250.0) == ()


# ---------------------------------------------------------------------------
# Outcome simulator
# ---------------------------------------------------------------------------


def _trav(segment_id, enter, exit_, edge_id="e", from_node="A", to_node="B"):
    return Traversal(
        edge_id=edge_id,
        segment_id=segment_id,
        from_node=from_node,
        to_node=to_node,
        enter_time_s=enter,
        exit_time_s=exit_,
    )


def test_outcome_safe_arrival_and_travel_time():
    truth = [ClosureInterval("C--D", 500.0, 600.0)]
    traversals = [_trav("A--B", 100.0, 150.0), _trav("C--D", 150.0, 160.0)]
    outcome = simulate_outcome(
        truth, traversals, arrived=True, departure_time_s=100.0, final_time_s=160.0
    )
    assert outcome.status == "arrived_safe"
    assert outcome.safe_arrival is True
    assert outcome.arrived is True
    assert outcome.travel_time_s == 60.0
    assert outcome.unsafe_segments == ()
    assert outcome.traversal_count == 2


def test_outcome_flags_unsafe_when_entering_truly_closed_segment():
    truth = [ClosureInterval("C--D", 100.0, 200.0)]
    traversals = [
        _trav("A--B", 50.0, 90.0),
        _trav("C--D", 100.0, 150.0),  # enters at the exact closure start
    ]
    outcome = simulate_outcome(
        truth, traversals, arrived=True, departure_time_s=50.0, final_time_s=150.0
    )
    assert outcome.status == "arrived_unsafe"
    assert outcome.safe_arrival is False
    assert outcome.unsafe_segments == ("C--D",)
    # Still an arrival with a travel time, just not a safe one.
    assert outcome.travel_time_s == 100.0


def test_outcome_safety_uses_entry_time_not_exit_time():
    truth = [ClosureInterval("C--D", 120.0, 200.0)]
    # Enters before flooding starts, exits during the closure: by definition the
    # unit entered an open segment and did not enter a closed one afterwards.
    enters_before = simulate_outcome(
        truth,
        [_trav("C--D", 100.0, 150.0)],
        arrived=True,
        departure_time_s=100.0,
        final_time_s=150.0,
    )
    assert enters_before.safe_arrival is True
    # Enters just after closure starts and exits after reopening: unsafe.
    enters_during = simulate_outcome(
        truth,
        [_trav("C--D", 130.0, 250.0)],
        arrived=True,
        departure_time_s=130.0,
        final_time_s=250.0,
    )
    assert enters_during.safe_arrival is False
    # Later arrival after reopening on a later traversal is safe.
    after = simulate_outcome(
        truth,
        [_trav("C--D", 200.0, 260.0)],
        arrived=True,
        departure_time_s=200.0,
        final_time_s=260.0,
    )
    assert after.safe_arrival is True


def test_outcome_abstained_mid_trip_and_rejected_statuses():
    truth = []
    abstained = simulate_outcome(
        truth, [], arrived=False, departure_time_s=100.0, final_time_s=None
    )
    assert abstained.status == "abstained"
    assert abstained.departure_time_s is None
    assert abstained.travel_time_s is None

    mid = simulate_outcome(
        truth,
        [_trav("A--B", 100.0, 150.0)],
        arrived=False,
        departure_time_s=100.0,
        final_time_s=200.0,
    )
    assert mid.status == "mid_trip_abstention"
    assert mid.arrived is False
    assert mid.safe_arrival is False
    assert mid.travel_time_s is None
    assert mid.arrival_time_s == 200.0
    assert mid.departure_time_s == 100.0
    assert mid.traversal_count == 1

    rejected = simulate_outcome(
        truth,
        [],
        arrived=False,
        departure_time_s=100.0,
        final_time_s=100.0,
        rejected=True,
    )
    assert rejected.status == "rejected"
    assert rejected.safe_arrival is False
    assert rejected.travel_time_s is None


def test_arrived_requires_final_time():
    with pytest.raises(ValueError):
        simulate_outcome(
            [], [], arrived=True, departure_time_s=0.0, final_time_s=None
        )


def test_has_passable_route_at_dispatch_uses_available_units_and_truth(fixture_graph):
    # At t=1200 block every segment touching A5 (near location L3) => no passable route.
    incident = "A5"
    block_all = [
        ClosureInterval(segment_id, 0.0, None)
        for segment_id in fixture_graph.segment_ids()
        if incident in segment_id.split("--")
    ]
    units = [Unit("U1", "A0", available=True), Unit("U2", "C3", available=True)]
    assert has_passable_route_at_dispatch(fixture_graph, units, incident, [], 1200.0) is True
    assert has_passable_route_at_dispatch(fixture_graph, units, incident, block_all, 1200.0) is False
    # Unavailable units cannot provide a passable route.
    unavailable = [Unit("U1", "A0", available=False)]
    assert has_passable_route_at_dispatch(fixture_graph, unavailable, incident, [], 1200.0) is False
    # A single blocked segment is still avoidable via the grid.
    one_block = [ClosureInterval("A4--A5", 0.0, None)]
    assert has_passable_route_at_dispatch(fixture_graph, units, incident, one_block, 1200.0) is True
    # A closure that starts later does not block dispatch now.
    later = [ClosureInterval(seg, 1300.0, None) for seg in fixture_graph.segment_ids() if incident in seg.split("--")]
    assert has_passable_route_at_dispatch(fixture_graph, units, incident, later, 1200.0) is True
    # Unit already at the incident has a trivial passable route.
    at_incident = [Unit("U1", incident, available=True)]
    assert has_passable_route_at_dispatch(fixture_graph, at_incident, incident, block_all, 1200.0) is True
    with pytest.raises(ValueError):
        has_passable_route_at_dispatch(fixture_graph, units, "NOPE", [], 1200.0)


def test_passable_route_can_route_around_closures_even_when_direct_shortest_blocked():
    # Small square graph: start A, goal D; closures block one side only.
    from floodroute.graph.loader import build_graph_from_data
    from floodroute.config import load_configs

    configs = load_configs()
    data = {
        "graph_id": "square",
        "version": "test",
        "crs": "EPSG:4326",
        "nodes": [
            {"id": "A", "lat": 5.600, "lon": -0.200},
            {"id": "B", "lat": 5.600, "lon": -0.198},
            {"id": "C", "lat": 5.602, "lon": -0.200},
            {"id": "D", "lat": 5.602, "lon": -0.198},
        ],
        "edges": [
            {"id": "e1", "u": "A", "v": "B", "length_m": 230.0, "road_class": "primary"},
            {"id": "e2", "u": "B", "v": "A", "length_m": 230.0, "road_class": "primary"},
            {"id": "e3", "u": "B", "v": "D", "length_m": 230.0, "road_class": "primary"},
            {"id": "e4", "u": "D", "v": "B", "length_m": 230.0, "road_class": "primary"},
            {"id": "e5", "u": "A", "v": "C", "length_m": 230.0, "road_class": "residential"},
            {"id": "e6", "u": "C", "v": "A", "length_m": 230.0, "road_class": "residential"},
            {"id": "e7", "u": "C", "v": "D", "length_m": 230.0, "road_class": "residential"},
            {"id": "e8", "u": "D", "v": "C", "length_m": 230.0, "road_class": "residential"},
        ],
    }
    graph = build_graph_from_data(data, configs.speed_table).graph
    units = [Unit("U1", "A")]
    assert has_passable_route_at_dispatch(graph, units, "D", [], 0.0) is True
    block_top = [ClosureInterval("B--D", 0.0, None)]
    assert has_passable_route_at_dispatch(graph, units, "D", block_top, 0.0) is True
    block_both = [
        ClosureInterval("B--D", 0.0, None),
        ClosureInterval("C--D", 0.0, None),
    ]
    assert has_passable_route_at_dispatch(graph, units, "D", block_both, 0.0) is False
