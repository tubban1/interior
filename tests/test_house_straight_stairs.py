"""Straight stairs must physically fit the real upper slab and landings.

These are engineering geometry checks only, NOT building-code certification.
"""
from __future__ import annotations
import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"cloud"),str(ROOT/"tests")]
from test_unified_house_scene import house, rectangle
from wholehome.house_scene import build
from wholehome.curved_geometry import CurveError


def straight_site():
    site=house()
    upper=site["storeys"][1]
    upper["voids"]=[{
        "id":"straight_stairwell","kind":"stairs_void",
        "boundary":rectangle(140,550,x=310,y=100)
    }]
    link=site["vertical_connections"][0]
    link["footprint"]=rectangle(140,550,x=310,y=100)
    link["from_landing_cm"]=[380,80]
    link["to_landing_cm"]=[380,675]
    link["stair_geometry"]={
       "kind":"straight_flight","run_start_cm":[380,130],
       "run_end_cm":[380,580],"width_cm":90,"riser_count":18,
    }
    return site


class StraightStairTests(unittest.TestCase):
    def test_real_3d_treads_match_actual_levels_and_fit_hole(self):
        s=straight_site()
        row=build(s)["vertical_connections"][0]
        self.assertEqual(row["geometry_status"],"verified_straight_flight_3d")
        flight=row["stair_geometry"]
        self.assertTrue(flight["vertical_3d_geometry_verified"])
        self.assertFalse(flight["local_building_code_verified"])
        self.assertEqual(flight["start_elevation_cm"],0)
        self.assertEqual(flight["end_elevation_cm"],300)
        self.assertEqual(flight["riser_count"],18)
        self.assertEqual(flight["tread_depth_cm"],25)
        self.assertAlmostEqual(flight["riser_height_cm"],300/18,places=5)
        self.assertEqual(len(flight["mesh"]["triangles"]),18*12)
        self.assertEqual(len(flight["mesh"]["vertices_cm"]),18*8)
        self.assertAlmostEqual(max(v[2] for v in flight["mesh"]["vertices_cm"]),300)
        self.assertFalse(build(s)["full_3d_complete"])

    def test_short_run_cannot_be_turned_into_fake_stair(self):
        s=straight_site()
        s["vertical_connections"][0]["stair_geometry"]["run_end_cm"]=[380,380]
        with self.assertRaises(CurveError) as caught:
            build(s)
        self.assertEqual(caught.exception.code,"STAIR_RISE_RUN_UNSAFE")

    def test_uncovered_stair_width_cannot_claim_upper_opening(self):
        s=straight_site()
        s["storeys"][1]["voids"][0]["boundary"]=rectangle(100,550,x=320,y=100)
        with self.assertRaises(CurveError) as caught:
            build(s)
        self.assertEqual(caught.exception.code,"STAIR_UPPER_SLAB_BLOCKED")

    def test_landing_must_connect_to_start_and_end(self):
        s=straight_site()
        s["vertical_connections"][0]["from_landing_cm"]=[380,720]
        with self.assertRaises(CurveError) as caught:
            build(s)
        self.assertEqual(caught.exception.code,"STAIR_LANDING_DISCONNECTED")

    def test_flight_outside_connector_is_rejected(self):
        s=straight_site()
        s["vertical_connections"][0]["stair_geometry"]["width_cm"]=160
        with self.assertRaises(CurveError) as caught:
            build(s)
        self.assertEqual(caught.exception.code,"STAIR_FLIGHT_OUTSIDE")

    def test_source_must_declare_all_fields_no_defaults_or_fallback(self):
        s=straight_site()
        s["vertical_connections"][0]["stair_geometry"].pop("riser_count")
        with self.assertRaises(CurveError) as caught:
            build(s)
        self.assertEqual(caught.exception.code,"INVALID_STAIR_GEOMETRY")

    def test_source_unchanged_returns_deterministic_tread_mesh(self):
        s=straight_site()
        a=build(s)["vertical_connections"][0]["stair_geometry"]
        b=build(copy.deepcopy(s))["vertical_connections"][0]["stair_geometry"]
        self.assertEqual(a,b)

    def test_invalid_flight_does_not_break_source_geometry(self):
        s=straight_site()
        del s["vertical_connections"][0]["stair_geometry"]
        scene=build(s)
        self.assertEqual(scene["vertical_connections"][0]["geometry_status"],
                         "footprint_and_landings_only")
        self.assertNotIn("stair_geometry",scene["vertical_connections"][0])


if __name__=="__main__":
    unittest.main()
