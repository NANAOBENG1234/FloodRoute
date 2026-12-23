"""Shared pytest fixtures for the FloodRoute test suite.

All graph fixtures are synthetic.  Nothing here contacts the network.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest

from floodroute.config import ConfigBundle, load_configs
from floodroute.generator import load_susceptibility
from floodroute.graph.loader import GraphLoadResult, build_graph_from_data, load_graph
from floodroute.graph.model import Graph
from floodroute.reports import ClosureReport
from floodroute.units import Unit, build_units_from_data, load_units

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "data" / "fixtures"


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def configs() -> ConfigBundle:
    return load_configs(ROOT / "configs")


@pytest.fixture(scope="session")
def fixture_graph_result(configs: ConfigBundle) -> GraphLoadResult:
    return load_graph(FIXTURE_DIR / "fixture_graph.json", configs.speed_table)


@pytest.fixture(scope="session")
def fixture_graph(fixture_graph_result: GraphLoadResult) -> Graph:
    return fixture_graph_result.graph


@pytest.fixture(scope="session")
def fixture_units(fixture_graph: Graph) -> tuple[Unit, ...]:
    return load_units(FIXTURE_DIR / "fixture_units.json", fixture_graph)


@pytest.fixture(scope="session")
def fixture_susceptibility():
    return load_susceptibility(FIXTURE_DIR / "fixture_susceptibility.json")


@pytest.fixture()
def make_model_config(configs: ConfigBundle):
    def _make(**overrides):
        return dataclasses.replace(configs.model, **overrides)

    return _make


@pytest.fixture()
def make_report():
    counter = {"n": 0}

    def _make(
        edge_id: str = "A--B",
        status: str = "closed",
        report_time_s: float = 1000.0,
        reliability: float = 0.9,
        report_id: str | None = None,
        channel: str = "simulated_field_report",
    ) -> ClosureReport:
        if report_id is None:
            report_id = f"R-{counter['n']:04d}"
        counter["n"] += 1
        return ClosureReport(
            report_id=report_id,
            edge_id=edge_id,
            status=status,
            report_time_s=report_time_s,
            reliability=reliability,
            channel=channel,
        )

    return _make


def _chain_graph_data() -> dict:
    """A -> B -> C -> D line graph (synthetic), edges ~111 m residential."""
    return {
        "graph_id": "test-chain-0.1.0",
        "version": "test-chain-graph-0.1.0",
        "crs": "EPSG:4326",
        "nodes": [
            {"id": "A", "lat": 5.6000, "lon": -0.2000},
            {"id": "B", "lat": 5.6010, "lon": -0.2000},
            {"id": "C", "lat": 5.6020, "lon": -0.2000},
            {"id": "D", "lat": 5.6030, "lon": -0.2000},
        ],
        "edges": [
            {"id": "e-A-B", "u": "A", "v": "B", "length_m": 120.0, "road_class": "residential"},
            {"id": "e-B-C", "u": "B", "v": "C", "length_m": 120.0, "road_class": "residential"},
            {"id": "e-C-D", "u": "C", "v": "D", "length_m": 120.0, "road_class": "residential"},
            {"id": "e-D-C", "u": "D", "v": "C", "length_m": 120.0, "road_class": "residential"},
            {"id": "e-C-B", "u": "C", "v": "B", "length_m": 120.0, "road_class": "residential"},
            {"id": "e-B-A", "u": "B", "v": "A", "length_m": 120.0, "road_class": "residential"},
        ],
    }


def _diamond_graph_data() -> dict:
    """S -> Y -> G (short primary) and S -> X -> G (longer residential).

    Y and G are ~222 m apart along longitude; the S->Y->G primary route is much
    faster than the residential detour S->X->G.
    """
    return {
        "graph_id": "test-diamond-0.1.0",
        "version": "test-diamond-graph-0.1.0",
        "crs": "EPSG:4326",
        "nodes": [
            {"id": "S", "lat": 5.6000, "lon": -0.2000},
            {"id": "Y", "lat": 5.6000, "lon": -0.1980},
            {"id": "G", "lat": 5.6000, "lon": -0.1960},
            {"id": "X", "lat": 5.6020, "lon": -0.1980},
        ],
        "edges": [
            {"id": "e-S-Y", "u": "S", "v": "Y", "length_m": 230.0, "road_class": "primary"},
            {"id": "e-Y-G", "u": "Y", "v": "G", "length_m": 230.0, "road_class": "primary"},
            {"id": "e-G-Y", "u": "G", "v": "Y", "length_m": 230.0, "road_class": "primary"},
            {"id": "e-Y-S", "u": "Y", "v": "S", "length_m": 230.0, "road_class": "primary"},
            {"id": "e-S-X", "u": "S", "v": "X", "length_m": 320.0, "road_class": "residential"},
            {"id": "e-X-G", "u": "X", "v": "G", "length_m": 320.0, "road_class": "residential"},
            {"id": "e-G-X", "u": "G", "v": "X", "length_m": 320.0, "road_class": "residential"},
            {"id": "e-X-S", "u": "X", "v": "S", "length_m": 320.0, "road_class": "residential"},
        ],
    }


@pytest.fixture()
def chain_graph(configs: ConfigBundle) -> Graph:
    return build_graph_from_data(_chain_graph_data(), configs.speed_table).graph


@pytest.fixture()
def diamond_graph(configs: ConfigBundle) -> Graph:
    return build_graph_from_data(_diamond_graph_data(), configs.speed_table).graph


@pytest.fixture()
def chain_units(chain_graph: Graph) -> tuple[Unit, ...]:
    return build_units_from_data(
        {"units": [{"unit_id": "U1", "node_id": "A", "available": True, "kind": "responder"}]},
        chain_graph,
    )


@pytest.fixture()
def diamond_units(diamond_graph: Graph) -> tuple[Unit, ...]:
    return build_units_from_data(
        {"units": [{"unit_id": "U1", "node_id": "S", "available": True, "kind": "responder"}]},
        diamond_graph,
    )
