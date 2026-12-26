"""Offline finalizer integration using explicit SYNTHETIC seven-gate proof fixtures.

These tests simulate prior independent proof and remote GET bytes; they never
claim production review, rights, browser QA or deployment occurred.
"""
from __future__ import annotations
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from tools.production.five_stage_packet import SCHEMA,digest,validate
from tools.production.publish_ready import publish, ROOT
from tools.component_factory.visual_review_contract import SCORES
from tools.component_factory.production_release_guard import GATES,verify_cloud_manifest

SHA0="a"*64
COMMIT="b"*40


class FinalizeProofTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        d={"asset":{"version":"2.0"},"nodes":[{"mesh":0}],
           "scenes":[{"nodes":[0]}],"meshes":[{"primitives":[{
               "attributes":{"POSITION":0},"material":0}]}],
           "materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.5,.6,.4,1]}}]}
        body=json.dumps(d,separators=(",",":")).encode()
        body+=b" "*((-len(body))%4)
        glb=struct.pack("<4sII",b"glTF",2,20+len(body))+struct.pack("<I4s",len(body),b"JSON")+body
        self.glb=self.write("item.glb",glb)
        self.s= digest(self.glb)
        meta=self.write("item.json",json.dumps({"family":"table","form":"square",
            "bbox_cm":{"min":[-45,-45,0],"max":[45,45,74],"size":[90,90,74]},
            "actual_params":{"side":90},"metadata":{
                "mount":"floor","role":"dining","support_surfaces":[],
                "description":"synthetic test metadata"}}).encode())
        image=self.write("view.png",bytes.fromhex("89504e470d0a1a0a")+b"fixture-preview")
        isha=digest(image)
        machine=self.write("machine.json",json.dumps({"ok":True,"sha256":self.s,
            "item_metadata_sha256":digest(meta),
            "blender_reimport":True,"facts":{"bbox_cm":[90,90,74]}}).encode())
        visual={
            "reviewer":"vision:openai/gpt-6","producer_agent":"anthropic/claude",
            "source_glb_sha256":self.s,
            "vision_assessment":{"model_id":"vision:openai/gpt-6","glb_sha256":self.s,
              "decision":"approve","confidence":0.95,
              "scores":{x:4.5 for x in SCORES},"issues":[],
              "visual_evidence_sha256":isha}}
        review=self.write("review.json",json.dumps(visual).encode())
        evidence=[{"role":role,"path":file.name,"sha256":digest(file)}
                  for role,file in (("candidate_glb",self.glb),("machine_qa",machine),
                                   ("visual_review",review),("viewer_capture",image),
                                   ("item_metadata",meta))]
        packet={"schema_version":SCHEMA,"stage":3,"result":"ready",
                "task_id":"family:table/form:square","attempt_id":"attempt.test",
                "contract_sha256":SHA0,"source_commit":COMMIT,
                "previous_packet_sha256":"c"*64,
                "executor":{"agent":"codex/test","host":"windows"},
                "created_at":"2026-11-13T18:00:00+00:00","evidence":evidence}
        self.packet=self.write("ready.packet.json",json.dumps(packet).encode())
        validate(packet,self.root)
        # These proof files are synthetic fixtures only. No real QA claims.
        proof_path="docs/asset-admissions/table/square/evidence.txt"
        proof=self.write(proof_path,b"synthetic seven-gate fixture")
        visual_proof="docs/asset-admissions/table/square/visual.png"
        self.write(visual_proof,image.read_bytes())
        gates={}
        for name in GATES:
            path=visual_proof if name=="visual" else proof_path
            gates[name]={"status":"PASS",
                "reviewer":"vision:openai/gpt-6" if name=="visual" else "system:test-fixture",
                "proofs":[{"path":path,"sha256":digest(self.root/path)}]}
        gates["visual"]["verdict"]="ADMITTED"
        gates["geometry"].update(glb_validator_errors=0,reimport_material_fidelity=True,
                                item_metadata_sha256=digest(meta),
                                measured_bbox_cm=[90,90,74])
        gates["rights"].update(license_verified=True,reviewer="human:test-fixture")
        gates["studio"].update(browser_rendered=True)
        gates["devices"].update(desktop=True,mobile=True)
        gates["staging"].update(deployed_tested=True,remote_sha256=self.s)
        gates["rollback"].update(fallback_tested=True)
        self.admission=self.write("admission.json",json.dumps({
            **visual,
            "asset_id":"table_square_test",
            "family":"table","form":"square","version":"1.0.0",
            "glb_sha256":self.s,
            "reviewed_at":"2026-11-13T18:01:00+00:00","gates":gates,
        }).encode())
        policy=json.loads((Path(__file__).resolve().parents[1]/
                           "catalog/release_storage_policy.v1.json").read_text())
        key=policy["immutable_path_template"].format(
            family="table",form="square",version="1.0.0",sha256=self.s)
        self.url="https://"+policy["connected_blob_public_host"]+"/"+key
        self.staged=self.write("staged.json",json.dumps({
            "state":"staging_only_not_published","network_called":True,
            "task_id":packet["task_id"],"glb_sha256":self.s,"remote_sha256":self.s,
            "key":key,"source_commit":COMMIT,"staged_url":self.url}).encode())

    def write(self,name,raw):
        f=self.root/name;f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(raw);return f

    def publish(self,**kw):
        return publish(self.packet,self.glb,self.admission,
                       dry_run=False,out=self.root/"proposed",
                       evidence_root=self.root,staged_receipt=self.staged,**kw)

    def test_finalizer_emits_guarded_full_manifest_proposal_not_live(self):
        with patch("tools.production.publish_ready.urllib.request.urlopen",
                   side_effect=lambda *_args,**_kw:io.BytesIO(self.glb.read_bytes())):
            result=self.publish()
        self.assertEqual(result["status"],"remote_verified_manifest_proposal_not_live")
        self.assertEqual(result["remote_sha256"],self.s)
        self.assertTrue(Path(result["manifest_proposal"]).is_file())
        baseline=json.loads((ROOT/"cloud/manifest.json").read_text(encoding="utf-8"))
        prior=sum(x.get("reviewed") is True for x in baseline["assets"])
        # A new release preserves every previous pinned admission and proof.
        self.assertEqual(result["release_guard"]["published_with_pinned_admission"],prior+1)
        manifest=json.loads(Path(result["manifest_proposal"]).read_text(encoding="utf-8"))
        self.assertEqual(manifest["asset_count"],baseline["asset_count"]+1)
        self.assertEqual(sum(x.get("reviewed") is True for x in manifest["assets"]),prior+1)

    def test_item_metadata_tamper_after_qa_is_rejected(self):
        path=self.root/"item.json"
        item=json.loads(path.read_text())
        item["bbox_cm"]["max"]=[500,500,1000]
        item["bbox_cm"]["size"]=[1000,1000,1000]
        path.write_text(json.dumps(item))
        with patch("tools.production.publish_ready.urllib.request.urlopen") as fetch:
            with self.assertRaisesRegex(ValueError,"(?:metadata SHA|Evidence SHA)"):
                self.publish()
            fetch.assert_not_called()
        self.assertFalse((self.root/"proposed").exists())

    def test_disagreement_with_real_blender_reimport_bbox_is_rejected(self):
        # Stage-3 machine GLB SHA remains exact but the *reported* geometry
        # is not the same size as source's approved item.json.
        machine_path=self.root/"machine.json"
        machine=json.loads(machine_path.read_text())
        machine["facts"]["bbox_cm"]=[600,600,600]
        machine_path.write_text(json.dumps(machine))
        packet=json.loads(self.packet.read_text())
        for evidence in packet["evidence"]:
            if evidence["role"]=="machine_qa":
                evidence["sha256"]=digest(machine_path)
        self.packet.write_text(json.dumps(packet))
        with patch("tools.production.publish_ready.urllib.request.urlopen") as fetch:
            with self.assertRaisesRegex(ValueError,"reimport bbox"):
                self.publish()
            fetch.assert_not_called()

    def test_falsified_approved_reimport_dimensions_are_rejected(self):
        admission=json.loads(self.admission.read_text())
        admission["gates"]["geometry"]["measured_bbox_cm"]=[1000,1000,1000]
        self.admission.write_text(json.dumps(admission))
        with patch("tools.production.publish_ready.urllib.request.urlopen") as fetch:
            with self.assertRaisesRegex(ValueError,"measured reimport bbox"):
                self.publish()
            fetch.assert_not_called()

    def test_missing_independent_metadata_sha_is_rejected(self):
        admission=json.loads(self.admission.read_text())
        admission["gates"]["geometry"].pop("item_metadata_sha256")
        self.admission.write_text(json.dumps(admission))
        with patch("tools.production.publish_ready.urllib.request.urlopen") as fetch:
            with self.assertRaisesRegex(ValueError,"admission"):
                self.publish()
            fetch.assert_not_called()

    def test_missing_ready_metadata_evidence_is_rejected(self):
        packet=json.loads(self.packet.read_text())
        packet["evidence"]=[x for x in packet["evidence"] if x["role"]!="item_metadata"]
        self.packet.write_text(json.dumps(packet))
        with patch("tools.production.publish_ready.urllib.request.urlopen") as fetch:
            with self.assertRaisesRegex(ValueError,"Stage-3 Ready"):
                self.publish()
            fetch.assert_not_called()

    def test_no_staging_receipt_prevents_publication(self):
        with self.assertRaisesRegex(ValueError,"First stage"):
            publish(self.packet,self.glb,self.admission,dry_run=False,
                    out=self.root/"proposal",evidence_root=self.root,
                    staged_receipt=None)

    def test_no_real_remote_get_integrity_no_proposal(self):
        with patch("tools.production.publish_ready.urllib.request.urlopen",
                   side_effect=lambda *_args,**_kw:io.BytesIO(b"wrong glb")):
            with self.assertRaisesRegex(ValueError,"Current remote GET SHA"):
                self.publish()
        self.assertFalse((self.root/"proposed").exists())

    def test_non_pinned_staging_host_denied_without_network(self):
        staged=json.loads(self.staged.read_text())
        staged["staged_url"]="https://attacker.example/"+staged["key"]
        self.staged.write_text(json.dumps(staged))
        with self.assertRaisesRegex(ValueError,"exact configured"):
            self.publish()
        self.assertFalse((self.root/"proposed").exists())


if __name__=="__main__":
    unittest.main()
