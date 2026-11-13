#!/usr/bin/env python3
"""Blender-free regression test for the three 2026-11-13 Mac P1 footprint defects.

bpy/mathutils are stubbed; the item modules' primitive constructors are replaced by recorders
that compute an analytic AABB (cube/soft: centre +- size/2; cylinder: axis-aware disc; poly tube:
cap/joint discs perpendicular to the segment direction). Bevels only shrink a box, so the AABB is
an upper bound for boxes and exact for the tube discs. This is NOT a substitute for a Blender
build + GLB measurement (see tools/check_p1_runs.py) or visual review.
Run: python3 -m unittest discover -s tests -p test_p1_footprints.py   (from repo root)"""
import importlib, math, sys, types, unittest, subprocess
from pathlib import Path
from unittest import mock
import os
ROOT = Path(os.environ.get("INTERIOR_ROOT") or Path(__file__).resolve().parents[1])
sys.path.insert(0, str(ROOT))
if os.environ.get("INTERIOR_P1_ISOLATED") == "1":
    for name in ("bpy", "mathutils", "bmesh"):
        sys.modules.setdefault(name, mock.MagicMock())

class Rec:
    def __init__(self): self.parts = {}
    def _add(self, name, lo, hi): self.parts[name] = (lo, hi)
    def root(self, name): return types.SimpleNamespace(name=name)
    def cube(self, parent, part, size, center, material, *a, **k):
        self._add(part, [c - s / 2 for c, s in zip(center, size)], [c + s / 2 for c, s in zip(center, size)])
    soft = cube
    def cylinder(self, parent, part, r, depth, center, material, *a, **k):
        rec = self
        class Obj:
            def __init__(s): s.rotation_euler = [0.0, 0.0, 0.0]
            def bounds(s):
                rx = s.rotation_euler[0]
                # z-axis cylinder optionally rotated about X by rx
                ext = [r, abs(r * math.cos(rx)) + abs(depth / 2 * math.sin(rx)), abs(depth / 2 * math.cos(rx)) + abs(r * math.sin(rx))]
                return [c - e for c, e in zip(center, ext)], [c + e for c, e in zip(center, ext)]
        o = Obj(); self.parts[part] = o; return o
    def line(self, parent, part, pts, radius_mm, material):
        r = radius_mm / 10.0; lo = [math.inf] * 3; hi = [-math.inf] * 3
        for i, p in enumerate(pts):
            dirs = []
            if i > 0: dirs.append([a - b for a, b in zip(p, pts[i - 1])])
            if i < len(pts) - 1: dirs.append([b - a for a, b in zip(p, pts[i + 1])])
            for d in dirs:
                n = math.sqrt(sum(x * x for x in d)); d = [x / n for x in d]
                for k in range(3):
                    e = r * math.sqrt(max(0.0, 1 - d[k] ** 2))
                    lo[k] = min(lo[k], p[k] - e); hi[k] = max(hi[k], p[k] + e)
        self._add(part, lo, hi)
    def bbox(self):
        lo = [math.inf] * 3; hi = [-math.inf] * 3
        for v in self.parts.values():
            a, b = v.bounds() if hasattr(v, "bounds") else v
            lo = [min(x, y) for x, y in zip(lo, a)]; hi = [max(x, y) for x, y in zip(hi, b)]
        return lo, hi

def build(module, form_index=0, overrides=None):
    mod = importlib.import_module("interior_engine.catalog.items." + module)
    captured = {}
    mod.install(lambda fam, form, fn, params, md, rel, **k: captured.update(fn=fn, params=params, md=md))
    defaults = {k: getattr(v, "default", None) for k, v in captured["params"].items()}
    if any(v is None for v in defaults.values()):
        defaults = {k: (v["default"] if isinstance(v, dict) else v.default) for k, v in captured["params"].items()}
    defaults.update(overrides or {})
    rec = Rec(); dyn = {}
    with mock.patch.multiple(mod, root=rec.root, cube=rec.cube, cylinder=rec.cylinder, create=True), \
         mock.patch.object(mod, "set_dynamic", lambda o, **m: dyn.update(m)):
        for n in ("soft", "line"):
            if hasattr(mod, n): setattr(mod, n, getattr(rec, n))
        captured["fn"](defaults)
    importlib.reload(mod)
    lo, hi = rec.bbox()
    return defaults, lo, hi, captured["md"], dyn, captured["params"]

class P1Footprints(unittest.TestCase):
    def run_isolated_or_continue(self):
        """Do not mutate shared CI test sys.modules; cloud has same package name."""
        if os.environ.get("INTERIOR_P1_ISOLATED") == "1":
            return True
        method = self._testMethodName
        env = dict(os.environ, INTERIOR_P1_ISOLATED="1")
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "P1Footprints." + method],
            cwd=str(ROOT), env=env, text=True, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + "\n" + result.stderr)
        return False
    def check_md(self, md, lo, hi, tol):
        self.assertLessEqual(hi[2], md["bbox_cm"]["max"][2] + tol)  # z max is the nominal height
        for k in range(2):
            self.assertAlmostEqual(md["bbox_cm"]["min"][k], lo[k], delta=tol)
            self.assertAlmostEqual(md["bbox_cm"]["max"][k], hi[k], delta=tol)

    def test_hammock_span_is_widest_ground_footprint_and_on_floor(self):
        if not self.run_isolated_or_continue(): return
        for span in (145, 165, 195):
            p, lo, hi, md, _, _ = build("hammock_chair", overrides={"span": span})
            widest = max(hi[0] - lo[0], hi[1] - lo[1])
            self.assertAlmostEqual(widest, span, delta=0.5, msg=f"span={span}")
            self.assertGreaterEqual(lo[2], -1e-6, f"span={span}: geometry below floor {lo[2]:.3f}")
        p, lo, hi, md, _, _ = build("hammock_chair")
        self.check_md(md, lo, hi, 0.6)

    def test_breakfast_nook_footprint_matches_width_depth(self):
        if not self.run_isolated_or_continue(): return
        for w, d in ((190, 145), (225, 165), (275, 205)):
            p, lo, hi, md, dyn, _ = build("breakfast_nook", overrides={"width": w, "depth": d})
            self.assertAlmostEqual(hi[0] - lo[0], w, delta=0.5); self.assertAlmostEqual(hi[1] - lo[1], d, delta=0.5)
            self.assertAlmostEqual(lo[0], -w / 2, delta=0.5); self.assertAlmostEqual(lo[1], -d / 2, delta=0.5)
            self.assertGreaterEqual(lo[2], -1e-6)
            seat = next(s for s in dyn["support_surfaces"] if s["name"] == "booth_long")
            self.assertLessEqual(abs(seat["center_cm"][0]) + seat["size_cm"][0] / 2, w / 2)
        p, lo, hi, md, _, _ = build("breakfast_nook")
        self.check_md(md, lo, hi, 0.6)

    def test_serving_cart_outside_depth_and_width(self):
        if not self.run_isolated_or_continue(): return
        for w, d in ((60, 36), (70, 43), (88, 54)):
            p, lo, hi, md, dyn, _ = build("serving_cart", overrides={"width": w, "depth": d})
            self.assertAlmostEqual(hi[1] - lo[1], d, delta=0.3, msg=f"depth d={d}")
            self.assertAlmostEqual(lo[0], -w / 2, delta=0.3, msg="left body edge (no handle side)")
            self.assertGreaterEqual(lo[2], -1e-6)
            for s in dyn["support_surfaces"]:
                self.assertLessEqual(s["size_cm"][0], w); self.assertLessEqual(s["size_cm"][1], d)
        p, lo, hi, md, _, _ = build("serving_cart")
        self.check_md(md, lo, hi, 1.5)

if __name__ == "__main__":
    unittest.main(verbosity=2)
