"""Full House create/edit/undo/idempotency/owner tests on isolated PostgreSQL.

An ephemeral initdb cluster on Unix socket. Never touches Neon or production.
Only the preexisting wholehome_projects/revisions/receipts tables are used.
"""
from __future__ import annotations

import copy
import os
from pathlib import Path
import secrets
import sys
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))

import engine
import unified_design
from wholehome import project_store, house_ops
from tests.test_unified_house_scene import house, ellipse, rectangle
from tests.test_wholehome_m1_store import PgCluster, _pg_bin


@unittest.skipIf(os.name=="nt" or _pg_bin() is None,
                 "Private Unix-socket PostgreSQL cluster unavailable")
class HouseSameDatabaseE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pg=PgCluster()
        cls.env=mock.patch.dict(os.environ,{"DATABASE_URL":cls.pg.start(),
                "INTERIOR_VIEW_SIGNING_KEY":"house-throwaway-unit-test-only-key-"+("q"*50)})
        cls.env.start()
        import psycopg
        cls.psycopg=psycopg
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            for rel in ("cloud/migrations/001_owner_designs.sql",
                        "cloud/wholehome/migrations/v2_001_projects.sql",
                        "cloud/wholehome/migrations/v2_002_creation_guard.sql"):
                conn.execute((ROOT/rel).read_text("utf8"))
            conn.commit()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop();cls.pg.stop()

    def count(self,sql,params=()):
        with self.psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            return conn.execute(sql,params).fetchone()[0]

    def base_plan(self):
        return {"schema":"interior.house.plan.v1","plan_scope":"house",
                "site":house(with_pillar=True),"required_outline_kind":None}

    def created(self):
        return project_store.create(self.base_plan(),"Test House",
                                    owner_id="oauth|house-m3-tests")

    def code(self,fn,*a,**k):
        with self.assertRaises(engine.CloudError) as caught:fn(*a,**k)
        return caught.exception.code

    def test_one_store_append_only_saved_scene_and_private_owner(self):
        project=self.created()
        pid=project["project_id"]
        self.assertEqual(project["revision"],1)
        self.assertEqual(project["result"]["schema"],"interior.house.validation.v1")
        self.assertEqual(sorted(project["space_digests"]),["ground","upper"])
        self.assertEqual(project["result"]["fingerprint"],
                         project_store._sha(project["plan"]))
        self.assertFalse(project["result"]["full_3d_complete"])
        loaded=project_store.get(pid,owner_id="oauth|house-m3-tests")
        self.assertEqual(loaded["revision"],1)
        self.assertEqual(len(loaded["result"]["levels"]),2)
        self.assertLess(len(str(loaded["result"])),len(str(unified_design.house_scene.build(
            loaded["plan"]["site"]))),
            "revision stores compact facts, not full triangles")
        self.assertEqual(self.code(project_store.get,pid,owner_id="oauth|other"),
                         "PROJECT_ACCESS_DENIED")
        self.assertEqual(self.count("SELECT count(*) FROM wholehome_projects WHERE handle=%s",(pid,)),1)
        self.assertEqual(self.count("SELECT count(*) FROM drafts"),0)

    def test_oauth_create_replay_edit_and_undo_rebuilds_same_house(self):
        payload={"schema":"interior.design.brief.v1",
                 "scope":"house","house":house(with_pillar=True)}
        token="house-m3-acceptance-idempotent-"+secrets.token_hex(16)
        kwargs={"title":"Real House","owner_id":"mcp-oauth:"+"d"*64,
                "network_hash":"e"*64,"retry_token":token}
        saved=unified_design.create_design(payload,**kwargs)
        repeated=unified_design.create_design(payload,**kwargs)
        self.assertEqual(saved["project_id"],repeated["project_id"])
        self.assertNotIn("project_key",saved)
        pid,key=saved["project_id"],kwargs["owner_id"]
        self.assertEqual(saved["revision"],1)
        self.assertTrue(saved["saved"])
        self.assertFalse(saved["full_3d_complete"])
        self.assertEqual(saved["viewer_url"],None)
        self.assertEqual(self.count("SELECT count(*) FROM wholehome_projects WHERE handle=%s",(pid,)),1)
        loaded=unified_design.get_design(pid,key)
        self.assertEqual(loaded["scope"],"house")
        scene=unified_design.get_scene(pid,key)
        self.assertTrue(scene["saved"])
        self.assertEqual(scene["schema"],"interior.house.scene.v1")
        self.assertEqual(scene["revision"],1)
        self.assertEqual(scene["levels"][1]["mesh"]["floor"]["mesh_area_m2"],71.84)
        self.assertNotIn("project_key",scene)

        op={"kind":"house_set_level_elevation","level_id":"upper",
            "elevation_cm":320,"confirm_geometry_change":True}
        changed=unified_design.edit_design(pid,key,1,op,retry_token="m3-edit-"+secrets.token_hex(16))
        self.assertTrue(changed["saved"])
        self.assertEqual(changed["revision"],2)
        self.assertEqual(unified_design.get_scene(pid,key)["levels"][1]["elevation_cm"],320)
        self.assertEqual(self.code(project_store.get,pid,owner_id="mcp-oauth:"+"x"*64),
                         "PROJECT_ACCESS_DENIED")
        foreign="mcp-oauth:"+"f"*64
        for call,args in ((unified_design.get_scene,(pid,foreign)),
                          (unified_design.edit_design,(pid,foreign,2,op)),
                          (unified_design.undo_design,(pid,foreign,2)),
                          (unified_design.delete_design,(pid,foreign))):
            self.assertEqual(self.code(call,*args),"PROJECT_ACCESS_DENIED")
        self.assertEqual(unified_design.get_scene(pid,key)["revision"],2)
        undone=unified_design.undo_design(pid,key,2)
        self.assertEqual(undone["revision"],3)
        restored=unified_design.get_scene(pid,key)
        self.assertEqual(restored["levels"][1]["elevation_cm"],300)
        self.assertEqual(restored["revision"],3)
        self.assertFalse(restored["full_3d_complete"])

    def test_no_structural_edit_leaks_to_other_storeys_and_invalid_has_no_write(self):
        project=self.created()
        pid=project["project_id"]
        original=project["space_digests"]
        obstacle={"id":"extra_pillar","kind":"column",
                  "boundary":rectangle(50,50,800,600)}
        # Changes isolated lower floor but full House audit still runs.
        proposed=copy.deepcopy(project["plan"]["site"]["storeys"][0]
                              .get("fixed_obstacles",[]))+[obstacle]
        op={"kind":"house_set_level_fixed_obstacles","level_id":"ground",
            "fixed_obstacles":proposed,"confirm_geometry_change":True}
        changed=project_store.mutate(pid,op,1,owner_id="oauth|house-m3-tests")
        self.assertEqual(changed["revision"],2)
        self.assertNotEqual(original["ground"],changed["space_digests"]["ground"])
        self.assertEqual(original["upper"],changed["space_digests"]["upper"])
        self.assertEqual(changed["op"]["affected_spaces"],["ground"])
        # Invalid stack overlap cannot commit and preserves the head revision.
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_elevation","level_id":"upper",
            "elevation_cm":200,"confirm_geometry_change":True},2,
            owner_id="oauth|house-m3-tests"),"REALWORLD_STOREY_COLLISION")
        self.assertEqual(project_store.get(pid,owner_id="oauth|house-m3-tests")["revision"],2)
        # Removing real upper stairwell would put intact slab in the way.
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_voids","level_id":"upper","voids":[],
            "confirm_geometry_change":True},2,owner_id="oauth|house-m3-tests"),
                         "REALWORLD_UPPER_SLAB_NOT_OPEN")
        self.assertEqual(project_store.get(pid,owner_id="oauth|house-m3-tests")["revision"],2)

    def test_mandatory_ellipse_cannot_be_replaced_and_keys_cannot_cross(self):
        single={"schema":"interior.realworld.site.v1",
                "jurisdiction":{"country":"CH"},"required_features":[],
                "storeys":[{"id":"elliptic","elevation_cm":0,"clear_height_cm":285,
                            "envelope":ellipse()}],"vertical_connections":[]}
        plan={"schema":"interior.house.plan.v1","plan_scope":"house",
              "site":single,"required_outline_kind":"elliptical"}
        project=project_store.create(plan,"Ellipse",owner_id="oauth|house-m3-tests")
        pid=project["project_id"]
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_envelope","level_id":"elliptic",
            "envelope":rectangle(1200,800),"confirm_geometry_change":True},1,
            owner_id="oauth|house-m3-tests"),"HOUSE_MANDATORY_SHAPE_MISMATCH")
        self.assertEqual(project_store.get(pid,owner_id="oauth|house-m3-tests")["revision"],1)
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_elevation","level_id":"elliptic",
            "elevation_cm":100},1,owner_id="oauth|someone-else"),"PROJECT_ACCESS_DENIED")
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"replace_plan","plan":plan},1,
            owner_id="oauth|house-m3-tests"),"INVALID_HOUSE_OPERATION")
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_elevation","level_id":"elliptic",
            "elevation_cm":100},1,
            owner_id="oauth|house-m3-tests"),"HOUSE_STRUCTURAL_CHANGE_REQUIRES_CONFIRMATION")

    def test_explicit_treads_save_reopen_and_undo_in_same_project_store(self):
        from tests.test_house_straight_stairs import stair_house
        site=stair_house()
        steps=site["vertical_connections"][0].pop("stair_run")
        plan={"schema":"interior.house.plan.v1","plan_scope":"house",
              "site":site,"required_outline_kind":None}
        stored=project_store.create(plan,"Stairs",owner_id="oauth|house-m3-tests")
        pid=stored["project_id"]
        self.assertEqual(stored["result"]["vertical_connections"][0]["geometry_status"],
                         "footprint_and_landings_only")
        with_run=project_store.mutate(pid,{
            "kind":"house_set_stair_run","connection_id":"stairs",
            "stair_run":steps,"confirm_geometry_change":True},1,
            owner_id="oauth|house-m3-tests")
        self.assertEqual(with_run["revision"],2)
        self.assertEqual(with_run["op"]["affected_spaces"],["ground","upper"])
        self.assertEqual(with_run["result"]["vertical_connections"][0]["geometry_status"],
                         "parametric_stair_treads_geometry_verified")
        saved_plan=project_store.get(pid,owner_id="oauth|house-m3-tests")["plan"]
        from wholehome.house_scene import build
        rebuilt=build(saved_plan["site"])
        self.assertEqual(rebuilt["verified_straight_stair_flights"],1)
        self.assertEqual(len(rebuilt["vertical_connections"][0]["stair_run"]["mesh"]["triangles"]),216)
        self.assertFalse(rebuilt["full_3d_complete"])
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_elevation","level_id":"upper",
            "elevation_cm":420,"confirm_geometry_change":True},2,
            owner_id="oauth|house-m3-tests"),"STAIR_RISE_GOING_INVALID")
        self.assertEqual(project_store.get(pid,owner_id="oauth|house-m3-tests")["revision"],2)
        undone=project_store.undo(pid,2,owner_id="oauth|house-m3-tests")
        self.assertEqual(undone["revision"],3)
        self.assertIsNone(build(project_store.get(
            pid,owner_id="oauth|house-m3-tests")["plan"]["site"])
            ["vertical_connections"][0]["stair_run"])

    def test_room_partition_edit_reopen_invalid_rollback_and_undo(self):
        from tests.test_house_floor_room_topology import building
        from tests.test_house_partition_geometry import door_site
        owner="oauth|house-m3-partitions"
        plan={"schema":"interior.house.plan.v1","plan_scope":"house","site":building(),"required_outline_kind":None}
        saved=project_store.create(plan,"Partition test",owner_id=owner)
        pid=saved["project_id"]
        site,_=door_site()
        op={"kind":"house_set_room_layout","level_id":"ground","room_layout":site["storeys"][0]["room_layout"],"confirm_geometry_change":True}
        changed=project_store.mutate(pid,op,1,owner_id=owner)
        self.assertEqual(changed["revision"],2)
        loaded=project_store.get(pid,owner_id=owner)
        scene=unified_design.house_scene.build(loaded["plan"]["site"])
        self.assertEqual(scene["levels"][0]["room_graph"]["interior_passages"][0]["id"],"door_one")
        self.assertEqual(saved["space_digests"]["upper"],loaded["space_digests"]["upper"])
        bad=copy.deepcopy(op);bad["room_layout"]["partition_openings"][0]["width_cm"]=2
        self.assertEqual(self.code(project_store.mutate,pid,bad,2,owner_id=owner),"CURVED_PASSAGE_UNSAFE")
        self.assertEqual(project_store.get(pid,owner_id=owner)["revision"],2)
        undone=project_store.undo(pid,2,owner_id=owner)
        self.assertEqual(undone["revision"],3)
        self.assertEqual(unified_design.house_scene.build(undone["plan"]["site"])["levels"][0]["room_graph"]["interior_passages"],[])

    def test_facade_edit_invalid_rollback_and_reopen(self):
        from tests.test_house_floor_room_topology import building
        from tests.test_house_facade_clearance import opening
        owner="oauth|house-facade-tests"
        plan={"schema":"interior.house.plan.v1","plan_scope":"house","site":building(),"required_outline_kind":None}
        saved=project_store.create(plan,"Facade test",owner_id=owner)
        pid=saved["project_id"]
        op={"kind":"house_set_facade_openings","level_id":"ground","facade_openings":[opening()],"confirm_geometry_change":True}
        changed=project_store.mutate(pid,op,1,owner_id=owner)
        self.assertEqual(changed["result"]["levels"][0]["facade_opening_count"],1)
        self.assertEqual(changed["space_digests"]["upper"],saved["space_digests"]["upper"])
        bad=copy.deepcopy(op);bad["facade_openings"][0]["offset_cm"]=0
        self.assertEqual(self.code(project_store.mutate,pid,bad,2,owner_id=owner),"HOUSE_FACADE_RANGE")
        loaded=project_store.get(pid,owner_id=owner)
        self.assertEqual(loaded["revision"],2)
        self.assertEqual(unified_design.house_scene.build(loaded["plan"]["site"])["levels"][0]["mesh"]["outer_walls"]["opening_count"],1)
        undone=project_store.undo(pid,2,owner_id=owner)
        self.assertEqual(undone["result"]["levels"][0]["facade_opening_count"],0)

    def test_published_floor_furniture_edit_reopen_undo(self):
        from tests.test_house_floor_room_topology import building
        from tests.test_house_published_furniture import item
        owner="oauth|house-furniture-tests"
        plan={"schema":"interior.house.plan.v1","plan_scope":"house","site":building(),"required_outline_kind":None}
        saved=project_store.create(plan,"Furniture test",owner_id=owner)
        pid=saved["project_id"]
        op={"kind":"house_set_furniture","level_id":"ground","furniture":[item()],"confirm_geometry_change":True}
        changed=project_store.mutate(pid,op,1,owner_id=owner)
        self.assertEqual(changed["result"]["levels"][0]["furniture_count"],1)
        self.assertEqual(changed["space_digests"]["upper"],saved["space_digests"]["upper"])
        bad=copy.deepcopy(op);bad["furniture"][0]["position_cm"]=[280,300]
        self.assertEqual(self.code(project_store.mutate,pid,bad,2,owner_id=owner),"REALWORLD_CONNECTOR_BLOCKED_BY_STRUCTURE")
        loaded=project_store.get(pid,owner_id=owner)
        self.assertEqual(loaded["revision"],2)
        self.assertEqual(unified_design.house_scene.build(loaded["plan"]["site"])["levels"][0]["furniture"][0]["asset_id"],item()["asset_id"])
        undone=project_store.undo(pid,2,owner_id=owner)
        self.assertEqual(undone["result"]["levels"][0]["furniture_count"],0)

    def test_analytic_home_saved_and_reopened_with_real_scope_and_undo(self):
        from tests.test_unified_analytic_scopes import brief
        payload=brief("home")
        result=unified_design.create_design(payload,title="Analytic home",owner_id="mcp-oauth:"+"f"*64,network_hash="1"*64)
        pid,key=result["project_id"],"mcp-oauth:"+"f"*64
        self.assertEqual(result["scope"],"home")
        scene=unified_design.get_scene(pid,key)
        self.assertEqual(scene["scope"],"home");self.assertEqual(scene["levels"][0]["shape"]["family"],"ellipse")
        op={"kind":"house_set_furniture","level_id":"ground","confirm_geometry_change":True,"furniture":[{"id":"chair","room_id":"living","asset_id":"chair_dining_wood_4f2593547e25098c","position_cm":[0,160],"rotation_deg":0}]}
        saved=unified_design.edit_design(pid,key,1,op)
        self.assertEqual(saved["scope"],"home");self.assertEqual(saved["revision"],2)
        self.assertEqual(unified_design.get_scene(pid,key)["levels"][0]["furniture"][0]["id"],"chair")
        undone=unified_design.undo_design(pid,key,2)
        self.assertEqual(undone["revision"],3);self.assertEqual(unified_design.get_scene(pid,key)["levels"][0]["furniture"],[])
        self.assertEqual(unified_design.get_design(pid,key)["scope"],"home")

    def test_fixture_edit_reopen_failed_move_and_undo(self):
        from tests.test_house_fixtures import site
        owner="oauth|fixture-store-tests"
        source=site(); fixtures=source["storeys"][0].pop("fixtures")
        plan={"schema":"interior.house.plan.v1","plan_scope":"house","site":source,"required_outline_kind":None}
        saved=project_store.create(plan,"Fixtures",owner_id=owner)
        pid=saved["project_id"]
        op={"kind":"house_set_fixtures","level_id":"ground","fixtures":fixtures,"confirm_geometry_change":True}
        changed=project_store.mutate(pid,op,1,owner_id=owner)
        self.assertEqual(changed["result"]["levels"][0]["fixture_count"],5)
        loaded=project_store.get(pid,owner_id=owner)
        self.assertEqual(len(unified_design.house_scene.build(loaded["plan"]["site"])["levels"][0]["fixtures"]),5)
        bad=copy.deepcopy(op);bad["fixtures"][4]["position_cm"]=[0,0]
        self.assertEqual(self.code(project_store.mutate,pid,bad,2,owner_id=owner),"FIXTURE_OUTSIDE")
        self.assertEqual(project_store.get(pid,owner_id=owner)["revision"],2)
        self.assertEqual(project_store.undo(pid,2,owner_id=owner)["result"]["levels"][0]["fixture_count"],0)

    def test_analytic_intent_preserved_across_database_revisions(self):
        from tests.test_unified_analytic_scopes import brief
        b=brief("home");b["analytic_requirements"]={"target_area_m2":60,"exact_room_counts":{"bedroom":1}}
        owner="oauth|analytic-requirements-tests"
        saved=unified_design.create_design(b,owner_id=owner,network_hash="f"*64)
        pid=saved["project_id"]
        raw=unified_design.get_design(pid,owner)
        self.assertTrue(raw["evaluation"]["requirements_audit"]["ok"])
        layout=copy.deepcopy(raw["plan"]["site"]["storeys"][0]["room_layout"])
        layout["spaces"][1]["purpose"]="study"
        bad={"kind":"house_set_room_layout","level_id":"ground","room_layout":layout,"confirm_geometry_change":True}
        self.assertEqual(self.code(project_store.mutate,pid,bad,1,owner_id=owner),"ANALYTIC_ROOM_COUNT_MISMATCH")
        self.assertEqual(unified_design.get_design(pid,owner)["project"]["revision"],1)
        valid=copy.deepcopy(bad);valid["room_layout"]["spaces"][1]["purpose"]="BEDROOM"
        changed=project_store.mutate(pid,valid,1,owner_id=owner)
        self.assertTrue(changed["result"]["requirements_audit"]["ok"])
        self.assertTrue(unified_design.get_scene(pid,owner)["requirements_audit"]["ok"])
        undone=project_store.undo(pid,2,owner_id=owner)
        self.assertEqual(undone["revision"],3)
        self.assertEqual(undone["result"]["requirements_audit"]["requirements"],raw["evaluation"]["requirements_audit"]["requirements"])

    def test_connection_mutation_explicit_and_undo_receipt(self):
        project=self.created()
        pid=project["project_id"]
        old=project["plan"]["site"]["vertical_connections"][0]
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_remove_vertical_connection","connection_id":"stair_a",
            "confirm_geometry_change":True},1,
            owner_id="oauth|house-m3-tests"),"REALWORLD_LEVELS_DISCONNECTED")
        updated=copy.deepcopy(old)
        updated["to_landing_cm"]=[400,560]
        moved=project_store.mutate(pid,{
            "kind":"house_set_vertical_connection","connection":updated,
            "confirm_geometry_change":True},1,owner_id="oauth|house-m3-tests",
            idempotency_key="m3-connect-"+secrets.token_hex(12))
        self.assertEqual(moved["op"]["affected_spaces"],["ground","upper"])
        self.assertEqual(moved["revision"],2)
        self.assertEqual(self.code(project_store.mutate,pid,{
            "kind":"house_set_level_elevation","level_id":"upper",
            "elevation_cm":310,"confirm_geometry_change":True},1,
            owner_id="oauth|house-m3-tests"),"VERSION_CONFLICT")


if __name__=="__main__":
    unittest.main()
