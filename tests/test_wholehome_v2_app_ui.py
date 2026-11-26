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

    def test_v1_has_no_v2_editor_resource(self):
        with patch.dict(os.environ,{"INTERIOR_WHOLEHOME_V2_ENABLED":"0"}):
            service=create_server("https://preview.example")
        async def audit():
            self.assertEqual(len(await service.list_tools()),9)
            self.assertNotIn(URI,{str(r.uri) for r in await service.list_resources()})
        asyncio.run(audit())

if __name__=="__main__":unittest.main()
