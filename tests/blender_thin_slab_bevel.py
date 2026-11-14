"""Blender regression: thin slabs with an oversized bevel must not collapse (QA180 washing_machine).

Run with Blender -b -t 1 under the shared lock; no assets are written.
"""
from pathlib import Path
import sys
import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from interior_engine.catalog.modeling import root, cube

parent = root("thin_slab_regression")
# 0.4 cm thick plate with a 2 mm bevel used to evaluate to zero-area triangles.
plate = cube(parent, "thin_plate", (10, 6, .4), (0, 0, 0), "metal_light", 2, 3)
thick = cube(parent, "thick_block", (10, 6, 4), (0, 3, 0), "metal_light", 2, 3)
dg = bpy.context.evaluated_depsgraph_get()
for ob, want_clamp in ((plate, True), (thick, False)):
    me = ob.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bad = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    bm.free()
    assert bad == 0, (ob.name, bad)
    width = ob.modifiers["real_edge_radius"].width
    assert (width <= .0016 * 1.0001) if want_clamp else abs(width - .002) < 1e-9, (ob.name, width)
print("THIN_SLAB_BEVEL_REGRESSION_OK", flush=True)
