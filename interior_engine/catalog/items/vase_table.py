"""Independent S1 parametric form vase_table/small, Windows slots 111-120.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared batch 111-120).
A small square plant / vase stand: a 2.6 cm slab top, a shallow apron frame, four tapered turned
legs (3.4 -> 2.4 cm) with a slight outward splay that stand ON the floor (z=0), and a lower
display shelf that the legs pass through. The unexplained hanging ceramic cup was removed.
Centred on x=y=0, floor at z=0. Inputs in cm.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root, cube
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items import _win_batch_111_120 as base


def generate(p):
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    o = root("vase_table_small")
    tt = 2.6                                  # slab top thickness
    ztop0 = h - tt                            # underside of the top
    cube(o, "top_plate", (w, d, tt), (0, 0, h - tt / 2), m, 3.0, 3)
    ix, iy = w / 2 - 3.2, d / 2 - 3.2          # leg centres under the top
    splay = 1.4                               # outward offset at the floor
    r0, r1 = 1.2, 1.7                         # foot / top radius
    apron_h = 4.5
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            foot = (sx * (ix + splay), sy * (iy + splay), 0.0)
            head = (sx * ix, sy * iy, ztop0 + .2)
            tilt = math.atan2(splay * math.sqrt(2), head[2])
            # lift the foot by the tilt so the rounded foot rim touches, never pierces, z=0
            foot = (foot[0], foot[1], r0 * math.sin(tilt))
            rod(o, "leg_%d_%d" % (i, j), foot, head, r0, r1, m, 24, .3)
    # apron frame tenoned between the legs under the top
    za = ztop0 - apron_h / 2
    for sy in (-1, 1):
        cube(o, "apron_long_%d" % ((sy + 1) // 2), (2 * ix - 2.4, 1.6, apron_h), (0, sy * (iy - .2), za), m, 1.5, 2)
    for sx in (-1, 1):
        cube(o, "apron_short_%d" % ((sx + 1) // 2), (1.6, 2 * iy - 2.4, apron_h), (sx * (ix - .2), 0, za), m, 1.5, 2)
    # lower display shelf, legs pass through its corners
    zs = h * .30
    k = (ztop0 + .2 - zs) / (ztop0 + .2)      # leg position at the shelf height
    sx_half = ix + splay * k
    sy_half = iy + splay * k
    cube(o, "lower_shelf", (2 * sx_half + 1.0, 2 * sy_half + 1.0, 1.8), (0, 0, zs), m, 2.0, 3)
    return base.finish(o, "square slab-top vase stand on four tapered splayed legs with apron and lower shelf")


def install(register):
    w,d,h=25,25,43
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",base.FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for vase_table/small; reference asset only, no safety certification."}
    register("vase_table","small",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
