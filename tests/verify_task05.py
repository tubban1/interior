"""task05 visual check (Workbench only):
1. living_group.png - sofa + rect coffee table + side tables, with the rect rug sized from its
   metadata.attach (prototype of what the layout engine must do: group footprint + extend_cm,
   back edge = sofa front feet line + under_cm).
2. rug_edges.png    - close view of the edge finishes (bound + border, whipped, fringe, round).
3. surfaces.png     - non-default coffee / side tables with every support_surface drawn as a thin
   terracotta plate (checks height / size / centre against the geometry).
Run: blender -b --factory-startup --python tests/verify_task05.py -- <out_dir>"""
import sys, pathlib, json, math
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.render.studio import aim, render

OUT = (pathlib.Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else BASE / "output" / "task05" / "verify").resolve()
OUT.mkdir(parents=True, exist_ok=True)
REPORT = {}


def clear():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)


def place(fam, form, params, loc, rot_deg=0):
    ob, info = registry.generate(fam, form, params)
    ob.location = tuple(v / 100 for v in loc); ob.rotation_euler[2] = math.radians(rot_deg)
    return ob, info


def plates(ob, info, mat="fabric_clay"):
    for s in info["metadata"]["support_surfaces"]:
        c = s["center_cm"]; w, d = s["size_cm"]
        if s.get("shape") == "round":
            p = cylinder(ob, "SURF_" + s["name"], w / 2 - .4, .25, (c[0], c[1], c[2] + .2), mat, 64, 0)
        else:
            p = cube(ob, "SURF_" + s["name"], (w - .4, d - .4, .25), (c[0], c[1], c[2] + .2), mat, 0)
        p.parent = ob


def shoot(name, cam_loc, target, lens=35, ortho=None, res=(1600, 900), floor="wall_paint"):
    st = root("STAGE"); cube(st, "floor", (1200, 900, 2), (0, 0, -1.05), floor, 0)
    bpy.ops.object.camera_add(location=tuple(v / 100 for v in cam_loc)); cam = bpy.context.object
    if ortho:
        cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    aim(cam, tuple(v / 100 for v in target)); bpy.context.scene.camera = cam
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = "BOTH"
    sc.view_settings.view_transform = "Standard"
    render(OUT / (name + ".png"))


# ---------------------------------------------------------------- 1. living group with attached rug
clear()
sofa, si = place("sofa", "three_seat", {}, (0, 60, 0))
sw, sd = si["bbox_cm"]["size"][0], si["bbox_cm"]["size"][1]
sofa_front = 60 - sd / 2
table_depth = 60; gap = 42
ty = sofa_front - gap - table_depth / 2
tab, ti = place("coffee_table", "rect", {"width": 130, "depth": table_depth}, (0, ty, 0))
place("side_table", "c_shape", {}, (sw / 2 - 42, sofa_front + 14, 0))  # upright in front, runners under the seat
place("side_table", "round_pedestal", {"height": 58}, (-sw / 2 - 30, 60 - 10, 0))
rspec = registry.get("rug", "rect")
att = {k: v["default"] for k, v in rspec["params"].items()}
ext = {"side": att["extend_side"], "front": att["extend_front"], "under": att["under_depth"]}
group_x = max(sw, 130) / 2
x0, x1 = -group_x - ext["side"], group_x + ext["side"]
y_front = ty - table_depth / 2 - ext["front"]
y_back = sofa_front + ext["under"]  # sofa front feet are 12 cm behind the front, so under >= 12 puts them on the rug
rug_w, rug_d = x1 - x0, y_back - y_front
rug, ri = place("rug", "rect", {"width": rug_w, "depth": rug_d}, (0, (y_front + y_back) / 2, 0))
REPORT["living_group"] = {"sofa_size": [sw, sd], "rug_requested": [round(rug_w, 1), round(rug_d, 1)],
                          "rug_actual": ri["actual_params"], "clamps": ri["clamps"], "attach": ri["metadata"]["attach"]}
shoot("living_group", (-260, -520, 260), (0, -20, 20), 32)

# ---------------------------------------------------------------- 2. rug edge close-up
clear()
place("rug", "rect", {"width": 150, "depth": 100, "pattern": "border", "edge": "bound", "colorway": "oat"}, (-170, 0, 0))
place("rug", "rect", {"width": 150, "depth": 100, "pattern": "plain", "edge": "whipped", "colorway": "clay", "thickness": 2.2}, (0, 0, 0))
place("rug", "runner", {"length": 150, "width": 70}, (170, 0, 0))
place("rug", "round", {"diameter": 110, "pattern": "border", "border_width": 10, "colorway": "charcoal"}, (0, -120, 0))
shoot("rug_edges", (60, -330, 140), (20, -40, 0), 50, floor="dark_wood")

# ---------------------------------------------------------------- 3. support surfaces on non-default tables
clear()
cases = [("coffee_table", "rect", {"base": "panel_ends", "lower_shelf": "shelf", "top": "walnut"}, (-230, 0, 0)),
         ("coffee_table", "rect", {"base": "metal_frame", "lower_shelf": "shelf", "top": "travertine", "corner_radius": 15}, (-60, 0, 0)),
         ("coffee_table", "nesting", {"shape": "square", "top": "oak"}, (90, 0, 0)),
         ("coffee_table", "round", {"base": "drum", "top": "travertine"}, (210, 0, 0)),
         ("side_table", "round_pedestal", {"column": "drum", "top": "lacquer_cream"}, (-160, 110, 0)),
         ("side_table", "c_shape", {"frame": "brass", "top": "walnut"}, (-60, 110, 0)),
         ("coffee_table", "nesting", {}, (120, 120, 0))]
REPORT["surfaces"] = []
for fam, form, params, loc in cases:
    ob, info = place(fam, form, params, loc)
    plates(ob, info)
    REPORT["surfaces"].append({"family": fam, "form": form, "params": info["actual_params"], "clamps": info["clamps"],
                               "bbox_cm": info["bbox_cm"], "support_surfaces": info["metadata"]["support_surfaces"]})
shoot("surfaces", (0, -480, 300), (0, 40, 20), 35)
(OUT / "cases.json").write_text(json.dumps(REPORT, indent=2, sort_keys=True), encoding="utf-8")
print("VERIFY_DONE", OUT)
