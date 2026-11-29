"""Explicit real stairs: counterexamples must reject fake flight geometry."""
from __future__ import annotations
import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
from wholehome.curved_geometry import CurveError
from wholehome.house_scene import build
from tests.test_unified_house_scene import rectangle


def stair_house():
    bottom={"id":"ground","elevation_cm":0,"clear_height_cm":270,
            "envelope":rectangle(1200,900)}
    top={"id":"upper","elevation_cm":300,"clear_height_cm":270,
         "envelope":rectangle(1200,900),
         "voids":[{"id":"stairwell","kind":"stairs_void",
                   "boundary":rectangle(200,500,350,150)}]}
    connector={
        "id":"stairs","kind":"stair","from":"ground","to":"upper",
        "footprint":rectangle(200,560,350,100),
        "from_landing_cm":[450,90],"to_landing_cm":[450,675],
        "stair_run":{"start_cm":[450,110],"end_cm":[450,660],
                     "width_cm":100,"riser_count":18},
    }
    return {"schema":"interior.realworld.site.v1",
            "jurisdiction":{"country":"CH","locality":"Biel"},
            "required_features":["multi_storey","vertical_connector","internal_void"],
            "storeys":[bottom,top],"vertical_connections":[connector]}


class StraightStairTests(unittest.TestCase):
    def failcode(self,site,expected):
        with self.assertRaises(CurveError) as exc:build(site)
        self.assertEqual(exc.exception.code,expected)
        return exc.exception

    def test_real_stair_has_exact_rise_run_and_physical_mesh(self):
        result=build(stair_house())
        self.assertEqual(result["verified_straight_stair_flights"],1)
        self.assertEqual(len(result["levels"]),2)
        c=result["vertical_connections"][0]
        self.assertEqual(c["geometry_status"],"parametric_stair_treads_geometry_verified")
        stairs=c["stair_run"]
        self.assertEqual(stairs["riser_count"],18)
        self.assertAlmostEqual(stairs["riser_height_cm"],300/18,places=4)
        self.assertAlmostEqual(stairs["tread_depth_cm"],550/18,places=4)
        self.assertEqual(len(stairs["mesh"]["vertices_cm"]),18*8)
        self.assertEqual(len(stairs["mesh"]["triangles"]),18*12)
        self.assertEqual(stairs["mesh"]["source_type"],"explicit_verified_stair_run")
        self.assertFalse(stairs["code_compliance_verified"])
        self.assertFalse(stairs["handrails_verified"])
        self.assertFalse(result["full_3d_complete"])
        self.assertFalse(result["release_approved"])
        self.assertTrue(result["levels"][1]["voids"])
        upper_void_wall=result["levels"][1]["mesh"]["void_walls"][0]
        self.assertEqual(upper_void_wall["mesh"]["opening_count"],1)
        self.assertEqual(upper_void_wall["stair_exit_openings"][0]["kind"],"door")
        self.assertEqual(upper_void_wall["stair_exit_openings"][0]["height_cm"],210)
        self.assertEqual(upper_void_wall["stair_exit_openings"][0]["sill_cm"],0)
        self.assertGreater(len(upper_void_wall["mesh"]["triangles"]),15)
        self.assertTrue(any(span["opening_id"]=="stair_exit_stairs" and
                            span["solid_bands_cm"]==[(210,270)]
                            for span in upper_void_wall["mesh"]["spans"]))
        # Architectural upper landing opening is a real triangle hole, NOT
        # hidden collision flags or an entire wall removed.
        self.assertEqual(stairs["upper_exit_opening"]["void_id"],"stairwell")
        self.assertEqual(stairs["upper_exit_opening"]["upper_level_id"],"upper")
        # There is no invented railing, stair-compliance badge or furniture.
        self.assertNotIn("furniture",result)
        zs=[p[2] for p in stairs["mesh"]["vertices_cm"]]
        self.assertAlmostEqual(max(zs),300,places=4)
        self.assertGreater(min(zs),0)

    def test_no_declared_stair_run_never_claims_treads(self):
        s=stair_house()
        del s["vertical_connections"][0]["stair_run"]
        preview=build(s)
        self.assertEqual(preview["verified_straight_stair_flights"],0)
        self.assertIsNone(preview["vertical_connections"][0]["stair_run"])
        self.assertEqual(preview["vertical_connections"][0]["geometry_status"],
                         "footprint_and_landings_only")

    def test_reject_riser_count_giving_unwalkable_pitch(self):
        s=stair_house()
        s["vertical_connections"][0]["stair_run"]["riser_count"]=8
        self.failcode(s,"STAIR_RISE_GOING_INVALID")

    def test_reject_declared_width_outside_envelope(self):
        s=stair_house()
        s["vertical_connections"][0]["stair_run"]["width_cm"]=250
        self.failcode(s,"INVALID_STAIR_RUN")

    def test_reject_float_infinity_or_nan_without_saving(self):
        for bad,code in ((float("nan"),"HOUSE_SOURCE_INVALID"),
                         (float("inf"),"HOUSE_SOURCE_INVALID"),
                         ("too wide","INVALID_STAIR_RUN"),
                         (True,"INVALID_STAIR_RUN")):
            s=stair_house()
            s["vertical_connections"][0]["stair_run"]["width_cm"]=bad
            self.failcode(s,code)

    def test_treads_cannot_protrude_past_connector_footprint(self):
        s=stair_house()
        s["vertical_connections"][0]["stair_run"]["end_cm"]=[450,730]
        self.failcode(s,"STAIR_LANDING_DISCONNECTED")

    def test_reject_intact_slab_even_with_valid_stair_label(self):
        s=stair_house()
        s["storeys"][1].pop("voids")
        self.failcode(s,"REALWORLD_UPPER_SLAB_NOT_OPEN")

    def test_reject_upper_slab_headroom_with_just_half_void(self):
        s=stair_house()
        # Still >50% projected overlap, so the site contract accepts the
        # *connection*, but the actual straight flight cannot pass slab.
        s["storeys"][1]["voids"][0]["boundary"]=rectangle(200,370,350,150)
        self.failcode(s,"STAIR_HEADROOM_BLOCKED")

    def test_reject_stair_on_a_lift_label(self):
        s=stair_house()
        s["vertical_connections"][0]["kind"]="lift"
        self.failcode(s,"STAIR_RUN_WRONG_CONNECTOR")

    def test_unimplemented_roof_and_rooms_never_silently_disappear(self):
        s=stair_house()
        s["roof"]={"required":True,"kind":"hipped"}
        self.failcode(s,"HOUSE_UNVERIFIED_FIELDS")
        s=stair_house()
        s["storeys"][0]["rooms"]=[{"id":"living"}]
        self.failcode(s,"HOUSE_UNVERIFIED_FIELDS")
        s=stair_house()
        s["storeys"][0]["envelope"]["segments"][0]["unverified_geometry"]=True
        self.failcode(s,"HOUSE_UNVERIFIED_FIELDS")

    def test_reject_added_unrecognized_flight_fields(self):
        s=stair_house()
        s["vertical_connections"][0]["stair_run"]["imaginary_escalator"]=True
        self.failcode(s,"INVALID_STAIR_RUN")


if __name__=="__main__":
    unittest.main()
