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
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic, prism
from interior_engine.catalog.items.tableware import material_variant, use_material

CLIP_T = .15      # clip sheet thickness (cm)
STRAP = .25       # clip strap under the channel (cm)
WALL = .2         # aluminium wall thickness (cm)
LIP = .6          # inward lip width (cm)


def _glow(base):
    """Opal diffuser that reads lit: warm satin opal with a clear warm emission (r13: the r11
    1.6-strength glow still read as an opaque white plank)."""
    import bpy
    key = "strip_diffuser_glow_r13_" + base
    done = bpy.data.materials.get("Interior/" + key) is not None
    m = material_variant(base, key, color="#F7ECDC", rough=.42)
    if not done:
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Emission Color"].default_value = (1.0, .78, .50, 1.0)
        p.inputs["Emission Strength"].default_value = 3.5
    return m


def _anodised(frame):
    """Brushed anodised aluminium (r13: the metal_dark variant read matte olive-grey): the
    stainless graph (fine directional brushing) in black or natural-silver anodising."""
    import bpy
    key = "strip_alu_anodised_r13_" + frame
    done = bpy.data.materials.get("Interior/" + key) is not None
    col = "#26282B" if frame == "metal_dark" else "#C3C6C9"
    m = material_variant("stainless", key, color=col, rough=.26 if frame == "metal_dark" else .2)
    if not done:
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Metallic"].default_value = 1.0
    return m


def cove(p):
    """2026-11-19 r13 (review: opaque white diffuser with no glow, olive matte profile, clips that
    barely read, no end caps or cable entry): brushed anodised profile, warm glowing satin-opal
    diffuser over a row of lit LED chips, clips with taller ears, dark moulded end caps with a
    cable gland and a lead dropping to the mounting surface at the right end."""
    o = root("strip_light_cove"); l = p["length"]; w = p["channel_width"]; h = p["height"]; f = p["frame"]
    a = w / 2; zb = STRAP; cap = .6; lead = 1.2
    x0, x1 = -l / 2 + cap, l / 2 - cap - lead
    alu = _anodised(f)
    # U profile with inward lips, counter-clockwise in (y, z)
    prof = [(-a, zb), (a, zb), (a, h), (a - LIP, h), (a - LIP, h - WALL), (a - WALL, h - WALL),
            (a - WALL, zb + WALL), (-a + WALL, zb + WALL), (-a + WALL, h - WALL), (-a + LIP, h - WALL),
            (-a + LIP, h), (-a, h)]
    use_material(prism(o, "channel_profile", prof, x0, x1, f, 0), alu)
    # LED tape on the channel floor with a row of lit SMD chips (seen through the opal)
    tw = w - 2 * WALL - 1.2; zt0 = zb + WALL + .15
    cube(o, "led_strip_inside", (x1 - x0 - .2, tw, .15), ((x0 + x1) / 2, 0, zb + WALL + .075), "bulb_opal", 0)
    CV, CF = [], []
    n = int((x1 - x0 - 1.0) / 1.65)
    for i in range(n + 1):
        cx = x0 + .5 + (x1 - x0 - 1.0) * i / max(1, n)
        c = len(CV)
        for dx in (-.25, .25):
            for dy in (-.15, .15):
                for z in (zt0 - .02, zt0 + .1):
                    CV.append((cx + dx, dy, z))
        # vertex k = 4*ix + 2*iy + iz
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            CF.append(tuple(c + k for k in q))
    mesh_object(o, "led_chips", CV, CF, ["bulb_string_lit"], smooth=False)
    # domed opal diffuser held under the lips, its crown visible between them
    di = a - WALL - .01; dl = a - LIP + .01; zt = h - WALL - .01; zl = h - 1.1
    dome = [(dl * math.cos(math.pi * k / 10), zt + (h - .06 - zt) * math.sin(math.pi * k / 10)) for k in range(1, 10)]
    dprof = [(-di, zl), (di, zl), (di, zt), (dl, zt)] + dome + [(-dl, zt), (-di, zt)]
    use_material(prism(o, "diffusing_cover", dprof, x0, x1, p["diffuser"], 0), _glow(p["diffuser"]))
    # moulded dark end caps closing the profile, a little proud of it all round
    for side, cx in (("left", -l / 2 + cap / 2), ("right", x1 + cap / 2)):
        cube(o, "seal_cap_" + side, (cap, w + .1, h - zb), (cx, 0, (zb + h) / 2), "vinyl_charcoal", 1.2, 2)
    # cable gland on the right cap and the power lead dropping to the mounting surface
    zc = zb + (h - zb) * .45
    gl = cylinder(o, "cable_gland", .45, .5, (x1 + cap + .2, 0, zc), "rubber_black", 24, .5)
    gl.rotation_euler[1] = math.pi / 2
    xs0 = x1 + cap + .3                       # lead leaves the gland, bends down on a 6 mm radius
    lead = [(xs0 - .2, 0, zc)] + [(xs0 + .6 * math.sin(math.pi / 2 * k / 8), 0, zc - .6 + .6 * math.cos(math.pi / 2 * k / 8)) for k in range(9)]
    lead.append((xs0 + .6, 0, .3))
    line(o, "power_lead", lead, 2.5, "cable_dark")
    # saddle clips: strap under the channel, tall ears hugging both walls
    count = max(2, int(l / 62) + 1)
    b = a + CLIP_T; ear = h * .72
    cprof = [(-b, 0), (b, 0), (b, ear), (a, ear), (a, zb), (-a, zb), (-a, ear), (-b, ear)]
    for i in range(count):
        x = -l / 2 + 18 + (l - 36) * i / (count - 1)
        prism(o, "mounting_clip_%02d" % i, cprof, x - 2.5, x + 2.5, p["clips"], 0)
    set_dynamic(o, component_rules={"fixed_parts": ["channel_profile", "diffusing_cover", "led_strip_inside"], "stretch_zone": ["channel_profile", "diffusing_cover", "led_strip_inside"], "repeat_modules": ["mounting_clip_%02d" % i for i in range(count)], "material_slots": {"rail": "metal", "diffuser": "opal", "clips": "metal"}, "anchor_rules": {"concealed_power_supply_required": True}})
    return o


def install(register):
    p = {"length": number("length", 185, 70, 310, "Linear cove fixture length"), "channel_width": number("channel_width", 6.5, 5, 10, "U profile outside width"), "height": number("height", 3.5, 3, 5, "Cove profile depth"), "frame": choice("metal_dark", ("metal_dark", "stainless"), "Aluminium channel approximation"), "diffuser": choice("glass_opal", ("glass_opal", "bulb_opal"), "Translucent lens"), "clips": choice("stainless", ("stainless", "metal_dark"), "Separate installation clip finish")}
    md = {"bbox_cm": {"min": [-92.5, -3.4, 0], "max": [92.5, 3.4, 3.5], "size": [185, 6.8, 3.5]}, "mount": "ceiling", "role": "lighting", "clearance_cm": {"above": 8}, "support_surfaces": [], "description": "Linear LED cove channel with real U profile, separate opal diffuser and repeated mounting clips; power and thermal calculations not certified."}
    register("strip_light", "cove", cove, p, md, [{"relation": "ceiling", "description": "Conceal in cove with power-supply and service access; never claim electrical approval."}], catalog_label_params=["length", "frame", "diffuser"])
