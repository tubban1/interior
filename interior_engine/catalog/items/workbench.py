"""S1 new distinct Form: workbench/metal; Windows candidate S3 implementation.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared night batch).
Same frame as before (square steel legs, aprons, rear tool backboard with hooks, solid oak
worktop) but the placeholder "vise" box and wire on the worktop corner were removed, and the
lower shelf is now a folded galvanised-steel sheet (down-turned front / back flanges) on a
rail frame between the legs instead of a flat grey slab. Front = -Y, centred on x=y=0, floor at z=0. Inputs in cm.
"""
from interior_engine.catalog.modeling import root, cube, line
from interior_engine.catalog.items import _win_night_20261113 as base


def generate(p):
    o = root("workbench_metal")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    top = h - 4
    part, bar = base.part, base.bar
    part(o, "solid_worktop", (w, d, 4), (0, 0, h - 2), "oak", 3)
    for x in (-w / 2 + 6, w / 2 - 6):
        for y in (-d / 2 + 5, d / 2 - 5):
            part(o, "square_leg_%s_%s" % (x, y), (5, 5, top), (x, y, top / 2), m)
            # levelling foot
            cube(o, "levelling_foot_%s_%s" % (x, y), (6.5, 6.5, .8), (x, y, .4), "rubber_black", 1.5, 2)
    # folded sheet-steel lower shelf on two cross rails between the leg pairs
    zs = 23.0
    sw, sd = w - 15.0, d - 10.0
    for k, x in enumerate((-w / 2 + 6, w / 2 - 6)):
        part(o, "shelf_rail_%d" % k, (3.0, d - 10, 4.0), (x, 0, zs - 3.3), m)
    for k, y in enumerate((-d / 2 + 5, d / 2 - 5)):
        part(o, "shelf_long_rail_%d" % k, (w - 13, 3.0, 3.0), (0, y, zs - 2.8), m)
    part(o, "lower_utility_shelf", (sw + 2.0, sd, 1.2), (0, 0, zs - .6), "metal_light", .8)
    for k, sy in enumerate((-1, 1)):
        part(o, "shelf_flange_%d" % k, (sw + 2.0, .9, 4.0), (0, sy * (sd / 2 - .45), zs - 2.0), "metal_light", .6)
    for y in (-d / 2 + 5, d / 2 - 5):
        part(o, "apron_%s" % y, (w - 13, 3, 12), (0, y, h - 10), m)
    part(o, "tool_backboard", (w - 8, 2, h * .38), (0, d / 2 - 1.5, h * .76), "metal_dark")
    for i in range(7):
        x = -w * .39 + i * (w * .78 / 6)
        bar(o, "tool_hook_%d" % i, (x, d / 2 - 2, h * .81), (x, d / 2 - 14, h * .81), "stainless", 4)
    base.support(o, w - 6, d - 6, h, load=120)
    return o


def install(register):
    spec=base.SPECS["workbench"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct workbench/metal topology; illustrative geometry, not structural or electrical certification."}
    register("workbench","metal",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
