from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_orders() -> list[dict[str, Any]]:
    return load_json(DATA / "sample_orders.json")


def load_inventory() -> dict[str, Any]:
    return load_json(DATA / "equipment_inventory.json")


def load_sla_rules() -> dict[str, Any]:
    return load_json(DATA / "sla_rules.json")


def find_order(order_id: str, orders: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    source = orders or load_orders()
    for order in source:
        if order["id"] == order_id:
            return order
    raise KeyError(f"Order not found: {order_id}")
