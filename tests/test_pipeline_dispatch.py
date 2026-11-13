"""Source->Form->host->build evidence feedback tests, no live Blender calls."""
import contextlib
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from tools.production import dispatch_plan, live_worklist


def make_glb():
    d={"asset":{"version":"2.0"},"scenes":[{"nodes":[0]}],
       "nodes":[{"mesh":0}],
       "meshes":[{"primitives":[{"attributes":{"POSITION":0},"material":0}]}],
       "materials":[{"pbrMetallicRoughness":{"baseColorFactor":[1,1,1,1]}}]}
    v=json.dumps(d).encode()
    v+=b" "*((-len(v))%4)
    return struct.pack("<4sII",b"glTF",2,len(v)+20)+struct.pack("<I4s",len(v),b"JSON")+v


class LiveEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.items=self.root/"external-host-runs"
        self.items.mkdir()
        self.inventory={"counts":{"total_named_Family":500},"families":[
            {"family_id":f"test_{i}","category":"test","forms":["round"] if i==0 else []}
            for i in range(500)]}
        self.ranking={"selection":[{"family_id":f"test_{i}","rank":i+1} for i in range(500)]}
        self.declared={("test_0","round")}
        run=self.items/"production-run-1"
        run.mkdir()
        (run/"items"/"test_0_round").mkdir(parents=True)
        self.glb=run/"items"/"test_0_round"/"item.glb"
        self.glb.write_bytes(make_glb())
        sha=live_worklist.sha(self.glb)
        (run/"items"/"test_0_round"/"item.json").write_text(json.dumps(
            {"family":"test_0","form":"round"}))
        (run/"build.json").write_text(json.dumps({
            "status":"built","request":{"family":"test_0","form":"round"},
            "source_commit":"b"*40,"completed_at":"2026-11-13T17:00:00Z"}))
        (run/"import_check.json").write_text(json.dumps({
            "ok":True,"sha256":sha,"mesh_objects":1,"material_fidelity":{"ok":True}}))
        self.run=run

    def test_actual_cross_host_binary_counts_as_technical_not_visual(self):
        result=live_worklist.build(self.root,self.inventory,self.ranking,
                                   self.declared,run_roots=[self.items])
        row=next(x for x in result["tasks"] if x["task_id"]=="family:test_0/form:round")
        self.assertEqual(result["technically_verified_form_tasks"],1)
        self.assertEqual(row["build_status"],"technical_verified")
        self.assertEqual(row["latest_technical_candidate"]["glb_sha256"],
                         live_worklist.sha(self.glb))
        self.assertEqual(row["visual_ready"],"unknown")
        self.assertFalse(row["published"])

    def test_modified_glb_never_counted_based_on_success_json(self):
        self.glb.write_bytes(b"fake-but-import-check-claims-pass")
        result=live_worklist.build(self.root,self.inventory,self.ranking,
                                   self.declared,run_roots=[self.items])
        self.assertEqual(result["technically_verified_form_tasks"],0)

    def test_missing_explicit_external_run_root_is_error(self):
        with self.assertRaisesRegex(ValueError,"missing"):
            live_worklist.build(self.root,self.inventory,self.ranking,self.declared,
                                run_roots=[self.root/"not-mounted"])

    def test_actual_visual_rejection_has_raw_model_and_image_proof(self):
        from tools.production.five_stage_dashboard import read_review_evidence
        folder=self.run/"qa"
        folder.mkdir()
        photos=[]
        for view in ("cycles","closeup"):
            pic=folder/("reimport_"+view+".png")
            pic.write_bytes(bytes.fromhex("89504e470d0a1a0a")+b"x"*256)
            photos.append({"view":view,"sha256":live_worklist.sha(pic)})
        summary_dir=self.root/"output/production/vision_reports"
        raw=summary_dir/"raw"/"test_0_review.json"
        raw.parent.mkdir(parents=True)
        data={"decision":"needs_optimization","confidence":0.9,
              "scores":{"proportions":4,"material_fidelity":3,
                        "style_fit":4,"visible_geometry":4},
              "issues":["Material needs improvement"]}
        raw.write_text(json.dumps(data))
        ledger=summary_dir/"actual.json"
        model={"task_id":"family:test_0/form:round","attempt_id":self.run.name,
               "glb_sha256":live_worklist.sha(self.glb),
               "visual_state":"needs_optimization","ready":False,
               "confidence":0.9,"scores":data["scores"],"issues":data["issues"],
               "raw_review_path":"raw/test_0_review.json",
               "raw_review_sha256":live_worklist.sha(raw),
               "repair_budget_exhausted":True,"screenshots":photos}
        ledger.write_text(json.dumps({"schema_version":"interior.stage3.vision-review-ledger.v1",
                    "visual_blocked":1,"visual_approved":0,"models":[model]}))
        result=read_review_evidence(self.root,ledger,run_roots=[self.items])
        self.assertEqual(result["verified_actual_vision_reviews"],1)
        self.assertEqual(result["repair_budget_exhausted"],1)
        (folder/"reimport_closeup.png").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError,"Visual evidence SHA mismatch"):
            read_review_evidence(self.root,ledger,run_roots=[self.items])


class DispatchTests(unittest.TestCase):
    def test_v2_worklist_is_dispatchable_and_filters_completed(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            work=root/"worklist.json"
            work.write_text(json.dumps({
                "schema_version":"interior.live_form_worklist.v2",
                "tasks":[
                    {"task_id":"family:table/form:square","family_id":"table","form":"square",
                     "source_declared":True,"build_status":"not_evidenced","published":False},
                    {"task_id":"family:chair/form:dining","family_id":"chair","form":"dining",
                     "source_declared":True,"build_status":"technical_verified","published":False},
                    {"task_id":"family:chair/form:ghost","family_id":"chair","form":"ghost",
                     "source_declared":False,"build_status":"not_evidenced","published":False}
                ]
            }))
            hosts=root/"hosts.json"
            hosts.write_text(json.dumps([
                {"host":"mac","available_ram_bytes":5*1024**3,"blender_busy":False,"cpu_load_pct":20},
                {"host":"win","available_ram_bytes":7*1024**3,"blender_busy":False,"cpu_load_pct":40},
                {"host":"busy","available_ram_bytes":10*1024**3,"blender_busy":True,"cpu_load_pct":0}
            ]))
            stream=io.StringIO()
            with contextlib.redirect_stdout(stream):
                self.assertEqual(dispatch_plan.main([
                    "--worklist",str(work),"--hosts",str(hosts),"--limit","5"]),0)
            result=json.loads(stream.getvalue())
            self.assertEqual(len(result["assignments"]),1)
            self.assertEqual(result["assignments"][0]["host"],"mac")
            self.assertEqual(result["assignments"][0]["task_id"],"family:table/form:square")
            self.assertEqual(result["parallel_slots"],2)
            self.assertFalse(result["remote_agents_contacted"])

    def test_host_stale_snapshot_rechecked_before_launch(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            tasks=root/"list.json"; tasks.write_text(json.dumps({
                "schema_version":"interior.live_form_worklist.v2",
                "tasks":[{"task_id":"family:table/form:square","family_id":"table","form":"square",
                          "source_declared":True,"build_status":"not_evidenced","published":False}]
            }))
            hosts=root/"hosts.json"; hosts.write_text(json.dumps([
                {"host":"mac","available_ram_bytes":8*1024**3,"blender_busy":False}
            ]))
            with patch.object(dispatch_plan.platform,"node",return_value="mac"), \
                 patch("tools.production.host_probe.probe",return_value={
                    "available_ram_bytes":8*1024**3,"blender_busy":True}), \
                 patch.object(dispatch_plan,"run_local") as run:
                with self.assertRaises(SystemExit):
                    dispatch_plan.main(["--hosts",str(hosts),"--worklist",str(tasks),
                        "--execute-local","--task-id","family:table/form:square"])
                run.assert_not_called()


if __name__=="__main__":
    unittest.main()
