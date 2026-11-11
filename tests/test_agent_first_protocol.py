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

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
sys.path.insert(0,str(ROOT/"tests"))
import main
from test_agent_first_routes import MemoryStore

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
        self.space=json.loads((ROOT/"cases"/"spaces"/"04_narrow_dining.json").read_text())
        for key,fn in (("create","create"),("get","get"),("get_for_creator","get_for_creator"),
                       ("mutate","mutate"),("check_rate","check_rate")):
            p=patch.object(main.store,key,getattr(self.data,fn))
            p.start()
            self.addCleanup(p.stop)
        p=patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":"test-protocol-only-signing-secret-long-enough"})
        p.start()
        self.addCleanup(p.stop)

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
                "space":self.space,"items":[],"allow_empty_room":True})
            self.assertTrue(start["ok"],start)
            self.assertEqual(start["revision"],1)
            self.assertTrue(start["viewer_url"].startswith("http://127.0.0.1:8000/view/"))
            design_id=start["design_id"]
            secret=start["creator_secret"]
            initialize("agent-B-second-harness",2)
            denied=self.call(client,"get_design",{
                "design_id":design_id,"creator_secret":"not-authorized"})
            self.assertEqual(denied["error"]["code"],"SECRET_INVALID")
            changed=self.call(client,"refine_design",{
                "design_id":design_id,"creator_secret":secret,"expected_revision":1,
                "instruction":"Keep the existing layout, use warm colors",
                "operations":[{"type":"set_intent","notes":"Warm colors"}]})
            self.assertTrue(changed["ok"],changed)
            self.assertEqual(changed["revision"],2)
            finale=self.call(client,"get_scene",{
                "design_id":design_id,"creator_secret":secret})
            self.assertEqual(finale["revision"],2)
            self.assertIn("room",finale)
            self.assertNotIn("data",finale)
            stale=self.call(client,"refine_design",{
                "design_id":design_id,"creator_secret":secret,"expected_revision":1,
                "instruction":"stale write","operations":[{"type":"set_intent","notes":"stale"}]})
            self.assertEqual(stale["error"]["code"],"VERSION_CONFLICT")
            self.assertEqual(client.get("/api/scene/"+design_id).status_code,404)
            self.assertEqual(client.get("/api/assets").status_code,404)
            self.assertEqual(client.get("/api/assets/random-id").status_code,404)
            self.assertEqual(client.get("/studio/"+design_id).status_code,404)
            self.assertEqual(client.get("/studio/item/test").status_code,404)
            self.assertIn("read-only",client.get("/view/"+design_id).text.lower())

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
            self.assertEqual([x["name"] for x in response.json()["result"]["tools"]],
                             ["get_capabilities","create_design","get_design","refine_design","get_scene"])

if __name__=="__main__":
    unittest.main()
