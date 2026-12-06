"""Wall items that stand on the floor are placed with their bbox bottom on the floor.

INT-B-385 (lean-to greenhouse) has contract mount type "wall" with datum "base": its bbox runs
from z = 0 to the full 245 cm height and the frame stands on the floor against the house wall.
Both scene solvers treated it like a hung wall item (centre at the default 150 cm), so its bottom
floated 27.5 cm above the floor. The descriptor now declares wall_stands_on_floor for group-05
wall items whose contract datum is the base and whose bbox starts at the floor, and the solvers
keep the bbox bottom on the floor unless the scene gives an explicit height_cm.
"""
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOLVERS = ("interior_engine/solver/relations.py", "cloud/interior_engine/solver/relations.py")
CONTRACTS = ROOT / "interior_engine/catalog/group05_candidate/contracts"
KEY = "wall_stands_on_floor"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def descriptor(task):
    entry = json.loads((CONTRACTS / f"INT-B-{task}.json").read_text(encoding="utf-8"))
    projection = load("interior_engine/catalog/group05_candidate/descriptor_projection.py", "g05_descriptor_floor")
    meta, _ = projection.descriptor(entry)
    return entry, meta


def room():
    poly = [[-300, -300], [300, -300], [300, 300], [-300, 300]]
    walls = [dict(id=f"w{k}", start_cm=pt, end_cm=poly[(k + 1) % 4], length_cm=600) for k, pt in enumerate(poly)]
    zone = dict(id="garden", polygon_cm=[[-250, -250], [250, -250], [250, 250], [-250, 250]],
                bounds_cm=dict(min_x=-250, max_x=250, min_y=-250, max_y=250))
    return dict(walls=walls, zones=[zone], outline_cm=poly, parameters={"ceiling": {"height_cm": 300}})


def model(meta, width=None, depth=None, height=None):
    """Measured record as the generator emits it: centred in plan, bottom at z = 0."""
    lo, hi = meta["bbox_cm"]["min"], meta["bbox_cm"]["max"]
    w = hi[0] - lo[0] if width is None else width
    d = hi[1] - lo[1] if depth is None else depth
    h = hi[2] - lo[2] if height is None else height
    box = {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]}
    md = {k: v for k, v in meta.items() if k != "bbox_cm"}
    return {"bbox_cm": box, "metadata": md, "actual_params": {"width_cm": w, "depth_cm": d, "height_cm": h}}


def place(solver, record, where):
    out = solver.resolve({"items": [{"id": "g", "family": "greenhouse", "form": "lean_to", "place": where}]},
                         room(), {"g": record})
    assert out["ok"], out["errors"]
    item = out["items"][0]
    box = record["bbox_cm"]
    z = item["position_cm"][2]
    return z + box["min"][2], z + box["max"][2], item


class DeclaredFloorStandingWallTest(unittest.TestCase):
    def test_skirting_sits_on_the_floor_on_every_wall_and_size(self):
        entry, meta = descriptor(400)
        self.assertIs(meta[KEY], True)
        params = entry["contract"]["params"]
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_skirting_w{index}")
            for wall in room()["walls"]:
                for level in ("minimum", "default", "maximum"):
                    w, d, h = (params[k][level] for k in ("width_cm", "depth_cm", "height_cm"))
                    lo, hi = meta["bbox_cm"]["min"], meta["bbox_cm"]["max"]
                    rec = {"bbox_cm": {"min": [-w / 2, -d, -h / 2], "max": [w / 2, 0, h / 2], "size": [w, d, h]},
                           "metadata": {k: v for k, v in meta.items() if k != "bbox_cm"}, "actual_params": {}}
                    bottom, top, item = place(solver, rec, {"wall": wall["id"]})
                    self.assertAlmostEqual(bottom, 0.0, places=6)
                    self.assertAlmostEqual(top, h, places=6)
                    self.assertIn("standing on the floor", item["basis"])

    def test_solver_copies_are_identical(self):
        a, b = ((ROOT / p).read_bytes() for p in SOLVERS)
        self.assertEqual(a, b)

    def test_only_base_datum_wall_contracts_declare_it(self):
        flagged = []
        for file in sorted(CONTRACTS.glob("INT-B-*.json")):
            entry, meta = descriptor(file.stem.split("-")[-1])
            raw = entry["contract"]["metadata"]["mount"]
            if KEY in meta:
                flagged.append(file.stem)
                self.assertIs(meta[KEY], True)
                self.assertEqual(meta["mount"], "wall")
                if entry["contract"]["family"] == "skirting":
                    self.assertEqual((raw["type"], raw["datum"]), ("wall", "back"))
                else:
                    self.assertEqual((raw["type"], raw["datum"]), ("wall", "base"))
                    self.assertEqual(meta["bbox_cm"]["min"][2], 0)
            elif meta["mount"] == "wall":
                # Every other wall item hangs from its back plane.
                self.assertEqual(raw.get("datum"), "back", file.stem)
        self.assertEqual(flagged, ["INT-B-385", "INT-B-400"])

    def test_greenhouse_stands_on_the_floor_on_every_wall_and_size(self):
        entry, meta = descriptor(385)
        params = entry["contract"]["params"]
        levels = ("minimum", "default", "maximum")
        checked = 0
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_floor_w{index}")
            for wall in room()["walls"]:
                for level in levels:
                    w, d, h = (params[k][level] for k in ("width_cm", "depth_cm", "height_cm"))
                    bottom, top, item = place(solver, model(meta, w, d, h), {"wall": wall["id"]})
                    self.assertAlmostEqual(bottom, 0.0, places=6)
                    self.assertAlmostEqual(top, h, places=6)
                    self.assertIn("standing on the floor", item["basis"])
                    checked += 1
        self.assertEqual(checked, 2 * 4 * 3)

    def test_default_greenhouse_was_floating_and_now_stands(self):
        _, meta = descriptor(385)
        plain = {k: v for k, v in meta.items() if k != KEY}
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_floor_d{index}")
            before, _, _ = place(solver, model(plain), {"wall": "w0"})
            self.assertAlmostEqual(before, 27.5, places=6)
            after, top, item = place(solver, model(meta), {"wall": "w0"})
            self.assertAlmostEqual(after, 0.0, places=6)
            self.assertAlmostEqual(top, 245.0, places=6)
            self.assertAlmostEqual(item["position_cm"][2], 0.0, places=6)
            # The back (+Y, high side) still faces the wall: plan placement is unchanged.
            self.assertEqual(item["position_cm"][:2], place(solver, model(plain), {"wall": "w0"})[2]["position_cm"][:2])
            self.assertEqual(item["rotation_deg"], place(solver, model(plain), {"wall": "w0"})[2]["rotation_deg"])

    def test_corner_and_zone_placement_also_stand(self):
        _, meta = descriptor(385)
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_floor_c{index}")
            bottom, _, _ = place(solver, model(meta), {"walls": ["w0", "w1"]})
            self.assertAlmostEqual(bottom, 0.0, places=6)
            bottom, _, _ = place(solver, model(meta), {"zone": "garden"})
            self.assertAlmostEqual(bottom, 0.0, places=6)

    def test_explicit_scene_height_still_wins(self):
        _, meta = descriptor(385)
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_floor_o{index}")
            bottom, top, item = place(solver, model(meta), {"wall": "w2", "height_cm": 160})
            self.assertAlmostEqual((bottom + top) / 2, 160.0, places=6)
            self.assertNotIn("standing on the floor", item["basis"])
            bottom, top, _ = place(solver, model(meta), {"zone": "garden", "height_cm": 140})
            self.assertAlmostEqual((bottom + top) / 2, 140.0, places=6)

    def test_hung_wall_items_keep_previous_placement(self):
        for task in (462, 370, 404, 447):
            _, meta = descriptor(task)
            self.assertNotIn(KEY, meta)
            for index, path in enumerate(SOLVERS):
                solver = load(path, f"relations_floor_h{task}_{index}")
                record = model(meta)
                bottom, top, item = place(solver, record, {"wall": "w1"})
                declared = record["actual_params"].get("mount_height_cm", 150)
                self.assertAlmostEqual((bottom + top) / 2, declared, places=6)
                self.assertNotIn("standing on the floor", item["basis"])

    def test_declaration_on_a_non_wall_mount_is_ignored(self):
        _, meta = descriptor(385)
        floor_meta = dict(meta, mount="host")
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_floor_n{index}")
            bottom, _, item = place(solver, model(floor_meta), {"zone": "garden"})
            self.assertAlmostEqual(bottom, 0.0, places=6)
            self.assertNotIn("standing on the floor", item["basis"])

    def test_no_published_asset_carries_the_declaration(self):
        manifest = json.loads((ROOT / "cloud/manifest.json").read_text(encoding="utf-8"))
        for asset in manifest["assets"]:
            self.assertNotIn(KEY, asset.get("metadata", {}), asset.get("id"))
        self.assertNotIn(KEY, (ROOT / "cloud/manifest.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
