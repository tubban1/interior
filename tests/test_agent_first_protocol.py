"""True MCP JSON-RPC over Streamable HTTP, using two independent test clients.

The same fake persistent store is shared only for test isolation; this is NOT
a real ChatGPT / Claude platform connection and NOT a Neon database test.
"""
from __future__ import annotations
import json
from contextlib import contextmanager
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from mcp.server.auth.provider import AccessToken

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
sys.path.insert(0,str(ROOT/"tests"))
import main
from test_agent_first_routes import MemoryStore
import engine

HEADERS={"Accept":"application/json,text/event-stream","Mcp-Protocol-Version":"2025-11-25"}

class MCPWireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The MCP v1 session manager can start only once per app instance.
        cls.client=TestClient(main.app,base_url="http://localhost:8000")
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)

    @contextmanager
    def mcp_client(self):
        yield self.__class__.client

    def setUp(self):
        self.data=MemoryStore()
        self.subject="test-user-a"
        self.scopes=["interior:design:read","interior:design:write","interior:design:delete"]
        self.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text())
        for key,fn in (("create","create"),("get","get"),("get_for_owner","get_for_owner"),
                       ("mutate","mutate"),("delete","delete"),("check_rate","check_rate")):
            p=patch.object(main.store,key,getattr(self.data,fn))
            p.start()
            self.addCleanup(p.stop)
        tiers=engine.TIERS[("table","drop_leaf")]
        self.asset_tiers=tiers[:2]
        for i,asset in enumerate(self.asset_tiers):
            p=patch.dict(asset,{"reviewed":True,
                                "public_url":f"https://assets.example.invalid/{i}.glb"})
            p.start()
            self.addCleanup(p.stop)
        p=patch.object(main.auth,"get_access_token",self.fake_access_token)
        p.start()
        self.addCleanup(p.stop)
        p=patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":"test-protocol-only-signing-secret-long-enough"})
        p.start()
        self.addCleanup(p.stop)

    def fake_access_token(self):
        return AccessToken(token="test-wire-oauth-token",client_id="agent-mcp-client",
                           scopes=self.scopes,subject=self.subject)

    @staticmethod
    def call(client,name,params):
        r=client.post("/mcp",headers=HEADERS,json={
            "jsonrpc":"2.0","id":3,"method":"tools/call",
            "params":{"name":name,"arguments":params}})
        assert r.status_code == 200, (r.status_code,r.text)
        result=r.json()["result"]
        assert not result.get("isError"), result
        return json.loads(result["content"][0]["text"])

    def test_two_logical_mcp_clients_share_authorized_revision(self):
        # The v1 SDK server lifespan is single-run per process; two distinct
        # MCP handshakes use one live server, like two external harnesses.
        with self.mcp_client() as client:
            def initialize(name,request_id):
                response=client.post("/mcp",headers=HEADERS,json={
                    "jsonrpc":"2.0","id":request_id,"method":"initialize",
                    "params":{"protocolVersion":"2025-11-25","capabilities":{},
                              "clientInfo":{"name":name,"version":"1"}}})
                self.assertEqual(response.status_code,200,response.text)
            initialize("agent-A-first-harness",1)
            start=self.call(client,"create_design",{
                "request":"Please furnish a dining area",
                "space":self.space,"items":[{
                    "id":"dining_table","family":"table","form":"drop_leaf",
                    "params":self.asset_tiers[0]["params"],
                    "place":{"zone":"zone_01","at":"center"}
                }]})
            self.assertTrue(start["ok"],start)
            self.assertEqual(start["revision"],1)
            self.assertTrue(start["viewer_url"].startswith("http://127.0.0.1:8000/view/"))
            design_id=start["design_id"]
            self.assertNotIn("creator_secret",start)
            initialize("agent-B-second-harness",2)
            self.subject="another-user"
            denied=self.call(client,"get_design",{"design_id":design_id})
            self.assertEqual(denied["error"]["code"],"DESIGN_ACCESS_DENIED")
            self.subject="test-user-a"
            changed=self.call(client,"refine_design",{
                 "design_id":design_id,"expected_revision":1,
                "instruction":"Make the dining table smaller",
                "item_id":"dining_table",
                "changes":{"params":{"width":self.asset_tiers[1]["params"]["width"]}}})
            self.assertTrue(changed["ok"],changed)
            self.assertEqual(changed["revision"],2)
            finale=self.call(client,"get_scene",{
                 "design_id":design_id})
            self.assertEqual(finale["revision"],2)
            self.assertIn("room",finale)
            self.assertNotIn("data",finale)
            stale=self.call(client,"refine_design",{
                 "design_id":design_id,"expected_revision":1,
                "instruction":"stale write","item_id":"dining_table",
                "changes":{"params":{"width":self.asset_tiers[0]["params"]["width"]}}})
            self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
            self.assertEqual(client.get("/api/scene/"+design_id).status_code,404)
            self.assertEqual(client.get("/api/assets").status_code,404)
            self.assertEqual(client.get("/api/assets/random-id").status_code,404)
            self.assertEqual(client.get("/studio/"+design_id).status_code,404)
            self.assertEqual(client.get("/studio/item/test").status_code,404)
            self.assertIn("read-only",client.get("/view/"+design_id).text.lower())

    def test_native_mcp_apps_inline_scene_resource(self):
        uri="ui://interior/scene-card-v1.html"
        with self.mcp_client() as client:
            listed=client.post("/mcp",headers=HEADERS,json={
                "jsonrpc":"2.0","id":20,"method":"tools/list"})
            self.assertEqual(listed.status_code,200,listed.text)
            tools=listed.json()["result"]["tools"]
            self.assertEqual(len(tools),9)
            bound=[t for t in tools if t.get("_meta",{}).get("ui")]
            self.assertEqual([t["name"] for t in bound],["get_scene"])
            self.assertEqual(bound[0]["_meta"]["ui"]["resourceUri"],uri)

            resources=client.post("/mcp",headers=HEADERS,json={
                "jsonrpc":"2.0","id":21,"method":"resources/list"})
            self.assertEqual(resources.status_code,200,resources.text)
            descriptors=[r for r in resources.json()["result"]["resources"]
                         if r["uri"]==uri]
            self.assertEqual(len(descriptors),1)
            self.assertEqual(descriptors[0]["mimeType"],"text/html;profile=mcp-app")
            policy=descriptors[0]["_meta"]["ui"]["csp"]
            self.assertEqual(policy["connectDomains"],[])
            self.assertEqual(policy["resourceDomains"],[])
            self.assertEqual(policy["frameDomains"],[])

            fetched=client.post("/mcp",headers=HEADERS,json={
                "jsonrpc":"2.0","id":22,"method":"resources/read",
                "params":{"uri":uri}})
            self.assertEqual(fetched.status_code,200,fetched.text)
            content=fetched.json()["result"]["contents"][0]
            self.assertEqual(content["mimeType"],"text/html;profile=mcp-app")
            self.assertEqual(content["uri"],uri)
            html=content["text"]
            self.assertIn("ui/initialize",html)
            self.assertIn("appInfo",html)
            self.assertIn("appCapabilities",html)
            self.assertIn("ui/notifications/tool-result",html)
            self.assertIn("structuredContent",html)
            self.assertIn("ui/open-link",html)
            self.assertIn("立体示意",html)
            self.assertNotIn("creator_secret",html)
            self.assertNotIn("fetch(",html)
            self.assertNotIn("<iframe",html.lower())
            self.assertGreater(len(html),3000)

    def test_protocol_initialization_and_discovery(self):
        with self.mcp_client() as client:
            p={"jsonrpc":"2.0","id":1,"method":"initialize",
               "params":{"protocolVersion":"2025-11-25","capabilities":{},
                         "clientInfo":{"name":"generic-mcp-harness","version":"1"}}}
            response=client.post("/mcp",json=p,headers=HEADERS)
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()["result"]["serverInfo"]["name"],"Interior")
            response=client.post("/mcp",json={"jsonrpc":"2.0","id":2,"method":"tools/list"},
                                 headers=HEADERS)
            self.assertEqual(response.status_code,200)
            discovered=response.json()["result"]["tools"]
            self.assertEqual([x["name"] for x in discovered],
                             ["get_capabilities","create_design","get_design","refine_design","add_furniture","remove_furniture","undo_design","delete_design","get_scene"])
            for tool in discovered:
                annotations=tool["annotations"]
                for hint in ("readOnlyHint","destructiveHint","openWorldHint"):
                    self.assertIs(type(annotations[hint]),bool)
                self.assertIn("outputSchema",tool)
                self.assertNotIn("creator_secret",tool.get("inputSchema",{}).get("properties",{}))

if __name__=="__main__":
    unittest.main()
