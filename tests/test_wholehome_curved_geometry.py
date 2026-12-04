"""Issue #208: parametrically curved walls, physical arc-length anchors and meshes.

These are independent kernel acceptance tests, *not* production-end-to-end
claims. Existing orthogonal V1 and M2 cases must remain unchanged.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome.curved_geometry import Boundary, CurveError, SCHEMA
from wholehome.curved_mesh import floor_mesh, wall_mesh


def ellipse(area_m2=180, rotation_deg=0, basis="concept"):
    rx = 1000.0
    ry = area_m2 * 10000 / (math.pi * rx)
    return {"schema": SCHEMA, "coordinate_basis": basis,
            "segments": [{"kind": "ellipse_arc", "center_cm": [200, -300],
                          "radius_x_cm": rx, "radius_y_cm": ry,
                          "rotation_deg": rotation_deg, "start_deg": 0,
                          "sweep_deg": 360}]}


def semicircle(radius=620, rotation_deg=0):
    # In contrast to an elliptical clip or a rectangle, this is a true
    # semicircular wall plus its chord, with analytic area and physical ends.
    angle = math.radians(rotation_deg)
    u = (radius * math.cos(angle), radius * math.sin(angle))
    return {"schema": SCHEMA, "coordinate_basis": "user_measured",
            "segments": [
                {"kind": "circle_arc", "center_cm": [0, 0], "radius_cm": radius,
                 "rotation_deg": rotation_deg, "start_deg": 0, "sweep_deg": 180},
                {"kind": "line", "start_cm": [-u[0], -u[1]], "end_cm": [u[0], u[1]]},
            ]}


class AnalyticCurvedGeometry(unittest.TestCase):
    def test_true_180_square_metre_ellipse_area_not_bounding_rectangle(self):
        b = Boundary.parse(ellipse())
        self.assertAlmostEqual(b.area_m2, 180.0, places=8)
        rx = b.primitives[0].rx
        ry = b.primitives[0].ry
        box_area = 4 * rx * ry / 10000
        self.assertGreater(box_area, 228)  # would be a wrong rectangle fallback
        self.assertLess(b.area_m2, box_area)
        self.assertEqual(b.winding, "ccw")
        self.assertGreater(len(b.outline_cm()), 50)
        self.assertEqual(b.coordinate_basis, "concept")

    def test_rotated_ellipse_preserves_exact_area_and_provenance(self):
        for angle in (0, 13.5, 71, 150, -45):
            b = Boundary.parse(ellipse(180, angle, "user_measured"))
            self.assertAlmostEqual(b.area_m2, 180.0, places=8)
            self.assertEqual(b.coordinate_basis, "user_measured")
            floor = floor_mesh(b, tolerance_cm=0.5)
            self.assertLess(floor["relative_area_error"], 0.001)
            self.assertEqual(floor["provenance"], "user_measured")
            self.assertGreater(len(floor["triangles"]), 50)
            self.assertGreater(len(floor["vertices_cm"]), 50)
            json.dumps(floor, allow_nan=False)

    def test_exact_mixed_line_circle_semicircle(self):
        b = Boundary.parse(semicircle(620))
        self.assertAlmostEqual(b.area_m2, math.pi * 620 * 620 / 2 / 10000, places=5)
        self.assertAlmostEqual(b.perimeter_cm, 620 * (math.pi + 2), places=4)
        self.assertEqual(len(b.primitives), 2)
        self.assertEqual(b.coordinate_basis, "user_measured")
        floor = floor_mesh(b)
        self.assertLess(floor["relative_area_error"], .001)

    def test_rotated_semicircle(self):
        for angle in (15, 80, -15):
            b = Boundary.parse(semicircle(620, angle))
            self.assertAlmostEqual(b.area_m2, math.pi * 620 * 620 / 2 / 10000, places=6)
            self.assertGreater(len(b.outline_cm()), 20)

    def test_true_circle_and_clockwise_winding(self):
        spec = {"schema": SCHEMA, "coordinate_basis": "concept", "segments": [
            {"kind": "circle_arc", "center_cm": [0, 0], "radius_cm": 400,
             "start_deg": 0, "sweep_deg": -360}]}
        b = Boundary.parse(spec)
        self.assertEqual(b.winding, "cw")
        self.assertAlmostEqual(b.area_m2, math.pi * 16, places=7)
        self.assertAlmostEqual(b.perimeter_cm, 2 * math.pi * 400, places=5)
        at = b.anchor(0)
        self.assertAlmostEqual(at["outward_normal"][0], 1, places=6)
        self.assertAlmostEqual(at["outward_normal"][1], 0, places=6)

    def test_arclength_anchor_uses_tangent_not_bbox(self):
        b = Boundary.parse(ellipse(180, 37))
        for portion in (.0, .1, .25, .5, .75, .999):
            p = b.anchor(b.perimeter_cm * portion)
            t, n = p["tangent"], p["outward_normal"]
            self.assertAlmostEqual(math.hypot(*t), 1, places=6)
            self.assertAlmostEqual(math.hypot(*n), 1, places=6)
            self.assertAlmostEqual(t[0] * n[0] + t[1] * n[1], 0, places=6)
            # Rotated ellipse implicit equation should equal one.
            a = math.radians(37)
            dx = p["point_cm"][0] - 200
            dy = p["point_cm"][1] + 300
            u = math.cos(a) * dx + math.sin(a) * dy
            v = -math.sin(a) * dx + math.cos(a) * dy
            self.assertAlmostEqual((u / b.primitives[0].rx) ** 2 +
                                   (v / b.primitives[0].ry) ** 2, 1, places=5)

    def test_opening_is_measured_by_physical_arclength(self):
        b = Boundary.parse(ellipse())
        o = b.opening(315, 90, sill_cm=0, height_cm=210)
        self.assertEqual(o["midpoint"]["physical_offset_cm"], 360)
        self.assertEqual(o["start"]["physical_offset_cm"], 315)
        self.assertEqual(o["end"]["physical_offset_cm"], 405)
        with self.assertRaises(CurveError) as e:
            b.opening(b.perimeter_cm - 50, 80)
        self.assertEqual(e.exception.code, "CURVED_OPENING_OUT_OF_RANGE")

    def test_invalid_curve_geometry_fails_closed(self):
        bad = [
            {**ellipse(), "coordinate_basis": "unknown"},
            {**ellipse(), "segments": [{**ellipse()["segments"][0], "radius_x_cm": float("nan")}]},
            {**ellipse(), "segments": [{**ellipse()["segments"][0], "radius_y_cm": True}]},
            {**ellipse(), "segments": [{**ellipse()["segments"][0], "sweep_deg": 0}]},
            {**ellipse(), "segments": [{**ellipse()["segments"][0], "sweep_deg": 400}]},
            {**ellipse(), "segments": [ellipse()["segments"][0],
                                       {"kind": "line", "start_cm": [0, 0], "end_cm": [10, 10]}]},
            {"schema": SCHEMA, "coordinate_basis": "concept", "segments": [
                {"kind": "line", "start_cm": [0, 0], "end_cm": [300, 0]},
                {"kind": "line", "start_cm": [300, 0], "end_cm": [0, 300]},
                {"kind": "line", "start_cm": [0, 300], "end_cm": [0, 0.5]},
            ]},
        ]
        for payload in bad:
            with self.subTest(bad=payload), self.assertRaises(CurveError):
                Boundary.parse(payload)


class CurvedMesh(unittest.TestCase):
    def test_real_curved_wall_and_opening_voids(self):
        b = Boundary.parse(ellipse())
        mesh = wall_mesh(b, height_cm=270, thickness_cm=20,
                         openings=[
                             {"id": "door_1", "kind": "door", "offset_cm": 310,
                              "width_cm": 90, "height_cm": 210, "sill_cm": 0},
                             {"id": "window_1", "kind": "window", "offset_cm": 520,
                              "width_cm": 110, "height_cm": 110, "sill_cm": 95},
                         ])
        self.assertEqual(mesh["opening_count"], 2)
        self.assertTrue(mesh["triangles"])
        self.assertTrue(mesh["vertices_cm"])
        door = [x for x in mesh["spans"] if x["opening_id"] == "door_1"]
        win = [x for x in mesh["spans"] if x["opening_id"] == "window_1"]
        self.assertTrue(door and win)
        self.assertTrue(all(x["solid_bands_cm"] == [(210, 270.)] for x in door))
        self.assertTrue(all(x["solid_bands_cm"] == [(0, 95.), (205., 270.)] for x in win))
        self.assertTrue(any(x["opening_id"] is None and x["solid_bands_cm"] == [(0, 270.)]
                            for x in mesh["spans"]))
        json.dumps(mesh, allow_nan=False)

    def test_wall_opening_rejects_unsafe_or_overlap(self):
        b = Boundary.parse(ellipse())
        with self.assertRaises(CurveError) as exc:
            wall_mesh(b, openings=[{"kind": "door", "offset_cm": 100,
                                    "width_cm": 60, "height_cm": 210}])
        self.assertEqual(exc.exception.code, "CURVED_PASSAGE_UNSAFE")
        with self.assertRaises(CurveError) as exc:
            wall_mesh(b, openings=[
                {"offset_cm": 100, "width_cm": 120, "sill_cm": 90, "height_cm": 100},
                {"offset_cm": 150, "width_cm": 90, "sill_cm": 90, "height_cm": 100}])
        self.assertEqual(exc.exception.code, "OVERLAPPING_CURVED_OPENINGS")

    def test_no_wrong_semicircle_bounding_box_floor(self):
        b = Boundary.parse(semicircle())
        mesh = floor_mesh(b, tolerance_cm=.5)
        self.assertAlmostEqual(mesh["analytic_area_m2"], b.area_m2, places=6)
        self.assertLess(mesh["relative_area_error"], .001)


if __name__ == "__main__":
    unittest.main()
