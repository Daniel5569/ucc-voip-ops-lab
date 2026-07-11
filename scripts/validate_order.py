from __future__ import annotations

import argparse
from datetime import datetime

import _bootstrap  # noqa: F401
from ucc_ops.data_loader import find_order, load_inventory, load_orders
from ucc_ops.validators import validate_order


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a UCC/VoIP order before activation.")
    parser.add_argument("order_id", help="Example: ORD-2026-0142")
    args = parser.parse_args()

    order = find_order(args.order_id, load_orders())
    result = validate_order(order, load_inventory(), now=datetime.fromisoformat("2026-07-11T09:00:00+02:00"))

    print(f"Order {result.order_id}: {'READY' if result.ready else 'BLOCKED'}")
    for issue in result.issues:
        print(f"- {issue.severity.upper()} {issue.code}: {issue.message}")
    return 0 if result.ready else 2


if __name__ == "__main__":
    raise SystemExit(main())
