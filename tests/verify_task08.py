"""task08 visual check (Workbench; plus one EEVEE evening shot with lit flames / string bulbs):
1. dinner.png    - "dinner for two / birthday" sketch: round dining table with two place settings
   (task07), cake on its stand in the middle, two taper candles, tealights, bouquet, gift boxes on
   the table and the floor, string lights on the wall behind (hook line 195 cm). Coordinates are
   hand-written here; this is NOT scene solving, only a scale / style check.
2. closeups.png  - all 9 task08 defaults side by side at the same scale.
3. variety.png   - parameter variants.
4. evening_eevee.png - EEVEE, dim world, flames (Interior/flame) lit, string bulbs switched on.
5. checks.json   - per item: bbox, decor and light_sources metadata.
Run: blender -b --factory-startup --python tests/verify_task08.py -- <out_dir>"""
import sys, pathlib, json, math
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root, cube
from interior_engine.render.studio import aim, render

OUT = (pathlib.Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else BASE / "output" / "task08" / "verify").resolve()
OUT.mkdir(parents=True, exist_ok=True)
CHECK = {}


def clear():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)


def place(fam, form, params, loc, rot_deg=0, tag=None):
    ob, info = registry.generate(fam, form, params)
    ob.location = tuple(v / 100 for v in loc); ob.rotation_euler[2] = math.radians(rot_deg)
    md = info["metadata"]
    CHECK[tag or fam + "/" + form] = {"loc_cm": list(loc), "rot_deg": rot_deg, "bbox_cm": info["bbox_cm"],
                                      "decor": md.get("decor"), "n_light_sources": len(md.get("light_sources", [])),
                                      "light_k": sorted({l["color_temperature_k"] for l in md.get("light_sources", [])}),
                                      "params": info["actual_params"]}
    return ob, info


def surf(info, name):
    return next(s for s in info["metadata"]["support_surfaces"] if s["name"] == name)


def stage(wall=False):
    st = root("STAGE"); cube(st, "floor", (1400, 1000, 2), (0, 0, -1.05), "wall_paint", 0)
    if wall:
        cube(st, "wall", (1400, 4, 320), (0, 2, 160), "wall_paint", 0)


def shoot(name, cam_loc, target, ortho, res=(1600, 1000), engine="WB", persp=False):
    bpy.ops.object.camera_add(location=tuple(v / 100 for v in cam_loc)); cam = bpy.context.object
    if persp:
        cam.data.lens = 35
    else:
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
        w.node_tree.nodes["Background"].inputs["Color"].default_value = (.35, .38, .45, 1)
        w.node_tree.nodes["Background"].inputs["Strength"].default_value = .06
        sc.world = w
        bs = bpy.data.materials.get("Interior/bulb_string")
        if bs:
            bs.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0
        # real point lights at the flame / bulb positions from metadata (what a night preset would do)
        for tag, c in CHECK.items():
            for lpos, lm, k in c.get("_lights", []):
                L = bpy.data.lights.new("l", "POINT"); L.energy = 2.5 if k < 2000 else 5.0; L.shadow_soft_size = .01
                L.color = (1.0, .6, .3) if k < 2000 else (1.0, .72, .45)
                ob = bpy.data.objects.new("l", L); bpy.context.collection.objects.link(ob); ob.location = lpos
        sc.render.filepath = str(OUT / (name + ".png")); bpy.ops.render.render(write_still=True)


def record_lights(tag, ob, info):
    bpy.context.view_layer.update()      # matrix_world is stale right after setting location
    mw = ob.matrix_world
    from mathutils import Vector
    CHECK[tag]["_lights"] = [(tuple(mw @ Vector([v / 100 for v in l["position_cm"]])), l.get("luminous_flux_lm", 12), l["color_temperature_k"])
                             for l in info["metadata"].get("light_sources", [])]


# ---------------------------------------------------------------- 1. dinner for two
clear(); stage(True)
tb, ti = place("table", "round", {}, (0, -90, 0))
tz = surf(ti, "table_top")["surface_height_cm"]; TR = ti["bbox_cm"]["size"][0] / 2
place("tableware", "place_setting", {}, (0, -90 - (TR - 24), tz), 0, "place_setting south")
place("tableware", "place_setting", {"glass": "wine", "bowl": "off"}, (0, -90 + (TR - 24), tz), 180, "place_setting north")
for tag, args in (("cake", ("cake", "round_single", {"diameter": 18, "candles": 5}, (-14, -90, tz))),
                  ("taper L", ("candle", "taper", {}, (22, -78, tz))),
                  ("taper R", ("candle", "taper", {"candle_height": 21}, (27, -96, tz))),
                  ("tealight", ("candle", "tealight", {}, (-36, -98, tz))),
                  ("flowers", ("flowers", "bouquet_in_vase", {"height": 36}, (36, -70, tz))),
                  ("gift on table", ("gift_box", "cube", {"width": 12, "depth": 12, "height": 10}, (-40, -72, tz))),
                  ("gift floor big", ("gift_box", "cube", {"width": 32, "depth": 28, "height": 26, "paper": "gift_cream", "ribbon_color": "ribbon_rust"}, (-110, -40, 0))),
                  ("gift floor flat", ("gift_box", "flat", {}, (-108, -40, 26))),
                  ("string lights", ("string_lights", "wall_drape", {"length": 240}, (0, 0, 195)))):
    ob, info = place(*args, tag=tag)
    record_lights(tag, ob, info)
CHECK["string lights"]["rot_deg"] = 0
shoot("dinner", (260, -520, 300), (-10, -60, 100), 420)
shoot("dinner_table_closeup", (130, -330, tz + 130), (0, -88, tz + 10), 150, (1500, 1000))
shoot("evening_eevee", (190, -400, 210), (-10, -70, 100), 0, (1500, 1000), "EEVEE", persp=True)

# ---------------------------------------------------------------- 2. closeups (same scale)
clear(); stage()
forms = [("cake", "round_single"), ("cake", "round_tiered"), ("candle", "pillar"), ("candle", "taper"), ("candle", "tealight"),
         ("gift_box", "cube"), ("gift_box", "flat"), ("flowers", "bouquet_in_vase")]
x = -130
for fam, form in forms:
    ob, info = registry.generate(fam, form, {})
    w = info["bbox_cm"]["size"][0]; x += w / 2 + 5
    ob.location = (x / 100, 0, 0)
    CHECK[fam + "/" + form + " default"] = {"bbox_cm": info["bbox_cm"], "decor": info["metadata"].get("decor"),
                                            "n_light_sources": len(info["metadata"].get("light_sources", []))}
    x += w / 2 + 5
ob, info = registry.generate("string_lights", "wall_drape", {})
ob.location = (0, .4, 1.05)
CHECK["string_lights/wall_drape default"] = {"bbox_cm": info["bbox_cm"], "decor": info["metadata"].get("decor"),
                                             "n_light_sources": len(info["metadata"].get("light_sources", []))}
shoot("closeups", (40, -480, 160), (40, 0, 40), 300, (1900, 1000))

# ---------------------------------------------------------------- 3. variety
clear(); stage()
var = [("cake", "round_single", {"frosting": "blush", "drip": "on", "candles": 1, "topping": "none", "stand": "plate"}),
       ("cake", "round_single", {"frosting": "cocoa", "drip": "on", "candles": 0, "stand": "none", "diameter": 16}),
       ("cake", "round_tiered", {"tiers": 2, "frosting": "sage", "candles": 3, "candle_wax": "wax_ivory", "stand": "stand", "diameter": 20}),
       ("cake", "round_tiered", {"tiers": 4, "drip": "on", "topping": "none"}),
       ("candle", "pillar", {"wax": "wax_sage", "height": 22, "dish": "brass"}),
       ("candle", "pillar", {"wax": "wax_charcoal", "height": 8, "diameter": 9, "dish": "none", "lit": "off"}),
       ("candle", "taper", {"holder": "ceramic", "wax": "wax_blush", "holder_height": 6}),
       ("candle", "taper", {"holder": "oak", "holder_height": 18}),
       ("candle", "tealight", {"holder": "ceramic", "holder_height": 9}),
       ("candle", "tealight", {"holder": "none"}),
       ("gift_box", "cube", {"paper": "gift_ink", "ribbon_color": "ribbon_gold", "ribbon": "single", "width": 14, "height": 24}),
       ("gift_box", "flat", {"paper": "gift_clay", "ribbon_color": "ribbon_ivory", "bow": "off"}),
       ("flowers", "bouquet_in_vase", {"vase": "terracotta", "palette": "coral", "stems": 15, "seed": 9}),
       ("flowers", "bouquet_in_vase", {"vase": "ceramic", "palette": "white", "height": 30, "stems": 7})]
x = -150
for k, (fam, form, prm) in enumerate(var):
    ob, info = registry.generate(fam, form, prm)
    w = info["bbox_cm"]["size"][0]; x += w / 2 + 4
    ob.location = (x / 100, 0, 0)
    CHECK["variant %d %s/%s" % (k, fam, form)] = {"params": prm, "bbox_cm": info["bbox_cm"]}
    x += w / 2 + 4
ob, info = registry.generate("string_lights", "wall_drape", {"length": 300, "swags": 2, "sag": 40, "bulbs": 30, "bulb_style": "teardrop"})
ob.location = (0, .5, 1.2)
CHECK["variant string teardrop"] = {"bbox_cm": info["bbox_cm"]}
ob, info = registry.generate("string_lights", "wall_drape", {"length": 160, "swags": 1, "sag": 12, "bulbs": 40, "bulb_style": "fairy", "lead": 0})
ob.location = (0, .5, 1.6)
CHECK["variant string fairy"] = {"bbox_cm": info["bbox_cm"]}
shoot("variety", (60, -520, 200), (60, 0, 55), 380, (1900, 1100))

for v in CHECK.values():
    v.pop("_lights", None)
(OUT / "checks.json").write_text(json.dumps(CHECK, indent=1, sort_keys=True), encoding="utf-8")
print("VERIFY_DONE", OUT)
