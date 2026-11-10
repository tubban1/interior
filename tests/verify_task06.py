"""task06 visual check (Workbench only):
1. vignette.png   - decor placed on real support_surfaces read from item.json records: books stack +
   cylinder vase on the rect coffee table, bud vase on the stack's own stack_top surface, tabletop
   plant on the round side table, books row on a bookcase shelf, floor plant in the corner,
   hanging plant from a 260 cm ceiling. Positions are computed from metadata (not hand-tuned z).
2. closeups.png   - all 8 defaults side by side at the same scale (checks relative proportions).
3. variety.png    - same form, 4 seeds: shows that leaves / books really vary with the seed.
4. checks.json    - per item: min z (contact), decor footprint, support surfaces.
Run: blender -b --factory-startup --python tests/verify_task06.py -- <out_dir>"""
import sys, pathlib, json, math
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root, cube
from interior_engine.render.studio import aim, render

OUT = (pathlib.Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else BASE / "output" / "task06" / "verify").resolve()
OUT.mkdir(parents=True, exist_ok=True)
CHECK = {}


def clear():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)


def place(fam, form, params, loc, rot_deg=0, tag=None):
    ob, info = registry.generate(fam, form, params)
    ob.location = tuple(v / 100 for v in loc); ob.rotation_euler[2] = math.radians(rot_deg)
    CHECK[tag or fam + "/" + form] = {"loc_cm": list(loc), "bbox_cm": info["bbox_cm"],
                                      "decor": info["metadata"].get("decor"),
                                      "support_surfaces": info["metadata"]["support_surfaces"]}
    return ob, info


def surf(info, name):
    return next(s for s in info["metadata"]["support_surfaces"] if s["name"] == name)


def shoot(name, cam_loc, target, ortho, res=(1600, 1000)):
    st = root("STAGE"); cube(st, "floor", (1400, 1000, 2), (0, 0, -1.05), "wall_paint", 0)
    bpy.ops.object.camera_add(location=tuple(v / 100 for v in cam_loc)); cam = bpy.context.object
    cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho / 100   # cm -> m
    aim(cam, tuple(v / 100 for v in target)); bpy.context.scene.camera = cam
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = "BOTH"
    sc.view_settings.view_transform = "Standard"
    render(OUT / (name + ".png"))


# ---------------------------------------------------------------- 1. vignette
clear()
ct, ci = place("coffee_table", "rect", {}, (0, 0, 0))
top = surf(ci, "top"); zt = top["surface_height_cm"]; tw, td = top["size_cm"]
st, si = place("books", "stack", {}, (-tw * .25, 0, zt), 8)
stop = surf(si, "stack_top")
place("vase", "bud", {}, (-tw * .25 + 2, 1, zt + stop["surface_height_cm"]), 0, "vase/bud on stack_top")
place("vase", "cylinder", {}, (tw * .22, -3, zt))
sd, sdi = place("side_table", "round_pedestal", {}, (95, 15, 0))
sz = surf(sdi, "top")["surface_height_cm"]
place("plant", "tabletop", {}, (95, 15, sz), 0, "plant/tabletop on side table")
sh, shi = place("shelf", "bookcase", {}, (-20, 95, 0))
shelves = sorted([s for s in shi["metadata"]["support_surfaces"] if s["kind"] in ("shelf", "top", "interior")], key=lambda s: s["surface_height_cm"])
lvl = shelves[min(1, len(shelves) - 1)]
rc = lvl["center_cm"]
place("books", "row", {"height": min(24, lvl.get("clear_height_cm", 40) - 3)}, (-20 + rc[0], 95 + rc[1], lvl["surface_height_cm"]), 0, "books/row on shelf")
place("vase", "bottle", {}, (-20 + rc[0] + 30, 95 + rc[1], lvl["surface_height_cm"]), 0, "vase/bottle on shelf")
place("plant", "floor_pot", {}, (-115, 70, 0))
place("plant", "hanging", {}, (85, 85, 260))
shoot("vignette", (330, -420, 300), (-5, 30, 70), 400)

# ---------------------------------------------------------------- 2. closeups (same scale)
clear()
forms = [("books", "stack"), ("books", "row"), ("vase", "cylinder"), ("vase", "bottle"), ("vase", "bud"),
         ("plant", "tabletop"), ("plant", "floor_pot"), ("plant", "hanging")]
x = -150
for fam, form in forms:
    ob, info = registry.generate(fam, form, {})
    w = info["bbox_cm"]["size"][0]
    x += w / 2 + 6
    z = 150 if form == "hanging" else 0
    ob.location = (x / 100, 0, z / 100)
    CHECK.setdefault(fam + "/" + form + " default", {"bbox_cm": info["bbox_cm"], "decor": info["metadata"].get("decor")})
    x += w / 2 + 6
shoot("closeups", (40, -420, 160), (40, 0, 55), 330, (1800, 900))

# ---------------------------------------------------------------- 3. seed variety
clear()
for i, sd_ in enumerate((1, 2, 3, 4)):
    for j, (fam, form, extra) in enumerate((("plant", "tabletop", {"species": "rosette"}), ("books", "stack", {"count": 5}),
                                              ("plant", "floor_pot", {"species": "strelitzia", "height": 120}), ("vase", "cylinder", {}))):
        ob, _ = registry.generate(fam, form, dict(extra, seed=sd_))
        ob.location = ((i - 1.5) * .75, (j - 1.5) * .9, 0)
shoot("variety", (250, -420, 330), (0, 0, 30), 440, (1400, 1400))

(OUT / "checks.json").write_text(json.dumps(CHECK, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
print("VERIFY_DONE", OUT)
