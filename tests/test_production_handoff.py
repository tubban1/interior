"""Offline handoff contract tests. No Blender, cloud, AI calls, approvals or staging."""
from __future__ import annotations
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from tools.production import handoff as h


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


class HandoffContractTest(unittest.TestCase):
    def setUp(self):
        (h.ROOT / "output").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=h.ROOT / "output")
        self.base = Path(self.temp.name)
        self.runs = self.base / "runs"
        self.runs.mkdir()
        self.outputs = self.base / "handoff"

    def tearDown(self):
        self.temp.cleanup()

    def make_run(self, name, good=True, broken=None):
        path = self.runs / name
        glb = path / "items" / "bench_dining_straight_test" / "item.glb"
        glb.parent.mkdir(parents=True)
        glb.write_bytes(b"test-fixture-GLB-unique-" + name.encode("ascii"))
        hash_ = sha256(glb.read_bytes()).hexdigest()
        request = {"family": "bench", "form": "dining_straight", "params": {}}
        write(path / "request.json", request)
        write(path / "build.json", {
            "status": "built" if good else "failed",
            "source_commit": "abc123", "request": request,
            "error": "missing baked material" if not good else None})
        if good:
            write(path / "import_check.json", {"ok": True, "sha256":hash_})
            write(path / "inspection.json", {"ok":True, "file_sha256":hash_})
        write(path / "qa" / "reimport_report.json", {
            "sha256": hash_, "max_bbox_error_cm": 0.0,
            "all_meshes_have_uv": True, "white_untextured_materials": [],
            "totals": {"degenerate_triangles": 0, "duplicate_triangles": 0,
                       "welded_nonmanifold_edges": 0, "opposed_corner_normals": 0}})
        (path / "qa" / "reimport_cycles.png").write_bytes(b"fixture-image")
        if broken == "sha":
            write(path / "inspection.json", {"ok":True, "file_sha256":"a"*64})
        if broken == "no_qa":
            (path / "qa" / "reimport_cycles.png").unlink()
        return path, hash_

    def test_valid_technical_pass_but_no_release(self):
        _, digest = self.make_run("cgpt-bench-v1")
        result = h.inspect("cgpt-bench-v1", self.runs, "windows")
        self.assertEqual(result["technical_gate"], "technical_machine_pass")
        self.assertEqual(result["glb_sha256"], digest)
        self.assertFalse(result["human_approved"])
        self.assertFalse(result["cloud_published"])
        self.assertTrue(all(result["checks"].values()))

    def test_wrong_glb_hash_is_blocking(self):
        self.make_run("cgpt-bench-v1", broken="sha")
        result = h.inspect("cgpt-bench-v1", self.runs, "windows")
        self.assertEqual(result["technical_gate"], "technical_incomplete_or_failed")
        self.assertFalse(result["checks"]["glb_sha_matches_inspection"])

    def test_missing_render_is_blocking(self):
        self.make_run("cgpt-bench-v1", broken="no_qa")
        result = h.inspect("cgpt-bench-v1", self.runs, "windows")
        self.assertNotEqual(result["technical_gate"], "technical_machine_pass")

    def test_unsafe_identity_rejected(self):
        with self.assertRaises(ValueError):
            h.inspect("../escape", self.runs, "windows")
        with self.assertRaises(ValueError):
            h.batch_path("../escape")

    def test_ingest_failure_generates_claude_issue_not_approval(self):
        self.make_run("claude-t23-a-01-bench-dining-straight", good=False)
        jobs_path = self.base / "jobs.json"
        write(jobs_path, [{"family":"bench", "form":"dining_straight", "params":{}}])
        result = h.ingest("test_failure_batch", self.runs, "windows",
                          jobs_file=jobs_path, prefix="claude-t23-a", output=self.outputs)
        self.assertEqual(result["S5_machine_pass"], 0)
        self.assertEqual(result["unresolved_blocking"], 1)
        gate = h.read(self.outputs / "06_release_gate.json")
        self.assertFalse(gate["items"][0]["S8_stage_eligible"])
        issues = h.read(self.outputs / "05_optimization_handoff.json")["issues"]
        self.assertEqual(issues[0]["agent"], "Claude")
        self.assertEqual(issues[0]["handoff_status"], "queued_local_not_sent_to_agent")

    def test_resolved_repair_preserves_source_and_new_run(self):
        self.make_run("claude-t23-a-01-bench-dining-straight", good=False)
        _, second_sha = self.make_run("claude-t23-b-01-bench-dining-straight")
        jobs_path = self.base / "jobs.json"
        write(jobs_path, [{"family":"bench", "form":"dining_straight", "params":{}}])
        result = h.ingest("test_resolved_batch", self.runs, "windows",
              jobs_file=jobs_path, prefix="claude-t23-a", repair_prefix="claude-t23-b",
              output=self.outputs)
        self.assertEqual(result["S5_machine_pass"], 1)
        status = h.read(self.outputs / "03_build_technical.json")["items"][0]
        self.assertEqual(status["selected"]["glb_sha256"], second_sha)
        self.assertEqual(status["original"]["technical_gate"], "build_failed")
        self.assertEqual(status["repair"]["technical_gate"], "technical_machine_pass")
        self.assertEqual(status["status"], "awaiting_S6_visual_browser")
        issues = h.read(self.outputs / "05_optimization_handoff.json")["issues"]
        self.assertEqual(issues[0]["status"], "resolved_and_reverified")
        self.assertEqual(result["S8_eligible"], 0)

    def test_plan_does_not_claim_work(self):
        result = h.plan("test_roadmap_batch", self.outputs)
        self.assertGreaterEqual(result["job_count"], 1)
        tasks = h.read(self.outputs / "02_dispatch_snapshot.json")
        self.assertEqual(tasks["type"], "read_only_unclaimed_task_draft")
        self.assertTrue(all(x["task_id"] for x in tasks["tasks"]))

    def test_positive_flags_without_actual_review_images_stays_blocked(self):
        run, glb_sha = self.make_run("cgpt-bench-v1")
        write(run / "review.json", {
            "approved":True, "reviewer":"human:test",
            "source_glb_sha256":glb_sha,
            "qa":dict.fromkeys(("geometry","dimensions","materials","visual","studio","rights"),True),
            "rights":{"approved":True,"source":"self_generated","license":"original"},
            "evidence":{"visual":"qa/real_visual.png","studio":"qa/real_studio.png","materials":"qa/real_material.png"}})
        h.ingest("test_no_review_images", self.runs, "windows",
                 single_run="cgpt-bench-v1", task_id="IR-020", output=self.outputs)
        gate = h.read(self.outputs / "06_release_gate.json")["items"][0]
        self.assertFalse(gate["S8_stage_eligible"])
        self.assertIn("missing_or_unsafe_evidence_studio", gate["blockers"])

    def test_forged_human_review_sha_mismatch_stays_blocked(self):
        run,_ = self.make_run("cgpt-bench-v1")
        write(run / "review.json", {
            "approved":True, "reviewer":"human:test",
            "source_glb_sha256":"f"*64,
            "qa":dict.fromkeys(("geometry","dimensions","materials","visual","studio","rights"),True),
            "rights":{"approved":True}})
        h.ingest("test_fake_review", self.runs, "windows",
                 single_run="cgpt-bench-v1", task_id="IR-020", output=self.outputs)
        gate = h.read(self.outputs / "06_release_gate.json")["items"][0]
        self.assertFalse(gate["S8_stage_eligible"])
        self.assertIn("review_GLBSHA_mismatch", gate["blockers"])


if __name__ == "__main__":
    unittest.main()
