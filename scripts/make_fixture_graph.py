"""Build the committed SYNTHETIC fixture graph, units, susceptibility and manifest.

Everything produced by this script is synthetic test scaffolding.  It is NOT
OpenStreetMap data, NOT a real Accra neighbourhood, and NOT a hydrological
model.  The grid coordinates are arbitrary local WGS84 coordinates used only to
exercise the routing pipeline offline.

Usage (from the repository root):

    python scripts/make_fixture_graph.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from floodroute.config import load_configs  # noqa: E402
from floodroute.graph.model import haversine_m  # noqa: E402

FIXTURE_DIR = REPO_ROOT / "data" / "fixtures"
ROWS = "ABCDE"
N_ROWS = 5
N_COLS = 6
BASE_LAT = 5.6000
BASE_LON = -0.2200
STEP_DEG = 0.0025  # synthetic grid spacing (~276 m)
SYNTHETIC_DRAIN_SCALE_M = 250.0
# Synthetic "drain" polyline in (row, col) grid coordinates.  NOT a real drain.
SYNTHETIC_DRAIN_GRID = [
    (0.0, 0.4),
    (1.0, 1.2),
    (2.0, 2.0),
    (3.0, 3.1),
    (4.0, 4.0),
]


def node_id(row: int, col: int) -> str:
    return f"{ROWS[row]}{col}"


def node_coord(row: int, col: int) -> tuple[float, float]:
    return (round(BASE_LAT + row * STEP_DEG, 6), round(BASE_LON + col * STEP_DEG, 6))


def _local_xy(lat: float, lon: float) -> tuple[float, float]:
    lat0 = BASE_LAT + (N_ROWS - 1) * STEP_DEG / 2.0
    lon0 = BASE_LON + (N_COLS - 1) * STEP_DEG / 2.0
    y = (lat - lat0) * 110_540.0
    x = (lon - lon0) * 110_540.0 * math.cos(math.radians(lat0))
    return x, y


def _point_segment_distance(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    length_sq = dx * dx + dy * dy
    if length_sq == 0.0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length_sq))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _drain_xy() -> list[tuple[float, float]]:
    points = []
    for row, col in SYNTHETIC_DRAIN_GRID:
        # interpolate fractional grid coordinates linearly
        lat_f = BASE_LAT + row * STEP_DEG
        lon_f = BASE_LON + col * STEP_DEG
        points.append(_local_xy(lat_f, lon_f))
    return points


def _susceptibility(mid_lat: float, mid_lon: float, drain_xy: list[tuple[float, float]]) -> float:
    px, py = _local_xy(mid_lat, mid_lon)
    best = math.inf
    for (ax, ay), (bx, by) in zip(drain_xy, drain_xy[1:]):
        best = min(best, _point_segment_distance(px, py, ax, ay, bx, by))
    return round(math.exp(-best / SYNTHETIC_DRAIN_SCALE_M), 4)


def build_fixture_graph() -> tuple[dict, dict]:
    nodes = []
    coords: dict[str, tuple[float, float]] = {}
    for row in range(N_ROWS):
        for col in range(N_COLS):
            nid = node_id(row, col)
            lat, lon = node_coord(row, col)
            coords[nid] = (lat, lon)
            nodes.append({"id": nid, "lat": lat, "lon": lon})

    edges = []
    segments = []  # (segment_id, u, v, road_class, length_m, mid_lat, mid_lon)

    def add_segment(u: str, v: str, road_class: str) -> None:
        (lat_u, lon_u), (lat_v, lon_v) = coords[u], coords[v]
        length_m = round(haversine_m(lat_u, lon_u, lat_v, lon_v), 1)
        mid_lat, mid_lon = (lat_u + lat_v) / 2.0, (lon_u + lon_v) / 2.0
        canonical = "--".join(sorted((u, v)))
        segments.append((canonical, u, v, road_class, length_m, mid_lat, mid_lon))
        for a, b, (la, lo), (lb, lbo) in (
            (u, v, (lat_u, lon_u), (lat_v, lon_v)),
            (v, u, (lat_v, lon_v), (lat_u, lon_u)),
        ):
            edges.append(
                {
                    "id": f"e-{a}-{b}",
                    "u": a,
                    "v": b,
                    "length_m": length_m,
                    "road_class": road_class,
                    "geometry": [[la, lo], [lb, lbo]],
                }
            )

    horizontal_classes = {0: "primary", 1: "residential", 2: "secondary", 3: "residential", 4: "secondary"}
    vertical_classes = {0: "tertiary", 1: "residential", 2: "service", 3: "tertiary", 4: "residential", 5: "service"}
    for row in range(N_ROWS):
        for col in range(N_COLS - 1):
            add_segment(node_id(row, col), node_id(row, col + 1), horizontal_classes[row])
    for row in range(N_ROWS - 1):
        for col in range(N_COLS):
            add_segment(node_id(row, col), node_id(row + 1, col), vertical_classes[col])

    drain_xy = _drain_xy()
    susceptibility = {
        canonical: _susceptibility(mid_lat, mid_lon, drain_xy)
        for canonical, _u, _v, _cls, _len, mid_lat, mid_lon in segments
    }

    graph_doc = {
        "graph_id": "fixture-accra-grid-0.1.0",
        "version": "fixture-graph-0.1.0",
        "crs": "EPSG:4326",
        "synthetic": True,
        "not_osm": True,
        "description": (
            "SYNTHETIC 5x6 grid fixture for offline tests and demos. NOT OpenStreetMap data, "
            "NOT real Accra roads, NOT a study-area extract. Coordinates are arbitrary local "
            "WGS84 coordinates near the Gulf of Guinea used only to exercise geometry code."
        ),
        "labels": ["synthetic", "fixture", "not-osm", "not-real-accra"],
        "nodes": nodes,
        "edges": edges,
    }
    susceptibility_doc = {
        "version": "fixture-susceptibility-0.1.0",
        "synthetic": True,
        "description": (
            "SYNTHETIC susceptibility proxy s = exp(-distance_to_synthetic_drain / 250 m). "
            "The 'drain' is an invented diagonal polyline in the fixture grid, not a real waterway."
        ),
        "formula": "s(segment) = exp(-min_distance_m(midpoint, synthetic_drain_polyline) / 250)",
        "scores": dict(sorted(susceptibility.items())),
    }
    return graph_doc, susceptibility_doc


def build_units(graph_doc: dict) -> dict:
    return {
        "version": "fixture-units-0.1.0",
        "synthetic": True,
        "description": (
            "SYNTHETIC responder units on the fixture grid. NOT real emergency stations or hospitals. "
            "U4 is intentionally unavailable to exercise availability filtering."
        ),
        "units": [
            {"unit_id": "U1", "node_id": "A0", "available": True, "kind": "responder"},
            {"unit_id": "U2", "node_id": "E5", "available": True, "kind": "responder"},
            {"unit_id": "U3", "node_id": "C3", "available": True, "kind": "responder"},
            {"unit_id": "U4", "node_id": "E0", "available": False, "kind": "responder"},
        ],
    }


def build_manifest(generator_version: str, graph_version: str) -> dict:
    locations = [
        {"location_id": "L1", "lat": 5.6104, "lon": -0.2097, "note": "near fixture node E4"},
        {"location_id": "L2", "lat": 5.6053, "lon": -0.2096, "note": "near fixture node C4"},
        {
            "location_id": "L3",
            "lat": 5.6008,
            "lon": -0.2077,
            "note": "near fixture node A5 (farther trip for replanning stress profile)",
        },
    ]
    profiles = ["S1", "S2", "S3", "S4", "S5"]
    cases = []
    seed = 1001
    counter = 0
    for profile in profiles:
        profile_locations = [locations[0], locations[2]] if profile == "S4" else [locations[0], locations[1]]
        for location in profile_locations:
            cases.append(
                {
                    "case_id": f"fixture-{profile}-{location['location_id']}",
                    "split": "fixture_smoke",
                    "location_id": location["location_id"],
                    "profile": profile,
                    "seed": seed,
                    "lat": location["lat"],
                    "lon": location["lon"],
                    "decision_time_s": 1200.0,
                    "case_class": "unclassified",
                    "severity": "medium",
                    "purpose": location["note"],
                }
            )
            seed += 1
            counter += 1
    cases.append(
        {
            "case_id": "fixture-failure-offmap",
            "split": "fixture_smoke",
            "location_id": "L_offmap",
            "profile": "S2",
            "seed": 1099,
            "lat": 5.72,
            "lon": -0.05,
            "decision_time_s": 1200.0,
            "case_class": "failure",
            "severity": "high",
            "purpose": "unsnappable incident location far outside the fixture grid",
        }
    )
    return {
        "manifest_id": "fixture-smoke-0.1.0",
        "status": "SYNTHETIC FIXTURE SMOKE CASES ONLY - not the frozen 200-case test set; no OSM data",
        "frozen": False,
        "description": (
            "Small smoke-test manifest for the synthetic grid fixture: 3 fixture incident locations "
            "(S1/S2/S3/S5 use L1 and L2; the replanning stress profile S4 uses L1 and the farther "
            "location L3) plus one unsnappable failure case. Results from this manifest "
            "are smoke tests only and must never be reported as final experimental results."
        ),
        "generator_version": generator_version,
        "graph_id": "fixture-accra-grid-0.1.0",
        "graph_version": graph_version,
        "cases": cases,
    }


def main() -> None:
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    configs = load_configs(REPO_ROOT / "configs")
    graph_doc, susceptibility_doc = build_fixture_graph()
    units_doc = build_units(graph_doc)
    manifest_doc = build_manifest(configs.generator.version, graph_doc["version"])
    for name, doc in (
        ("fixture_graph.json", graph_doc),
        ("fixture_susceptibility.json", susceptibility_doc),
        ("fixture_units.json", units_doc),
        ("fixture_manifest.json", manifest_doc),
    ):
        path = FIXTURE_DIR / name
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(REPO_ROOT)}")
    print(
        f"fixture summary: {len(graph_doc['nodes'])} nodes, {len(graph_doc['edges'])} directed edges, "
        f"{len(susceptibility_doc['scores'])} segments"
    )


if __name__ == "__main__":
    main()
