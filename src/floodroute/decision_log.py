"""Append-only, schema-versioned JSONL decision log.

Every evaluated case/method run appends exactly one record.  Records contain
reproducibility metadata (seed, graph version, generator version, config
version, code version), the agent recommendation or referral, the human
decision, replans, the simulated outcome, and per-case metrics.  The log is a
write-only output for the agent: nothing in this module feeds records back into
agent inputs.

No secrets, credentials or personal data are written.  ``validate_record``
rejects forbidden key names and non-JSON-serializable payloads.
"""

from __future__ import annotations

import json
import os
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator, Mapping

from floodroute import __version__
from floodroute.config import ModelConfig, SpeedTable
from floodroute.engine import TripResult
from floodroute.simulator import Outcome

SCHEMA_VERSION = "floodroute-decision-log/1.0"
RECORD_TYPE = "case_decision"

REQUIRED_FIELDS = (
    "schema_version",
    "record_type",
    "run_id",
    "case_id",
    "case_class",
    "split",
    "method",
    "scenario",
    "graph",
    "config",
    "code",
    "agent_input",
    "decision",
    "human",
    "alert",
    "replans",
    "outcome",
    "metrics",
    "labels",
)

FORBIDDEN_KEY_PARTS = (
    "password",
    "passwd",
    "secret",
    "api_key",
    "apikey",
    "token",
    "email",
    "phone",
    "ground_truth",
    "true_closure",
    "closure_interval",
    "true_closed",
    "real_name",
)

FORBIDDEN_EXACT_KEYS = frozenset({"name", "address", "contact", "credential", "credentials"})


class DecisionLogError(ValueError):
    """Raised when a decision-log record fails schema validation."""


@lru_cache(maxsize=1)
def code_metadata() -> dict[str, Any]:
    """Return package version plus the git commit if git is available locally."""
    commit = "unknown"
    dirty: bool | None = None
    repo_root = Path(__file__).resolve().parents[2]
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--short=12", "HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if completed.returncode == 0 and completed.stdout.strip():
            commit = completed.stdout.strip()
            status = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(repo_root),
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if status.returncode == 0:
                dirty = bool(status.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return {
        "package_version": __version__,
        "commit": commit,
        "worktree_dirty": dirty,
    }


def model_config_metadata(config: ModelConfig) -> dict[str, Any]:
    return {
        "config_version": config.version,
        "parameters": {
            "lambda": config.lam,
            "cost_threshold_s": config.cost_threshold_s,
            "snap_distance_m": config.snap_distance_m,
            "risk_tau_s": config.risk_tau_s,
            "hard_closure_max_age_s": config.hard_closure_max_age_s,
            "report_stale_after_s": config.report_stale_after_s,
            "conflict_window_s": config.conflict_window_s,
            "max_replans": config.max_replans,
        },
    }


def graph_metadata(graph: Any, *, data_label: str, source: str) -> dict[str, Any]:
    return {
        "graph_id": graph.graph_id,
        "graph_version": graph.version,
        "data_label": data_label,
        "source": source,
    }


def _check_forbidden(value: Any, path: str, errors: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, item in value.items():
            if not isinstance(key, str):
                errors.append(f"{path}: non-string key {key!r}")
                continue
            lowered = key.lower()
            if lowered in FORBIDDEN_EXACT_KEYS or any(part in lowered for part in FORBIDDEN_KEY_PARTS):
                errors.append(f"{path}.{key}: forbidden field name (secrets/personal/ground-truth)")
            _check_forbidden(item, f"{path}.{key}", errors)
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _check_forbidden(item, f"{path}[{index}]", errors)


def build_case_record(
    *,
    run_id: str,
    case_id: str,
    case_class: str,
    split: str,
    method: str,
    scenario: Mapping[str, Any],
    graph: Mapping[str, Any],
    config: Mapping[str, Any],
    trip: TripResult,
    outcome: Outcome,
    runtime_s: float,
    data_label: str,
) -> dict[str, Any]:
    """Assemble one JSON-serializable decision-log record from a trip result."""
    effective_decision = trip.effective_recommendation_decision
    decision_payload = (effective_decision or trip.initial_decision).to_dict()
    selected_recommendation = (
        effective_decision.recommendation
        if effective_decision is not None and effective_decision.recommendation is not None
        else None
    )
    alert = trip.alert
    record: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "record_type": RECORD_TYPE,
        "run_id": run_id,
        "case_id": case_id,
        "case_class": case_class,
        "split": split,
        "method": method,
        "scenario": dict(scenario),
        "graph": dict(graph),
        "config": dict(config),
        "code": code_metadata(),
        "agent_input": {
            "incident": (
                trip.events[0].details.get("distress_report") if trip.events else None
            ),
            "reports_available_at_decision": list(trip.reports_available_at_decision),
            "reports_available_count": len(trip.reports_available_at_decision),
        },
        "decision": {
            "status": trip.initial_decision.status,
            "incident_node": trip.initial_decision.incident_node,
            "snap_distance_m": trip.initial_decision.snap_distance_m,
            "reports_considered": list(trip.initial_decision.reports_considered),
            "candidates": [dict(c) for c in trip.initial_decision.candidates],
            "recommendation": (
                selected_recommendation.to_dict() if selected_recommendation else None
            ),
            "referral": (
                trip.referral.to_dict()
                if trip.referral is not None and not trip.human_rejected
                else None
            ),
            "overridden_by_dispatcher": trip.initial_override_decision is not None,
        },
        "human": {
            "initial": (
                trip.initial_human_decision.to_dict() if trip.initial_human_decision else None
            ),
            "replans": [
                {
                    "replan_number": rep.replan_number,
                    "human_decision": (
                        rep.human_decision.to_dict() if rep.human_decision else None
                    ),
                    "effective": rep.human_action_effective,
                }
                for rep in trip.replans
                if rep.human_decision is not None
            ],
        },
        "alert": {
            "drafted": alert is not None,
            "alert": dict(alert) if alert is not None else None,
        },
        "replans": [rep.to_dict() for rep in trip.replans],
        "outcome": outcome.to_dict(),
        "metrics": {
            "safe_arrival": outcome.safe_arrival,
            "travel_time_s": outcome.travel_time_s,
            "travel_time_min": (
                outcome.travel_time_s / 60.0 if outcome.travel_time_s is not None else None
            ),
            "nodes_expanded": trip.nodes_expanded_total,
            "replans": trip.replan_count,
            "runtime_s": runtime_s,
            "abstained": trip.abstained,
            "human_rejected": trip.human_rejected,
            "arrived": outcome.arrived,
        },
        "labels": {
            "simulated": True,
            "non_authoritative": True,
            "data_label": data_label,
            "real_alert_sent": False,
        },
    }
    errors: list[str] = []
    _check_forbidden(record, "$", errors)
    if errors:
        raise DecisionLogError("; ".join(errors))
    return record


def validate_record(record: Any) -> list[str]:
    """Return a list of schema violations (empty when the record is valid)."""
    errors: list[str] = []
    if not isinstance(record, Mapping):
        return ["record must be a JSON object"]
    missing = [field for field in REQUIRED_FIELDS if field not in record]
    if missing:
        errors.append(f"missing required field(s): {', '.join(missing)}")
    if record.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}")
    if record.get("record_type") != RECORD_TYPE:
        errors.append(f"record_type must be {RECORD_TYPE!r}")

    scenario = record.get("scenario")
    if not isinstance(scenario, Mapping):
        errors.append("scenario must be an object")
    else:
        for field in ("profile", "seed", "generator_version", "decision_time_s"):
            if field not in scenario:
                errors.append(f"scenario.{field} is required")

    graph = record.get("graph")
    if not isinstance(graph, Mapping):
        errors.append("graph must be an object")
    else:
        for field in ("graph_id", "graph_version", "data_label", "source"):
            if field not in graph:
                errors.append(f"graph.{field} is required")

    config = record.get("config")
    if not isinstance(config, Mapping):
        errors.append("config must be an object")
    else:
        for field in ("config_version", "parameters"):
            if field not in config:
                errors.append(f"config.{field} is required")

    code = record.get("code")
    if not isinstance(code, Mapping) or "commit" not in code or "package_version" not in code:
        errors.append("code must include package_version and commit")

    decision = record.get("decision")
    if not isinstance(decision, Mapping):
        errors.append("decision must be an object")
    else:
        for field in ("status", "recommendation", "referral"):
            if field not in decision:
                errors.append(f"decision.{field} is required")
        if decision.get("status") not in ("recommend", "abstain"):
            errors.append("decision.status must be 'recommend' or 'abstain'")

    human = record.get("human")
    if not isinstance(human, Mapping) or "initial" not in human:
        errors.append("human.initial is required")

    alert = record.get("alert")
    if not isinstance(alert, Mapping) or not isinstance(alert.get("drafted"), bool):
        errors.append("alert.drafted (boolean) is required")

    if not isinstance(record.get("replans"), list):
        errors.append("replans must be a list")

    outcome = record.get("outcome")
    if not isinstance(outcome, Mapping):
        errors.append("outcome must be an object")
    else:
        for field in ("status", "arrived", "safe_arrival"):
            if field not in outcome:
                errors.append(f"outcome.{field} is required")

    metrics = record.get("metrics")
    if not isinstance(metrics, Mapping):
        errors.append("metrics must be an object")
    else:
        for field in (
            "safe_arrival",
            "nodes_expanded",
            "replans",
            "runtime_s",
            "abstained",
        ):
            if field not in metrics:
                errors.append(f"metrics.{field} is required")

    labels = record.get("labels")
    if not isinstance(labels, Mapping) or labels.get("simulated") is not True:
        errors.append("labels.simulated must be true")

    _check_forbidden(record, "$", errors)
    try:
        json.dumps(record, allow_nan=False)
    except (TypeError, ValueError) as exc:
        errors.append(f"record is not strict-JSON serializable: {exc}")
    return errors


def append_record(path: Path | str, record: Mapping[str, Any]) -> None:
    """Validate and append one record as a single JSONL line (append-only)."""
    errors = validate_record(record)
    if errors:
        raise DecisionLogError("invalid decision-log record: " + "; ".join(errors))
    log_path = Path(path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, allow_nan=False, sort_keys=True)
    with log_path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def read_decision_log(path: Path | str) -> Iterator[dict[str, Any]]:
    """Yield validated records from a JSONL decision log."""
    log_path = Path(path)
    with log_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise DecisionLogError(f"line {line_number}: invalid JSON: {exc}") from exc
            errors = validate_record(record)
            if errors:
                raise DecisionLogError(
                    f"line {line_number}: invalid record: " + "; ".join(errors)
                )
            yield record


def load_decision_log(path: Path | str) -> list[dict[str, Any]]:
    return list(read_decision_log(path))


def make_speed_metadata(speed_table: SpeedTable) -> dict[str, Any]:
    return {
        "speed_table_version": speed_table.version,
        "speeds_mps": dict(speed_table.classes),
    }
