"""Whole-home V2 ChatGPT boundary and 3D viewer acceptance tests.

No production DB, no fabricated asset downloads and no Vercel changes.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import scene, swing, view_access, integration


class WholeHomeBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evaluation = json.loads((ROOT / "docs/wholehome/m2/m2_200_4b2l2b_v1.result.json").read_text("utf-8"))
        cls.plan = json.loads((ROOT / "docs/wholehome/m2/m2_200_4b2l2b_v1.plan.json").read_text("utf-8"))
        cls.handle = "imp_" + "a" * 32

    def test_original_live_mcp_still_nine_tools_when_disabled(self):
        from anonymous_mcp import create_server
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED": "0"}):
            server = create_server("http://127.0.0.1:8000")
        tools = set(server._tool_manager._tools)
        self.assertEqual(tools, {
            "get_capabilities", "create_design", "get_design", "refine_design",
            "add_furniture", "remove_furniture", "undo_design", "delete_design",
            "get_scene"})

    def test_v2_mcp_tools_available_when_enabled(self):
        from anonymous_mcp import create_server
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED": "1"}):
            server = create_server("http://127.0.0.1:8000")
        self.assertEqual(len(server._tool_manager._tools), 16)
        self.assertTrue({
            "plan_home", "create_home", "get_home", "edit_home", "undo_home",
            "get_home_scene", "delete_home",
        }.issubset(server._tool_manager._tools))

    def test_v2_input_contract_is_discoverable_by_chatgpt(self):
        import asyncio
        from anonymous_mcp import create_server
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED": "1"}):
            service = create_server("http://127.0.0.1:8000")
        tools = {t.name: t for t in asyncio.run(service.list_tools())}
        self.assertEqual(len(tools), 16)
        for name in ("plan_home", "create_home"):
            schema = tools[name].inputSchema
            self.assertIn("WholeHomeBrief", schema["$defs"])
            props = schema["$defs"]["WholeHomeBrief"]["properties"]
            self.assertEqual(props["schema"]["const"], "interior.wholehome.brief.v0")
            area = props["target_area_m2"]
            bounds = next((option for option in area.get("anyOf", [area])
                           if option.get("type") == "number"), None)
            self.assertIsNotNone(bounds)
            self.assertEqual(bounds["minimum"], 20)
            self.assertEqual(bounds["maximum"], 2000)
            self.assertIn("rooms", props)
            room_props = schema["$defs"]["RoomCounts"]["properties"]
            self.assertIn("master_bedroom", room_props)
            self.assertIn("bathroom", room_props)
        operation = tools["edit_home"].inputSchema["properties"]["operation"]
        self.assertEqual(operation["discriminator"]["propertyName"], "kind")
        # Six original V2 operations plus reviewed V1 furniture edits.
        self.assertEqual({entry["$ref"].split("/")[-1] for entry in operation["oneOf"]},
                         {"FurnishSpace", "MoveFurniture", "SetOpening",
                          "RemoveOpening", "SetSpaceBoundary", "ReplacePlan",
                          "AddFurniture", "RemoveFurniture", "UpdateFurniture",
                          "SetRoomFinishes"})

    def test_signed_link_is_readonly_and_domain_separated(self):
        with patch.dict(os.environ, {"INTERIOR_VIEW_SIGNING_KEY": "qa-secret-" * 7}):
            token = view_access.issue(self.handle, now=1790000000)
            self.assertTrue(view_access.authorize(self.handle, token, now=1790000001))
            self.assertFalse(view_access.authorize("imp_"+"b"*32, token, now=1790000001))
            self.assertFalse(view_access.authorize("imd_"+"a"*32, token, now=1790000001))
            self.assertFalse(view_access.authorize(self.handle, token, now=1790000000+31*86400))
            url=view_access.url(self.handle, "https://interior.example")
            self.assertTrue(url.startswith("https://interior.example/v2/view/"))
            self.assertNotIn("project_key", url)

    def test_saved_scene_uses_real_published_assets(self):
        rendered = scene.project(self.evaluation)
        self.assertEqual(rendered["schema"], "interior.wholehome.scene.v2")
        self.assertEqual(len(rendered["rooms"]), 11)
        self.assertEqual(len(rendered["walls"]), 34)
        self.assertEqual(len(rendered["items"]), 39)
        self.assertEqual(len(rendered["openings"]), 19)
        self.assertEqual(len(rendered["asset_gaps"]), 2)
        self.assertTrue(all(i["glb_url"].startswith("https://") for i in rendered["items"]))
        self.assertTrue(all(i.get("position_cm") for i in rendered["items"]))
        self.assertEqual(len(rendered["door_swing"]["doors"]), 11)

    def test_swing_sweep_gives_collision_checked_hinges(self):
        actual = swing.check(self.evaluation, self.plan)
        self.assertTrue(actual["pass"], actual)
        self.assertEqual(len(actual["doors"]), 11)
        self.assertTrue(all(x["selected"]["leaf_width_cm"] >= 75 for x in actual["doors"]))

    def test_specified_impossible_swing_is_rejected(self):
        door_id = next(x["id"] for x in self.evaluation["graph"]["openings"] if x["type"] == "door")
        restriction = {"openings": [{"id": door_id, "swing": {
            "room": "not_a_room", "hinge": "start", "direction": "cw"}}]}
        outcome = swing.check(self.evaluation, restriction)
        self.assertFalse(outcome["pass"])
        self.assertIn(door_id, [x["id"] for x in outcome["doors"] if not x["pass"]])

    def test_create_integrates_planned_variant_and_store(self):
        saved = {
            "project_id": self.handle, "revision": 1,
            "expires_at": "2026-12-26T00:00:00+00:00",
            "plan": self.plan, "result": self.evaluation}
        proposed = {"ok": True, "variants": [{
            "rank": 1, "plan": self.plan, "evaluation": self.evaluation,
            "variant_id": "v1", "plan_basis": "concept",
            "template": "t5", "score": {"total": 80},
        }]}
        with patch.object(integration, "propose", return_value=proposed), \
             patch.object(integration.project_store, "create_anonymous", return_value=(saved, "private-secret")), \
             patch.dict(os.environ, {"INTERIOR_VIEW_SIGNING_KEY": "qa-secret-" * 7}):
            out = integration.create({"id": "test"}, "200sqm", 1, "https://interior.example")
        self.assertTrue(out["ok"])
        self.assertEqual(out["project_key"], "private-secret")
        self.assertIn("/v2/view/", out["viewer_url"])
        self.assertNotIn("private-secret", out["viewer_url"])
        self.assertEqual(out["door_swing"]["code"], "OK")

    def test_private_edit_rejects_blocked_door_without_writing(self):
        saved = {"revision": 1, "plan": self.plan, "result": self.evaluation}
        bad = {"kind": "set_opening", "opening": {
            "id": "door_entrance", "type": "door", "swing": {
                "room": "not_a_room", "hinge": "start", "direction": "cw"}}}
        # The wall/opening structural input is invalid and must not be saved.
        with patch.object(integration.project_store, "get", return_value=saved), \
             patch.object(integration.project_store, "mutate") as writer:
            result=integration.edit(self.handle, "testkey", 1, bad)
            self.assertFalse(result["ok"])
            writer.assert_not_called()


    def test_store_refuses_unsafe_swing_even_if_geometry_passes(self):
        import copy
        from wholehome import project_store
        import engine
        unsafe = copy.deepcopy(self.plan)
        unsafe["door_swing_required"] = True
        door = next(x for x in unsafe["openings"] if x["type"] == "door")
        door["swing"] = {"room": "not_a_room", "hinge": "start", "direction": "cw"}
        with self.assertRaises(engine.CloudError) as error:
            project_store._evaluate_ok(unsafe)
        self.assertEqual(error.exception.code, "DOOR_SWING_BLOCKED")

    def test_swing_rejects_room_sized_furniture_obstruction(self):
        import copy
        blocked = copy.deepcopy(self.evaluation)
        polygon = {r["id"]: r["net_polygon_cm"] for r in blocked["graph"]["rooms"]}
        for room in blocked["rooms"]:
            pts = polygon[room["id"]]
            rect = [min(x for x,y in pts)-20, min(y for x,y in pts)-20,
                    max(x for x,y in pts)+20, max(y for x,y in pts)+20]
            room["furnishing"]["items"].append({
                "id": "synthetic_obstruction", "footprint_floor_cm": rect,
                "z_range_cm": [0, 180]})
        result = swing.check(blocked, self.plan)
        self.assertFalse(result["pass"])
        self.assertTrue(any(not x["pass"] for x in result["doors"]))


if __name__ == "__main__":
    unittest.main()
