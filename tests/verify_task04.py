"""task04 visual check: cabinets / shelves with non-default params, wall shelves mounted on a wall
(camera slightly below so brackets show), and every metadata.support_surfaces drawn as a thin
translucent plate so its height / size / centre can be checked against the geometry.
Run: blender -b --factory-startup --python tests/verify_task04.py -- <out_dir>"""
import sys, pathlib, json, math
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root, cube
from interior_engine.render.studio import aim, render

OUT = (pathlib.Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else BASE / "output" / "task04" / "verify").resolve()
OUT.mkdir(parents=True, exist_ok=True)

CASES = [  # (family, form, params, (x, y, z) placement in cm)
    ("cabinet", "sideboard", {"width": 150, "layout": "all_doors", "finish": "lacquer_cream", "handle": "knob_brass", "front_style": "flat"}, (-260, 0, 0)),
    ("cabinet", "tv_console", {"width": 160, "height": 52, "layout": "all_drawers", "finish": "walnut", "front_style": "reeded", "handle": "bar_dark"}, (-70, 0, 0)),
    ("cabinet", "nightstand", {"drawers": 2, "lower": "open_niche", "finish": "lacquer_sage", "handle": "bar_brass", "height": 60}, (65, 0, 0)),
    ("shelf", "bookcase", {"shelf_count": 8, "height": 120, "back": "open", "finish": "walnut"}, (140, 0, 0)),
    ("shelf", "bookcase", {"construction": "metal_frame", "shelf_count": 4, "height": 160, "width": 90}, (240, 0, 0)),
]
WALL = [  # wall shelves: origin on the wall plane at the top of the lowest board
    ("shelf", "wall_shelf", {"bracket": "brass_bracket"}, (-120, 0, 150)),
    ("shelf", "wall_shelf", {"bracket": "wood_bracket", "finish": "walnut", "width": 70, "tiers": 2}, (0, 0, 120)),
    ("shelf", "wall_shelf", {"bracket": "hidden", "finish": "lacquer_cream", "tiers": 3, "width": 60, "depth": 18}, (110, 0, 110)),
]


def plates(ob, info, mat):
    for s in info["metadata"]["support_surfaces"]:
        c = s["center_cm"]; w, d = s["size_cm"]
        p = cube(ob, "SURF_" + s["name"], (w - .4, d - .4, .25), (c[0], c[1], c[2] + .2), mat, 0)
        p.parent = ob


def scene(cases, name, cam_loc, target, wall_y=None):
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    report = []
    for fam, form, params, loc in cases:
        ob, info = registry.generate(fam, form, params)
        ob.location = tuple(v / 100 for v in loc)
        plates(ob, info, "fabric_clay")
        report.append({"family": fam, "form": form, "params": info["actual_params"], "clamps": info["clamps"],
                       "bbox_cm": info["bbox_cm"], "support_surfaces": info["metadata"]["support_surfaces"]})
    st = root("STAGE")
    cube(st, "floor", (900, 600, 2), (0, 0, -1), "linen", 0)
    if wall_y is not None:
        cube(st, "wall", (900, 2, 400), (0, wall_y + 1, 200), "wall_paint", 0)
    else:
        cube(st, "wall", (900, 2, 400), (0, 40, 200), "wall_paint", 0)
    bpy.ops.object.camera_add(location=tuple(v / 100 for v in cam_loc)); cam = bpy.context.object
    cam.data.lens = 35; aim(cam, tuple(v / 100 for v in target)); bpy.context.scene.camera = cam
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x = 1600; sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = "BOTH"
    sc.view_settings.view_transform = "Standard"
    render(OUT / (name + ".png"))
    return report


rep = scene(CASES, "nondefault_floor", (0, -520, 210), (0, 0, 60))
rep += scene(WALL, "wall_shelves_mounted", (0, -260, 95), (0, 0, 125), wall_y=0)
(OUT / "cases.json").write_text(json.dumps(rep, indent=2, sort_keys=True), encoding="utf-8")
print("VERIFY_DONE", OUT)
