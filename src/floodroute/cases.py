"""Case manifests: frozen incident locations, scenario profiles, and seeds.

The final evaluation requires a frozen 200-case test set (40 incident locations
x 5 scenarios S1-S5) and a 100-case development set with disjoint seeds.  The
repository currently has no real OSM extract or real incident locations, so
only a small synthetic-fixture smoke manifest exists.  This module provides the
schema, strict validation and manifest builders so the frozen sets can be
created once the study area data are available.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

ALLOWED_SPLITS = ("dev", "test", "fixture_smoke")
ALLOWED_CASE_CLASSES = ("normal", "ambiguous", "failure", "unclassified")
ALLOWED_SEVERITIES = ("low", "medium", "high")
REQUIRED_PROFILES = ("S1", "S2", "S3", "S4", "S5")
CASE_FIELDS = frozenset(
    {
        "case_id",
        "split",
        "location_id",
        "profile",
        "seed",
        "lat",
        "lon",
        "decision_time_s",
        "case_class",
        "severity",
        "purpose",
    }
)


class ManifestError(ValueError):
    """Raised when a case manifest is malformed or violates the split rules."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = tuple(errors)
        super().__init__("case manifest validation failed: " + "; ".join(errors))


@dataclass(frozen=True)
class CaseDefinition:
    case_id: str
    split: str
    location_id: str
    profile: str
    seed: int
    lat: float
    lon: float
    decision_time_s: float | None = None
    case_class: str = "unclassified"
    severity: str = "medium"
    purpose: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "split": self.split,
            "location_id": self.location_id,
            "profile": self.profile,
            "seed": self.seed,
            "lat": self.lat,
            "lon": self.lon,
            "decision_time_s": self.decision_time_s,
            "case_class": self.case_class,
            "severity": self.severity,
            "purpose": self.purpose,
        }


@dataclass(frozen=True)
class CaseManifest:
    manifest_id: str
    status: str
    frozen: bool
    description: str
    generator_version: str
    graph_id: str
    cases: tuple[CaseDefinition, ...]

    def by_id(self, case_id: str) -> CaseDefinition:
        for case in self.cases:
            if case.case_id == case_id:
                return case
        raise KeyError(case_id)

    def to_dict(self) -> dict[str, Any]:
        return {
            "manifest_id": self.manifest_id,
            "status": self.status,
            "frozen": self.frozen,
            "description": self.description,
            "generator_version": self.generator_version,
            "graph_id": self.graph_id,
            "cases": [case.to_dict() for case in self.cases],
        }


def _is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def validate_manifest_data(data: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, Mapping):
        return ["manifest must be a JSON object"]
    for field in ("manifest_id", "status", "description", "generator_version", "graph_id"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} must be a non-empty string")
    if not isinstance(data.get("frozen"), bool):
        errors.append("frozen must be true or false")
    raw_cases = data.get("cases")
    if not isinstance(raw_cases, list) or not raw_cases:
        errors.append("cases must be a non-empty list")
        return errors
    seen_ids: set[str] = set()
    split_seeds: dict[str, set[int]] = {}
    for index, raw in enumerate(raw_cases):
        label = f"cases[{index}]"
        if not isinstance(raw, Mapping):
            errors.append(f"{label} must be an object")
            continue
        unknown = set(raw.keys()) - CASE_FIELDS
        if unknown:
            errors.append(f"{label}: unknown field(s): {', '.join(sorted(str(k) for k in unknown))}")
        case_id = raw.get("case_id")
        if not isinstance(case_id, str) or not case_id.strip():
            errors.append(f"{label}: case_id must be a non-empty string")
        elif case_id in seen_ids:
            errors.append(f"duplicate case_id: {case_id}")
        else:
            seen_ids.add(case_id)
        split = raw.get("split")
        if split not in ALLOWED_SPLITS:
            errors.append(f"{label}: split must be one of {ALLOWED_SPLITS}")
        location_id = raw.get("location_id")
        if not isinstance(location_id, str) or not location_id.strip():
            errors.append(f"{label}: location_id must be a non-empty string")
        profile = raw.get("profile")
        if not isinstance(profile, str) or not profile.strip():
            errors.append(f"{label}: profile must be a non-empty string")
        seed = raw.get("seed")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            errors.append(f"{label}: seed must be a non-negative integer")
        else:
            if isinstance(split, str):
                split_seeds.setdefault(split, set()).add(seed)
        lat, lon = raw.get("lat"), raw.get("lon")
        if not _is_number(lat) or not (-90.0 <= float(lat) <= 90.0):
            errors.append(f"{label}: lat must be a finite number in [-90, 90]")
        if not _is_number(lon) or not (-180.0 <= float(lon) <= 180.0):
            errors.append(f"{label}: lon must be a finite number in [-180, 180]")
        dt = raw.get("decision_time_s")
        if dt is not None and (not _is_number(dt) or float(dt) <= 0.0):
            errors.append(f"{label}: decision_time_s must be a positive number or null")
        case_class = raw.get("case_class", "unclassified")
        if case_class not in ALLOWED_CASE_CLASSES:
            errors.append(f"{label}: case_class must be one of {ALLOWED_CASE_CLASSES}")
        severity = raw.get("severity", "medium")
        if severity not in ALLOWED_SEVERITIES:
            errors.append(f"{label}: severity must be one of {ALLOWED_SEVERITIES}")
        purpose = raw.get("purpose", "")
        if not isinstance(purpose, str):
            errors.append(f"{label}: purpose must be a string")

    # Seed disjointness between splits (development vs test, etc.).
    splits = sorted(split_seeds)
    for i, left in enumerate(splits):
        for right in splits[i + 1 :]:
            overlap = sorted(split_seeds[left] & split_seeds[right])
            if overlap:
                sample = ", ".join(str(s) for s in overlap[:5])
                errors.append(
                    f"seed overlap between split {left!r} and {right!r}: {sample}"
                    + (" ..." if len(overlap) > 5 else "")
                )
    return errors


def parse_manifest(data: Mapping[str, Any]) -> CaseManifest:
    errors = validate_manifest_data(data)
    if errors:
        raise ManifestError(errors)
    cases = tuple(
        CaseDefinition(
            case_id=raw["case_id"],
            split=raw["split"],
            location_id=raw["location_id"],
            profile=raw["profile"],
            seed=int(raw["seed"]),
            lat=float(raw["lat"]),
            lon=float(raw["lon"]),
            decision_time_s=(
                float(raw["decision_time_s"]) if raw.get("decision_time_s") is not None else None
            ),
            case_class=raw.get("case_class", "unclassified"),
            severity=raw.get("severity", "medium"),
            purpose=raw.get("purpose", ""),
        )
        for raw in data["cases"]
    )
    return CaseManifest(
        manifest_id=str(data["manifest_id"]),
        status=str(data["status"]),
        frozen=bool(data["frozen"]),
        description=str(data["description"]),
        generator_version=str(data["generator_version"]),
        graph_id=str(data["graph_id"]),
        cases=cases,
    )


def load_manifest(path: Path | str) -> CaseManifest:
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ManifestError([f"manifest file not found: {source}"]) from exc
    except json.JSONDecodeError as exc:
        raise ManifestError([f"invalid JSON in {source}: {exc}"]) from exc
    if not isinstance(data, Mapping):
        raise ManifestError([f"manifest file {source} must contain a JSON object"])
    return parse_manifest(data)


def write_manifest(path: Path | str, manifest: CaseManifest) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(manifest.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def validate_manifest_profiles(manifest: CaseManifest, profiles: Iterable[str]) -> list[str]:
    allowed = set(profiles)
    errors: list[str] = []
    for case in manifest.cases:
        if case.profile not in allowed:
            errors.append(f"case {case.case_id}: unknown profile {case.profile!r}")
    return errors


def check_frozen_test_set(manifest: CaseManifest, generator_profiles: Iterable[str]) -> list[str]:
    """Validate the handbook's frozen test-set shape (40 locations x 5 scenarios)."""
    errors: list[str] = []
    if not manifest.frozen:
        errors.append("frozen flag is not true")
    test_cases = [case for case in manifest.cases if case.split == "test"]
    if len(test_cases) != 200:
        errors.append(f"expected 200 test cases, found {len(test_cases)}")
    locations = {case.location_id for case in test_cases}
    if len(locations) != 40:
        errors.append(f"expected 40 distinct test incident locations, found {len(locations)}")
    profiles = set(generator_profiles)
    required = profiles & set(REQUIRED_PROFILES)
    for profile in sorted(required):
        count = sum(1 for case in test_cases if case.profile == profile)
        if count != len(locations):
            errors.append(
                f"profile {profile}: expected {len(locations)} test cases (one per location), found {count}"
            )
    other_splits = [case for case in manifest.cases if case.split != "test"]
    if other_splits:
        errors.append(
            f"frozen test manifest should contain only 'test' split cases; found {len(other_splits)} other case(s)"
        )
    return errors


@dataclass(frozen=True)
class IncidentLocation:
    location_id: str
    lat: float
    lon: float
    note: str = ""


def build_manifest(
    *,
    manifest_id: str,
    status: str,
    description: str,
    frozen: bool,
    generator_version: str,
    graph_id: str,
    locations: Sequence[IncidentLocation],
    profiles: Sequence[str],
    split: str,
    seed_start: int,
    seed_step: int = 1,
    decision_time_s: float | None = None,
    case_class: str = "unclassified",
    severity: str = "medium",
) -> CaseManifest:
    """Build a deterministic manifest of ``len(locations) x len(profiles)`` cases.

    Seeds are assigned consecutively from ``seed_start`` with ``seed_step`` so
    development and test builders can be given disjoint seed ranges.
    """
    if split not in ALLOWED_SPLITS:
        raise ManifestError([f"invalid split {split!r}"])
    if seed_start < 0 or seed_step <= 0:
        raise ManifestError(["seed_start must be >= 0 and seed_step > 0"])
    if not locations:
        raise ManifestError(["at least one incident location is required"])
    if not profiles:
        raise ManifestError(["at least one scenario profile is required"])
    cases: list[CaseDefinition] = []
    counter = 0
    for profile in profiles:
        for location in locations:
            cases.append(
                CaseDefinition(
                    case_id=f"{split}-{profile}-{location.location_id}-{counter:04d}",
                    split=split,
                    location_id=location.location_id,
                    profile=profile,
                    seed=seed_start + counter * seed_step,
                    lat=float(location.lat),
                    lon=float(location.lon),
                    decision_time_s=decision_time_s,
                    case_class=case_class,
                    severity=severity,
                    purpose=location.note,
                )
            )
            counter += 1
    manifest = CaseManifest(
        manifest_id=manifest_id,
        status=status,
        frozen=frozen,
        description=description,
        generator_version=generator_version,
        graph_id=graph_id,
        cases=tuple(cases),
    )
    errors = validate_manifest_data(manifest.to_dict())
    if errors:
        raise ManifestError(errors)
    return manifest
