"""task09 visual check (Workbench only):
1. tabletop_demo.png (+ tabletop_demo_closeup.png) - "dinner for two / birthday" sketch: round
   table with a round fitted tablecloth, two task07 place settings, cake (task08) in the middle,
   a round oak tray with taper candles + tealight, flowers, a small gift box; a sideboard against
   the back wall with a runner, a rect tray with a pillar candle and gifts; bunting on the wall
   above the sideboard, string lights higher up, a balloon cluster on the floor beside the table.
   Coordinates are hand-written here; NOT scene solving - only a scale / style check.
2. items.png   - all task09 defaults (tablecloth / runner shown on a table/rect default).
3. variety.png - parameter variants.
4. checks.json - per item: bbox, decor, support surfaces.
Run: blender -b --factory-startup --python tests/verify_task09.py -- <out_dir>"""
import sys, pathlib, json, math
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
import bpy
from interior_engine.catalog import registry
from interior_engine.catalog.modeling import root, cube
from interior_engine.render.studio import aim, render

OUT = (pathlib.Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else BASE / "output" / "task09").resolve()
OUT.mkdir(parents=True, exist_ok=True)
CHECK = {}


def clear():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)


def place(fam, form, params, loc, rot_deg=0, tag=None):
    ob, info = registry.generate(fam, form, params)
    ob.location = tuple(v / 100 for v in loc); ob.rotation_euler[2] = math.radians(rot_deg)
    md = info["metadata"]
    CHECK[tag or fam + "/" + form] = {"loc_cm": [round(v, 2) for v in loc], "rot_deg": rot_deg, "bbox_cm": info["bbox_cm"],
                                      "decor": md.get("decor"), "support_surfaces": md.get("support_surfaces"),
                                      "params": info["actual_params"]}
    return ob, info


def surf(info, name):
    return next(s for s in info["metadata"]["support_surfaces"] if s["name"] == name)


def stage(wall=False):
    st = root("STAGE"); cube(st, "floor", (1400, 1000, 2), (0, 0, -1.05), "wall_paint", 0)
    if wall:
        cube(st, "wall", (1400, 4, 320), (0, 2, 160), "wall_paint", 0)


def shoot(name, cam_loc, target, ortho, res=(1600, 1000), persp=False, lens=35):
    bpy.ops.object.camera_add(location=tuple(v / 100 for v in cam_loc)); cam = bpy.context.object
    if persp:
        cam.data.lens = lens
    else:
        cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho / 100
    aim(cam, tuple(v / 100 for v in target)); bpy.context.scene.camera = cam
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = "BOTH"
    render(OUT / (name + ".png"))


# ---------------------------------------------------------------- 1. tabletop demo
clear(); stage(True)
TY = -170
tb, ti = place("table", "round", {}, (0, TY, 0))
tz = surf(ti, "table_top")["surface_height_cm"]; TR = ti["bbox_cm"]["size"][0] / 2
cl, ci = place("tablecloth", "fitted_drop", {"shape": "round", "table_width": 2 * TR, "drop": 24, "fabric": "linen"}, (0, TY, tz), 0, "tablecloth round")
cz = tz + surf(ci, "cloth_top")["surface_height_cm"]
place("tableware", "place_setting", {}, (0, TY - (TR - 24), cz), 0, "place_setting south")
place("tableware", "place_setting", {"glass": "wine", "bowl": "off"}, (0, TY + (TR - 24), cz), 180, "place_setting north")
place("cake", "round_single", {"diameter": 18, "candles": 5}, (-16, TY + 2, cz), 0, "cake")
tr, tri = place("tray", "round", {"diameter": 24, "rim_height": 2.5}, (31, TY - 4, cz), 0, "tray round (candles)")
fz = cz + surf(tri, "tray_floor")["surface_height_cm"]
place("candle", "taper", {}, (28, TY + 2, fz), 0, "taper on tray")
place("candle", "taper", {"candle_height": 20, "holder_height": 7}, (36, TY - 7, fz), 0, "taper 2 on tray")
place("candle", "tealight", {}, (25, TY - 10, fz), 0, "tealight on tray")
place("flowers", "bouquet_in_vase", {"height": 34, "stems": 9}, (44, TY + 24, cz), 0, "flowers")
place("gift_box", "cube", {"width": 11, "depth": 11, "height": 9}, (-42, TY - 20, cz), 20, "gift on table")
# sideboard against the wall
sb, sbi = place("cabinet", "sideboard", {}, (0, 0, 0), 0, "sideboard")
sbd = sbi["bbox_cm"]; sb.location = (0, (-sbd["max"][1] - .5) / 100, 0)
st = surf(sbi, "top") if any(s["name"] == "top" for s in sbi["metadata"]["support_surfaces"]) else sbi["metadata"]["support_surfaces"][0]
sz = st["surface_height_cm"]; sy = (-sbd["max"][1] - .5) + (sbd["min"][1] + sbd["max"][1]) / 2
SW = sbd["size"][0]
place("tablecloth", "runner", {"table_length": SW, "width": 30, "drop": 12, "fabric": "linen_oat"}, (0, sy, sz), 0, "runner on sideboard")
rz = sz + .3
r2, r2i = place("tray", "rect", {"width": 40, "depth": 26}, (-SW / 4, sy, rz), 0, "tray rect (sideboard)")
place("candle", "pillar", {"dish": "none", "height": 12}, (-SW / 4 - 8, sy, rz + surf(r2i, "tray_floor")["surface_height_cm"]), 0, "pillar on tray")
place("candle", "pillar", {"dish": "none", "height": 8, "diameter": 6.5, "wax": "wax_sage"}, (-SW / 4 + 5, sy + 3, rz + surf(r2i, "tray_floor")["surface_height_cm"]), 0, "pillar 2 on tray")
place("gift_box", "cube", {}, (SW / 4, sy, rz), -12, "gift sideboard")
place("gift_box", "flat", {"width": 24, "depth": 18, "height": 6}, (SW / 4 + 22, sy - 2, rz), 8, "gift flat sideboard")
place("banner", "bunting", {"length": 150, "sag": 12}, (0, 0, 175), 0, "bunting")
place("string_lights", "wall_drape", {"length": 230, "sag": 14, "swags": 2, "bulbs": 12}, (0, 0, 228), 0, "string lights")
place("balloon", "cluster", {}, (-105, TY + 45, 0), 0, "balloon cluster floor")
place("balloon", "single", {"string_length": 55, "diameter": 24, "color": "balloon_sage"}, (SW / 2 - 8, sy - 6, rz), 0, "balloon single sideboard")
shoot("tabletop_demo", (300, -560, 230), (-10, -105, 105), 0, (1600, 1000), persp=True, lens=30)
shoot("tabletop_demo_closeup", (120, TY - 170, cz + 95), (0, TY, cz + 8), 160, (1500, 1000))
shoot("tabletop_demo_front", (0, -560, 150), (0, -100, 110), 380, (1600, 1000))

# ---------------------------------------------------------------- 2. defaults
clear(); stage()
t1, t1i = place("table", "rect", {}, (-120, 0, 0), 0, "table rect A")
h = surf(t1i, "table_top")["surface_height_cm"]
place("tablecloth", "fitted_drop", {}, (-120, 0, h), 0, "tablecloth/fitted_drop default")
t2, t2i = place("table", "rect", {}, (80, 0, 0), 0, "table rect B")
place("tablecloth", "runner", {}, (80, 0, h), 0, "tablecloth/runner default")
place("tray", "round", {}, (-30, -110, 0), 0, "tray/round default")
place("tray", "rect", {}, (30, -110, 0), 0, "tray/rect default")
place("balloon", "single", {}, (-220, -60, 0), 0, "balloon/single default")
place("balloon", "cluster", {}, (230, -40, 0), 0, "balloon/cluster default")
place("banner", "bunting", {}, (0, 70, 200), 0, "banner/bunting default")
shoot("items", (60, -620, 210), (0, 0, 90), 620, (1800, 1000))
shoot("items_top", (-40, -260, 260), (-20, -40, 50), 300, (1600, 1000))

# ---------------------------------------------------------------- 3. variety
clear(); stage()
t3, t3i = place("table", "round", {"diameter": 100}, (-160, 0, 0), 0, "table round V")
h3 = surf(t3i, "table_top")["surface_height_cm"]
place("tablecloth", "fitted_drop", {"shape": "round", "table_width": 100, "edge": "ruffle", "fabric": "cotton_white", "drop": 30}, (-160, 0, h3), 0, "cloth round ruffle")
t4, t4i = place("table", "rect", {"width": 120, "depth": 80}, (0, 0, 0), 0, "table rect V")
place("tablecloth", "fitted_drop", {"table_width": 120, "table_depth": 80, "drop": 45, "fabric": "sofa_fabric", "fold": 3}, (0, 0, h), 0, "cloth sage long")
t5, t5i = place("table", "rect", {"width": 140}, (160, 0, 0), 0, "table rect V2")
place("tablecloth", "runner", {"table_length": 140, "drop": 0, "end": "hem", "fabric": "fabric_clay", "width": 28}, (160, 0, h), 0, "runner flat clay")
x = -150
for fam, form, prm in [("tray", "round", {"material": "brass", "diameter": 30}), ("tray", "round", {"material": "travertine", "diameter": 28, "rim_height": 2}),
                       ("tray", "rect", {"material": "lacquer_sage", "handles": "none", "corner_radius": 8}), ("tray", "rect", {"material": "oak", "width": 60, "depth": 40})]:
    ob, info = place(fam, form, prm, (x, -120, 0), 0, fam + "/" + form + " " + str(prm))
    x += 75
place("balloon", "single", {"color": "balloon_gold", "anchor": "ceramic", "diameter": 36}, (-240, -60, 0), 0, "balloon gold")
place("balloon", "cluster", {"count": 3, "palette": "sage_mix", "anchor": "none", "seed": 8}, (250, -60, 0), 0, "cluster 3 sage")
place("balloon", "cluster", {"count": 4, "palette": "earth", "spread": 30, "seed": 12}, (320, 40, 0), 0, "cluster 4 earth")
place("banner", "bunting", {"palette": "blush", "flags": 16, "length": 220, "sag": 25, "flag_width": 11, "flag_height": 15}, (-60, 90, 210), 0, "bunting blush")
place("banner", "bunting", {"palette": "festive", "flags": 7, "length": 120, "flag_width": 18, "flag_height": 24, "seed": 2}, (160, 90, 210), 0, "bunting festive")
shoot("variety", (40, -700, 240), (40, 0, 95), 720, (1900, 1000))

(OUT / "checks.json").write_text(json.dumps(CHECK, indent=1, sort_keys=True), encoding="utf-8")
print("VERIFY_DONE", OUT)
