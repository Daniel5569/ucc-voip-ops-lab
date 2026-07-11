from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from .models import ScheduledStep
from .workflow import OWNER_BY_STAGE, STAGES, stage_index


def build_activation_plan(
    order: dict[str, Any],
    sla_rules: dict[str, Any],
    *,
    now: datetime | None = None,
) -> list[ScheduledStep]:
    reference = now or datetime.fromisoformat(order["created_at"])
    profile = sla_rules["profiles"][order.get("sla_profile", "standard")]
    current_index = stage_index(order["stage"])
    due = datetime.fromisoformat(order["sla_due"])

    offsets = [
        profile["intake_hours"],
        profile["intake_hours"] + 4,
        profile["intake_hours"] + 8,
        profile["survey_hours"],
        profile["survey_hours"] + 8,
        profile["activation_hours"] - 12,
        profile["activation_hours"],
        profile["activation_hours"] + profile["closure_hours"],
        profile["activation_hours"] + profile["closure_hours"] + 4,
    ]

    steps: list[ScheduledStep] = []
    for index, stage in enumerate(STAGES):
        step_due = datetime.fromisoformat(order["created_at"]) + timedelta(hours=offsets[index])
        if step_due > due:
            step_due = due
        if index < current_index:
            status = "done"
        elif index == current_index:
            status = "active"
        else:
            status = "todo"

        hours_left = (step_due - reference).total_seconds() / 3600
        if status == "done":
            risk = "closed"
        elif hours_left < 0:
            risk = "late"
        elif hours_left <= sla_rules.get("risk_threshold_hours", 12):
            risk = "watch"
        else:
            risk = "ok"

        steps.append(
            ScheduledStep(
                name=stage,
                owner=OWNER_BY_STAGE.get(stage, "Service delivery"),
                due_at=step_due,
                status=status,
                risk=risk,
            )
        )

    return steps
