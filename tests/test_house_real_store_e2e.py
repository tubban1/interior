"""House multi-storey drafts exercised against an isolated local PostgreSQL.

Uses THE SAME production-style wholehome_projects, revision and immutable
idempotency tables. Never touches Neon, user projects or live credentials.
"""
from __future__ import annotations

import copy
import os
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"cloud"),str(ROOT/"tests")]
from test_wholehome_m1_store import PgCluster, _pg_bin
from test_unified_house_scene import house, rectangle
import unified_design as design
from wholehome import project_store
import engine


@unittest.skipIf(os.name=="nt" or _pg_bin() is None,
                 "A private Unix PostgreSQL test cluster is required")
class HouseRealStore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pg=PgCluster()
        cls.env=mock.patch.dict(os.environ,{
          "DATABASE_URL":cls.pg.start(),
          "INTERIOR_VIEW_SIGNING_KEY":"house-test-key-not-for-prod-"*3})
        cls.env.start()
        import psycopg
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            for migration in (
                "cloud/migrations/001_owner_designs.sql",
                "cloud/wholehome/migrations/v2_001_projects.sql",
                "cloud/wholehome/migrations/v2_002_creation_guard.sql",
            ):
                conn.execute((ROOT/migration).read_text("utf8"))
            conn.commit()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.pg.stop()

    def test_create_replay_authorize_edit_invalid_undo_and_delete(self):
        brief={"schema":"interior.design.brief.v1","scope":"house","house":house()}
        retry="house-local-only-draft-key-"+"Z"*48
        created=design.create_design(brief,"House revision test",1,retry,
                                     source_hash="c"*64,network_hash="d"*64)
        self.assertTrue(created["ok"],created)
        self.assertTrue(created["saved"])
        self.assertEqual(created["scope"],"house")
        self.assertEqual(created["status"],"geometry_validated_only")
        self.assertFalse(created["full_3d_complete"])
        self.assertFalse(created["release_approved"])
        self.assertIsNone(created["viewer_url"])
        self.assertEqual(created["revision"],1)
        self.assertEqual(len(created["storeys"]),2)
        project_id,key=created["project_id"],created["project_key"]
        self.assertTrue(project_id.startswith("imp_"))
        replay=design.create_design(brief,"House revision test",1,retry,
                                     source_hash="c"*64,network_hash="d"*64)
        self.assertEqual((replay["project_id"],replay["project_key"]),
                         (project_id,key))
        with project_store.v1_store.db_connection() as conn,conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM wholehome_projects")
            self.assertEqual(cur.fetchone()["n"],1)
            cur.execute("SELECT COUNT(*) AS n FROM wholehome_project_revisions")
            self.assertEqual(cur.fetchone()["n"],1)
        seen=design.get_design(project_id,key)
        self.assertEqual(seen["scope"],"house")
        self.assertEqual(len(seen["plan"]["site"]["storeys"]),2)
        self.assertEqual(seen["project"]["revision"],1)
        scene=design.get_scene(project_id,key)
        self.assertTrue(scene["saved"])
        self.assertFalse(scene["full_3d_complete"])
        self.assertEqual(scene["project_id"],project_id)
        self.assertEqual(scene["revision"],1)
        self.assertEqual(scene["editable_scope"],"verified_storey_elevation_clear_height_only")
        self.assertEqual(len(scene["edit_source"]["storeys"]),2)
        self.assertNotIn("project_key",scene)
        self.assertNotIn(key,str(scene))
        with self.assertRaises(engine.CloudError) as denial:
            design.get_scene(project_id,"idk1_"+"A"*43)
        self.assertEqual(denial.exception.code,"PROJECT_ACCESS_DENIED")

        updated_level=copy.deepcopy(brief["house"]["storeys"][0])
        updated_level["clear_height_cm"]=260
        op={"kind":"set_house_level","level_id":"ground","level":updated_level}
        edited=design.edit_design(project_id,key,1,op,
                                   "house_edit_001_20261129")
        self.assertTrue(edited["saved"])
        self.assertEqual(edited["revision"],2)
        self.assertFalse(edited["full_3d_complete"])
        self.assertEqual(design.get_scene(project_id,key)["levels"][0]["clear_height_cm"],260)
        reedit=design.edit_design(project_id,key,1,op,
                                  "house_edit_001_20261129")
        self.assertEqual(reedit,edited,"idempotency must return EXACT prior receipt")
        with self.assertRaises(engine.CloudError) as clash:
            design.edit_design(project_id,key,1,op,"house_edit_other_20261129")
        self.assertEqual(clash.exception.code,"VERSION_CONFLICT")
        with self.assertRaises(engine.CloudError) as changed:
            design.edit_design(project_id,key,1,{"kind":"set_house_connector",
              "connector_id":"stair_a","connector":{}},
              "house_edit_001_20261129")
        self.assertIn(changed.exception.code,("IDEMPOTENCY_CONFLICT","INVALID_HOUSE_OPERATION"))

        broken_level=copy.deepcopy(brief["house"]["storeys"][1])
        broken_level["voids"]=[]
        with self.assertRaises(engine.CloudError) as broken:
            design.edit_design(project_id,key,2,{"kind":"set_house_level",
               "level_id":"upper","level":broken_level})
        self.assertEqual(broken.exception.code,"REALWORLD_UPPER_SLAB_NOT_OPEN")
        self.assertEqual(design.get_scene(project_id,key)["revision"],2)

        undo=design.undo_design(project_id,key,2,"house_undo_20261129")
        self.assertEqual(undo["revision"],3)
        self.assertEqual(design.get_scene(project_id,key)["levels"][0]["clear_height_cm"],270)
        self.assertEqual(undo,design.undo_design(project_id,key,2,"house_undo_20261129"))

        outcome=design.delete_design(project_id,key)
        self.assertTrue(outcome["deleted"])
        with self.assertRaises(engine.CloudError):
            design.get_design(project_id,key)
        with self.assertRaises(engine.CloudError) as deleted_retry:
            design.create_design(brief,"House revision test",1,retry,
                                 source_hash="c"*64,network_hash="d"*64)
        self.assertEqual(deleted_retry.exception.code,"PROJECT_DELETED")


if __name__=="__main__":
    unittest.main()
