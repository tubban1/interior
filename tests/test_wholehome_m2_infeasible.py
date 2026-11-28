"""M2 phase 1: infeasible, unsupported and malformed briefs return structured statuses."""
from __future__ import annotations

import json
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

    def test_measured_l_outline_reports_infeasibility_without_approximation(self):
        # This measured L has too little compatible private-wing geometry for
        # four bedrooms. The shape is recognized but must not be changed.
        r = floorplan.generate(brief(outline_cm=[[0, 0], [1800, 0], [1800, 600], [1200, 600],
                                                 [1200, 1100], [0, 1100]]))
        self.assertFalse(r["ok"])
        self.assertEqual(r["status"], "needs_input")
        self.assertEqual(codes(r), ["NO_FEASIBLE_LAYOUT"])
        self.assertEqual(r["room_counts"]["master_bedroom"] + r["room_counts"]["bedroom"], 4)
        self.assertNotIn("variants", r)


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


MEASURED = [[0, 0], [1800, 0], [1800, 1100], [0, 1100]]


def strict_json(res):
    return json.dumps(res, allow_nan=False, sort_keys=True)


class AdversarialInput(unittest.TestCase):
    """ChatGPT #166 review blocker 1: malformed input is a structured, strictly
    JSON-serialisable `invalid`, never an exception or an `ok` with NaN."""

    def check(self, code, **kw):
        r = floorplan.generate(brief(**kw))
        strict_json(r)
        self.assertEqual((r["ok"], r["status"]), (False, "invalid"), kw)
        self.assertIn(code, codes(r), kw)
        return r

    def test_rooms_must_be_a_mapping(self):
        for rooms in ("hello", [1, 2], 7, True, {1: 2}):
            self.check("INVALID_ROOMS", target_area_m2=200, rooms=rooms)

    def test_target_validated_with_and_without_measured_outline(self):
        bad = ["abc", float("nan"), float("inf"), float("-inf"), -100, 0, 19.9, 2000.5, True, [200], {"m2": 200}]
        for outline in (None, MEASURED):
            for t in bad:
                kw = {"target_area_m2": t}
                if outline is not None:
                    kw["outline_cm"] = outline
                self.check("INVALID_TARGET_AREA", **kw)

    def test_malformed_counts_templates_and_id(self):
        self.check("INVALID_ROOM_COUNT", target_area_m2=200,
                   rooms={**{k: v for k, v in ROOMS.items() if k != "halls"}, "halls": True})
        self.check("INVALID_ROOM_COUNT", target_area_m2=200, rooms={**ROOMS, "bathroom": float("nan")})
        for t in (5, "t1_linear", [], [1]):
            self.check("INVALID_TEMPLATES", target_area_m2=200, templates=t)
        r = self.check("INVALID_BRIEF_ID", target_area_m2=200, id=float("nan"))
        self.assertIsNone(r["brief_id"])
        for o in ("x", [[0, 0], [1800, float("nan")], [1800, 1100], [0, 1100]]):
            self.check("INVALID_OUTLINE", outline_cm=o)

    def test_non_dict_brief(self):
        for b in (None, "x", [], 3):
            strict_json(floorplan.generate(b))


class MeasuredNetWithoutTarget(unittest.TestCase):
    """ChatGPT #166 review blocker 2: the measured gross area is never copied in
    as a net target. Area scoring is neutral and every report agrees."""

    def test_no_invented_net_target(self):
        r = floorplan.generate(brief(outline_cm=MEASURED, area_basis="net", variants=2))
        strict_json(r)
        self.assertTrue(r["ok"], r.get("errors"))
        self.assertIsNone(r["target_area_m2"])
        self.assertIsNone(r["target_source"])
        for v in r["variants"]:
            ev = v["score"]["evidence"]["area"]
            self.assertEqual((ev["target_m2"], ev["error_ratio"], ev["scoring"]), (None, None, "neutral_no_target"))
            self.assertEqual(v["score"]["components"]["area"], 1.0)
            self.assertEqual((v["area"]["target_m2"], v["area"]["error_ratio"], v["area"]["gross_error_ratio"]),
                             (None, None, None))
            self.assertAlmostEqual(ev["actual_m2"], v["area"]["net_total_m2"], places=3)
            self.assertLess(v["area"]["net_total_m2"], v["area"]["gross_m2"])

    def test_measured_gross_without_target_is_sourced(self):
        r = floorplan.generate(brief(outline_cm=MEASURED, variants=2))
        self.assertTrue(r["ok"], r.get("errors"))
        self.assertEqual(r["target_source"], "measured_outline_gross")
        for v in r["variants"]:
            ev = v["score"]["evidence"]["area"]
            self.assertEqual(ev["target_m2"], r["target_area_m2"])
            self.assertEqual(v["area"]["target_m2"], ev["target_m2"])
            self.assertEqual(v["area"]["error_ratio"], ev["error_ratio"])
            self.assertGreater(v["score"]["components"]["area"], 0.5)

    def test_explicit_net_target_with_outline_is_kept(self):
        r = floorplan.generate(brief(outline_cm=MEASURED, area_basis="net", target_area_m2=182, variants=2))
        self.assertTrue(r["ok"], r.get("errors"))
        self.assertEqual((r["target_area_m2"], r["target_source"]), (182, "brief"))
        for v in r["variants"]:
            ev = v["score"]["evidence"]["area"]
            self.assertEqual(ev["target_m2"], 182)
            self.assertAlmostEqual(ev["error_ratio"], abs(v["area"]["net_total_m2"] - 182) / 182, places=4)
            self.assertIsNone(v["area"]["gross_error_ratio"])

    def test_measured_outline_bounds_feasibility(self):
        r = floorplan.generate(brief(outline_cm=[[0, 0], [1000, 0], [1000, 600], [0, 600]]))
        self.assertEqual(codes(r), ["AREA_TOO_SMALL"])


if __name__ == "__main__":
    unittest.main()
