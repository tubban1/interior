"""M2 phase 1 scenario: ~200 m2, 4 bedrooms, 2 halls, 2 bathrooms -> ranked, fully gated variants."""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import floorplan, svg, typology, validator  # noqa: E402

BRIEF = ROOT / "cloud" / "wholehome" / "examples" / "brief_200_4b2l2b.v0.json"
OUT = ROOT / "docs" / "wholehome" / "m2"
ALL_GATES = {"G1_shared_wall", "G2_wall_thickness", "G3_room_geometry", "G4_area", "G5_door_both_sides",
             "G6_passage", "G7_furniture", "G8_circulation"}


class Scenario(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.brief = json.loads(BRIEF.read_text(encoding="utf-8"))
        cls.res = floorplan.generate(cls.brief)

    def test_two_or_three_ranked_variants(self):
        r = self.res
        self.assertTrue(r["ok"], r.get("errors"))
        self.assertEqual(r["status"], "ok")
        self.assertTrue(2 <= len(r["variants"]) <= 3)
        scores = [v["score"]["total"] for v in r["variants"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual([v["rank"] for v in r["variants"]], list(range(1, len(scores) + 1)))
        self.assertEqual(len({v["template"] for v in r["variants"]}), len(r["variants"]), "distinct templates")
        self.assertEqual(r["plan_basis"], "concept")
        self.assertTrue(all(v["plan"]["plan_basis"] == "concept" for v in r["variants"]))

    def test_every_gate_passes(self):
        for v in self.res["variants"]:
            self.assertEqual(set(v["gates"]), ALL_GATES)
            self.assertTrue(all(v["gates"].values()), (v["variant_id"], v["gates"]))
            ev = v["evaluation"]
            self.assertTrue(ev["ok"])
            g4 = next(x for x in ev["gates"] if x["id"] == "G4_area")["detail"]
            self.assertLess(g4["closure_error_ratio"], 0.005)

    def test_gross_area_error_reported(self):
        for v in self.res["variants"]:
            a = v["area"]
            self.assertEqual(a["basis"], "gross")
            self.assertEqual(a["target_m2"], 200)
            self.assertAlmostEqual(a["gross_error_ratio"], abs(a["gross_m2"] - 200) / 200, places=6)
            self.assertLess(a["gross_error_ratio"], 0.01)
            self.assertAlmostEqual(a["gross_m2"], a["net_total_m2"] + a["wall_m2"], delta=200 * 0.005)

    def test_room_counts_exact(self):
        for v in self.res["variants"]:
            rc = v["room_counts"]
            self.assertEqual(rc.get("master_bedroom", 0) + rc.get("bedroom", 0), 4)
            self.assertEqual(rc["bathroom"], 2)
            self.assertEqual((rc["living"], rc["dining"]), (1, 1))
            self.assertEqual((rc["kitchen"], rc["entry"]), (1, 1))
            spaces = v["plan"]["spaces"]
            self.assertEqual(len(spaces), sum(rc.values()))

    def test_score_breakdown(self):
        for v in self.res["variants"]:
            s = v["score"]
            self.assertEqual(set(s["components"]), {"area", "daylight", "separation", "corridor"})
            self.assertAlmostEqual(sum(s["weights"].values()), 1.0)
            self.assertAlmostEqual(s["total"], 100 * sum(s["weights"][k] * s["components"][k]
                                                          for k in s["weights"]), places=3)
            ev = s["evidence"]
            self.assertIn("weighted_living_bedroom_facade_cm", ev["daylight"])
            self.assertIn("quiet_active_wall_cm", ev["separation"])
            self.assertGreater(ev["corridor"]["ratio"], 0)

    def test_doors_follow_access_rules(self):
        for v in self.res["variants"]:
            types = {s["id"]: s["room_type"] for s in v["plan"]["spaces"]}
            ent = next(o for o in v["plan"]["openings"] if o["id"] == v["plan"]["entrance_opening"])
            wall = next(w for w in v["evaluation"]["graph"]["walls"] if w["id"] == ent["wall"])
            self.assertEqual(wall["kind"], "exterior")
            self.assertEqual(types[wall["spaces"][0]], "entry")
            for d in v["doors"]:
                o = next(x for x in v["plan"]["openings"] if x["id"] == d["door"])
                self.assertTrue(80 <= o["width_cm"] <= 90)
                if types[d["room"]] in typology.PRIVATE_TYPES:
                    self.assertIn(types[d["via"]], ("corridor", "living"), d)
                if types[d["room"]] == "bathroom":
                    self.assertIn(types[d["via"]], ("corridor", "master_bedroom", "bedroom"), d)
            g6 = next(x for x in v["evaluation"]["gates"] if x["id"] == "G6_passage")["detail"]
            self.assertEqual(g6["unreachable"], [])
            self.assertEqual(sorted(g6["reached"]), sorted(types))

    def test_corner_doors_use_m1b_from_corner(self):
        checked = 0
        for v in self.res["variants"]:
            fc = [o for o in v["plan"]["openings"] if "from_corner" in o]
            self.assertTrue(fc)
            g2 = next(x for x in v["evaluation"]["gates"] if x["id"] == "G2_wall_thickness")["detail"]
            for row in g2["from_corner_checked"]:
                self.assertAlmostEqual(row["v1_clear_cm"], floorplan.CORNER_CLEAR_CM, places=3)
                checked += 1
        self.assertGreater(checked, 0)

    def test_furnish_only_v1_recipe_rooms(self):
        for v in self.res["variants"]:
            for row in v["furnish_policy"]:
                if row["type"] in ("living", "dining", "master_bedroom", "bedroom", "study"):
                    self.assertEqual((row["policy"], row["status"]), ("furnish_v1", "ok"), row)
                    self.assertGreater(row["items"], 0)
                elif row["type"] in ("kitchen", "bathroom", "entry"):  # phase 2: V2 fixture recipes
                    self.assertEqual((row["policy"], row["status"]), ("furnish_v2_fixtures", "ok"), row)
                    self.assertGreater(row["items"], 0)
                else:
                    self.assertEqual((row["policy"], row["status"], row["items"]), ("no_v1_recipe", "no_v1_recipe", 0))
            g7 = next(x for x in v["evaluation"]["gates"] if x["id"] == "G7_furniture")["detail"]
            for row in g7["rooms"]:
                if row["status"] != "not_requested":
                    self.assertTrue(all(a for a in row["assets"]))
                    self.assertEqual(row["unpublished"], [])

    def test_committed_outputs_match_a_fresh_run(self):
        summ = json.loads((OUT / f"{self.res['brief_id']}.summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summ["fingerprint"], self.res["fingerprint"])
        self.assertTrue(summ["determinism"]["identical"])
        for v in self.res["variants"]:
            plan = json.loads((OUT / f"{v['variant_id']}.plan.json").read_text(encoding="utf-8"))
            self.assertEqual(plan, v["plan"])
            stored = json.loads((OUT / f"{v['variant_id']}.result.json").read_text(encoding="utf-8"))
            self.assertEqual(stored["fingerprint"], v["evaluation_fingerprint"])
            # the committed plan re-validates to the same result
            again = validator.evaluate(plan)
            self.assertEqual(validator.fingerprint(again), validator.fingerprint(
                {k: x for k, x in stored.items() if k != "fingerprint"}))
            svg_text = (OUT / f"{v['variant_id']}.plan.svg").read_text(encoding="utf-8")
            self.assertIn(v["evaluation_fingerprint"], svg_text)
            self.assertIn(f"rank {v['rank']}", svg_text)
            self.assertEqual(svg_text.count("data-room="), len(plan["spaces"]))


class MeasuredRectangle(unittest.TestCase):
    def test_measured_rectangle_is_measured_basis_and_repairs_are_reported(self):
        brief = {"schema": floorplan.BRIEF_SCHEMA, "id": "measured",
                 "rooms": {"bedrooms": 4, "halls": 2, "bathroom": 2, "kitchen": 1, "entry": 1},
                 "outline_cm": [[100, 50], [1900, 50], [1900, 1150], [100, 1150]]}
        r = floorplan.generate(brief)
        self.assertTrue(r["ok"], r.get("errors"))
        for v in r["variants"]:
            self.assertEqual(v["plan_basis"], "measured")
            self.assertTrue(all(v["gates"].values()))
            xs = [p[0] for s in v["plan"]["spaces"] for p in s["boundary_cm"]]
            ys = [p[1] for s in v["plan"]["spaces"] for p in s["boundary_cm"]]
            self.assertEqual((min(xs), min(ys), max(xs), max(ys)), (100, 50, 1900, 1150))
            for rep in v["door_repairs"]:
                self.assertTrue(rep["blocked_doors"])
                self.assertTrue(set(rep["new_modes"].values()) <= set(floorplan.DOOR_MODES))
        # The independent G6 occupancy check caught V1 furniture in a door clear
        # zone at least once; the door was moved and every gate re-run.
        self.assertTrue(any(v["door_repairs"] for v in r["variants"]))

    def test_net_area_basis(self):
        brief = {"schema": floorplan.BRIEF_SCHEMA, "id": "netbasis", "target_area_m2": 150, "area_basis": "net",
                 "rooms": {"bedrooms": 4, "halls": 2, "bathroom": 2, "kitchen": 1, "entry": 1}, "variants": 2}
        r = floorplan.generate(brief)
        self.assertTrue(r["ok"], r.get("errors"))
        for v in r["variants"]:
            self.assertEqual(v["score"]["evidence"]["area"]["basis"], "net")
            self.assertLess(abs(v["area"]["net_total_m2"] - 150) / 150, 0.02)


class SvgDefaultUnchanged(unittest.TestCase):
    def test_title_is_optional(self):
        res = {"plan_id": "p", "graph": {"walls": [{"id": "W01", "kind": "exterior", "thickness_cm": 24,
                                                     "start_cm": [0, 0], "end_cm": [100, 0],
                                                     "solid_rect_cm": [-12, -12, 112, 12], "left": "a",
                                                     "right": "exterior"}],
                                         "rooms": [], "openings": []}, "gates": [], "rooms": []}
        self.assertIn(">p — WallGraph M0.5 (computed geometry", svg.render(res))
        self.assertIn(">custom (computed geometry", svg.render(res, title="custom"))


if __name__ == "__main__":
    unittest.main()
