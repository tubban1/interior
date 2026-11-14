"""S1 new distinct Form: utility_cart/three_tier; Windows candidate S3 implementation.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared night batch).
Three pressed metal trays with raised lips and a rolled rim, corner posts that pass through the
tray corners and stop at one uniform height under rubber caps, a tube-gauge push handle that
continues the two +X posts, and swivel casters with forks (wheels touch z=0).
Footprint centred on x=y=0, floor at z=0, inputs in cm.
"""
import math
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items import _win_night_20261113 as base


def _caster(o, i, j, x, y, top_z):
    r = 4.6
    wh = cylinder(o, "caster_wheel_%d_%d" % (i, j), r, 2.6, (x, y, r), "rubber_black", 40, 1.2)
    wh.rotation_euler[0] = math.pi / 2
    hub = cylinder(o, "caster_hub_%d_%d" % (i, j), r * .45, 2.9, (x, y, r), "stainless", 24, .6)
    hub.rotation_euler[0] = math.pi / 2
    for s in (-1, 1):  # fork cheeks either side of the wheel, up to the swivel plate
        cube(o, "caster_fork_%d_%d_%d" % (i, j, (s + 1) // 2), (2.2, .5, top_z - r + 1.0), (x, y + s * 1.7, (top_z + r) / 2 - .5), "metal_dark", .8)
    cube(o, "caster_swivel_plate_%d_%d" % (i, j), (5.2, 5.2, .8), (x, y, top_z + .4), "metal_dark", 1.0)
    cylinder(o, "caster_kingpin_%d_%d" % (i, j), 1.2, 1.4, (x, y, top_z + 1.5), "stainless", 20, .4)


def _tray(o, k, w, d, z, m):
    tw, td = w - 3.0, d - 1.4
    lip = 4.6; t = .8
    cube(o, "tray_floor_%d" % k, (tw, td, 1.2), (0, 0, z + .6), m, 2.0)
    for sy in (-1, 1):
        cube(o, "tray_lip_side_%d_%d" % (k, (sy + 1) // 2), (tw, t, lip), (0, sy * (td / 2 - t / 2), z + lip / 2), m, 1.5)
    for sx in (-1, 1):
        cube(o, "tray_lip_end_%d_%d" % (k, (sx + 1) // 2), (t, td - 2 * t, lip), (sx * (tw / 2 - t / 2), 0, z + lip / 2), m, 1.5)
    # rolled (hemmed) rim: one closed tube ring along the top of the lips
    hx, hy, zr = tw / 2 - .4, td / 2 - .4, z + lip
    line(o, "tray_rolled_rim_%d" % k, [(-hx, -hy, zr), (hx, -hy, zr), (hx, hy, zr), (-hx, hy, zr), (-hx, -hy, zr)], 5.5, m)
    # three pressed stiffening ribs in the tray floor
    for r in range(3):
        y = (r - 1) * td * .26
        cube(o, "tray_rib_%d_%d" % (k, r), (tw - 12, 1.6, .5), (0, y, z + 1.35), m, 1.2)
    return z + lip


def generate(p):
    o = root("utility_cart_three_tier")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    px, py = w / 2 - 5, d / 2 - 5
    caster_top = 10.0
    tiers = (h * .22, h * .50, h * .76)
    top_rim = tiers[-1] + 4.6
    post_top = top_rim + 2.0          # one uniform height for every post
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            x, y = sx * px, sy * py
            _caster(o, i, j, x, y, caster_top)
            zb = caster_top + .8
            cylinder(o, "post_%d_%d" % (i, j), 1.35, post_top - zb, (x, y, (zb + post_top) / 2), m, 32, 1.0)
            if sx < 0:  # free posts get a domed rubber end cap
                cylinder(o, "post_cap_%d_%d" % (i, j), 1.6, 1.6, (x, y, post_top + .7), "rubber_black", 32, 3.0)
    for k, z in enumerate(tiers):
        _tray(o, k, w, d, z, m)
    # push handle: 25 mm tube that continues the two +X posts and bends out into a grip
    xh = w / 2 - 1.6; zg = h - 1.6
    line(o, "push_handle_tube", [(px, -py, post_top - 1.0), (px, -py, h - 8.0), (xh, -py + 2.5, zg),
                                 (xh, py - 2.5, zg), (px, py, h - 8.0), (px, py, post_top - 1.0)], 12.5, "stainless")
    line(o, "push_handle_grip", [(xh, -py + 7.0, zg), (xh, py - 7.0, zg)], 15.5, "rubber_black")
    for sy in (-1, 1):
        cylinder(o, "handle_post_collar_%d" % ((sy + 1) // 2), 1.75, 3.0, (px, sy * py, post_top - 1.0), "metal_dark", 32, .8)
    base.support(o, w - 10, d - 9, tiers[-1] + 1.2, load=20)
    return o


def install(register):
    spec=base.SPECS["utility_cart"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct utility_cart/three_tier topology; illustrative geometry, not structural or electrical certification."}
    register("utility_cart","three_tier",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
