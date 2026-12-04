"""Unified Interior core acceptance: one Space, one Project, one scene.

No production DB or external network requests. Existing home plans are never
silently converted to rooms and the old V1 draft store is not written.
"""
from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cloud"))

from pydantic import ValidationError
import unified_design as u
from wholehome import ops, scene, validator
from wholehome.furnish import engine
import unified_mcp


def brief(*, furnished=False):
    room = {"room_function": "living", "clear_width_cm": 400,
            "clear_depth_cm": 350}
    if furnished:
        room["furnish_request"] = "A modern living room with sofa and coffee table and chair"
    else:
        room["allow_empty_room"] = True
    return {"schema": "interior.design.brief.v1",
            "scope": "room", "room": room}


class UnifiedDesignCore(unittest.TestCase):
    def test_single_space_is_a_valid_persistable_wallgraph_with_no_fake_door(self):
        response = u.plan_design(brief())
        self.assertTrue(response["ok"], response)
        self.assertFalse(response["saved"])
        self.assertEqual(response["scope"], "room")
        self.assertEqual(response["variants"][0]["rank"], 1)
        plan = response["plan"]
        self.assertEqual(plan["plan_scope"], "room")
        self.assertEqual(plan["openings"], [])
        self.assertIsNone(plan.get("entrance_opening"))
        checked = validator.evaluate(plan)
        self.assertTrue(checked["ok"], checked.get("failed_gates"))
        self.assertEqual(len(checked["graph"]["rooms"]), 1)
        self.assertAlmostEqual(checked["graph"]["rooms"][0]["net_area_m2"], 14.0, places=2)
        gates = {row["id"]: row for row in checked["gates"]}
        self.assertTrue(all(row["pass"] for row in gates.values()))
        self.assertTrue(gates["G1_shared_wall"]["detail"]["not_applicable"])
        self.assertTrue(gates["G5_door_both_sides"]["detail"]["not_applicable"])

    def test_room_scope_cannot_be_used_to_bypass_multiroom_gates(self):
        plan = u._room_plan(u.RoomBrief(**brief()["room"]))
        plan["spaces"].append(dict(plan["spaces"][0], id="room_02"))
        checked = validator.evaluate(plan)
        self.assertFalse(checked["ok"])
        self.assertEqual(checked["errors"][0]["code"], "ROOM_SCOPE_REQUIRES_ONE_SPACE")

    def test_unsupported_curve_is_disclosed_and_not_replaced_with_rectangle(self):
        home = {"schema": "interior.wholehome.brief.v0", "target_area_m2": 60,
                "rooms": {"entry":1, "living":1, "kitchen":1,
                          "master_bedroom":1, "bathroom":1}, "variants":3}
        target = {"schema":"interior.design.brief.v1", "scope":"home",
                  "home":home, "required_outline_kind":"semicircular"}
        result = u.plan_design(target)
        self.assertFalse(result["ok"])
        self.assertFalse(result["saved"])
        self.assertEqual(result["error"]["code"], "CURVED_OUTLINE_UNSUPPORTED")
        with patch.object(u.project_store, "create") as store:
            create = u.create_design(target)
        self.assertFalse(create["ok"])
        store.assert_not_called()

    def test_commercial_multiroom_is_explicitly_unsupported(self):
        commercial = {
            "schema": "interior.design.brief.v1", "scope": "home",
            "design_domain": "commercial",
            "home": {
                "schema": "interior.wholehome.brief.v0", "target_area_m2": 120,
                "rooms": {"entry": 1, "living": 1, "kitchen": 1,
                          "master_bedroom": 1, "bathroom": 1},
                "variants": 3,
            },
        }
        result = u.plan_design(commercial)
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(result["error"]["code"],
                         "NONRESIDENTIAL_MULTIZONE_UNSUPPORTED")
        with patch.object(u.project_store, "create") as store:
            saved = u.create_design(commercial)
        self.assertFalse(saved["ok"])
        store.assert_not_called()

    def test_scope_brief_is_exclusive_and_measured_does_not_guess_dimensions(self):
        with self.assertRaises(ValidationError):
            u.UnifiedDesignBrief.model_validate({"schema":"interior.design.brief.v1",
                                                 "scope":"room", "room":{"room_function":"living",
                                                  "allow_empty_room":True}})
        with self.assertRaises(ValidationError):
            u.UnifiedDesignBrief.model_validate({"schema":"interior.design.brief.v1",
                                                 "scope":"home", "room":brief()["room"]})

    def test_one_room_furniture_add_remove_and_audited_color_uses_existing_compiler(self):
        request = u.UnifiedDesignBrief.model_validate(brief(furnished=True))
        plan = u._room_plan(request.room)
        checked = validator.evaluate(plan)
        self.assertTrue(checked["ok"], checked.get("failed_gates"))
        rows = checked["rooms"][0]["v1_scene_items"]
        self.assertGreaterEqual(len(rows), 3)
        leaf = rows[-1]
        reduced, affected, _ = ops.apply(plan, checked,
            {"kind":"remove_furniture", "space_id":"room_01","item_id":leaf["id"]})
        self.assertEqual(affected, {"room_01"})
        reduced_result = validator.evaluate(reduced)
        self.assertTrue(reduced_result["ok"], reduced_result.get("failed_gates"))
        restored, _, _ = ops.apply(reduced, reduced_result,
            {"kind":"add_furniture","space_id":"room_01","item":leaf})
        restored_result = validator.evaluate(restored)
        self.assertTrue(restored_result["ok"], restored_result.get("failed_gates"))
        self.assertEqual(len(restored_result["rooms"][0]["v1_scene_items"]), len(rows))
        color, _, _ = ops.apply(restored, restored_result,
            {"kind":"update_furniture", "space_id":"room_01", "item_id":"sofa",
             "changes":{"appearance":{"material_colors":{"sofa_fabric":"#AABBCC"}}}})
        recolored = validator.evaluate(color)
        self.assertTrue(recolored["ok"], recolored.get("failed_gates"))
        output = scene.project(recolored, color)
        sofa = next(item for item in output["items"] if item["id"] == "sofa")
        self.assertEqual(sofa["appearance"]["material_colors"]["sofa_fabric"], "#AABBCC")
        self.assertIn("sofa_fabric", sofa["appearance_materials"])

    def test_real_study_office_is_a_single_room_with_published_furniture(self):
        data = brief(furnished=True)
        data["design_domain"] = "commercial"
        data["room"]["room_function"] = "study"
        data["room"]["furnish_request"] = "书房 书桌 书架 椅子"
        proposal = u.plan_design(data)
        self.assertTrue(proposal["ok"], proposal.get("errors"))
        validated = validator.evaluate(proposal["plan"])
        self.assertTrue(validated["ok"])
        self.assertEqual(validated["rooms"][0]["v1_space"]["room_function"], "study")
        furniture = validated["rooms"][0]["furnishing"]["items"]
        self.assertGreaterEqual(len(furniture), 1)
        self.assertTrue(all(x["glb_url"].startswith("https://") for x in furniture))

    def test_unified_room_finishes_are_audited_versionable_and_visible_in_3d(self):
        b = brief()
        b["room"]["finishes"] = {
            "floor": {"material": "walnut", "color": "#886644"},
            "wall": "#334455",
        }
        planned = u.plan_design(b)
        self.assertTrue(planned["ok"], planned)
        checked = validator.evaluate(planned["plan"])
        self.assertTrue(checked["ok"])
        projected = scene.project(checked, planned["plan"])
        room = projected["rooms"][0]
        self.assertEqual(room["surfaces"]["floor"]["color"], "#886644")
        self.assertEqual(room["surfaces"]["wall"]["color"], "#334455")
        candidate, affected, _ = ops.apply(planned["plan"], checked, {
            "kind": "set_room_finishes", "space_id": "room_01",
            "finishes": {"ceiling": {"material": "plaster", "color": "#EFEFEF"}},
        })
        updated = validator.evaluate(candidate)
        self.assertTrue(updated["ok"], updated.get("errors"))
        self.assertEqual(affected, {"room_01"})
        visual = scene.project(updated, candidate)["rooms"][0]["surfaces"]
        self.assertEqual(visual["wall"]["color"], "#334455")
        self.assertEqual(visual["ceiling"]["color"], "#EFEFEF")
        with self.assertRaises(engine.CloudError) as error:
            ops.apply(candidate, updated, {
                "kind": "set_room_finishes", "space_id": "room_01",
                "finishes": {"wall": "#not-a-color"},
            })
        self.assertEqual(error.exception.code, "INVALID_FINISH_COLOR")

    def test_invalid_finish_targets_are_rejected_without_silent_omission(self):
        plan = u._room_plan(u.RoomBrief(**brief()["room"]))
        plan["room_finishes"] = {"missing_room": {"wall": "#334455"}}
        checked = validator.evaluate(plan)
        self.assertFalse(checked["ok"])
        self.assertEqual(checked["errors"][0]["code"], "INVALID_ROOM_FINISH_TARGET")

    def test_anchor_removal_requires_dependents_to_be_reanchored(self):
        room = u._room_plan(u.RoomBrief(**brief(furnished=True)["room"]))
        checked = validator.evaluate(room)
        with self.assertRaises(engine.CloudError) as ctx:
            ops.apply(room, checked,
                      {"kind":"remove_furniture", "space_id":"room_01", "item_id":"sofa"})
        self.assertEqual(ctx.exception.code, "FURNITURE_HAS_DEPENDENTS")

    def test_only_explicitly_confirmed_room_to_home_scope_upgrade_is_permitted(self):
        original = u._room_plan(u.RoomBrief(**brief()["room"]))
        checked = validator.evaluate(original)
        changed = copy.deepcopy(original)
        changed["plan_scope"] = "dwelling"
        with self.assertRaises(engine.CloudError) as ctx:
            ops.apply(original, checked, {"kind":"replace_plan","plan":changed})
        self.assertEqual(ctx.exception.code, "SCOPE_CHANGE_REQUIRES_CONFIRMATION")
        candidate, affected, _ = ops.apply(original, checked,
            {"kind":"replace_plan", "plan":changed, "confirm_scope_upgrade":True})
        self.assertEqual(affected, {ops.ALL})
        self.assertEqual(candidate["plan_scope"], "dwelling")

    def test_single_room_persistence_uses_unified_project_store_only(self):
        plan = u._room_plan(u.RoomBrief(**brief()["room"]))
        evaluated = validator.evaluate(plan)
        saved = {"plan": plan, "result": evaluated,
                 "project_id": "imp_" + "1"*32, "revision": 1,
                 "expires_at": "2030-01-01"}
        with patch.object(u.project_store, "create",
                          return_value=saved) as create:
            result = u.create_design(brief(), title="Test measured room",
                                     owner_id="mcp-oauth:"+"a"*64,
                                     network_hash="a"*64)
        self.assertTrue(result["ok"])
        self.assertEqual(result["project_id"], saved["project_id"])
        self.assertNotIn("project_key", result)
        self.assertEqual(create.call_args.kwargs["owner_id"], "mcp-oauth:"+"a"*64)
        self.assertEqual(result["scope"], "room")
        create.assert_called_once()
        self.assertEqual(create.call_args.args[0]["plan_scope"], "room")

    def test_mcp_exposes_nine_unified_tools_with_no_v1_v2_duplicates(self):
        service = unified_mcp.create_server("https://interior.world2.co")
        self.assertEqual(set(service._tool_manager._tools),
                         set(unified_mcp.TOOL_NAMES))
        self.assertEqual(len(service._tool_manager._tools), 9)
        self.assertIn(unified_mcp.EDITOR_URI,
                      {str(uri) for uri in service._resource_manager._resources})
        resource = next(iter(service._resource_manager._resources.values()))
        html = resource.fn()
        for tool in ('"get_design"', '"edit_design"', '"get_scene"', '"undo_design"'):
            self.assertIn(tool, html)
        for obsolete in ('"get_home"', '"edit_home"', '"get_home_scene"', '"undo_home"'):
            self.assertNotIn(obsolete, html)
        self.assertIn(">INTERIOR</div>", html[:html.find("/* Verified multi-storey")])
        self.assertTrue("InteriorThreeRuntime" in html and 'type="importmap"' not in html)
        self.assertIn("appearance_materials", html)


if __name__ == "__main__":
    unittest.main()
