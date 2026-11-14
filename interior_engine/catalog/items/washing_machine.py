"""S1 slot 80: washing_machine/front_load, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared batch 74-83).
Cabinet with rounded (12 mm) edges and a separate worktop lid on adjustable feet; a full control
fascia with a detergent drawer (three-compartment front + finger recess), a large program dial
with a pointer and a ring of program marks, a display, four option buttons and a start button;
a porthole door (chrome ring, glass, dark gasket) in front of a perforated stainless drum face,
a hinge block and door latch, and a service hatch. Everything stays inside the declared
width x depth x height box. Front = -Y, centred on x=y=0, floor at z=0. Inputs in cm.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items import _win_batch_74_83 as base


def _disc_y(o, name, r, dep, x, y, z, mat, bevel=.9, verts=48):
    ob = cylinder(o, name, r, dep, (x, y, z), mat, verts, bevel)
    ob.rotation_euler[0] = math.pi / 2
    return ob


def generate(p):
    o = root("washing_machine_front_load")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    foot = 1.5
    yfc = -d / 2 + 4.6                  # cabinet front plane (door / fascia stand proud of it)
    lid_t = 1.6
    body_h = h - foot - lid_t
    cube(o, "washer_chassis", (w, d / 2 - yfc, body_h), (0, (yfc + d / 2) / 2, foot + body_h / 2), m, 12, 3)
    cube(o, "worktop_lid", (w, d / 2 - yfc + .4, lid_t), (0, (yfc + d / 2) / 2 - .2, h - lid_t / 2), m, 6, 3)
    for i, x in enumerate((-w / 2 + 5, w / 2 - 5)):
        for j, y in enumerate((yfc + 5, d / 2 - 5)):
            cylinder(o, "adjustable_foot_%d_%d" % (i, j), 2.0, foot + .4, (x, y, (foot + .4) / 2), "rubber_black", 24, 2)
    # ---- control fascia across the top of the front
    fz1 = h - lid_t; fz0 = fz1 - 13.0
    fy = yfc - .7
    cube(o, "control_fascia", (w - 1.0, 1.4, fz1 - fz0), (0, fy, (fz0 + fz1) / 2), "metal_light", 4, 3)
    ff = fy - .7                         # fascia face
    zc = (fz0 + fz1) / 2
    # detergent drawer (left)
    dw = w * .30; dx = -w / 2 + 1.5 + dw / 2
    cube(o, "detergent_drawer", (dw, 1.4, 9.0), (dx, ff - .6, zc), m, 5, 3)
    cube(o, "drawer_finger_recess", (dw * .45, .4, 1.6), (dx, ff - 1.3, zc - 2.8), "ceramic_charcoal", 2, 2)
    for k in (-1, 1):
        cube(o, "drawer_compartment_line_%d" % ((k + 1) // 2), (.25, .3, 4.0), (dx + k * dw * .18, ff - 1.3, zc + 1.6), "ceramic_charcoal", 0)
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
    # ---- porthole door
    zd = foot + (fz0 - foot) * .50
    R = min(w * .31, (fz0 - foot) * .42)
    _disc_y(o, "drum_face", R * .80, .6, 0, yfc - .3, zd, "stainless", .5, 64)
    for i in range(18):
        a = i * math.tau / 18
        for rr in (.42, .62):
            _disc_y(o, "drum_perforation_%d_%d" % (i, int(rr * 100)), .35, .3, math.cos(a) * R * rr, yfc - .62, zd + math.sin(a) * R * rr, "ceramic_charcoal", 0, 12)
    for k in range(3):  # drum lifters
        a = k * math.tau / 3 + .5
        lf = cube(o, "drum_lifter_%d" % k, (R * .22, .9, 1.4), (math.cos(a) * R * .55, yfc - .9, zd + math.sin(a) * R * .55), "stainless", 3, 2)
        lf.rotation_euler[1] = -a
    base.ring(o, "seal_gasket", R * .84, .9, (0, yfc - .9, zd), "rubber_black", "y")
    _disc_y(o, "door_window", R * .80, 1.0, 0, yfc - 2.3, zd, "glass", .8, 64)
    chrome = base.ring(o, "outer_door_ring", R, 1.9, (0, yfc - 2.4, zd), "stainless", "y")
    for face in chrome.data.polygons:
        face.use_smooth = True
    base.ring(o, "inner_door_ring", R * .82, .7, (0, yfc - 2.9, zd), "metal_dark", "y")
    cube(o, "door_hinge_block", (4.0, 2.6, 9.0), (-R - 1.0, yfc - 1.3, zd), "metal_dark", 4, 3)
    cube(o, "door_latch_handle", (2.4, 1.6, 6.0), (R + .2, yfc - 3.3, zd), "metal_dark", 5, 3)
    # service hatch, bottom right
    cube(o, "service_hatch", (w * .17, .4, 6.0), (w / 2 - w * .17 / 2 - 3.0, yfc - .2, foot + 7.5), m, 4, 2)
    cube(o, "kick_plinth", (w - 2.0, .4, 2.5), (0, yfc - .2, foot + 1.25 + .2), "rubber_black", 2, 2)
    return base.metadata(o, w, d, h, None, parts={"loading": "front", "hinged_door": True, "detergent_drawer": True,
                                                  "controls": "dial + display + 4 option buttons + start", "wet_drum": "reference only, not operational"})


def install(register):
    w,d,h=60,63,86
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("lacquer_cream",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"washing_machine/front_load: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("washing_machine","front_load",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
