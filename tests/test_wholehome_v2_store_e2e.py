"""Whole-home V2 MCP service against a PRIVATE temporary PostgreSQL cluster.

No Neon, no production DB, no remote writes. Tests real 200 m² concept planning,
safety-gated saves, owner-scoped editing, read-only rendering and undo.
"""
from __future__ import annotations
import json
import os
import pathlib
import sys
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from test_wholehome_m1_store import PgCluster, _pg_bin
from wholehome import integration, project_store
import engine

@unittest.skipIf(os.name=="nt" or _pg_bin() is None,"Unix socket throwaway PostgreSQL is required")
class WholeHomeRealDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pg=PgCluster()
        cls.env=mock.patch.dict(os.environ,{
            "DATABASE_URL":cls.pg.start(),
            "INTERIOR_VIEW_SIGNING_KEY":"strict-local-review-signing-key-"*2})
        cls.env.start()
        import psycopg
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            for rel in ["cloud/migrations/001_owner_designs.sql",
                        "cloud/wholehome/migrations/v2_001_projects.sql",
                        "cloud/wholehome/migrations/v2_002_creation_guard.sql"]:
                conn.execute((ROOT/rel).read_text("utf8"))
            conn.commit()
        cls.brief=json.loads((ROOT/"cloud/wholehome/examples/brief_200_4b2l2b.v0.json").read_text("utf8"))

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.pg.stop()

    def test_real_200sqm_create_replay_edit_undo_and_scene(self):
        token="v2_E2E_testToken_20261125_"+"Q"*44
        created=integration.create(self.brief,"User whole-home",1,
                                   "https://interior.example",token,source_hash="e"*64,network_hash="f"*64)
        self.assertTrue(created["ok"],created)
        self.assertTrue(created["saved"])
        self.assertEqual(len(created["rooms"]),11)
        self.assertEqual(created["revision"],1)
        self.assertTrue(created["door_swing"]["pass"])
        project_id,key=created["project_id"],created["project_key"]
        self.assertIn("/v2/view/"+project_id,created["viewer_url"])
        self.assertNotIn(key,created["viewer_url"])
        # Network timeout + retry must neither duplicate the project nor rotate its key.
        replay=integration.create(self.brief,"User whole-home",1,
                                  "https://interior.example",token,source_hash="e"*64,network_hash="f"*64)
        self.assertEqual((replay["project_id"],replay["project_key"]),
                         (project_id,key))
        with project_store.v1_store.db_connection() as conn,conn.cursor() as cur:
            cur.execute("SELECT count(*) n FROM wholehome_projects")
            self.assertEqual(cur.fetchone()["n"],1)
        seen=integration.read(project_id,key)
        self.assertEqual(len(seen["plan"]["spaces"]),11)
        self.assertTrue(seen["plan"]["door_swing_required"])
        self.assertEqual(seen["project"]["revision"],1)
        payload=integration.private_scene(project_id,key,"https://interior.example")
        self.assertEqual(len(payload["walls"]),34)
        self.assertEqual(len(payload["items"]),39)
        self.assertEqual(len(payload["asset_gaps"]),2)
        self.assertEqual(len(payload["openings"]),19)
        self.assertEqual(len(payload["door_swing"]["doors"]),11)
        # A view URL cannot read the database using the creator key.
        from wholehome import view_access
        view=view_access.issue(project_id)
        public=integration.public_scene(project_id,view)
        self.assertEqual(len(public["rooms"]),11)
        with self.assertRaises(PermissionError):
            integration.public_scene(project_id,key)
        with self.assertRaises(engine.CloudError):
            integration.read(project_id,"idk1_"+"A"*43)
        # Changing an opening to the exact same set of dimensions still
        # creates a revision and allows an undo without moving other rooms.
        window=next(o for o in seen["plan"]["openings"] if o["type"]=="window")
        changed=integration.edit(project_id,key,1,
                                 {"kind":"set_opening","opening":window})
        self.assertTrue(changed["ok"],changed)
        self.assertEqual(changed["revision"],2)
        self.assertTrue(changed["door_swing"]["pass"])
        undone=integration.undo(project_id,key,2)
        self.assertTrue(undone["ok"],undone)
        self.assertEqual(undone["revision"],3)
        # The safety invariant is enforced by the store itself even when an
        # upstream caller tries to replace an entire plan.
        weakened=dict(seen["plan"])
        weakened.pop("door_swing_required")
        with self.assertRaises(engine.CloudError) as error:
            project_store.mutate(project_id,{"kind":"replace_plan","plan":weakened},
                                 3,anonymous_key=key)
        self.assertEqual(error.exception.code,"DOOR_SWING_GUARD_REQUIRED")
        self.assertEqual(project_store.get(project_id,anonymous_key=key)["revision"],3)
        integration.remove(project_id,key)
        with self.assertRaises(engine.CloudError):
            integration.read(project_id,key)

if __name__=="__main__":
    unittest.main()
