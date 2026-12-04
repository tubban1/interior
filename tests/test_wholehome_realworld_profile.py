"""Stratified synthetic real-world geometry cases — NOT dataset-wide accuracy.

No source floorplans are redistributed. Real-data benchmark is a separate
license-reviewed evaluation, using ResPlan / CubiCasa if permitted.
"""
import copy
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cloud"))
from wholehome.curved_geometry import CurveError, SCHEMA as CURVE
from wholehome.realworld_profile import SCHEMA, audit


def polygon(coords, source="user_measured"):
    return {"schema": CURVE, "coordinate_basis": source,
            "segments": [{"kind": "line", "start_cm": list(a), "end_cm": list(b)}
                         for a, b in zip(coords, coords[1:] + coords[:1])]}


def ellipse(radius_x=1000, radius_y=None, rotation=0, source="concept"):
    if radius_y is None:
        radius_y = 1800000 / (math.pi * radius_x)
    return {"schema": CURVE, "coordinate_basis": source,
            "segments": [{"kind": "ellipse_arc", "center_cm": [0, 0],
                          "radius_x_cm": radius_x, "radius_y_cm": radius_y,
                          "rotation_deg": rotation, "start_deg": 0, "sweep_deg": 360}]}


def semicircle(area_m2=60, radius=None):
    r = radius or math.sqrt(2 * area_m2 * 10000 / math.pi)
    return {"schema": CURVE, "coordinate_basis": "concept",
            "segments": [
                {"kind": "circle_arc", "center_cm": [0, 0], "radius_cm": r,
                 "start_deg": 0, "sweep_deg": 180},
                {"kind": "line", "start_cm": [-r, 0], "end_cm": [r, 0]},
            ]}


def rectangle(w=1000, h=800, angle=0, x=0, y=0):
    pts = [(0, 0), (w, 0), (w, h), (0, h)]
    theta = math.radians(angle)
    return polygon([(round(x + a * math.cos(theta) - b * math.sin(theta), 6),
                     round(y + a * math.sin(theta) + b * math.cos(theta), 6))
                    for a, b in pts])


def site(outline, required=None, *, voids=None, fixed=None):
    return {"schema": SCHEMA, "jurisdiction": {"country": "CH", "locality": "Bern"},
            "required_features": required or [],
            "storeys": [{"id": "level_0", "elevation_cm": 0,
                         "clear_height_cm": 270, "envelope": outline,
                         "voids": voids or [], "fixed_obstacles": fixed or []}],
            "vertical_connections": []}


SHAPES = {
    "rectangle": (rectangle(), "orthogonal_convex", []),
    "rotated_rectangle": (rectangle(angle=27), "orthogonal_convex", []),
    "l_shape": (polygon([(0, 0), (1000, 0), (1000, 400), (600, 400),
                         (600, 900), (0, 900)]), "orthogonal_concave", ["concave"]),
    "u_shape": (polygon([(0, 0), (1000, 0), (1000, 800), (750, 800),
                         (750, 350), (250, 350), (250, 800), (0, 800)]),
                "orthogonal_concave", ["concave"]),
    "t_shape": (polygon([(0, 0), (1200, 0), (1200, 300), (800, 300),
                         (800, 800), (400, 800), (400, 300), (0, 300)]),
                "orthogonal_concave", ["concave"]),
    "trapezoid": (polygon([(0, 0), (1000, 0), (1200, 800), (200, 800)]),
                  "oblique_convex", ["non_orthogonal"]),
    "oblique_concave": (polygon([(0, 0), (1300, 0), (1250, 600),
                                (900, 600), (750, 850), (0, 800)]),
                        "oblique_concave", ["non_orthogonal", "concave"]),
    "true_ellipse": (ellipse(), "ellipse", ["curved"]),
    "rotated_ellipse": (ellipse(rotation=34), "ellipse", ["curved"]),
    "semicircle": (semicircle(), "mixed_line_arc", ["curved"]),
}


class RealWorldGeometryAudit(unittest.TestCase):
    def test_ten_unseen_shape_families_without_rectangle_fallback(self):
        # Geometrically varied but synthetic: no claim of worldwide coverage.
        for name, (outline, family, required) in SHAPES.items():
            with self.subTest(name=name):
                result = audit(site(outline, required))
                self.assertEqual(result["status"], "geometry_validated_only")
                self.assertEqual(result["storeys"][0]["shape"]["family"], family)
                self.assertFalse(result["full_3d_complete"])
                self.assertFalse(result["release_approved"])
                self.assertIn("G1-G8_CURVED", result["outstanding_gates"])
                self.assertGreater(result["totals"]["floor_area_m2"], 20)
                self.assertLess(result["totals"]["floor_area_m2"], 400)
                json.dumps(result, allow_nan=False)
        self.assertAlmostEqual(
            audit(site(ellipse()))["totals"]["floor_area_m2"], 180, places=4)
        self.assertAlmostEqual(
            audit(site(semicircle()))["totals"]["floor_area_m2"], 60, places=4)

    def test_courtyard_void_and_load_bearing_column_not_lost(self):
        courtyard = {"id": "inner_court", "kind": "courtyard",
                     "boundary": rectangle(600, 500, x=700, y=500)}
        column = {"id": "pillar_a", "kind": "column",
                  "boundary": rectangle(100, 100, x=200, y=200)}
        p = site(rectangle(2000, 1500),
                 ["internal_void", "fixed_obstacles"],
                 voids=[courtyard], fixed=[column])
        result = audit(p, include_meshes=True)
        level = result["storeys"][0]
        self.assertEqual(level["void_area_m2"], 30.0)
        self.assertEqual(level["floor_area_m2"], 270.0)
        self.assertEqual(level["free_floor_area_m2"], 269.0)
        floor = result["3d_mesh_preview"]["level_0"]["floor"]
        self.assertLess(floor["area_error_ratio"], 0.005)
        self.assertAlmostEqual(floor["mesh_area_m2"], 270, places=3)
        self.assertTrue(result["3d_mesh_preview"]["level_0"]["outer_walls"]["triangles"])
        self.assertEqual(len(result["3d_mesh_preview"]["level_0"]["void_walls"]), 1)
        self.assertEqual(len(result["3d_mesh_preview"]["level_0"]["fixed_obstacle_volumes"]), 1)
        json.dumps(result, allow_nan=False)

    def test_tall_courtyard_and_oblique_walls_real_mesh(self):
        p = site(SHAPES["trapezoid"][0], ["non_orthogonal"])
        mesh = audit(p, include_meshes=True)["3d_mesh_preview"]["level_0"]
        self.assertTrue(mesh["floor"]["vertices_cm"])
        self.assertLess(mesh["floor"]["area_error_ratio"], 0.005)
        self.assertEqual(mesh["outer_walls"]["geometry_kind"], "parametric_curved_wall_prisms_v0")

    def test_multistorey_requires_real_connector_footprint(self):
        p = site(rectangle(), ["multi_storey", "vertical_connector"])
        p["storeys"].append({"id": "level_1", "elevation_cm": 300,
                            "clear_height_cm": 270, "envelope": rectangle(),
                            "voids": [{"id": "upper_stairwell", "kind": "stairs_void",
                                       "boundary": rectangle(220, 320, x=290, y=190)}]})
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_LEVELS_DISCONNECTED")
        p["vertical_connections"].append({
            "id": "stairs_a", "kind": "stair", "from": "level_0", "to": "level_1",
            "footprint": rectangle(200, 300, x=300, y=200),
            "from_landing_cm": [400, 180],
            "to_landing_cm": [400, 520],
        })
        result = audit(p, include_meshes=True)
        self.assertAlmostEqual(result["totals"]["floor_area_m2"], 152.96, places=4)
        self.assertEqual(result["vertical_connections"][0]["upper_opening_coverage_ratio"], 1.0)
        self.assertIn("multi_storey", result["features"])
        self.assertIn("vertical_connector", result["features"])
        self.assertEqual(result["vertical_connections"][0]["vertical_geometry_status"],
                         "footprint_and_landings_only_not_a_3d_stair")
        z0 = result["3d_mesh_preview"]["level_0"]["floor"]["vertices_cm"][0][2]
        z1 = result["3d_mesh_preview"]["level_1"]["floor"]["vertices_cm"][0][2]
        self.assertEqual(z1 - z0, 300)

    def test_stair_through_unopened_upper_slab_is_rejected(self):
        p = site(rectangle(), ["multi_storey", "vertical_connector"])
        p["storeys"].append({"id": "level_1", "elevation_cm": 300,
                            "clear_height_cm": 270, "envelope": rectangle()})
        p["vertical_connections"].append({
            "id": "stair", "kind": "stair", "from": "level_0", "to": "level_1",
            "footprint": rectangle(200, 300, x=300, y=200),
            "from_landing_cm": [400, 180], "to_landing_cm": [400, 520],
        })
        with self.assertRaises(CurveError) as exc:
            audit(p)
        self.assertEqual(exc.exception.code, "REALWORLD_UPPER_SLAB_NOT_OPEN")

    def test_stair_not_allowed_to_cut_a_load_bearing_column(self):
        pillar = {"id": "pillar", "kind": "column",
                  "boundary": rectangle(100, 100, x=360, y=310)}
        p = site(rectangle(), ["multi_storey", "fixed_obstacles",
                                "vertical_connector"], fixed=[pillar])
        p["storeys"].append({
            "id": "level_1", "elevation_cm": 300, "clear_height_cm": 270,
            "envelope": rectangle(),
            "voids": [{"id": "stairwell", "kind": "stairs_void",
                       "boundary": rectangle(220, 320, x=290, y=190)}]})
        p["vertical_connections"].append({
            "id": "stair", "kind": "stair", "from": "level_0", "to": "level_1",
            "footprint": rectangle(200, 300, x=300, y=200),
            "from_landing_cm": [400, 180], "to_landing_cm": [400, 520],
        })
        with self.assertRaises(CurveError) as exc:
            audit(p)
        self.assertEqual(exc.exception.code, "REALWORLD_CONNECTOR_BLOCKED_BY_STRUCTURE")

    def test_stair_sliver_of_void_is_not_a_real_vertical_connection(self):
        p = site(rectangle(), ["multi_storey", "vertical_connector"])
        p["storeys"].append({
            "id": "level_1", "elevation_cm": 300, "clear_height_cm": 270,
            "envelope": rectangle(),
            "voids": [{"id": "slit", "kind": "stairs_void",
                       "boundary": rectangle(20, 320, x=310, y=190)}]})
        p["vertical_connections"].append({
            "id": "stair", "kind": "stair", "from": "level_0", "to": "level_1",
            "footprint": rectangle(200, 300, x=300, y=200),
            "from_landing_cm": [400, 180], "to_landing_cm": [400, 520],
        })
        with self.assertRaises(CurveError) as exc:
            audit(p)
        self.assertEqual(exc.exception.code, "REALWORLD_UPPER_SLAB_NOT_OPEN")

    def test_missing_mandatory_shapes_and_data_rejected(self):
        p = site(rectangle(), ["curved"])
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_REQUIRED_FEATURE_MISSING")
        p = site(rectangle(), ["unsupported_fantasy_geometry"])
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "UNSUPPORTED_REALWORLD_FEATURE")
        p = site(rectangle())
        p.pop("required_features")
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "INVALID_REALWORLD_REQUIREMENTS")

    def test_void_outside_wall_or_touching_façade_is_rejected(self):
        p = site(rectangle(), ["internal_void"],
                 voids=[{"id": "court", "kind": "courtyard",
                         "boundary": rectangle(400, 200, x=800, y=300)}])
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_ELEMENT_OUTSIDE")
        p["storeys"][0]["voids"][0]["boundary"] = rectangle(300, 200, x=0, y=0)
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_VOID_TOUCHES_EXTERIOR")

    def test_overlapping_columns_and_hole_rejected(self):
        p = site(rectangle(2000, 1500), ["internal_void", "fixed_obstacles"],
                 voids=[{"id": "court", "kind": "courtyard",
                         "boundary": rectangle(500, 500, x=500, y=500)}],
                 fixed=[{"id": "pillar", "kind": "column",
                         "boundary": rectangle(50, 50, x=600, y=600)}])
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_ELEMENT_OVERLAP")

    def test_vertical_connector_above_void_cannot_fake_usable_stairs(self):
        p = site(rectangle(), ["multi_storey", "vertical_connector"])
        p["storeys"].append({"id": "level_1", "elevation_cm": 300,
                            "clear_height_cm": 270, "envelope": rectangle(),
                            "voids": [{"id": "atrium", "kind": "atrium",
                                       "boundary": rectangle(300, 300, x=300, y=250)}]})
        p["vertical_connections"] = [{"id": "stairs", "kind": "stair",
                                      "from": "level_0", "to": "level_1",
                                      "footprint": rectangle(200, 200, x=350, y=300),
                                      "from_landing_cm": [450, 250],
                                      "to_landing_cm": [450, 350]}]
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_LANDING_BLOCKED")
        # A real upper-floor opening is valid if the stair has a landing
        # on usable floor next to the opening, not inside the upper slab hole.
        p["vertical_connections"][0]["to_landing_cm"] = [450, 580]
        r = audit(p, include_meshes=True)
        self.assertEqual(r["storeys"][1]["void_area_m2"], 9.0)
        self.assertEqual(len(r["3d_mesh_preview"]["level_1"]["void_walls"]), 1)
        self.assertAlmostEqual(r["3d_mesh_preview"]["level_1"]["floor"]["mesh_area_m2"],
                               71.0, places=3)

    def test_rotations_do_not_change_actual_polygon_area(self):
        rand = random.Random(20261129)
        for _ in range(36):
            a = rand.uniform(-179, 179)
            r = audit(site(rectangle(1000, 800, angle=a)))
            self.assertAlmostEqual(r["totals"]["floor_area_m2"], 80.0, places=4)

    def test_rotated_right_angles_are_not_mislabeled_oblique_corners(self):
        result = audit(site(rectangle(angle=29), ["non_axis_aligned"]))
        shape = result["storeys"][0]["shape"]
        self.assertTrue(shape["non_axis_aligned"])
        self.assertFalse(shape["non_orthogonal"])
        self.assertEqual(shape["family"], "orthogonal_convex")
        with self.assertRaises(CurveError) as ex:
            audit(site(rectangle(angle=29), ["non_orthogonal"]))
        self.assertEqual(ex.exception.code, "REALWORLD_REQUIRED_FEATURE_MISSING")

    def test_scan_traces_with_redundant_collinear_vertices(self):
        measured = polygon([(0, 0), (500, 0), (1000, 0),
                            (1000, 800), (0, 800)])
        result = audit(site(measured))
        self.assertEqual(result["storeys"][0]["shape"]["family"], "orthogonal_convex")
        self.assertAlmostEqual(result["totals"]["floor_area_m2"], 80, places=5)

    def test_affine_rotation_translation_and_mirror_across_shapes(self):
        random_source = random.Random(20261129)
        # Regression property: exact floor area and concavity must survive
        # arbitrary global orientation and coordinate offsets. Templates
        # are not regenerated; original analytic edges are transformed.
        for family in ("l_shape", "u_shape", "t_shape", "trapezoid", "oblique_concave"):
            original = SHAPES[family][0]
            area = audit(site(original))["totals"]["floor_area_m2"]
            for trial in range(20):
                angle = math.radians(random_source.uniform(-175, 175))
                tx, ty = random_source.uniform(-2500, 2500), random_source.uniform(-2500, 2500)
                reflection = -1 if trial % 2 else 1
                transformed = copy.deepcopy(original)
                def xform(p):
                    x, y = reflection * p[0], p[1]
                    return [x * math.cos(angle) - y * math.sin(angle) + tx,
                            x * math.sin(angle) + y * math.cos(angle) + ty]
                for line in transformed["segments"]:
                    line["start_cm"] = xform(line["start_cm"])
                    line["end_cm"] = xform(line["end_cm"])
                r = audit(site(transformed))
                self.assertAlmostEqual(r["totals"]["floor_area_m2"], area, places=4)
                self.assertEqual(r["storeys"][0]["shape"]["concave"],
                                 SHAPES[family][1].endswith("concave"))

    def test_real_small_column_not_rejected_as_a_tiny_room(self):
        # A 30x30cm column is 0.09 m²: too small to be a bedroom, real
        # enough to be a structural obstacle that cannot be dropped.
        pillar = {"id": "column_small", "kind": "column",
                  "boundary": rectangle(30, 30, x=200, y=200)}
        result = audit(site(rectangle(), ["fixed_obstacles"], fixed=[pillar]))
        self.assertAlmostEqual(result["storeys"][0]["fixed_obstacles"][0]["area_m2"],
                               0.09, places=5)

    def test_repeatable_fingerprints_and_source_basis(self):
        sample = site(SHAPES["oblique_concave"][0], ["concave", "non_orthogonal"])
        a, b = audit(sample, include_meshes=True), audit(sample, include_meshes=True)
        self.assertEqual(hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest(),
                         hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest())
        self.assertEqual(a["storeys"][0]["envelope"]["coordinate_basis"], "user_measured")

    def test_local_codes_are_not_silently_certified(self):
        p = site(rectangle(), [])
        p["jurisdiction"] = {"country": "CH", "locality": "Zurich"}
        r = audit(p)
        self.assertEqual(r["jurisdiction"]["building_code_verification"], "not_performed")
        self.assertTrue(r["jurisdiction"]["required_external_review"])
        self.assertIn("LOCAL_BUILDING_CODE_REVIEW", r["outstanding_gates"])

    def test_same_ground_elevation_and_invalid_heights_rejected(self):
        p = site(rectangle(), ["multi_storey"])
        p["storeys"].append({"id": "level_1", "elevation_cm": 0,
                            "clear_height_cm": 260, "envelope": rectangle()})
        with self.assertRaises(CurveError) as ex:
            audit(p)
        self.assertEqual(ex.exception.code, "REALWORLD_STOREY_COLLISION")


if __name__ == "__main__":
    unittest.main()
