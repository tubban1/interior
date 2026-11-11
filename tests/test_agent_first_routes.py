"""FastAPI and MCP handler integration tests without a real database.

This exercises the five registered tools and auth-gated Viewer/REST boundaries.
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

from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))

import agent_service
import engine
import main
import view_access

class MemoryStore:
    def __init__(self):
        self.documents={}
        self.creator="ims_test_secret_private"
        self.counter=0

    def create(self, data, compiled, title=""):
        self.counter+=1
        key="imd_"+f"{self.counter:032x}"
        row={
            "handle":key,"title":title,"data":copy.deepcopy(data),
            "layout":compiled["layout"],"solution":compiled["solution"],
            "validation":compiled["validation"],"version":1,
            "created_at":"2026-11-11T10:00:00+00:00",
            "expires_at":"2026-11-12T10:00:00+00:00",
        }
        self.documents[key]=row
        return copy.deepcopy(row), self.creator

    def get(self,handle):
        return copy.deepcopy(self.documents[handle])

    def get_for_creator(self,handle,secret):
        if secret!=self.creator:
            raise engine.CloudError("SECRET_INVALID","Invalid creator secret")
        return self.get(handle)

    def mutate(self,handle,secret,transform,allow_undo=False,expected_revision=None):
        row=self.get_for_creator(handle,secret)
        if expected_revision is not None and row["version"]!=expected_revision:
            raise engine.CloudError("VERSION_CONFLICT","Stale revision")
        if allow_undo:
            raise engine.CloudError("UNDO_UNAVAILABLE","No previous version")
        data, compiled, _changed=transform(row)
        row.update({"data":data,"layout":compiled["layout"],
                    "solution":compiled["solution"],"validation":compiled["validation"],
                    "version":row["version"]+1})
        self.documents[handle]=row
        return copy.deepcopy(row)

    def check_rate(self,ip,action,limit):
        return True

class AgentFirstIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.db=MemoryStore()
        self.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text())
        self.patches=[
            patch.object(main.store,"create",self.db.create),
            patch.object(main.store,"get",self.db.get),
            patch.object(main.store,"get_for_creator",self.db.get_for_creator),
            patch.object(main.store,"mutate",self.db.mutate),
            patch.object(main.store,"check_rate",self.db.check_rate),
            patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":"test-key-stronger-than-32-characters-not-for-production"})
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

    def create(self):
        r=asyncio.run(main.create_design("Dining room for two",space=self.space,allow_empty_room=True))
        self.assertTrue(r["ok"],r)
        self.assertEqual(r["revision"],1)
        self.assertIn("#v=",r["viewer_url"])
        self.assertEqual(r["creator_secret"],self.db.creator)
        return r

    def test_five_mcp_tools_registered_only(self):
        names=[t.name for t in main.mcp._tool_manager.list_tools()]
        self.assertEqual(names,["get_capabilities","create_design","get_design","refine_design","get_scene"])

    def test_create_edit_get_scene_with_revision(self):
        initial=self.create()
        key=initial["design_id"]
        self.assertEqual(asyncio.run(main.get_design(key,self.db.creator))["revision"],1)
        refine=asyncio.run(main.refine_design(key,self.db.creator,1,"Use warm oak",
                                [{"type":"set_intent","notes":"Warm oak, keep entrance"}]))
        self.assertTrue(refine["ok"],refine)
        self.assertEqual(refine["revision"],2)
        scene=asyncio.run(main.get_scene(key,self.db.creator))
        self.assertEqual(scene["revision"],2)
        self.assertIn("room",scene)
        self.assertNotIn("solution",scene)
        self.assertNotIn("data",scene)
        self.assertFalse(asyncio.run(main.refine_design(key,self.db.creator,1,
                            "Stale", [{"type":"set_intent","notes":"Stale"}]))["ok"])

    def test_invalid_creator_denied_on_get_and_refine(self):
        initial=self.create()
        key=initial["design_id"]
        self.assertEqual(asyncio.run(main.get_design(key,"wrong"))["error"]["code"],"SECRET_INVALID")
        self.assertEqual(asyncio.run(main.get_scene(key,"wrong"))["error"]["code"],"SECRET_INVALID")
        self.assertEqual(asyncio.run(main.refine_design(key,"wrong",1,"Change",[
            {"type":"set_intent","notes":"Change"}]))["error"]["code"],"SECRET_INVALID")

    def test_anonymous_rest_does_not_expose_raw_draft(self):
        initial=self.create()
        key=initial["design_id"]
        token=initial["viewer_url"].split("#v=")[1]
        # REST-only tests avoid restarting MCP's single-use session manager.
        # These routes are served by FastAPI and need no running MCP lifespan.
        client=TestClient(main.app)
        r=client.get("/api/scene/"+key)
        self.assertEqual(r.status_code,404)
        r=client.get("/api/view/"+key)
        self.assertEqual(r.status_code,403)
        r=client.get("/api/view/"+key,headers={"X-Viewer-Capability":"bad"})
        self.assertEqual(r.status_code,403)
        r=client.get("/api/view/"+key,headers={"X-Viewer-Capability":token})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(set(r.json()),{"ok","handle","version","title","expires_at","layout","solution"})
        self.assertNotIn("creator_secret",r.text)
        self.assertNotIn("data",r.json())
        self.assertEqual(r.headers["referrer-policy"],"no-referrer")
        # /view is only a shell; the private scene is fetched with the token.
        shell=client.get("/view/"+key)
        self.assertEqual(shell.status_code,200)
        self.assertNotIn("Dining room for two",shell.text)

    def test_v2_viewer_static_only_no_old_routes_or_backend_tools(self):
        client=TestClient(main.app)
        routes={r.path for r in main.app.routes}
        self.assertTrue({"/api/view/{handle}","/view/{handle}",
                         "/viewer.js","/viewer.css"} <= routes)
        self.assertFalse({"/api/assets","/api/assets/{asset_id}",
                          "/api/scene/{handle}","/studio/{handle}",
                          "/studio/item/{asset_id}","/api/preview/{handle}"} & routes)
        for path in ("/viewer.js","/viewer.css"):
            self.assertEqual(client.get(path).status_code,200)
        shell=client.get("/view/imd_"+"0"*32)
        self.assertEqual(shell.status_code,200)
        self.assertIn("/viewer.js",shell.text)
        self.assertIn("/viewer.css",shell.text)
        self.assertNotIn("/studio.js",shell.text)
        # No generic space draft kind or obsolete tools in the new backend.
        self.assertFalse(hasattr(main,"create_space"))
        self.assertFalse(hasattr(main,"get_catalog"))
        self.assertFalse(hasattr(main,"preview_item"))
        schema=(ROOT/"cloud"/"migrations"/"001_anonymous_drafts.sql").read_text()
        self.assertNotIn("kind IN ('space', 'scene')",schema)

    def test_unsupported_photo_or_no_dimensions_does_not_write(self):
        res=asyncio.run(main.create_design("Bedroom without measurements"))
        self.assertEqual(res["status"],"needs_input")
        media=asyncio.run(main.create_design("Keep my room","existing_space",media_refs=["upload-ref"]))
        self.assertEqual(media["reason"],"media_upload_not_available")
        self.assertEqual(self.db.counter,0)

if __name__=="__main__":
    unittest.main()
