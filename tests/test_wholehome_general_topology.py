"""Global-shaped, room-count-driven topology regression.

Fast geometric discovery runs in ordinary CI. Expensive real GLB/furniture,
G1–G8 and circulation regression is opt-in on the Windows/Blender release gate:
  INTERIOR_RUN_FULL_PLANNER_TESTS=1 python -m unittest \
       tests.test_wholehome_general_topology -v
These are synthetic test cases, NOT a claim about worldwide floorplan coverage.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cloud"))
from wholehome import floorplan as f, topology_search as ts, typology as ty, validator, circulation


def brief(area, *, dining=False, bedrooms=1, baths=1):
    return {
        "schema": f.BRIEF_SCHEMA, "id": "generaltest",
        "target_area_m2": area, "variants": 3,
        "rooms": {
            "entry": 1, "living": 1, "kitchen": 1,
            "master_bedroom": 1, "bedroom": bedrooms - 1,
            "bathroom": baths, "dining": int(dining),
        },
    }


class GeneralTopologyGeometry(unittest.TestCase):
    def test_dynamic_corridor_topologies_not_baked_to_one_area(self):
        for area, bedrooms, dining, baths, aspect in (
            (90, 2, False, 1, .8),
            (120, 3, True, 2, .62),
        ):
            with self.subTest(area=area):
                normalized, err = f.parse_brief(
                    brief(area, bedrooms=bedrooms, dining=dining, baths=baths))
                self.assertIsNone(err)
                tpl = next(t for t in ts.compact_templates(normalized["counts"])
                           if t["id"].startswith("s7_"))
                assigned, missing = ty.assign_groups(tpl, ty.room_list(normalized["counts"]))
                self.assertFalse(missing)
                self.assertTrue(assigned["public"])
                self.assertTrue(assigned["private"])
                c = f._candidate(normalized, tpl, aspect, False, None)
                self.assertTrue(c["ok"], c.get("reasons"))
                self.assertIn("corridor", c["types"])
                self.assertEqual(c["types"]["entry"], "entry")
                self.assertGreater(len(c["doors"]), 0)
                self.assertTrue(any(d["via"] == "corridor" or d["room"] == "corridor"
                                    for d in c["doors"]))
                self.assertEqual(
                    sum(1 for room in c["types"].values() if room in
                        ("master_bedroom", "bedroom")), bedrooms)

    def test_stratified_smoke_probe_reaches_bilateral_family(self):
        from tools.wholehome_coverage_matrix import geometry_probe
        checked = geometry_probe(brief(100, bedrooms=3))
        self.assertTrue(checked["ok"], checked)
        self.assertGreaterEqual(checked["geometry_valid"], 1)
        self.assertLessEqual(checked["candidates_checked"], 128)

    def test_invalid_furniture_never_passes_skipped_circulation(self):
        # s7 at 90m²/1.0 is geometrically valid, but its V1 bedroom
        # furnishings are not; do not waste expensive G8 on an invalid plan.
        normalized, err = f.parse_brief(brief(90, bedrooms=2))
        self.assertIsNone(err)
        template = next(t for t in ts.compact_templates(normalized["counts"])
                        if t["id"].startswith("s7_"))
        candidate = f._candidate(normalized, template, 1.0, False, None)
        self.assertTrue(candidate["ok"])
        plan, _ = f._furnish_plan(candidate["plan"], candidate["types"])
        with patch.object(circulation, "gate_circulation",
                          side_effect=AssertionError("G8 should not run")):
            result = validator.evaluate(plan, fast_fail_circulation=True)
        self.assertFalse(result["ok"])
        self.assertIn("G7_furniture", result["failed_gates"])
        self.assertIn("G8_circulation", result["failed_gates"])
        g8 = next(x for x in result["gates"] if x["id"] == "G8_circulation")
        self.assertTrue(g8["detail"]["not_evaluated"])
        self.assertIn("G7_furniture", g8["detail"]["prerequisite_failures"])

    def test_dynamic_bilateral_distribution_for_three_bedrooms(self):
        normalized, err = f.parse_brief(brief(100, bedrooms=3))
        self.assertIsNone(err)
        tpl = next(t for t in ts.compact_templates(normalized["counts"])
                   if t["id"].startswith("s11_"))
        assigned, missing = ty.assign_groups(tpl, ty.room_list(normalized["counts"]))
        self.assertFalse(missing)
        self.assertEqual(sum(r["type"] == "bedroom" for r in assigned["public"]), 1)
        self.assertEqual(sum(r["type"] == "bedroom" for r in assigned["private"]), 1)
        c = f._candidate(normalized, tpl, .85, False, None)
        self.assertTrue(c["ok"], c.get("reasons"))


@unittest.skipUnless(os.getenv("INTERIOR_RUN_FULL_PLANNER_TESTS") == "1",
                     "Explicit release/benchmark-only full furniture G1–G8 gate")
class GeneralTopologyFullAcceptance(unittest.TestCase):
    def test_sixty_square_metres_still_works(self):
        result = f.generate(brief(60))
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertGreaterEqual(len(result["variants"]), 2)
        for item in result["variants"]:
            self.assertTrue(all(item["gates"].values()))

    def test_ninety_square_metres_two_bedrooms(self):
        result = f.generate(brief(90, bedrooms=2))
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertGreaterEqual(len(result["variants"]), 2)
        self.assertTrue(all(all(v["gates"].values()) for v in result["variants"]))

    def test_one_hundred_square_metres_three_bedrooms(self):
        result = f.generate(brief(100, bedrooms=3))
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertGreaterEqual(len(result["variants"]), 2)
        self.assertTrue(all(all(v["gates"].values()) for v in result["variants"]))

    def test_one_hundred_twenty_square_metres_three_bedrooms_two_baths(self):
        result = f.generate(brief(120, bedrooms=3, dining=True, baths=2))
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertGreaterEqual(len(result["variants"]), 2)
        self.assertTrue(all(all(v["gates"].values()) for v in result["variants"]))


if __name__ == "__main__":
    unittest.main()
