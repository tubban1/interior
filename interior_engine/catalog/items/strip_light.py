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

2026-11-19 repair r15 (review: diffuser a flat opaque cream slab with no glow, power lead a tiny
stub with nothing at the left end, clips read as grey tabs on the side face not attached to the
mounting surface):
- the opal dome is graded in three lit bands (bright warm core over the LED row, softer mid band,
  dim milky shoulders under the lips) so it reads as a lit translucent diffuser;
- both ends get matching moulded caps with a raised face panel; the left cap carries a blanking
  plug, the right cap a hex-nut cable gland with strain-relief boot whose lead bends down into a
  rubber grommet in the mounting surface;
- each clip is a stainless saddle bracket with screw flanges flat on the mounting surface and two
  slotted pan-head screws, ears hugging the profile walls and snap hooks over the lips (the
  profile top sits one clip thickness below the overall height so the hooks stay inside it).

2026-11-19 repair r17 (review: lead a ~2 cm stub into a grommet, clips 9.1 cm wide grey tabs with
exposed screws, asymmetric plug/gland ends):
- both moulded end caps are identical (blanking plug removed);
- the right cap's gland feeds a real lead that S-bends down onto the mounting surface, runs flat
  7 cm and ends in an inline IP connector with a metal coupling ring (grommet removed);
- clips are low-profile spring saddles: a strap under the channel and sprung ears flush on both
  walls to ~60 % height, 1.5 mm proud, no flanges or visible screws (bbox width 9.1 -> 6.8 cm).
"""
import math
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic, prism
from interior_engine.catalog.items.tableware import material_variant, use_material

CLIP_T = .15      # spring clip sheet thickness (cm)
CLIP_L = 2.0      # spring clip length along the rail (cm)
SPRING = .2       # clip strap under the channel = channel stand-off from the surface (cm)
CAP_PROUD = .06   # moulded end caps stand this much proud of the profile top/bottom (cm)
WALL = .2         # aluminium wall thickness (cm)
LIP = .6          # inward lip width (cm)
CAP = .8          # moulded end cap thickness (cm)
NUT, BOOT = .4, 1.0   # gland hex nut and strain-relief boot lengths (cm)
LEAD_R = .25      # power lead radius (cm)
RUN = 7.0         # flat lead run on the mounting surface (cm)
CONN, CONN_R = 2.8, .5  # inline IP connector length and radius (cm)


def _glow(base, tier):
    """Lit satin-opal band (r15): tier 0 = bright warm core over the LED row, 1 = mid band,
    2 = dim milky shoulder. Graded emission so the dome reads lit and translucent, not a slab."""
    import bpy
    key = "strip_diffuser_glow_r15_%s_%d" % (base, tier)
    done = bpy.data.materials.get("Interior/" + key) is not None
    col = ("#FDF0DC", "#EED6B2", "#D2B288")[tier]
    m = material_variant(base, key, color=col, rough=(.32, .4, .5)[tier])
    if not done:
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Emission Color"].default_value = ((1.0, .82, .60, 1.0), (1.0, .70, .40, 1.0), (.90, .56, .28, 1.0))[tier]
        p.inputs["Emission Strength"].default_value = (8.0, 3.0, .6)[tier]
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


def _xcyl(o, part, r, depth, cx, cz, mat, verts=32, bevel=.5):
    """Cylinder lying along X centred at (cx, 0, cz)."""
    c = cylinder(o, part, r, depth, (cx, 0, cz), mat, verts, bevel)
    c.rotation_euler[1] = math.pi / 2
    return c


def cove(p):
    """2026-11-19 r17: graded lit opal dome; identical moulded end caps (no odd plug); the right cap
    feeds a real lead (gland + boot, S-bend down onto the mounting surface, flat run, inline IP
    connector); low-profile spring saddle clips under the channel, flush with the walls, screws
    hidden beneath the profile."""
    o = root("strip_light_cove"); l = p["length"]; w = p["channel_width"]; h = p["height"]; f = p["frame"]
    a = w / 2; zb = SPRING
    hp = h - CAP_PROUD                      # profile top: the moulded caps stand CAP_PROUD above it
    zc = zb + (hp - zb) * .5                # gland axis on the right cap
    R = (zc - LEAD_R) / 2                   # S-bend radius: two quarter arcs from zc down to the surface
    # x layout: left cap | channel | right cap | gland nut + boot | S-bend | flat run | inline connector
    xl = -l / 2 + .18                       # outer face of the left cap (its face panel stands .18 proud)
    x0 = xl + CAP                           # channel start
    xg = l / 2 - CONN - RUN - 2 * R - BOOT - NUT  # outer face of the right cap
    x1 = xg - CAP                           # channel end
    alu = _anodised(f)
    # U profile with inward lips, counter-clockwise in (y, z)
    prof = [(-a, zb), (a, zb), (a, hp), (a - LIP, hp), (a - LIP, hp - WALL), (a - WALL, hp - WALL),
            (a - WALL, zb + WALL), (-a + WALL, zb + WALL), (-a + WALL, hp - WALL), (-a + LIP, hp - WALL),
            (-a + LIP, hp), (-a, hp)]
    use_material(prism(o, "channel_profile", prof, x0 - .05, x1 + .05, f, 0), alu)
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
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            CF.append(tuple(c + k for k in q))
    mesh_object(o, "led_chips", CV, CF, ["bulb_string_lit"], smooth=False)
    # domed opal diffuser held under the lips, its crown visible between them; graded lit bands
    di = a - WALL - .01; dl = a - LIP + .01; zt = hp - WALL - .01; zl = hp - 1.1
    N = 16
    dome = [(dl * math.cos(math.pi * k / N), zt + (hp - .06 - zt) * math.sin(math.pi * k / N)) for k in range(1, N)]
    dprof = [(-di, zl), (di, zl), (di, zt), (dl, zt)] + dome + [(-dl, zt), (-di, zt)]
    dif = prism(o, "diffusing_cover", dprof, x0 - .05, x1 + .05, p["diffuser"], 0)
    me = dif.data
    me.materials[0] = _glow(p["diffuser"], 2)
    me.materials.append(_glow(p["diffuser"], 1))
    me.materials.append(_glow(p["diffuser"], 0))
    for poly in me.polygons:
        cy, cz = poly.center.y * 100, poly.center.z * 100
        if cz > zt + .005 and abs(poly.normal.x) < .5:
            r = abs(cy) / dl
            poly.material_index = 2 if r < .36 else 1 if r < .72 else 0
        for_smooth = cz > zt + .005 and abs(poly.normal.x) < .5
        poly.use_smooth = for_smooth
    # identical moulded end caps, a little proud of the profile all round, each with a raised face panel
    zcb = zb - CAP_PROUD
    for side, xo, sgn in (("left", xl, -1), ("right", xg, 1)):
        cube(o, "seal_cap_" + side, (CAP, w + .16, h - zcb), (xo - sgn * CAP / 2, 0, (zcb + h) / 2), "vinyl_charcoal", 1.8, 3)
        cube(o, "seal_cap_face_" + side, (.24, w - 1.2, h - zcb - 1.0), (xo + sgn * .06, 0, (zcb + h) / 2), "vinyl_charcoal", .8, 2)
    # right: hex-nut cable gland + strain-relief boot; the lead S-bends down onto the mounting surface,
    # runs flat and ends in an inline IP-rated connector (the feed from the concealed driver)
    _xcyl(o, "cable_gland_nut", .7, NUT + .1, xg + NUT / 2 + .1, zc, "metal_dark", 6, .4)
    _xcyl(o, "cable_gland", .46, BOOT + .05, xg + NUT + BOOT / 2 + .1, zc, "rubber_black", 32, .5)
    xs = xg + NUT + BOOT + .1                  # lead leaves the boot
    xc0 = l / 2 - CONN                         # connector boot start
    zk = CONN_R + .05                          # connector axis (ring rests on the surface)
    lead = [(xs - .6, 0, zc)]
    lead += [(xs + R * math.sin(math.pi / 2 * k / 8), 0, zc - R + R * math.cos(math.pi / 2 * k / 8)) for k in range(1, 9)]
    lead += [(xs + 2 * R - R * math.cos(math.pi / 2 * k / 8), 0, LEAD_R + R - R * math.sin(math.pi / 2 * k / 8)) for k in range(1, 9)]
    lead += [(xc0 - 1.6, 0, LEAD_R), (xc0 - .9, 0, LEAD_R + .08), (xc0 - .35, 0, zk - .08), (xc0 + .5, 0, zk)]
    line(o, "power_lead", lead, LEAD_R * 10, "cable_dark")
    _xcyl(o, "lead_connector_boot", .36, .9, xc0 + .45, zk, "rubber_black", 32, .5)
    _xcyl(o, "lead_connector_body", CONN_R, CONN - .8, l / 2 - (CONN - .8) / 2, zk, "rubber_black", 32, 1.0)
    _xcyl(o, "lead_connector_ring", CONN_R + .05, .35, xc0 + 1.25, zk, "metal_dark", 32, .4)
    # low-profile spring saddle clips: strap under the channel (screwed to the surface, screw hidden
    # beneath the profile), sprung ears flush against both walls up to ~60 % of the profile height
    count = max(2, int(l / 62) + 1)
    b = a + CLIP_T; ai = a - .01; ze = zb + (hp - zb) * .6
    cprof = [(-b, 0), (b, 0), (b, ze), (ai, ze), (ai, zb), (-ai, zb), (-ai, ze), (-b, ze)]
    names = []
    for i in range(count):
        x = x0 + 16 + (x1 - x0 - 32) * i / (count - 1)
        names.append("mounting_clip_%02d" % i)
        prism(o, names[-1], cprof, x - CLIP_L / 2, x + CLIP_L / 2, p["clips"], .4)
    set_dynamic(o, component_rules={"fixed_parts": ["channel_profile", "diffusing_cover", "led_strip_inside"], "stretch_zone": ["channel_profile", "diffusing_cover", "led_strip_inside"], "repeat_modules": names, "material_slots": {"rail": "metal", "diffuser": "opal", "clips": "metal"}, "anchor_rules": {"concealed_power_supply_required": True}})
    return o


def install(register):
    p = {"length": number("length", 185, 70, 310, "Linear cove fixture length"), "channel_width": number("channel_width", 6.5, 5, 10, "U profile outside width"), "height": number("height", 3.5, 3, 5, "Cove profile depth"), "frame": choice("metal_dark", ("metal_dark", "stainless"), "Aluminium channel approximation"), "diffuser": choice("glass_opal", ("glass_opal", "bulb_opal"), "Translucent lens"), "clips": choice("stainless", ("stainless", "metal_dark"), "Separate installation clip finish")}
    md = {"bbox_cm": {"min": [-92.5, -3.4, 0], "max": [92.5, 3.4, 3.5], "size": [185, 6.8, 3.5]}, "mount": "ceiling", "role": "lighting", "clearance_cm": {"above": 8}, "support_surfaces": [], "description": "Linear LED cove channel with real U profile, separate opal diffuser and repeated mounting clips; power and thermal calculations not certified."}
    register("strip_light", "cove", cove, p, md, [{"relation": "ceiling", "description": "Conceal in cove with power-supply and service access; never claim electrical approval."}], catalog_label_params=["length", "frame", "diffuser"])
