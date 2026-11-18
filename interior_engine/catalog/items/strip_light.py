"""Linear cove LED rail: one extruded aluminium U profile with inward lips, a domed opal diffuser
held under the lips, an LED tape on the channel floor, moulded end caps and saddle clips.

2026-11-18 repair r11 (review: clips were loose white blocks sticking out past the channel, the
diffuser read as a plain white strip with no end caps, the channel was a flat dark extrusion):
- the channel is a single extruded profile (base, walls, 6 mm lips) in an anodised variant of
  the frame finish with real sheen;
- the opal diffuser is domed between the lips and glows softly (Form-local emissive variant);
- light-grey moulded end caps close both ends;
- each mounting clip is a thin saddle strap that wraps under the channel and hugs both walls
  (1.5 mm proud of the sides), so the rail visibly sits in its clips.
"""
import math
from interior_engine.catalog.modeling import root, cube
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic, prism
from interior_engine.catalog.items.tableware import material_variant, use_material

CLIP_T = .15      # clip sheet thickness (cm)
STRAP = .25       # clip strap under the channel (cm)
WALL = .2         # aluminium wall thickness (cm)
LIP = .6          # inward lip width (cm)


def _glow(base):
    """Opal diffuser that reads lit: the chosen opal base with a soft warm emission."""
    import bpy
    key = "strip_diffuser_glow_" + base
    done = bpy.data.materials.get("Interior/" + key) is not None
    m = material_variant(base, key, rough=.35)
    if not done:
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Emission Color"].default_value = (1.0, .86, .66, 1.0)
        p.inputs["Emission Strength"].default_value = 1.6
    return m


def cove(p):
    o = root("strip_light_cove"); l = p["length"]; w = p["channel_width"]; h = p["height"]; f = p["frame"]
    a = w / 2; zb = STRAP; cap = .6
    x0, x1 = -l / 2 + cap, l / 2 - cap
    alu = material_variant(f, "strip_alu_anodised_" + f, rough=.24)
    # U profile with inward lips, counter-clockwise in (y, z)
    prof = [(-a, zb), (a, zb), (a, h), (a - LIP, h), (a - LIP, h - WALL), (a - WALL, h - WALL),
            (a - WALL, zb + WALL), (-a + WALL, zb + WALL), (-a + WALL, h - WALL), (-a + LIP, h - WALL),
            (-a + LIP, h), (-a, h)]
    use_material(prism(o, "channel_profile", prof, x0, x1, f, 0), alu)
    # LED tape on the channel floor
    cube(o, "led_strip_inside", (x1 - x0 - .2, w - 2 * WALL - 1.2, .15), (0, 0, zb + WALL + .075), "bulb_opal", 0)
    # domed opal diffuser held under the lips, its crown visible between them
    di = a - WALL - .01; dl = a - LIP + .01; zt = h - WALL - .01; zl = h - 1.1
    dome = [(dl * math.cos(math.pi * k / 10), zt + (h - .06 - zt) * math.sin(math.pi * k / 10)) for k in range(1, 10)]
    dprof = [(-di, zl), (di, zl), (di, zt), (dl, zt)] + dome + [(-dl, zt), (-di, zt)]
    use_material(prism(o, "diffusing_cover", dprof, x0, x1, p["diffuser"], 0), _glow(p["diffuser"]))
    # moulded end caps closing the profile
    for side, s in (("left", -1), ("right", 1)):
        cube(o, "seal_cap_" + side, (cap, w + .1, h - zb), (s * (l / 2 - cap / 2), 0, (zb + h) / 2), "metal_light", 1.2, 2)
    # saddle clips: strap under the channel, ears hugging both walls
    count = max(2, int(l / 62) + 1)
    b = a + CLIP_T
    cprof = [(-b, 0), (b, 0), (b, 1.6), (a, 1.6), (a, zb), (-a, zb), (-a, 1.6), (-b, 1.6)]
    for i in range(count):
        x = -l / 2 + 18 + (l - 36) * i / (count - 1)
        prism(o, "mounting_clip_%02d" % i, cprof, x - 2, x + 2, p["clips"], 0)
    set_dynamic(o, component_rules={"fixed_parts": ["channel_profile", "diffusing_cover", "led_strip_inside"], "stretch_zone": ["channel_profile", "diffusing_cover", "led_strip_inside"], "repeat_modules": ["mounting_clip_%02d" % i for i in range(count)], "material_slots": {"rail": "metal", "diffuser": "opal", "clips": "metal"}, "anchor_rules": {"concealed_power_supply_required": True}})
    return o


def install(register):
    p = {"length": number("length", 185, 70, 310, "Linear cove fixture length"), "channel_width": number("channel_width", 6.5, 5, 10, "U profile outside width"), "height": number("height", 3.5, 3, 5, "Cove profile depth"), "frame": choice("metal_dark", ("metal_dark", "stainless"), "Aluminium channel approximation"), "diffuser": choice("glass_opal", ("glass_opal", "bulb_opal"), "Translucent lens"), "clips": choice("stainless", ("stainless", "metal_dark"), "Separate installation clip finish")}
    md = {"bbox_cm": {"min": [-92.5, -3.4, 0], "max": [92.5, 3.4, 3.5], "size": [185, 6.8, 3.5]}, "mount": "ceiling", "role": "lighting", "clearance_cm": {"above": 8}, "support_surfaces": [], "description": "Linear LED cove channel with real U profile, separate opal diffuser and repeated mounting clips; power and thermal calculations not certified."}
    register("strip_light", "cove", cove, p, md, [{"relation": "ceiling", "description": "Conceal in cove with power-supply and service access; never claim electrical approval."}], catalog_label_params=["length", "frame", "diffuser"])
