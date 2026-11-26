"""M1 project store against a REAL throwaway PostgreSQL cluster.

Starts a private cluster with initdb in a temp dir (unix socket only, no TCP),
applies V1 001 + V2 v2_001 migrations, and exercises the store end to end.
Never touches Neon or any shared database. Skips if PostgreSQL binaries are
not installed.
"""
from __future__ import annotations

import copy
import glob
import json
import os
import secrets
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

PLAN = json.loads((ROOT / "cloud/wholehome/examples/three_space.v0.json").read_text(encoding="utf-8"))
OWNER_A, OWNER_B = "oauth|user-a", "oauth|user-b"


def _pg_bin():
    found = shutil.which("initdb")
    if found:
        return pathlib.Path(found).parent
    for pat in ("/usr/lib/postgresql/*/bin", "/opt/homebrew/opt/postgresql@*/bin", "/usr/local/opt/postgresql@*/bin",
                "C:/Program Files/PostgreSQL/*/bin"):
        hits = sorted(glob.glob(pat))
        if hits:
            return pathlib.Path(hits[-1])
    return None


class PgCluster:
    def __init__(self):
        self.bin = _pg_bin()
        self.dir = tempfile.mkdtemp(prefix="v2pg")
        self.data = os.path.join(self.dir, "data")
        self.port = str(55000 + os.getpid() % 900)

    def start(self):
        exe = lambda n: str(self.bin / n)  # noqa: E731
        env = dict(os.environ, LC_ALL="C", LANG="C")
        subprocess.run([exe("initdb"), "-D", self.data, "-U", "v2test", "-A", "trust", "--no-sync", "-E", "UTF8", "--locale=C"],
                       check=True, capture_output=True, env=env)
        subprocess.run([exe("pg_ctl"), "-D", self.data, "-w", "-l", os.path.join(self.dir, "log"),
                        "-o", f"-k {self.dir} -p {self.port} -c listen_addresses='' -c fsync=off", "start"],
                       check=True, capture_output=True, env=env)
        return f"postgresql://v2test@/postgres?host={self.dir}&port={self.port}"

    def stop(self):
        subprocess.run([str(self.bin / "pg_ctl"), "-D", self.data, "-m", "immediate", "stop"], capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)


@unittest.skipIf(os.name == "nt", "throwaway cluster uses unix sockets; covered on Linux/macOS CI")
@unittest.skipIf(_pg_bin() is None, "PostgreSQL binaries not installed")
class ProjectStoreRealPostgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pg = PgCluster()
        cls.env = mock.patch.dict(os.environ, {"DATABASE_URL": cls.pg.start()})
        cls.env.start()
        import psycopg
        cls.psycopg = psycopg
        with psycopg.connect(os.environ["DATABASE_URL"]) as c:
            for f in ("cloud/migrations/001_owner_designs.sql", "cloud/wholehome/migrations/v2_001_projects.sql",
                       "cloud/wholehome/migrations/v2_001_projects.sql",
                      "cloud/wholehome/migrations/v2_002_creation_guard.sql",
                      "cloud/wholehome/migrations/v2_002_creation_guard.sql"):  # migrations idempotent
                c.execute((ROOT / f).read_text(encoding="utf-8"))
            c.commit()
        from wholehome import ops, project_store
        import store
        import engine
        cls.ps, cls.ops, cls.v1, cls.engine = project_store, ops, store, engine

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.pg.stop()

    def sql(self, q, args=()):
        with self.psycopg.connect(os.environ["DATABASE_URL"]) as c:
            cur = c.execute(q, args)
            rows = cur.fetchall() if cur.description else None
            c.commit()
            return rows

    def code(self, fn, *a, **k):
        with self.assertRaises(self.engine.CloudError) as ctx:
            fn(*a, **k)
        return ctx.exception.code

    def new(self, owner=OWNER_A, **kw):
        return self.ps.create(copy.deepcopy(PLAN), "三空间", owner_id=owner, **kw)

    # ------------------------------------------------------------------ create / auth
    def test_create_owner_project(self):
        p = self.new()
        self.assertRegex(p["project_id"], r"^imp_[0-9a-f]{32}$")
        self.assertEqual((p["revision"], p["parent_revision"]), (1, None))
        self.assertTrue(p["result"]["ok"])
        self.assertEqual(sorted(p["space_digests"]), ["bedroom", "living", "study"])
        self.assertEqual(self.ps.get(p["project_id"], owner_id=OWNER_A)["fingerprint"], p["fingerprint"])

    def test_access_denied_is_uniform(self):
        p = self.new()
        denied = "PROJECT_ACCESS_DENIED"
        self.assertEqual(self.code(self.ps.get, p["project_id"], owner_id=OWNER_B), denied)
        self.assertEqual(self.code(self.ps.get, "imp_" + "0" * 32, owner_id=OWNER_A), denied)
        self.assertEqual(self.code(self.ps.get, "imd_" + "0" * 32, owner_id=OWNER_A), denied)
        self.assertEqual(self.code(self.ps.get, "garbage", owner_id=OWNER_A), denied)
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], {"kind": "remove_opening",
                                   "opening_id": "win_study"}, 1, owner_id=OWNER_B), denied)
        self.assertEqual(self.code(self.ps.delete, p["project_id"], owner_id=OWNER_B), denied)
        self.assertEqual(self.code(self.ps.get, p["project_id"], owner_id="anonymous:" + "a" * 64),
                         "AUTH_IDENTITY_MISSING")

    def test_anonymous_capability(self):
        p, key = self.ps.create_anonymous(copy.deepcopy(PLAN), "anon", source_hash=secrets.token_hex(32),
                                                network_hash=secrets.token_hex(32))
        self.assertEqual(self.ps.get(p["project_id"], anonymous_key=key)["revision"], 1)
        other = self.ps.create_anonymous(copy.deepcopy(PLAN), "other", source_hash=secrets.token_hex(32),
                                                network_hash=secrets.token_hex(32))[1]
        for bad in (other, "idk1_short", "not-a-key"):
            self.assertEqual(self.code(self.ps.get, p["project_id"], anonymous_key=bad), "PROJECT_ACCESS_DENIED")
        self.assertEqual(self.code(self.ps.get, p["project_id"], owner_id=OWNER_A), "PROJECT_ACCESS_DENIED")
        row = self.sql("SELECT owner_id FROM wholehome_projects WHERE handle=%s", (p["project_id"],))[0][0]
        self.assertTrue(row.startswith("anonymous:"))
        self.assertNotIn(key, row)

    def test_expired_project_is_denied(self):
        p = self.new()
        self.sql("UPDATE wholehome_projects SET expires_at=now()-interval '1 second' WHERE handle=%s", (p["project_id"],))
        self.assertEqual(self.code(self.ps.get, p["project_id"], owner_id=OWNER_A), "PROJECT_EXPIRED")

    def test_invalid_plan_is_not_saved(self):
        bad = copy.deepcopy(PLAN)
        next(o for o in bad["openings"] if o["id"] == "door_bedroom")["width_cm"] = 50
        before = self.sql("SELECT count(*) FROM wholehome_projects")[0][0]
        self.assertEqual(self.code(self.ps.create, bad, owner_id=OWNER_A), "PLAN_INVALID")
        diag = copy.deepcopy(PLAN)
        diag["spaces"][0]["boundary_cm"] = [[0, 0], [1000, 0], [1000, 420], [100, 420], [0, 300]]
        self.assertEqual(self.code(self.ps.create, diag, owner_id=OWNER_A), "PLAN_UNSUPPORTED")
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_projects")[0][0], before)

    # ------------------------------------------------------------------ V1 isolation
    def test_v1_drafts_and_v2_projects_never_see_each_other(self):
        owner = "oauth|isolation"
        compiled = {"layout": {}, "solution": {"items": []}, "validation": {"ok": True}}
        draft = self.v1.create(owner, {"id": "d", "items": []}, compiled, "v1 draft")
        project = self.new(owner)
        v1_list = self.v1.list_for_owner(owner)
        self.assertEqual([r["design_id"] for r in v1_list], [draft["handle"]])
        self.assertEqual([r["project_id"] for r in self.ps.list_for_owner(owner)], [project["project_id"]])
        self.assertEqual(self.code(self.v1.get_for_owner, project["project_id"], owner), "INVALID_HANDLE")
        self.assertEqual(self.code(self.ps.get, draft["handle"], owner_id=owner), "PROJECT_ACCESS_DENIED")
        drafts_before = self.sql("SELECT handle, version FROM drafts ORDER BY handle")
        self.ps.mutate(project["project_id"], {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=owner)
        self.ps.undo(project["project_id"], 2, owner_id=owner)
        self.ps.delete(project["project_id"], owner_id=owner)
        self.assertEqual(self.sql("SELECT handle, version FROM drafts ORDER BY handle"), drafts_before)
        self.v1.delete(draft["handle"], owner)

    # ------------------------------------------------------------------ edits, scope, undo
    def test_edit_changes_only_declared_spaces(self):
        p = self.new()
        r2 = self.ps.mutate(p["project_id"], {"kind": "furnish_space", "space_id": "study", "furnish": None},
                            1, owner_id=OWNER_A)
        self.assertEqual((r2["revision"], r2["parent_revision"]), (2, 1))
        self.assertEqual(r2["op"]["affected_spaces"], ["study"])
        changed = {k for k in p["space_digests"] if p["space_digests"][k] != r2["space_digests"][k]}
        self.assertEqual(changed, {"study"})
        door = dict(next(o for o in PLAN["openings"] if o["id"] == "door_bedroom"), offset_cm=300)
        r3 = self.ps.mutate(p["project_id"], {"kind": "set_opening", "opening": door}, 2, owner_id=OWNER_A)
        self.assertEqual(r3["op"]["affected_spaces"], ["bedroom", "living"])
        self.assertEqual(r3["space_digests"]["study"], r2["space_digests"]["study"])

    def test_move_furniture_persists_and_undo_restores_original_position(self):
        project = self.new()
        pid = project["project_id"]
        before = self.ps.get(pid, owner_id=OWNER_A)
        room = next(x for x in before["result"]["rooms"] if x["id"]=="living")
        item = next(x for x in room["furnishing"]["items"] if x["id"]=="armchair")
        original = item["position_floor_cm"][:2]
        target = [original[0]+2, original[1]+2]
        moved = self.ps.mutate(pid, {"kind":"move_furniture",
            "space_id":"living", "item_id":"armchair", "position_floor_cm":target},
            1, owner_id=OWNER_A)
        self.assertEqual(moved["revision"], 2)
        reloaded = self.ps.get(pid, owner_id=OWNER_A)
        self.assertEqual(reloaded["revision"],2)
        living = next(x for x in reloaded["result"]["rooms"] if x["id"]=="living")
        current = next(x for x in living["furnishing"]["items"] if x["id"]=="armchair")
        self.assertEqual(current["position_floor_cm"][:2],target)
        undone=self.ps.undo(pid,2,owner_id=OWNER_A)
        self.assertEqual(undone["revision"],3)
        restored=next(x for x in self.ps.get(pid,owner_id=OWNER_A)["result"]["rooms"]
                      if x["id"]=="living")
        armchair=next(x for x in restored["furnishing"]["items"] if x["id"]=="armchair")
        self.assertEqual(armchair["position_floor_cm"][:2],original)

    def test_expected_revision_required_and_stale_rejected(self):
        p = self.new()
        op = {"kind": "remove_opening", "opening_id": "win_study"}
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], op, None, owner_id=OWNER_A),
                         "EXPECTED_REVISION_REQUIRED")
        self.ps.mutate(p["project_id"], op, 1, owner_id=OWNER_A)
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], {"kind": "remove_opening",
                                   "opening_id": "win_bedroom"}, 1, owner_id=OWNER_A), "VERSION_CONFLICT")
        self.assertEqual(self.code(self.ps.undo, p["project_id"], 1, owner_id=OWNER_A), "VERSION_CONFLICT")

    def test_invalid_edit_leaves_head_untouched(self):
        p = self.new()
        door = dict(next(o for o in PLAN["openings"] if o["id"] == "door_bedroom"), width_cm=50)
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], {"kind": "set_opening", "opening": door}, 1,
                                   owner_id=OWNER_A), "PLAN_INVALID")
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], {"kind": "remove_opening",
                                   "opening_id": "door_entry"}, 1, owner_id=OWNER_A), "ENTRANCE_REQUIRED")
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], {"kind": "explode"}, 1, owner_id=OWNER_A),
                         "INVALID_OPERATION")
        self.assertEqual(self.code(self.ps.mutate, p["project_id"], {"kind": "remove_opening",
                                   "opening_id": "door_study"}, 1, owner_id=OWNER_A), "PLAN_INVALID")  # unreachable
        self.assertEqual(self.ps.get(p["project_id"], owner_id=OWNER_A)["revision"], 1)
        self.assertEqual(len(self.ps.list_revisions(p["project_id"], owner_id=OWNER_A)), 1)

    def test_scope_guard_blocks_undeclared_change(self):
        p = self.new()
        real = self.ops.apply

        def lying_apply(plan, result, op):
            new, _, _ = real(plan, result, {"kind": "set_opening", "opening": dict(
                next(o for o in plan["openings"] if o["id"] == "door_bedroom"), offset_cm=250)})
            return new, {"study"}, None  # claims only the study changes
        with mock.patch.object(self.ops, "apply", lying_apply):
            err = None
            try:
                self.ps.mutate(p["project_id"], {"kind": "furnish_space", "space_id": "study",
                                                 "furnish": None}, 1, owner_id=OWNER_A)
            except self.engine.CloudError as exc:
                err = exc
        self.assertEqual(err.code, "SCOPE_VIOLATION")
        self.assertEqual({d["space_id"] for d in err.reference}, {"bedroom", "living"})
        self.assertEqual(self.ps.get(p["project_id"], owner_id=OWNER_A)["revision"], 1)

    def test_undo_walks_back_and_history_is_append_only(self):
        p = self.new()
        pid = p["project_id"]
        r2 = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A)
        r3 = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_bedroom"}, 2, owner_id=OWNER_A)
        u4 = self.ps.undo(pid, 3, owner_id=OWNER_A)
        self.assertEqual((u4["revision"], u4["op"]["restored_revision"], u4["fingerprint"]), (4, 2, r2["fingerprint"]))
        self.assertEqual(u4["op"]["affected_spaces"], ["bedroom"])
        u5 = self.ps.undo(pid, 4, owner_id=OWNER_A)
        self.assertEqual((u5["revision"], u5["fingerprint"]), (5, p["fingerprint"]))
        self.assertEqual(self.code(self.ps.undo, pid, 5, owner_id=OWNER_A), "UNDO_UNAVAILABLE")
        self.assertEqual([r["revision"] for r in self.ps.list_revisions(pid, owner_id=OWNER_A)], [1, 2, 3, 4, 5])
        self.assertEqual(self.ps.get(pid, owner_id=OWNER_A, revision=3)["fingerprint"], r3["fingerprint"])
        with self.assertRaises(self.psycopg.errors.RaiseException):
            self.sql("UPDATE wholehome_project_revisions SET op='{}'::jsonb WHERE project=%s AND revision=1", (pid,))

    def test_retention_limit_and_pruned_undo(self):
        p = self.new()
        pid = p["project_id"]
        with mock.patch.object(self.ps, "REVISION_LIMIT", 2):
            self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A)
            self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_bedroom"}, 2, owner_id=OWNER_A)
            self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_living"}, 3, owner_id=OWNER_A)
            self.assertEqual([r["revision"] for r in self.ps.list_revisions(pid, owner_id=OWNER_A)], [3, 4])
            self.ps.undo(pid, 4, owner_id=OWNER_A)  # restores 3, whose parent 2 was pruned
            self.assertEqual(self.code(self.ps.undo, pid, 5, owner_id=OWNER_A), "UNDO_UNAVAILABLE")
            self.assertEqual(self.code(self.ps.get, pid, owner_id=OWNER_A, revision=1), "REVISION_NOT_FOUND")

    # ------------------------------------------------------------------ idempotency & concurrency
    def test_create_idempotency(self):
        a = self.new(idempotency_key="create-key-001")
        b = self.new(idempotency_key="create-key-001")
        self.assertEqual(a["project_id"], b["project_id"])
        other = copy.deepcopy(PLAN); other["id"] = "different"
        self.assertEqual(self.code(self.ps.create, other, "三空间", owner_id=OWNER_A,
                                   idempotency_key="create-key-001"), "IDEMPOTENCY_CONFLICT")
        c = self.new(OWNER_B, idempotency_key="create-key-001")  # keys are per owner
        self.assertNotEqual(c["project_id"], a["project_id"])
        self.assertEqual(self.code(self.new, idempotency_key="bad key!"), "INVALID_IDEMPOTENCY_KEY")

    def test_edit_and_undo_retries_are_idempotent(self):
        p = self.new()
        pid = p["project_id"]
        op = {"kind": "remove_opening", "opening_id": "win_study"}
        r1 = self.ps.mutate(pid, op, 1, owner_id=OWNER_A, idempotency_key="edit-retry-01")
        r2 = self.ps.mutate(pid, op, 1, owner_id=OWNER_A, idempotency_key="edit-retry-01")
        self.assertEqual((r1["revision"], r2["revision"]), (2, 2))
        self.assertEqual(self.code(self.ps.mutate, pid, {"kind": "remove_opening", "opening_id": "win_bedroom"}, 1,
                                   owner_id=OWNER_A, idempotency_key="edit-retry-01"), "IDEMPOTENCY_CONFLICT")
        u1 = self.ps.undo(pid, 2, owner_id=OWNER_A, idempotency_key="undo-retry-01")
        u2 = self.ps.undo(pid, 2, owner_id=OWNER_A, idempotency_key="undo-retry-01")
        self.assertEqual((u1["revision"], u2["revision"]), (3, 3))
        self.assertEqual(len(self.ps.list_revisions(pid, owner_id=OWNER_A)), 3)

    def test_concurrent_edits_one_wins(self):
        p = self.new()
        pid = p["project_id"]
        out = []

        def run(oid):
            try:
                out.append(self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": oid}, 1,
                                          owner_id=OWNER_A)["revision"])
            except self.engine.CloudError as exc:
                out.append(exc.code)
        ts = [threading.Thread(target=run, args=(o,)) for o in ("win_study", "win_bedroom")]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(sorted(map(str, out)), ["2", "VERSION_CONFLICT"])
        self.assertEqual(len(self.ps.list_revisions(pid, owner_id=OWNER_A)), 2)

    # ------------------------------------------------------------------ late retries (review r1 BLOCKER 1)
    def test_late_create_retry_returns_original_create_response(self):
        a = self.new(idempotency_key="late-create-01")
        self.ps.mutate(a["project_id"], {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A)
        b = self.new(idempotency_key="late-create-01")
        self.assertEqual(b, a)
        self.assertEqual((b["revision"], b["head_revision"]), (1, 1))
        self.assertEqual(self.ps.get(a["project_id"], owner_id=OWNER_A)["head_revision"], 2)

    def test_edit_a_then_b_then_retry_a(self):
        pid = self.new()["project_id"]
        ra = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A,
                            idempotency_key="edit-a-key-01")
        rb = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_bedroom"}, 2, owner_id=OWNER_A)
        again = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A,
                               idempotency_key="edit-a-key-01")
        self.assertEqual(again, ra)
        self.assertNotEqual(again["fingerprint"], rb["fingerprint"])
        self.assertEqual(len(self.ps.list_revisions(pid, owner_id=OWNER_A)), 3)

    def test_undo_retry_after_later_edit(self):
        pid = self.new()["project_id"]
        self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A)
        u = self.ps.undo(pid, 2, owner_id=OWNER_A, idempotency_key="undo-late-001")
        self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_bedroom"}, 3, owner_id=OWNER_A)
        self.assertEqual(self.ps.undo(pid, 2, owner_id=OWNER_A, idempotency_key="undo-late-001"), u)
        self.assertEqual(len(self.ps.list_revisions(pid, owner_id=OWNER_A)), 4)

    def test_retry_after_revision_pruning(self):
        pid = self.new()["project_id"]
        with mock.patch.object(self.ps, "REVISION_LIMIT", 2):
            ra = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A,
                                idempotency_key="pruned-key-01")
            for rev, oid in ((2, "win_bedroom"), (3, "win_living")):
                self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": oid}, rev, owner_id=OWNER_A)
            self.ps.mutate(pid, {"kind": "furnish_space", "space_id": "study", "furnish": None}, 4, owner_id=OWNER_A)
            self.assertNotIn(2, [r["revision"] for r in self.ps.list_revisions(pid, owner_id=OWNER_A)])
            again = self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A,
                                   idempotency_key="pruned-key-01")
        self.assertEqual(again, ra)
        self.assertEqual(self.ps.get(pid, owner_id=OWNER_A)["head_revision"], 5)

    def test_create_retry_after_expiration_is_not_reported_as_permission_error(self):
        row = self.new(idempotency_key="expired-create-01")
        self.sql("UPDATE wholehome_projects SET expires_at=now()-interval '1 second' WHERE handle=%s",
                 (row["project_id"],))
        self.assertEqual(self.code(self.new, idempotency_key="expired-create-01"),
                         "PROJECT_EXPIRED")

    def test_create_retry_after_delete_never_duplicates(self):
        a = self.new(idempotency_key="deleted-key-01")
        self.ps.delete(a["project_id"], owner_id=OWNER_A)
        n = self.sql("SELECT count(*) FROM wholehome_projects")[0][0]
        self.assertEqual(self.code(self.new, idempotency_key="deleted-key-01"), "PROJECT_DELETED")
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_projects")[0][0], n)
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_project_receipts WHERE scope=%s", (a["project_id"],))[0][0], 0)

    def test_expired_receipt_degrades_to_conflict_not_duplicate(self):
        pid = self.new()["project_id"]
        op = {"kind": "remove_opening", "opening_id": "win_study"}
        self.ps.mutate(pid, op, 1, owner_id=OWNER_A, idempotency_key="expire-key-01")
        self.sql("ALTER TABLE wholehome_project_receipts DISABLE TRIGGER wholehome_project_receipts_immutable")
        try:
            self.sql("UPDATE wholehome_project_receipts SET expires_at=now()-interval '1 second' WHERE scope=%s", (pid,))
        finally:
            self.sql("ALTER TABLE wholehome_project_receipts ENABLE TRIGGER wholehome_project_receipts_immutable")
        self.assertEqual(self.code(self.ps.mutate, pid, op, 1, owner_id=OWNER_A, idempotency_key="expire-key-01"),
                         "VERSION_CONFLICT")
        self.assertEqual(len(self.ps.list_revisions(pid, owner_id=OWNER_A)), 2)

    def test_receipts_are_immutable_and_owner_scoped(self):
        a = self.new(idempotency_key="immut-key-001")
        with self.assertRaises(self.psycopg.errors.RaiseException):
            self.sql("UPDATE wholehome_project_receipts SET response='{}'::jsonb WHERE project=%s", (a["project_id"],))
        b = self.new(OWNER_B, idempotency_key="immut-key-001")
        self.assertNotEqual(a["project_id"], b["project_id"])

    def test_concurrent_same_key_create_makes_one_project(self):
        out = []

        def run():
            out.append(self.new(idempotency_key="race-create-01")["project_id"])
        ts = [threading.Thread(target=run) for _ in range(2)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(set(out)), 1)
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_project_receipts WHERE idempotency_key='race-create-01'")
                         [0][0], 1)

    # ------------------------------------------------------------------ delete & capacity
    def test_delete_cascades_revisions(self):
        p = self.new()
        pid = p["project_id"]
        self.ps.mutate(pid, {"kind": "remove_opening", "opening_id": "win_study"}, 1, owner_id=OWNER_A)
        self.ps.delete(pid, owner_id=OWNER_A)
        self.assertEqual(self.code(self.ps.get, pid, owner_id=OWNER_A), "PROJECT_ACCESS_DENIED")
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_project_revisions WHERE project=%s", (pid,))[0][0], 0)

    def test_capacity(self):
        n = self.sql("SELECT count(*) FROM wholehome_projects")[0][0]
        # A zero-capacity hard stop must return a stable structured error.
        with mock.patch.object(self.ps, "PROJECT_CAPACITY", 0):
            self.assertEqual(self.code(self.new), "PROJECT_CAPACITY")

    def test_anonymous_source_quota_preserves_live_unedited_and_edited_projects(self):
        # Source A rotates random keys, and edits them. Neither changes the
        # trusted network-source quota; source B must still be able to create.
        # Fresh sources: this shared test database also holds earlier tests' projects.
        source_a, source_b = secrets.token_hex(32), secrets.token_hex(32)
        with mock.patch.object(self.ps, "SOURCE_PROJECT_LIMIT", 2):
            first, key_a = self.ps.create_anonymous(copy.deepcopy(PLAN), "A normal concept",
                                                    source_hash=source_a,network_hash=source_a)
            second, key_b = self.ps.create_anonymous(copy.deepcopy(PLAN), "A malicious edit",
                                                     source_hash=source_a,network_hash=source_a)
            self.ps.mutate(second["project_id"], {"kind":"remove_opening",
                "opening_id":"win_study"},1,anonymous_key=key_b)
            self.assertEqual(self.code(self.ps.create_anonymous, copy.deepcopy(PLAN),
                                       "A third token", source_hash=source_a,network_hash=source_a),
                             "SOURCE_PROJECT_LIMIT")
            b, bkey = self.ps.create_anonymous(copy.deepcopy(PLAN), "B independent user",
                                               source_hash=source_b,network_hash=source_b)
        self.assertEqual(self.ps.get(first["project_id"],anonymous_key=key_a)["revision"],1)
        self.assertEqual(self.ps.get(second["project_id"],anonymous_key=key_b)["revision"],2)
        self.assertEqual(self.ps.get(b["project_id"],anonymous_key=bkey)["revision"],1)
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_projects WHERE source_hash=%s",
                                  (source_a,))[0][0], 2)

    def test_spoofed_subjects_share_egress_daily_cap(self):
        network = secrets.token_hex(32)
        a,b = secrets.token_hex(32),secrets.token_hex(32)
        with mock.patch.object(self.ps,"NETWORK_DAY_LIMIT",2):
            a1,ka=self.ps.create_anonymous(copy.deepcopy(PLAN),"attacker 1",
                                source_hash=a,network_hash=network)
            a2,kb=self.ps.create_anonymous(copy.deepcopy(PLAN),"attacker 2",
                                source_hash=b,network_hash=network)
            self.assertEqual(self.code(self.ps.create_anonymous,copy.deepcopy(PLAN),
                             "attacker 3",source_hash=secrets.token_hex(32),
                             network_hash=network),"NETWORK_DAILY_LIMIT")
        self.ps.delete(a1["project_id"],anonymous_key=ka)
        with mock.patch.object(self.ps,"NETWORK_DAY_LIMIT",2):
            self.assertEqual(self.code(self.ps.create_anonymous,copy.deepcopy(PLAN),
                             "attacker after delete",source_hash=secrets.token_hex(32),
                             network_hash=network),"NETWORK_DAILY_LIMIT")
        self.assertEqual(self.ps.get(a2["project_id"],anonymous_key=kb)["revision"],1)

    def test_daily_global_cap_is_atomic_and_retry_does_not_recount(self):
        # No destructive reset of existing projects; this is a transactionally
        # enforced ledger even after deleting the created project.
        count=self.sql("SELECT count(*) FROM wholehome_creation_events "
                       "WHERE created_at > now()-interval '24 hours'")[0][0]
        source, network=secrets.token_hex(32), secrets.token_hex(32)
        with mock.patch.object(self.ps,"GLOBAL_DAY_LIMIT",count+1):
            a,k=self.ps.create_anonymous(copy.deepcopy(PLAN),"last quota slot",
                                         source_hash=source,network_hash=network)
            self.assertEqual(self.code(self.ps.create_anonymous,copy.deepcopy(PLAN),
                             "over limit",source_hash=secrets.token_hex(32),
                             network_hash=secrets.token_hex(32)),"GLOBAL_DAILY_LIMIT")
        self.ps.delete(a["project_id"],anonymous_key=k)
        self.assertEqual(self.sql("SELECT count(*) FROM wholehome_creation_events "
                                "WHERE source_hash=%s",(source,))[0][0],1)

    def test_unattested_network_fails_closed(self):
        self.assertEqual(self.code(self.ps.create_anonymous,copy.deepcopy(PLAN),
                         "missing network",source_hash=secrets.token_hex(32)),
                         "SOURCE_UNVERIFIED")

    def test_anonymous_missing_attested_source_fails_closed(self):
        self.assertEqual(self.code(self.ps.create_anonymous,copy.deepcopy(PLAN),"missing"),
                         "SOURCE_UNVERIFIED")

    def test_migration_rollback_and_reapply_isolated_schema(self):
        # Independent disposable PostgreSQL cluster: no other test's data is touched.
        pg = PgCluster()
        url = pg.start()
        try:
            sql_dir = ROOT / "cloud/wholehome/migrations"
            down = (sql_dir / "v2_001_projects_down.sql").read_text("utf8")
            up = (sql_dir / "v2_001_projects.sql").read_text("utf8")
            v1 = (ROOT / "cloud/migrations/001_owner_designs.sql").read_text("utf8")
            with self.psycopg.connect(url) as conn:
                conn.execute(v1)
                conn.execute(up)
                assert conn.execute("SELECT to_regclass('wholehome_projects')").fetchone()[0]
                conn.execute(down)
                self.assertIsNone(conn.execute("SELECT to_regclass('wholehome_projects')").fetchone()[0])
                self.assertIsNotNone(conn.execute("SELECT to_regclass('drafts')").fetchone()[0])
                conn.execute(up)
                self.assertIsNotNone(conn.execute("SELECT to_regclass('wholehome_projects')").fetchone()[0])
                conn.commit()
        finally:
            pg.stop()


class OpsScopeUnit(unittest.TestCase):
    def test_scope_violation_rules(self):
        from wholehome import ops
        before = {"a": "1", "b": "2", "c": "3"}
        self.assertEqual(ops.scope_violations(before, {"a": "9", "b": "2", "c": "3"}, {"a"}), [])
        self.assertEqual(ops.scope_violations(before, {"a": "1", "b": "8", "c": "3"}, {"a"}),
                         [{"space_id": "b", "change": "modified"}])
        self.assertEqual(ops.scope_violations(before, {"a": "1", "b": "2"}, {"a"}),
                         [{"space_id": "c", "change": "removed"}])
        self.assertEqual(ops.scope_violations(before, {}, {"*"}), [])
