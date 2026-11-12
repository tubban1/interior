"""task23 P3: find z-fighting between separate parts of one GLB (Blender 5.2.3 -b -t 1).

Two faces from different mesh objects that lie in the same axis-aligned plane, face the same way and
overlap in area render as flickering/black patches in Cycles and EEVEE (QA ns26-004 console shelf).
The existing reimport check only finds opposed corners inside one mesh, so this class was invisible.
Opposite-facing coincident faces (one part resting on another) are contact, not reported.

  blender -b -t 1 --factory-startup --python tools/component_factory/coplanar_scan.py -- --out F.json GLB...
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

import bpy

PLANE_TOL_M = 2e-5      # 0.02 mm: same plane after glTF float round trip
MIN_OVERLAP_M2 = 1e-6   # 1 mm^2


def faces(ob):
    mw = ob.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    for p in ob.data.polygons:
        n = (nm @ p.normal).normalized()
        axis = max(range(3), key=lambda i: abs(n[i]))
        if abs(n[axis]) < 0.9999:
            continue  # axis-aligned faces only: that is where box parts collide
        pts = [mw @ ob.data.vertices[v].co for v in p.vertices]
        u, v = [i for i in range(3) if i != axis]
        yield (axis, 1 if n[axis] > 0 else -1, sum(q[axis] for q in pts) / len(pts),
               (min(q[u] for q in pts), max(q[u] for q in pts), min(q[v] for q in pts), max(q[v] for q in pts)),
               p.area if ob.matrix_world.is_identity else None)


def scan(glb: pathlib.Path) -> dict:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    buckets = collections.defaultdict(list)
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        for axis, sign, off, box, _ in faces(ob):
            buckets[(axis, sign, round(off / PLANE_TOL_M))].append((ob.name, off, box))
    pairs = collections.defaultdict(float)
    for items in buckets.values():
        for i in range(len(items)):
            a = items[i]
            for b in items[i + 1:]:
                if a[0] == b[0] or abs(a[1] - b[1]) > PLANE_TOL_M:
                    continue
                du = min(a[2][1], b[2][1]) - max(a[2][0], b[2][0])
                dv = min(a[2][3], b[2][3]) - max(a[2][2], b[2][2])
                if du > 0 and dv > 0:
                    pairs[tuple(sorted((a[0], b[0])))] += du * dv
    hits = [{"parts": list(k), "overlap_cm2": round(v * 1e4, 3)} for k, v in sorted(pairs.items())
            if v >= MIN_OVERLAP_M2]
    return {"glb": str(glb), "coplanar_pairs": hits, "ok": not hits}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("glbs", nargs="+")
    ns = ap.parse_args(argv)
    res = [scan(pathlib.Path(g)) for g in ns.glbs]
    pathlib.Path(ns.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print("COPLANAR_SCAN " + json.dumps({"glbs": len(res), "with_pairs": sum(not r["ok"] for r in res)}), flush=True)


if __name__ == "__main__":
    main()
