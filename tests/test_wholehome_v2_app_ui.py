"""ChatGPT MCP Apps UI registration and private state contract."""
from __future__ import annotations
import asyncio
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from anonymous_mcp import create_server
from mcp.types import AnyUrl

URI="ui://interior/wholehome-editor-v1.html"

class WholeHomeChatGPTUI(unittest.TestCase):
    def test_v2_meta_resource_and_frozen_tool_count(self):
        with patch.dict(os.environ,{"INTERIOR_WHOLEHOME_V2_ENABLED":"1"}):
            service=create_server("https://preview.example")
        async def audit():
            tools={t.name:t for t in await service.list_tools()}
            self.assertEqual(len(tools),16)
            for name in ("create_home","get_home_scene"):
                self.assertEqual(tools[name].meta["ui"]["resourceUri"],URI)
            resources={str(r.uri):r for r in await service.list_resources()}
            self.assertIn(URI,resources)
            self.assertEqual(resources[URI].mimeType,"text/html;profile=mcp-app")
            body=await service.read_resource(AnyUrl(URI))
            html=body[0].content
            self.assertIn("get_home_scene",html)
            self.assertIn("edit_home",html)
            self.assertIn("undo_home",html)
            self.assertIn("saveDoor",html)
            self.assertNotIn("localStorage",html)
            self.assertNotIn("sessionStorage",html)
            self.assertNotIn("project_key=",html)
        asyncio.run(audit())

    def test_v2_tool_labels_and_public_viewer_are_chinese(self):
        import asyncio
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED": "1"}):
            service=create_server("https://preview.example")
        async def check():
            tools={t.name:t for t in await service.list_tools()}
            for name in ("plan_home","create_home","get_home","edit_home",
                         "undo_home","get_home_scene","delete_home"):
                self.assertIn("\u5168\u5c4b", tools[name].title)
                self.assertIn("\u5168\u5c4b", tools[name].description)
        asyncio.run(check())
        html=(ROOT/"cloud/ui/wholehome.html").read_text("utf8")
        self.assertIn("\u623f\u95f4\u4e0e\u5bb6\u5177",html)
        self.assertNotIn("Loading verified project",html)
        js=(ROOT/"cloud/public/wholehome-viewer.js").read_text("utf8")
        self.assertIn(r"\u53a8\u623f",js)
        self.assertIn(r"\u6c34\u69fd",js)
        self.assertIn(r"\u7076\u5177",js)
        editor=(ROOT/"cloud/wholehome/ui/wholehome-card-v1.html").read_text("utf8")
        self.assertIn('id="saveItem"',editor)
        self.assertIn('"move_furniture"',editor)
        self.assertIn('id="itemX"',editor)
        self.assertIn('id="itemY"',editor)


    def test_edit_home_description_survives_actual_tools_list(self):
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED":"1"}):
            service=create_server("https://preview.example")
        async def audit():
            tools={t.name:t for t in await service.list_tools()}
            desc=tools["edit_home"].description
            self.assertIn("move_furniture", desc)
            self.assertIn("\u79fb\u52a8\u5df2\u53d1\u5e03", desc)
            self.assertIn("position_floor_cm:[x,y]", desc)
            self.assertNotIn("?", desc)
            self.assertIn("expected_revision", desc)
            self.assertIn("furnish_space", desc)
            self.assertIn("set_opening", desc)
        asyncio.run(audit())

    def test_preview_csp_accepts_exact_vercel_host_not_wildcard(self):
        host="interior-agent-preview-qa-example.vercel.app"
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED":"1",
                                      "VERCEL_ENV":"preview","VERCEL_URL":host}):
            service=create_server("https://"+host)
        async def audit():
            resources={str(r.uri):r for r in await service.list_resources()}
            meta=resources[URI].meta["ui"]["csp"]
            self.assertIn("https://"+host,meta["connectDomains"])
            self.assertIn("https://"+host,meta["resourceDomains"])
            self.assertNotIn("https://*.vercel.app",meta["connectDomains"])
        asyncio.run(audit())

    def test_production_csp_does_not_include_preview_hosts(self):
        with patch.dict(os.environ, {"INTERIOR_WHOLEHOME_V2_ENABLED":"1",
                                      "VERCEL_ENV":"production",
                                      "VERCEL_URL":"interior-agent-preview-qa-example.vercel.app"}):
            service=create_server("https://interior.world2.co")
        async def audit():
            resources={str(r.uri):r for r in await service.list_resources()}
            meta=resources[URI].meta["ui"]["csp"]
            self.assertFalse(any(x.endswith(".vercel.app") for x in meta["connectDomains"]))
        asyncio.run(audit())

    def test_v1_has_no_v2_editor_resource(self):
        with patch.dict(os.environ,{"INTERIOR_WHOLEHOME_V2_ENABLED":"0"}):
            service=create_server("https://preview.example")
        async def audit():
            self.assertEqual(len(await service.list_tools()),9)
            self.assertNotIn(URI,{str(r.uri) for r in await service.list_resources()})
        asyncio.run(audit())

if __name__=="__main__":unittest.main()
