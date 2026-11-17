"""S1 slot 80: washing_machine/front_load, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared batch 74-83).
Cabinet with rounded (12 mm) edges and a separate worktop lid on adjustable feet; a full control
fascia with a detergent drawer (shadow gap, recessed finger pull and pull lip), a large program dial
with a pointer and a ring of program marks, a display, four option buttons and a start button;
a front panel with a real round drum bore (stainless perforated drum wall with three lifters and a
perforated back with a centre boss) behind a rubber gasket; a slim rounded door frame with a
chrome band, integrated grip and hinge block holding a domed glass bowl; a framed service hatch. Everything stays inside the declared
width x depth x height box. Front = -Y, centred on x=y=0, floor at z=0. Inputs in cm.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items import _win_batch_74_83 as base
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.lamp import lathe


def _disc_y(o, name, r, dep, x, y, z, mat, bevel=.9, verts=48):
    ob = cylinder(o, name, r, dep, (x, y, z), mat, verts, bevel)
    ob.rotation_euler[0] = math.pi / 2
    return ob


def _turned_y(o, name, prof, mat, y_base, zc, seg=96):
    """Revolve an (r, a) section about the door axis; a = distance in FRONT of y_base (toward -Y)."""
    ob = lathe(o, name, prof, mat, seg)
    ob.rotation_euler[0] = math.pi / 2          # local +Z -> world -Y
    ob.location = (0, y_base / 100, zc / 100)
    return ob


def _front_shell(o, name, w, z0, z1, y0, y1, zc, r, mats, bevel_mm=8):
    """Front cabinet panel with a real round drum bore (no boolean): a rectangular slab from y0
    (front face) to y1 whose bore of radius r around (0, zc) runs through its full depth.
    Material slot 0 = panel faces, slot 1 = bore wall (the drum)."""
    x0, x1 = -w / 2, w / 2
    def hit(a):
        c, s = math.cos(a), math.sin(a)
        t = min((x1 / c) if c > 1e-9 else ((x0 / c) if c < -1e-9 else math.inf),
                ((z1 - zc) / s) if s > 1e-9 else (((z0 - zc) / s) if s < -1e-9 else math.inf))
        return t * c, zc + t * s
    corners = ((x1, z1), (x0, z1), (x0, z0), (x1, z0))
    # 2026-11-17 repair r5 (machine gate: 6 zero-area faces): a spoke landing closer to a cabinet
    # corner than the edge bevel (0.74 cm at the default size, bevel 0.8 cm) made the clamped bevel
    # collapse the sliver between them. Spokes within `keep` of a corner are dropped; the corner
    # spoke itself takes their place, so every outline segment next to a bevelled corner is long.
    keep = max(2.0, bevel_mm * .25)
    angs = [a for a in (2 * math.pi * k / 96 for k in range(96))
            if all(math.hypot(hit(a)[0] - cx, hit(a)[1] - cz) > keep for cx, cz in corners)]
    angs += [math.atan2(cz - zc, cx) % (2 * math.pi) for cx, cz in corners]
    angs.sort()
    n = len(angs)
    V = []
    for a in angs:
        rx, rz = hit(a)
        V.append((rx, rz, r * math.cos(a), zc + r * math.sin(a)))
    verts = []
    for y in (y0, y1):
        for rx, rz, cx, cz in V:
            verts.append((rx, y, rz))      # rect outline
        for rx, rz, cx, cz in V:
            verts.append((cx, y, cz))      # bore circle
    FR, FC, BR, BC = 0, n, 2 * n, 3 * n
    F, FM = [], []
    for i in range(n):
        j = (i + 1) % n
        F.append((FR + i, FR + j, FC + j, FC + i)); FM.append(0)     # front face (-Y)
        F.append((BC + i, BC + j, BR + j, BR + i)); FM.append(0)     # back face (+Y)
        F.append((FR + i, BR + i, BR + j, FR + j)); FM.append(0)     # outer sides
        F.append((FC + i, FC + j, BC + j, BC + i)); FM.append(1)     # bore wall (faces the axis)
    ob = mesh_object(o, name, verts, F, mats, FM, smooth=False, bevel_mm=bevel_mm)
    for poly in ob.data.polygons:
        poly.use_smooth = poly.material_index == 1
    return ob


def generate(p):
    o = root("washing_machine_front_load")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    dark_body = m in ("metal_dark", "walnut", "ceramic_charcoal")
    ring_mat = "stainless" if dark_body else "metal_dark"
    trim_mat = "metal_light" if dark_body else "stainless"
    foot = 1.5
    yfc = -d / 2 + 4.6                  # cabinet front plane (door / fascia stand proud of it)
    lid_t = 1.6
    body_h = h - foot - lid_t
    ztop = h - lid_t
    fz1 = ztop; fz0 = fz1 - 13.0
    # ---- porthole geometry
    zd = foot + (fz0 - foot) * .50
    R = min(w * .38, (fz0 - foot) * .40)       # door outer radius (2026-11-17: 46 cm door, was 37)
    Ro = R * .74                               # drum opening (bore) radius
    D = min(d * .42, 26.0)                     # visible drum depth behind the opening
    # 2026-11-17 repair r3 (drum read as a painted flat disc behind an opaque grey door): the
    # front panel is a real slab with a round bore D deep; the bore wall is the stainless drum
    # with perforations and lifters, closed by a perforated drum back with a centre boss, so the
    # drum has true depth behind a domed glass bowl. The chassis box starts behind the bore.
    _front_shell(o, "front_panel_with_drum", w, foot, ztop, yfc, yfc + D + .3, zd, Ro, [m, "stainless"])
    cube(o, "washer_chassis", (w, d / 2 - (yfc + D), body_h), (0, (yfc + D + d / 2) / 2, foot + body_h / 2), m, 12, 3)
    cube(o, "worktop_lid", (w, d / 2 - yfc + .4, lid_t), (0, (yfc + d / 2) / 2 - .2, h - lid_t / 2), m, 6, 3)
    for i, x in enumerate((-w / 2 + 5, w / 2 - 5)):
        for j, y in enumerate((yfc + 5, d / 2 - 5)):
            cylinder(o, "adjustable_foot_%d_%d" % (i, j), 2.0, foot + .4, (x, y, (foot + .4) / 2), "rubber_black", 24, 2)
    # drum interior: perforated back, centre boss, lifters, perforated wall
    yb = yfc + D
    _disc_y(o, "drum_back", Ro + .3, .6, 0, yb - .4, zd, "stainless", .5, 96)
    _disc_y(o, "drum_centre_boss", R * .11, 1.2, 0, yb - 1.2, zd, "stainless", 2, 48)
    for ring_r, cnt in ((.38, 10), (.62, 16), (.84, 22)):
        for i in range(cnt):
            a = i * math.tau / cnt + (.5 * math.tau / cnt if cnt == 16 else 0)
            _disc_y(o, "drum_back_hole_%d_%02d" % (int(ring_r * 100), i), .32, .2, math.cos(a) * Ro * ring_r,
                    yb - .75, zd + math.sin(a) * Ro * ring_r, "ceramic_charcoal", 0, 12)
    for row, f in enumerate((.32, .56, .80)):
        for i in range(20):
            a = (i + .5 * (row % 2)) * math.tau / 20
            hole = cylinder(o, "drum_wall_hole_%d_%02d" % (row, i), .32, .2,
                            (math.cos(a) * (Ro - .04), yfc + D * f, zd + math.sin(a) * (Ro - .04)), "ceramic_charcoal", 12, 0)
            hole.rotation_euler[1] = math.pi / 2 - a
    for k in range(3):
        a = k * math.tau / 3 + .5
        L = D - 4.5
        lf = cube(o, "drum_lifter_%d" % k, (1.8, L, 3.2), (math.cos(a) * (Ro - .8), yfc + 2.5 + L / 2, zd + math.sin(a) * (Ro - .8)), "stainless", 6, 3)
        lf.rotation_euler[1] = -a
    base.ring(o, "door_seal_gasket", Ro + .4, .8, (0, yfc + .2, zd), "rubber_black", "y")
    # ---- slim modern door: rounded frame (2.95 cm proud, was 4.3), domed glass bowl, chrome band
    fr = [(R * .69, .5), (R - .6, .5), (R - .15, .65), (R, 1.1), (R, 1.8), (R - .2, 2.4), (R - .8, 2.8),
          (R * .86, 2.95), (R * .76, 2.9), (R * .71, 2.65), (R * .69, 2.2), (R * .69, .5)]
    _turned_y(o, "door_frame", fr, ring_mat, yfc, zd)
    # bowl glass: 0.6 cm wall, convex side reaching 4.5 cm into the drum (EEVEE + three.js read it)
    bowl = [(0, -4.5), (R * .38, -3.5), (R * .55, -1.5), (R * .66, .5), (R * .72, 2.0), (R * .72, 2.5),
            (R * .66, 2.5), (R * .60, .9), (R * .50, -1.0), (R * .34, -2.9), (0, -3.9)]
    _turned_y(o, "door_glass_bowl", bowl, "glass", yfc, zd)
    base.ring(o, "door_glass_seal", R * .70, .32, (0, yfc - 2.55, zd), "rubber_black", "y")
    base.ring(o, "door_chrome_band", R - .05, .3, (0, yfc - 1.45, zd), trim_mat, "y")
    cube(o, "door_handle_grip", (2.0, 1.0, 10.0), (R * .92, yfc - 2.75, zd), ring_mat, 4, 3)
    cube(o, "door_hinge_block", (3.0, 2.4, 8.0), (-R - .6, yfc - 1.2, zd), ring_mat, 4, 3)
    # ---- control fascia across the top of the front
    fy = yfc - .65
    cube(o, "control_fascia", (w - 1.0, 1.4, fz1 - fz0), (0, fy, (fz0 + fz1) / 2), "metal_light", 4, 3)
    ff = fy - .7                         # fascia face
    zc = (fz0 + fz1) / 2
    # detergent drawer (left, inset from the edge): shadow gap, front, recessed finger pull, pull lip
    dw = w * .28; dx = -w / 2 + 3.2 + dw / 2
    cube(o, "detergent_drawer_gap", (dw + .6, .6, 9.6), (dx, ff - .25, zc), "ceramic_charcoal", 1, 2)
    cube(o, "detergent_drawer", (dw, 1.0, 6.4), (dx, ff - .6, zc + 1.3), m, 3, 3)
    cube(o, "drawer_finger_recess", (dw - 1.2, .5, 1.7), (dx, ff - .35, zc - 2.7), "ceramic_charcoal", 1, 2)
    cube(o, "drawer_pull_lip", (dw, 1.5, 1.0), (dx, ff - .85, zc - 4.0), m, 3, 3)
    # program dial with chrome ring, pointer and a ring of program marks
    gx = -w * .02
    _disc_y(o, "program_dial_ring", 3.9, .8, gx, ff - .4, zc, "stainless", .8)
    _disc_y(o, "program_dial", 3.1, 2.4, gx, ff - 1.2, zc, "stainless", 4, 64)
    cube(o, "program_dial_pointer", (.5, .4, 2.0), (gx, ff - 2.25, zc + 1.6), "ceramic_charcoal", .5, 2)
    for k in range(12):
        a = math.pi * (.15 + .7 * k / 11) + math.pi / 2
        _disc_y(o, "program_mark_%02d" % k, .32, .3, gx + 5.0 * math.cos(a) * -1, ff - .15, zc + 5.0 * math.sin(a) * .9 - .4, "ceramic_charcoal", .3, 12)
    # display, option buttons, start/pause
    sx = w * .25
    cube(o, "display_window", (w * .17, .5, 3.4), (sx, ff - .25, zc + 2.4), "ceramic_charcoal", 3, 2)
    for k in range(4):
        _disc_y(o, "option_button_%d" % k, .75, .9, sx - w * .06 + k * w * .04, ff - .45, zc - 2.6, "stainless", .5, 24)
    _disc_y(o, "start_pause_button", 1.35, 1.1, w / 2 - 5.0, ff - .55, zc - .6, "ceramic_charcoal", .8, 32)
    # service hatch, bottom right: proud panel in a dark shadow-gap frame with a finger notch
    hw, hh = w * .17, 6.5
    hx, hz = w / 2 - hw / 2 - 3.0, foot + 7.5
    cube(o, "service_hatch_gap", (hw + .5, .3, hh + .5), (hx, yfc - .1, hz), "ceramic_charcoal", 1, 2)
    cube(o, "service_hatch", (hw, .5, hh), (hx, yfc - .3, hz), m, 2, 2)
    cube(o, "hatch_finger_notch", (2.4, .2, .5), (hx, yfc - .6, hz + hh / 2 - .7), "ceramic_charcoal", .5, 2)
    cube(o, "kick_plinth", (w - 2.0, .4, 2.5), (0, yfc - .2, foot + 1.25 + .2), "rubber_black", 2, 2)
    return base.metadata(o, w, d, h, None, parts={"loading": "front", "hinged_door": True, "detergent_drawer": True,
                                                  "drum": "stainless bore %.0f cm deep with lifters and perforations behind a domed glass bowl" % D,
                                                  "controls": "dial + display + 4 option buttons + start", "wet_drum": "reference only, not operational"})


def install(register):
    w,d,h=60,63,86
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("lacquer_cream",base.MATS,"Native PBR finish for exterior body")
    }
    # default-parameter bbox: the program dial pointer is the frontmost part (front plane + 0.80 cm)
    metadata={"bbox_cm":{"min":[-w/2,-d/2+.80,0],"max":[w/2,d/2,h],"size":[w,d-.80,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"washing_machine/front_load: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("washing_machine","front_load",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
