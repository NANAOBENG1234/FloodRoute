"""Simulated responder units and deterministic unit-and-route selection."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

from floodroute.config import ModelConfig
from floodroute.graph.model import Graph
from floodroute.risk import RiskAssessment
from floodroute.search import RouteResult, run_search

UNIT_FIELDS = frozenset({"unit_id", "node_id", "available", "kind"})


class UnitValidationError(ValueError):
    """Raised when a unit/facility data file fails validation."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = tuple(errors)
        super().__init__("unit data validation failed: " + "; ".join(errors))


@dataclass(frozen=True)
class Unit:
    unit_id: str
    node_id: str
    available: bool = True
    kind: str = "responder"


@dataclass(frozen=True)
class Candidate:
    unit: Unit
    route: RouteResult

    @property
    def rank_key(self) -> tuple[float, float, str]:
        assert self.route.cost is not None and self.route.travel_time_s is not None
        return (self.route.cost, self.route.travel_time_s, self.unit.unit_id)

    def summary(self, *, selected: bool = False) -> dict[str, Any]:
        return {
            "unit_id": self.unit.unit_id,
            "start_node": self.unit.node_id,
            "found": self.route.found,
            "cost": self.route.cost,
            "travel_time_s": self.route.travel_time_s,
            "nodes_expanded": self.route.nodes_expanded,
            "node_path": list(self.route.node_path),
            "segment_path": list(self.route.segment_path),
            "selected": selected,
        }


@dataclass(frozen=True)
class SelectionResult:
    method: str
    goal_node: str
    ranked: tuple[Candidate, ...]
    failed: tuple[Candidate, ...]
    unavailable: tuple[Unit, ...]

    @property
    def selected(self) -> Candidate | None:
        return self.ranked[0] if self.ranked else None

    @property
    def nodes_expanded_total(self) -> int:
        return sum(c.route.nodes_expanded for c in self.ranked) + sum(
            c.route.nodes_expanded for c in self.failed
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "goal_node": self.goal_node,
            "ranked": [c.summary(selected=(i == 0)) for i, c in enumerate(self.ranked)],
            "failed": [c.summary() for c in self.failed],
            "unavailable": [u.unit_id for u in self.unavailable],
        }


def build_units_from_data(
    data: Mapping[str, Any], graph: Graph
) -> tuple[Unit, ...]:
    errors: list[str] = []
    if not isinstance(data, Mapping):
        raise UnitValidationError(["unit data must be a JSON object"])
    raw_units = data.get("units")
    if not isinstance(raw_units, list) or not raw_units:
        errors.append("units must be a non-empty list")
        raw_units = []
    seen: set[str] = set()
    units: list[Unit] = []
    for index, raw in enumerate(raw_units):
        label = f"units[{index}]"
        if not isinstance(raw, Mapping):
            errors.append(f"{label} must be an object")
            continue
        unknown = set(raw.keys()) - UNIT_FIELDS
        if unknown:
            errors.append(f"{label}: unknown field(s): {', '.join(sorted(str(k) for k in unknown))}")
            continue
        unit_id = raw.get("unit_id")
        node_id = raw.get("node_id")
        available = raw.get("available", True)
        kind = raw.get("kind", "responder")
        if not isinstance(unit_id, str) or not unit_id.strip():
            errors.append(f"{label}.unit_id must be a non-empty string")
            continue
        if unit_id in seen:
            errors.append(f"duplicate unit_id: {unit_id}")
            continue
        if not isinstance(node_id, str) or not node_id.strip():
            errors.append(f"unit {unit_id}: node_id must be a non-empty string")
            continue
        if node_id not in graph.nodes:
            errors.append(f"unit {unit_id}: node_id {node_id!r} does not exist in graph {graph.graph_id}")
            continue
        if not isinstance(available, bool):
            errors.append(f"unit {unit_id}: available must be true or false")
            continue
        if not isinstance(kind, str) or not kind.strip():
            errors.append(f"unit {unit_id}: kind must be a non-empty string")
            continue
        seen.add(unit_id)
        units.append(Unit(unit_id=unit_id, node_id=node_id, available=available, kind=kind))
    if errors:
        raise UnitValidationError(errors)
    units.sort(key=lambda u: u.unit_id)
    return tuple(units)


def load_units(path: Path | str, graph: Graph) -> tuple[Unit, ...]:
    unit_path = Path(path)
    try:
        text = unit_path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise UnitValidationError([f"unit file not found: {unit_path}"]) from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise UnitValidationError([f"invalid JSON in {unit_path}: {exc}"]) from exc
    if not isinstance(data, Mapping):
        raise UnitValidationError([f"unit file {unit_path} must contain a JSON object"])
    return build_units_from_data(data, graph)


def select_unit(
    graph: Graph,
    units: Iterable[Unit],
    goal_node: str,
    method: str,
    *,
    risk: RiskAssessment | None = None,
    config: ModelConfig | None = None,
) -> SelectionResult:
    """Search from every available unit and rank candidates deterministically.

    Rank order: lower total cost, then lower travel time, then lower unit ID.
    Only available units are searched.  Unavailable units are listed but never
    recommended.
    """
    if goal_node not in graph.nodes:
        raise ValueError(f"unknown goal node: {goal_node!r}")
    all_units = sorted(units, key=lambda u: u.unit_id)
    unavailable = tuple(u for u in all_units if not u.available)
    available = [u for u in all_units if u.available]
    ranked: list[Candidate] = []
    failed: list[Candidate] = []
    for unit in available:
        route = run_search(
            method, graph, unit.node_id, goal_node, risk=risk, config=config
        )
        candidate = Candidate(unit=unit, route=route)
        if route.found:
            ranked.append(candidate)
        else:
            failed.append(candidate)
    ranked.sort(key=lambda c: c.rank_key)
    failed.sort(key=lambda c: c.unit.unit_id)
    return SelectionResult(
        method=method,
        goal_node=goal_node,
        ranked=tuple(ranked),
        failed=tuple(failed),
        unavailable=unavailable,
    )
