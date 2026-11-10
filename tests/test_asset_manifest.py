"""Self-contained tests for reviewed asset manifest admission (no Blender/network)."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from component_factory.validate_manifest import ManifestError, validate_index  # noqa: E402


def approved_component():
    return {
        "id": "sofa_l_corner_v1",
        "form": "L_corner",
        "version": "1.0.0",
        "glb_sha256": "a" * 64,
        "object_key": "components/sofa/l_corner_v1.glb",
        "bbox_cm": {"width": 240, "depth": 160, "height": 82},
        "material_slots": ["fabric", "leg_metal"],
        "rights": {"approved": True, "source": "self_generated", "license": "original"},
        "qa": {name: True for name in ("geometry", "dimensions", "materials", "visual", "studio", "rights")},
    }


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.location = self.root / "assets" / "manifests"
        (self.location / "families").mkdir(parents=True)

    def save_index(self, families, state="published"):
        p = self.location / "index.v1.json"
        p.write_text(json.dumps({"schema_version": "1.0", "state": state, "families": families}), encoding="utf-8")
        return p

    def save_shard(self, components):
        p = self.location / "families" / "sofa.v1.json"
        p.write_text(json.dumps({"schema_version": "1.0", "family": "sofa", "components": components}), encoding="utf-8")
        return {"family": "sofa", "manifest_path": "assets/manifests/families/sofa.v1.json", "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}

    def test_bootstrap_does_not_claim_published_assets(self):
        p = self.save_index([], state="bootstrap_no_published_assets")
        result = validate_index(p, root=self.root)
        self.assertEqual(result["approved_components"], 0)
        self.assertFalse(result["binary_sha_verified"])

    def test_verified_family_shard(self):
        row = self.save_shard([approved_component()])
        result = validate_index(self.save_index([row]), root=self.root)
        self.assertEqual(result["approved_components"], 1)
        self.assertEqual(result["families"], 1)

    def test_rejects_tampered_shard(self):
        row = self.save_shard([approved_component()])
        p = self.save_index([row])
        shard = self.location / "families" / "sofa.v1.json"
        shard.write_text(shard.read_text() + " ", encoding="utf-8")
        with self.assertRaisesRegex(ManifestError, "SHA256 mismatch"):
            validate_index(p, root=self.root)

    def test_rejects_unsafe_object_and_incomplete_qa(self):
        for mutate in ("path", "qa", "rights", "dimensions"):
            with self.subTest(mutate=mutate):
                component = approved_component()
                if mutate == "path":
                    component["object_key"] = "components/../../secret.glb"
                elif mutate == "qa":
                    component["qa"]["visual"] = False
                elif mutate == "rights":
                    component["rights"]["approved"] = False
                else:
                    component["bbox_cm"]["height"] = -1
                row = self.save_shard([component])
                with self.assertRaises(ManifestError):
                    validate_index(self.save_index([row]), root=self.root)

    def test_rejects_duplicate_component_id(self):
        component = approved_component()
        row = self.save_shard([component, dict(component)])
        with self.assertRaisesRegex(ManifestError, "unique"):
            validate_index(self.save_index([row]), root=self.root)

    def test_rejects_untrusted_index_paths(self):
        row = self.save_shard([approved_component()])
        row["manifest_path"] = "../../secrets.json"
        with self.assertRaisesRegex(ManifestError, "exact project-relative"):
            validate_index(self.save_index([row]), root=self.root)


if __name__ == "__main__":
    unittest.main()
