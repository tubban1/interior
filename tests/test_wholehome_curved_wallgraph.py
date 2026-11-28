"""C1 true ellipse residence, analytic rooms and physically separate terrace."""
import copy
import json
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cloud"))
from wholehome.curved_geometry import SCHEMA as CURVE, CurveError
from wholehome.curved_wallgraph import SCHEMA, build


def fixture(angle=0, with_terrace=True):
    rx = 1000.0
    ry = 1800000.0 / (math.pi * rx)
    center = [0, 0]
    def arc(ra, rb, start, sweep):
        return {"kind": "ellipse_arc", "center_cm": center,
                "radius_x_cm": ra, "radius_y_cm": rb,
                "rotation_deg": angle, "start_deg": start, "sweep_deg": sweep}
    def rotated(x, y):
        th = math.radians(angle)
        return [math.cos(th) * x - math.sin(th) * y,
                math.sin(th) * x + math.cos(th) * y]
    def line(a, b):
        return {"kind": "line", "start_cm": rotated(*a), "end_cm": rotated(*b)}
    def closed(segments):
        return {"schema": CURVE, "coordinate_basis": "concept", "segments": segments}
    upper = closed([arc(rx, ry, 0, 180), line((-rx, 0), (rx, 0))])
    lower = closed([arc(rx, ry, 180, 180), line((rx, 0), (-rx, 0))])
    spaces = [{"id": "living", "purpose": "Living room",
               "category": "indoor", "boundary": upper},
              {"id": "bedroom", "purpose": "Bedroom",
               "category": "indoor", "boundary": lower}]
    if with_terrace:
        spaces.append({
            "id": "terrace", "purpose": "Usable exterior terrace",
            "category": "terrace",
            "boundary": closed([
                arc(rx + 200, ry + 180, 0, 180),
                line((-(rx + 200), 0), (-rx, 0)),
                arc(rx, ry, 180, -180),
                line((rx, 0), (rx + 200, 0)),
            ]),
        })
    return {"schema": SCHEMA,
            "residential_shell": closed([arc(rx, ry, 0, 360)]),
            "wall_thickness_cm": 20,
            "spaces": spaces,
            "facade_openings": (
                [{"id": "terrace_door", "kind": "french_window",
                  "offset_cm": 550, "width_cm": 100, "height_cm": 210,
                  "sill_cm": 0, "to_terrace": "terrace"}]
                if with_terrace else [])}


class CurvedWallGraphC1(unittest.TestCase):
    def test_real_ellipse_residence_and_curved_terrace(self):
        for angle in (0, 27, 110):
            with self.subTest(rotation=angle):
                result = build(fixture(angle))
                self.assertTrue(result["ok"])
                self.assertEqual(result["shape"], "parametric_curved")
                self.assertAlmostEqual(result["gross_indoor_area_m2"], 180, places=4)
                self.assertGreater(result["gross_terrace_area_m2"], 45)
                self.assertLess(result["area_closure_error_ratio"], 0.005)
                self.assertEqual(len(result["rooms"]), 3)
                self.assertAlmostEqual(sum(room["area_m2"] for room in result["rooms"]
                                           if room["category"] == "indoor"), 180, places=2)
                self.assertEqual(result["facade_openings"][0]["id"], "terrace_door")
                self.assertIn("terrace", result["facade_openings"][0]["rooms"])
                self.assertIn("living", result["facade_openings"][0]["rooms"])
                self.assertTrue(any(set(a["between"]) == {"living", "bedroom"}
                                    for a in result["shared_wall_adjacencies"]))
                self.assertTrue(any(set(a["between"]) == {"living", "terrace"}
                                    for a in result["shared_wall_adjacencies"]))
                self.assertEqual(
                    len([w for w in result["walls"]
                         if set(w["spaces"]) == {"living", "bedroom"}]), 1)
                self.assertEqual(
                    len([w for w in result["walls"]
                         if set(w["spaces"]) == {"living", "terrace"}]), 1)
                self.assertIn(result["facade_openings"][0]["wall_id"],
                              {w["id"] for w in result["walls"]})
                self.assertNotEqual(result["facade_openings"][0]["wall_id"],
                                    next(w["id"] for w in result["walls"]
                                         if set(w["spaces"]) == {"living", "bedroom"}))
                json.dumps(result, allow_nan=False)

    def test_mesh_has_real_curved_doors_not_rectangle(self):
        result = build(fixture(), meshes=True)
        mesh = result["mesh"]
        self.assertLess(mesh["residential_floor"]["relative_area_error"], 0.001)
        self.assertGreater(len(mesh["residential_floor"]["triangles"]), 50)
        door = [span for span in mesh["residential_walls"]["spans"]
                if span["opening_id"] == "terrace_door"]
        self.assertTrue(door)
        self.assertTrue(all(x["solid_bands_cm"] == [(210, 270.0)] for x in door))
        json.dumps(mesh, allow_nan=False)

    def test_overlap_of_indoor_rooms_rejected(self):
        p = fixture(with_terrace=False)
        p["spaces"][1]["boundary"] = copy.deepcopy(p["spaces"][0]["boundary"])
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertIn(exc.exception.code,
                      {"CURVED_ROOM_OVERLAP", "CURVED_ROOM_TILING"})

    def test_missing_indoor_half_rejected(self):
        p = fixture(with_terrace=False)
        p["spaces"].pop(1)
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertEqual(exc.exception.code, "CURVED_ROOM_TILING")

    def test_terrace_can_not_masquerade_as_balcony_or_indoor_room(self):
        p = fixture()
        p["spaces"][-1]["category"] = "indoor"
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertEqual(exc.exception.code, "CURVED_ROOM_OUTSIDE_SHELL")

    def test_terrace_needs_real_access(self):
        p = fixture()
        p["facade_openings"][0]["to_terrace"] = "some_unbuilt_room"
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertEqual(exc.exception.code, "CURVED_TERRACE_ACCESS_MISSING")

    def test_passable_facade_opening_minimum(self):
        p = fixture()
        p["facade_openings"][0]["width_cm"] = 60
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertEqual(exc.exception.code, "CURVED_PASSAGE_UNSAFE")
        p = fixture()
        p["facade_openings"][0]["sill_cm"] = 5
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertEqual(exc.exception.code, "CURVED_PASSAGE_UNSAFE")

    def test_terrace_requires_real_passage_even_if_facade_touches(self):
        p = fixture()
        p["facade_openings"] = []
        with self.assertRaises(CurveError) as exc:
            build(p)
        self.assertEqual(exc.exception.code, "TERRACE_WITHOUT_PASSAGE")


if __name__ == "__main__":
    unittest.main()
