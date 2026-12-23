"""Outcome simulator and evaluation-side ground-truth checks.

Ground truth is consumed **only** here and in the evaluation harness.  Nothing
in this module feeds results back into the agent during a case.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Sequence

from floodroute.generator import ClosureInterval, is_closed_at
from floodroute.graph.model import Graph
from floodroute.units import Unit


@dataclass(frozen=True)
class Traversal:
    """One traversed directed edge and the simulated time spent on it."""

    edge_id: str
    segment_id: str
    from_node: str
    to_node: str
    enter_time_s: float
    exit_time_s: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "edge_id": self.edge_id,
            "segment_id": self.segment_id,
            "from_node": self.from_node,
            "to_node": self.to_node,
            "enter_time_s": self.enter_time_s,
            "exit_time_s": self.exit_time_s,
        }


@dataclass(frozen=True)
class Outcome:
    status: str  # arrived_safe | arrived_unsafe | abstained | mid_trip_abstention | rejected
    arrived: bool
    safe_arrival: bool
    departure_time_s: float | None
    arrival_time_s: float | None
    travel_time_s: float | None
    unsafe_segments: tuple[str, ...]
    traversal_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "arrived": self.arrived,
            "safe_arrival": self.safe_arrival,
            "departure_time_s": self.departure_time_s,
            "arrival_time_s": self.arrival_time_s,
            "travel_time_s": self.travel_time_s,
            "unsafe_segments": list(self.unsafe_segments),
            "traversal_count": self.traversal_count,
        }


def simulate_outcome(
    ground_truth: Sequence[ClosureInterval],
    traversals: Sequence[Traversal],
    *,
    arrived: bool,
    departure_time_s: float,
    final_time_s: float | None,
    rejected: bool = False,
) -> Outcome:
    """Check a completed (or interrupted) trip against hidden ground truth.

    Safe arrival means the unit reached the incident and never *entered* a road
    segment that was truly closed at the simulated entry time.
    """
    unsafe: list[str] = []
    for traversal in traversals:
        if is_closed_at(ground_truth, traversal.segment_id, traversal.enter_time_s):
            if traversal.segment_id not in unsafe:
                unsafe.append(traversal.segment_id)
    unsafe_tuple = tuple(unsafe)
    if not arrived:
        if rejected:
            status = "rejected"
        else:
            status = "mid_trip_abstention" if traversals else "abstained"
        return Outcome(
            status=status,
            arrived=False,
            safe_arrival=False,
            departure_time_s=departure_time_s if traversals else None,
            arrival_time_s=final_time_s if traversals else None,
            travel_time_s=None,
            unsafe_segments=unsafe_tuple,
            traversal_count=len(traversals),
        )
    if final_time_s is None:
        raise ValueError("final_time_s is required when arrived is True")
    travel_time = final_time_s - departure_time_s
    safe = not unsafe_tuple
    return Outcome(
        status="arrived_safe" if safe else "arrived_unsafe",
        arrived=True,
        safe_arrival=safe,
        departure_time_s=departure_time_s,
        arrival_time_s=final_time_s,
        travel_time_s=travel_time,
        unsafe_segments=unsafe_tuple,
        traversal_count=len(traversals),
    )


def has_passable_route_at_dispatch(
    graph: Graph,
    units: Sequence[Unit],
    incident_node: str,
    ground_truth: Sequence[ClosureInterval],
    decision_time_s: float,
) -> bool:
    """True when an available unit can reach the incident avoiding truly closed roads.

    "Truly closed" is evaluated at the dispatch time.  This operationalises
    "cases with no passable route" for the correct-abstention metric.
    """
    if incident_node not in graph.nodes:
        raise ValueError(f"unknown incident node: {incident_node!r}")
    starts = sorted({unit.node_id for unit in units if unit.available and unit.node_id in graph.nodes})
    if not starts:
        return False
    queue: deque[str] = deque()
    visited: set[str] = set()
    for start in starts:
        if start == incident_node:
            return True
        queue.append(start)
        visited.add(start)
    while queue:
        current = queue.popleft()
        for edge in graph.outgoing(current):
            if is_closed_at(ground_truth, edge.segment_id, decision_time_s):
                continue
            if edge.v == incident_node:
                return True
            if edge.v not in visited:
                visited.add(edge.v)
                queue.append(edge.v)
    return False


def truly_closed_segments_at(
    ground_truth: Sequence[ClosureInterval], time_s: float
) -> tuple[str, ...]:
    """Sorted segments truly closed at ``time_s`` (evaluation/debug helper)."""
    return tuple(
        sorted({interval.segment_id for interval in ground_truth if interval.is_closed_at(time_s)})
    )
