"""Review package contract and no-auth security metadata."""
from __future__ import annotations
import json
from pathlib import Path
import sys
import unittest
import struct

ROOT=Path(__file__).resolve().parents[1]
PKG=ROOT/"review_package"
sys.path.insert(0,str(ROOT/"cloud"))
import main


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
        self.assertTrue(all("credential" not in json.dumps(x).lower()
                            for x in review["positive"]))
        mcp=json.loads((PKG/"mcp.json").read_text(encoding="utf8"))
        self.assertEqual(len(mcp["mcpServers"]),1)
        endpoint=mcp["mcpServers"]["interior"]
        self.assertEqual(endpoint["url"],"https://interior.world2.co/mcp")
        self.assertEqual(endpoint["type"],"streamable-http")
        self.assertEqual(endpoint["extensions"]["com.openai"]["auth"]["type"],"none")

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

    def test_noauth_mcp_declares_same_nine_descriptors(self):
        import tool_auth
        self.assertEqual(len(main.mcp._tool_manager.list_tools()),9)
        self.assertEqual(tool_auth.NOAUTH_ONLY,[{"type":"noauth"}])
        self.assertFalse(hasattr(main,"OAUTH_CONFIG"))


if __name__ == "__main__":
    unittest.main()
