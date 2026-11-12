"""Reimport a candidate GLB in Blender and record material/geometry evidence + Cycles renders.

Run only with Blender 5.2.3 -b -t 1 --python ... -- --glb X --out DIR [--label TEXT]

The asset shaders are NOT modified: what renders is exactly what the GLB carries.
Rig mirrors the 2026-11-11 Codex QA (AgX Medium High Contrast, neutral world, 3-point
area lights, fitted orthographic 3/4 camera) so before/after images are comparable,
but at 16:9 960x540 plus a perspective material close-up.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector


def aim(o, p):
    o.rotation_euler = (Vector(p) - o.location).to_track_quat("-Z", "Y").to_euler()


def material_report(mat):
    out = {"name": mat.name, "image_nodes": 0, "base_color_linked": False}
    if not mat.use_nodes:
        return out
    p = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out["image_nodes"] = sum(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes)
    out["images"] = sorted({n.image.name + f" {n.image.size[0]}x{n.image.size[1]}" for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image})
    if p:
        bc = p.inputs["Base Color"]
        out["base_color_linked"] = bc.is_linked
        out["base_color_factor"] = [round(v, 4) for v in bc.default_value]
        out["normal_linked"] = p.inputs["Normal"].is_linked
        for k in ("Metallic", "Roughness", "Transmission Weight", "Sheen Weight", "Anisotropic"):
            if k in p.inputs:
                out[k.lower().replace(" ", "_")] = round(float(p.inputs[k].default_value), 4)
    return out


def mesh_report(ob):
    me = ob.data
    opposed = 0
    try:
        cn = me.corner_normals
        for poly in me.polygons:
            for li in poly.loop_indices:
                if cn[li].vector.dot(poly.normal) < 0:
                    opposed += 1
    except AttributeError:
        opposed = None
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mw = ob.matrix_world
    degenerate = 0
    seen = set()
    dup = 0
    for f in bm.faces:
        a, b, c = (mw @ v.co for v in f.verts)
        if (b - a).cross(c - a).length * 0.5 < 1e-12:
            degenerate += 1
        key = tuple(sorted(tuple(round(x, 7) for x in (mw @ v.co)) for v in f.verts))
        if key in seen:
            dup += 1
        seen.add(key)
    # Topology after welding identical positions (seams split by normals/UVs are not holes).
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    boundary = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    nonmanifold = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    bm.free()
    return {"name": ob.name, "triangles": sum(len(p.vertices) - 2 for p in me.polygons),
            "uv_layers": [u.name for u in me.uv_layers], "degenerate_triangles": degenerate,
            "duplicate_triangles": dup, "opposed_corner_normals": opposed, "welded_boundary_edges": boundary, "welded_nonmanifold_edges": nonmanifold}


def setup_render(sc, w, h, samples):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0
    sc.view_settings.gamma = 1


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--reflect", action="store_true",
                    help="Add off-camera coloured panels so mirrors / glass / metal have something to reflect")
    ap.add_argument("--detail", action="append", default=[],
                    help="NAME[@x,y,z]: 30 cm shot of the parts whose mesh name contains NAME, viewed from direction x,y,z")
    ns = ap.parse_args(args)
    glb = Path(ns.glb).resolve()
    out = Path(ns.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    mats = sorted({s.material for o in obs for s in o.material_slots if s.material}, key=lambda m: m.name)
    item_json = glb.parent / "item.json"
    meta = json.loads(item_json.read_text(encoding="utf-8")) if item_json.is_file() else {}
    meshes = [mesh_report(o) for o in sorted(obs, key=lambda o: o.name)]
    size_cm = [round((hi[i] - lo[i]) * 100, 3) for i in range(3)]
    report = {
        "glb": str(glb), "sha256": hashlib.sha256(glb.read_bytes()).hexdigest(),
        "blender_version": bpy.app.version_string,
        "vertex_bbox_cm": {"min": [round(v * 100, 3) for v in lo], "max": [round(v * 100, 3) for v in hi], "size": size_cm},
        "metadata_bbox_cm": meta.get("bbox_cm"),
        "max_bbox_error_cm": (max(abs(size_cm[i] - meta["bbox_cm"]["size"][i]) for i in range(3)) if meta.get("bbox_cm") else None),
        "materials": [material_report(m) for m in mats],
        "meshes": meshes,
        "totals": {k: sum(m[k] for m in meshes) for k in ("triangles", "degenerate_triangles", "duplicate_triangles", "opposed_corner_normals", "welded_boundary_edges", "welded_nonmanifold_edges")},
        "all_meshes_have_uv": all(m["uv_layers"] for m in meshes),
        "white_untextured_materials": [m["name"] for m in (material_report(x) for x in mats)
                                       if not m["base_color_linked"] and m.get("base_color_factor", [1, 1, 1])[:3] == [1.0, 1.0, 1.0]
                                       and m.get("transmission_weight", 0) < 0.5],
    }
    sc = bpy.context.scene
    setup_render(sc, 960, 540, ns.samples)
    sc.world = bpy.data.worlds.new("QA neutral world")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (.65, .65, .65, 1)
    bg.inputs["Strength"].default_value = .35
    mid = [(lo[i] + hi[i]) / 2 for i in range(3)]
    extent = max(hi[i] - lo[i] for i in range(3))
    bpy.ops.mesh.primitive_plane_add(size=max(2, extent * 8), location=(mid[0], mid[1], lo[2] - .002))
    floor = bpy.context.object
    fm = bpy.data.materials.new("QA neutral floor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.2, .2, .2, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .85
    floor.data.materials.append(fm)
    if ns.reflect:
        # Five coloured columns behind the camera (out of frame): a mirror should show them sharply,
        # glass should refract them, brushed metal should smear them. Visual-standard palette.
        cols = ["#B86F50", "#89947B", "#C99B68", "#4D5866", "#F3EDE2"]
        for k, hexc in enumerate(cols):
            h = hexc.lstrip("#")
            lin = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
            bpy.ops.mesh.primitive_cube_add(size=1, location=(mid[0] + extent * (-2 + k), mid[1] - extent * 3.2, mid[2]))
            c = bpy.context.object
            c.scale = (extent * .9, extent * .2, extent * 3)
            cm = bpy.data.materials.new("QA reflect " + hexc)
            cm.use_nodes = True
            cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin, 1)
            cm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7
            c.data.materials.append(cm)
        report["reflect_targets"] = cols
    for name, delta, power in [("Key", (-2, -3, 4), 450), ("Fill", (3, -1, 2), 200), ("Rim", (0, 3, 3), 350)]:
        bpy.ops.object.light_add(type="AREA", location=tuple(mid[i] + extent * delta[i] for i in range(3)))
        light = bpy.context.object
        light.data.energy = power * extent * extent
        light.data.shape = "DISK"
        light.data.size = extent * 2
        aim(light, mid)
    bpy.ops.object.camera_add(location=(mid[0] + extent * 1.4, mid[1] - extent * 1.8, mid[2] + extent * 1.05))
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    aim(cam, mid)
    sc.camera = cam
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    proj = [inv @ p for p in pts[:: max(1, len(pts) // 20000)]]
    pw = max(p.x for p in proj) - min(p.x for p in proj)
    ph = max(p.y for p in proj) - min(p.y for p in proj)
    cam.data.ortho_scale = max(pw, ph * 960 / 540) * 1.18
    sc.render.filepath = str(out / "reimport_cycles.png")
    bpy.ops.render.render(write_still=True)
    # Material close-up: perspective 60 mm lens on the largest front/top region.
    cam.data.type = "PERSP"
    cam.data.lens = 60
    target = Vector((mid[0], mid[1], lo[2] + (hi[2] - lo[2]) * .62))
    cam.location = target + Vector((extent * .55, -extent * .85, extent * .40))
    aim(cam, target)
    sc.render.filepath = str(out / "reimport_closeup.png")
    bpy.ops.render.render(write_still=True)
    # Material shot at a fixed physical distance (~45 cm, 60 mm): the size-relative close-up is
    # metres away on large items (rugs, beds) and cannot show mm-scale weave/pile/grain.
    hit_dir = Vector((.55, -.85, .40)).normalized()
    top_z = hi[2] if (hi[2] - lo[2]) < .25 * extent else lo[2] + (hi[2] - lo[2]) * .62
    target = Vector((mid[0], mid[1], top_z))
    # Aim at a real asset surface: open furniture (tables, frames) has nothing at its bbox centre,
    # so cast rays toward a few candidate points and focus on the first asset surface hit.
    deps = bpy.context.evaluated_depsgraph_get()
    asset = set(obs)
    for fz in ([top_z] + [lo[2] + (hi[2] - lo[2]) * f for f in (.98, .9, .75, .5, .3)]):
        cand = Vector((mid[0], mid[1], fz))
        org = cand + hit_dir * (extent * 3 + 1)
        ok, loc, _n, _i, hob, _m = sc.ray_cast(deps, org, (cand - org).normalized())
        if ok and hob is not None and hob.original in asset:
            target = loc
            report["material_shot_target"] = {"object": hob.original.name, "point_m": [round(v, 4) for v in loc]}
            break
    cam.location = target + hit_dir * .45
    aim(cam, target)
    sc.render.filepath = str(out / "reimport_material.png")
    bpy.ops.render.render(write_still=True)
    # Detail shots of small hardware (hinges, pins, end caps) that the size-relative views cannot resolve.
    details = []
    for k, spec in enumerate(ns.detail):
        key, _, dv = spec.partition("@")
        hits = [o for o in obs if key in o.name]
        if not hits:
            details.append({"key": key, "found": 0}); continue
        hp = [o.matrix_world @ v.co for o in hits for v in o.data.vertices]
        c = Vector([(min(p[i] for p in hp) + max(p[i] for p in hp)) / 2 for i in range(3)])
        d = Vector([float(x) for x in dv.split(",")]) if dv else Vector((.45, -.85, .25))
        cam.location = c + d.normalized() * .30
        aim(cam, c)
        fn = "reimport_detail_%d.png" % k
        sc.render.filepath = str(out / fn)
        bpy.ops.render.render(write_still=True)
        details.append({"key": key, "found": len(hits), "image": fn, "target_m": [round(v, 4) for v in c]})
    report["detail_shots"] = details
    report["renders"] = {"overview": "reimport_cycles.png", "closeup": "reimport_closeup.png", "material_45cm": "reimport_material.png", "engine": "CYCLES",
                         "resolution": [960, 540], "samples": ns.samples, "denoising": True, "threads": 1,
                         "look": sc.view_settings.look, "asset_materials_modified": False}
    (out / "reimport_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("REIMPORT_RENDER_OK " + json.dumps(report["totals"]), flush=True)


if __name__ == "__main__":
    main()
