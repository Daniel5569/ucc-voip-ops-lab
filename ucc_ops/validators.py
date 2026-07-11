from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .models import ValidationIssue, ValidationResult


REQUIRED_TOP_LEVEL = ("id", "customer", "crm_system", "stage", "service", "network")
REQUIRED_SERVICE = ("type", "channels", "extensions", "number_range", "codec_policy")
REQUIRED_NETWORK = ("voice_vlan", "qos", "sip_proxy", "rtp_range", "public_ip")


def _inventory_by_category(inventory: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["category"]: item for item in inventory.get("items", [])}


def _parse_number_range(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"\+?(\d+)-\+?(\d+)", value.strip())
    if not match:
        raise ValueError("number range must be in +390...-+390... format")
    start, end = int(match.group(1)), int(match.group(2))
    if end < start:
        raise ValueError("number range end is lower than start")
    return start, end


def _parse_rtp_range(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d{4,5})-(\d{4,5})", value.strip())
    if not match:
        raise ValueError("RTP range must be like 10000-20000")
    start, end = int(match.group(1)), int(match.group(2))
    if not (1024 <= start < end <= 65535):
        raise ValueError("RTP range must stay inside UDP 1024-65535")
    return start, end


def _to_positive_int(value: Any, field_name: str, issues: list[ValidationIssue]) -> int | None:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        issues.append(
            ValidationIssue("error", f"{field_name}_invalid", f"{field_name} must be a number")
        )
        return None
    if parsed <= 0:
        issues.append(
            ValidationIssue("error", f"{field_name}_invalid", f"{field_name} must be > 0")
        )
        return None
    return parsed


def validate_order(
    order: dict[str, Any],
    inventory: dict[str, Any],
    *,
    now: datetime | None = None,
    sla_warning_hours: int = 12,
) -> ValidationResult:
    issues: list[ValidationIssue] = []

    for field in REQUIRED_TOP_LEVEL:
        if field not in order:
            issues.append(ValidationIssue("error", "missing_field", f"Missing field: {field}"))

    if issues:
        return ValidationResult(order.get("id", "unknown"), False, tuple(issues))

    service = order["service"]
    network = order["network"]
    required = order.get("devices_required", {})
    stock = _inventory_by_category(inventory)

    for field in REQUIRED_SERVICE:
        if field not in service:
            issues.append(ValidationIssue("error", "missing_service_field", f"Missing service field: {field}"))

    for field in REQUIRED_NETWORK:
        if field not in network:
            issues.append(ValidationIssue("error", "missing_network_field", f"Missing network field: {field}"))

    if issues:
        return ValidationResult(order["id"], False, tuple(issues))

    for category, needed in required.items():
        if category not in stock:
            issues.append(
                ValidationIssue(
                    "error",
                    "inventory_unknown_category",
                    f"{category}: no inventory category is available",
                )
            )
            continue
        needed_count = _to_positive_int(needed, f"required_{category}", issues)
        if needed_count is None:
            continue
        available = stock.get(category, {}).get("available", 0)
        if available < needed_count:
            issues.append(
                ValidationIssue(
                    "error",
                    "inventory_shortage",
                    f"{category}: required {needed_count}, available {available}",
                )
            )

    channels = _to_positive_int(service.get("channels"), "channels", issues)
    extensions = _to_positive_int(service.get("extensions"), "extensions", issues)
    if channels is not None and extensions is not None and channels > extensions:
        issues.append(
            ValidationIssue(
                "warning",
                "oversubscription_check",
                "Channels exceed extensions; verify contact-center or hunt group sizing",
            )
        )

    try:
        start, end = _parse_number_range(service.get("number_range", ""))
        if channels is not None and end - start + 1 < channels:
            issues.append(
                ValidationIssue(
                    "warning",
                    "number_capacity",
                    "Number range is smaller than the requested trunk channel count",
                )
            )
    except ValueError as exc:
        issues.append(ValidationIssue("error", "number_range_invalid", str(exc)))

    try:
        vlan = int(network.get("voice_vlan", -1))
    except (TypeError, ValueError):
        issues.append(ValidationIssue("error", "vlan_invalid", "Voice VLAN must be a number"))
    else:
        if not 1 <= vlan <= 4094:
            issues.append(ValidationIssue("error", "vlan_invalid", "Voice VLAN must be 1-4094"))

    if "EF 46" not in network.get("qos", ""):
        issues.append(
            ValidationIssue(
                "warning",
                "qos_missing_ef",
                "QoS should mark RTP with DSCP EF 46 before activation",
            )
        )

    try:
        _parse_rtp_range(network.get("rtp_range", ""))
    except ValueError as exc:
        issues.append(ValidationIssue("error", "rtp_range_invalid", str(exc)))

    if now and order.get("sla_due"):
        due = datetime.fromisoformat(order["sla_due"])
        hours_left = (due - now).total_seconds() / 3600
        if hours_left < 0:
            issues.append(ValidationIssue("error", "sla_breached", "SLA deadline has passed"))
        elif hours_left <= sla_warning_hours:
            issues.append(
                ValidationIssue(
                    "warning",
                    "sla_at_risk",
                    f"SLA due in {hours_left:.1f} hours",
                )
            )

    return ValidationResult(order["id"], not any(i.severity == "error" for i in issues), tuple(issues))
