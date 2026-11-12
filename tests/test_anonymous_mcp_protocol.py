"""In-process public no-OAuth MCP transport and private key isolation tests.

Uses a fake database; no Neon or production URLs are accessed.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
sys.path.insert(0,str(ROOT/"tests"))

import anonymous_access
import engine
import main
from test_agent_first_routes import MemoryStore

HEADERS={"Accept":"application/json,text/event-stream",
         "Mcp-Protocol-Version":"2025-11-25"}


class AnonymousMemoryStore(MemoryStore):
    def __init__(self):
        super().__init__()
        self.keys={}

    def create_anonymous(self,data,compiled,title=""):
        key=anonymous_access.issue_key()
        row=super().create("anonymous-test-owner",data,compiled,title)
        self.keys[row["handle"]]=anonymous_access.digest(key)
        return row,key

    def check(self,handle,key):
        try:
            self.get(handle)
        except engine.CloudError as exc:
            if exc.code == "DRAFT_NOT_FOUND":
                raise engine.CloudError("DESIGN_ACCESS_DENIED",
                                        "Design not found or access denied") from None
            raise
        anonymous_access.authorize(key,self.keys.get(handle))

    def get_for_anonymous(self,handle,key):
        self.check(handle,key)
        return self.get(handle)

    def mutate_anonymous(self,handle,key,transform,allow_undo=False,expected_revision=None):
        self.check(handle,key)
        return super().mutate(handle,"anonymous-test-owner",transform,
                              allow_undo,expected_revision)

    def delete_anonymous(self,handle,key):
        self.check(handle,key)
        self.keys.pop(handle,None)
        return super().delete(handle,"anonymous-test-owner")


class AnonymousMCPProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # MCP SDK session managers are single-use. Create a fresh isolated
        # anonymous server instead of re-entering main.app after the original
        # OAuth protocol tests have already used its global session manager.
        from contextlib import asynccontextmanager
        from fastapi import FastAPI
        import anonymous_mcp

        cls.server=anonymous_mcp.create_server(
            main.BASE_URL, main.mcp.settings.transport_security)
        import tool_auth
        tool_auth.annotate_tool_list(cls.server, tool_auth.ANONYMOUS_OR_OAUTH)

        @asynccontextmanager
        async def lifespan(_app):
            async with cls.server.session_manager.run():
                yield

        isolated=FastAPI(lifespan=lifespan)
        isolated.mount("/",cls.server.streamable_http_app())
        cls.client=TestClient(isolated,base_url="http://localhost:8000")
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)

    def setUp(self):
        self.memory=AnonymousMemoryStore()
        self.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text())
        patches=[
            patch.object(main.store,"create_anonymous",self.memory.create_anonymous),
            patch.object(main.store,"get_for_anonymous",self.memory.get_for_anonymous),
            patch.object(main.store,"mutate_anonymous",self.memory.mutate_anonymous),
            patch.object(main.store,"delete_anonymous",self.memory.delete_anonymous),
            patch.object(main.request_limit,"allow",return_value=True),
            patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":
                "anonymous-test-signing-key-long-enough-not-for-production"}),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def invoke(self,name,params):
        resp=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":3,"method":"tools/call",
            "params":{"name":name,"arguments":params}})
        self.assertEqual(resp.status_code,200,resp.text)
        result=resp.json()["result"]
        self.assertFalse(result.get("isError"),result)
        return json.loads(result["content"][0]["text"])

    def test_anonymous_tools_list_with_no_bearer_token(self):
        # Isolated test host explicitly mounts the no-auth server. Production
        # app only mounts it when an operator enables the feature flag.
        self.assertNotIn("/anonymous", [route.path for route in main.app.routes])
        self.assertIn("/", [route.path for route in main.app.routes])
        response=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":1,"method":"initialize",
            "params":{"protocolVersion":"2025-11-25","capabilities":{},
                      "clientInfo":{"name":"anonymous-test","version":"1"}}})
        self.assertEqual(response.status_code,200,response.text)
        r=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":2,"method":"tools/list","params":{}})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(len(r.json()["result"]["tools"]),9)
        for tool in r.json()["result"]["tools"]:
            expected=[{"type":"noauth"},{"type":"oauth2","scopes":["openid"]}]
            self.assertEqual(tool["securitySchemes"],expected)
            self.assertEqual(tool["_meta"]["securitySchemes"],expected)
        self.assertEqual(
            self.invoke("get_capabilities",{})["mcp_endpoint"],
            "/mcp")
        resources=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":5,"method":"resources/list","params":{}})
        self.assertEqual(resources.status_code,200,resources.text)
        uris=[r["uri"] for r in resources.json()["result"]["resources"]]
        self.assertIn("ui://interior/scene-card-v1.html",uris)
        content=self.client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":6,"method":"resources/read",
            "params":{"uri":"ui://interior/scene-card-v1.html"}})
        self.assertEqual(content.status_code,200,content.text)
        self.assertIn("text/html",content.json()["result"]["contents"][0]["mimeType"])

    def test_design_key_is_required_and_designs_are_isolated(self):
        def create():
            return self.invoke("create_design",{
                "request":"An empty dining room","space":self.space,
                "allow_empty_room":True})
        a,b=create(),create()
        self.assertTrue(a["ok"],a)
        self.assertNotEqual(a["design_key"],b["design_key"])
        self.assertRegex(a["design_key"],r"^idk1_[A-Za-z0-9_-]{43}$")
        self.assertNotIn("design_key",a["viewer_url"])
        self.assertNotIn("design_key",str(self.memory.documents))

        for key in ("",b["design_key"],"idk1_bad"):
            r=self.invoke("get_scene",{"design_id":a["design_id"],"design_key":key})
            self.assertEqual(r["error"]["code"],"DESIGN_ACCESS_DENIED")
        ok=self.invoke("get_scene",{
            "design_id":a["design_id"],"design_key":a["design_key"]})
        self.assertTrue(ok["ok"])
        forbidden=self.invoke("delete_design",{
            "design_id":a["design_id"],"design_key":b["design_key"]})
        self.assertEqual(forbidden["error"]["code"],"DESIGN_ACCESS_DENIED")
        deleted=self.invoke("delete_design",{
            "design_id":a["design_id"],"design_key":a["design_key"]})
        self.assertTrue(deleted["deleted"])
        after=self.invoke("get_design",{
            "design_id":a["design_id"],"design_key":a["design_key"]})
        self.assertEqual(after["error"]["code"],"DESIGN_ACCESS_DENIED")

if __name__=="__main__":
    unittest.main()
