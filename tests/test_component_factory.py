"""Portable Component Factory acceptance and tampering tests (no Blender)."""
from pathlib import Path
import json
import hashlib
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from component_factory import workflow as factory  # noqa: E402


def fake_glb() -> bytes:
    doc = {
        "asset": {"version": "2.0", "generator": "test-fixture"},
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3"}],
        "bufferViews": [{"buffer": 0, "byteLength": 36}],
        "buffers": [{"byteLength": 36}],
    }
    data = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    data += b" " * ((4 - len(data) % 4) % 4)
    raw = b"\0" * 36
    return (struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(data) + 8 + len(raw))
            + struct.pack("<II", len(data), factory.CHUNK_JSON) + data
            + struct.pack("<II", len(raw), 0x004E4942) + raw)


class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.patch_out = mock.patch.object(factory, "OUT", self.root / "output" / "component_factory")
        self.patch_runs = mock.patch.object(factory, "RUNS", self.root / "output" / "component_factory" / "runs")
        self.patch_lib = mock.patch.object(factory, "LIBRARY", self.root / "output" / "component_factory" / "library")
        self.patch_root = mock.patch.object(factory, "ROOT", self.root)
        for patch in (self.patch_out, self.patch_runs, self.patch_lib, self.patch_root):
            patch.start()
            self.addCleanup(patch.stop)

    def candidate(self):
        folder = factory.checked_run("test-run-01")
        unit = folder / "items" / "table_round_fake"
        unit.mkdir(parents=True)
        glb = unit / "item.glb"
        glb.write_bytes(fake_glb())
        (unit / "preview.png").write_bytes(b"pretend_png")
        factory.save_json(unit / "item.json", {
            "family": "table", "form": "round",
            "actual_params": {"diameter": 90},
            "bbox_cm": {"size": [90.0, 90.0, 74.0]},
        })
        factory.save_json(folder / "build.json", {
            "status": "built", "source_commit": "c" * 40,
            "request": {"family": "table", "form": "round", "params": {}},
        })
        factory.save_json(folder / "import_check.json", {"ok": True, "sha256": factory.sha(glb),
                                                         "material_fidelity": {"ok": True, "errors": []}})
        return folder, glb

    def review(self, folder, glb):
        (folder / "studio.png").write_bytes(b"studio_evidence")
        (folder / "material_closeup.png").write_bytes(b"material_evidence")
        item = next((folder / "items").glob("*/preview.png"))
        approval = {
            "reviewer": "human:interior-test",
            "approved": True,
            "source_glb_sha256": factory.sha(glb),
            "qa": {field: True for field in factory.QA_CHECKS},
            "rights": {"approved": True, "source": "self_generated", "license": "original"},
            "material_slots": ["wood"],
            "evidence": {"visual": str(item.relative_to(folder)).replace("\\", "/"),
                         "studio": "studio.png", "materials": "material_closeup.png"},
        }
        review = folder / "review.json"
        factory.save_json(review, approval)
        return review

    def test_header_and_scene_inspection(self):
        folder, glb = self.candidate()
        report = factory.inspect_run("test-run-01")
        self.assertTrue(report["ok"])
        self.assertEqual(report["bbox_cm"]["width"], 90)
        self.assertEqual(report["geometry"]["mesh_count"], 1)
        self.assertTrue((folder / "inspection.json").is_file())

    def test_tampering_invalidates_import_check(self):
        folder, glb = self.candidate()
        glb.write_bytes(fake_glb() + b"0" * 4)
        with self.assertRaises(factory.FactoryError):
            factory.inspect_run("test-run-01")

    def test_reimport_without_material_fidelity_is_rejected(self):
        # task23 P0: a GLB that only parses (no colour/UV evidence after Blender re-import) fails.
        folder, glb = self.candidate()
        for check in ({"ok": True, "sha256": factory.sha(glb)},
                      {"ok": True, "sha256": factory.sha(glb),
                       "material_fidelity": {"ok": False, "errors": ["Interior/oak: no UV map"]}}):
            factory.save_json(folder / "import_check.json", check)
            with self.assertRaises(factory.FactoryError):
                factory.inspect_run("test-run-01")

    def test_missing_studio_evidence_refuses_stage(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        (folder / "studio.png").unlink()
        with self.assertRaises(factory.FactoryError):
            factory.stage(type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})())
        self.assertFalse(factory.LIBRARY.exists())

    def test_incomplete_qa_refuses_stage(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        doc = factory.read_json(review)
        doc["qa"]["visual"] = False
        factory.save_json(review, doc)
        with self.assertRaises(factory.FactoryError):
            factory.stage(type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})())

    def test_wrong_glb_hash_refuses_stage(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        doc = factory.read_json(review)
        doc["source_glb_sha256"] = "f" * 64
        factory.save_json(review, doc)
        with self.assertRaises(factory.FactoryError):
            factory.stage(type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})())

    def test_approved_asset_stages_immutably(self):
        folder, glb = self.candidate()
        review = self.review(folder, glb)
        args = type("Args", (), {"run": "test-run-01", "review": str(review), "version": "1.0.0"})()
        result = factory.stage(args)
        self.assertEqual(result["status"], "local_approved_not_cloud_published")
        library = Path(result["folder"])
        self.assertTrue((library / (factory.sha(glb) + ".glb")).is_file())
        metadata = factory.read_json(library / "metadata.json")
        self.assertFalse(metadata["cloud_verified"])
        with self.assertRaises(factory.FactoryError):
            factory.stage(args)

    def test_path_validation(self):
        with self.assertRaises(factory.FactoryError):
            factory.checked_run("../unsafe")
        with self.assertRaises(factory.FactoryError):
            factory.checked_run("UPPER")
        folder, glb = self.candidate()
        with self.assertRaises(factory.FactoryError):
            factory.resolve_evidence(folder, "../../secret")

    def test_rejects_non_glb_bytes(self):
        folder, glb = self.candidate()
        glb.write_bytes(b"not-a-glb" * 10)
        with self.assertRaises(factory.FactoryError):
            factory.inspect_glb(glb)

    def _working_args(self, params=None):
        return factory.argparse.Namespace(run="working-table-round", family="table",
                                          form="round", params=json.dumps(params or {}),
                                          blender=None, timeout_seconds=240)

    def _fake_build_blender(self, fail=False):
        def perform(_blender, script, argv, logfile, _seconds):
            if fail:
                raise factory.FactoryError("simulated blender failure")
            if script.name == "item_cli.py":
                request = factory.read_json(Path(argv[argv.index("--request-file") + 1]))
                dest = Path(argv[argv.index("--dest") + 1])
                unit = dest / "table_round_fake"
                unit.mkdir(parents=True, exist_ok=True)
                raw = fake_glb()
                if request["params"].get("width") == 2:
                    raw = raw.replace(b"test-fixture", b"test-fixtur2")
                (unit / "item.glb").write_bytes(raw)
                (unit / "preview.png").write_bytes(b"pretend_png")
                factory.save_json(unit / "item.json", {
                    "family": "table", "form": "round",
                    "actual_params": request["params"],
                    "bbox_cm": {"size": [90.0, 90.0, 74.0]},
                })
            elif script.name == "reimport_item.py":
                glb = Path(argv[argv.index("--glb") + 1])
                path = Path(argv[argv.index("--result") + 1])
                factory.save_json(path, {"ok": True, "sha256": factory.sha(glb),
                                         "material_fidelity": {"ok": True, "errors": []}})
        return perform

    def test_iterate_keeps_one_candidate_and_cleans_previous_glb(self):
        args = self._working_args({"width": 1})
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            first = factory.iterate(args)
            original = Path(first["file"])
            old_sha = factory.sha(original)
            second = factory.iterate(self._working_args({"width": 2}))
        self.assertNotEqual(old_sha, second["file_sha256"])
        folder = factory.checked_run(args.run)
        self.assertEqual(len(list((folder / "items").rglob("*.glb"))), 1)
        self.assertEqual(len(list(factory.RUNS.glob("incoming-*"))), 0)
        self.assertEqual(len(list(factory.RUNS.glob("previous-*"))), 0)
        self.assertEqual(factory.read_json(folder / "build.json")["run_id"], args.run)
        self.assertEqual(factory.read_json(folder / "request.json")["params"]["width"], 2)

    def test_failed_iteration_preserves_last_verified_glb(self):
        args = self._working_args({"width": 1})
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            first = factory.iterate(args)
        previous_sha = first["file_sha256"]
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender(fail=True)):
            with self.assertRaisesRegex(factory.FactoryError, "simulated blender failure"):
                factory.iterate(self._working_args({"width": 2}))
        self.assertEqual(factory.inspect_run(args.run)["file_sha256"], previous_sha)
        self.assertFalse(any(factory.RUNS.glob("incoming-*")))
        self.assertFalse(any(factory.RUNS.glob("previous-*")))
        error = factory.read_json(factory.OUT / "failures" / (args.run + ".json"))
        self.assertTrue(error["active_candidate_preserved"])

    def test_iteration_rejects_wrong_family_and_reviewed_asset(self):
        args = self._working_args()
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            first = factory.iterate(args)
            with self.assertRaisesRegex(factory.FactoryError, "different Family/Form"):
                factory.iterate(factory.argparse.Namespace(**{**vars(args), "form": "oval"}))
            folder = factory.checked_run(args.run)
            factory.save_json(folder / "review.json", {"approved": True})
            with self.assertRaisesRegex(factory.FactoryError, "locked"):
                factory.iterate(args)
        self.assertEqual(factory.sha(Path(first["file"])), first["file_sha256"])

    def test_iteration_rejects_signed_ready_hash(self):
        args = self._working_args()
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            first = factory.iterate(args)
            signed = self.root / "output" / "ready" / "3.packet.json"
            factory.save_json(signed, {"stage": 3, "result": "ready", "evidence": [
                {"role": "candidate_glb", "sha256": first["file_sha256"]}]})
            with self.assertRaisesRegex(factory.FactoryError, "signed Stage-3 Ready"):
                factory.iterate(args)
        self.assertEqual(factory.sha(Path(first["file"])), first["file_sha256"])

    def test_qa_render_keeps_one_current_report_and_cleans_old_sets(self):
        args = self._working_args()
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            factory.iterate(args)
        folder = factory.checked_run(args.run)
        legacy = folder / "qa_v1"
        legacy.mkdir()
        (legacy / "old.png").write_bytes(b"old")
        def render(_blender, _script, params, _log, _timeout):
            out = Path(params[params.index("--out") + 1])
            out.mkdir(parents=True, exist_ok=True)
            glb = Path(params[params.index("--glb") + 1])
            factory.save_json(out / "reimport_report.json", {
                "sha256": factory.sha(glb), "totals": {"faces": 4},
                "white_untextured_materials": [], "max_bbox_error_cm": 0})
            (out / "reimport_cycles.png").write_bytes(b"current")
        qa_args = factory.argparse.Namespace(run=args.run, blender=None, samples=8,
                                             timeout_seconds=900, out_name="qa_v2",
                                             reflect=False, detail=None)
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=render):
            result = factory.qa_render(qa_args)
        self.assertEqual(Path(result["report"]).name, "reimport_report.json")
        self.assertEqual(Path(result["report"]).parent.name, "qa")
        self.assertTrue((folder / "qa/reimport_cycles.png").exists())
        self.assertFalse(legacy.exists())
        self.assertEqual([p.name for p in folder.iterdir() if p.is_dir() and p.name.startswith("qa")], ["qa"])

    def test_qa_render_failure_preserves_last_valid_images(self):
        args = self._working_args()
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            factory.iterate(args)
        folder = factory.checked_run(args.run)
        qa = folder / "qa"
        qa.mkdir()
        (qa / "preserved.png").write_bytes(b"last-success")
        request = factory.argparse.Namespace(run=args.run, blender=None, samples=8,
                                             timeout_seconds=900, out_name="qa", reflect=False, detail=None)
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=RuntimeError("render fails")):
            with self.assertRaisesRegex(RuntimeError, "render fails"):
                factory.qa_render(request)
        self.assertEqual((qa / "preserved.png").read_bytes(), b"last-success")
        self.assertFalse((folder / "qa_incoming").exists())

    def test_work_slot_cannot_change_material_preset(self):
        args = self._working_args()
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            first = factory.iterate(args)
            args.material_preset = "string_lights_lit"
            with self.assertRaisesRegex(factory.FactoryError, "different material preset"):
                factory.iterate(args)
            self.assertEqual(factory.sha(Path(first["file"])), first["file_sha256"])

    def test_default_cli_build_uses_iterate_not_new_snapshot(self):
        result = {"ok": True, "status": "candidate_verified"}
        with mock.patch.object(factory, "iterate", return_value=result) as active, \
             mock.patch.object(factory, "build") as snapshot:
            status = factory.main(["build", "--run", "work-table-round-default",
                                   "--family", "table", "--form", "round"])
        self.assertEqual(status, 0)
        active.assert_called_once()
        snapshot.assert_not_called()

    def test_recovers_interrupted_directory_swap_before_retry(self):
        args = self._working_args()
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender()):
            first = factory.iterate(args)
        folder = factory.checked_run(args.run)
        short = hashlib.sha256(args.run.encode("utf8")).hexdigest()[:20]
        backup = factory.RUNS / ("previous-" + short)
        folder.rename(backup)
        with mock.patch.object(factory, "resolve_blender", return_value=Path("/fake/blender")), \
             mock.patch.object(factory, "run_blender", side_effect=self._fake_build_blender(fail=True)):
            with self.assertRaises(factory.FactoryError):
                factory.iterate(args)
        self.assertEqual(factory.inspect_run(args.run)["file_sha256"], first["file_sha256"])
        self.assertFalse(backup.exists())

    def test_stable_dispatch_run_id(self):
        from production import dispatch_plan
        task = {"task_id": "family:table/form:round", "family_id": "table",
                "form": "round", "params": {"width": 90}}
        with mock.patch.object(dispatch_plan, "ROOT", self.root), \
             mock.patch.object(dispatch_plan.subprocess, "run",
                               return_value=type("P", (), {"returncode": 0})()) as run:
            first = dispatch_plan.run_local(task, workflow=Path("/mock/workflow.py"),
                                            runs=self.root / "dispatch")
            second = dispatch_plan.run_local(task, workflow=Path("/mock/workflow.py"),
                                             runs=self.root / "dispatch")
            tuned = {**task, "params": {"width": 110}}
            third = dispatch_plan.run_local(tuned, workflow=Path("/mock/workflow.py"),
                                            runs=self.root / "dispatch")
        self.assertEqual(first["run_id"], second["run_id"])
        self.assertEqual(second["run_id"], third["run_id"])
        self.assertTrue(any("build" in call.args[0] and "--one-shot" not in call.args[0]
                            for call in run.call_args_list))


if __name__ == "__main__":
    unittest.main()
