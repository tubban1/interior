"""Eave-hung items are placed from their own declared clearance below.

INT-B-445 (cup rain chain) and INT-B-425 (half-round gutter) have contract mount type "eave",
datum "top": the bbox runs from -height to 0 and the descriptor projects them to mount "host".
Placed in a zone (or on a wall, or beside another item) without the eave that carries them,
both scene solvers left z = 0, so the top origin sat on the floor and the chain hung 210 cm
through it. The descriptor now declares hang_clearance_below_cm (the contract's clearance
"下方"), and the solvers put the top at the measured height plus that clearance unless the
scene gives an explicit height_cm or the item is attached to a host.
"""
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOLVERS = ("interior_engine/solver/relations.py", "cloud/interior_engine/solver/relations.py")
CONTRACTS = ROOT / "interior_engine/catalog/group05_candidate/contracts"
KEY = "hang_clearance_below_cm"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def descriptor(task):
    entry = json.loads((CONTRACTS / f"INT-B-{task}.json").read_text(encoding="utf-8"))
    projection = load("interior_engine/catalog/group05_candidate/descriptor_projection.py", "g05_descriptor_eave")
    meta, _ = projection.descriptor(entry)
    return entry, meta


def room():
    poly = [[-250, -250], [250, -250], [250, 250], [-250, 250]]
    walls = [dict(id=f"w{k}", start_cm=pt, end_cm=poly[(k + 1) % 4], length_cm=500) for k, pt in enumerate(poly)]
    zone = dict(id="garden", polygon_cm=[[-200, -200], [200, -200], [200, 200], [-200, 200]],
                bounds_cm=dict(min_x=-200, max_x=200, min_y=-200, max_y=200))
    return dict(walls=walls, zones=[zone], outline_cm=poly, parameters={"ceiling": {"height_cm": 280}})


def model(meta, height=None):
    """Measured record as the generator emits it: top datum at z = 0, hanging down to -height."""
    lo, hi = meta["bbox_cm"]["min"], meta["bbox_cm"]["max"]
    h = hi[2] - lo[2] if height is None else height
    box = {"min": [lo[0], lo[1], hi[2] - h], "max": list(hi), "size": [hi[0] - lo[0], hi[1] - lo[1], h]}
    md = {k: v for k, v in meta.items() if k != "bbox_cm"}
    return {"bbox_cm": box, "metadata": md, "actual_params": {"height_cm": h}}


def floor_box():
    return {"bbox_cm": {"min": [-60, -40, 0], "max": [60, 40, 75], "size": [120, 80, 75]},
            "metadata": {"mount": "floor", "support_surfaces": [{"name": "top", "surface_height_cm": 75}]},
            "actual_params": {}}


def place(solver, record, where, extra=()):
    items = [{"id": "c", "family": "rain_chain", "form": "cup", "place": where}]
    models = {"c": record}
    for iid, rec, plc in extra:
        items.append({"id": iid, "family": "table", "form": "box", "place": plc})
        models[iid] = rec
    out = solver.resolve({"items": items}, room(), models)
    assert out["ok"], out["errors"]
    item = next(i for i in out["items"] if i["id"] == "c")
    box = record["bbox_cm"]
    z = item["position_cm"][2]
    return z + box["max"][2], z + box["min"][2], item


class DeclaredEaveHangTest(unittest.TestCase):
    def test_solver_copies_are_identical(self):
        a, b = ((ROOT / p).read_bytes() for p in SOLVERS)
        self.assertEqual(a, b)

    def test_only_eave_contracts_declare_a_hanging_clearance(self):
        flagged = []
        for file in sorted(CONTRACTS.glob("INT-B-*.json")):
            entry, meta = descriptor(file.stem.split("-")[-1])
            if KEY in meta:
                flagged.append(file.stem)
                self.assertEqual(entry["metadata"]["mount"], "eave")
                self.assertEqual(meta["mount"], "host")
                self.assertEqual(meta[KEY], entry["metadata"]["clearance_cm"]["下方"])
            elif entry["metadata"]["mount"] == "eave":
                self.fail(f"{file.stem} is eave-mounted but declares no hanging clearance")
        self.assertEqual(flagged, ["INT-B-425", "INT-B-445"])

    def test_rain_chain_descriptor(self):
        _, meta = descriptor(445)
        self.assertEqual(meta["mount"], "host")
        self.assertEqual(meta[KEY], 25.0)
        self.assertEqual(meta["bbox_cm"]["max"][2], 0)
        self.assertEqual(meta["bbox_cm"]["min"][2], -210.0)

    def test_zone_placement_hangs_above_the_floor_for_every_height(self):
        entry, meta = descriptor(445)
        spec = entry["contract"]["params"]["height_cm"]
        checked = 0
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_z{index}")
            for level in ("minimum", "default", "maximum"):
                h = spec[level]
                for at in ("center", "wall_side", "corner_ne"):
                    top, bottom, item = place(solver, model(meta, h), {"zone": "garden", "at": at})
                    self.assertAlmostEqual(top, h + 25.0, places=6)
                    self.assertAlmostEqual(bottom, 25.0, places=6)
                    self.assertIn("hanging top at", item["basis"])
                    checked += 1
        self.assertEqual(checked, 2 * 3 * 3)

    def test_default_rain_chain_top_at_235(self):
        _, meta = descriptor(445)
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_d{index}")
            top, bottom, item = place(solver, model(meta), {"zone": "garden"})
            self.assertAlmostEqual(top, 235.0, places=6)
            self.assertAlmostEqual(bottom, 25.0, places=6)
            self.assertAlmostEqual(item["position_cm"][2], 235.0, places=6)

    def test_gutter_hangs_with_its_own_clearance(self):
        _, meta = descriptor(425)
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_g{index}")
            top, bottom, _ = place(solver, model(meta), {"zone": "garden"})
            self.assertAlmostEqual(bottom, 30.0, places=6)
            self.assertAlmostEqual(top, 41.0, places=6)

    def test_wall_and_relative_placement_also_hang(self):
        _, meta = descriptor(445)
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_w{index}")
            top, bottom, _ = place(solver, model(meta), {"wall": "w1"})
            self.assertAlmostEqual(top, 235.0, places=6)
            top, bottom, _ = place(solver, model(meta), {"relative_to": "t", "side": "left"},
                                   [("t", floor_box(), {"zone": "garden"})])
            self.assertAlmostEqual(bottom, 25.0, places=6)

    def test_explicit_scene_height_still_wins(self):
        _, meta = descriptor(445)
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_o{index}")
            top, bottom, item = place(solver, model(meta), {"zone": "garden", "height_cm": 262})
            self.assertAlmostEqual(top, 262.0, places=6)
            self.assertAlmostEqual(bottom, 52.0, places=6)
            top, _, _ = place(solver, model(meta), {"wall": "w2", "height_cm": 240})
            self.assertAlmostEqual(top, 240.0, places=6)

    def test_host_attachment_is_unchanged(self):
        _, meta = descriptor(445)
        plain = {k: v for k, v in meta.items() if k != KEY}
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_a{index}")
            host = [("t", floor_box(), {"zone": "garden"})]
            declared = place(solver, model(meta), {"attach_to": "t"}, host)
            previous = place(solver, model(plain), {"attach_to": "t"}, host)
            self.assertEqual(declared[2]["position_cm"], previous[2]["position_cm"])
            self.assertAlmostEqual(declared[0], 75.0, places=6)
            on = place(solver, model(meta), {"on": "t"}, host)
            on_plain = place(solver, model(plain), {"on": "t"}, host)
            self.assertEqual(on[2]["position_cm"], on_plain[2]["position_cm"])

    def test_items_without_the_declaration_keep_previous_placement(self):
        _, meta = descriptor(445)
        plain = {k: v for k, v in meta.items() if k != KEY}
        for index, path in enumerate(SOLVERS):
            solver = load(path, f"relations_eave_p{index}")
            for where in ({"zone": "garden"}, {"zone": "garden", "height_cm": 262}, {"wall": "w0"}):
                _, _, item = place(solver, model(plain), where)
                self.assertEqual(item["position_cm"][2], 0)
                self.assertNotIn("hanging top", item["basis"])
            # A declaration on a non-host mount is ignored.
            wall_meta = dict(meta, mount="wall")
            _, _, item = place(solver, model(wall_meta), {"zone": "garden"})
            self.assertAlmostEqual(item["position_cm"][2], 150 - 210 / 2, places=6)


if __name__ == "__main__":
    unittest.main()
