"""Synthetic flood scenario generator with hidden ground truth.

The generator produces two strictly separated outputs:

* **Hidden ground truth** – closure time intervals per physical road segment,
  returned only through :func:`ground_truth_for_evaluation`.
* **Agent-visible reports** – noisy, delayed, possibly false or conflicting
  closure reports, returned only through :func:`reports_for_agent`.

No agent code receives a :class:`GeneratorOutput`; the agent boundary accepts
only :class:`~floodroute.reports.ClosureReport` objects.

This is a stress-testing tool, not a hydrological model.  See
``docs/DATASHEET_DRAFT.md`` for the disclosed generation rules and parameters.
"""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping, Sequence

from floodroute.config import GeneratorConfig, ScenarioProfile
from floodroute.graph.model import Graph
from floodroute.reports import ClosureReport, filter_reports


@dataclass(frozen=True)
class ClosureInterval:
    segment_id: str
    start_s: float
    end_s: float | None  # None means still closed at the end of the simulation horizon

    def __post_init__(self) -> None:
        if not isinstance(self.segment_id, str) or not self.segment_id.strip():
            raise ValueError("segment_id must be a non-empty string")
        if isinstance(self.start_s, bool) or not isinstance(self.start_s, (int, float)):
            raise ValueError("start_s must be a number")
        if not math.isfinite(float(self.start_s)) or float(self.start_s) < 0.0:
            raise ValueError("start_s must be finite and >= 0")
        if self.end_s is not None:
            if isinstance(self.end_s, bool) or not isinstance(self.end_s, (int, float)):
                raise ValueError("end_s must be a number or None")
            if not math.isfinite(float(self.end_s)) or float(self.end_s) <= float(self.start_s):
                raise ValueError("end_s must be finite and > start_s")

    def is_closed_at(self, time_s: float) -> bool:
        return float(self.start_s) <= time_s and (
            self.end_s is None or time_s < float(self.end_s)
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "segment_id": self.segment_id,
            "start_s": self.start_s,
            "end_s": self.end_s,
        }


@dataclass(frozen=True)
class GeneratorOutput:
    """Private generator result.  Never pass this object to agent code."""

    scenario_id: str
    profile: str
    seed: int
    generator_version: str
    decision_time_s: float
    event_window_s: float
    closure_probabilities: Mapping[str, float]
    _ground_truth: tuple[ClosureInterval, ...]
    _reports: tuple[ClosureReport, ...]

    def to_metadata_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "profile": self.profile,
            "seed": self.seed,
            "generator_version": self.generator_version,
            "decision_time_s": self.decision_time_s,
            "event_window_s": self.event_window_s,
            "closure_probabilities": dict(self.closure_probabilities),
        }


def reports_for_agent(
    output: GeneratorOutput, decision_time_s: float | None = None
) -> tuple[ClosureReport, ...]:
    """Return only the closure reports available to the agent at decision time."""
    t = output.decision_time_s if decision_time_s is None else float(decision_time_s)
    available, _future = filter_reports(output._reports, t)
    return available


def ground_truth_for_evaluation(output: GeneratorOutput) -> tuple[ClosureInterval, ...]:
    """Return the hidden closure timeline for the outcome simulator only."""
    return output._ground_truth


def all_reports(output: GeneratorOutput) -> tuple[ClosureReport, ...]:
    """Return the full report stream (for the trip/replanning simulator)."""
    return output._reports


def is_closed_at(
    ground_truth: Sequence[ClosureInterval], segment_id: str, time_s: float
) -> bool:
    """True when ``segment_id`` is truly closed at ``time_s``."""
    for interval in ground_truth:
        if interval.segment_id == segment_id and interval.is_closed_at(time_s):
            return True
    return False


def susceptibility_from_distance(distance_m: float, scale_m: float = 200.0) -> float:
    """Proxy susceptibility from distance to a mapped drain/waterway.

    ``s = exp(-distance / scale)`` in (0, 1].  This is a documented proxy for
    low-lying ground, not a hydrodynamic model.  The synthetic fixture uses
    hand-assigned susceptibility values instead of real waterway geometry.
    """
    if isinstance(distance_m, bool) or not isinstance(distance_m, (int, float)):
        raise ValueError("distance_m must be a number")
    if not math.isfinite(float(distance_m)) or float(distance_m) < 0.0:
        raise ValueError("distance_m must be finite and >= 0")
    if isinstance(scale_m, bool) or not isinstance(scale_m, (int, float)) or not math.isfinite(float(scale_m)) or float(scale_m) <= 0:
        raise ValueError("scale_m must be finite and > 0")
    return float(math.exp(-float(distance_m) / float(scale_m)))


def load_susceptibility(path: Path | str) -> Mapping[str, float]:
    """Load a local susceptibility proxy file (segment_id -> [0, 1])."""
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"susceptibility file not found: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {source}: {exc}") from exc
    if not isinstance(data, Mapping) or not isinstance(data.get("scores"), Mapping):
        raise ValueError("susceptibility file must be an object with a 'scores' object")
    scores: dict[str, float] = {}
    for segment_id, value in data["scores"].items():
        if not isinstance(segment_id, str) or not segment_id.strip():
            raise ValueError("susceptibility segment ids must be non-empty strings")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"susceptibility for {segment_id!r} must be a number")
        number = float(value)
        if not math.isfinite(number) or number < 0.0 or number > 1.0:
            raise ValueError(f"susceptibility for {segment_id!r} must be in [0, 1]")
        scores[segment_id] = number
    return MappingProxyType(scores)


def closure_probability(intensity: str, susceptibility: float, config: GeneratorConfig) -> float:
    """``p = min(max, base * (floor + weight * susceptibility))``."""
    if intensity not in config.base_closure_prob:
        raise ValueError(f"unknown rainfall intensity {intensity!r}")
    if not math.isfinite(susceptibility) or not 0.0 <= susceptibility <= 1.0:
        raise ValueError("susceptibility must be in [0, 1]")
    base = config.base_closure_prob[intensity]
    p = base * (config.susceptibility_floor + config.susceptibility_weight * susceptibility)
    return min(config.max_closure_prob, max(0.0, p))


def _pick_channel(rng: random.Random, channels: Sequence[str]) -> str:
    return channels[rng.randrange(len(channels))]


def generate_scenario(
    graph: Graph,
    profile_name: str,
    seed: int,
    susceptibility_by_segment: Mapping[str, float],
    config: GeneratorConfig,
    *,
    scenario_id: str | None = None,
    decision_time_s: float | None = None,
) -> GeneratorOutput:
    """Generate one deterministic synthetic scenario.

    Closures are sampled per *physical road segment* (both directions share the
    flooding state), using a seeded RNG.  The full parameter set is disclosed
    in the datasheet draft.
    """
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if profile_name not in config.profiles:
        raise ValueError(f"unknown scenario profile {profile_name!r}")
    profile: ScenarioProfile = config.profiles[profile_name]
    t_decision = config.default_decision_time_s if decision_time_s is None else float(decision_time_s)
    if not math.isfinite(t_decision) or t_decision <= 0.0 or t_decision > config.event_window_s:
        raise ValueError("decision_time_s must be within (0, event_window_s]")
    if profile.delay_max_s < config.report_delay_min_s:
        raise ValueError(f"profile {profile_name}: delay_max_s < report_delay_min_s")

    segments = sorted(graph.segment_ids())
    susceptibility: dict[str, float] = {}
    for segment_id in segments:
        if segment_id not in susceptibility_by_segment:
            raise ValueError(f"missing susceptibility score for segment {segment_id!r}")
        value = float(susceptibility_by_segment[segment_id])
        if not math.isfinite(value) or value < 0.0 or value > 1.0:
            raise ValueError(f"susceptibility for {segment_id!r} must be in [0, 1]")
        susceptibility[segment_id] = value

    rng = random.Random(seed)
    closure_probs = {
        segment_id: closure_probability(profile.intensity, susceptibility[segment_id], config)
        for segment_id in segments
    }

    ground_truth: list[ClosureInterval] = []
    for segment_id in segments:
        if rng.random() < closure_probs[segment_id]:
            if profile.onset_after_dispatch:
                start = t_decision + rng.uniform(profile.onset_min_s, profile.onset_max_s)
            else:
                start = rng.uniform(0.0, t_decision)
            if start > config.event_window_s:
                raise ValueError(
                    f"closure start {start:g}s exceeds event window {config.event_window_s:g}s; "
                    "check generator onset parameters"
                )
            duration = rng.uniform(config.duration_min_s, config.duration_max_s)
            reopens = rng.random() < config.reopen_probability
            end: float | None = start + duration if reopens else None
            ground_truth.append(ClosureInterval(segment_id=segment_id, start_s=start, end_s=end))

    closed_segments = {interval.segment_id for interval in ground_truth}
    reports: list[ClosureReport] = []
    counter = 0

    def add_report(edge_id: str, status: str, time_s: float, reliability: float, category: str) -> ClosureReport:
        nonlocal counter
        report = ClosureReport(
            report_id=f"{profile_name}-{seed}-{counter:04d}",
            edge_id=edge_id,
            status=status,
            report_time_s=max(0.0, time_s),
            reliability=round(min(1.0, max(0.0, reliability)), 4),
            channel=_pick_channel(rng, config.channels[category]),
        )
        counter += 1
        reports.append(report)
        return report

    for interval in sorted(ground_truth, key=lambda item: item.segment_id):
        # True closure report (unless missed).
        closure_report: ClosureReport | None = None
        if rng.random() >= profile.miss_rate:
            delay = rng.uniform(config.report_delay_min_s, profile.delay_max_s)
            reliability = rng.uniform(*config.reliability_closed)
            closure_report = add_report(
                interval.segment_id,
                "closed",
                interval.start_s + delay,
                reliability,
                "closed",
            )
            # Conflicting opposing report close in time to the closure report.
            if profile.conflict_rate > 0.0 and rng.random() < profile.conflict_rate:
                offset = rng.uniform(-config.conflict_time_offset_s, config.conflict_time_offset_s)
                reliability_conflict = rng.uniform(*config.reliability_conflict)
                add_report(
                    interval.segment_id,
                    "reopened",
                    max(0.0, closure_report.report_time_s + offset),
                    reliability_conflict,
                    "conflict",
                )
        # Reopening report for true reopenings (independent of whether closure was reported).
        if interval.end_s is not None and rng.random() < config.reopen_report_probability:
            delay_reopen = rng.uniform(config.report_delay_min_s, profile.delay_max_s)
            reliability_reopen = rng.uniform(*config.reliability_reopened)
            add_report(
                interval.segment_id,
                "reopened",
                interval.end_s + delay_reopen,
                reliability_reopen,
                "reopened",
            )

    # False-positive closure reports on segments that are not truly closed.
    for segment_id in segments:
        if segment_id in closed_segments:
            continue
        if rng.random() < profile.false_positive_rate:
            report_time = rng.uniform(0.0, t_decision)
            reliability = rng.uniform(*config.reliability_false_positive)
            add_report(segment_id, "closed", report_time, reliability, "false_positive")

    # Stale closure reports: old reports from before the event window of interest.
    if profile.stale_report_rate > 0.0:
        for segment_id in segments:
            if rng.random() < profile.stale_report_rate:
                age = rng.uniform(config.stale_min_age_s, config.stale_max_age_s)
                report_time = t_decision - age
                if report_time < 0.0:
                    raise ValueError(
                        "stale report window exceeds decision_time_s; check generator settings"
                    )
                reliability = rng.uniform(*config.reliability_stale)
                add_report(segment_id, "closed", report_time, reliability, "stale")

    truth_sorted = tuple(sorted(ground_truth, key=lambda item: (item.segment_id, item.start_s)))
    reports_sorted = tuple(sorted(reports, key=lambda r: (r.report_time_s, r.report_id)))
    return GeneratorOutput(
        scenario_id=scenario_id or f"{profile_name}-seed{seed}",
        profile=profile_name,
        seed=seed,
        generator_version=config.version,
        decision_time_s=t_decision,
        event_window_s=config.event_window_s,
        closure_probabilities=MappingProxyType(closure_probs),
        _ground_truth=truth_sorted,
        _reports=reports_sorted,
    )


def validate_scenario(output: GeneratorOutput) -> list[str]:
    """Check internal consistency of a generated scenario; returns problems."""
    problems: list[str] = []
    if not isinstance(output, GeneratorOutput):
        return ["output is not a GeneratorOutput"]
    if isinstance(output.seed, bool) or not isinstance(output.seed, int) or output.seed < 0:
        problems.append("seed must be a non-negative integer")
    report_ids = [report.report_id for report in output._reports]
    if len(set(report_ids)) != len(report_ids):
        problems.append("duplicate report ids")
    for interval in output._ground_truth:
        if interval.start_s < 0.0:
            problems.append(f"{interval.segment_id}: negative closure start")
        if interval.start_s > output.event_window_s:
            problems.append(f"{interval.segment_id}: closure start outside event window")
        if interval.end_s is not None and interval.end_s <= interval.start_s:
            problems.append(f"{interval.segment_id}: reopening not after closure")
    for report in output._reports:
        if report.report_time_s < 0.0:
            problems.append(f"{report.report_id}: negative report time")
    return problems
