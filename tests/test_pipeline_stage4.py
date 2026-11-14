"""Offline two-phase release integration: fake evidence never means a live approval."""
import io
import json
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.production import stage_blob, publish_ready
from tools.production.five_stage_packet import SCHEMA, digest
from tools.component_factory.visual_review_contract import SCORES
from tools.component_factory.production_release_guard import GATES


class Stage4Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        doc={"asset":{"version":"2.0"},"scenes":[{"nodes":[0]}],
             "nodes":[{"mesh":0}],
             "meshes":[{"primitives":[{"attributes":{"POSITION":0},"material":0}]}],
             "materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.7,.6,.5,1]}}]}
        data=json.dumps(doc,separators=(",",":")).encode()
        data+=b" "*((-len(data))%4)
        self.bytes=struct.pack("<4sII",b"glTF",2,len(data)+20)+struct.pack("<I4s",len(data),b"JSON")+data
        self.glb=self.write("item.glb",self.bytes)
        self.glb_sha=digest(self.glb)
        self.png=self.write("capture.png",b"\x89PNG\r\n\x1a\n"+b"x"*400)
        self.png_sha=digest(self.png)
        meta=self.write("item.json",json.dumps({
            "family":"table","form":"square",
            "bbox_cm":{"size":[90,90,74],"min":[-45,-45,0],"max":[45,45,74]},
            "metadata":{"mount":"floor"},"actual_params":{"side":90}
        }).encode())
        machine=self.write("machine.json",json.dumps({"ok":True,"sha256":self.glb_sha,
            "item_metadata_sha256":digest(meta),
            "blender_reimport":True,"facts":{"bbox_cm":[90,90,74]}}).encode())
        reviewer="vision:openai/codex-cli"
        producer="anthropic/claude"
        assessment={"model_id":reviewer,"glb_sha256":self.glb_sha,
                    "decision":"approve","confidence":0.94,
                    "scores":{k:4.4 for k in SCORES},"issues":[],
                    "visual_evidence_sha256":self.png_sha}
        visual=self.write("vision.json",json.dumps({
            "reviewer":reviewer,"producer_agent":producer,
            "source_glb_sha256":self.glb_sha,"vision_assessment":assessment
        }).encode())
        proof=[{"role":role,"path":path.name,"sha256":digest(path)} for role,path in
               (("candidate_glb",self.glb),("machine_qa",machine),
                ("visual_review",visual),("viewer_capture",self.png),
                ("item_metadata",meta))]
        self.packet=self.write("ready.packet.json",json.dumps({
            "schema_version":SCHEMA,"stage":3,"result":"ready",
            "task_id":"family:table/form:square","attempt_id":"attempt-r1",
            "contract_sha256":"a"*64,"source_commit":"b"*40,
            "previous_packet_sha256":"c"*64,
            "executor":{"host":"windows","agent":producer},
            "created_at":"2026-11-13T18:00:00+00:00","evidence":proof
        }).encode())
        self.rights=self.write("rights.json",json.dumps({
            "asset_glb_sha256":self.glb_sha,
            "source_commit":"b"*40,"license_verified":True,"source":"self_generated",
            "author":"Interior"
        }).encode())
        self.host="testblob.public.blob.vercel-storage.com"
        self.key=f"interior/table/square/1.0.0/{self.glb_sha}.glb"
        self.url=f"https://{self.host}/{self.key}"
        self.write("catalog/release_storage_policy.v1.json",json.dumps({
            "schema_version":"interior.release-storage.v1",
            "allowed_hosts":["interior.world2.co",self.host],
            "connected_blob_public_host":self.host,
            "immutable_path_template":"interior/{family}/{form}/{version}/{sha256}.glb"
        }).encode())
        self.write("cloud/manifest.json",json.dumps({
            "asset_count":0,"assets":[],"catalog_forms":0,
            "catalog_families":0,"total_glb_bytes":0
        }).encode())
        proof_path=self.write("docs/asset-admissions/table/square/screenshot.png",self.png.read_bytes())
        rel="docs/asset-admissions/table/square/screenshot.png"
        gates={k:{"status":"PASS","reviewer":"system:verified",
                   "proofs":[{"path":rel,"sha256":digest(proof_path)}]} for k in GATES}
        gates["visual"].update({"reviewer":reviewer,"verdict":"ADMITTED"})
        gates["geometry"].update({"glb_validator_errors":0,"reimport_material_fidelity":True,
                                   "item_metadata_sha256":digest(meta),
                                   "measured_bbox_cm":[90,90,74]})
        gates["rights"]["license_verified"]=True
        gates["studio"]["browser_rendered"]=True
        gates["devices"].update({"desktop":True,"mobile":True})
        gates["staging"].update({"deployed_tested":True,"remote_sha256":self.glb_sha})
        gates["rollback"]["fallback_tested"]=True
        admitted_assessment=dict(assessment,visual_evidence_sha256=digest(proof_path))
        self.admission=self.write("admission.json",json.dumps({
            "schema_version":"1.0","asset_id":"TableSquare",
            "family":"table","form":"square","version":"1.0.0",
            "glb_sha256":self.glb_sha,"public_url":self.url,
            "reviewer":reviewer,"reviewed_at":"2026-11-13T18:00:00+00:00",
            "producer_agent":producer,"vision_assessment":admitted_assessment,
            "gates":gates
        }).encode())

    def write(self,name,bytes_):
        p=self.root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(bytes_)
        return p

    def test_full_two_phase_release_and_real_guard_with_mocked_network(self):
        with patch.object(stage_blob,"ROOT",self.root):
            dry=stage_blob.stage(self.packet,self.glb,family="table",form="square",
                version="1.0.0",rights_path=self.rights,out=self.root/"stage.json",dry_run=True)
            self.assertFalse(dry["network_called"])
            result=stage_blob.stage(self.packet,self.glb,family="table",form="square",
                version="1.0.0",rights_path=self.rights,out=self.root/"stage.json",
                dry_run=False,upload=lambda f,k:self.url,download=lambda u:self.glb_sha)
            self.assertEqual(result["remote_sha256"],self.glb_sha)
        with patch.object(publish_ready,"ROOT",self.root):
            with patch.object(publish_ready.urllib.request,"urlopen",
                              return_value=io.BytesIO(self.bytes)):
                result=publish_ready.publish(self.packet,self.glb,self.admission,
                    dry_run=False,out=self.root/"proposal",evidence_root=self.root,
                    staged_receipt=self.root/"stage.json")
            self.assertEqual(result["status"],"remote_verified_manifest_proposal_not_live")
            self.assertEqual(result["release_guard"]["published_with_pinned_admission"],1)
            self.assertEqual(json.loads(Path(result["manifest_proposal"]).read_text())["asset_count"],1)
        self.assertEqual(json.loads((self.root/"cloud/manifest.json").read_text())["asset_count"],0)

    def test_wrong_remote_bytes_and_fake_host_fail_closed(self):
        with patch.object(stage_blob,"ROOT",self.root):
            with self.assertRaisesRegex(ValueError,"Remote GLB"):
                stage_blob.stage(self.packet,self.glb,family="table",form="square",
                    version="1.0.0",rights_path=self.rights,out=self.root/"stage.json",
                    dry_run=False,upload=lambda f,k:self.url,download=lambda u:"f"*64)
            with self.assertRaisesRegex(ValueError,"pinned exact store"):
                stage_blob.stage(self.packet,self.glb,family="table",form="square",
                    version="1.0.0",rights_path=self.rights,out=self.root/"stage.json",
                    dry_run=False,upload=lambda f,k:self.url.replace("testblob.","evil."),
                    download=lambda u:self.glb_sha)
        with patch.object(publish_ready,"ROOT",self.root):
            with self.assertRaisesRegex(ValueError,"First stage immutable GLB"):
                publish_ready.publish(self.packet,self.glb,self.admission,
                    dry_run=False,out=self.root/"proposal",evidence_root=self.root)


if __name__=="__main__":
    unittest.main()
