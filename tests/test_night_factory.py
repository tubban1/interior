"""Offline durable night worker unit tests. No actual Blender jobs."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import closing

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from night_factory import worker as nf


class NightWorkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.patch_base = mock.patch.object(nf, "BASE", base / "output" / "night_factory")
        self.patch_root = mock.patch.object(nf, "ROOT", base)
        self.patch_base.start()
        self.patch_root.start()
        self.addCleanup(self.patch_base.stop)
        self.addCleanup(self.patch_root.stop)

    def jobs(self):
        return [
            {"id": "night-table-round-0123456789", "host": "mac",
             "family": "table", "form": "round", "params": {"diameter": 100}, "sha256": "a"*64},
            {"id": "night-sofa-two-seat-012345678", "host": "windows",
             "family": "sofa", "form": "two_seat", "params": {"width": 180}, "sha256": "b"*64},
        ]

    def test_seed_is_idempotent_and_host_partitioned(self):
        with mock.patch.object(nf, "manifest_jobs", return_value=self.jobs()[:1]):
            with closing(nf.db("mac")) as conn:
                self.assertEqual(nf.seed(conn, "mac")["new_jobs"], 1)
                self.assertEqual(nf.seed(conn, "mac")["new_jobs"], 0)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0], 1)

    def test_recover_abandoned_jobs_without_overwriting_evidence(self):
        with mock.patch.object(nf, "manifest_jobs", return_value=self.jobs()[:1]):
            with closing(nf.db("mac")) as conn:
                nf.seed(conn,"mac")
                with mock.patch.object(nf,"commit",return_value="deadbeef"):
                    first=nf.claim(conn,"mac",12)
                self.assertEqual(first["attempt"],1)
                nf.recover_interrupted(conn)
                with conn:
                    conn.execute("UPDATE jobs SET params=? WHERE id=?",
                                 (json.dumps({"diameter":120}), first["id"]))
                with mock.patch.object(nf,"commit",return_value="deadbeef"):
                    second=nf.claim(conn,"mac",12)
                self.assertEqual(second["attempt"],2)
                self.assertEqual(second["params"]["diameter"],120)
                self.assertEqual(first["run_id"],second["run_id"])
                self.assertTrue(first["run_id"].startswith("work-"))
                nf.recover_interrupted(conn)
                self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0], "failed")

    def test_window_is_zurich_local(self):
        tz=timezone(timedelta(hours=1))
        self.assertFalse(nf.allowed(datetime(2026,11,11,0,29,tzinfo=tz)))
        self.assertTrue(nf.allowed(datetime(2026,11,11,0,30,tzinfo=tz)))
        self.assertTrue(nf.allowed(datetime(2026,11,11,8,29,tzinfo=tz)))
        self.assertFalse(nf.allowed(datetime(2026,11,11,8,30,tzinfo=tz)))

    def test_night_cap_applies_to_attempts(self):
        with mock.patch.object(nf,"manifest_jobs",return_value=self.jobs()[:1]):
            with closing(nf.db("mac")) as conn:
                nf.seed(conn,"mac")
                with mock.patch.object(nf,"commit",return_value="deadbeef"):
                    claimed=nf.claim(conn,"mac",1)
                    self.assertIsNotNone(claimed)
                    self.assertIsNone(nf.claim(conn,"mac",1))

    def test_no_blender_calls_when_outside_window(self):
        with closing(nf.db("mac")) as conn, \
             mock.patch.object(nf,"manifest_jobs",return_value=self.jobs()[:1]), \
             mock.patch.object(nf,"allowed",return_value=False), \
             mock.patch.object(nf,"execute_job") as run:
            args=type("A",(),{"force":False,"max_per_night":12,"blender":None,"timeout_seconds":7200})
            result=nf.tick(conn,"mac",args)
            self.assertEqual(result["status"],"outside_night_window")
            run.assert_not_called()

    def test_rejects_resource_shortage_without_claim(self):
        with closing(nf.db("mac")) as conn, \
             mock.patch.object(nf,"manifest_jobs",return_value=self.jobs()[:1]), \
             mock.patch.object(nf,"resource_check",return_value={"ok":False}), \
             mock.patch.object(nf,"execute_job") as run:
            args=type("A",(),{"force":True,"max_per_night":12,"blender":None,"timeout_seconds":7200})
            self.assertEqual(nf.tick(conn,"mac",args)["status"],"paused_resource_guard")
            self.assertEqual(conn.execute("SELECT status FROM jobs").fetchone()[0],"queued")
            run.assert_not_called()

    def test_catalog_has_unique_safe_ids_and_disjoint_hosts(self):
        # Read committed plan (tests during same worktree even when the db root is patched).
        plan=Path(__file__).resolve().parents[1]/"tools"/"night_factory"/"jobs.v1.json"
        rows=json.loads(plan.read_text(encoding="utf-8"))["jobs"]
        self.assertEqual(len(rows),len({job["id"] for job in rows}))
        self.assertTrue(all(job["host"] in ("mac","windows") for job in rows))
        self.assertTrue(all(len(job["id"]+"-a2") <=61 for job in rows))
        self.assertGreater(sum(j["host"]=="mac" for j in rows), 20)
        self.assertGreater(sum(j["host"]=="windows" for j in rows), 20)


if __name__=="__main__":
    unittest.main()
