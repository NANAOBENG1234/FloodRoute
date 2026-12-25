"""Graph loading/validation and search tests (proposal T1-T4, T8, T9, T13)."""

from __future__ import annotations

import copy
import math
import random
from types import MappingProxyType

import pytest

from floodroute.config import ConfigBundle, SpeedTable
from floodroute.graph.loader import GraphValidationError, build_graph_from_data
from floodroute.graph.model import (
    Edge,
    Graph,
    Node,
    canonical_segment_id,
    haversine_m,
    weak_components,
)
from floodroute.risk import EdgeRisk, RiskAssessment
from floodroute.search import (
    make_cost_function,
    risk_aware_edge_cost,
    run_search,
    straight_line_heuristic,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _minimal_graph_data() -> dict:
    return {
        "graph_id": "unit-test-graph",
        "version": "test-0.1.0",
        "crs": "EPSG:4326",
        "nodes": [
            {"id": "N1", "lat": 5.6000, "lon": -0.2000},
            {"id": "N2", "lat": 5.6010, "lon": -0.2000},
            {"id": "N3", "lat": 5.6020, "lon": -0.2000},
        ],
        "edges": [
            {"id": "e1", "u": "N1", "v": "N2", "length_m": 150.0, "road_class": "residential"},
            {"id": "e2", "u": "N2", "v": "N3", "length_m": 150.0, "road_class": "residential"},
        ],
    }


def _random_geographic_graph(rng: random.Random) -> Graph:
    """Build a small connected random graph whose edge lengths >= straight-line distance."""
    n = rng.randint(5, 12)
    classes = ["primary", "secondary", "tertiary", "residential", "service", "unclassified"]
    nodes = {}
    for i in range(n):
        nodes[f"N{i}"] = Node(
            id=f"N{i}",
            lat=5.60 + rng.uniform(-0.02, 0.02),
            lon=-0.20 + rng.uniform(-0.02, 0.02),
        )
    pairs: set[tuple[str, str]] = set()
    physical: list[tuple[str, str]] = []
    # spanning chain guarantees connectivity
    for i in range(1, n):
        physical.append((f"N{i - 1}", f"N{i}"))
        pairs.add(tuple(sorted((f"N{i - 1}", f"N{i}"))))
    extra = rng.randint(0, n)
    for _ in range(extra):
        a, b = rng.sample(range(n), 2)
        key = tuple(sorted((f"N{a}", f"N{b}")))
        if key in pairs:
            continue
        pairs.add(key)
        physical.append((f"N{a}", f"N{b}"))
    edges: list[Edge] = []
    for u, v in physical:
        road_class = rng.choice(classes)
        straight = haversine_m(nodes[u].lat, nodes[u].lon, nodes[v].lat, nodes[v].lon)
        # Make the undirected length shared by both directions.
        length = round(straight * rng.uniform(1.05, 1.5), 2)
        travel_time = length / 10.0
        segment_id = canonical_segment_id(u, v)
        edges.append(
            Edge(
                id=f"e-{u}-{v}",
                segment_id=segment_id,
                u=u,
                v=v,
                length_m=length,
                road_class=road_class,
                travel_time_s=travel_time,
            )
        )
        edges.append(
            Edge(
                id=f"e-{v}-{u}",
                segment_id=segment_id,
                u=v,
                v=u,
                length_m=length,
                road_class=road_class,
                travel_time_s=travel_time,
            )
        )
    return Graph("random-test", "test", nodes.values(), edges, v_max_mps=10.0)


def _random_risk(rng: random.Random, graph: Graph) -> RiskAssessment:
    edges = {}
    for segment_id in graph.segment_ids():
        risk = rng.choice([0.0, 1.0, rng.random()])
        impassable = rng.random() < 0.15
        edges[segment_id] = EdgeRisk(
            segment_id=segment_id,
            risk=risk,
            impassable=impassable,
            status="test",
            report_ids=(),
            rationale="random test risk",
        )
    return RiskAssessment(
        decision_time_s=0.0,
        edges=MappingProxyType(edges),
        conflicts=(),
        stale_report_ids=(),
        ignored_future_report_ids=(),
        considered_report_ids=(),
        tau_s=300.0,
    )


# ---------------------------------------------------------------------------
# T1: fixture graph loads with expected counts
# ---------------------------------------------------------------------------


def test_t1_fixture_graph_loads_with_expected_counts(fixture_graph_result, fixture_graph):
    summary = fixture_graph_result.summary
    assert fixture_graph.graph_id == "fixture-accra-grid-0.1.0"
    assert summary.node_count == 30
    assert summary.edge_count == 98
    assert summary.original_node_count == 30
    assert summary.original_edge_count == 98
    assert summary.component_count == 1
    assert summary.pruned_node_count == 0
    assert summary.pruned_edge_count == 0
    assert len(fixture_graph.segment_ids()) == 49
    assert dict(summary.road_class_counts) == {
        "primary": 10,
        "residential": 36,
        "secondary": 20,
        "service": 16,
        "tertiary": 16,
    }
    assert math.isclose(sum(summary.road_class_share.values()), 1.0)
    assert summary.v_max_mps == 13.9
    # Every directed edge belongs to a canonical undirected segment.
    for edge in fixture_graph.edges.values():
        assert edge.segment_id == canonical_segment_id(edge.u, edge.v)
        assert edge.travel_time_s > 0
    assert len(fixture_graph.directed_edges_for_segment("A0--A1")) == 2


def test_fixture_files_are_labelled_synthetic(root):
    import json

    graph_doc = json.loads((root / "data/fixtures/fixture_graph.json").read_text(encoding="utf-8"))
    assert graph_doc["synthetic"] is True
    assert graph_doc["not_osm"] is True
    assert "NOT OpenStreetMap" in graph_doc["description"]
    units_doc = json.loads((root / "data/fixtures/fixture_units.json").read_text(encoding="utf-8"))
    assert units_doc["synthetic"] is True


def test_graph_is_immutable(fixture_graph):
    with pytest.raises(TypeError):
        fixture_graph.nodes["A0"] = None  # type: ignore[index]
    with pytest.raises(TypeError):
        fixture_graph.edges["e-A0-A1"] = None  # type: ignore[index]
    with pytest.raises(AttributeError):
        fixture_graph.nodes["A0"].lat = 0.0  # type: ignore[misc]


def test_nearest_node_is_deterministic(fixture_graph):
    node_id, distance = fixture_graph.nearest_node(5.6104, -0.2097)
    assert node_id == "E4"
    assert distance < 100.0
    far_id, far_distance = fixture_graph.nearest_node(5.72, -0.05)
    assert far_distance > 10_000.0
    assert far_id in fixture_graph.nodes
    # Ties are broken by lower node id.
    a = Node(id="A", lat=5.6, lon=-0.2)
    b = Node(id="B", lat=5.6, lon=-0.2)
    g = Graph("tie", "v", [b, a], [Edge("e1", "A--B", "A", "B", 100.0, "residential", 10.0)], 10.0)
    assert g.nearest_node(5.6, -0.2) == ("A", 0.0)


# ---------------------------------------------------------------------------
# Hand-built exact examples, T2, T3
# ---------------------------------------------------------------------------


def test_chain_known_optimal_route(chain_graph):
    b0 = run_search("B0", chain_graph, "A", "D")
    b1 = run_search("B1", chain_graph, "A", "D")
    assert b0.found and b1.found
    expected_cost = 3 * (120.0 / 5.6)
    assert b0.node_path == ("A", "B", "C", "D")
    assert b1.node_path == ("A", "B", "C", "D")
    assert math.isclose(b0.cost, expected_cost)
    assert math.isclose(b1.cost, expected_cost)
    assert math.isclose(b0.travel_time_s, expected_cost)
    assert b1.nodes_expanded <= b0.nodes_expanded
    # Start equals goal is the zero-length route.
    same = run_search("B0", chain_graph, "A", "A")
    assert same.found and same.cost == 0.0 and same.node_path == ("A",)


def test_diamond_initial_route_is_fast_primary(chain_graph, diamond_graph):
    result = run_search("B0", diamond_graph, "S", "G")
    assert result.found
    assert result.node_path == ("S", "Y", "G")
    assert result.cost == pytest.approx(2 * (230.0 / 13.9))


def test_t2_ucs_and_astar_equal_cost_on_fixture(fixture_graph):
    pairs = 0
    for start in fixture_graph.nodes:
        for goal in fixture_graph.nodes:
            b0 = run_search("B0", fixture_graph, start, goal)
            b1 = run_search("B1", fixture_graph, start, goal)
            assert b0.found == b1.found
            if b0.found:
                pairs += 1
                assert b0.cost == pytest.approx(b1.cost, rel=0, abs=1e-9)
                assert b0.travel_time_s == pytest.approx(b1.travel_time_s, rel=0, abs=1e-9)
    assert pairs == 30 * 30


def test_t2_t3_random_graphs_ucs_equals_astar_and_astar_expands_no_more():
    rng = random.Random(20261223)
    checked = 0
    for _ in range(12):
        graph = _random_geographic_graph(rng)
        node_ids = sorted(graph.nodes)
        for _ in range(8):
            start, goal = rng.choice(node_ids), rng.choice(node_ids)
            b0 = run_search("B0", graph, start, goal)
            b1 = run_search("B1", graph, start, goal)
            assert b0.found == b1.found
            if b0.found:
                assert b0.cost == pytest.approx(b1.cost, rel=1e-9, abs=1e-9)
                assert b1.nodes_expanded <= b0.nodes_expanded
                checked += 1
    assert checked >= 40


def test_p1_route_cost_matches_sum_of_edge_costs():
    rng = random.Random(7)
    graph = _random_geographic_graph(rng)
    risk = _random_risk(rng, graph)
    config = None
    # Build a minimal model config-like object through the public dataclass.
    from floodroute.config import ModelConfig

    config = ModelConfig(
        version="test",
        lam=2.5,
        cost_threshold_s=3600.0,
        snap_distance_m=300.0,
        risk_tau_s=300.0,
        hard_closure_max_age_s=420.0,
        report_stale_after_s=900.0,
        conflict_window_s=180.0,
        max_replans=3,
    )
    for start in sorted(graph.nodes)[:5]:
        for goal in sorted(graph.nodes)[:5]:
            if start == goal:
                continue
            result = run_search("P1", graph, start, goal, risk=risk, config=config)
            if not result.found:
                continue
            total_travel = 0.0
            total_cost = 0.0
            for edge_id in result.edge_path:
                edge = graph.edge(edge_id)
                assert math.isfinite(risk.risk_for(edge.segment_id)) or risk.is_impassable(edge.segment_id)
                assert not risk.is_impassable(edge.segment_id)
                edge_cost = risk_aware_edge_cost(edge, risk, config.lam)
                assert math.isfinite(edge_cost) and edge_cost >= 0.0
                total_cost += edge_cost
                total_travel += edge.travel_time_s
            assert result.cost == pytest.approx(total_cost, rel=1e-9)
            assert result.travel_time_s == pytest.approx(total_travel, rel=1e-9)


# ---------------------------------------------------------------------------
# T4: closed road never appears in a risk-aware route
# ---------------------------------------------------------------------------


def test_t4_reported_closed_edge_is_infinite_cost_and_excluded(diamond_graph, make_report, configs):
    from floodroute.risk import assess_risk

    closure = make_report(edge_id="Y--G", status="closed", report_time_s=995.0, reliability=0.9)
    risk = assess_risk([closure], 1000.0, configs.model)
    assert risk.is_impassable("Y--G")
    for edge_id in ("e-Y-G", "e-G-Y"):
        assert math.isinf(risk_aware_edge_cost(diamond_graph.edge(edge_id), risk, configs.model.lam))
    p1 = run_search("P1", diamond_graph, "S", "G", risk=risk, config=configs.model)
    p2 = run_search("P2", diamond_graph, "S", "G", risk=risk, config=configs.model)
    assert p1.found and p2.found
    assert "Y--G" not in p1.segment_path
    assert "Y--G" not in p2.segment_path
    assert p1.node_path == ("S", "X", "G")
    for edge_id in p1.edge_path:
        assert math.isfinite(risk_aware_edge_cost(diamond_graph.edge(edge_id), risk, configs.model.lam))
    # Baselines ignore closure reports by design.
    b1 = run_search("B1", diamond_graph, "S", "G")
    assert b1.node_path == ("S", "Y", "G")


def test_t4_no_risk_route_when_all_routes_closed(diamond_graph, make_report, configs):
    from floodroute.risk import assess_risk

    reports = [
        make_report(edge_id="Y--G", report_time_s=999.0),
        make_report(edge_id="S--X", report_time_s=999.0),
        make_report(edge_id="X--G", report_time_s=999.0),
    ]
    risk = assess_risk(reports, 1000.0, configs.model)
    result = run_search("P1", diamond_graph, "S", "G", risk=risk, config=configs.model)
    assert not result.found
    assert result.reason == "no_path"
    assert result.cost is None
    assert result.edge_path == ()


# ---------------------------------------------------------------------------
# T8, T9: cost and heuristic properties
# ---------------------------------------------------------------------------


def test_t8_edge_costs_non_negative_or_infinity(configs, make_model_config, make_report):
    from floodroute.risk import assess_risk

    # Cost function validity checks on the fixture-like shapes.
    rng = random.Random(11)
    graph = _random_geographic_graph(rng)
    risk = _random_risk(rng, graph)
    for lam in (0.0, 0.5, 4.0, 25.0):
        for edge in graph.edges.values():
            value = risk_aware_edge_cost(edge, risk, lam)
            assert value >= 0.0 or math.isinf(value)
            if risk.is_impassable(edge.segment_id):
                assert math.isinf(value)
            else:
                expected = edge.travel_time_s * (1.0 + lam * risk.risk_for(edge.segment_id))
                assert value == pytest.approx(expected)
    # Lambda = 0 means risk adds no cost.
    report = make_report(edge_id="Y--G", report_time_s=990.0, reliability=0.8)
    zero_lam = assess_risk([report], 1000.0, make_model_config(lam=0.0))
    assert risk_aware_edge_cost(graph.edge(next(iter(graph.edges))), zero_lam, 0.0) >= 0.0
    # Invalid weights / risks are rejected.
    with pytest.raises(ValueError):
        risk_aware_edge_cost(graph.edge(next(iter(graph.edges))), risk, -1.0)
    with pytest.raises(ValueError):
        make_cost_function("P1", risk=None, config=configs.model)
    with pytest.raises(ValueError):
        run_search("P1", graph, "N0", "N1", risk=None, config=configs.model)
    with pytest.raises(ValueError):
        run_search("B9", graph, "N0", "N1")


def test_t9_heuristic_admissible_and_consistent_random_graphs():
    rng = random.Random(1234)
    for _ in range(15):
        graph = _random_geographic_graph(rng)
        node_ids = sorted(graph.nodes)
        goal = rng.choice(node_ids)
        h = straight_line_heuristic(graph, goal)
        assert h(goal) == 0.0
        for node_id in node_ids:
            assert h(node_id) >= 0.0
        # Consistency against travel-time costs (and therefore risk-aware costs).
        for edge in graph.edges.values():
            c = edge.travel_time_s
            assert h(edge.u) <= c + h(edge.v) + 1e-9
        # Admissibility: h(v) never exceeds optimal remaining travel time.
        for node_id in node_ids:
            opt = run_search("B0", graph, node_id, goal)
            if opt.found:
                assert h(node_id) <= opt.cost + 1e-9


def test_t9_heuristic_consistent_with_random_risk_aware_costs(make_model_config):
    rng = random.Random(99)
    config = make_model_config(lam=4.0)
    for _ in range(10):
        graph = _random_geographic_graph(rng)
        risk = _random_risk(rng, graph)
        goal = rng.choice(sorted(graph.nodes))
        h = straight_line_heuristic(graph, goal)
        for edge in graph.edges.values():
            c = risk_aware_edge_cost(edge, risk, config.lam)
            if math.isinf(c):
                continue
            assert h(edge.u) <= c + h(edge.v) + 1e-9


def test_heuristic_rejects_unknown_goal(diamond_graph):
    with pytest.raises(ValueError):
        straight_line_heuristic(diamond_graph, "missing")


def test_risk_aware_cost_rejects_out_of_range_risk(diamond_graph, configs):
    bad = RiskAssessment(
        decision_time_s=0.0,
        edges=MappingProxyType(
            {
                "S--Y": EdgeRisk("S--Y", 1.5, False, "bad", (), "bad risk"),
            }
        ),
        conflicts=(),
        stale_report_ids=(),
        ignored_future_report_ids=(),
        considered_report_ids=(),
        tau_s=300.0,
    )
    with pytest.raises(ValueError):
        risk_aware_edge_cost(diamond_graph.edge("e-S-Y"), bad, 4.0)


# ---------------------------------------------------------------------------
# T13: graph validation
# ---------------------------------------------------------------------------


def test_t13_valid_minimal_graph_builds(configs):
    result = build_graph_from_data(_minimal_graph_data(), configs.speed_table)
    assert result.summary.node_count == 3
    assert result.summary.edge_count == 2
    assert result.summary.component_count == 1
    assert result.summary.v_max_mps == configs.speed_table.v_max_mps


def test_t13_graph_validation_rejects_bad_crs(configs):
    data = _minimal_graph_data()
    data["crs"] = "EPSG:3857"
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("crs must be EPSG:4326" in err for err in excinfo.value.errors)


def test_t13_graph_validation_duplicates_and_self_loops(configs):
    data = _minimal_graph_data()
    data["nodes"].append({"id": "N1", "lat": 5.6, "lon": -0.2})
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("duplicate node id" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["edges"].append(copy.deepcopy(data["edges"][0]))
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("duplicate edge id" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["edges"].append({"id": "e-self", "u": "N1", "v": "N1", "length_m": 10.0, "road_class": "residential"})
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("self-loop" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["edges"].append({"id": "e-duplicate-direction", "u": "N1", "v": "N2", "length_m": 150.0, "road_class": "residential"})
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("duplicate directed edge" in err for err in excinfo.value.errors)


def test_t13_graph_validation_lengths_and_classes(configs):
    for bad_length, fragment in ((0.0, "length_m"), (-5.0, "length_m"), ("abc", "length_m"), (None, "length_m")):
        data = _minimal_graph_data()
        data["edges"][0]["length_m"] = bad_length
        with pytest.raises(GraphValidationError) as excinfo:
            build_graph_from_data(data, configs.speed_table)
        assert any(fragment in err for err in excinfo.value.errors)

    # Shorter than straight-line distance between endpoints (~111 m here).
    data = _minimal_graph_data()
    data["edges"][0]["length_m"] = 10.0
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("straight-line" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["edges"][0]["road_class"] = "motorway"
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("unsupported/unknown road_class" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["edges"].append(
        {"id": "e-rev", "u": "N2", "v": "N1", "length_m": 150.0, "road_class": "residential"}
    )
    data["edges"][0]["road_class"] = "primary"
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("inconsistent road_class" in err for err in excinfo.value.errors)


def test_t13_graph_validation_missing_fields_and_unknown_endpoints(configs):
    data = _minimal_graph_data()
    del data["edges"][0]["road_class"]
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("missing road_class" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["edges"][0]["v"] = "NOPE"
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("unknown endpoint" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    data["nodes"][0]["lat"] = 95.0
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("lat/lon out of range" in err for err in excinfo.value.errors)

    data = _minimal_graph_data()
    del data["nodes"][0]["lat"]
    with pytest.raises(GraphValidationError) as excinfo:
        build_graph_from_data(data, configs.speed_table)
    assert any("lat and lon" in err for err in excinfo.value.errors)

    with pytest.raises(GraphValidationError):
        build_graph_from_data({"graph_id": "x"}, configs.speed_table)


def test_t13_disconnected_component_is_pruned_and_reported(configs):
    data = _minimal_graph_data()
    data["nodes"].extend(
        [
            {"id": "N9", "lat": 5.6200, "lon": -0.2200},
            {"id": "N10", "lat": 5.6210, "lon": -0.2200},
        ]
    )
    data["edges"].append({"id": "e-island", "u": "N9", "v": "N10", "length_m": 150.0, "road_class": "residential"})
    pruned = build_graph_from_data(data, configs.speed_table)
    assert pruned.summary.original_node_count == 5
    assert pruned.summary.node_count == 3
    assert pruned.summary.original_component_count == 2
    assert pruned.summary.component_count == 1
    assert pruned.summary.pruned_node_count == 2
    assert pruned.summary.pruned_edge_count == 1
    assert pruned.pruned_node_ids == ("N10", "N9")
    assert pruned.pruned_edge_ids == ("e-island",)
    assert set(pruned.graph.nodes) == {"N1", "N2", "N3"}

    kept = build_graph_from_data(data, configs.speed_table, prune_disconnected=False)
    assert kept.summary.node_count == 5
    assert kept.summary.component_count == 2
    assert kept.pruned_node_ids == ()
    assert len(weak_components(kept.graph)) == 2


def test_t13_synthetic_fixture_passes_all_validation(configs, fixture_graph_result):
    assert fixture_graph_result.summary.original_component_count == 1
    assert fixture_graph_result.pruned_node_ids == ()
    # Re-running the loader yields identical summaries.
    again = build_graph_from_data(
        {
            "graph_id": fixture_graph_result.graph.graph_id,
            "version": fixture_graph_result.graph.version,
            "crs": "EPSG:4326",
            "nodes": [
                {"id": n.id, "lat": n.lat, "lon": n.lon}
                for n in fixture_graph_result.graph.nodes.values()
            ],
            "edges": [
                {
                    "id": e.id,
                    "u": e.u,
                    "v": e.v,
                    "length_m": e.length_m,
                    "road_class": e.road_class,
                }
                for e in fixture_graph_result.graph.edges.values()
            ],
        },
        configs.speed_table,
    )
    assert again.summary.edge_count == fixture_graph_result.summary.edge_count
    assert again.summary.node_count == fixture_graph_result.summary.node_count
