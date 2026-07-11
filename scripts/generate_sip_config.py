from __future__ import annotations

import argparse
from pathlib import Path

import _bootstrap  # noqa: F401
from ucc_ops.config_templates import generate_pjsip_config
from ucc_ops.data_loader import find_order, load_orders


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a lab PJSIP trunk configuration.")
    parser.add_argument("order_id", help="Example: ORD-2026-0142")
    parser.add_argument("--output", type=Path, help="Optional output path")
    args = parser.parse_args()

    config = generate_pjsip_config(find_order(args.order_id, load_orders()))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(config, encoding="utf-8")
        print(f"Written {args.output}")
    else:
        print(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
