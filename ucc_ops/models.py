from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class ValidationIssue:
    severity: str
    code: str
    message: str


@dataclass(frozen=True)
class ValidationResult:
    order_id: str
    ready: bool
    issues: tuple[ValidationIssue, ...] = field(default_factory=tuple)

    @property
    def errors(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "error")

    @property
    def warnings(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "warning")


@dataclass(frozen=True)
class ScheduledStep:
    name: str
    owner: str
    due_at: datetime
    status: str
    risk: str


@dataclass(frozen=True)
class TestProbe:
    name: str
    passed: bool
    measured: str
    threshold: str


@dataclass(frozen=True)
class ActivationReport:
    order_id: str
    customer: str
    status: str
    validation: ValidationResult
    config_preview: str
    probes: tuple[TestProbe, ...]
    next_actions: tuple[str, ...]
