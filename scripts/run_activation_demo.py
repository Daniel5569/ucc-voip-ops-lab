from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import _bootstrap  # noqa: F401
from ucc_ops.data_loader import find_order, load_inventory, load_orders
from ucc_ops.provisioning import run_activation


def main() -> int:
    parser = argparse.ArgumentParser(description="Run simulated UCC/VoIP provisioning and call test.")
    parser.add_argument("order_id", help="Example: ORD-2026-0142")
    parser.add_argument("--json", type=Path, help="Write activation evidence as JSON")
    args = parser.parse_args()

    report = run_activation(
        find_order(args.order_id, load_orders()),
        load_inventory(),
        now=datetime.fromisoformat("2026-07-11T09:00:00+02:00"),
    )

    print(f"{report.order_id} - {report.customer}: {report.status}")
    for probe in report.probes:
        outcome = "PASS" if probe.passed else "FAIL"
        print(f"- {outcome} {probe.name}: {probe.measured} ({probe.threshold})")
    for action in report.next_actions:
        print(f"Next: {action}")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(asdict(report), indent=2, default=str), encoding="utf-8")
        print(f"Evidence written to {args.json}")
    return 0 if report.status in {"activated", "ready_for_activation"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
