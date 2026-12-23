"""Typed, validated configuration for FloodRoute.

All runtime parameters live in versioned JSON files under ``configs/``.  The
defaults are explicitly *untuned* implementation starting values; the proposal
requires lambda and thresholds to be tuned on the development set only.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping


class ConfigError(ValueError):
    """Raised when a configuration file is missing, malformed or inconsistent."""


def default_config_dir() -> Path:
    env = os.environ.get("FLOODROUTE_CONFIG_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2] / "configs"


def _read_json(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ConfigError(f"configuration file not found: {path}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"expected a JSON object in {path}")
    return data


def _number(value: Any, name: str, *, minimum: float | None = None, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigError(f"{name} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise ConfigError(f"{name} must be finite")
    if positive and number <= 0:
        raise ConfigError(f"{name} must be > 0")
    if minimum is not None and number < minimum:
        raise ConfigError(f"{name} must be >= {minimum}")
    return number


def _probability(value: Any, name: str) -> float:
    number = _number(value, name, minimum=0.0)
    if number > 1.0:
        raise ConfigError(f"{name} must be <= 1")
    return number


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{name} must be a non-empty string")
    return value


def _range(value: Any, name: str) -> tuple[float, float]:
    if not isinstance(value, list) or len(value) != 2:
        raise ConfigError(f"{name} must be a two-number range [low, high]")
    low = _number(value[0], f"{name}[0]", minimum=0.0)
    high = _number(value[1], f"{name}[1]", minimum=0.0)
    if low > high:
        raise ConfigError(f"{name} must have low <= high")
    if name.startswith("reliability") and high > 1.0:
        raise ConfigError(f"{name} values must be within [0, 1]")
    return (low, high)


# ---------------------------------------------------------------------------
# Speed table
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SpeedTable:
    version: str
    classes: Mapping[str, float]  # road class -> assumed speed in m/s

    @property
    def v_max_mps(self) -> float:
        return max(self.classes.values())

    def speed_for(self, road_class: str) -> float:
        try:
            return self.classes[road_class]
        except KeyError as exc:
            raise ConfigError(
                f"road class {road_class!r} is not in speed table {self.version}"
            ) from exc


def load_speed_table(path: Path) -> SpeedTable:
    data = _read_json(path)
    version = _text(data.get("version"), "speeds.version")
    classes_raw = data.get("classes")
    if not isinstance(classes_raw, dict) or not classes_raw:
        raise ConfigError("speeds.classes must be a non-empty object")
    classes: dict[str, float] = {}
    for road_class, entry in classes_raw.items():
        _text(road_class, "road class name")
        if not isinstance(entry, dict):
            raise ConfigError(f"speeds.classes[{road_class}] must be an object")
        classes[road_class] = _number(
            entry.get("speed_mps"), f"speeds.classes[{road_class}].speed_mps", positive=True
        )
    return SpeedTable(version=version, classes=MappingProxyType(classes))


# ---------------------------------------------------------------------------
# Model / agent policy configuration
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModelConfig:
    version: str
    lam: float
    cost_threshold_s: float
    snap_distance_m: float
    risk_tau_s: float
    hard_closure_max_age_s: float
    report_stale_after_s: float
    conflict_window_s: float
    max_replans: int


def load_model_config(path: Path) -> ModelConfig:
    data = _read_json(path)
    version = _text(data.get("config_version"), "model.config_version")
    params = data.get("parameters")
    if not isinstance(params, dict):
        raise ConfigError("model.parameters must be an object")
    max_replans_raw = params.get("max_replans")
    if isinstance(max_replans_raw, bool) or not isinstance(max_replans_raw, int) or max_replans_raw < 0:
        raise ConfigError("model.parameters.max_replans must be a non-negative integer")
    hard_age = _number(params.get("hard_closure_max_age_s"), "hard_closure_max_age_s", positive=True)
    stale_after = _number(params.get("report_stale_after_s"), "report_stale_after_s", positive=True)
    if stale_after < hard_age:
        raise ConfigError(
            "report_stale_after_s must be >= hard_closure_max_age_s (a report cannot be stale before it stops being a hard closure)"
        )
    return ModelConfig(
        version=version,
        lam=_number(params.get("lambda"), "lambda", minimum=0.0),
        cost_threshold_s=_number(params.get("cost_threshold_s"), "cost_threshold_s", positive=True),
        snap_distance_m=_number(params.get("snap_distance_m"), "snap_distance_m", positive=True),
        risk_tau_s=_number(params.get("risk_tau_s"), "risk_tau_s", positive=True),
        hard_closure_max_age_s=hard_age,
        report_stale_after_s=stale_after,
        conflict_window_s=_number(params.get("conflict_window_s"), "conflict_window_s", minimum=0.0),
        max_replans=max_replans_raw,
    )


# ---------------------------------------------------------------------------
# Synthetic generator configuration
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ScenarioProfile:
    name: str
    description: str
    intensity: str
    miss_rate: float
    false_positive_rate: float
    conflict_rate: float
    stale_report_rate: float
    delay_max_s: float
    onset_after_dispatch: bool
    onset_min_s: float
    onset_max_s: float


@dataclass(frozen=True)
class GeneratorConfig:
    version: str
    event_window_s: float
    default_decision_time_s: float
    base_closure_prob: Mapping[str, float]
    susceptibility_floor: float
    susceptibility_weight: float
    max_closure_prob: float
    duration_min_s: float
    duration_max_s: float
    reopen_probability: float
    reopen_report_probability: float
    report_delay_min_s: float
    reliability_closed: tuple[float, float]
    reliability_reopened: tuple[float, float]
    reliability_false_positive: tuple[float, float]
    reliability_conflict: tuple[float, float]
    reliability_stale: tuple[float, float]
    stale_min_age_s: float
    stale_max_age_s: float
    conflict_time_offset_s: float
    channels: Mapping[str, tuple[str, ...]]
    profiles: Mapping[str, ScenarioProfile]


def _channels(raw: Any, name: str) -> tuple[str, ...]:
    if not isinstance(raw, list) or not raw:
        raise ConfigError(f"{name} must be a non-empty list of strings")
    values = tuple(_text(item, f"{name}[]") for item in raw)
    return values


def load_generator_config(path: Path) -> GeneratorConfig:
    data = _read_json(path)
    version = _text(data.get("version"), "generator.version")
    intensity_raw = data.get("intensity")
    if not isinstance(intensity_raw, dict) or not intensity_raw:
        raise ConfigError("generator.intensity must be a non-empty object")
    base_probs: dict[str, float] = {}
    for level, entry in intensity_raw.items():
        _text(level, "intensity level")
        if not isinstance(entry, dict):
            raise ConfigError(f"intensity[{level}] must be an object")
        base_probs[level] = _probability(
            entry.get("base_closure_prob"), f"intensity[{level}].base_closure_prob"
        )

    susc = data.get("susceptibility")
    if not isinstance(susc, dict):
        raise ConfigError("generator.susceptibility must be an object")
    duration = data.get("closure_duration_s")
    if not isinstance(duration, dict):
        raise ConfigError("generator.closure_duration_s must be an object")
    rep = data.get("reliability")
    if not isinstance(rep, dict):
        raise ConfigError("generator.reliability must be an object")
    stale_age = data.get("stale_report_age_s")
    if not isinstance(stale_age, dict):
        raise ConfigError("generator.stale_report_age_s must be an object")
    channels_raw = data.get("channels")
    if not isinstance(channels_raw, dict):
        raise ConfigError("generator.channels must be an object")
    channels = MappingProxyType(
        {key: _channels(value, f"channels[{key}]") for key, value in channels_raw.items()}
    )
    for key in ("closed", "reopened", "false_positive", "conflict", "stale"):
        if key not in channels:
            raise ConfigError(f"generator.channels is missing {key!r}")

    profiles_raw = data.get("profiles")
    if not isinstance(profiles_raw, dict) or not profiles_raw:
        raise ConfigError("generator.profiles must be a non-empty object")
    profiles: dict[str, ScenarioProfile] = {}
    for name, entry in profiles_raw.items():
        _text(name, "profile name")
        if not isinstance(entry, dict):
            raise ConfigError(f"profile {name} must be an object")
        intensity = _text(entry.get("intensity"), f"profile[{name}].intensity")
        if intensity not in base_probs:
            raise ConfigError(f"profile[{name}].intensity references unknown level {intensity!r}")
        onset = entry.get("onset_after_dispatch")
        if not isinstance(onset, bool):
            raise ConfigError(f"profile[{name}].onset_after_dispatch must be true or false")
        onset_min = _number(entry.get("onset_min_s"), f"profile[{name}].onset_min_s", minimum=0.0)
        onset_max = _number(entry.get("onset_max_s"), f"profile[{name}].onset_max_s", minimum=0.0)
        if onset and onset_min > onset_max:
            raise ConfigError(f"profile[{name}] onset_min_s must be <= onset_max_s")
        profiles[name] = ScenarioProfile(
            name=name,
            description=_text(entry.get("description"), f"profile[{name}].description"),
            intensity=intensity,
            miss_rate=_probability(entry.get("miss_rate"), f"profile[{name}].miss_rate"),
            false_positive_rate=_probability(
                entry.get("false_positive_rate"), f"profile[{name}].false_positive_rate"
            ),
            conflict_rate=_probability(entry.get("conflict_rate"), f"profile[{name}].conflict_rate"),
            stale_report_rate=_probability(
                entry.get("stale_report_rate"), f"profile[{name}].stale_report_rate"
            ),
            delay_max_s=_number(entry.get("delay_max_s"), f"profile[{name}].delay_max_s", minimum=0.0),
            onset_after_dispatch=onset,
            onset_min_s=onset_min,
            onset_max_s=onset_max,
        )

    duration_min = _number(duration.get("min"), "closure_duration_s.min", minimum=0.0)
    duration_max = _number(duration.get("max"), "closure_duration_s.max", minimum=0.0)
    if duration_min > duration_max:
        raise ConfigError("closure_duration_s.min must be <= closure_duration_s.max")
    stale_min = _number(stale_age.get("min"), "stale_report_age_s.min", minimum=0.0)
    stale_max = _number(stale_age.get("max"), "stale_report_age_s.max", minimum=0.0)
    if stale_min > stale_max:
        raise ConfigError("stale_report_age_s.min must be <= stale_report_age_s.max")

    return GeneratorConfig(
        version=version,
        event_window_s=_number(data.get("event_window_s"), "event_window_s", positive=True),
        default_decision_time_s=_number(
            data.get("default_decision_time_s"), "default_decision_time_s", positive=True
        ),
        base_closure_prob=MappingProxyType(base_probs),
        susceptibility_floor=_number(
            susc.get("floor"), "susceptibility.floor", minimum=0.0
        ),
        susceptibility_weight=_number(
            susc.get("weight"), "susceptibility.weight", minimum=0.0
        ),
        max_closure_prob=_probability(data.get("max_closure_prob"), "max_closure_prob"),
        duration_min_s=duration_min,
        duration_max_s=duration_max,
        reopen_probability=_probability(data.get("reopen_probability"), "reopen_probability"),
        reopen_report_probability=_probability(
            data.get("reopen_report_probability"), "reopen_report_probability"
        ),
        report_delay_min_s=_number(
            data.get("report_delay_min_s"), "report_delay_min_s", minimum=0.0
        ),
        reliability_closed=_range(rep.get("closed"), "reliability.closed"),
        reliability_reopened=_range(rep.get("reopened"), "reliability.reopened"),
        reliability_false_positive=_range(
            rep.get("false_positive"), "reliability.false_positive"
        ),
        reliability_conflict=_range(rep.get("conflict"), "reliability.conflict"),
        reliability_stale=_range(rep.get("stale"), "reliability.stale"),
        stale_min_age_s=stale_min,
        stale_max_age_s=stale_max,
        conflict_time_offset_s=_number(
            data.get("conflict_time_offset_s"), "conflict_time_offset_s", minimum=0.0
        ),
        channels=channels,
        profiles=MappingProxyType(profiles),
    )


@dataclass(frozen=True)
class ConfigBundle:
    speed_table: SpeedTable
    model: ModelConfig
    generator: GeneratorConfig


def load_configs(config_dir: Path | str | None = None) -> ConfigBundle:
    directory = Path(config_dir) if config_dir is not None else default_config_dir()
    return ConfigBundle(
        speed_table=load_speed_table(directory / "speeds.json"),
        model=load_model_config(directory / "model.json"),
        generator=load_generator_config(directory / "generator.json"),
    )
