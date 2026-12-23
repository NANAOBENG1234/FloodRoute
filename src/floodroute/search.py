"""Deterministic graph search: B0 uniform-cost, B1 A*, P1/P2 risk-aware A*.

* B0 (baseline): uniform-cost search (Dijkstra) on travel time, no heuristic,
  no flood-risk information, no replanning.
* B1: A* on travel time with the admissible straight-line heuristic
  ``h(n) = haversine(n, goal) / v_max``.
* P1: A* with the risk-aware edge cost ``c(e) = t(e) * (1 + lambda * r(e))``
  and the same heuristic; no replanning.
* P2: same as P1, plus replanning orchestrated by the agent.

Tie-breaking is deterministic.  B0 orders the frontier by ``(g, node_id)``;
A* orders it by ``(f, h, node_id)`` (lower f, then lower h, then lower node
id).  With a consistent heuristic, closed nodes are never reopened.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from floodroute.config import ModelConfig
from floodroute.graph.model import Edge, Graph, haversine_m
from floodroute.risk import RiskAssessment

METHODS = ("B0", "B1", "P1", "P2")
METHOD_DESCRIPTIONS = {
    "B0": "Uniform-cost search on travel time (no heuristic, no risk, no replanning).",
    "B1": "A* on travel time with admissible straight-line heuristic (no risk, no replanning).",
    "P1": "A* with risk-aware cost and straight-line heuristic (no replanning).",
    "P2": "A* with risk-aware cost, straight-line heuristic and replanning on relevant new reports.",
}
CostFn = Callable[[Edge], float]
HeuristicFn = Callable[[str], float]


@dataclass(frozen=True)
class RouteResult:
    method: str
    found: bool
    node_path: tuple[str, ...]
    edge_path: tuple[str, ...]
    segment_path: tuple[str, ...]
    cost: float | None
    travel_time_s: float | None
    nodes_expanded: int
    frontier_peak: int
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "found": self.found,
            "node_path": list(self.node_path),
            "edge_path": list(self.edge_path),
            "segment_path": list(self.segment_path),
            "cost": self.cost,
            "travel_time_s": self.travel_time_s,
            "nodes_expanded": self.nodes_expanded,
            "frontier_peak": self.frontier_peak,
            "reason": self.reason,
        }


def _validate_cost(value: float, edge: Edge) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"cost function returned a non-number for edge {edge.id!r}")
    cost = float(value)
    if math.isnan(cost) or cost < 0.0:
        raise ValueError(f"edge {edge.id!r} has invalid cost {cost!r} (must be >= 0 or infinity)")
    return cost


def travel_time_cost(edge: Edge) -> float:
    """Travel-time edge cost in seconds."""
    return _validate_cost(edge.travel_time_s, edge)


def risk_aware_edge_cost(edge: Edge, risk: RiskAssessment, lam: float) -> float:
    """Risk-aware cost ``t(e) * (1 + lambda * r(e))``; infinity if reported closed."""
    if isinstance(lam, bool) or not isinstance(lam, (int, float)) or not math.isfinite(float(lam)):
        raise ValueError("lambda must be a finite number")
    if float(lam) < 0.0:
        raise ValueError("lambda must be >= 0")
    if risk.is_impassable(edge.segment_id):
        return math.inf
    r = risk.risk_for(edge.segment_id)
    if not math.isfinite(r) or r < 0.0 or r > 1.0:
        raise ValueError(f"risk for segment {edge.segment_id!r} must be in [0, 1]")
    value = edge.travel_time_s * (1.0 + float(lam) * r)
    return _validate_cost(value, edge)


def make_cost_function(
    method: str,
    *,
    risk: RiskAssessment | None = None,
    config: ModelConfig | None = None,
) -> CostFn:
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}; expected one of {METHODS}")
    if method in ("B0", "B1"):
        return travel_time_cost
    if risk is None or config is None:
        raise ValueError(f"method {method} requires a RiskAssessment and ModelConfig")
    lam = config.lam

    def _cost(edge: Edge) -> float:
        return risk_aware_edge_cost(edge, risk, lam)

    return _cost


def straight_line_heuristic(graph: Graph, goal_node: str) -> HeuristicFn:
    """Admissible h(n) = haversine(n, goal) / v_max."""
    if goal_node not in graph.nodes:
        raise ValueError(f"unknown goal node: {goal_node!r}")
    goal = graph.nodes[goal_node]
    v_max = graph.v_max_mps

    def _h(node_id: str) -> float:
        node = graph.nodes.get(node_id)
        if node is None:
            raise ValueError(f"unknown node in heuristic: {node_id!r}")
        value = haversine_m(node.lat, node.lon, goal.lat, goal.lon) / v_max
        if not math.isfinite(value) or value < 0.0:
            raise ValueError("heuristic must be finite and non-negative")
        return value

    return _h


def _reconstruct(
    graph: Graph,
    start: str,
    goal: str,
    came_from: Mapping[str, tuple[str, Edge]],
) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], float]:
    node_path = [goal]
    edge_path: list[str] = []
    segment_path: list[str] = []
    current = goal
    travel_time = 0.0
    while current != start:
        previous, edge = came_from[current]
        edge_path.append(edge.id)
        segment_path.append(edge.segment_id)
        travel_time += edge.travel_time_s
        node_path.append(previous)
        current = previous
    node_path.reverse()
    edge_path.reverse()
    segment_path.reverse()
    return tuple(node_path), tuple(edge_path), tuple(segment_path), travel_time


def _search(
    graph: Graph,
    start: str,
    goal: str,
    cost_fn: CostFn,
    heuristic_fn: HeuristicFn | None,
    method: str,
) -> RouteResult:
    if start not in graph.nodes:
        raise ValueError(f"unknown start node: {start!r}")
    if goal not in graph.nodes:
        raise ValueError(f"unknown goal node: {goal!r}")
    if start == goal:
        return RouteResult(
            method=method,
            found=True,
            node_path=(start,),
            edge_path=(),
            segment_path=(),
            cost=0.0,
            travel_time_s=0.0,
            nodes_expanded=0,
            frontier_peak=1,
            reason="ok",
        )
    if heuristic_fn is not None:
        h_goal = heuristic_fn(goal)
        if not math.isfinite(h_goal) or h_goal > 1e-9:
            raise ValueError("heuristic must be finite and zero at the goal")

    best_g: dict[str, float] = {start: 0.0}
    came_from: dict[str, tuple[str, Edge]] = {}
    closed: set[str] = set()
    expanded = 0
    frontier_peak = 0

    if heuristic_fn is None:
        # Uniform-cost search: entries are (g, node_id).
        heap: list[tuple[float, str]] = [(0.0, start)]
        while heap:
            frontier_peak = max(frontier_peak, len(heap))
            g, node = heapq.heappop(heap)
            if node in closed or g != best_g.get(node):
                continue
            closed.add(node)
            expanded += 1
            if node == goal:
                node_path, edge_path, segment_path, travel_time = _reconstruct(
                    graph, start, goal, came_from
                )
                return RouteResult(
                    method=method,
                    found=True,
                    node_path=node_path,
                    edge_path=edge_path,
                    segment_path=segment_path,
                    cost=g,
                    travel_time_s=travel_time,
                    nodes_expanded=expanded,
                    frontier_peak=frontier_peak,
                    reason="ok",
                )
            for edge in graph.outgoing(node):
                c = _validate_cost(cost_fn(edge), edge)
                if math.isinf(c):
                    continue
                candidate = g + c
                if candidate < best_g.get(edge.v, math.inf):
                    best_g[edge.v] = candidate
                    came_from[edge.v] = (node, edge)
                    heapq.heappush(heap, (candidate, edge.v))
        return RouteResult(
            method=method,
            found=False,
            node_path=(),
            edge_path=(),
            segment_path=(),
            cost=None,
            travel_time_s=None,
            nodes_expanded=expanded,
            frontier_peak=frontier_peak,
            reason="no_path",
        )

    # A* search: entries are (f, h, node_id, g).  Closed nodes are not reopened
    # because h is consistent (proved in the proposal, Section 14.6).
    h_start = heuristic_fn(start)
    if not math.isfinite(h_start) or h_start < 0.0:
        raise ValueError("heuristic must be finite and non-negative")
    heap_a: list[tuple[float, float, str, float]] = [(h_start, h_start, start, 0.0)]
    while heap_a:
        frontier_peak = max(frontier_peak, len(heap_a))
        f, h_node, node, g = heapq.heappop(heap_a)
        if node in closed or g != best_g.get(node):
            continue
        closed.add(node)
        expanded += 1
        if node == goal:
            node_path, edge_path, segment_path, travel_time = _reconstruct(
                graph, start, goal, came_from
            )
            return RouteResult(
                method=method,
                found=True,
                node_path=node_path,
                edge_path=edge_path,
                segment_path=segment_path,
                cost=g,
                travel_time_s=travel_time,
                nodes_expanded=expanded,
                frontier_peak=frontier_peak,
                reason="ok",
            )
        for edge in graph.outgoing(node):
            if edge.v in closed:
                continue
            c = _validate_cost(cost_fn(edge), edge)
            if math.isinf(c):
                continue
            candidate = g + c
            if candidate < best_g.get(edge.v, math.inf):
                h_next = heuristic_fn(edge.v)
                if not math.isfinite(h_next) or h_next < 0.0:
                    raise ValueError("heuristic must be finite and non-negative")
                best_g[edge.v] = candidate
                came_from[edge.v] = (node, edge)
                heapq.heappush(heap_a, (candidate + h_next, h_next, edge.v, candidate))
    return RouteResult(
        method=method,
        found=False,
        node_path=(),
        edge_path=(),
        segment_path=(),
        cost=None,
        travel_time_s=None,
        nodes_expanded=expanded,
        frontier_peak=frontier_peak,
        reason="no_path",
    )


def run_search(
    method: str,
    graph: Graph,
    start: str,
    goal: str,
    *,
    risk: RiskAssessment | None = None,
    config: ModelConfig | None = None,
) -> RouteResult:
    """Run the search for ``method`` from ``start`` to ``goal``."""
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}; expected one of {METHODS}")
    cost_fn = make_cost_function(method, risk=risk, config=config)
    heuristic_fn: HeuristicFn | None = None
    if method in ("B1", "P1", "P2"):
        heuristic_fn = straight_line_heuristic(graph, goal)
    return _search(graph, start, goal, cost_fn, heuristic_fn, method)
