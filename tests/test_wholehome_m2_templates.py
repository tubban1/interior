"""M2 phase 1: template registry, slicing allocation and per-template validity."""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome import floorplan, typology  # noqa: E402

BRIEF = ROOT / "cloud" / "wholehome" / "examples" / "brief_200_4b2l2b.v0.json"
TEMPLATE_IDS = ("t1_south_public_north_private", "t2_master_suite_end", "t3_two_wings_living_core",
                "t4_l_quiet_wing", "t5_sunny_front_gallery")
# Nominal briefs: the M2 scenario and a larger brief with a study and laundry.
NOMINAL = (
    {"bedrooms": 4, "halls": 2, "bathroom": 2, "kitchen": 1, "entry": 1},
    {"bedrooms": 3, "halls": 2, "bathroom": 2, "kitchen": 1, "entry": 1, "study": 1},
)


class Registry(unittest.TestCase):
    def test_templates_are_data_and_sorted(self):
        tpls = typology.load_templates()
        self.assertEqual(tuple(t["id"] for t in tpls), TEMPLATE_IDS)
        self.assertTrue(4 <= len(tpls) <= 6)
        for t in tpls:
            self.assertEqual(t["schema"], typology.TEMPLATE_SCHEMA)
            self.assertIn(t["outline"]["shape"], ("rect", "L"))
            for a in t["outline"]["aspects"]:
                self.assertTrue(floorplan.ASPECT_RANGE[0] <= a <= floorplan.ASPECT_RANGE[1], (t["id"], a))
        self.assertIn("L", {t["outline"]["shape"] for t in tpls})

    def test_template_validation_rejects_bad_data(self):
        tpl = copy.deepcopy(typology.load_templates()[0])
        tpl["groups"]["public"]["accepts"].append("garage")
        with self.assertRaises(typology.TemplateError):
            typology.validate_template(tpl)
        tpl = copy.deepcopy(typology.load_templates()[0])
        tpl["tree"]["children"][1]["fixed_cm"] = None
        with self.assertRaises(typology.TemplateError):
            typology.validate_template(tpl)

    def test_room_types_cover_spec(self):
        for t in ("living", "dining", "kitchen", "master_bedroom", "bedroom", "bathroom", "entry", "corridor",
                  "study", "closet", "laundry", "balcony"):
            self.assertIn(t, typology.ROOM_TYPES)
        self.assertEqual(typology.ROOM_TYPES["bedroom"]["min_w"], 270)
        self.assertEqual(typology.ROOM_TYPES["corridor"]["min_w"], 110)
        self.assertEqual((typology.ROOM_TYPES["bathroom"]["min_w"], typology.ROOM_TYPES["bathroom"]["min_long"]),
                         (160, 200))

    def test_v1_recipes_untouched(self):
        import layout_planner
        for t in ("kitchen", "bathroom", "entry", "corridor", "master_bedroom", "closet", "laundry", "balcony"):
            self.assertNotIn(t, layout_planner.RECIPES)


class Allocation(unittest.TestCase):
    def test_apportion_is_proportional_and_exact(self):
        self.assertEqual(typology.apportion(100, [1, 1, 2], [0, 0, 0], [None] * 3), [25, 25, 50])
        out = typology.apportion(101, [1, 1, 1], [0, 0, 0], [None] * 3)
        self.assertEqual(sum(out), 101)
        self.assertEqual(out, [34, 34, 33])  # largest remainder, ties -> lower index

    def test_apportion_clamps_minimums_and_fixed(self):
        out = typology.apportion(100, [1, 10, 10], [30, 0, 0], [None, None, None])
        self.assertEqual(out[0], 30)
        self.assertEqual(sum(out), 100)
        out = typology.apportion(100, [0, 1, 1], [0, 0, 0], [26, None, None])
        self.assertEqual(out, [26, 37, 37])
        self.assertIsNone(typology.apportion(100, [1, 1], [60, 60], [None, None]))

    def test_layout_reports_unsatisfiable_widths(self):
        tpl = typology.load_templates()[0]
        rooms = typology.room_list({"living": 1, "entry": 1, "master_bedroom": 1, "bedroom": 5})
        assigned, unplaced = typology.assign_groups(tpl, rooms)
        self.assertEqual(unplaced, [])
        tree = typology.expand(tpl, assigned)
        _, violations = typology.layout(tree, 1000, 1200, 50)
        self.assertTrue(violations)
        self.assertEqual({v["code"] for v in violations}, {"MIN_WIDTH_UNSATISFIABLE"})
        self.assertTrue(all(v["required_cm"] > v["available_cm"] for v in violations))

    def test_rooms_tile_the_outline(self):
        tpl = next(t for t in typology.load_templates() if t["id"] == "t4_l_quiet_wing")
        rooms = typology.room_list({"living": 1, "dining": 1, "kitchen": 1, "entry": 1,
                                    "master_bedroom": 1, "bedroom": 3, "bathroom": 2})
        assigned, _ = typology.assign_groups(tpl, rooms)
        tree = typology.expand(tpl, assigned)
        rects, violations = typology.layout(tree, 1900, 1150, 121)
        self.assertEqual(violations, [])
        area = sum((r["rect_cm"][2] - r["rect_cm"][0]) * (r["rect_cm"][3] - r["rect_cm"][1]) for r in rects)
        self.assertEqual(area, 1900 * 1150)
        self.assertEqual(sum(1 for r in rects if r.get("void")), 1)
        for r in rects:
            self.assertTrue(all(v % typology.GRID_CM == 0 for v in r["rect_cm"]))


class EveryTemplateIsValid(unittest.TestCase):
    """Every template, restricted on its own, yields fully gated variants."""

    @classmethod
    def setUpClass(cls):
        base = json.loads(BRIEF.read_text(encoding="utf-8"))
        cls.results = {}
        for n, rooms in enumerate(NOMINAL):
            for tid in TEMPLATE_IDS:
                brief = {**base, "id": f"nominal{n}_{tid.split('_')[0]}", "rooms": rooms,
                         "templates": [tid], "variants": 2,
                         "target_area_m2": 200 if n == 0 else 210}
                cls.results[(n, tid)] = floorplan.generate(brief)

    def test_each_template_passes_all_gates(self):
        for (n, tid), res in sorted(self.results.items()):
            with self.subTest(brief=n, template=tid):
                self.assertTrue(res["ok"], (res.get("errors"), res.get("furnish_rejected")))
                self.assertEqual(len(res["variants"]), 2)
                for v in res["variants"]:
                    self.assertEqual(v["template"], tid)
                    self.assertEqual(set(v["gates"]), {"G1_shared_wall", "G2_wall_thickness", "G3_room_geometry",
                                                       "G4_area", "G5_door_both_sides", "G6_passage",
                                                       "G7_furniture", "G8_circulation"})
                    self.assertTrue(all(v["gates"].values()), v["gates"])
                    self.assertTrue(all(r["ok"] for r in v["room_checks"]))
                    self.assertLess(v["area"]["gross_error_ratio"], 0.01)

    def test_room_counts_are_exact(self):
        for (n, tid), res in sorted(self.results.items()):
            want = {"master_bedroom": 1, "bedroom": 3 if n == 0 else 2, "living": 1, "dining": 1,
                    "bathroom": 2, "kitchen": 1, "entry": 1}
            if n == 1:
                want["study"] = 1
            for v in res["variants"]:
                got = {k: c for k, c in v["room_counts"].items() if k != "corridor"}
                self.assertEqual(got, want, (n, tid))

    def test_l_template_uses_flush_faces_and_a_real_notch(self):
        res = self.results[(0, "t4_l_quiet_wing")]
        for v in res["variants"]:
            self.assertEqual(v["plan"].get("wall_alignment"), "flush_room_faces")
            self.assertEqual(len(v["voids_cm"]), 1)
            outline = [r for r in v["evaluation"]["graph"]["walls"] if r["kind"] == "exterior"]
            self.assertGreater(len(outline), 4)


if __name__ == "__main__":
    unittest.main()
