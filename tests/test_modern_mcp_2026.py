"""Single-exchange 2026-07-28 transport proof without touching live drafts."""
from __future__ import annotations
import json
import unittest
from fastapi import FastAPI,Request
from fastapi.testclient import TestClient
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import anonymous_mcp,modern_mcp,tool_auth

class ModernMCPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mcp=anonymous_mcp.create_server("http://localhost:8000")
        tool_auth.annotate_tool_list(cls.mcp,tool_auth.NOAUTH_ONLY)
        app=FastAPI()
        @app.post("/mcp")
        async def dispatch(request:Request):
            return await modern_mcp.handle(request,cls.mcp)
        cls.client=TestClient(app,base_url="http://localhost:8000")

    def call(self,method:str,params=None,*,name=None,meta=None,headers=None):
        hdr={"Mcp-Protocol-Version":"2026-07-28","Mcp-Method":method}
        if name is None and method=="resources/read":
            name=(params or {}).get("uri")
        if name is None and method=="prompts/get":
            name=(params or {}).get("name")
        if name:hdr["Mcp-Name"]=name
        hdr.update(headers or {})
        data={"jsonrpc":"2.0","id":7,"method":method,
              "params":{"_meta":meta or {
                  "io.modelcontextprotocol/protocolVersion":"2026-07-28",
                  "io.modelcontextprotocol/clientCapabilities":{},
                  "io.modelcontextprotocol/clientInfo":{"name":"test","version":"1"}}}}
        data["params"].update(params or {})
        return self.client.post("/mcp",json=data,headers=hdr)

    def test_discover_stateless(self):
        r=self.call("server/discover")
        self.assertEqual(r.status_code,200,r.text)
        payload=r.json()["result"]
        self.assertEqual(payload["resultType"],"complete")
        self.assertIn("2026-07-28",payload["supportedVersions"])
        self.assertIn("2025-11-25",payload["supportedVersions"])
        self.assertIn("io.modelcontextprotocol/serverInfo",payload["_meta"])
        self.assertEqual(payload["cacheScope"],"public")

    def test_all_nine_tools_have_titles_no_oauth(self):
        r=self.call("tools/list")
        self.assertEqual(r.status_code,200,r.text)
        result=r.json()["result"]
        self.assertEqual(result["resultType"],"complete")
        self.assertEqual(len(result["tools"]),9)
        for tool in result["tools"]:
            self.assertTrue(tool["title"],tool["name"])
            self.assertEqual(tool["securitySchemes"],[{"type":"noauth"}])
            self.assertEqual(tool["_meta"]["securitySchemes"],[{"type":"noauth"}])

    def test_read_only_catalog_through_tools_and_resources(self):
        r=self.call("tools/call",{"name":"create_design","arguments":{
            "goal":"catalog_search","request":"床头柜"}},
            name="create_design")
        self.assertEqual(r.status_code,200,r.text)
        result=r.json()["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(result["resultType"],"complete")
        self.assertFalse(result["structuredContent"]["saved"])
        self.assertEqual(result["structuredContent"]["catalog"]["results"][0]["family"],"bedside_table")
        x=self.call("resources/read",{"uri":"interior://catalog/family/armchair/0"})
        self.assertEqual(x.status_code,200,x.text)
        forms=json.loads(x.json()["result"]["contents"][0]["text"])["forms"]
        self.assertIn("recliner",{f["form"] for f in forms})

    def test_resource_headers_are_required_and_base64_supported(self):
        import base64
        uri="interior://catalog/form/sofa/three_seat"
        response=self.call("resources/read",{"uri":uri})
        self.assertEqual(response.status_code,200,response.text)
        value=json.loads(response.json()["result"]["contents"][0]["text"])
        self.assertEqual(value["source_parameters"]["width"]["maximum"],290)
        self.assertEqual(response.json()["result"]["ttlMs"],0)
        self.assertEqual(response.json()["result"]["cacheScope"],"private")
        # OpenAI plugin scanner reads the tool's ui:// card and validates
        # this exact 2026 ReadResource result shape.
        ui=self.call("resources/read",{"uri":"ui://interior/scene-card-v1.html"})
        self.assertEqual(ui.status_code,200,ui.text)
        ui_result=ui.json()["result"]
        self.assertEqual(ui_result["resultType"],"complete")
        self.assertEqual(ui_result["ttlMs"],0)
        self.assertEqual(ui_result["cacheScope"],"private")
        self.assertEqual(ui_result["contents"][0]["uri"],"ui://interior/scene-card-v1.html")
        self.assertIn("text/html",ui_result["contents"][0]["mimeType"])
        name="=?base64?"+base64.b64encode(uri.encode("utf8")).decode("ascii")+"?="
        response=self.call("resources/read",{"uri":uri},headers={"Mcp-Name":name})
        self.assertEqual(response.status_code,200,response.text)
        response=self.call("resources/read",{"uri":uri},headers={"Mcp-Name":"bad"})
        self.assertEqual(response.status_code,400)
        self.assertEqual(response.json()["error"]["code"],-32020)
        response=self.call("resources/read",{"uri":uri},headers={"Mcp-Name":"=?base64?bad?="})
        self.assertEqual(response.status_code,400)

    def test_error_signaling_and_header_mismatch(self):
        x=self.call("tools/call",{"name":"get_scene","arguments":{
            "design_id":"imd_"+"a"*32,"design_key":"not_a_key"}},name="get_scene")
        self.assertEqual(x.status_code,200,x.text)
        self.assertTrue(x.json()["result"]["isError"])
        self.assertFalse(x.json()["result"]["structuredContent"]["ok"])
        x=self.call("tools/call",{"name":"get_capabilities","arguments":{}},name="get_scene")
        self.assertEqual(x.status_code,400)
        x=self.call("tools/list",headers={"Mcp-Method":"bad"})
        self.assertEqual(x.status_code,400)
        self.assertEqual(x.json()["error"]["code"],-32020)
        x=self.call("server/discover",meta={
            "io.modelcontextprotocol/protocolVersion":"2025-11-25",
            "io.modelcontextprotocol/clientCapabilities":{}})
        self.assertEqual(x.status_code,400)
        self.assertEqual(x.json()["error"]["code"],-32020)
        x=self.call("initialize",{"protocolVersion":"2026-07-28"})
        self.assertEqual(x.status_code,404)

if __name__=="__main__":unittest.main()
