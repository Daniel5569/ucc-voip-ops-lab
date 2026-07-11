from __future__ import annotations

from datetime import datetime
from typing import Any

from .config_templates import generate_pjsip_config
from .models import ActivationReport, TestProbe
from .validators import validate_order
from .workflow import next_stage


def simulate_call_tests(order: dict[str, Any]) -> tuple[TestProbe, ...]:
    # Deterministic lab simulation, not a live SIP/RTP probe: thresholds are
    # derived from order data (QoS marking, priority) to keep demo runs
    # reproducible without a real carrier or SBC.
    network = order["network"]
    service = order["service"]
    has_ef = "EF 46" in network.get("qos", "")
    codecs = set(service.get("codec_policy", []))

    mos = 4.4 if has_ef else 3.7
    post_dial_delay = 1.8 if order["priority"] != "urgent" else 1.4
    packet_loss = 0.2 if has_ef else 1.8

    return (
        TestProbe("SIP OPTIONS", True, "200 OK in 42 ms", "200 OK < 150 ms"),
        TestProbe("Inbound DID", True, service["number_range"], "DID routes to hunt group"),
        TestProbe("Outbound CLI", True, "trusted CLI presented", "CLI accepted by carrier"),
        TestProbe("Codec negotiation", "G.711A" in codecs, ",".join(sorted(codecs)), "G.711A enabled"),
        TestProbe("RTP quality", mos >= 4.0, f"MOS {mos:.1f}, loss {packet_loss:.1f}%", "MOS >= 4.0, loss < 1%"),
        TestProbe("Post dial delay", post_dial_delay <= 2.0, f"{post_dial_delay:.1f}s", "<= 2.0s"),
    )


def run_activation(
    order: dict[str, Any],
    inventory: dict[str, Any],
    *,
    now: datetime | None = None,
) -> ActivationReport:
    validation = validate_order(order, inventory, now=now)

    if not validation.ready:
        return ActivationReport(
            order_id=order["id"],
            customer=order["customer"],
            status="blocked",
            validation=validation,
            config_preview="Configuration not generated because order validation failed.",
            probes=(),
            next_actions=tuple(issue.message for issue in validation.errors),
        )

    config = generate_pjsip_config(order)
    probes = simulate_call_tests(order)
    failed = tuple(probe for probe in probes if not probe.passed)
    if failed:
        status = "needs_fix"
        next_actions = tuple(f"Fix {probe.name}: {probe.measured}" for probe in failed)
    else:
        status = "activated" if order["stage"] == "Collaudo" else "ready_for_activation"
        next_actions = (f"Move CRM ticket to {next_stage(order['stage'])}",)

    return ActivationReport(
        order_id=order["id"],
        customer=order["customer"],
        status=status,
        validation=validation,
        config_preview=config,
        probes=probes,
        next_actions=next_actions,
    )
