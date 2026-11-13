"""QA34: the shared turned-vessel section must never fold back on itself.

vessel_profile() is pure geometry, but its module imports bpy/mathutils; those are stubbed only for
the import (and removed again) so this runs without Blender. Regression for candle/tealight: the
inside wall ran down to z=0.971 cm, then stepped back up to the fillet start at 1.0 cm, creating a
0.29 mm reversed sliver (192 opposed corner normals in the exported votive).
"""
import importlib
import math
import pathlib
import sys
import types
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load():
    """Import the repo-root interior_engine in isolation: other tests put cloud/ on sys.path, whose
    own interior_engine package would shadow it. Everything touched is restored afterwards."""
    added = []
    for name in ("bpy", "mathutils", "bmesh"):
        if name not in sys.modules:
            sys.modules[name] = types.ModuleType(name)
            added.append(name)
    if "mathutils" in added:
        for attr in ("Vector", "Matrix", "Euler", "Quaternion"):
            setattr(sys.modules["mathutils"], attr, object)
    saved = {k: sys.modules.pop(k) for k in list(sys.modules) if k == "interior_engine" or k.startswith("interior_engine.")}
    old_path = list(sys.path)
    sys.path.insert(0, str(ROOT))
    try:
        return importlib.import_module("interior_engine.catalog.items._decor")
    finally:
        sys.path[:] = old_path
        for k in [k for k in sys.modules if k == "interior_engine" or k.startswith("interior_engine.")]:
            sys.modules.pop(k)
        sys.modules.update(saved)
        for name in added:
            sys.modules.pop(name, None)


DECOR = _load()

# Tealight votive outer section at the QA34 baseline params (holder_diameter 5.95, holder_height 7),
# i.e. lamp._round([(Rv*.94,0),(Rv,Hv*.12),(Rv,Hv*.8),(Rv*.97,Hv)], .6) evaluated once.
TEALIGHT_OUTER = [(2.7965, 0.0), (2.8939, 0.4580), (2.9391, 0.7142), (2.9659, 0.9707), (2.975, 1.2298),
                  (2.975, 5.6), (2.8857, 7.0)]


def inside_run(prof):
    """Points from the lip's inner end down to the inner floor centre."""
    top = max(range(len(prof)), key=lambda i: prof[i][1])
    return prof[top:]


class VesselProfileTest(unittest.TestCase):
    def assert_no_fold(self, prof):
        run = inside_run(prof)
        # after the rounded lip the inside wall must only go down (or stay level) to the floor centre
        start = next(i for i in range(1, len(run)) if run[i][1] < run[i - 1][1] - 1e-9)
        for (r0, z0), (r1, z1) in zip(run[start:], run[start + 1:]):
            self.assertLessEqual(z1, z0 + 1e-9, "inside wall steps back up: %r -> %r" % ((r0, z0), (r1, z1)))

    def test_tealight_votive_has_no_fold(self):
        prof = DECOR.vessel_profile(TEALIGHT_OUTER, .3, .7, .2, .6)
        self.assert_no_fold(prof)
        self.assertNotIn(round(0.9707, 4), [round(z, 4) for r, z in inside_run(prof)])

    def test_profiles_without_point_in_band_are_unchanged(self):
        outer = [(3.0, 0.0), (3.2, 2.0), (3.2, 6.0), (3.0, 8.0)]
        prof = DECOR.vessel_profile(outer, .4, .8)
        self.assertEqual([round(z, 6) for _, z in inside_run(prof)][-5:], [6.0, 2.0, 1.1, 0.8, 0.8])

    def test_no_fold_over_many_sections(self):
        for k in range(200):
            n = 3 + k % 6
            h = 4 + (k * 7) % 20
            outer = [(2 + .3 * math.sin(k + i), h * i / (n - 1) * (1 - .02 * (i == 0))) for i in range(n)]
            outer[0] = (outer[0][0], 0.0)
            for floor_t in (.45, .6, .7, .9, 1.2):
                self.assert_no_fold(DECOR.vessel_profile(outer, .3, floor_t))


if __name__ == "__main__":
    unittest.main()
