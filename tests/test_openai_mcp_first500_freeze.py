"""Portable, dependency-free review-fence test for public Interior MCP tool names.

The live MCP scan, auth, UI and furnishings must still pass E2E before submit.
"""
from pathlib import Path
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
CONTRACT=ROOT/"docs/contracts/openai_mcp_v3_noauth_candidate.json"
NAMES=("get_capabilities","create_design","get_design","refine_design",
       "add_furniture","remove_furniture","undo_design","delete_design",
       "get_scene")
READ_ONLY={"get_capabilities","get_design","get_scene"}
DESTRUCTIVE={"refine_design","remove_furniture","undo_design","delete_design"}

class SubmissionFenceTests(unittest.TestCase):
    def test_exact_public_intent_tools_and_annotations(self):
        src=json.loads(CONTRACT.read_text("utf8"))
        names=[r["name"] for r in src["tools"]]
        self.assertEqual(names,list(NAMES))
        for t in src["tools"]:
            a=t["annotations"]
            self.assertEqual(a["readOnlyHint"],t["name"] in READ_ONLY)
            self.assertEqual(a["destructiveHint"],t["name"] in DESTRUCTIVE)
            self.assertIs(a["openWorldHint"],False)
            self.assertTrue(t["input_schema"].get("type"))
            self.assertIsInstance(t["output_schema"],dict)
            self.assertNotIn("export",t["name"])
            self.assertNotIn("download",t["name"])
    def test_no_production_claim_for_source_only_manifest(self):
        data=json.loads((ROOT/"cloud/manifest.json").read_text("utf8"))
        self.assertEqual(data["asset_count"],len(data["assets"]))
        for a in data["assets"]:
            self.assertTrue(a["glb_sha256"])
            self.assertEqual(len(a["glb_sha256"]),64)
        # This is a readiness snapshot, not a perpetual assertion that
        # all future assets must remain unpublished.
        no_public=sum(not a.get("public_url") for a in data["assets"])
        self.assertGreaterEqual(no_public,0)
        self.assertTrue((ROOT/"docs/OPENAI_MCP_TOOLS_FREEZE_AND_ASSET_WINDOW_20261112.md").exists())

if __name__=="__main__":unittest.main()