"""task07 visual check (Workbench; plus one EEVEE material closeup):
1. vignette.png  - cushions upright on the three-seat sofa seat, draped throw over the right arm
   (rotated so the cloth runs along the arm, top_depth = arm width), teapot set + folded throw on
   the rect coffee table (z from its support_surface), two place settings on the round dining table
   (plate centre 24 cm in from the edge, facing each diner).
2. tabletop.png  - closer view of the dining table settings (scale of plate / cutlery / glass).
3. closeups.png  - all 8 defaults side by side at the same scale.
4. variety.png   - parameter variants (fabrics, piping, poses, glass styles, napkin on plate ...).
5. eevee_materials.png - EEVEE look of fabrics, knit ribs, stainless, glass + water, glaze.
6. checks.json   - per item: bbox, decor metadata, placement.
Run: blender -b --factory-startup --python tests/verify_task07.py -- <out_dir>"""
import sys, pathlib, json, math
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root, cube
from interior_engine.render.studio import aim, render

OUT = (pathlib.Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else BASE / "output" / "task07" / "verify").resolve()
OUT.mkdir(parents=True, exist_ok=True)
CHECK = {}


def clear():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)


def place(fam, form, params, loc, rot_deg=0, tag=None):
    ob, info = registry.generate(fam, form, params)
    ob.location = tuple(v / 100 for v in loc); ob.rotation_euler[2] = math.radians(rot_deg)
    CHECK[tag or fam + "/" + form] = {"loc_cm": list(loc), "rot_deg": rot_deg, "bbox_cm": info["bbox_cm"],
                                      "decor": info["metadata"].get("decor"), "params": info["actual_params"]}
    return ob, info


def surf(info, name):
    return next(s for s in info["metadata"]["support_surfaces"] if s["name"] == name)


def shoot(name, cam_loc, target, ortho, res=(1600, 1000), engine="WB"):
    st = root("STAGE"); cube(st, "floor", (1400, 1000, 2), (0, 0, -1.05), "wall_paint", 0)
    bpy.ops.object.camera_add(location=tuple(v / 100 for v in cam_loc)); cam = bpy.context.object
    cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho / 100
    aim(cam, tuple(v / 100 for v in target)); bpy.context.scene.camera = cam
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    if engine == "WB":
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
        sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = "BOTH"
        render(OUT / (name + ".png"))
    else:
        sc.render.engine = "BLENDER_EEVEE"
        sc.view_settings.view_transform = "AgX"
        w = bpy.data.worlds.new("w"); w.use_nodes = True
        w.node_tree.nodes["Background"].inputs["Color"].default_value = (.55, .55, .55, 1)
        w.node_tree.nodes["Background"].inputs["Strength"].default_value = .35
        sc.world = w
        for loc, e, s in (((-1.5, -2.0, 2.5), 110, 1.2), ((2.0, -1.0, 1.6), 40, 1.5)):
            L = bpy.data.lights.new("k", "AREA"); L.energy = e; L.size = s
            ob = bpy.data.objects.new("k", L); bpy.context.collection.objects.link(ob); ob.location = loc
            aim(ob, (0, 0, .1))
        sc.render.filepath = str(OUT / (name + ".png")); bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- 1. vignette
clear()
sofa, si = place("sofa", "three_seat", {}, (0, 0, 0))
SEAT_Z, ARM_X, ARM_TOP, ARM_W = 48, 117.5 - 8.5, 65.5, 17      # from sofa.py sofa_core geometry
place("cushion", "square", {}, (-72, 4, SEAT_Z), 0, "cushion/square A")
place("cushion", "lumbar", {}, (-10, -2, SEAT_Z), 0)
place("cushion", "round", {}, (48, 2, SEAT_Z), 0)
place("cushion", "square", {"fabric": "fabric_clay", "piping": "contrast", "seed": 5}, (82, 6, SEAT_Z), -6, "cushion/square B")
place("throw", "draped", {"width": 78, "top_depth": ARM_W, "front_drop": 52, "back_drop": 14, "edge_radius": 5},
      (ARM_X, -2, ARM_TOP), 90, "throw/draped over right arm")
ct, ci = place("coffee_table", "rect", {}, (0, -105, 0))
zt = surf(ci, "top")["surface_height_cm"]
place("tableware", "teapot_set", {}, (-25, -105, zt), 0, "tableware/teapot_set on coffee table")
place("throw", "folded", {}, (33, -103, zt), 8, "throw/folded on coffee table")
tb, ti = place("table", "round", {}, (300, -40, 0))
tz = surf(ti, "table_top")["surface_height_cm"]
TR = ti["bbox_cm"]["size"][0] / 2
place("tableware", "place_setting", {}, (300, -40 - (TR - 24), tz), 0, "tableware/place_setting south")
place("tableware", "place_setting", {"glass": "wine", "ceramic": "ceramic_sage", "napkin_fabric": "fabric_clay", "bowl": "off", "cutlery": "brass"},
      (300, -40 + (TR - 24), tz), 180, "tableware/place_setting north")
place("tableware", "glass", {"style": "highball", "fill": .4}, (300 + 26, -40, tz), 0, "tableware/glass centre")
shoot("vignette", (360, -560, 360), (110, -40, 50), 560)
shoot("tabletop", (300 + 120, -40 - 170, tz + 170), (300, -40, tz), 135, (1400, 1000))
shoot("sofa_closeup", (60, -320, 160), (40, 0, 58), 230, (1600, 900))

# ---------------------------------------------------------------- 2. closeups (same scale)
clear()
forms = [("cushion", "square"), ("cushion", "lumbar"), ("cushion", "round"), ("throw", "folded"), ("throw", "draped"),
         ("tableware", "place_setting"), ("tableware", "glass"), ("tableware", "teapot_set")]
x = -200
for fam, form in forms:
    ob, info = registry.generate(fam, form, {})
    w = info["bbox_cm"]["size"][0]
    x += w / 2 + 6
    z = -info["bbox_cm"]["min"][2]
    ob.location = (x / 100, 0, z / 100)
    CHECK[fam + "/" + form + " default"] = {"bbox_cm": info["bbox_cm"], "decor": info["metadata"].get("decor")}
    x += w / 2 + 6
shoot("closeups", (50, -480, 230), (50, 0, 25), 470, (1900, 800))

# ---------------------------------------------------------------- 3. variety
clear()
var = [("cushion", "square", {"fabric": "fabric_ink", "piping": "contrast", "creases": 2.2, "seed": 9}),
       ("cushion", "square", {"fabric": "cotton_white", "piping": "none", "pose": "flat", "fill": 12}),
       ("cushion", "lumbar", {"fabric": "sofa_fabric", "width": 70, "height": 28}),
       ("cushion", "round", {"fabric": "fabric_ochre", "piping": "contrast", "dimple": .1}),
       ("throw", "folded", {"fabric": "linen_oat", "knit_ribs": "off", "thickness": .35, "layers": 6, "loft": .5}),
       ("throw", "draped", {"fabric": "wool_knit_oat", "top_depth": 60, "back_drop": 0, "front_drop": 35, "fringe": "off", "folds": 6}),
       ("tableware", "place_setting", {"napkin": "on_plate", "bowl": "off", "glass": "wine", "ceramic": "ceramic_charcoal", "cutlery": "brass"}),
       ("tableware", "glass", {"style": "wine", "fill": .4}),
       ("tableware", "glass", {"style": "highball", "wall_mm": 5, "fill": 0}),
       ("tableware", "teapot_set", {"cups": "bowls", "tray": "walnut", "ceramic": "ceramic"})]
for k, (fam, form, prm) in enumerate(var):
    ob, info = registry.generate(fam, form, prm)
    ob.location = (((k % 5) - 2) * .85, (k // 5) * 1.0, -info["bbox_cm"]["min"][2] / 100)
    CHECK["variety %d %s/%s" % (k, fam, form)] = {"params": info["actual_params"], "bbox_cm": info["bbox_cm"]}
shoot("variety", (120, -520, 330), (0, 50, 15), 470, (1800, 1100))

# ---------------------------------------------------------------- 4. EEVEE materials
clear()
for (fam, form, prm, loc) in (("cushion", "square", {}, (-.42, .15, 0)), ("cushion", "round", {}, (-.05, .2, 0)),
                              ("throw", "folded", {}, (.35, .15, 0)), ("tableware", "place_setting", {"bowl": "off"}, (-.15, -.35, 0)),
                              ("tableware", "glass", {"style": "wine", "fill": .4}, (.25, -.25, 0)), ("tableware", "teapot_set", {}, (.48, -.45, 0))):
    ob, _ = registry.generate(fam, form, prm); ob.location = loc
shoot("eevee_materials", (60, -230, 150), (5, -5, 8), 150, (1500, 1000), engine="EEVEE")

(OUT / "checks.json").write_text(json.dumps(CHECK, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
print("VERIFY_DONE", OUT)
