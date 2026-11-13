"""Five-stage data contracts, manual cross-host handoffs and read-only dashboard."""
from __future__ import annotations
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"/"production"))
sys.path.insert(0,str(ROOT/"tools"/"component_factory"))
from five_stage_packet import validate, HandoffRejected, digest, SCHEMA
from five_stage_dashboard import build_report, render_html

SHA = "a"*64
COMMIT = "b"*40


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.ctx = tempfile.TemporaryDirectory()
        self.addCleanup(self.ctx.cleanup)
        self.folder = Path(self.ctx.name)
        self.contract = self.folder/"contract.json"
        self.contract.write_text('{"pinned":"v1"}',encoding="utf8")
        self.contract_sha = digest(self.contract)

    def valid_glb(self):
        doc={"asset":{"version":"2.0"},"nodes":[{"mesh":0}],"scenes":[{"nodes":[0]}],
             "meshes":[{"primitives":[{"attributes":{"POSITION":0},"material":0}]}],
             "materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.5,.6,.4,1]}}]}
        body=json.dumps(doc,separators=(",",":")).encode("utf8")
        body+=b" "*((-len(body))%4)
        return struct.pack("<4sII",b"glTF",2,20+len(body))+struct.pack("<I4s",len(body),b"JSON")+body

    def file(self, name, content):
        p=self.folder/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(content)
        return p

    def packet(self, stage, result, evidence):
        return {
            "schema_version":SCHEMA,"stage":stage,"result":result,
            "task_id":"INT-000001", "attempt_id":"run.000001",
            "contract_sha256":self.contract_sha,
            "source_commit":COMMIT,
            "previous_packet_sha256": SHA if stage>0 else None,
            "executor":{"agent":"claude/sonnet","host":"windows"},
            "created_at":"2026-11-13T18:00:00+01:00",
            "evidence": [
                {"role":role,"path":p.relative_to(self.folder).as_posix(),
                 "sha256":digest(p)}
                for role,p in evidence.items()
            ],
        }

    def test_stage0_contract_and_stage1_plan_are_portable(self):
        p=self.packet(0,"complete",{"contract_snapshot":self.contract})
        self.assertEqual(validate(p,self.folder)["stage"],0)
        p["contract_sha256"]=SHA
        with self.assertRaisesRegex(HandoffRejected,"contract evidence hash"):
            validate(p,self.folder)
        plan=self.file("execution-list.json",b'{"tasks":[]}')
        p=self.packet(1,"planned",{"task_plan":plan})
        p["executor"]={"agent":"chatgpt/gpt-6","host":"mac"}
        self.assertEqual(validate(p,self.folder)["host"],"mac")

    def test_stage2_candidate_needs_actual_attempt_evidence(self):
        glb=self.file("item.glb",self.valid_glb())
        rec=self.file("build.json",b"{}")
        imp=self.file("reimport.json",b"{}")
        p=self.packet(2,"completed",{"candidate_glb":glb,"build_record":rec,"reimport_record":imp})
        self.assertEqual(validate(p,self.folder)["stage"],2)
        glb.write_bytes(b"tampered")
        with self.assertRaisesRegex(HandoffRejected,"Evidence SHA mismatch"):
            validate(p,self.folder)

    def test_stage3_ready_requires_machine_vision_and_image_evidence(self):
        from visual_review_contract import SCORES
        glb=self.file("item.glb",self.valid_glb())  # valid but not final visual proof
        screenshot=self.file("render.png",b"\x89PNG\r\n\x1a\n"+b"x"*400)
        glb_sha=digest(glb)
        capture_sha=digest(screenshot)
        machine=self.file("machine.json",json.dumps({"ok":True,"sha256":glb_sha}).encode())
        review={
            "reviewer":"vision:openai/gpt-6","producer_agent":"anthropic/claude",
            "source_glb_sha256":glb_sha,
            "vision_assessment":{
                "model_id":"vision:openai/gpt-6","glb_sha256":glb_sha,
                "decision":"approve","confidence":.92,
                "scores":{k:4.4 for k in SCORES},
                "issues":[],"visual_evidence_sha256":capture_sha,
            }
        }
        review_path=self.file("vision.json",json.dumps(review).encode())
        evidence={"candidate_glb":glb,"machine_qa":machine,
                  "visual_review":review_path,"viewer_capture":screenshot}
        p=self.packet(3,"ready",evidence)
        self.assertEqual(validate(p,self.folder)["result"],"ready")
        p["evidence"]=[x for x in p["evidence"] if x["role"]!="viewer_capture"]
        with self.assertRaisesRegex(HandoffRejected,"Missing evidence roles"):
            validate(p,self.folder)
        p=self.packet(3,"ready",evidence)
        review["producer_agent"]="vision:openai/gpt-6"
        review_path.write_text(json.dumps(review),encoding="utf8")
        p=self.packet(3,"ready",evidence)
        with self.assertRaisesRegex(HandoffRejected,"independent of producer"):
            validate(p,self.folder)
        review["producer_agent"]="anthropic/claude"
        review["vision_assessment"]["confidence"]=.50
        review_path.write_text(json.dumps(review),encoding="utf8")
        p=self.packet(3,"ready",evidence)
        with self.assertRaisesRegex(HandoffRejected,"confidence"):
            validate(p,self.folder)

    def test_failed_or_blocked_requires_a_reason(self):
        p=self.packet(3,"needs_optimization",{})
        with self.assertRaisesRegex(HandoffRejected,"substantive reason"):
            validate(p,self.folder)
        p["reason"]="Materials need rebuilt from the approved PBR exporter"
        self.assertEqual(validate(p,self.folder)["result"],"needs_optimization")

    def test_stage4_needs_real_publication_proof_roles(self):
        receipt=self.file("release.json",b"{}")
        packet=self.packet(4,"published",{"release_receipt":receipt})
        with self.assertRaisesRegex(HandoffRejected,"Missing evidence roles"):
            validate(packet,self.folder)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for x in ("catalog","cloud","output/production"):
            (self.root/x).mkdir(parents=True,exist_ok=True)
        (self.root/"catalog/s1_acceptance_receipt.v1.json").write_text(json.dumps({
            "existing_source_tasks":88,"new_form_tasks":1120,"prioritized_items":1208,
            "s0_source_digest":SHA,"S2_existing_37_item_legacy_queue_is_stale":True}))
        (self.root/"catalog/s1_priority_plan.v1.json").write_text(json.dumps({
            "tasks":[{"task_id":"INT-1","priority":"P1"},{"task_id":"INT-2","priority":"P2"}]}))
        (self.root/"catalog/model_500_priority_plan.v1.json").write_text(json.dumps({
            "S0_registered_families":46,"first500_new_model_targets":500,
            "models_target_per_night":50,"production_nights":10}))
        (self.root/"catalog/home_inventory_open_world.v4.json").write_text(json.dumps({
            "families":[{"id":"example-a"},{"id":"example-b"}]}))
        (self.root/"cloud/manifest.json").write_text(json.dumps({"asset_count":1,
            "assets":[{"id":"existing","reviewed":False,"public_url":None}]}))

    def test_unknown_metrics_are_not_reported_as_zero(self):
        data=build_report(self.root)
        self.assertEqual(len(data["stages"]),5)
        self.assertEqual(data["stages"][0]["metrics"]["contract_entries"],1208)
        self.assertEqual(data["stages"][0]["metrics"]["total_universe_families"],2)
        self.assertEqual(data["stages"][1]["metrics"]["first_500_new_model_targets"],500)
        self.assertEqual(data["stages"][1]["metrics"]["prioritized_tasks"],2)
        self.assertIsNone(data["stages"][2]["metrics"]["linked_to_current_s1_task_ids"])
        self.assertIsNone(data["stages"][3]["metrics"]["vision_model_calls"])
        self.assertEqual(data["stages"][4]["metrics"]["published_manifest_entries"],0)
        self.assertIn("not measured",render_html(data))

    def test_queue_is_read_only_and_stale_status_visible(self):
        db=self.root/"output/production/s2_queue.sqlite3"
        with closing(sqlite3.connect(db)) as conn:
            conn.executescript("""
            CREATE TABLE tasks(status TEXT NOT NULL,attempts INTEGER NOT NULL);
            CREATE TABLE events(seq INTEGER);
            INSERT INTO tasks VALUES ('ready',0),('leased',2);
            INSERT INTO events VALUES (1);
            """)
        data=build_report(self.root)
        counts=data["stages"][2]["metrics"]
        self.assertEqual(counts["legacy_queue_tasks"],2)
        self.assertEqual(counts["legacy_queue_claim_attempts"],2)
        self.assertEqual(data["stages"][2]["status"],"legacy_queue_not_migrated")


if __name__=="__main__":
    unittest.main()
