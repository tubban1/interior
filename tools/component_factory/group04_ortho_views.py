"""Orthographic front/back/side/top renders of an exported GLB, completing the V3 six-view set.

  blender -b -t 3 --factory-startup --python tools/component_factory/group04_ortho_views.py -- \
      --glb item.glb --out DIR [--samples 16]

The factory qa-render already gives the isometric, close-up and material views of the reimported GLB.
This adds the four axis views from the same exported bytes (front = looking along +Y at the -Y face) and two
framed perspective details of the lower and upper part.
Writes DIR/view_{front,back,side,top,detail_low,detail_top}.png and DIR/ortho_views.json with the GLB SHA-256 and image hashes.
Evidence only: it does not sign visual review.
"""
from __future__ import annotations
import argparse, hashlib, json, math, pathlib, sys
import bpy
from mathutils import Vector

VIEWS = {"front": (0, -1, 0), "back": (0, 1, 0), "side": (1, 0, 0), "top": (0, 0, 1)}


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    ap = argparse.ArgumentParser(); ap.add_argument("--glb", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=16); ns = ap.parse_args(argv)
    out = pathlib.Path(ns.out); out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=ns.glb)
    sc = bpy.context.scene; bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    mid = (lo + hi) / 2; size = hi - lo; reach = max(size) * 3 + 2
    sc.render.engine = "CYCLES"; sc.cycles.samples = ns.samples; sc.cycles.use_denoising = True
    # Adaptive sampling spends the budget on the object instead of the plain background.
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.adaptive_min_samples = 12
    sc.render.resolution_x, sc.render.resolution_y = 960, 720; sc.render.film_transparent = False
    world = bpy.data.worlds.new("ortho_world"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.78, .78, .78, 1); bg.inputs[1].default_value = 1.0
    cam_data = bpy.data.cameras.new("ortho"); cam_data.type = "ORTHO"; cam = bpy.data.objects.new("ortho", cam_data)
    sc.collection.objects.link(cam); sc.camera = cam
    sun_data = bpy.data.lights.new("key", "SUN"); sun_data.energy = 2.5; sun_data.angle = math.radians(12); sun = bpy.data.objects.new("key", sun_data)
    sc.collection.objects.link(sun)
    record = {"glb": str(ns.glb), "glb_sha256": sha(ns.glb), "bbox_cm": [round(v * 100, 3) for v in size], "views": {}}
    for name, d in VIEWS.items():
        direction = Vector(d); cam.location = mid + direction * reach
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y" if name != "top" else "Y").to_euler()
        if name == "top":
            cam.rotation_euler = (0, 0, 0)
        span = {"front": (size[0], size[2]), "back": (size[0], size[2]), "side": (size[1], size[2]), "top": (size[0], size[1])}[name]
        cam_data.ortho_scale = max(span[0], span[1] * 960 / 720) * 1.18 + .02
        cam_data.clip_start = .01; cam_data.clip_end = reach * 2 + 10
        sun.rotation_euler = (direction * .8 + Vector((.35, -.25, 1)) * .6).to_track_quat("Z", "Y").to_euler()
        path = out / f"view_{name}.png"; sc.render.filepath = str(path); bpy.ops.render.render(write_still=True)
        record["views"][name] = {"file": path.name, "sha256": sha(path)}
    # Two framed perspective details (lower and upper part of the object) replace the factory's automatic
    # close-up crops, which for tall or sparse objects can land on empty background.
    cam_data.type = "PERSP"; cam_data.lens = 50; sc.render.resolution_x, sc.render.resolution_y = 1280, 960
    fill_data = bpy.data.lights.new("fill", "SUN"); fill_data.energy = 1.0; fill_data.angle = math.radians(20); sc.cycles.samples = max(ns.samples, 64); fill = bpy.data.objects.new("fill", fill_data)
    sc.collection.objects.link(fill); fill.rotation_euler = Vector((-.6, .8, .5)).to_track_quat("Z", "Y").to_euler()
    sun.rotation_euler = Vector((.5, -.7, .9)).to_track_quat("Z", "Y").to_euler()
    view = Vector((1.0, -1.35, .75)).normalized()
    for name, (z0, z1) in {"detail_low": (0, .45), "detail_top": (.55, 1)}.items():
        target = Vector((mid.x, mid.y, lo.z + size.z * (z0 + z1) / 2))
        extent = max(size.x, size.y, size.z * (z1 - z0), .05)
        dist = extent * 1.25 / (2 * math.tan(cam_data.angle / 2)) + max(size.x, size.y) * .5
        cam.location = target + view * dist; cam.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
        cam_data.clip_start = .005; cam_data.clip_end = dist * 4 + 10
        path = out / f"view_{name}.png"; sc.render.filepath = str(path); bpy.ops.render.render(write_still=True)
        record["views"][name] = {"file": path.name, "sha256": sha(path)}
    (out / "ortho_views.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print("ORTHO_OK", json.dumps(record["views"]))


if __name__ == "__main__":
    main()
