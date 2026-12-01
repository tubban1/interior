"""Unified candidate package contract and actual mixed OAuth discovery metadata."""
from __future__ import annotations
import json
from pathlib import Path
import sys
import unittest
import struct

ROOT=Path(__file__).resolve().parents[1]
PKG=ROOT/"review_package"
sys.path.insert(0,str(ROOT/"cloud"))
import asyncio
import unified_mcp
import mcp_identity
from mcp.types import ListToolsRequest


class SubmissionPackageTests(unittest.TestCase):
    def test_manifest_has_5_positive_3_negative_and_exact_endpoint(self):
        manifest=json.loads((PKG/"plugin.json").read_text(encoding="utf8"))
        review=manifest["extensions"]["com.openai"]["review"]["test_cases"]
        self.assertEqual(len(review["positive"]),5)
        self.assertEqual(len(review["negative"]),3)
        self.assertTrue(all({"description","prompt","tools_triggered","expected_behavior"} <= x.keys()
                            for x in review["positive"]))
        self.assertTrue(all({"description","prompt"} <= x.keys()
                            for x in review["negative"]))
        # Security guidance may mention credentials; reject prompts that ask
        # reviewers to supply secrets instead of banning a harmless word.
        for case in review["positive"]:
            prompt=case["prompt"].lower()
            for unsafe in ("paste your password","paste your token","provide your private key","enter your access token"):
                self.assertNotIn(unsafe,prompt)
        self.assertEqual(review,json.loads((PKG/"review_test_cases.json").read_text(encoding="utf8"))["test_cases"])
        mcp=json.loads((PKG/"mcp.json").read_text(encoding="utf8"))
        self.assertEqual(len(mcp["mcpServers"]),1)
        endpoint=mcp["mcpServers"]["interior"]
        self.assertEqual(endpoint["url"],"https://interior.world2.co/mcp")
        self.assertEqual(endpoint["type"],"streamable-http")
        self.assertEqual(endpoint["extensions"]["com.openai"]["auth"],
                         {"type":"mixed","client":{"mode":"cimd"},"baseScopes":["openid"],"resource":endpoint["url"]})

    def test_legal_urls_and_logos_in_package(self):
        manifest=json.loads((PKG/"plugin.json").read_text(encoding="utf8"))
        listing=manifest["extensions"]["com.openai"]["interface"]
        for field in ("websiteURL","privacyPolicyURL","termsOfServiceURL","supportURL"):
            self.assertTrue(listing[field] == "https://interior.world2.co" or
                            listing[field].startswith("https://interior.world2.co/"))
        for field in ("logo","composerIcon"):
            path=PKG/listing[field]
            self.assertTrue(path.is_file())
            header=path.read_bytes()[:24]
            self.assertEqual(header[:8],b"\x89PNG\r\n\x1a\n")
            width,height=struct.unpack(">II",header[16:24])
            self.assertEqual(width,height)
            self.assertGreaterEqual(width,48)
        self.assertNotIn("demo_recording_url",manifest["extensions"]["com.openai"]["review"])

    def test_unified_mcp_declares_nine_descriptors_and_verified_security(self):
        server=unified_mcp.create_server("https://interior.world2.co")
        async def discover():
            result=await server._mcp_server.request_handlers[ListToolsRequest](ListToolsRequest(method="tools/list"))
            return [t.model_dump(by_alias=True,exclude_none=True) for t in result.root.tools]
        tools=asyncio.run(discover())
        self.assertEqual([t["name"] for t in tools],unified_mcp.TOOL_NAMES)
        self.assertEqual(len(tools),9)
        for tool in tools:
            expected=[{"type":"noauth"}] if tool["name"] in mcp_identity.PUBLIC_TOOLS else [{"type":"oauth2","scopes":["openid"]}]
            self.assertEqual(tool["securitySchemes"],expected)
            self.assertEqual(tool["_meta"]["securitySchemes"],expected)
            self.assertFalse({"project_key","owner_id","password","access_token"} & set(tool["inputSchema"]["properties"]))


if __name__ == "__main__":
    unittest.main()
