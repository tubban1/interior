"""Visual reviewer may be a model, but cannot self-review or waive deterministic gates."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"/"component_factory"))
from visual_review_contract import validate_review,VisualReviewError,kind
from production_release_guard import GATES, ReleaseBlocked, sha_file, verify_cloud_manifest

SHA="a"*64


def vision_receipt(image_hash):
    return {
        "reviewer":"vision:openai/gpt-6",
        "producer_agent":"anthropic/claude-sonnet-4",
        "vision_assessment":{
            "model_id":"vision:openai/gpt-6",
            "glb_sha256":SHA,
            "decision":"approve",
            "confidence":0.91,
            "scores":{"proportions":4.5,"material_fidelity":4.5,
                      "style_fit":4.2,"visible_geometry":4.7},
            "issues":[],
            "visual_evidence_sha256":image_hash,
        }
    }


class VisualReviewContractTests(unittest.TestCase):
    def test_valid_model_approves_independent_vision_only(self):
        h="b"*64
        a=vision_receipt(h)
        self.assertEqual(validate_review(a,SHA,[h]),"vision")
        self.assertEqual(kind("system:glb-validator"),"system")

    def test_self_review_wrong_image_and_low_scores_block(self):
        image_hash="b"*64
        for mutation in (
            lambda a:a.update(producer_agent=a["reviewer"]),
            lambda a:a["vision_assessment"].update(glb_sha256="c"*64),
            lambda a:a["vision_assessment"].update(confidence=0.5),
            lambda a:a["vision_assessment"]["scores"].update(style_fit=2),
            lambda a:a["vision_assessment"].update(issues=["bad material"]),
            lambda a:a["vision_assessment"].update(visual_evidence_sha256="c"*64),
        ):
            with self.subTest(mutation=repr(mutation)):
                a=vision_receipt(image_hash)
                mutation(a)
                with self.assertRaises(VisualReviewError):
                    validate_review(a,SHA,[image_hash])

    def test_human_escalation_is_still_possible(self):
        a={"reviewer":"human:reviewer-1"}
        self.assertEqual(validate_review(a,SHA),"human")

    def test_visual_model_cannot_sign_rights_geometry_or_staging(self):
        with tempfile.TemporaryDirectory() as base:
            root=Path(base)
            proof_rel="docs/asset-admissions/table/round/proof.txt"
            proof_file=root/proof_rel
            proof_file.parent.mkdir(parents=True)
            proof_file.write_text("unit evidence, not a real scene")
            ph=sha_file(proof_file)
            asset={"id":"table_round_test","family":"table","form":"round",
                   "reviewed":True,"glb_sha256":SHA,
                   "public_url":"https://interior.world2.co/models/table-"+SHA[:8]+".glb"}
            rel=f"docs/asset-admissions/table/round/1.0.0-{SHA[:8]}.json"
            receipt=vision_receipt(ph)
            receipt.update(schema_version="1.0",asset_id=asset["id"],family="table",
                           form="round",version="1.0.0",glb_sha256=SHA,
                           public_url=asset["public_url"],reviewed_at="2026-11-13T12:00:00Z")
            gates={}
            for gate in GATES:
                gates[gate]={
                    "status":"PASS",
                    "reviewer":receipt["reviewer"] if gate in ("visual","studio") else "system:qa-verified",
                    "proofs":[{"path":proof_rel,"sha256":ph}]
                }
            gates["geometry"].update(glb_validator_errors=0,reimport_material_fidelity=True)
            gates["visual"]["verdict"]="ADMITTED"
            gates["rights"]["license_verified"]=True
            gates["studio"]["browser_rendered"]=True
            gates["devices"].update(desktop=True,mobile=True)
            gates["staging"].update(deployed_tested=True,remote_sha256=SHA)
            gates["rollback"]["fallback_tested"]=True
            receipt["gates"]=gates
            rpath=root/rel
            rpath.write_text(json.dumps(receipt))
            asset.update(admission_receipt=rel,admission_sha256=sha_file(rpath))
            manifest=root/"manifest.json"
            manifest.write_text(json.dumps({"asset_count":1,"assets":[asset]}))
            self.assertEqual(verify_cloud_manifest(manifest,root=root,allowed_hosts={"interior.world2.co"})["published_with_pinned_admission"],1)

            gates["rights"]["reviewer"]="vision:openai/gpt-6"
            rpath.write_text(json.dumps(receipt))
            asset["admission_sha256"]=sha_file(rpath)
            manifest.write_text(json.dumps({"asset_count":1,"assets":[asset]}))
            with self.assertRaisesRegex(ReleaseBlocked,"Wrong reviewer role for gate: rights"):
                verify_cloud_manifest(manifest,root=root,allowed_hosts={"interior.world2.co"})


if __name__=="__main__":
    unittest.main()
