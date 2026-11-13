"""Offline tests of immutable asset corpus reconciliation; no Blender/network."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/production"))
import asset_corpus as corpus


class AssetCorpusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name, value in (
            ("cloud/manifest.json", {"asset_count": 1, "assets": []}),
            ("cloud/catalog_index.json", {"count": 1, "items": [{}]}),
            ("catalog/home_inventory_open_world.v4.json", {"families": [{} for _ in range(2973)],
                                                          "counts": {"total_named_Family": 2973}}),
            ("catalog/s0_item_model_inventory.v1.json", {"items": [{} for _ in range(1208)],
                                                         "model_count": 1208}),
            ("catalog/home_parameter_ontology.v1.json", {"semantics": []}),
            ("catalog/home_parameter_domains_open_world.v4.json", {"groups": []}),
            ("catalog/model_500_priority_plan.v1.json", {"selection": []}),
            ("catalog/s0_runtime_source_parameter_snapshot.v1.json", {"forms": []}),
        ):
            file = self.root / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(json.dumps(value), encoding="utf8")
        self.win_a = self.root / "win-a.glb"
        self.win_a.write_bytes(b"glTFa" + b"0" * 64)
        self.win_b = self.root / "win-b.glb"
        self.win_b.write_bytes(b"glTFb" + b"0" * 64)
        self.mac = self.root / "mac.glb"
        self.mac.write_bytes(self.win_a.read_bytes())
        self.sha_a = corpus.digest(self.win_a)
        self.sha_b = corpus.digest(self.win_b)
        self.win_doc = self.root / "windows.json"
        self.mac_doc = self.root / "mac.json"
        self.write_inputs()
        manifest = {"asset_count": 1, "assets": [{
            "id": "chair_dining_1", "family": "chair",
            "form": "dining", "glb_sha256": self.sha_a,
            "public_url": None, "reviewed": False
        }]}
        (self.root / "cloud/manifest.json").write_text(json.dumps(manifest))

    def write_inputs(self):
        self.win_doc.write_text(json.dumps({"glb_versions": [
            {"sha256": self.sha_a, "size": self.win_a.stat().st_size,
             "copies": [{"path": str(self.win_a)}]},
            {"sha256": self.sha_b, "size": self.win_b.stat().st_size,
             "copies": [{"path": str(self.win_b)}]},
        ]}))
        self.mac_doc.write_text(json.dumps({"files": [{
            "sha256": self.sha_a, "size": self.mac.stat().st_size, "path": str(self.mac)
        }]}))

    def test_union_deduplicates_by_sha_not_model_form(self):
        doc = corpus.build(self.win_doc, self.mac_doc, root=self.root, verify_host="mac")
        self.assertEqual(doc["counts"]["file_copies"], 3)
        self.assertEqual(doc["counts"]["unique_glb_sha256"], 2)
        self.assertEqual(doc["counts"]["shared_unique"], 1)
        self.assertEqual(doc["counts"]["windows_only_unique"], 1)
        self.assertEqual(doc["counts"]["mac_only_unique"], 0)
        self.assertEqual(doc["counts"]["manifest_missing_sha"], 0)
        self.assertEqual(corpus.verify_corpus(doc, root=self.root)["published_assets"], 0)
        self.assertEqual([x for x in doc["glb_versions"]
                          if x["sha256"] == self.sha_a][0]["manifest_refs"][0]["family"], "chair")

    def test_missing_manifest_sha_blocks(self):
        manifest_file = self.root / "cloud/manifest.json"
        data = json.loads(manifest_file.read_text())
        data["assets"][0]["glb_sha256"] = "a" * 64
        manifest_file.write_text(json.dumps(data))
        with self.assertRaisesRegex(corpus.CorpusError, "missing"):
            corpus.build(self.win_doc, self.mac_doc, root=self.root)

    def test_changed_local_bytes_block(self):
        self.mac.write_bytes(b"glTFdifferentbytes" + b"1" * 56)
        with self.assertRaisesRegex(corpus.CorpusError, "changed after inventory"):
            corpus.build(self.win_doc, self.mac_doc, root=self.root,
                         verify_host="mac")

    def test_cross_host_conflicting_size_blocks(self):
        data = json.loads(self.mac_doc.read_text())
        data["files"][0]["size"] = 2
        self.mac_doc.write_text(json.dumps(data))
        with self.assertRaisesRegex(corpus.CorpusError, "Invalid GLB byte count"):
            corpus.build(self.win_doc, self.mac_doc, root=self.root)

    def test_parameter_drift_blocks_verify(self):
        doc = corpus.build(self.win_doc, self.mac_doc, root=self.root)
        (self.root / "catalog/home_parameter_ontology.v1.json").write_text('{"drift":true}')
        with self.assertRaisesRegex(corpus.CorpusError, "Parameter/manifest source drift"):
            corpus.verify_corpus(doc, root=self.root)

    def test_cannot_relabel_missing_approval(self):
        doc = corpus.build(self.win_doc, self.mac_doc, root=self.root)
        self.assertEqual({x["release_status"] for x in doc["glb_versions"]},
                         {"unapproved_source_only"})

    def test_cli_writes_portable_lf_bytes(self):
        result = self.root / "source_corpus.json"
        code = corpus.main(["--windows", str(self.win_doc), "--mac", str(self.mac_doc),
                            "--root", str(self.root), "--out", str(result)])
        self.assertEqual(code, 0)
        self.assertNotIn(bytes((13, 10)), result.read_bytes())
        self.assertEqual(corpus.verify_corpus(json.loads(result.read_text()),
                                              root=self.root)["unique_glb_sha256"], 2)


if __name__ == "__main__":
    unittest.main()
