"""S1 new distinct Form: vehicle_shelter/carport; Windows candidate S3 implementation.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared night batch).
A gable carport: steel posts on base plates (a middle pair on long spans) carry two perimeter
beams along the long sides, knee braces, sloping rafters to a ridge beam, horizontal purlins,
corrugated metal roof sheets (real trapezoid-wave section, not a flat slab), a two-piece ridge
cap, fascia boards and box gutters with downpipes. The previous butterfly slabs sloped the wrong
way. Centred on x=y=0, floor at z=0, long axis = depth (Y). Inputs in cm.
"""
import math
from interior_engine.catalog.modeling import root, cube, line
from interior_engine.catalog.items._casework import set_dynamic, prism
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items import _win_night_20261113 as base


def _corrugated(o, name, length_x, span_y, mat):
    """Corrugated sheet section (period 7.6 cm, 1.8 cm deep, 0.25 cm thick) in the y-z plane,
    extruded along local X over length_x and centred on the object origin."""
    period, amp, t = 7.6, 1.8, .25
    n = max(2, int(span_y / period))
    step = span_y / (n * 4)
    ys = [-span_y / 2 + i * step for i in range(n * 4 + 1)]
    # trapezoid wave: low crest, rise, high crest, fall
    lvl = [0.0, .5, 1.0, .5]
    bottom = [(y, amp * lvl[i % 4] - amp / 2) for i, y in enumerate(ys)]
    # 2026-11-14 machine QA: a single concave n-gon end cap triangulated into zero-area
    # triangles along the flat crests (12 degenerate faces per sheet). Build the closed
    # section explicitly: wave faces top and bottom, two edge strips, and quad-strip end caps.
    m = len(bottom)
    x0, x1 = -length_x / 2, length_x / 2
    V = []
    for x in (x0, x1):
        V += [(x, y, z) for y, z in bottom]          # bottom row
        V += [(x, y, z + t) for y, z in bottom]      # top row
    b0, t0, b1, t1 = 0, m, 2 * m, 3 * m
    F = []
    for i in range(m - 1):
        F.append((b0 + i, b1 + i, b1 + i + 1, b0 + i + 1))      # underside
        F.append((t0 + i, t0 + i + 1, t1 + i + 1, t1 + i))      # top side
        F.append((b0 + i, b0 + i + 1, t0 + i + 1, t0 + i))      # end cap at x0
        F.append((b1 + i, t1 + i, t1 + i + 1, b1 + i + 1))      # end cap at x1
    F.append((b0, t0, t1, b1))                                   # edge strip at -y
    F.append((b0 + m - 1, b1 + m - 1, t1 + m - 1, t0 + m - 1))   # edge strip at +y
    F = [tuple(reversed(f)) for f in F]                          # outward-facing winding
    return mesh_object(o, name, V, F, [mat], smooth=False)


def generate(p):
    o = root("vehicle_shelter_carport")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    xs = w / 2 - 7.0                   # sheet eave edge (gutter beyond it, to w/2)
    rise = max(16.0, w * .075)
    t = rise / xs
    slope = math.atan(t)
    ztop = lambda x: h - 1.4 - abs(x) * t   # top of the roof sheet at |x|
    xb = w / 2 - 22.0                  # post / perimeter beam line
    beam_top = ztop(xb) - 22.0
    beam_h = 20.0
    post_top = beam_top - beam_h / 2
    # ---- posts with base plates, mid pair on long spans
    ys_post = [-d / 2 + 15, d / 2 - 15] + ([0.0] if d > 400 else [])
    for ix, sx in enumerate((-1, 1)):
        for jy, y in enumerate(sorted(ys_post)):
            cube(o, "post_%d_%d" % (ix, jy), (12, 12, post_top), (sx * xb, y, post_top / 2), m, 2.5)
            cube(o, "base_plate_%d_%d" % (ix, jy), (22, 22, 1.2), (sx * xb, y, .6), "stainless", 1.5)
            for k, dy in enumerate((-1, 1)):
                if (y + dy * 45) < -d / 2 + 5 or (y + dy * 45) > d / 2 - 5:
                    continue
                line(o, "knee_brace_%d_%d_%d" % (ix, jy, k), [(sx * xb, y + dy * 5, beam_top - beam_h - 45),
                                                              (sx * xb, y + dy * 48, beam_top - beam_h + 1)], 28, m)
        # perimeter beam along the long side
        cube(o, "perimeter_beam_%d" % ix, (12, d - 6, beam_h), (sx * xb, 0, beam_top - beam_h / 2), m, 2.5)
    # ---- rafters (sloping), ridge beam, purlins
    nr = max(4, int(round(d / 90.0)))
    ys_r = [-d / 2 + 8 + k * (d - 16) / nr for k in range(nr + 1)]
    xr_out = xs - 6.4
    Lr = xr_out / math.cos(slope)
    for k, y in enumerate(ys_r):
        for ix, sx in enumerate((-1, 1)):
            xc = sx * xr_out / 2
            r = cube(o, "rafter_%02d_%d" % (k, ix), (Lr, 6, 14), (xc, y, ztop(xr_out / 2) - 15), m, 2.0)
            r.rotation_euler[1] = sx * slope
    cube(o, "ridge_beam", (10, d - 10, 16), (0, 0, ztop(0) - 18), m, 2.0)
    for ix, sx in enumerate((-1, 1)):
        for k, f in enumerate((.18, .5, .82)):
            xp = xr_out * f
            cube(o, "purlin_%d_%d" % (ix, k), (6, d - 4, 6), (sx * xp, 0, ztop(xp) - 2.0 - 3.0), m, 1.5)
        # fascia board over the rafter ends
        xf = xs - 5.2
        cube(o, "fascia_%d" % ix, (2.4, d, 20), (sx * xf, 0, ztop(xf) - 12), m, 2.0)
    # ---- corrugated roof sheets
    Ls = xs / math.cos(slope) + 1.0
    for ix, sx in enumerate((-1, 1)):
        sh = _corrugated(o, "roof_sheet_%d" % ix, Ls, d, "metal_light")
        sh.location = (sx * xs / 2 / 100, 0, (ztop(xs / 2) - 1.1) / 100)
        sh.rotation_euler[1] = sx * slope
        cap = cube(o, "ridge_cap_%d" % ix, (16, d, .6), (sx * 7.4, 0, ztop(7.4) + .3), "metal_light", 1.0)
        cap.rotation_euler[1] = sx * slope
    # ---- box gutters and downpipes
    gx0, gx1 = xs - 4.0, w / 2
    gw = gx1 - gx0
    gz_top = ztop(xs) - 2.4
    gd = 9.0
    for ix, sx in enumerate((-1, 1)):
        cx = sx * (gx0 + gw / 2)
        cube(o, "gutter_floor_%d" % ix, (gw, d, .6), (cx, 0, gz_top - gd + .3), "stainless", 1.0)
        cube(o, "gutter_outer_%d" % ix, (.6, d, gd), (sx * (gx1 - .3), 0, gz_top - gd / 2), "stainless", 1.0)
        cube(o, "gutter_inner_%d" % ix, (.6, d, gd - 2), (sx * (gx0 + .3), 0, gz_top - gd / 2 - 1), "stainless", 1.0)
        for k, sy in enumerate((-1, 1)):
            cube(o, "gutter_end_%d_%d" % (ix, k), (gw, .6, gd), (cx, sy * (d / 2 - .3), gz_top - gd / 2), "stainless", 1.0)
        # downpipe at the front end, dropped to a shoe at the ground
        xp = sx * (gx0 + gw / 2)
        yp = -d / 2 + 15                 # on the front post line, clipped to the post
        line(o, "downpipe_%d" % ix, [(xp, yp, gz_top - gd + .5), (xp, yp, gz_top - gd - 12),
                                     (sx * (xb + 9.5), yp, gz_top - gd - 24), (sx * (xb + 9.5), yp, 12.0),
                                     (sx * (xb + 9.5), yp - 10, 4.0)], 35, "stainless")
        for k, zc in enumerate((post_top * .3, post_top * .7)):
            cube(o, "downpipe_clip_%d_%d" % (ix, k), (7.0, 1.5, 2.0), (sx * (xb + 9.5), yp, zc), "stainless", .6)
    set_dynamic(o, component_rules={"roof_pitch": "gable, %.1f deg, corrugated sheet on purlins and rafters" % math.degrees(slope),
                                    "load_warning": "Illustrative only; no wind/snow/building-code certification"})
    return o


def install(register):
    spec=base.SPECS["vehicle_shelter"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct vehicle_shelter/carport topology; illustrative geometry, not structural or electrical certification."}
    register("vehicle_shelter","carport",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
