"""One natural-language Interior business lifecycle, without catalog/Blender JSON.

The catalog rows here are fake-approved strictly inside this test; these
are not evidence of actually published GLBs or completed real OAuth login.
"""
from __future__ import annotations

import asyncio
from contextlib import ExitStack
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from mcp.server.auth.provider import AccessToken

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
sys.path.insert(0,str(ROOT/"tests"))
import agent_service
import engine
import main
from test_agent_first_routes import MemoryStore


class NaturalLanguageJourney(unittest.TestCase):
    def setUp(self):
        self.memory=MemoryStore()
        self.subject="user-owner"
        self.scopes=["interior:design:read","interior:design:write","interior:design:delete"]
        stack=ExitStack()
        self.addCleanup(stack.close)
        for name in ("create","get","get_for_owner","list_for_owner","mutate","delete"):
            stack.enter_context(patch.object(main.store,name,getattr(self.memory,name)))
        stack.enter_context(patch.object(main.auth,"get_access_token",self.oauth))
        stack.enter_context(patch.dict(os.environ,{
            "INTERIOR_VIEW_SIGNING_KEY":"business-lifecycle-example-signing-key-not-for-prod"
        }))
        self.assets=[]
        for key in (("sofa","two_seat"),("coffee_table","round"),("lamp","floor_tripod")):
            self.assets.extend(engine.TIERS[key])
        for i,a in enumerate(self.assets):
            stack.enter_context(patch.dict(a,{"reviewed":True,
                "public_url":f"https://test-assets.example.invalid/{i}.glb"}))

    def oauth(self):
        return AccessToken(token="test-token",client_id="test-user-agent",
                           subject=self.subject,scopes=self.scopes)

    def go(self,call):
        return asyncio.run(call)

    def test_text_to_room_and_full_conversation_lifecycle(self):
        created=self.go(main.create_design(
            "请设计一个温馨的客厅，有沙发和茶几",
            room_width_cm=620,room_depth_cm=480,room_function="living"))
        self.assertTrue(created["ok"],created)
        self.assertEqual(created["revision"],1)
        self.assertEqual(created["item_count"],2)
        self.assertTrue(created["assumptions"])
        self.assertIn("Ceiling height 270",repr(created["assumptions"]))
        key=created["design_id"]
        mine=self.go(main.get_design())
        self.assertEqual([d["design_id"] for d in mine["designs"]],[key])
        self.assertNotIn("data",repr(mine))
        scene=self.go(main.get_scene(key))
        self.assertEqual(scene["room"]["room_function"],"living")
        self.assertEqual({i["family"] for i in scene["objects"]},{"sofa","coffee_table"})
        self.assertEqual(scene["revision"],1)
        self.assertIn("#v=",scene["viewer_url"])

        lamp=self.go(main.add_furniture(key,1,instruction="在沙发旁边加一盏落地灯"))
        self.assertTrue(lamp["ok"],lamp)
        self.assertEqual(lamp["revision"],2)
        objects=self.go(main.get_scene(key))["objects"]
        self.assertEqual({i["family"] for i in objects},{"sofa","coffee_table","lamp"})
        lamp_id=next(i["id"] for i in objects if i["family"]=="lamp")
        fixed={i["id"]:i["position_cm"] for i in objects if i["family"]!="sofa"}

        smaller=self.go(main.refine_design(key,2,"把沙发换小一点"))
        self.assertTrue(smaller["ok"],smaller)
        self.assertEqual(smaller["revision"],3)
        after=self.go(main.get_scene(key))
        after_positions={i["id"]:i["position_cm"] for i in after["objects"]
                         if i["family"]!="sofa"}
        moved_dependents={k for k in fixed if after_positions.get(k)!=fixed[k]}
        self.assertTrue(moved_dependents <= set(after["affected_item_ids"]))
        self.assertTrue(set(after["affected_item_ids"]) >= {"sofa"})
        original_width=next(i["extent_xy_cm"][0] for i in objects if i["family"]=="sofa")
        new_width=next(i["extent_xy_cm"][0] for i in after["objects"] if i["family"]=="sofa")
        self.assertLess(new_width,original_width)
        self.assertTrue(after["assumptions"])

        stale=self.go(main.refine_design(key,2,"把沙发变大"))
        self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
        self.subject="unrelated-owner"
        try:
            self.assertEqual(self.go(main.get_design())["designs"],[])
            denied=self.go(main.get_scene(key))
            self.assertEqual(denied["error"]["code"],"DESIGN_ACCESS_DENIED")
        finally:
            self.subject="user-owner"

        removed=self.go(main.remove_furniture(key,3,lamp_id))
        self.assertTrue(removed["ok"],removed)
        self.assertEqual(removed["revision"],4)
        self.assertNotIn("lamp",{i["family"] for i in self.go(main.get_scene(key))["objects"]})
        undone=self.go(main.undo_design(key,4))
        self.assertTrue(undone["ok"],undone)
        self.assertIn("lamp",{i["family"] for i in self.go(main.get_scene(key))["objects"]})
        self.assertEqual(undone["revision"],5)

        self.scopes=["interior:design:read"]
        try:
            denied=self.go(main.delete_design(key))
            self.assertEqual(denied["error"]["code"],"INSUFFICIENT_SCOPE")
        finally:
            self.scopes=["interior:design:read","interior:design:write","interior:design:delete"]
        deleted=self.go(main.delete_design(key))
        self.assertEqual(deleted,{"ok":True,"deleted":True})
        self.assertEqual(self.go(main.get_design(key))["error"]["code"],"DRAFT_NOT_FOUND")

    def test_never_fabricates_measurements_or_unpublished_assets(self):
        no_size=self.go(main.create_design("给我设计一间客厅"))
        self.assertEqual(no_size["status"],"concept")
        self.assertFalse(no_size["saved"])
        self.assertEqual(no_size["reason"],"space_measurements_required")

        fake=self.go(main.create_design("设计客厅",room_width_cm=620))
        self.assertEqual(fake["error"]["code"],"ROOM_DIMENSIONS_REQUIRED")
        with patch.dict(self.assets[0],{"reviewed":False}):
            # A partial asset approval is not sufficient for the expected
            # old tier; this branch should never silently publish anything.
            pass
        with ExitStack() as stack:
            for a in self.assets:
                stack.enter_context(patch.dict(a,{"reviewed":False}))
            blocked=self.go(main.create_design("设计客厅",room_width_cm=620,room_depth_cm=480))
            self.assertEqual(blocked["status"],"needs_input")
            self.assertEqual(blocked["reason"],"approved_furniture_unavailable")

    def test_create_is_retry_safe_but_rejects_reused_key_for_different_request(self):
        key="mcp-request-unique-4725"
        created=self.go(main.create_design("客厅 620×480厘米",
                                            idempotency_key=key))
        self.assertTrue(created["ok"],created)
        again=self.go(main.create_design("客厅 620×480厘米",
                                          idempotency_key=key))
        self.assertEqual(again["design_id"],created["design_id"])
        self.assertEqual(again["revision"],1)
        self.assertEqual(len(self.memory.documents),1)
        conflict=self.go(main.create_design("北欧客厅 620×480厘米",
                                             idempotency_key=key))
        self.assertEqual(conflict["error"]["code"],"IDEMPOTENCY_CONFLICT")
        self.assertEqual(len(self.memory.documents),1)

    def test_text_measurements_and_unavailable_goals_are_not_guessed(self):
        self.assertEqual(agent_service.measured_rectangle_in_text("北欧客厅5×4米"),
                         (500.0,400.0))
        self.assertEqual(agent_service.measured_rectangle_in_text("5m x 4m"),
                         (500.0,400.0))
        self.assertEqual(agent_service.measured_rectangle_in_text("500×400厘米"),
                         (500.0,400.0))
        self.assertIsNone(agent_service.measured_rectangle_in_text("5x4"))
        planned=self.go(main.create_design("北欧客厅5×4米"))
        self.assertTrue(planned["ok"],planned)
        self.assertTrue(planned["assumptions"])
        self.assertEqual(planned["item_count"],2)
        scene=self.go(main.get_scene(planned["design_id"]))
        self.assertEqual(scene["room"]["floor_color"],"#E3C9A4")
        unsupported=self.go(main.create_design("将照片中的客厅重建",
                                                goal="style_transfer"))
        self.assertEqual(unsupported["error"]["code"],"INVALID_GOAL")
        self.assertEqual(len(self.memory.documents),1)

    def test_ambiguous_targets_no_unauthorized_writes(self):
        created=self.go(main.create_design("客厅",room_width_cm=620,room_depth_cm=480))
        key=created["design_id"]
        unfounded=self.go(main.refine_design(key,1,"改成蓝色"))
        self.assertEqual(unfounded["status"],"needs_input")
        self.assertEqual(self.go(main.get_design(key))["revision"],1)
        self.subject="someone-else"
        try:
            bad=self.go(main.add_furniture(key,1,instruction="再加一盏落地灯"))
            self.assertEqual(bad["error"]["code"],"DESIGN_ACCESS_DENIED")
        finally:
            self.subject="user-owner"


if __name__=="__main__":
    unittest.main()
