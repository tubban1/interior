"""M2 phase 1: infeasible, unsupported and malformed briefs return structured statuses."""
from __future__ import annotations

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import floorplan  # noqa: E402

ROOMS = {"bedrooms": 4, "halls": 2, "bathroom": 2, "kitchen": 1, "entry": 1}


def brief(**kw):
    return {"schema": floorplan.BRIEF_SCHEMA, "id": "case", "rooms": dict(ROOMS), **kw}


def codes(res):
    return [e["code"] for e in res.get("errors", [])]


class NeedsInput(unittest.TestCase):
    def test_too_little_area(self):
        r = floorplan.generate(brief(target_area_m2=60))
        self.assertEqual((r["ok"], r["status"]), (False, "needs_input"))
        self.assertEqual(codes(r), ["AREA_TOO_SMALL"])
        self.assertGreater(r["errors"][0]["minimum_gross_m2"], 60)
        self.assertEqual(r["room_counts"]["bedroom"], 3)  # nothing silently dropped
        self.assertNotIn("variants", r)

    def test_bedrooms_cannot_fit_minimum_widths(self):
        # 216 m2 is plenty of area, but a 9 m wide measured outline cannot line up
        # 2.7 m bedrooms in any template's bands.
        r = floorplan.generate(brief(outline_cm=[[0, 0], [900, 0], [900, 2400], [0, 2400]]))
        self.assertEqual(r["status"], "needs_input")
        self.assertEqual(codes(r), ["NO_FEASIBLE_LAYOUT"])
        self.assertIn("MIN_WIDTH_UNSATISFIABLE", r["errors"][0]["reason_codes"])
        width_rows = [x for c in r["rejected_candidates"] for x in c["reasons"]
                      if x["code"] == "MIN_WIDTH_UNSATISFIABLE"]
        self.assertTrue(width_rows)
        self.assertTrue(all(x["required_cm"] > x["available_cm"] for x in width_rows))
        self.assertTrue(any("bedroom_1" in x["rooms"] for x in width_rows))
        self.assertEqual(r["room_counts"]["master_bedroom"] + r["room_counts"]["bedroom"], 4)

    def test_too_many_bedrooms_for_area(self):
        r = floorplan.generate(brief(target_area_m2=90, rooms={**ROOMS, "bedrooms": 8}))
        self.assertEqual(r["status"], "needs_input")
        self.assertEqual(r["room_counts"]["bedroom"], 7)

    def test_entry_required(self):
        r = floorplan.generate(brief(target_area_m2=150, rooms={"bedrooms": 3, "halls": 2, "bathroom": 1}))
        self.assertEqual(r["status"], "needs_input")
        self.assertIn("ENTRY_REQUIRED", codes(r))


class Unsupported(unittest.TestCase):
    def test_non_rectilinear_outline(self):
        r = floorplan.generate(brief(outline_cm=[[0, 0], [1500, 0], [1600, 1000], [0, 1000]]))
        self.assertEqual((r["ok"], r["status"]), (False, "unsupported"))
        self.assertEqual(codes(r), ["NON_RECTILINEAR_UNSUPPORTED"])

    def test_measured_l_outline_is_phase_two(self):
        r = floorplan.generate(brief(outline_cm=[[0, 0], [1800, 0], [1800, 600], [1200, 600],
                                                 [1200, 1100], [0, 1100]]))
        self.assertEqual(r["status"], "unsupported")
        self.assertEqual(codes(r), ["MEASURED_OUTLINE_NOT_RECTANGLE"])


class Invalid(unittest.TestCase):
    def test_malformed_briefs(self):
        self.assertEqual(floorplan.generate({"schema": "x"})["status"], "invalid")
        self.assertIn("UNKNOWN_ROOM_TYPE", codes(floorplan.generate(brief(target_area_m2=200,
                                                                          rooms={**ROOMS, "garage": 1}))))
        self.assertIn("INVALID_TARGET_AREA", codes(floorplan.generate(brief())))
        self.assertIn("INVALID_VARIANT_COUNT", codes(floorplan.generate(brief(target_area_m2=200, variants=5))))
        self.assertIn("INVALID_BRIEF_ID", codes(floorplan.generate(brief(target_area_m2=200, id="Bad Id"))))
        self.assertIn("AMBIGUOUS_ROOM_COUNT", codes(floorplan.generate(
            brief(target_area_m2=200, rooms={**ROOMS, "bedroom": 2}))))


if __name__ == "__main__":
    unittest.main()
