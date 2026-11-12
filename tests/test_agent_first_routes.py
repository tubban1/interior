"""FastAPI and MCP handler integration tests without a real database.

This exercises all nine registered tools and auth-gated Viewer/REST boundaries.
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
from mcp.server.auth.provider import AccessToken

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))

import agent_service
import engine
import main
import view_access

class MemoryStore:
    def __init__(self):
        self.documents={}
        self.owner="test-user-a"
        self.counter=0
        self.history={}
        self.retry_keys={}

    def create(self, owner_id, data, compiled, title="", idempotency_key=None):
        if idempotency_key:
            key=(owner_id,idempotency_key)
            fingerprint=main.store._request_fingerprint(data)
            if key in self.retry_keys:
                existing,old_hash=self.retry_keys[key]
                if old_hash!=fingerprint:
                    raise engine.CloudError("IDEMPOTENCY_CONFLICT","Retry key conflicts with previous request")
                return self.get(existing)
        self.counter+=1
        key="imd_"+f"{self.counter:032x}"
        row={
            "handle":key,"owner_id":owner_id,"title":title,"data":copy.deepcopy(data),
            "layout":compiled["layout"],"solution":compiled["solution"],
            "validation":compiled["validation"],"version":1,
            "created_at":"2026-11-11T10:00:00+00:00",
            "expires_at":"2026-11-12T10:00:00+00:00",
        }
        self.documents[key]=row
        self.history[key]=[]
        if idempotency_key:
            self.retry_keys[(owner_id,idempotency_key)]=(key,fingerprint)
        return copy.deepcopy(row)

    def get(self,handle):
        if handle not in self.documents:
            raise engine.CloudError("DRAFT_NOT_FOUND","Design not found")
        return copy.deepcopy(self.documents[handle])

    def get_for_owner(self,handle,owner_id):
        row=self.get(handle)
        if row["owner_id"]!=owner_id:
            raise engine.CloudError("DESIGN_ACCESS_DENIED","Design not found or access denied")
        return row

    def list_for_owner(self,owner_id,limit=8):
        rows=[r for r in self.documents.values() if r["owner_id"]==owner_id]
        rows.sort(key=lambda r:r["handle"],reverse=True)
        return [{
            "design_id":r["handle"],"title":r["title"],"revision":r["version"],
            "item_count":len((r["solution"] or {}).get("items",[])),
            "updated_at":r["created_at"],"expires_at":r["expires_at"]
        } for r in rows[:limit]]

    def mutate(self,handle,owner_id,transform,allow_undo=False,expected_revision=None):
        row=self.get_for_owner(handle,owner_id)
        if expected_revision is not None and row["version"]!=expected_revision:
            raise engine.CloudError("VERSION_CONFLICT","Stale revision")
        self.history.setdefault(handle,[])
        if allow_undo:
            if not self.history[handle]:
                raise engine.CloudError("UNDO_UNAVAILABLE","No previous revision")
            before=self.history[handle].pop()
            row.update({k:copy.deepcopy(before[k]) for k in
                        ("data","layout","solution","validation")})
            row["version"]+=1
        else:
            data, compiled, _changed=transform(row)
            self.history[handle].append(copy.deepcopy(row))
            row.update({"data":data,"layout":compiled["layout"],
                        "solution":compiled["solution"],"validation":compiled["validation"],
                        "version":row["version"]+1})
        self.documents[handle]=row
        return copy.deepcopy(row)

    def delete(self,handle,owner_id):
        self.get_for_owner(handle,owner_id)
        del self.documents[handle]
        self.history.pop(handle,None)
        for k,v in list(self.retry_keys.items()):
            if v[0]==handle:
                del self.retry_keys[k]

class AgentFirstIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.db=MemoryStore()
        self.subject="test-user-a"
        self.scopes=["interior:design:read","interior:design:write","interior:design:delete"]
        self.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text())
        self.patches=[
            patch.object(main.store,"create",self.db.create),
            patch.object(main.store,"get",self.db.get),
            patch.object(main.store,"get_for_owner",self.db.get_for_owner),
            patch.object(main.store,"list_for_owner",self.db.list_for_owner),
            patch.object(main.store,"mutate",self.db.mutate),
            patch.object(main.store,"delete",self.db.delete),
            patch.object(main.request_limit,"allow",return_value=True),
            patch.object(main.auth,"get_access_token",self.fake_access_token),
            patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":"test-key-stronger-than-32-characters-not-for-production"})
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

    def fake_access_token(self):
        return AccessToken(token="unit-test-token",client_id="test-agent",scopes=self.scopes,
                           subject=self.subject)

    def create(self):
        r=asyncio.run(main.create_design("Dining room for two",space=self.space,allow_empty_room=True))
        self.assertTrue(r["ok"],r)
        self.assertEqual(r["revision"],1)
        self.assertIn("#v=",r["viewer_url"])
        self.assertNotIn("creator_secret",r)
        return r

    def test_nine_mcp_tools_registered_with_safety_annotations(self):
        tools=main.mcp._tool_manager.list_tools()
        self.assertEqual([t.name for t in tools],[
            "get_capabilities","create_design","get_design","refine_design",
            "add_furniture","remove_furniture","undo_design","delete_design","get_scene"])
        readonly={"get_capabilities","get_design","get_scene"}
        destructive={"refine_design","remove_furniture","undo_design","delete_design"}
        for t in tools:
            self.assertIsNotNone(t.annotations,t.name)
            a=t.annotations
            self.assertIs(a.readOnlyHint,t.name in readonly,t.name)
            self.assertIs(a.destructiveHint,t.name in destructive,t.name)
            self.assertIs(a.openWorldHint,False,t.name)
            self.assertTrue(t.description and len(t.description)>40,t.name)

    def test_full_design_lifecycle_add_edit_remove_undo_delete(self):
        initial=self.create()
        key=initial["design_id"]
        self.assertEqual(asyncio.run(main.get_design(key))["revision"],1)
        tiers=engine.TIERS[("table","drop_leaf")]
        self.assertGreaterEqual(len(tiers),2)
        item={"id":"dining_table","family":"table","form":"drop_leaf",
              "params":copy.deepcopy(tiers[0]["params"]),
              "place":{"zone":"zone_01","at":"center"}}
        with patch.dict(tiers[0],{"reviewed":True,"public_url":"https://assets.example.invalid/a.glb"}), \
             patch.dict(tiers[1],{"reviewed":True,"public_url":"https://assets.example.invalid/b.glb"}):
            added=asyncio.run(main.add_furniture(key,1,item))
            self.assertTrue(added["ok"],added)
            self.assertEqual(added["revision"],2)
            change={"params":{"width":tiers[1]["params"]["width"]}}
            edited=asyncio.run(main.refine_design(key,2,"Make the dining table smaller",
                                                  "dining_table",change))
            self.assertTrue(edited["ok"],edited)
            self.assertEqual(edited["revision"],3)
            stale=asyncio.run(main.refine_design(key,2,"Stale",
                                                  "dining_table",change))
            self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
            self.subject="test-user-other"
            try:
                self.assertEqual(asyncio.run(main.remove_furniture(key,3,"dining_table"))["error"]["code"],"DESIGN_ACCESS_DENIED")
            finally:
                self.subject="test-user-a"
            removed=asyncio.run(main.remove_furniture(key,3,"dining_table"))
            self.assertEqual(removed["revision"],4)
            self.assertEqual(asyncio.run(main.get_scene(key))["objects"],[])
            undone=asyncio.run(main.undo_design(key,4))
            self.assertEqual(undone["revision"],5)
            scene=asyncio.run(main.get_scene(key))
            self.assertEqual(scene["revision"],5)
            self.assertEqual([o["id"] for o in scene["objects"]],["dining_table"])
        self.subject="test-user-other"
        try:
            self.assertEqual(asyncio.run(main.delete_design(key))["error"]["code"],"DESIGN_ACCESS_DENIED")
        finally:
            self.subject="test-user-a"
        deleted=asyncio.run(main.delete_design(key))
        self.assertEqual(deleted,{"ok":True,"deleted":True})
        self.assertEqual(asyncio.run(main.get_design(key))["error"]["code"],"DRAFT_NOT_FOUND")

    def test_refine_requires_specific_item_and_changes(self):
        initial=self.create()
        result=asyncio.run(main.refine_design(initial["design_id"],1,
                                               "Change sofa to beige"))
        self.assertEqual(result["status"],"needs_input")
        self.subject="test-user-other"
        try:
            denied=asyncio.run(main.refine_design(initial["design_id"],1,
                                                  "Change sofa to beige"))
            self.assertEqual(denied["error"]["code"],"DESIGN_ACCESS_DENIED")
        finally:
            self.subject="test-user-a"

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
        self.assertEqual(set(r.json()),{"ok","handle","version","title","expires_at","layout","solution","assumptions","completion","unmet_requirements"})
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
        schema=(ROOT/"cloud"/"migrations"/"001_owner_designs.sql").read_text()
        self.assertNotIn("kind IN ('space', 'scene')",schema)

    def test_unsupported_photo_or_no_dimensions_does_not_write(self):
        res=asyncio.run(main.create_design("Bedroom without measurements"))
        self.assertEqual(res["status"],"concept")
        self.assertFalse(res["saved"])
        media=asyncio.run(main.create_design("Keep my room","existing_space",media_refs=["upload-ref"]))
        self.assertEqual(media["reason"],"media_upload_not_available")
        self.assertEqual(self.db.counter,0)

if __name__=="__main__":
    unittest.main()
