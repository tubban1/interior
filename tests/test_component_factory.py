"""Portable Component Factory acceptance and tampering tests (no Blender)."""
from pathlib import Path
import json
import hashlib
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from component_factory import workflow as factory  # noqa: E402


def fake_glb() -> bytes:
    doc = {
        "asset": {"version": "2.0", "generator": "test-fixture"},
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3"}],
        "bufferViews": [{"buffer": 0, "byteLength": 36}],
        "buffers": [{"byteLength": 36}],
    }
    data = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    data += b" " * ((4 - len(data) % 4) % 4)
    raw = b"\0" * 36
    return (struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(data) + 8 + len(raw))
            + struct.pack("<II", len(data), factory.CHUNK_JSON) + data
            + struct.pack("<II", len(raw), 0x004E4942) + raw)


class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.patch_out = mock.patch.object(factory, "OUT", self.root / "output" / "component_factory")
        self.patch_runs = mock.patch.object(factory, "RUNS", self.root / "output" / "component_factory" / "runs")
        self.patch_lib = mock.patch.object(factory, "LIBRARY", self.root / "output" / "component_factory" / "library")
        self.patch_root = mock.patch.object(factory, "ROOT", self.root)
        for patch in (self.patch_out, self.patch_runs, self.patch_lib, self.patch_root):
            patch.start()
            self.addCleanup(patch.stop)

    def candidate(self):
        folder = factory.checked_run("test-run-01")
        unit = folder / "items" / "table_round_fake"
        unit.mkdir(parents=True)
        glb = unit / "item.glb"
        glb.write_bytes(fake_glb())
        (unit / "preview.png").write_bytes(b"pretend_png")
        factory.save_json(unit / "item.json", {
            "family": "table", "form": "round",
            "actual_params": {"diameter": 90},
            "bbox_cm": {"size": [90.0, 90.0, 74.0]},
        })
        factory.save_json(folder / "build.json", {
            "status": "built", "source_commit": "c" * 40,
            "request": {"family": "table", "form": "round", "params": {}},
        })
        factory.save_json(folder / "import_check.json", {"ok": True, "sha256": factory.sha(glb),
                                                         "material_fidelity": {"ok": True, "errors": []}})
        return folder, glb

    def review(self, folder, glb):
        (folder / "studio.png").write_bytes(b"studio_evidence")
        (folder / "material_closeup.png").write_bytes(b"material_evidence")
        item = next((folder / "items").glob("*/preview.png"))
        approval = {
            "reviewer": "human:interior-test",
            "approved": True,
            "source_glb_sha256": factory.sha(glb),
            "qa": {field: True for field in factory.QA_CHECKS},
            "rights": {"approved": True, "source": "self_generated", "license": "original"},
            "material_slots": ["wood"],
            "evidence": {"visual": str(item.relative_to(folder)).replace("\\", "/"),
                         "studio": "studio.png", "materials": "material_closeup.png"},
        }
        review = folder / "review.json"
        factory.save_json(review, approval)
        return review

    def test_header_and_scene_inspection(self):
        folder, glb = self.candidate()
        report = factory.inspect_run("test-run-01")
        self.assertTrue(report["ok"])
        self.assertEqual(report["bbox_cm"]["width"], 90)
        self.assertEqual(report["geometry"]["mesh_count"], 1)
        self.assertTrue((folder / "inspection.json").is_file())

    def test_tampering_invalidates_import_check(self):
        folder, glb = self.candidate()
        glb.write_bytes(fake_glb() + b"0" * 4)
        with self.assertRaises(factory.FactoryError):
            factory.inspect_run("test-run-01")

    def test_reimport_without_material_fidelity_is_rejected(self):
        # task23 P0: a GLB that only parses (no colour/UV evidence after Blender re-import) fails.
        folder, glb = self.candidate()
        for check in ({"ok": True, "sha256": factory.sha(glb)},
                      {"ok": True, "sha256": factory.sha(glb),
                       "material_fidelity": {"ok": False, "errors": ["Interior/oak: no UV map"]}}):
            factory.save_json(folder / "import_check.json", check)
            with self.assertRaises(factory.FactoryError):
                factory.inspect_run("test-run-01")

    def test_missing_studio_evidence_refuses_stage(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        (folder / "studio.png").unlink()
        with self.assertRaises(factory.FactoryError):
            factory.stage(type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})())
        self.assertFalse(factory.LIBRARY.exists())

    def test_incomplete_qa_refuses_stage(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        doc = factory.read_json(review)
        doc["qa"]["visual"] = False
        factory.save_json(review, doc)
        with self.assertRaises(factory.FactoryError):
            factory.stage(type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})())

    def test_wrong_glb_hash_refuses_stage(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        doc = factory.read_json(review)
        doc["source_glb_sha256"] = "f" * 64
        factory.save_json(review, doc)
        with self.assertRaises(factory.FactoryError):
            factory.stage(type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})())

    def test_approved_asset_stages_immutably(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        args = type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})()
        result = factory.stage(args)
        self.assertEqual(result["status"], "local_approved_not_cloud_published")
        library = Path(result["folder"])
        self.assertTrue((library / (factory.sha(glb) + ".glb")).is_file())
        metadata = factory.read_json(library / "metadata.json")
        self.assertFalse(metadata["cloud_verified"])
        with self.assertRaises(factory.FactoryError):
            factory.stage(args)

    def test_path_validation(self):
        with self.assertRaises(factory.FactoryError):
            factory.checked_run("../unsafe")
        with self.assertRaises(factory.FactoryError):
            factory.checked_run("UPPER")
        folder, glb = self.candidate()
        with self.assertRaises(factory.FactoryError):
            factory.resolve_evidence(folder, "../../secret")

    def test_rejects_non_glb_bytes(self):
        folder, glb = self.candidate()
        glb.write_bytes(b"not-a-glb" * 10)
        with self.assertRaises(factory.FactoryError):
            factory.inspect_glb(glb)


if __name__ == "__main__":
    unittest.main()
