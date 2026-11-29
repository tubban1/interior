"""Physical straight-stair geometry; real slab openings and explicit source.

The default House without a profile remains geometry-only; it must not
invent steps or advertise a walkable staircase.
"""
from __future__ import annotations

import copy
from pathlib import Path
import math
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from wholehome.house_scene import build
from wholehome.realworld_profile import audit
from wholehome.curved_geometry import CurveError
from wholehome.house_stairs import SCHEMA, validate_stair
from tests.test_unified_house_scene import house, rectangle


def stair_site():
    site=house()
    upper=site["storeys"][1]
    upper["voids"]=[{"id":"physical_stairwell","kind":"stairs_void",
                     "boundary":rectangle(220,550,290,110)}]
    stair=site["vertical_connections"][0]
    stair["footprint"]=rectangle(180,500,310,130)
    stair["from_landing_cm"]=[400,120]
    stair["to_landing_cm"]=[400,665]
    stair["stair_profile"]={
        "schema":SCHEMA,"coordinate_basis":"user_measured",
        "run_start_cm":[400,155],"run_end_cm":[400,603],
        "width_cm":100,"steps":16,
        "top_platform_width_cm":100,"top_platform_thickness_cm":12,
    }
    return site


class StairPhysicalGeometry(unittest.TestCase):
    def test_exact_16_treads_real_mesh_inside_stairwell(self):
        data=build(stair_site())
        stair=data["vertical_connections"][0]["stair"]
        self.assertEqual(stair["status"],"real_straight_treads_validated")
        self.assertEqual(data["vertical_connections"][0]["geometry_status"],
                         "real_straight_treads_validated")
        self.assertEqual(stair["steps"],16)
        self.assertAlmostEqual(stair["rise_cm"],18.75)
        self.assertAlmostEqual(stair["going_cm"],28)
        self.assertEqual(len(stair["mesh"]["triangles"]),204)
        self.assertEqual(len(stair["mesh"]["vertices_cm"]),136)
        self.assertAlmostEqual(stair["top_platform_polygon_cm"][2][1],665)
        self.assertAlmostEqual(stair["treads"][0]["height_cm"],18.75)
        self.assertAlmostEqual(stair["treads"][-1]["height_cm"],300)
        self.assertEqual(stair["lower_elevation_cm"],0)
        self.assertEqual(stair["upper_elevation_cm"],300)
        self.assertFalse(data["full_3d_complete"])
        self.assertFalse(data["release_approved"])
        self.assertIn("headroom",stair["not_verified"])

    def test_no_profile_does_not_invent_stairs(self):
        site=stair_site()
        del site["vertical_connections"][0]["stair_profile"]
        result=build(site)
        stair=result["vertical_connections"][0]
        self.assertEqual(stair["geometry_status"],"footprint_and_landings_only")
        self.assertIsNone(stair["stair"])
        self.assertFalse(result["full_3d_complete"])

    def code(self, mutate):
        site=stair_site()
        mutate(site)
        with self.assertRaises(CurveError) as err:
            build(site)
        return err.exception.code

    def test_reject_stair_treads_outside_declared_connector(self):
        def outside(s):
            link=s["vertical_connections"][0]
            link["stair_profile"]["run_start_cm"]=[550,155]
            link["stair_profile"]["run_end_cm"]=[550,603]
            link["from_landing_cm"]=[550,120]
            link["to_landing_cm"]=[550,665]
        self.assertEqual(self.code(outside),"HOUSE_STAIR_OUTSIDE_CONNECTOR")

    def test_reject_stair_treads_under_intact_slab_half_opening(self):
        # Shrink stairwell to 70% of actual run. The existing 50% overall
        # audit still accepts its connection; the new full-profile guard must reject.
        def shrink(s):
            s["storeys"][1]["voids"][0]["boundary"]=rectangle(220,390,290,110)
            s["vertical_connections"][0]["to_landing_cm"]=[400,665]
        self.assertIn(self.code(shrink),
                      {"HOUSE_STAIR_UPPER_SLAB_BLOCKED","REALWORLD_LANDING_BLOCKED"})

    def test_reject_impossible_riser_and_going(self):
        self.assertEqual(self.code(lambda s: s["vertical_connections"][0]["stair_profile"]
                                  .update(steps=10)),"HOUSE_STAIR_GEOMETRY_UNSAFE")
        self.assertEqual(self.code(lambda s: s["vertical_connections"][0]["stair_profile"]
                                  .update(run_end_cm=[400,350])),"HOUSE_STAIR_GEOMETRY_UNSAFE")

    def test_reject_missing_landing(self):
        self.assertEqual(self.code(lambda s: s["vertical_connections"][0]
                                  .update(from_landing_cm=[250,120])),
                         "HOUSE_STAIR_LANDING_DISCONNECTED")

    def test_reject_nan_bool_and_invalid_source(self):
        for field,value in [("steps",True),("width_cm",float("nan")),
                            ("run_start_cm",[True,155])]:
            with self.subTest(field=field):
                code=self.code(lambda s: s["vertical_connections"][0]["stair_profile"]
                               .update({field:value}))
                self.assertIn(code,{"INVALID_HOUSE_STAIR_STEPS",
                                    "INVALID_HOUSE_STAIR_NUMBER"})
        self.assertEqual(self.code(lambda s: s["vertical_connections"][0]["stair_profile"]
                                  .update(coordinate_basis="guessed")),
                         "INVALID_COORDINATE_BASIS")

    def test_plain_validator_rejects_bad_treads_before_project_storage(self):
        source=stair_site()
        self.assertTrue(audit(source,include_meshes=False)["ok"])
        source["vertical_connections"][0]["stair_profile"]["steps"]=5
        with self.assertRaises(CurveError) as err:
            audit(source,include_meshes=False)
        self.assertEqual(err.exception.code,"INVALID_HOUSE_STAIR_STEPS")

    def test_stairs_do_not_certify_local_codes(self):
        result=build(stair_site())
        self.assertEqual(result["status"],"geometry_validated_only")
        self.assertFalse(result["saved"])
        self.assertIn("fire_egress",result["vertical_connections"][0]["stair"]["not_verified"])

    def test_footprint_versus_profile_are_independent_evidence(self):
        # These are two distinct checks: a connector is geometrically linked
        # even without a resolved walkable stair tread. Passing the first is
        # never proof that the second exists.
        s=stair_site()
        without=copy.deepcopy(s)
        del without["vertical_connections"][0]["stair_profile"]
        self.assertEqual(build(without)["vertical_connections"][0]["geometry_status"],
                         "footprint_and_landings_only")
        self.assertEqual(build(s)["vertical_connections"][0]["geometry_status"],
                         "real_straight_treads_validated")


if __name__=="__main__":unittest.main()
