"""Dimension-first category roadmap and night-job selection; no Blender/network calls."""
from __future__ import annotations
import importlib.util
from contextlib import closing
import json
import pathlib
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("catalog_roadmap_script",ROOT/"tools"/"catalog_roadmap.py")
road = importlib.util.module_from_spec(spec)
spec.loader.exec_module(road)


class CategoryRoadmapTest(unittest.TestCase):
    def setUp(self):
        self.taxonomy,self.plan=road.read_manifest()

    def test_existing_registry_has_single_category(self):
        self.assertEqual(len(self.taxonomy["categories"]),24)
        fs=[family for c in self.taxonomy["categories"] for family in c["existing_families"]]
        self.assertEqual(len(fs),31)
        self.assertEqual(len(set(fs)),31)
        # Old Windows/Blender forms are read-only ground truth for category overlay.
        assets=json.loads((ROOT/"cloud"/"manifest.json").read_text(encoding="utf-8"))["assets"]
        self.assertEqual(set(fs),{a["family"] for a in assets})
        self.assertEqual(len({(a["family"],a["form"]) for a in assets}),72)

    def test_new_form_is_not_called_existing(self):
        jobs=self.plan["jobs"]
        self.assertEqual(len(jobs),55)
        self.assertEqual(sum(j["priority"]=="P0" for j in jobs),18)
        self.assertTrue(all(j["status"]!="ready" for j in jobs if j["job_type"]=="new_form"))
        manifest=json.loads((ROOT/"cloud"/"manifest.json").read_text(encoding="utf-8"))["assets"]
        declared={(x["family"],x["form"]) for x in manifest}
        for j in jobs:
            if j["job_type"]=="registered_parameter_variant":
                self.assertIn((j["family"],j["form"]),declared)

    def test_180cm_sofa_really_is_72percent_of_wall(self):
        dims=self.taxonomy["global_dimension_contract"]["fit_example"]
        self.assertEqual(dims["wall_usable_cm"],250)
        self.assertEqual(dims["sofa_measured_width_cm"],180)
        self.assertEqual(dims["remaining_cm"],250-180)
        self.assertEqual(dims["left_if_centered_cm"],35)
        self.assertEqual(dims["right_if_centered_cm"],35)
        self.assertAlmostEqual(180/250,dims["ratio"])
        self.assertTrue(dims["requires_obstruction_check"])
        self.assertIn("do not autoshrink",self.taxonomy["global_dimension_contract"]["render_scale"])

    def test_one_claim_per_night_and_evidence_guard(self):
        with tempfile.TemporaryDirectory(dir=ROOT/"output") as directory:
            db=pathlib.Path(directory)/"queue.sqlite3"
            with closing(road.connect(db)) as conn:
                first=road.select_job(conn,self.plan["jobs"],"2026-11-12")
                self.assertEqual(first["job"]["id"],"IR-001")
            with patch("sys.stdout"):
                self.assertEqual(road.main(["claim","--db",str(db),"--night","2026-11-12"]),0)
            with closing(road.connect(db)) as conn:
                self.assertEqual(road.select_job(conn,self.plan["jobs"],"2026-11-12")["state"],
                                 "already_assigned")
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM runs").fetchone()[0],1)
            with patch("sys.stdout"):
                self.assertEqual(road.main(["claim","--db",str(db),"--night","2026-11-12"]),2)
            with patch('sys.stderr'), self.assertRaises(SystemExit):
                road.main(["complete","--db",str(db),"--night","2026-11-12",
                           "--job","IR-001","--run-id","test-run",
                           "--sha256","not-a-hash"])
            with patch("sys.stdout"):
                self.assertEqual(road.main(["complete","--db",str(db),
                    "--night","2026-11-12","--job","IR-001",
                    "--run-id","night-sofa-180","--sha256","a"*64]),0)
            with closing(road.connect(db)) as conn:
                self.assertEqual(conn.execute("SELECT status FROM runs").fetchone()[0],
                                 "candidate_verified")
            with patch("sys.stdout"):
                self.assertEqual(road.main(["claim","--db",str(db),"--night","2026-11-13"]),0)
            with closing(road.connect(db)) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM runs").fetchone()[0],2)

    def test_mac_schema_and_win_blender_boundary(self):
        self.assertEqual(self.plan["night_policy"]["run_single_blender"],True)
        self.assertEqual(self.plan["night_policy"]["blender_threads"],1)
        self.assertEqual(self.plan["night_policy"]["no_auto_stage"],True)
        self.assertEqual(self.plan["night_policy"]["no_auto_publish"],True)


if __name__=="__main__":
    unittest.main()
