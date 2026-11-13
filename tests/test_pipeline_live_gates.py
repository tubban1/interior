"""Fail-closed offline tests of real 0-4 handoff security gates.

All asset images/GLBs here are explicitly synthetic fixtures. No tool calls,
network, cloud objects or actual model approvals happen in these tests.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest

from tools.production.five_stage_packet import SCHEMA, digest, validate
from tools.production.stage_blob import stage
from tools.production.vision_review import review_images
from tools.component_factory.visual_review_contract import SCORES

SOURCE_SHA = "b"*40
CONTRACT_SHA = "a"*64
IMAGE = bytes.fromhex("89504e470d0a1a0a") + b"test-fixture-png-data-not-a-real-render"


class StageBlobContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        scene = {
            "asset":{"version":"2.0"}, "nodes":[{"mesh":0}],
            "scenes":[{"nodes":[0]}],
            "meshes":[{"primitives":[{"attributes":{"POSITION":0},"material":0}]}],
            "materials":[{"pbrMetallicRoughness":{"baseColorFactor":[0.5,0.6,0.4,1]}}],
        }
        raw = json.dumps(scene,separators=(",",":")).encode()
        raw += b" " * ((-len(raw)) % 4)
        glb_data = struct.pack("<4sII", b"glTF",2,20+len(raw))
        glb_data += struct.pack("<I4s",len(raw),b"JSON")+raw
        self.glb = self.put("item.glb",glb_data)
        self.glb_sha = digest(self.glb)
        self.png = self.put("render.png",IMAGE)
        machine = self.put("machine.json",json.dumps(
            {"ok":True,"sha256":self.glb_sha}).encode())
        review = {
            "reviewer":"vision:openai/gpt-6",
            "producer_agent":"anthropic/claude",
            "source_glb_sha256":self.glb_sha,
            "vision_assessment":{
                "model_id":"vision:openai/gpt-6",
                "glb_sha256":self.glb_sha,
                "decision":"approve","confidence":0.96,
                "scores":{k:4.5 for k in SCORES},
                "issues":[],
                "visual_evidence_sha256":digest(self.png),
            },
        }
        visual = self.put("review.json",json.dumps(review).encode())
        ev=[{"role":role,"path":path.name,"sha256":digest(path)}
            for role,path in (("candidate_glb",self.glb),
                              ("machine_qa",machine),
                              ("visual_review",visual),
                              ("viewer_capture",self.png))]
        packet={
            "schema_version":SCHEMA,"stage":3,"result":"ready",
            "task_id":"family:table/form:square",
            "attempt_id":"attempt.test",
            "contract_sha256":CONTRACT_SHA,
            "source_commit":SOURCE_SHA,
            "previous_packet_sha256":"c"*64,
            "executor":{"agent":"codex/test","host":"windows"},
            "created_at":"2026-11-13T17:15:00+00:00",
            "evidence":ev,
        }
        self.packet=self.put("ready.packet.json",json.dumps(packet).encode())
        self.rights=self.put("rights.json",json.dumps(
            {"asset_glb_sha256":self.glb_sha,
             "source_commit":SOURCE_SHA,
             "source":"self_generated",
             "license_verified":True}).encode())
        assert validate(packet,self.root)["result"]=="ready"

    def put(self, name, blob):
        path=self.root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(blob)
        return path

    def stage(self,**kw):
        return stage(self.packet,self.glb,family="table",form="square",
                     version="1.0.0",rights_path=self.rights,
                     out=self.root/"stage.json",**kw)

    def test_no_network_dry_run_and_identity(self):
        report=self.stage(dry_run=True)
        self.assertFalse(report["network_called"])
        self.assertEqual(report["glb_sha256"],self.glb_sha)
        self.assertNotIn("staged_url",report)
        self.assertFalse((self.root/"stage.json").exists())

    def test_safe_mocked_upload_confirms_remote_sha(self):
        policy=json.loads(
            (Path(__file__).resolve().parents[1]/
             "catalog/release_storage_policy.v1.json").read_text())
        host=policy["connected_blob_public_host"]
        calls=[]
        def upload(path,key):
            calls.append((path,key))
            return "https://"+host+"/"+key
        report=self.stage(dry_run=False,upload=upload,download=lambda url:self.glb_sha)
        self.assertEqual(report["remote_sha256"],self.glb_sha)
        self.assertEqual(report["state"],"staging_only_not_published")
        self.assertTrue((self.root/"stage.json").exists())
        self.assertEqual(len(calls),1)

    def test_host_confusion_or_binary_corruption_fail_closed(self):
        with self.assertRaisesRegex(ValueError,"pinned"):
            self.stage(dry_run=False,
                upload=lambda path,key:"https://untrusted.example/"+key,
                download=lambda url:self.glb_sha)
        policy=json.loads(
            (Path(__file__).resolve().parents[1]/
             "catalog/release_storage_policy.v1.json").read_text())
        url="https://"+policy["connected_blob_public_host"]+"/"
        with self.assertRaisesRegex(ValueError,"Remote GLB bytes differ"):
            self.stage(dry_run=False,
                upload=lambda path,key:url+key,
                download=lambda _:"0"*64)
        self.assertFalse((self.root/"stage.json").exists())

    def test_rights_mismatch_and_tampered_candidate_denied(self):
        self.rights.write_text(json.dumps(
            {"asset_glb_sha256":"0"*64,"license_verified":True,
             "source_commit":SOURCE_SHA,"source":"self_generated"}))
        with self.assertRaisesRegex(ValueError,"rights proof"):
            self.stage(dry_run=True)
        self.glb.write_bytes(self.glb.read_bytes()+b"tamper")
        with self.assertRaises((ValueError,KeyError)):
            self.stage(dry_run=True)


class IndependentVisionContractTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.images=[]
        for name in ("view_1.png","view_2.png"):
            path=self.root/name
            path.write_bytes(IMAGE)
            self.images.append(path)
        self.sha="a"*64

    def run_mock(self,reply,*,producer="anthropic/claude",out="review1",
                 previous_repairs=0):
        def runner(args,last):
            self.assertIn("--image",args)
            self.assertIn("--output-schema",args)
            last.write_text(json.dumps(reply),encoding="utf8")
            return True
        return review_images(
            self.images,self.sha,producer,out=self.root/out,
            codex="codex",runner=runner,attempt_id="case1",
            previous_repairs=previous_repairs)

    @staticmethod
    def scores(decision,score,issues):
        return {"decision":decision,"confidence":0.93,
                "scores":{k:score for k in SCORES},"issues":issues}

    def test_valid_independent_vision_is_only_visual_approval(self):
        result=self.run_mock(self.scores("approve",4.5,[]))
        self.assertEqual(result["status"],"visual_approved_pending_other_gates")
        self.assertNotIn("rights_approved",result)
        self.assertEqual(
            json.loads((self.root/"review1/visual_review.json").read_text())
                 ["vision_assessment"]["visual_evidence_sha256"],
            digest(self.images[0]))

    def test_model_issue_prevents_falsely_claimed_approval(self):
        result=self.run_mock(self.scores("approve",3.0,["Visible gap"]))
        self.assertEqual(result["status"],"needs_optimization")
        self.assertTrue((self.root/"review1/optimizer_handoff.json").exists())
        self.assertTrue(result["must_produce_new_glb_sha"])
        self.assertTrue(result["next_attempt_required"])

    def test_two_failed_repairs_block_without_relabel_as_ready(self):
        result=self.run_mock(
            self.scores("needs_optimization",2.5,["Invalid joining"]),
            previous_repairs=2)
        self.assertEqual(result["status"],"blocked_after_two_repairs")
        self.assertFalse(result["next_attempt_required"])

    def test_no_self_review_no_reuse_of_review_directory(self):
        with self.assertRaisesRegex(ValueError,"Producer cannot"):
            self.run_mock(self.scores("approve",5,[]),
                          producer="vision:openai/codex-cli")
        self.run_mock(self.scores("approve",4.7,[]))
        with self.assertRaisesRegex(ValueError,"already exists"):
            self.run_mock(self.scores("approve",4.7,[]))


if __name__=="__main__":
    unittest.main()
