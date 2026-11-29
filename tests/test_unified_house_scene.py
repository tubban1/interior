"""Independent House geometry/editor boundary tests: never fake a finished house."""
from __future__ import annotations
import copy
import json
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from wholehome.curved_geometry import SCHEMA as CURVE, CurveError
from wholehome.realworld_profile import SCHEMA as SITE, audit
from wholehome.house_scene import SCHEMA as HOUSE, build
from unified_design import UnifiedDesignBrief, plan_design, create_design
from wholehome.house_project import pack, evaluate, apply as apply_house


def rectangle(w=1000,h=800,x=0,y=0,basis="user_measured"):
    points=[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]
    return {"schema":CURVE,"coordinate_basis":basis,"segments":[
        {"kind":"line","start_cm":points[i],"end_cm":points[(i+1)%4]}
        for i in range(4)]}


def ellipse(rx=1200,ry=500,basis="user_measured"):
    return {"schema":CURVE,"coordinate_basis":basis,"segments":[{
        "kind":"ellipse_arc","center_cm":[0,0],
        "radius_x_cm":rx,"radius_y_cm":ry,
        "rotation_deg":0,"start_deg":0,"sweep_deg":360,
    }]}


def house(*,with_hole=True,with_pillar=False):
    upper={"id":"upper","elevation_cm":300,"clear_height_cm":270,
           "envelope":rectangle()}
    if with_hole:
        upper["voids"]=[{"id":"real_stairwell","kind":"stairs_void",
                          "boundary":rectangle(240,340,280,180)}]
    lower={"id":"ground","elevation_cm":0,"clear_height_cm":270,
           "envelope":rectangle()}
    if with_pillar:
        lower["fixed_obstacles"]=[{"id":"column","kind":"column",
                                     "boundary":rectangle(45,45,100,600)}]
    return {"schema":SITE,"jurisdiction":{"country":"CH","locality":"Bern"},
       "required_features":["multi_storey","vertical_connector"],
       "storeys":[lower,upper],
       "vertical_connections":[{
          "id":"stair_a","kind":"stair","from":"ground","to":"upper",
          "footprint":rectangle(200,300,300,200),
          "from_landing_cm":[400,180],"to_landing_cm":[400,550],
       }]}


class HouseSceneTests(unittest.TestCase):
    def test_true_two_storey_3d_floor_and_upper_stairwell_void(self):
        s=house(with_pillar=True)
        result=build(s)
        self.assertEqual(result["schema"],HOUSE)
        self.assertEqual(result["scope"],"house")
        self.assertTrue(result["ok"])
        self.assertFalse(result["saved"])
        self.assertFalse(result["full_3d_complete"])
        self.assertFalse(result["release_approved"])
        self.assertEqual(result["status"],"geometry_validated_only")
        self.assertEqual([s["id"] for s in result["levels"]],["ground","upper"])
        self.assertEqual(result["levels"][0]["elevation_cm"],0)
        self.assertEqual(result["levels"][1]["elevation_cm"],300)
        self.assertAlmostEqual(result["totals"]["floor_area_m2"],151.84,places=2)
        self.assertEqual(result["levels"][0]["fixed_obstacles"][0]["id"],"column")
        self.assertEqual(result["levels"][1]["voids"][0]["kind"],"stairs_void")
        self.assertAlmostEqual(result["levels"][1]["mesh"]["floor"]["mesh_area_m2"],71.84,places=2)
        self.assertTrue(result["levels"][1]["mesh"]["outer_walls"]["triangles"])
        self.assertEqual(result["vertical_connections"][0]["kind"],"stair")
        self.assertEqual(result["vertical_connections"][0]["geometry_status"],
                         "footprint_and_landings_only")
        self.assertNotIn("furniture",result)
        self.assertNotIn("project_key",result)
        self.assertNotIn("viewer_url",result)
        json.dumps(result,allow_nan=False)

    def test_stair_cannot_walk_through_intact_upper_slab(self):
        with self.assertRaises(CurveError) as exc:
            build(house(with_hole=False))
        self.assertEqual(exc.exception.code,"REALWORLD_UPPER_SLAB_NOT_OPEN")

    def test_180_square_metre_ellipse_retains_true_analytic_shape(self):
        site={"schema":SITE,"jurisdiction":{"country":"CH"},
             "required_features":["curved"],"storeys":[{
                 "id":"ellipse_level","elevation_cm":0,"clear_height_cm":290,
                 "envelope":ellipse(rx=1000,ry=1800000/(math.pi*1000))
             }],"vertical_connections":[]}
        result=build(site,required_outline_kind="elliptical")
        level=result["levels"][0]
        self.assertEqual(level["shape"]["family"],"ellipse")
        self.assertGreater(len(level["outline_cm"]),20)
        self.assertEqual(len(level["exterior_walls"]),1)
        edge=level["exterior_walls"][0]
        self.assertEqual(edge["curve"]["kind"],"ellipse_arc")
        self.assertNotEqual(edge["length_cm"],0)
        self.assertAlmostEqual(result["totals"]["floor_area_m2"],180,places=3)
        self.assertLess(level["mesh"]["floor"]["area_error_ratio"],0.005)
        self.assertFalse(result["full_3d_complete"])

    def test_mandatory_ellipse_rejects_rectangular_house(self):
        with self.assertRaises(CurveError) as exc:
            build(house(),required_outline_kind="elliptical")
        self.assertEqual(exc.exception.code,"HOUSE_MANDATORY_SHAPE_MISMATCH")

    def test_bad_bounding_and_missing_3d_mesh_cannot_be_claimed(self):
        with self.assertRaises(CurveError):
            build({"schema":SITE,"storeys":[],"jurisdiction":{"country":None},
                   "vertical_connections":[],"required_features":[]})
        with self.assertRaises(CurveError) as exc:
            build(house(),required_outline_kind="unrecognized_shape")
        self.assertEqual(exc.exception.code,"UNSUPPORTED_REQUIRED_OUTLINE")

    def test_unified_house_geometry_is_revision_store_compatible(self):
        brief={"schema":"interior.design.brief.v1","scope":"house","house":house()}
        parsed=UnifiedDesignBrief.model_validate(brief)
        self.assertEqual(parsed.scope,"house")
        result=plan_design(parsed)
        self.assertEqual(result["schema"],HOUSE)
        self.assertEqual(result["levels"][1]["id"],"upper")
        project=pack(house(),None)
        evaluation=evaluate(project)
        self.assertEqual(evaluation["schema"],HOUSE)
        self.assertEqual(len(evaluation["source_digests"]),4)
        self.assertRegex(evaluation["fingerprint"],r"^[a-f0-9]{64}$")
        self.assertFalse(evaluation["full_3d_complete"])

    def test_house_edit_guard_and_changed_scope_digests(self):
        raw=house()
        source=pack(raw,None)
        level=copy.deepcopy(raw["storeys"][0])
        level["clear_height_cm"]=260
        update,affected,_=apply_house(source,{"kind":"set_house_level",
                                           "level_id":"ground","level":level})
        self.assertEqual(affected,{"ground"})
        before=evaluate(source)["source_digests"]
        after=evaluate(update)["source_digests"]
        self.assertNotEqual(before["ground"],after["ground"])
        self.assertEqual(before["upper"],after["upper"])
        self.assertEqual(before["connector:stair_a"],after["connector:stair_a"])
        broken=copy.deepcopy(raw["storeys"][1]);broken["voids"]=[]
        with self.assertRaises(CurveError) as failure:
            apply_house(source,{"kind":"set_house_level","level_id":"upper","level":broken})
        self.assertEqual(failure.exception.code,"REALWORLD_UPPER_SLAB_NOT_OPEN")
        measured=copy.deepcopy(raw["storeys"][0]);measured["envelope"]=rectangle(w=1030)
        with self.assertRaises(CurveError) as failure:
            apply_house(source,{"kind":"set_house_level","level_id":"ground","level":measured})
        self.assertEqual(failure.exception.code,"HOUSE_MEASURED_OUTLINE_CONFIRMATION_REQUIRED")
        allowed,_,_=apply_house(source,{"kind":"set_house_level","level_id":"ground",
               "level":measured,"confirm_measured_outline_change":True})
        self.assertNotEqual(source["site"],allowed["site"])

    def test_mcp_plan_design_opens_the_same_native_house_card(self):
        import asyncio
        from pydantic import AnyUrl
        from unified_mcp import create_server, EDITOR_URI
        service=create_server("https://interior.world2.co")
        async def check():
            tools={tool.name:tool for tool in await service.list_tools()}
            self.assertIn("plan_design",tools)
            self.assertEqual(tools["plan_design"].meta["ui"]["resourceUri"],EDITOR_URI)
            resource=(await service.read_resource(AnyUrl(EDITOR_URI)))[0].content
            self.assertIn("InteriorHouseView=Object.freeze",resource)
            self.assertIn("InteriorUiCore = Object.freeze",resource)
            self.assertIn('id="houseStage"',resource)
            self.assertNotIn("INTERIOR_SHARED_HOUSE_VIEW",resource)
        asyncio.run(check())

    def test_wrong_scope_fields_cannot_downgrade_house_to_home(self):
        with self.assertRaises(ValueError):
            UnifiedDesignBrief.model_validate({
                "schema":"interior.design.brief.v1","scope":"house",
                "house":house(),"room":{"room_function":"study",
                  "clear_width_cm":300,"clear_depth_cm":300,"allow_empty_room":True}})
        with self.assertRaises(CurveError) as exc:
            plan_design({"schema":"interior.design.brief.v1","scope":"house",
                         "required_outline_kind":"elliptical","house":house()})
        self.assertEqual(exc.exception.code,"HOUSE_MANDATORY_SHAPE_MISMATCH")

    def test_mixed_provenance_is_not_measured(self):
        raw=house()
        raw["storeys"][1]["voids"][0]["boundary"]["coordinate_basis"]="concept"
        result=build(raw)
        self.assertEqual(result["plan_basis"],"mixed_declared_sources")
        self.assertFalse(result["release_approved"])

    def test_do_not_claim_measured_geometry_when_agent_invents_points(self):
        raw=house()
        for level in raw["storeys"]:
            level["envelope"]["coordinate_basis"]="concept"
        raw["storeys"][1]["voids"][0]["boundary"]["coordinate_basis"]="concept"
        raw["vertical_connections"][0]["footprint"]["coordinate_basis"]="concept"
        result=build(raw)
        self.assertEqual(result["plan_basis"],"agent_concept")
        self.assertFalse(result["release_approved"])


if __name__=="__main__":unittest.main()
