"""Offline Bloomroom-style GLB release guard and candidate audit regression."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "component_factory"))
from asset_release_audit import scan_baseline, scan_runs, summary, create_gallery
from production_release_guard import (
    ReleaseBlocked, GATES, sha_file, verify_cloud_manifest
)


def glb(*, color=True):
    material = {"name": "Wood", "pbrMetallicRoughness": {"baseColorFactor":[.6,.4,.2,1]}}
    if not color:
        material["pbrMetallicRoughness"] = {}
    doc = {
        "asset":{"version":"2.0"}, "nodes":[{"mesh":0}],
        "scenes":[{"nodes":[0]}], "meshes":[{"primitives":[{"attributes":{"POSITION":0},
                    "material":0}]}], "materials":[material]
    }
    data=json.dumps(doc,separators=(",",":")).encode("utf8")
    data+=b" " * ((-len(data)) % 4)
    size=12+8+len(data)
    return struct.pack("<4sII",b"glTF",2,size)+struct.pack("<I4s",len(data),b"JSON")+data


class CandidateInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.run=self.root/"runs"/"unit-sample"
        self.run.mkdir(parents=True)
        self.asset_id="table_round_aa33"
        self.gfile=self.root/"artifacts"/self.asset_id/(self.asset_id+".glb")
        self.gfile.parent.mkdir(parents=True)
        self.gfile.write_bytes(glb())
        self.sha=sha_file(self.gfile)
        self.manifest=self.root/"cloud_manifest.json"
        self.row={"id":self.asset_id,"family":"table","form":"round",
                  "glb_sha256":self.sha,"size_bytes":self.gfile.stat().st_size,
                  "public_url":None}
        self._save()

    def _save(self):
        self.manifest.write_text(json.dumps({"asset_count":1,"assets":[self.row]}),encoding="utf8")

    def test_valid_baseline_is_machine_pass_not_human_approved(self):
        rows=scan_baseline(self.manifest,self.root/"artifacts")
        self.assertEqual(rows[0]["machine_status"],"pass")
        self.assertEqual(rows[0]["review_status"],"not_reviewed")
        self.assertFalse(rows[0]["published"])
        self.assertEqual(summary(rows)["machine_statuses"],{"pass":1})
        result=self.root/"triage.html"
        create_gallery(rows,result,None)
        self.assertIn("not publication approval",result.read_text(encoding="utf8"))

    def test_missing_or_colorless_is_rejected(self):
        self.gfile.write_bytes(glb(color=False))
        self.row["glb_sha256"]=sha_file(self.gfile)
        self.row["size_bytes"]=self.gfile.stat().st_size
        self._save()
        row=scan_baseline(self.manifest,self.root/"artifacts")[0]
        self.assertEqual(row["machine_status"],"failed")
        self.assertIn("base colour",str(row["issues"]))
        self.gfile.unlink()
        self.assertEqual(scan_baseline(self.manifest,self.root/"artifacts")[0]["machine_status"],"failed")

    def test_run_requires_real_reimport_and_material_fidelity(self):
        obj=self.run/"items"/"sample"
        obj.mkdir(parents=True)
        (obj/"item.glb").write_bytes(glb())
        sha=sha_file(obj/"item.glb")
        (obj/"preview.png").write_bytes(b"preview-fixture-not-actual-photo")
        for fname,data in (
            ("build.json",{"status":"built","source_commit":"trusted_source"}),
            ("inspection.json",{"ok":True,"family":"table","form":"round",
                                "file_sha256":sha}),
            ("import_check.json",{"ok":True,"sha256":sha,
                                  "material_fidelity":{"ok":True}}),
        ):
            (self.run/fname).write_text(json.dumps(data))
        row=scan_runs(self.root/"runs")[0]
        self.assertEqual(row["machine_status"],"pass")
        record=json.loads((self.run/"import_check.json").read_text())
        record["material_fidelity"]={"ok":False}
        (self.run/"import_check.json").write_text(json.dumps(record))
        self.assertEqual(scan_runs(self.root/"runs")[0]["machine_status"],"failed")


class ReleaseReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.sha="a"*64
        self.asset={"id":"table_round_aa33","family":"table","form":"round",
                    "glb_sha256":self.sha,"reviewed":True,
                    "public_url":"https://interior.world2.co/models/releases/table-round-"+self.sha[:8]+".glb"}
        self.manifest=self.root/"cloud_manifest.json"
        self.rel="docs/asset-admissions/table/round/1.0.0-"+self.sha[:8]+".json"
        self.review_file=self.root/self.rel
        self.review_file.parent.mkdir(parents=True)
        self.proof="docs/asset-admissions/table/round/proof.txt"
        self.proof_file=self.root/self.proof
        self.proof_file.write_text("unit evidence; no real model admission",encoding="utf8")
        self.proof_hash=sha_file(self.proof_file)
        self.receipt=self.make_receipt()
        self.write_receipt()

    def make_receipt(self):
        gates={}
        for name in GATES:
            gates[name]={
                "status":"PASS", "reviewer":"human:unit-test-reviewer",
                "proofs":[{"path":self.proof,"sha256":self.proof_hash}],
            }
        gates["geometry"].update(glb_validator_errors=0,reimport_material_fidelity=True)
        gates["visual"]["verdict"]="ADMITTED"
        gates["rights"]["license_verified"]=True
        gates["studio"]["browser_rendered"]=True
        gates["devices"].update(desktop=True,mobile=True)
        gates["staging"].update(deployed_tested=True,remote_sha256=self.sha)
        gates["rollback"]["fallback_tested"]=True
        return {
            "schema_version":"1.0","asset_id":self.asset["id"],
            "family":"table","form":"round","version":"1.0.0",
            "glb_sha256":self.sha,"public_url":self.asset["public_url"],
            "reviewed_at":"2026-11-13T00:00:00Z",
            "reviewer":"human:unit-test-reviewer","gates":gates,
        }

    def write_receipt(self):
        self.review_file.write_text(json.dumps(self.receipt),encoding="utf8")
        self.asset["admission_receipt"]=self.rel
        self.asset["admission_sha256"]=sha_file(self.review_file)
        self.manifest.write_text(json.dumps({"asset_count":1,"assets":[self.asset]}),encoding="utf8")

    def test_valid_pinned_receipt_and_proofs(self):
        self.assertEqual(verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})["published_with_pinned_admission"],1)

    def test_published_asset_without_receipt_blocked(self):
        self.asset.pop("admission_receipt")
        self.asset.pop("admission_sha256")
        self.manifest.write_text(json.dumps({"asset_count":1,"assets":[self.asset]}))
        with self.assertRaises(ReleaseBlocked):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})

    def test_modified_evidence_and_review_receipt_blocked(self):
        self.proof_file.write_text("tampered")
        with self.assertRaisesRegex(ReleaseBlocked,"Evidence modified"):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})
        self.proof_file.write_text("unit evidence; no real model admission")
        self.review_file.write_text(self.review_file.read_text()+" ")
        with self.assertRaisesRegex(ReleaseBlocked,"receipt SHA"):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})

    def test_fake_reviewer_or_missing_staging_blocked(self):
        self.receipt["reviewer"]="agent:fake"
        self.write_receipt()
        with self.assertRaisesRegex(ReleaseBlocked,"human reviewer"):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})
        self.receipt["reviewer"]="human:unit-test-reviewer"
        self.receipt["gates"]["staging"]["deployed_tested"]=False
        self.write_receipt()
        with self.assertRaisesRegex(ReleaseBlocked,"Remote binary SHA"):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})

    def test_wrong_host_and_unsafe_proof_path_blocked(self):
        self.asset["public_url"]="https://untrusted.example/"+self.sha[:8]+".glb"
        self.receipt["public_url"]=self.asset["public_url"]
        self.write_receipt()
        with self.assertRaisesRegex(ReleaseBlocked,"origin policy"):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})
        self.asset["public_url"]="https://interior.world2.co/model-"+self.sha[:8]+".glb"
        self.receipt["public_url"]=self.asset["public_url"]
        self.receipt["gates"]["visual"]["proofs"][0]["path"]="docs/asset-admissions/../../secret.txt"
        self.write_receipt()
        with self.assertRaisesRegex(ReleaseBlocked,"Unsafe evidence"):
            verify_cloud_manifest(self.manifest,root=self.root,allowed_hosts={"interior.world2.co"})


if __name__ == "__main__":
    unittest.main()
