"""task23 P1: every material a catalog item can request must resolve in interior_engine.materials.pbr.

Static (no Blender): the palette literal in pbr.create() is read with ast, and every catalog
`choice(...)` enum or module-level string tuple that names at least one material must name only
known materials (plus the explicit sentinels below). This is what failed in the 2026-11-12 QA
("Unknown material: stone_light / marble_white / metal_light"). The full min/default/max/enum
generation sweep runs in Blender: tools/component_factory/param_sweep.py.
"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ITEMS = ROOT / "interior_engine" / "catalog" / "items"
SENTINELS = {"none", "match_top"}


def palette():
    tree = ast.parse((ROOT / "interior_engine" / "materials" / "pbr.py").read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "palette":
            return {ast.literal_eval(k): ast.literal_eval(v) for k, v in zip(n.value.keys, n.value.values)}
    raise AssertionError("palette literal not found in pbr.create")


def string_groups(path):
    """(label, values) for choice() enums and UPPER_CASE string tuples in one item module."""
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    consts = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            try:
                consts[n.targets[0].id] = ast.literal_eval(n.value)
            except Exception:
                pass
    for name, v in consts.items():
        if name.isupper() and isinstance(v, (tuple, list)) and v and all(isinstance(x, str) for x in v):
            yield name, list(v)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "choice" and len(n.args) >= 2:
            a = n.args[1]
            try:
                vals = ast.literal_eval(a)
            except Exception:
                vals = consts.get(getattr(a, "id", None))
            if isinstance(vals, (tuple, list)) and all(isinstance(x, str) for x in vals):
                yield "choice(%s)" % ast.unparse(a)[:40], list(vals) + [ast.literal_eval(n.args[0])] \
                    if isinstance(n.args[0], ast.Constant) else list(vals)


class MaterialRegistryTest(unittest.TestCase):
    def test_qa_reported_names_exist(self):
        pal = palette()
        for name in ("stone_light", "marble_white", "metal_light", "concrete"):
            self.assertIn(name, pal)
            colour, rough, metal = pal[name]
            self.assertRegex(colour, r"^#[0-9A-F]{6}$")
            self.assertTrue(0 <= rough <= 1 and metal in (0, 1))

    def test_every_declared_material_resolves(self):
        pal = palette()
        bad = []
        for f in sorted(ITEMS.glob("*.py")):
            for label, vals in string_groups(f):
                if not any(v in pal for v in vals):
                    continue  # not a material list (forms, states, styles)
                miss = sorted(set(v for v in vals if v not in pal and v not in SENTINELS))
                if miss:
                    bad.append("%s %s -> %s" % (f.name, label, miss))
        self.assertEqual(bad, [])

    def test_generic_material_tables_complete(self):
        """Every palette entry rendered by the generic noise branch has scale/colours/bump."""
        src = (ROOT / "interior_engine" / "materials" / "pbr.py").read_text(encoding="utf-8")
        for name in ("metal_light", "stone_light", "concrete"):
            self.assertGreaterEqual(src.count('"%s":' % name), 4, name)  # palette+scale+colours+bump


if __name__ == "__main__":
    unittest.main()
