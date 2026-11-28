"""Metadata regression for proactive single-room vs whole-home MCP tool routing.

This catches missing guidance and accidental V1-only capability discovery.
It does not substitute for live agent-choice / UI E2E evaluation.
"""
from __future__ import annotations

import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InteriorAgentRoutingContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = (ROOT / "cloud" / "anonymous_mcp.py").read_text(encoding="utf-8")
        cls.v2 = (ROOT / "cloud" / "wholehome" / "mcp_tools.py").read_text(encoding="utf-8")
        cls.protocol = (ROOT / "docs" / "wholehome" /
                        "GLOBAL_AGENT_PROTOCOL.md").read_text(encoding="utf-8")

    def test_tool_metadata_has_no_user_tool_name_requirement(self):
        ast.parse(self.service)
        ast.parse(self.v2)
        self.assertIn("users never need to know", self.service)
        self.assertIn("proactively call the correct one", self.service)
        self.assertIn("plan_home (V2)", self.service)
        self.assertIn("create_design/get_scene (V1)", self.service)

    def test_multi_room_is_not_silently_converted_into_v1(self):
        self.assertIn("Never choose V1 merely because", self.service)
        self.assertIn("do not silently downgrade from V2 to V1", self.service)
        self.assertIn("60㎡一室一厅", self.v2)
        self.assertIn("不能悄悄回退 create_design", self.v2)
        self.assertIn("NOT for a whole home/apartment", self.service)

    def test_capabilities_exposes_v2_auto_routing(self):
        self.assertIn('"auto_routing": {', self.service)
        self.assertIn('"users_name_tools": False', self.service)
        self.assertIn('"semicircular_outline": "not supported"', self.service)
        self.assertIn('v2_tools = ["plan_home", "create_home"', self.service)
        self.assertIn('response["tools"] = list(dict.fromkeys(', self.service)
        self.assertIn('response["workflow_by_intent"] = {', self.service)

    def test_user_language_regression_example_is_preserved(self):
        self.assertIn("半弧形房子", self.protocol)
        self.assertIn("no silent V1 fallback", self.protocol)
        self.assertIn("asking the user to distinguish V1 from V2", self.protocol)


if __name__ == "__main__":
    unittest.main()
