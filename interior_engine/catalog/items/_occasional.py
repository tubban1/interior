"""Shared helpers for the coffee_table, side_table and rug families (private module: the registry
skips names starting with "_", so it registers nothing).

All inputs are centimetres; Blender vertices are metres. No random numbers: output is deterministic.
"""
import math
import bpy
from interior_engine.catalog.modeling import attach
from interior_engine.materials.pbr import create

TOPS = ["oak", "walnut", "dark_wood", "travertine", "lacquer_cream"]
WOODS = ("oak", "walnut", "dark_wood")


def frame_for(top, frame):
    """Resolve the 'frame' choice: match_top -> same wood (stone / lacquer tops -> oak)."""
    if frame == "match_top":
        return top if top in WOODS else "oak"
    return frame


def outline_rrect(w, d, r, seg=8):
    """Closed rounded-rectangle outline (x, y) in cm, counter-clockwise, centred on 0."""
    r = max(0.0, min(r, w / 2 - .01, d / 2 - .01))
    if r < .05:
        return [(w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2)]
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -d / 2 + r, -90), (w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _finish(ob, mat, bevel_mm, segments=3):
    if bevel_mm:
        bv = ob.modifiers.new("real_edge_radius", "BEVEL"); bv.width = bevel_mm / 1000; bv.segments = segments
        bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(35)
        ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    ob.data.materials.append(create(mat))
    return ob


def slab(o, part, outline, z0, z1, mat, bevel_mm=3.0, offset=(0, 0)):
    """Vertical extrusion of a closed (x,y) outline from z0 to z1 (cm). Bevel limited by angle,
    so only the real silhouette edges get the 1-4 mm radius (not the arc facets)."""
    n = len(outline); ox, oy = offset
    verts = [((x + ox) / 100, (y + oy) / 100, z0 / 100) for x, y in outline] + [((x + ox) / 100, (y + oy) / 100, z1 / 100) for x, y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(part); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    return _finish(ob, mat, bevel_mm)


def sweep_closed(o, part, outline, z, radius, mat, ring_seg=10, squash=1.0):
    """Closed tube (binding / hem) of `radius` cm swept along a closed (x,y) outline at height z.
    squash < 1 flattens the section vertically (a stitched rug binding is wider than tall)."""
    n = len(outline); verts = []; faces = []
    for i, (x, y) in enumerate(outline):
        px, py = outline[i - 1]; nx, ny = outline[(i + 1) % n]
        tx, ty = nx - px, ny - py; L = math.hypot(tx, ty) or 1.0
        ex, ey = ty / L, -tx / L   # outward normal for a counter-clockwise outline
        for k in range(ring_seg):
            a = 2 * math.pi * k / ring_seg
            c, s = math.cos(a) * radius, math.sin(a) * radius * squash
            verts.append(((x + ex * c) / 100, (y + ey * c) / 100, (z + s) / 100))
    for i in range(n):
        j = (i + 1) % n
        for k in range(ring_seg):
            kk = (k + 1) % ring_seg
            faces.append((i * ring_seg + k, j * ring_seg + k, j * ring_seg + kk, i * ring_seg + kk))
    me = bpy.data.meshes.new(part); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    ob.data.materials.append(create(mat))
    return ob


def surface(name, kind, z, size, center, load, shape="rect", clear=None):
    s = {"name": name, "kind": kind, "shape": shape, "max_load_kg": load, "surface_height_cm": round(z, 2),
         "size_cm": [round(size[0], 2), round(size[1], 2)], "center_cm": [round(c, 2) for c in center]}
    if clear is not None:
        s["clear_height_cm"] = round(clear, 2)
    return s
