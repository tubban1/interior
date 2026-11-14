"""S1 new distinct Form: wall_key_panel/hooks; Windows candidate S3 implementation.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared night batch).
Wall key rack: a back board with a raised, chamfer-edged centre field and a perimeter bead
(real edge profile), a top ledge in the SAME finish on two brackets, and six real brass J-hooks
(rosette, horizontal shank, curved upturn, ball tip) with about 5 cm of usable projection.
Back on +Y (wall side), front faces -Y, centred on x=0, z=0 at the bottom edge. Inputs in cm.
"""
import math
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items import _win_night_20261113 as base


def generate(p):
    o = root("wall_key_panel_hooks")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    yb = d / 2                          # wall plane
    bt = 1.3                            # back board thickness
    cube(o, "mounting_back", (w, bt, h), (0, yb - bt / 2, h / 2), m, 4.0, 3)
    yf = yb - bt                        # board face
    # raised centre field with a deep chamfer + a thin perimeter bead = visible edge profile
    fz0, fz1 = 1.8, h - 2.6
    cube(o, "raised_field", (w - 4.0, .7, fz1 - fz0), (0, yf - .35, (fz0 + fz1) / 2), m, 5.0, 2)
    yff = yf - .7                       # face of the raised field
    bead = .32
    zb0, zb1 = .9, h - 2.7
    xb = w / 2 - .9
    line(o, "edge_bead", [(-xb, yf - .1, zb0), (xb, yf - .1, zb0), (xb, yf - .1, zb1), (-xb, yf - .1, zb1), (-xb, yf - .1, zb0)], bead * 10, m)
    # top ledge in the same finish, carried on two brackets
    ld = d - bt
    lt = 1.6
    cube(o, "top_mini_shelf", (w, ld, lt), (0, yf - ld / 2, h - lt / 2), m, 2.5, 3)
    cube(o, "ledge_front_lip", (w - 1.0, .6, 1.0), (0, yf - ld + .5, h + .2 - lt), m, 1.5, 2)
    for k, sx in enumerate((-1, 1)):
        x = sx * (w / 2 - 5.0)
        # stepped bracket block under the ledge (tapers toward the front)
        cube(o, "ledge_bracket_%d" % k, (1.6, ld * .70, 2.4), (x, yf - ld * .35, h - lt - 1.2), m, 2.0, 2)
        cube(o, "ledge_bracket_low_%d" % k, (1.6, ld * .35, 1.6), (x, yf - ld * .175, h - lt - 3.2), m, 2.0, 2)
    # six brass J-hooks
    n = 6
    zh = h * .36
    proj = min(5.2, yff - (-d / 2) - .4)        # usable projection from the board face
    rr = .32                                    # 6.4 mm wire
    for i in range(n):
        x = -w * .40 + i * (w * .80 / (n - 1))
        ros = cylinder(o, "hook_rosette_%d" % i, 1.1, .5, (x, yff - .25, zh), "brass", 28, 1.2)
        ros.rotation_euler[0] = math.pi / 2
        pts = [(x, yff - .2, zh), (x, yff - proj * .55, zh - .15)]
        # upturned J: quarter-plus arc of radius 1.1 cm
        R = 1.3
        cy, cz = yff - proj * .55, zh + R - .15
        for k in range(1, 8):
            a = -math.pi / 2 - k * (math.pi * .62 / 7)
            pts.append((x, cy + R * math.cos(a), cz + R * math.sin(a)))
        line(o, "hook_wire_%d" % i, pts, rr * 10, "brass")
        tip = pts[-1]
        cylinder(o, "hook_ball_tip_%d" % i, .48, .9, (x, tip[1], tip[2] + .2), "brass", 20, 3.5)
    set_dynamic(o, component_rules={"fixed_parts": ["mounting_back"], "repeat_modules": ["hook_%d" % i for i in range(n)],
                                    "anchor_rules": {"wall_back_y_cm": d / 2}})
    return o


def install(register):
    spec=base.SPECS["wall_key_panel"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct wall_key_panel/hooks topology; illustrative geometry, not structural or electrical certification."}
    register("wall_key_panel","hooks",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
