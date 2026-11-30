"""Unified nine-tool MCP protocol test over real ASGI transport, fake DB only.

No production Neon access. Tool security, noauth exposure, scene resource,
one-room creation/edit/undo and unsupported curved homes are exercised.
"""
from __future__ import annotations

import copy
from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cloud"))

import unified_mcp
import unified_design
import tool_auth
from wholehome import ops, validator
from wholehome.furnish import engine

HEADERS = {"Accept": "application/json,text/event-stream",
           "Mcp-Protocol-Version": "2025-11-25"}


class FakeUnifiedStore:
    def __init__(self):
        self.key = "unified-private-test-key"
        self.project_id = "imp_" + "a"*32
        self.plan = None
        self.history = []
        self.revision = 0
        self.deleted = False

    def _saved(self):
        if self.deleted or self.plan is None:
            raise engine.CloudError("PROJECT_ACCESS_DENIED", "Project not found")
        result = validator.evaluate(self.plan)
        if not result["ok"]:
            raise engine.CloudError("PLAN_INVALID", "Test fixture is not validated")
        return {"plan": copy.deepcopy(self.plan), "result": result,
                "project_id": self.project_id, "revision": self.revision,
                "expires_at": "2030-01-01"}

    def create_anonymous(self, plan, title="", *, source_hash=None, network_hash=None):
        assert source_hash == "verified-test-source"
        assert network_hash == "verified-test-network"
        if self.plan is not None:
            raise engine.CloudError("DUPLICATE", "Fixture only supports one project")
        self.plan = copy.deepcopy(plan)
        self.revision = 1
        self.history = [copy.deepcopy(plan)]
        return self._saved(), self.key

    def get(self, project_id, *, anonymous_key=None, **kwargs):
        if project_id != self.project_id or anonymous_key != self.key:
            raise engine.CloudError("PROJECT_ACCESS_DENIED", "Project not found")
        return self._saved()

    def mutate(self, project_id, op, expected_revision, *, anonymous_key=None,
               idempotency_key=None):
        current = self.get(project_id, anonymous_key=anonymous_key)
        if expected_revision != self.revision:
            raise engine.CloudError("VERSION_CONFLICT", "Stale revision")
        plan, affected, post = ops.apply(current["plan"], current["result"], op)
        check = validator.evaluate(plan)
        if not check["ok"]:
            raise engine.CloudError("PLAN_INVALID", "Mutation failed validation")
        self.plan = plan
        self.history.append(copy.deepcopy(plan))
        self.revision += 1
        return self._saved()

    def undo(self, project_id, expected_revision, *, anonymous_key=None,
             idempotency_key=None):
        self.get(project_id, anonymous_key=anonymous_key)
        if expected_revision != self.revision:
            raise engine.CloudError("VERSION_CONFLICT", "Stale revision")
        if len(self.history) < 2:
            raise engine.CloudError("NO_UNDO", "No prior revision")
        self.plan = copy.deepcopy(self.history[-2])
        self.history.append(copy.deepcopy(self.plan))
        self.revision += 1
        return self._saved()

    def delete(self, project_id, *, anonymous_key=None):
        self.get(project_id, anonymous_key=anonymous_key)
        self.deleted = True


class UnifiedMCPProtocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = unified_mcp.create_server("http://localhost:8000")
        tool_auth.annotate_tool_list(cls.server, tool_auth.NOAUTH_ONLY)

        @asynccontextmanager
        async def lifespan(_app):
            async with cls.server.session_manager.run():
                yield

        app = FastAPI(lifespan=lifespan)
        app.mount("/", cls.server.streamable_http_app())
        cls.client = TestClient(app, base_url="http://localhost:8000")
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.fixture = FakeUnifiedStore()
        patches = [
            patch.object(unified_design.project_store, "create_anonymous",
                         self.fixture.create_anonymous),
            patch.object(unified_design.project_store, "get", self.fixture.get),
            patch.object(unified_design.project_store, "mutate", self.fixture.mutate),
            patch.object(unified_design.project_store, "undo", self.fixture.undo),
            patch.object(unified_design.project_store, "delete", self.fixture.delete),
            patch.object(unified_mcp.source_guard, "require_for_creation",
                         return_value="verified-test-source"),
            patch.object(unified_mcp.source_guard, "require_network_for_creation",
                         return_value="verified-test-network"),
            patch.dict(os.environ, {"INTERIOR_VIEW_SIGNING_KEY":
                "unified-qa-signing-key-not-for-production-42chars"}),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def request(self, method, params, rid=3):
        response = self.client.post("/mcp", headers=HEADERS, json={
            "jsonrpc": "2.0", "id": rid, "method": method, "params": params,
        })
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["result"]

    def invoke(self, name, args):
        r = self.request("tools/call", {"name": name, "arguments": args})
        data = json.loads(r["content"][0]["text"])
        self.assertEqual(bool(r.get("isError")), data.get("ok") is False, r)
        return data

    @staticmethod
    def room():
        return {"schema": "interior.design.brief.v1", "scope": "room",
                "room": {"room_function": "living", "clear_width_cm": 400,
                         "clear_depth_cm": 350, "allow_empty_room": True}}

    def test_one_registry_has_only_nine_named_tools(self):
        tools = self.request("tools/list", {})
        names = [x["name"] for x in tools["tools"]]
        self.assertEqual(set(names), set(unified_mcp.TOOL_NAMES))
        self.assertEqual(len(names), 9)
        self.assertNotIn("plan_home", names)
        self.assertNotIn("get_home_scene", names)
        for tool in tools["tools"]:
            self.assertEqual(tool["securitySchemes"], [{"type": "noauth"}])
        cap = self.invoke("get_capabilities", {})
        self.assertEqual(len(cap["tools"]), 9)
        self.assertFalse(cap["auto_routing"]["user_needs_tool_names"])

    def test_asset_discovery_and_explicit_safety_annotations(self):
        listing = {t["name"]: t for t in self.request("tools/list", {})["tools"]}
        for name, tool in listing.items():
            hints = tool["annotations"]
            for key in ("readOnlyHint", "destructiveHint", "openWorldHint"):
                self.assertIs(type(hints[key]), bool, (name, key))
            self.assertFalse(hints["openWorldHint"])
        self.assertTrue(listing["search_assets"]["annotations"]["readOnlyHint"])
        for name in ("edit_design", "undo_design", "delete_design"):
            self.assertTrue(listing[name]["annotations"]["destructiveHint"])
        found = self.invoke("search_assets", {"query": "椅子", "limit": 2})
        self.assertTrue(found["ok"], found)
        self.assertLessEqual(found["returned"], 2)
        self.assertTrue(found["results"])
        forms = self.invoke("search_assets", {"family": "chair"})
        self.assertTrue(forms["ok"], forms)
        self.assertIn("dining_wood", [f["form"] for f in forms["forms"]])
        exact = self.invoke("search_assets", {"family": "chair", "form": "dining_wood"})
        self.assertTrue(exact["ok"], exact)
        self.assertIn("chair_dining_wood_4f2593547e25098c", [a["asset_id"] for a in exact["available_assets"]])
        bad = self.invoke("search_assets", {"query": "chair", "limit": 9})
        self.assertFalse(bad["ok"], bad)
        self.assertIsNone(self.fixture.plan)

    def test_transport_plans_one_measured_room_without_saving(self):
        res = self.invoke("plan_design", {"brief": self.room()})
        self.assertTrue(res["ok"], res)
        self.assertFalse(res["saved"])
        self.assertEqual(res["scope"], "room")
        self.assertEqual(res["plan"]["openings"], [])
        self.assertEqual(len(res["variants"]), 1)
        self.assertIsNone(self.fixture.plan)

    def test_unsupported_home_shape_does_not_create_project(self):
        home = {"schema":"interior.wholehome.brief.v0","target_area_m2":60,
                "rooms":{"entry":1,"living":1,"kitchen":1,
                         "master_bedroom":1,"bathroom":1},"variants":3}
        b = {"schema":"interior.design.brief.v1","scope":"home",
             "home":home,"required_outline_kind":"semicircular"}
        res = self.invoke("plan_design", {"brief":b})
        self.assertFalse(res["ok"])
        self.assertEqual(res["error"]["code"], "CURVED_OUTLINE_UNSUPPORTED")
        no = self.invoke("create_design", {"brief":b})
        self.assertFalse(no["ok"])
        self.assertIsNone(self.fixture.plan)

    def test_create_edit_scene_undo_and_key_isolation(self):
        create = self.invoke("create_design", {"brief":self.room(),"title":"QA living"})
        self.assertTrue(create["ok"],create)
        self.assertEqual(create["project_id"], self.fixture.project_id)
        self.assertEqual(create["revision"], 1)
        self.assertEqual(create["project_key"],self.fixture.key)
        self.assertNotIn(self.fixture.key, create.get("viewer_url") or "")
        created = self.invoke("get_scene", {"project_id":self.fixture.project_id,
                                           "project_key":self.fixture.key})
        self.assertEqual(created["design_scope"],"room")
        self.assertEqual(len(created["rooms"]),1)
        self.assertEqual(created["schema"],"interior.wholehome.scene.v2")
        changed = self.invoke("edit_design", {
            "project_id":self.fixture.project_id,"project_key":self.fixture.key,
            "expected_revision":1,
            "operation":{"kind":"set_space_boundary","space_id":"room_01",
                         "boundary_cm":[[0,0],[430,0],[430,370],[0,370]]}})
        self.assertTrue(changed["ok"],changed)
        self.assertEqual(changed["revision"],2)
        stale = self.invoke("edit_design", {
            "project_id":self.fixture.project_id,"project_key":self.fixture.key,
            "expected_revision":1,
            "operation":{"kind":"set_space_boundary","space_id":"room_01",
                         "boundary_cm":[[0,0],[440,0],[440,370],[0,370]]}})
        self.assertFalse(stale["ok"])
        self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
        back = self.invoke("undo_design", {
            "project_id":self.fixture.project_id,"project_key":self.fixture.key,
            "expected_revision":2})
        self.assertTrue(back["ok"],back)
        self.assertEqual(back["revision"],3)
        self.assertEqual(self.fixture.plan["spaces"][0]["boundary_cm"][1][0],420)
        after = self.invoke("get_design", {"project_id":self.fixture.project_id,
                                           "project_key":self.fixture.key})
        self.assertEqual(after["scope"],"room")
        self.assertEqual(after["project"]["revision"],3)
        denied = self.invoke("get_design", {"project_id":self.fixture.project_id,
                                            "project_key":"wrong-key"})
        self.assertFalse(denied["ok"])

    @staticmethod
    def arbitrary_project():
        return {"schema": "interior.design.brief.v1",
                "scope": "project", "design_domain": "art studio and shop",
                "project": {
                    "schema": "interior.general.program.v1",
                    "intent": "An arbitrary-purpose workshop and gallery, not a home",
                    "coordinate_basis": "concept",
                    "allow_empty_project": True,
                    "spaces": [
                        {"id": "gallery", "purpose": "ceramics retail and display",
                         "boundary_cm": [[0, 0], [500, 0], [500, 450], [0, 450]]},
                        {"id": "studio", "purpose": "glazing and kiln workshop",
                         "boundary_cm": [[500, 0], [800, 0], [800, 450], [500, 450]]},
                    ],
                    "connections": [
                        {"id": "entry", "from_space": "gallery", "entrance": True},
                        {"id": "passage", "from_space": "gallery", "to_space": "studio"},
                    ],
                }}

    def test_transport_general_project_plan_create_edit_scene_and_undo(self):
        cap = self.invoke("get_capabilities", {})
        self.assertIn("project", cap["scopes"])
        brief = self.arbitrary_project()
        proposed = self.invoke("plan_design", {"brief": brief})
        self.assertTrue(proposed["ok"], proposed)
        self.assertFalse(proposed["saved"])
        self.assertEqual(proposed["scope"], "project")
        self.assertEqual(len(proposed["gates"]), 8)
        self.assertIsNone(self.fixture.plan)

        saved = self.invoke("create_design", {
            "brief": brief, "title": "General art studio"})
        self.assertTrue(saved["ok"], saved)
        self.assertEqual(saved["scope"], "project")
        self.assertEqual(saved["revision"], 1)
        self.assertNotIn(self.fixture.key, saved.get("viewer_url") or "")
        projection = self.invoke("get_scene", {
            "project_id": self.fixture.project_id, "project_key": self.fixture.key})
        self.assertTrue(projection["ok"])
        self.assertEqual(projection["design_scope"], "project")
        self.assertEqual({r["function"] for r in projection["rooms"]},
                         {"ceramics retail and display", "glazing and kiln workshop"})
        self.assertTrue(projection["validation"]["ok"])
        self.assertEqual(len(projection["validation"]["gates"]), 8)
        changed = self.invoke("edit_design", {
            "project_id": self.fixture.project_id, "project_key": self.fixture.key,
            "expected_revision": 1,
            "operation": {
                "kind": "set_room_finishes", "space_id": "gallery",
                "finishes": {"wall": "#CCBB99"}},
        })
        self.assertTrue(changed["ok"], changed)
        self.assertEqual(changed["revision"], 2)
        edited = self.invoke("get_scene", {
            "project_id": self.fixture.project_id, "project_key": self.fixture.key})
        gallery = next(r for r in edited["rooms"] if r["id"] == "gallery")
        self.assertEqual(gallery["surfaces"]["wall"]["color"], "#CCBB99")
        undone = self.invoke("undo_design", {
            "project_id": self.fixture.project_id, "project_key": self.fixture.key,
            "expected_revision": 2})
        self.assertTrue(undone["ok"], undone)
        self.assertEqual(undone["revision"], 3)

    def test_unverified_general_project_rejected_without_db_write(self):
        brief = self.arbitrary_project()
        brief["project"]["mandatory_unverified"] = ["Measured load-bearing column"]
        result = self.invoke("create_design", {"brief": brief})
        self.assertFalse(result["ok"])
        self.assertFalse(result["saved"])
        self.assertIsNone(self.fixture.plan)

    def test_editor_resource_calls_only_unified_operations(self):
        rows=self.request("resources/list",{})["resources"]
        self.assertIn(unified_mcp.EDITOR_URI,[v["uri"] for v in rows])
        html=self.request("resources/read",{"uri":unified_mcp.EDITOR_URI})
        body=html["contents"][0]["text"]
        for name in ('"edit_design"','"get_design"','"get_scene"','"undo_design"'):
            self.assertIn(name,body)
        self.assertNotIn('"get_home"',body)


if __name__ == "__main__":
    unittest.main()
