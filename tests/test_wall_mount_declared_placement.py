"""Wall items are placed from their own declared mounting parameters.

INT-B-462 (arched mirror) declares mount_height_cm = centre above the floor (142)
and wall_projection_cm = glass face to wall (5). Both scene solvers used a fixed
150 cm centre and an 8 cm bbox gap, which put the glass 13.28 cm off the wall.
"""
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOLVERS = ("interior_engine/solver/relations.py", "cloud/interior_engine/solver/relations.py")
CONTRACTS = ROOT / "interior_engine/catalog/group05_candidate/contracts"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def descriptor(task):
    entry = json.loads((CONTRACTS / f"INT-B-{task}.json").read_text(encoding="utf-8"))
    projection = load("interior_engine/catalog/group05_candidate/descriptor_projection.py", "g05_descriptor")
    meta, _ = projection.descriptor(entry)
    return entry["contract"]["params"], meta


def room():
    poly = [[-250, -250], [250, -250], [250, 250], [-250, 250]]
    walls = [dict(id=f"w{k}", start_cm=pt, end_cm=poly[(k + 1) % 4], length_cm=500) for k, pt in enumerate(poly)]
    return dict(walls=walls, zones=[], outline_cm=poly)


def model(meta, depth, **params):
    """Measured record as the generator emits it: back plane at y=0, depth toward -Y."""
    lo, hi = meta["bbox_cm"]["min"], meta["bbox_cm"]["max"]
    box = {"min": [lo[0], -depth, lo[2]], "max": [hi[0], 0, hi[2]],
           "size": [hi[0] - lo[0], depth, hi[2] - lo[2]]}
    md = {k: v for k, v in meta.items() if k != "bbox_cm"}
    return {"bbox_cm": box, "metadata": md, "actual_params": params}


def measure(solver, wall, record, place=None):
    scene = {"items": [{"id": "m", "family": "mirror", "form": "arched", "place": {"wall": wall["id"], **(place or {})}}]}
    out = solver.resolve(scene, room(), {"m": record})
    assert out["ok"], out["errors"]
    item = out["items"][0]
    x, y, z = item["position_cm"]
    _, normal = solver.wall_basis(wall)
    box = record["bbox_cm"]
    origin_off_wall = (x - wall["start_cm"][0]) * normal[0] + (y - wall["start_cm"][1]) * normal[1]
    face = record["metadata"].get("wall_face_depth_fraction", 1.0)
    centre = z + (box["min"][2] + box["max"][2]) / 2
    return centre, origin_off_wall - box["max"][1] + box["size"][1] * face, origin_off_wall, item


class DeclaredWallMountTest(unittest.TestCase):
    def test_solver_copies_are_identical(self):
        a, b = ((ROOT / p).read_bytes() for p in SOLVERS)
        self.assertEqual(a, b)

    def test_arched_mirror_descriptor_declares_glass_face(self):
        _, meta = descriptor(462)
        self.assertEqual(meta["mount"], "wall")
        self.assertEqual(meta["wall_face_depth_fraction"], .82)
        self.assertEqual(meta["bbox_cm"]["max"][1], 0)

    def test_only_the_arched_mirror_declares_a_face(self):
        flagged = []
        for file in sorted(CONTRACTS.glob("INT-B-*.json")):
            _, meta = descriptor(file.stem.split("-")[-1])
            if "wall_face_depth_fraction" in meta:
                flagged.append(file.stem)
        self.assertEqual(flagged, ["INT-B-462"])

    def test_centre_height_and_glass_projection_on_every_wall(self):
        params, meta = descriptor(462)
        levels = ("minimum", "default", "maximum")
        checked = 0
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_{index}")
            for wall in room()["walls"]:
                for hk in levels:
                    for pk in levels:
                        for dk in levels:
                            h, proj, depth = params["mount_height_cm"][hk], params["wall_projection_cm"][pk], params["depth_cm"][dk]
                            record = model(meta, depth, mount_height_cm=h, wall_projection_cm=proj, depth_cm=depth)
                            centre, glass, origin, item = measure(solver, wall, record)
                            self.assertAlmostEqual(centre, h, places=6)
                            self.assertAlmostEqual(glass, proj, places=6)
                            # The back plane never sinks into the wall.
                            self.assertGreater(origin, 0)
                            self.assertIn("face projection", item["basis"])
                            checked += 1
        self.assertEqual(checked, 2 * 4 * 27)

    def test_default_is_142_centre_and_5_from_wall(self):
        params, meta = descriptor(462)
        defaults = {k: v["default"] for k, v in params.items()}
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_d{index}")
            for wall in room()["walls"]:
                centre, glass, _, _ = measure(solver, wall, model(meta, defaults["depth_cm"], **defaults))
                self.assertAlmostEqual(centre, 142, places=6)
                self.assertAlmostEqual(glass, 5, places=6)

    def test_explicit_scene_placement_still_wins(self):
        params, meta = descriptor(462)
        defaults = {k: v["default"] for k, v in params.items()}
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_o{index}")
            wall = room()["walls"][1]
            record = model(meta, 4.0, **defaults)
            centre, _, origin, item = measure(solver, wall, record, {"gap_cm": 14, "height_cm": 175})
            self.assertAlmostEqual(centre, 175, places=6)
            self.assertAlmostEqual(origin, 4.0 / 2 + 14, places=6)
            self.assertIn("gap 14cm", item["basis"])

    def test_wall_items_without_declarations_keep_previous_placement(self):
        _, meta = descriptor(462)
        plain = {k: v for k, v in meta.items() if k != "wall_face_depth_fraction"}
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_p{index}")
            wall = room()["walls"][0]
            centre, _, origin, _ = measure(solver, wall, model(plain, 4.0))
            self.assertAlmostEqual(centre, 150, places=6)
            self.assertAlmostEqual(origin, 4.0 / 2 + 8, places=6)
            # A projection parameter alone (no declared face) does not move the item.
            _, _, origin, _ = measure(solver, wall, model(plain, 4.0, wall_projection_cm=5))
            self.assertAlmostEqual(origin, 4.0 / 2 + 8, places=6)

    def test_thermostat_uses_its_declared_centre_height(self):
        params, meta = descriptor(370)
        h = params["mount_height_cm"]["default"]
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_t{index}")
            depth = meta["bbox_cm"]["size"][1]
            centre, _, origin, _ = measure(solver, room()["walls"][2], model(meta, depth, mount_height_cm=h))
            self.assertAlmostEqual(centre, h, places=6)
            self.assertAlmostEqual(origin, depth / 2 + 8, places=6)


if __name__ == "__main__":
    unittest.main()
