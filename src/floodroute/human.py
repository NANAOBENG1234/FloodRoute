"""Simulated dispatcher decisions and the simulated alert gate.

No alert is drafted before human confirmation.  Any automated "dispatcher" in
tests, demos or evaluation is an explicitly scripted simulation, never a real
notification channel.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

HUMAN_ACTIONS = ("confirm", "reject", "override")


class HumanDecisionError(ValueError):
    """Raised for an invalid human-dispatcher decision."""


@dataclass(frozen=True)
class HumanDecision:
    action: str
    reason: str | None = None
    override_unit_id: str | None = None

    def __post_init__(self) -> None:
        if self.action not in HUMAN_ACTIONS:
            raise HumanDecisionError(f"action must be one of {HUMAN_ACTIONS}")
        if self.reason is not None and not isinstance(self.reason, str):
            raise HumanDecisionError("reason must be a string or None")
        if self.action == "override":
            if not isinstance(self.override_unit_id, str) or not self.override_unit_id.strip():
                raise HumanDecisionError("override requires a non-empty override_unit_id")
        elif self.override_unit_id is not None:
            raise HumanDecisionError("override_unit_id is only valid for an override decision")

    def to_dict(self) -> dict[str, Any]:
        return {
            "action": self.action,
            "reason": self.reason,
            "override_unit_id": self.override_unit_id,
        }


def scripted_confirm() -> HumanDecision:
    """The scripted dispatcher policy used in automated demos/evaluation."""
    return HumanDecision(action="confirm", reason="scripted simulated dispatcher confirmation")


class AlertNotConfirmedError(RuntimeError):
    """Raised if code tries to draft a simulated alert without confirmation."""


def draft_simulated_alert(
    unit_id: str,
    node_path: tuple[str, ...] | list[str],
    human_decision: HumanDecision,
    *,
    incident_id: str,
    dispatch_officer_label: str = "simulated dispatcher",
) -> dict[str, Any]:
    """Create a clearly labelled simulated alert draft after confirmation."""
    if human_decision.action not in ("confirm", "override"):
        raise AlertNotConfirmedError(
            "a simulated alert cannot be drafted before dispatcher confirmation"
        )
    return {
        "simulated": True,
        "non_authoritative": True,
        "banner": "SIMULATED ALERT DRAFT - NOT FOR REAL DISPATCH",
        "incident_id": incident_id,
        "recommended_unit_id": unit_id,
        "route_node_path": list(node_path),
        "confirmed_by": dispatch_officer_label,
        "confirmation_action": human_decision.action,
        "confirmation_reason": human_decision.reason,
    }
