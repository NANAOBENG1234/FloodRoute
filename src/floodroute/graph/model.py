"""Read-only directed road graph and spatial helpers for FloodRoute."""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Iterable, Mapping

EARTH_RADIUS_M = 6_371_008.8


def canonical_segment_id(u: str, v: str) -> str:
    """Return the undirected physical-road identifier for a node pair."""
    a, b = sorted((u, v))
    return f"{a}--{b}"


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres between two WGS84 points."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    h = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    h = min(1.0, max(0.0, h))
    return 2.0 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


@dataclass(frozen=True, slots=True)
class Node:
    id: str
    lat: float
    lon: float


@dataclass(frozen=True, slots=True)
class Edge:
    """A directed road edge.

    ``segment_id`` identifies the physical road segment shared by the two
    travel directions.  Closure reports and flood ground truth refer to the
    segment, because a flooded road is impassable in both directions.
    """

    id: str
    segment_id: str
    u: str
    v: str
    length_m: float
    road_class: str
    travel_time_s: float
    geometry: tuple[tuple[float, float], ...] = ()


class Graph:
    """Immutable directed road graph.

    The graph is constructed once and never mutated (the proposal requires a
    read-only graph during a case).
    """

    __slots__ = ("_graph_id", "_version", "_nodes", "_edges", "_adjacency", "_v_max_mps", "_segments")

    def __init__(
        self,
        graph_id: str,
        version: str,
        nodes: Iterable[Node],
        edges: Iterable[Edge],
        v_max_mps: float,
    ) -> None:
        node_map = {node.id: node for node in nodes}
        edge_list = list(edges)
        edge_map: dict[str, Edge] = {}
        adjacency: dict[str, list[Edge]] = {node_id: [] for node_id in node_map}
        segments: dict[str, list[str]] = {}
        for edge in edge_list:
            if edge.id in edge_map:
                raise ValueError(f"duplicate edge id: {edge.id}")
            if edge.u not in node_map or edge.v not in node_map:
                raise ValueError(f"edge {edge.id} references an unknown node")
            if edge.u == edge.v:
                raise ValueError(f"edge {edge.id} is a self-loop")
            if not math.isfinite(edge.length_m) or edge.length_m <= 0:
                raise ValueError(f"edge {edge.id} has an invalid length")
            if not math.isfinite(edge.travel_time_s) or edge.travel_time_s <= 0:
                raise ValueError(f"edge {edge.id} has an invalid travel time")
            edge_map[edge.id] = edge
            adjacency[edge.u].append(edge)
            segments.setdefault(edge.segment_id, []).append(edge.id)
        if not node_map:
            raise ValueError("graph must contain at least one node")
        if not edge_map:
            raise ValueError("graph must contain at least one edge")
        if not math.isfinite(v_max_mps) or v_max_mps <= 0:
            raise ValueError("v_max_mps must be finite and > 0")
        self._graph_id = graph_id
        self._version = version
        self._nodes = MappingProxyType(node_map)
        self._edges = MappingProxyType(edge_map)
        self._adjacency = MappingProxyType(
            {node_id: tuple(sorted(edge_list, key=lambda e: e.id)) for node_id, edge_list in adjacency.items()}
        )
        self._segments = MappingProxyType({key: tuple(sorted(value)) for key, value in segments.items()})
        self._v_max_mps = float(v_max_mps)

    @property
    def graph_id(self) -> str:
        return self._graph_id

    @property
    def version(self) -> str:
        return self._version

    @property
    def nodes(self) -> Mapping[str, Node]:
        return self._nodes

    @property
    def edges(self) -> Mapping[str, Edge]:
        return self._edges

    @property
    def v_max_mps(self) -> float:
        return self._v_max_mps

    def has_node(self, node_id: str) -> bool:
        return node_id in self._nodes

    def outgoing(self, node_id: str) -> tuple[Edge, ...]:
        return self._adjacency.get(node_id, ())

    def edge(self, edge_id: str) -> Edge:
        return self._edges[edge_id]

    def segment_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._segments))

    def directed_edges_for_segment(self, segment_id: str) -> tuple[str, ...]:
        return self._segments.get(segment_id, ())

    def nearest_node(self, lat: float, lon: float) -> tuple[str, float]:
        """Return ``(node_id, distance_m)`` for the nearest node.

        Ties are broken by lower node identifier so snapping is deterministic.
        """
        if not self._nodes:
            raise ValueError("graph has no nodes")
        best_id: str | None = None
        best_dist = math.inf
        for node in self._nodes.values():
            dist = haversine_m(lat, lon, node.lat, node.lon)
            if dist < best_dist - 1e-12 or (
                abs(dist - best_dist) <= 1e-12 and (best_id is None or node.id < best_id)
            ):
                best_id = node.id
                best_dist = dist
        assert best_id is not None
        return best_id, best_dist


def weak_components(graph: Graph) -> list[tuple[str, ...]]:
    """Undirected connected components of the directed graph, deterministically sorted."""
    neighbours: dict[str, set[str]] = {node_id: set() for node_id in graph.nodes}
    for edge in graph.edges.values():
        neighbours[edge.u].add(edge.v)
        neighbours[edge.v].add(edge.u)
    visited: set[str] = set()
    components: list[tuple[str, ...]] = []
    for start in sorted(graph.nodes):
        if start in visited:
            continue
        stack = [start]
        visited.add(start)
        members: list[str] = []
        while stack:
            current = stack.pop()
            members.append(current)
            for nxt in sorted(neighbours[current]):
                if nxt not in visited:
                    visited.add(nxt)
                    stack.append(nxt)
        components.append(tuple(sorted(members)))
    components.sort(key=lambda comp: (-len(comp), comp))
    return components
