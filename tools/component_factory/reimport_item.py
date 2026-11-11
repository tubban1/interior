"""Headless Blender GLB round-trip check for one individually generated item.

Run only with Blender 5.2.3 -b -t 1 --python ... -- --glb X --result Y.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--glb", required=True)
    parser.add_argument("--result", required=True)
    ns = parser.parse_args(args)
    path = Path(ns.glb).resolve()
    if not path.is_file():
        raise ValueError("GLB file missing")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    mesh_objects = [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]
    if not mesh_objects:
        raise ValueError("No mesh imported")
    vertices = [ob.matrix_world @ Vector(corner) for ob in mesh_objects for corner in ob.bound_box]
    if not vertices or not all(math.isfinite(value) for vec in vertices for value in vec):
        raise ValueError("GLB has invalid/nonfinite bounds")
    sizes = [max(pt[i] for pt in vertices) - min(pt[i] for pt in vertices) for i in range(3)]
    if not all(0 < size < 1000 for size in sizes):
        raise ValueError("Invalid imported 3D extents (meters): " + repr(sizes))
    report = {
        "ok": True,
        "sha256": sha256_file(path),
        "blender_version": bpy.app.version_string,
        "mesh_objects": len(mesh_objects),
        "imported_object_count": len(bpy.context.scene.objects),
        "dimensions_m": [round(size, 5) for size in sizes],
    }
    dest = Path(ns.result)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print("COMPONENT_REIMPORT_OK " + json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
