from __future__ import annotations

import argparse
from datetime import datetime

import _bootstrap  # noqa: F401
from ucc_ops.data_loader import find_order, load_orders, load_sla_rules
from ucc_ops.scheduler import build_activation_plan


def main() -> int:
    parser = argparse.ArgumentParser(description="Build SLA-aware activation plan.")
    parser.add_argument("order_id", help="Example: ORD-2026-0142")
    args = parser.parse_args()

    order = find_order(args.order_id, load_orders())
    plan = build_activation_plan(
        order,
        load_sla_rules(),
        now=datetime.fromisoformat("2026-07-11T09:00:00+02:00"),
    )

    print(f"SLA plan for {order['id']} - {order['customer']}")
    for step in plan:
        print(f"- {step.status:6} {step.risk:6} {step.due_at.isoformat()} {step.owner}: {step.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
