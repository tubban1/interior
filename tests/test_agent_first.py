"""Security and contract tests for Interior Agent-first v2 preview.

Run with python -m unittest tests/test_agent_first.py. No database is touched;
all persistent-store behavior is stubbed explicitly in integration tests.
"""
from __future__ import annotations
import asyncio
import copy
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import engine
import agent_service
import view_access


class AgentServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text(encoding="utf-8"))

    def sample(self):
        result=agent_service.prepare_design("Warm wooden dining area","new_design",copy.deepcopy(self.space),[],allow_empty_room=True)
        self.assertEqual(result["status"],"ready")
        self.assertTrue(result["compiled"]["validation"]["ok"])
        return result

    def row(self):
        p=self.sample()
        return {"handle":"imd_"+"a"*32,"version":1,
                "title":"My room","data":p["data"],"layout":p["compiled"]["layout"],
                "solution":p["compiled"]["solution"],"validation":p["compiled"]["validation"],
                "expires_at":"2026-11-12T10:00:00+00:00"}

    def test_tools_public_contract_and_no_unreviewed_assets(self):
        caps=agent_service.capabilities()
        self.assertEqual(caps["tools"],["get_capabilities","create_design","get_design","refine_design","add_furniture","remove_furniture","undo_design","delete_design","get_scene"])
        self.assertEqual(caps["catalog"]["published_approved_assets"],engine.MANIFEST["asset_count"])
        self.assertFalse(caps["photo_upload_available"])
        missing=agent_service.prepare_design("Please furnish the room",space=self.space,items=[])
        self.assertEqual(missing["reason"],"furniture_selection_required")
        self.assertNotIn("assets",caps)

    def test_text_without_measurements_needs_input(self):
        result=agent_service.prepare_design("I want a calm bedroom")
        self.assertEqual(result["status"],"concept")
        self.assertFalse(result["saved"])
        self.assertEqual(result["completion"],"concept_only")
        self.assertIn("width",result["question"])

    def test_photo_is_truthfully_deferred_not_accepted(self):
        result=agent_service.prepare_design("Keep the existing windows",goal="existing_space",
                        media_refs=["media_123"])
        self.assertEqual(result["reason"],"media_upload_not_available")

    def test_prepared_empty_room_is_real_compiled_space(self):
        p=self.sample()
        self.assertEqual(p["compiled"]["solution"]["items"],[])
        self.assertEqual(p["data"]["space"]["shell"]["type"],"rect")

    def test_illegal_furniture_asset_is_not_accepted(self):
        a=engine.MANIFEST["assets"][0]
        with patch.dict(a,{"public_url":"https://assets.example/test.glb","reviewed":False}):
            with self.assertRaises(engine.CloudError) as cm:
                engine.find_asset(a["family"], a["form"], a["params"])
        self.assertEqual(cm.exception.code,"ASSET_NOT_PUBLISHED")

    def test_creator_and_viewer_projection_are_allowlisted(self):
        row=self.row()
        row["secret_hash"]="NEVER_EXPOSE"
        row["internal_ranking"]={"confidential":"private"}
        result=agent_service.render_projection(row)
        self.assertEqual(set(result),{"ok","handle","version","title","expires_at","layout","solution","assumptions","completion","unmet_requirements"})
        self.assertNotIn("data",result)
        self.assertNotIn("secret_hash",repr(result))
        public=agent_service.scene_projection(row)
        self.assertEqual(set(public),{"ok","design_id","revision","status","viewer_url","room","objects","assumptions","affected_item_ids","completion","brief","unmet_requirements"})
        self.assertNotIn("internal_ranking",repr(public))
        self.assertNotIn("glb_url",repr(public))

    def test_edit_intent_compiles_without_furniture(self):
        row=self.row()
        data,compiled,changed=agent_service.revision_transform(row,1,"Keep the window",[
            {"type":"set_intent","notes":"Keep the window"}
        ])
        self.assertTrue(compiled["validation"]["ok"])
        self.assertEqual(data["intent"]["notes"],"Keep the window")
        self.assertIsNone(changed)

    def test_version_conflict_fails(self):
        with self.assertRaises(engine.CloudError) as cm:
            agent_service.revision_transform(self.row(),2,"Change style",[
                {"type":"set_intent","notes":"Change style"}])
        self.assertEqual(cm.exception.code,"VERSION_CONFLICT")

    def test_reject_unknown_edits_and_raw_coordinates(self):
        row=self.row()
        with self.assertRaises(engine.CloudError):
            agent_service.revision_transform(row,1,"Move",[
                {"type":"teleport","coordinates":[1,2,3]}])
        with self.assertRaises(engine.CloudError):
            agent_service.prepare_design("Test",space=self.space,items=[{
                "id":"bad","family":"table","form":"round",
                "place":{"position_cm":[0,0,0]}}])

    def test_refine_needs_single_operation(self):
        with self.assertRaises(engine.CloudError):
            agent_service.revision_transform(self.row(),1,"Change style",[])


class ViewerCapabilityTests(unittest.TestCase):
    SECRET="test-only-view-signing-key-very-long-not-production"

    def test_fragment_capability_validates_isolation_and_expiry(self):
        handle="imd_"+"a"*32
        with patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":self.SECRET}):
            token=view_access.issue(handle,now=1_800_000_000)
            self.assertTrue(view_access.authorize(handle,token,now=1_800_000_100))
            self.assertFalse(view_access.authorize("imd_"+"b"*32,token,now=1_800_000_100))
            # Reusable share link works across reloads/devices, not one-time.
            self.assertTrue(view_access.authorize(handle,token,now=1_800_001_000))
            self.assertTrue(view_access.authorize(handle,token,now=1_800_001_000))
            self.assertTrue(view_access.authorize(handle,token,now=1_800_000_000 + 29*86400))
            self.assertFalse(view_access.authorize(handle,token,now=1_800_000_000 + 30*86400 + 1))
            self.assertFalse(view_access.authorize(handle,token[:-1]+"0",now=1_800_000_100)
                             if token[-1]!="0" else view_access.authorize(handle,token[:-1]+"1",now=1_800_000_100))
            url=view_access.url(handle,"https://interior.world2.co",now=1_800_000_000)
            self.assertIn("#v=",url)
            self.assertNotIn("?v=",url)

    def test_missing_signing_key_fails_closed(self):
        with patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":""}):
            self.assertIsNone(view_access.url("imd_"+"a"*32,"https://interior.world2.co"))
            self.assertFalse(view_access.authorize("imd_"+"a"*32,"bad"))

if __name__=="__main__":
    unittest.main()
