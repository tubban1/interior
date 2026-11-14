"""Blender-side regression for the automatic metric UV and glTF anisotropy policy.

Run with Blender -b -t 1 under the shared lock. No model assets are written.
"""
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.modeling import root, cube
from interior_engine.export.gltf_materials import (
    _turned_profile, _wrap_angles, box_uv, prepare_item_for_gltf,
)

parent = root("uv_regression")
vessel = lathe(parent, "vessel", [(0, 0), (5, 0), (6, 2), (6, 7), (4, 9), (0, 9)],
               "ceramic", 32)
bpy.context.view_layer.update()
assert _turned_profile([v.co for v in vessel.data.vertices]) is not None
profile = [v.co for v in vessel.data.vertices if v.co.y >= -1e-8]
assert _turned_profile(profile) is None, "partial revolution must keep the fallback"
box_uv(vessel, {0: .25})
uv = vessel.data.uv_layers.active
expected_step = 2 / 32  # 0.377 m circumference snaps to two 0.25 m tiles
side_quads = [p for p in vessel.data.polygons if len(p.vertices) == 4]
assert len(side_quads) == 96
for face in side_quads:
    coords = [uv.data[i].uv for i in face.loop_indices]
    span = max(co.x for co in coords) - min(co.x for co in coords)
    assert math.isclose(span, expected_step, abs_tol=1e-6), span
    assert max(co.y for co in coords) > min(co.y for co in coords)
assert abs(_wrap_angles([math.pi-.01, -math.pi+.01])[1] - (math.pi+.01)) < 1e-6

part = cube(parent, "brass_part", (15, 10, 1), (0, 0, 0), "brass")
bpy.context.view_layer.update()
assert _turned_profile([v.co for v in part.data.vertices]) is None
result = prepare_item_for_gltf(parent, px=64, samples=1)
brass = next(m for m in result["materials"] if m["material"] == "Interior/brass")
assert brass["anisotropy_source"] > .7 and brass["anisotropy_export"] == 0
assert brass["normal"] and brass["base_color"].startswith("texture")
print("SHARED_MATERIALS_BLENDER_REGRESSION_OK", flush=True)
