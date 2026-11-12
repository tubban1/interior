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


# task23 P0 (2026-11-12): the earlier check only proved the GLB parses and has finite bounds.
# The QA found GLBs that parse but re-import without UVs and with white/default colours. Now every
# imported material must expose a real base colour (decoded image or explicit factor), every mesh
# that samples an image must carry a UV map, and the re-imported mean colour must match the colour
# recorded at bake time (per channel, sRGB, tolerance JPEG_TOL).
JPEG_TOL = 0.04


def _linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _principled(mat):
    if not mat or not mat.use_nodes:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _image_mean_srgb(img) -> list[float] | None:
    w, h = img.size
    if w == 0 or h == 0:
        return None
    px = img.pixels[:]
    n = len(px) // 4
    step = max(1, n // 4096)
    acc = [0.0, 0.0, 0.0]
    cnt = 0
    for i in range(0, n, step):
        for k in range(3):
            acc[k] += px[i * 4 + k]
        cnt += 1
    return [round(a / cnt, 4) for a in acc]


def material_fidelity(mesh_objects, expect_path) -> dict:
    expected = {}
    if expect_path:
        record = json.loads(Path(expect_path).read_text(encoding="utf-8"))
        for m in (record.get("glb_materials") or {}).get("materials", []):
            if m.get("mean_srgb"):
                expected[m["material"]] = m["mean_srgb"]
    errors, mats = [], {}
    for ob in mesh_objects:
        has_uv = len(ob.data.uv_layers) > 0
        for slot in ob.material_slots:
            mat = slot.material
            if mat is None:
                errors.append(f"{ob.name}: empty material slot")
                continue
            p = _principled(mat)
            if p is None:
                errors.append(f"{mat.name}: no Principled BSDF after import")
                continue
            info = mats.get(mat.name)
            if info is None:
                sock = p.inputs["Base Color"]
                src = sock.links[0].from_node if sock.is_linked else None
                if src is not None and src.type == "TEX_IMAGE" and src.image is not None:
                    mean = _image_mean_srgb(src.image)
                    info = {"base_color": "texture", "image": list(src.image.size), "mean_srgb": mean}
                    if mean is None:
                        errors.append(f"{mat.name}: base colour image did not decode")
                elif src is None:
                    info = {"base_color": "factor",
                            "mean_srgb": [round(_linear_to_srgb(c), 4) for c in sock.default_value[:3]]}
                else:
                    info = {"base_color": "unsupported:" + src.type}
                    errors.append(f"{mat.name}: base colour driven by {src.type}")
                info["normal_map"] = p.inputs["Normal"].is_linked
                info["uses_image"] = any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes)
                info["transmission"] = round(p.inputs["Transmission Weight"].default_value, 3)
                exp = expected.get(mat.name)
                if exp is not None and info.get("mean_srgb") is not None:
                    d = max(abs(a - b) for a, b in zip(info["mean_srgb"], exp))
                    info["expected_mean_srgb"] = exp
                    info["max_channel_error"] = round(d, 4)
                    if d > JPEG_TOL:
                        errors.append(f"{mat.name}: re-imported colour {info['mean_srgb']} != baked {exp}")
                mats[mat.name] = info
            if mats[mat.name].get("uses_image") and not has_uv:
                errors.append(f"{ob.name}: material {mat.name} samples an image but mesh has no UV map")
    missing = sorted(set(expected) - set(mats))
    if missing:
        errors.append("baked materials absent after re-import: " + ", ".join(missing))
    return {"ok": not errors, "errors": errors, "materials": mats,
            "meshes_without_uv": sorted(ob.name for ob in mesh_objects if not ob.data.uv_layers),
            "expected_materials": len(expected), "tolerance_srgb": JPEG_TOL}


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--glb", required=True)
    parser.add_argument("--result", required=True)
    parser.add_argument("--expect", help="item.json whose glb_materials[].mean_srgb the re-import must match")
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
    fidelity = material_fidelity(mesh_objects, ns.expect)
    if not fidelity["ok"]:
        raise ValueError("GLB material fidelity failed: " + "; ".join(fidelity["errors"]))
    report = {
        "ok": True,
        "material_fidelity": fidelity,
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
