"""Machine QA never silently promotes a candidate to published."""
from __future__ import annotations
import json
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"/"component_factory"))
from release_readiness import audit


class ReleaseReadinessTests(unittest.TestCase):
    def test_unreviewed_machine_pass_remains_unpublished(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            run=root/"runs"/"pass"
            run.mkdir(parents=True)
            (run/"build.json").write_text(json.dumps({"status":"done"}))
            (run/"inspection.json").write_text(json.dumps({
                "ok":True,"family":"table","form":"round",
                "file_sha256":"a"*64,"source_commit":"abc"}))
            (run/"import_check.json").write_text(json.dumps({"ok":True,"sha256":"a"*64,"material_fidelity":{"ok":True}}))
            result=audit(root/"runs",root/"library",root/"manifest.json")
            self.assertEqual(result["stage_counts"],{"visual_review_required":1})
            self.assertEqual(result["published_manifest_entries"],0)
            self.assertEqual(len(result["review_queue"]),1)

    def test_malformed_review_cannot_promote(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            run=root/"runs"/"only"
            run.mkdir(parents=True)
            for name,body in (
                ("build.json",{"status":"done"}),
                ("inspection.json",{"ok":True,"family":"chair","form":"wood",
                                    "file_sha256":"b"*64}),
                ("import_check.json",{"ok":True,"sha256":"b"*64,"material_fidelity":{"ok":True}}),
                ("review.json",{"approved":True,"source_glb_sha256":"b"*64,
                                "reviewer":"agent:fake",
                                "qa":dict.fromkeys(("geometry","dimensions",
                                                   "materials","visual","studio","rights"),True),
                                "rights":{"approved":True}}),
            ):
                (run/name).write_text(json.dumps(body))
            result=audit(root/"runs",root/"lib",root/"manifest.json")
            self.assertEqual(result["stage_counts"],{"review_not_approved":1})

    def test_independent_vision_with_matching_image_and_rights_is_local_eligible(self):
        from release_readiness import reviewed_with_real_proof
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)
            (f/"visual.png").write_bytes(b"real QA image from actual render")
            (f/"studio.png").write_bytes(b"browser view evidence")
            (f/"materials.json").write_text('{"reimport_ok":true}')
            h=hashlib.sha256((f/"visual.png").read_bytes()).hexdigest()
            sha="c"*64
            record={
                "approved":True,"source_glb_sha256":sha,
                "reviewer":"vision:anthropic/claude-sonnet",
                "producer_agent":"ChatGPT:independent-producer",
                "qa":dict.fromkeys(("geometry","dimensions","materials","visual","studio","rights"),True),
                "rights":{"approved":True,"source":"self_generated","license":"original proprietary self-created"},
                "evidence":{"visual":"visual.png","studio":"studio.png","materials":"materials.json"},
                "vision_assessment":{
                    "model_id":"vision:anthropic/claude-sonnet","glb_sha256":sha,
                    "decision":"approve","confidence":0.91,
                    "scores":{"proportions":4.5,"material_fidelity":4.2,"style_fit":4.2,"visible_geometry":4.5},
                    "issues":[],"visual_evidence_sha256":h
                }
            }
            self.assertTrue(reviewed_with_real_proof(f,record,sha))
            record["vision_assessment"]["confidence"]=0.6
            self.assertFalse(reviewed_with_real_proof(f,record,sha))
            record["vision_assessment"]["confidence"]=0.91
            record["vision_assessment"]["scores"]["material_fidelity"]=3
            self.assertFalse(reviewed_with_real_proof(f,record,sha))
            record["vision_assessment"]["scores"]["material_fidelity"]=4.2
            record["rights"]["approved"]=False
            self.assertFalse(reviewed_with_real_proof(f,record,sha))
            record["rights"]["approved"]=True
            record["vision_assessment"]["visual_evidence_sha256"]="d"*64
            self.assertFalse(reviewed_with_real_proof(f,record,sha))
            record["vision_assessment"]["visual_evidence_sha256"]=h
            record["producer_agent"]=record["reviewer"]
            self.assertFalse(reviewed_with_real_proof(f,record,sha))

    def test_real_vision_can_clear_local_staging_only_not_publish(self):
        from release_readiness import reviewed_with_real_proof
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"run";p.mkdir()
            (p/"build.json").write_text(json.dumps({"status":"done"}))
            (p/"inspection.json").write_text(json.dumps({"ok":True,"family":"table","form":"round","file_sha256":"c"*64}))
            (p/"import_check.json").write_text(json.dumps({"ok":True,"sha256":"c"*64,"material_fidelity":{"ok":True}}))
            (p/"visual.png").write_bytes(b"render")
            (p/"studio.png").write_bytes(b"studio browser")
            (p/"materials.json").write_text('{"ok":true}')
            image_hash=hashlib.sha256((p/"visual.png").read_bytes()).hexdigest()
            r={"approved":True,"source_glb_sha256":"c"*64,
               "reviewer":"vision:openai/gpt-6","producer_agent":"Claude:producer-123",
               "qa":dict.fromkeys(("geometry","dimensions","materials","visual","studio","rights"),True),
               "rights":{"approved":True,"source":"self_generated","license":"own-work"},
               "evidence":{"visual":"visual.png","studio":"studio.png","materials":"materials.json"},
               "vision_assessment":{"model_id":"vision:openai/gpt-6","glb_sha256":"c"*64,
                                    "decision":"approve","confidence":0.97,
                                    "scores":{"proportions":4.2,"material_fidelity":4.5,"style_fit":4.3,"visible_geometry":4.1},
                                    "issues":[],"visual_evidence_sha256":image_hash}}
            (p/"review.json").write_text(json.dumps(r))
            result=audit(p.parent,p.parent/"library",p.parent/"manifest.json")
            self.assertEqual(result["stage_counts"],{"approved_needs_local_stage":1})
            self.assertEqual(result["published_manifest_entries"],0)
            (p/"import_check.json").write_text(json.dumps({"ok":True,"sha256":"c"*64,
                                                           "material_fidelity":{"ok":False}}))
            failed=audit(p.parent,p.parent/"library",p.parent/"manifest.json")
            self.assertEqual(failed["stage_counts"],{"machine_qa_failed":1})


if __name__=="__main__":
    unittest.main()
