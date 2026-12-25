"""Loader and validation for local, static road-graph JSON files.

This module never performs network access.  It reads a committed/local JSON
graph (for the prototype: the explicitly synthetic fixture graph; for the
study area later: a cached graph derived offline from a static OSM extract),
validates it strictly and returns an immutable :class:`Graph`.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

from floodroute.config import SpeedTable
from floodroute.graph.model import (
    Edge,
    Graph,
    Node,
    canonical_segment_id,
    haversine_m,
    weak_components,
)

REQUIRED_CRS = "EPSG:4326"


class GraphValidationError(ValueError):
    """Raised when a local graph file fails validation."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = tuple(errors)
        super().__init__("graph validation failed: " + "; ".join(errors))


@dataclass(frozen=True)
class GraphSummary:
    graph_id: str
    version: str
    node_count: int
    edge_count: int
    original_node_count: int
    original_edge_count: int
    component_count: int
    original_component_count: int
    pruned_node_count: int
    pruned_edge_count: int
    road_class_counts: Mapping[str, int]
    road_class_share: Mapping[str, float]
    v_max_mps: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "graph_id": self.graph_id,
            "version": self.version,
            "node_count": self.node_count,
            "edge_count": self.edge_count,
            "original_node_count": self.original_node_count,
            "original_edge_count": self.original_edge_count,
            "component_count": self.component_count,
            "original_component_count": self.original_component_count,
            "pruned_node_count": self.pruned_node_count,
            "pruned_edge_count": self.pruned_edge_count,
            "road_class_counts": dict(self.road_class_counts),
            "road_class_share": dict(self.road_class_share),
            "v_max_mps": self.v_max_mps,
        }


@dataclass(frozen=True)
class GraphLoadResult:
    graph: Graph
    summary: GraphSummary
    pruned_node_ids: tuple[str, ...]
    pruned_edge_ids: tuple[str, ...]


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _validate_geometry(raw: Any, name: str, errors: list[str]) -> tuple[tuple[float, float], ...]:
    if raw is None:
        return ()
    if not isinstance(raw, list) or len(raw) < 2:
        errors.append(f"{name}: geometry must be a list of at least two [lat, lon] points")
        return ()
    points: list[tuple[float, float]] = []
    for idx, point in enumerate(raw):
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            errors.append(f"{name}: geometry[{idx}] must be [lat, lon]")
            continue
        lat, lon = point
        if not _is_number(lat) or not _is_number(lon):
            errors.append(f"{name}: geometry[{idx}] coordinates must be finite numbers")
            continue
        if not (-90.0 <= float(lat) <= 90.0) or not (-180.0 <= float(lon) <= 180.0):
            errors.append(f"{name}: geometry[{idx}] coordinates are out of range")
            continue
        points.append((float(lat), float(lon)))
    return tuple(points)


def build_graph_from_data(
    data: Mapping[str, Any],
    speed_table: SpeedTable,
    *,
    prune_disconnected: bool = True,
) -> GraphLoadResult:
    """Validate a local graph document and construct a read-only graph."""
    errors: list[str] = []
    if not isinstance(data, Mapping):
        raise GraphValidationError(["graph document must be a JSON object"])

    graph_id = data.get("graph_id")
    version = data.get("version")
    if not isinstance(graph_id, str) or not graph_id.strip():
        errors.append("graph_id must be a non-empty string")
    if not isinstance(version, str) or not version.strip():
        errors.append("version must be a non-empty string")
    crs = data.get("crs")
    if crs != REQUIRED_CRS:
        errors.append(f"crs must be {REQUIRED_CRS} (got {crs!r})")

    raw_nodes = data.get("nodes")
    raw_edges = data.get("edges")
    if not isinstance(raw_nodes, list) or not raw_nodes:
        errors.append("nodes must be a non-empty list")
        raw_nodes = []
    if not isinstance(raw_edges, list) or not raw_edges:
        errors.append("edges must be a non-empty list")
        raw_edges = []

    nodes: dict[str, Node] = {}
    for idx, raw in enumerate(raw_nodes):
        label = f"nodes[{idx}]"
        if not isinstance(raw, Mapping):
            errors.append(f"{label} must be an object")
            continue
        node_id = raw.get("id")
        if not isinstance(node_id, str) or not node_id.strip():
            errors.append(f"{label}.id must be a non-empty string")
            continue
        if node_id in nodes:
            errors.append(f"duplicate node id: {node_id}")
            continue
        lat, lon = raw.get("lat"), raw.get("lon")
        if not _is_number(lat) or not _is_number(lon):
            errors.append(f"node {node_id}: lat and lon must be finite numbers")
            continue
        if not (-90.0 <= float(lat) <= 90.0) or not (-180.0 <= float(lon) <= 180.0):
            errors.append(f"node {node_id}: lat/lon out of range")
            continue
        nodes[node_id] = Node(id=node_id, lat=float(lat), lon=float(lon))

    edges: dict[str, Edge] = {}
    pair_seen: dict[tuple[str, str], str] = {}
    segment_class: dict[str, str] = {}
    for idx, raw in enumerate(raw_edges):
        label = f"edges[{idx}]"
        if not isinstance(raw, Mapping):
            errors.append(f"{label} must be an object")
            continue
        edge_id = raw.get("id")
        if not isinstance(edge_id, str) or not edge_id.strip():
            errors.append(f"{label}.id must be a non-empty string")
            continue
        if edge_id in edges:
            errors.append(f"duplicate edge id: {edge_id}")
            continue
        u, v = raw.get("u"), raw.get("v")
        if not isinstance(u, str) or not isinstance(v, str):
            errors.append(f"edge {edge_id}: u and v must be node identifiers")
            continue
        if u not in nodes or v not in nodes:
            errors.append(f"edge {edge_id}: unknown endpoint ({u!r} -> {v!r})")
            continue
        if u == v:
            errors.append(f"edge {edge_id}: self-loop ({u}) is not allowed")
            continue
        if (u, v) in pair_seen:
            errors.append(f"duplicate directed edge {u}->{v}: {pair_seen[(u, v)]} and {edge_id}")
            continue
        raw_length = raw.get("length_m")
        if raw_length is None:
            errors.append(f"edge {edge_id}: missing length_m")
            continue
        if not _is_number(raw_length) or float(raw_length) <= 0.0:
            errors.append(f"edge {edge_id}: length_m must be a finite number > 0")
            continue
        road_class = raw.get("road_class")
        if not isinstance(road_class, str) or not road_class.strip():
            errors.append(f"edge {edge_id}: missing road_class")
            continue
        if road_class not in speed_table.classes:
            allowed = ", ".join(sorted(speed_table.classes))
            errors.append(
                f"edge {edge_id}: unsupported/unknown road_class {road_class!r} "
                f"(driveable classes: {allowed})"
            )
            continue
        length_m = float(raw_length)
        straight_line_m = haversine_m(nodes[u].lat, nodes[u].lon, nodes[v].lat, nodes[v].lon)
        # The straight-line A* heuristic is only admissible if every edge is at
        # least as long as the great-circle distance between its endpoints.
        # The small tolerance absorbs rounding and local-projection differences.
        if length_m < straight_line_m * (1.0 - 0.01) - 1.0:
            errors.append(
                f"edge {edge_id}: length_m {length_m:g} is shorter than the straight-line "
                f"distance between {u} and {v} ({straight_line_m:.1f} m); this would break "
                "heuristic admissibility"
            )
            continue
        geometry = _validate_geometry(raw.get("geometry"), f"edge {edge_id}", errors)
        segment_id = canonical_segment_id(u, v)
        previous_class = segment_class.get(segment_id)
        if previous_class is not None and previous_class != road_class:
            errors.append(
                f"segment {segment_id}: inconsistent road_class {previous_class!r} vs {road_class!r}"
            )
            continue
        segment_class[segment_id] = road_class
        travel_time_s = length_m / speed_table.speed_for(road_class)
        edges[edge_id] = Edge(
            id=edge_id,
            segment_id=segment_id,
            u=u,
            v=v,
            length_m=length_m,
            road_class=road_class,
            travel_time_s=travel_time_s,
            geometry=geometry,
        )
        pair_seen[(u, v)] = edge_id

    # A facility list, when embedded in the graph document, is validated here
    # so that unit attachment failures are reported with graph load failures.
    facilities = data.get("facilities", [])
    if facilities is not None and not isinstance(facilities, list):
        errors.append("facilities must be a list when present")

    if errors:
        raise GraphValidationError(errors)

    assert isinstance(graph_id, str) and isinstance(version, str)
    v_max = speed_table.v_max_mps
    original_node_count = len(nodes)
    original_edge_count = len(edges)

    # Weakly connected components (undirected view).
    provisional = Graph(
        graph_id=graph_id,
        version=version,
        nodes=nodes.values(),
        edges=edges.values(),
        v_max_mps=v_max,
    )
    components = weak_components(provisional)
    original_component_count = len(components)
    pruned_nodes: tuple[str, ...] = ()
    pruned_edges: tuple[str, ...] = ()
    if len(components) > 1 and prune_disconnected:
        keep = set(components[0])
        pruned_node_ids = sorted(node_id for node_id in nodes if node_id not in keep)
        pruned_edge_ids = sorted(
            edge_id for edge_id, edge in edges.items() if edge.u not in keep or edge.v not in keep
        )
        for node_id in pruned_node_ids:
            nodes.pop(node_id, None)
        for edge_id in pruned_edge_ids:
            edges.pop(edge_id, None)
        pruned_nodes = tuple(pruned_node_ids)
        pruned_edges = tuple(pruned_edge_ids)
        # Removing nodes can leave an edge referencing a removed node only if the
        # component analysis were wrong; re-validate defensively.
        for edge in edges.values():
            if edge.u not in nodes or edge.v not in nodes:
                raise GraphValidationError([f"internal pruning error for edge {edge.id}"])

    if not nodes or not edges:
        raise GraphValidationError(["graph has no nodes or edges after preprocessing"])

    graph = Graph(
        graph_id=graph_id,
        version=version,
        nodes=nodes.values(),
        edges=edges.values(),
        v_max_mps=v_max,
    )
    class_counts: dict[str, int] = {}
    for edge in graph.edges.values():
        class_counts[edge.road_class] = class_counts.get(edge.road_class, 0) + 1
    ordered_counts = MappingProxyType({key: class_counts[key] for key in sorted(class_counts)})
    total_edges = len(graph.edges)
    share = MappingProxyType(
        {key: count / total_edges for key, count in ordered_counts.items()}
    )
    summary = GraphSummary(
        graph_id=graph.graph_id,
        version=graph.version,
        node_count=len(graph.nodes),
        edge_count=len(graph.edges),
        original_node_count=original_node_count,
        original_edge_count=original_edge_count,
        component_count=len(weak_components(graph)),
        original_component_count=original_component_count,
        pruned_node_count=len(pruned_nodes),
        pruned_edge_count=len(pruned_edges),
        road_class_counts=ordered_counts,
        road_class_share=share,
        v_max_mps=graph.v_max_mps,
    )
    return GraphLoadResult(
        graph=graph, summary=summary, pruned_node_ids=pruned_nodes, pruned_edge_ids=pruned_edges
    )


def load_graph(
    path: Path | str,
    speed_table: SpeedTable,
    *,
    prune_disconnected: bool = True,
) -> GraphLoadResult:
    """Read and validate a local graph JSON file.  No network access is performed."""
    graph_path = Path(path)
    try:
        text = graph_path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise GraphValidationError([f"graph file not found: {graph_path}"]) from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise GraphValidationError([f"invalid JSON in {graph_path}: {exc}"]) from exc
    if not isinstance(data, Mapping):
        raise GraphValidationError([f"graph file {graph_path} must contain a JSON object"])
    return build_graph_from_data(data, speed_table, prune_disconnected=prune_disconnected)
