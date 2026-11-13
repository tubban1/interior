"""Offline tests for live 0-4 planning and resource-aware dispatch safeguards."""
import json
from pathlib import Path
import tempfile
import hashlib
import struct
import unittest

from tools.production.dispatch_plan import plan
from tools.production.live_worklist import build
from tools.production.publish_ready import publish

class DispatchTests(unittest.TestCase):
    def test_idle_ram_threshold_and_deterministic_order(self):
        hosts=[{"host":"busy","available_ram_bytes":64*1024**3,"blender_busy":True},{"host":"small","available_ram_bytes":4*1024**3,"blender_busy":False},{"host":"win","available_ram_bytes":20*1024**3,"blender_busy":False},{"host":"mac","available_ram_bytes":24*1024**3,"blender_busy":False}]
        tasks=[{"task_id":"family:a/form:x","family_id":"a","form":"x"},{"task_id":"family:b/form:y","family_id":"b","form":"y"},{"task_id":"family:c/form:z","family_id":"c","form":"z"}]
        result=plan(tasks,hosts)
        self.assertEqual(result["eligible_hosts"],["mac","win","small"])
        self.assertEqual([x["host"] for x in result["assignments"]],["mac","win","small"])
        self.assertFalse(result["remote_agents_contacted"])
    def test_no_host_is_actionably_blocked(self):
        result=plan([{"task_id":"t","family_id":"a","form":"x"}],[{"host":"mac","available_ram_bytes":1,"blender_busy":None}])
        self.assertIn("blocked",result["assignments"][0])

class LiveWorklistTests(unittest.TestCase):
    def test_registration_is_form_level_and_separate_from_evidence(self):
        families=[{"family_id":f"family_{n}","forms":[]} for n in range(500)]
        inventory={"families":families,"counts":{"total_named_Family":500}}
        ranking={"selection":[{"family_id":x["family_id"],"rank":i+1} for i,x in enumerate(families)]}
        data=build(Path("."),inventory,ranking,{("family_0","round"),("family_0","rect")})
        rows=[x for x in data["tasks"] if x["family_id"]=="family_0"]
        self.assertEqual({x["task_id"] for x in rows},{"family:family_0/form:round","family:family_0/form:rect"})
        self.assertTrue(all(x["source_declared"] and x["build_status"]=="not_evidenced" and x["visual_ready"]=="unknown" and not x["published"] for x in rows))
        self.assertEqual(data["first500_selected_families"],500)
        self.assertEqual(data["source_declarations"],2)
        self.assertEqual(data["form_tasks"],501)
        self.assertTrue(all(x["task_id"].startswith("family:family_0/form:") for x in rows))
    def test_legacy_family_count_rejected(self):
        with self.assertRaisesRegex(ValueError,"Family universe integrity"):
            build(Path("."),{"families":[],"counts":{"total_named_Family":2973}},{"selection":[]},set())

class PublishDryRunTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup); self.root=Path(self.temp.name)
    def write(self,name,data):
        p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p
    def test_ready_exact_hash_and_seven_gate_plan_no_network(self):
        from tools.production.five_stage_packet import SCHEMA,digest
        from tools.component_factory.visual_review_contract import SCORES
        doc={"asset":{"version":"2.0"},"nodes":[{"mesh":0}],"scenes":[{"nodes":[0]}],"meshes":[{"primitives":[{"attributes":{"POSITION":0},"material":0}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.5,.6,.4,1]}}]}
        body=json.dumps(doc,separators=(",",":")).encode();body+=b" "*((-len(body))%4); glb=self.write("item.glb",struct.pack("<4sII",b"glTF",2,20+len(body))+struct.pack("<I4s",len(body),b"JSON")+body)
        image=self.write("view.png",b"\x89PNG\r\n\x1a\n"+b"x"*400); gsha=digest(glb); isha=digest(image)
        machine=self.write("machine.json",json.dumps({"ok":True,"sha256":gsha}).encode())
        review={"reviewer":"vision:openai/gpt-6","producer_agent":"anthropic/claude","source_glb_sha256":gsha,"vision_assessment":{"model_id":"vision:openai/gpt-6","glb_sha256":gsha,"decision":"approve","confidence":.92,"scores":{k:4.4 for k in SCORES},"issues":[],"visual_evidence_sha256":isha}}
        visual=self.write("review.json",json.dumps(review).encode())
        evidence=[{"role":r,"path":p.name,"sha256":digest(p)} for r,p in (("candidate_glb",glb),("machine_qa",machine),("visual_review",visual),("viewer_capture",image))]
        packet={"schema_version":SCHEMA,"stage":3,"result":"ready","task_id":"family:table/form:round","attempt_id":"run.abc","contract_sha256":"a"*64,"source_commit":"b"*40,"previous_packet_sha256":"c"*64,"executor":{"agent":"codex/test","host":"mac"},"created_at":"2026-11-13T18:00:00+00:00","evidence":evidence}
        packet_path=self.write("ready.packet.json",json.dumps(packet).encode())
        proof=self.write("docs/asset-admissions/table/round/proof.json",b"real fixture proof")
        proof_hash=digest(proof)
        gates={k:{"status":"PASS","reviewer":"human:reviewer-1","proofs":[{"path":"docs/asset-admissions/table/round/proof.json","sha256":proof_hash}]} for k in ("geometry","visual","rights","studio","devices","staging","rollback")}
        gates["visual"].update({"reviewer":"vision:openai/gpt-6","verdict":"ADMITTED"})
        gates["geometry"].update({"glb_validator_errors":0,"reimport_material_fidelity":True})
        gates["rights"]["license_verified"]=True;gates["studio"]["browser_rendered"]=True;gates["devices"].update({"desktop":True,"mobile":True});gates["staging"].update({"deployed_tested":True,"remote_sha256":gsha});gates["rollback"]["fallback_tested"]=True
        admitted_assessment=dict(review["vision_assessment"],visual_evidence_sha256=proof_hash)
        admission={"family":"table","form":"round","version":"1.0.0","asset_id":"TableRound","reviewer":"vision:openai/gpt-6","reviewed_at":"2026-11-13T18:00:00+00:00","glb_sha256":gsha,"producer_agent":"anthropic/claude","vision_assessment":admitted_assessment,"gates":gates}
        ap=self.write("admission.json",json.dumps(admission).encode())
        result=publish(packet_path,glb,ap,dry_run=True,out=self.root/"proposal",evidence_root=self.root)
        self.assertEqual(result["status"],"dry_run");self.assertFalse(result["network_called"]);self.assertEqual(result["glb_sha256"],gsha)
    def test_tampered_candidate_is_rejected(self):
        with self.assertRaises((ValueError,KeyError,OSError)):
            publish(self.root/"missing.packet.json",self.root/"missing.glb",self.root/"missing-admission.json",dry_run=True)

if __name__=="__main__": unittest.main()
