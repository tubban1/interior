"""Destructive GLB test-output cleaner protections, with synthetic files only."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "production"))
from prune_glb_tests import execute, category


def add_glb(path: Path, contents: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents)
    return path


class PruneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.primary = add_glb(self.root / "output/task22/assets/headboard.glb", b"GLB_CANONICAL")
        self.sha = hashlib.sha256(self.primary.read_bytes()).hexdigest()
        manifest = self.root / "cloud/manifest.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"asset_count": 1, "assets": [
            {"id": "headboard", "glb_sha256": self.sha}]}), encoding="utf8")
        self.receipt = self.root / "output/production/prune_report.json"

    def test_plan_and_apply_remove_only_reproducible_test_glbs(self):
        duplicate = add_glb(self.root / "output/task11/determinism/run1/headboard.glb",
                            self.primary.read_bytes())
        generated_scene = add_glb(self.root / "output/task16/views/scene.glb", b"TEST_SCENE")
        candidate = add_glb(self.root / "output/component_factory/runs/review/items/item.glb",
                            b"KEEP_UNREVIEWED_CANDIDATE")
        plan = execute(self.root, None, apply=False, receipt=self.receipt)
        self.assertEqual(plan["planned_files"], 2)
        self.assertFalse(self.receipt.exists())
        self.assertTrue(duplicate.exists())
        result = execute(self.root, None, apply=True, receipt=self.receipt)
        self.assertEqual(result["removed_files"], 2)
        self.assertEqual(result["files_after"], 2)
        self.assertTrue(self.primary.exists())
        self.assertTrue(candidate.exists())
        self.assertFalse(duplicate.exists())
        self.assertFalse(generated_scene.exists())
        self.assertTrue(self.receipt.exists())
        self.assertEqual(execute(self.root, None, apply=False, receipt=self.receipt)["planned_files"], 0)

    def test_refuse_deleting_last_manifest_glb(self):
        self.primary.unlink()
        add_glb(self.root / "output/task11/determinism/run1/headboard.glb",
                b"GLB_CANONICAL")
        with self.assertRaisesRegex(ValueError, "all copies of pinned SHA"):
            execute(self.root, None, apply=True, receipt=self.receipt)
        self.assertFalse(self.receipt.exists())

    def test_protected_ready_file_ignored(self):
        packet_dir = self.root / "output/release_stage3_20261113/headboard"
        ready = add_glb(packet_dir / "asset.glb", b"GLB_STAGE3_READY")
        (packet_dir / "stage3.packet.json").write_text(json.dumps({
            "stage": 3, "result": "ready", "evidence": [
                {"role": "candidate_glb", "path": "asset.glb",
                 "sha256": hashlib.sha256(ready.read_bytes()).hexdigest()}]
        }), encoding="utf8")
        test = add_glb(self.root / "output/task11/determinism/only.glb", b"TEST")
        result = execute(self.root, None, apply=True, receipt=self.receipt)
        self.assertEqual(result["removed_files"], 1)
        self.assertTrue(ready.exists())
        self.assertFalse(test.exists())

    def test_byte_identical_task_snapshots_are_removed_with_canonical_source(self):
        original = add_glb(self.root / "output/items/fixture/item.glb", b"IDENTICAL_FORM")
        duplicate = add_glb(self.root / "output/task15/items/fixture/item.glb", original.read_bytes())
        result = execute(self.root, None, apply=True, receipt=self.receipt)
        self.assertEqual(result["removed_files"], 1)
        self.assertEqual(result["categories"]["identical_task_snapshot"], 1)
        self.assertTrue(original.exists())
        self.assertFalse(duplicate.exists())

    def test_only_known_test_outputs_are_deletable(self):
        self.assertEqual(category(Path("output/task15/determinism/run1/item.glb")),
                         "reproducible_determinism")
        self.assertEqual(category(self.root / "output/task16/scene.glb"),
                         "generated_scene_test")
        self.assertIsNone(category(Path("output/task22/assets/item.glb")))
        self.assertIsNone(category(Path("output/component_factory/runs/x/items/one/item.glb")))


if __name__ == "__main__":
    unittest.main()
