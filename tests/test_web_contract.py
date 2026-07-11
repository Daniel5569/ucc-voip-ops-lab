from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from ucc_ops.workflow import OWNER_BY_STAGE, STAGES


ROOT = Path(__file__).resolve().parents[1]


class WebContractTest(unittest.TestCase):
    def setUp(self) -> None:
        self.html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        self.js = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        self.css = (ROOT / "web" / "styles.css").read_text(encoding="utf-8")
        self.orders = json.loads((ROOT / "data" / "sample_orders.json").read_text(encoding="utf-8"))

    def test_referenced_static_assets_exist(self) -> None:
        for asset in re.findall(r'src="([^"]+)"', self.html):
            self.assertTrue((ROOT / "web" / asset).exists(), asset)

    def test_order_ids_in_dashboard_match_sample_dataset(self) -> None:
        json_ids = {order["id"] for order in self.orders}
        js_ids = set(re.findall(r'id: "(ORD-\d{4}-\d{4})"', self.js))
        self.assertEqual(json_ids, js_ids)

    def test_dashboard_has_accessible_states_and_empty_search(self) -> None:
        self.assertIn('role="status"', self.html)
        self.assertIn("aria-live", self.html)
        self.assertIn("empty-state", self.js)
        self.assertIn("escapeHtml", self.js)
        self.assertIn("mobileFilter", self.js)

    def test_no_duplicate_click_handler_for_config_button(self) -> None:
        self.assertEqual(self.js.count('#configButton").addEventListener("click"'), 1)

    def test_mobile_layout_has_dedicated_filter(self) -> None:
        self.assertIn(".mobile-filter", self.css)
        self.assertIn("@media (max-width: 820px)", self.css)

    def test_dashboard_stage_list_matches_python_workflow(self) -> None:
        block = re.search(r"const stages = \[(.*?)\];", self.js, re.DOTALL).group(1)
        js_stages = re.findall(r'"([^"]+)"', block)
        self.assertEqual(js_stages, list(STAGES))

    def test_dashboard_owner_map_matches_python_workflow(self) -> None:
        block = re.search(r"const ownerByStage = \{(.*?)\};", self.js, re.DOTALL).group(1)
        pairs = re.findall(r'(?:"([^"]+)"|(\w+))\s*:\s*"([^"]+)"', block)
        js_owners = {quoted or bare: owner for quoted, bare, owner in pairs}
        self.assertEqual(js_owners, OWNER_BY_STAGE)


if __name__ == "__main__":
    unittest.main()
