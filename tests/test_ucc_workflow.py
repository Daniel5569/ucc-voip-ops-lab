from __future__ import annotations

import unittest
import tempfile
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from ucc_ops.config_templates import generate_pjsip_config
from ucc_ops.data_loader import find_order, load_inventory, load_orders, load_sla_rules
from ucc_ops.provisioning import run_activation
from ucc_ops.scheduler import build_activation_plan
from ucc_ops.validators import validate_order
from ucc_ops.workflow import completion_percent, crm_payload, next_stage


NOW = datetime.fromisoformat("2026-07-11T09:00:00+02:00")
ROOT = Path(__file__).resolve().parents[1]


class UccWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.orders = load_orders()
        self.inventory = load_inventory()
        self.order = find_order("ORD-2026-0142", self.orders)

    def test_order_validation_accepts_ready_activation(self) -> None:
        result = validate_order(self.order, self.inventory, now=NOW)
        self.assertTrue(result.ready)
        self.assertFalse(result.errors)

    def test_inventory_shortage_blocks_order(self) -> None:
        order = dict(self.order)
        order["devices_required"] = dict(self.order["devices_required"], ip_phone=999)
        result = validate_order(order, self.inventory, now=NOW)
        self.assertFalse(result.ready)
        self.assertEqual(result.errors[0].code, "inventory_shortage")

    def test_malformed_numeric_fields_are_reported_without_crashing(self) -> None:
        order = dict(self.order)
        order["service"] = dict(self.order["service"], channels="sixty")
        order["network"] = dict(self.order["network"], voice_vlan="voice")
        result = validate_order(order, self.inventory, now=NOW)
        self.assertFalse(result.ready)
        self.assertIn("channels_invalid", {issue.code for issue in result.errors})
        self.assertIn("vlan_invalid", {issue.code for issue in result.errors})

    def test_activation_blocks_invalid_order_without_generating_config(self) -> None:
        order = dict(self.order)
        order["network"] = dict(self.order["network"])
        del order["network"]["rtp_range"]
        report = run_activation(order, self.inventory, now=NOW)
        self.assertEqual(report.status, "blocked")
        self.assertIn("not generated", report.config_preview)

    def test_scheduler_marks_current_stage_active(self) -> None:
        plan = build_activation_plan(self.order, load_sla_rules(), now=NOW)
        active = [step for step in plan if step.status == "active"]
        self.assertEqual([step.name for step in active], ["Collaudo"])

    def test_config_contains_network_intent(self) -> None:
        config = generate_pjsip_config(self.order)
        self.assertIn("trunk_ord_2026_0142", config)
        self.assertIn("DSCP EF 46", config)
        self.assertIn("sip.roma-energia.example", config)

    def test_activation_report_passes_call_probes(self) -> None:
        report = run_activation(self.order, self.inventory, now=NOW)
        self.assertEqual(report.status, "activated")
        self.assertTrue(all(probe.passed for probe in report.probes))

    def test_workflow_helpers_map_crm_payload(self) -> None:
        self.assertEqual(next_stage("Collaudo"), "Chiusura tecnica")
        self.assertGreaterEqual(completion_percent("Collaudo"), 70)
        payload = crm_payload(self.order)
        self.assertEqual(payload["crm"], "Remedy")
        self.assertEqual(payload["owner_group"], "NOC")

    def test_report_output_parent_can_be_created(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "nested" / "activation.generated.json"
            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/run_activation_demo.py",
                    "ORD-2026-0142",
                    "--json",
                    str(path),
                ],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(path.exists())


if __name__ == "__main__":
    unittest.main()
