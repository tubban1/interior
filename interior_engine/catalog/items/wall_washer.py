"""S1 new distinct Form: wall_washer/linear; Windows candidate S3 implementation.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared night batch).
Linear wall washer on two stand-off arms: a profiled extrusion (flat underside, rounded front
nose, a sloped emitter face turned up / back toward the wall) with a recessed light slot holding
an opal diffuser lens and an internal reflector lip, aluminium end caps, and wall plates.
Back on +Y (wall side), front faces -Y, centred on x=0, z=0 at the underside. Inputs in cm.
"""
import math
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items._casework import set_dynamic, prism
from interior_engine.catalog.items import _win_night_20261113 as base


def _housing_profile(y0, y1, hz):
    """(y, z) section, counter-clockwise seen from +X: flat underside, rounded front nose,
    flat top band, then the emitter slope falling toward the wall-side back edge."""
    dep = y1 - y0
    pts = [(y0 + 1.2, 0.0), (y1, 0.0), (y1, hz * .38)]
    # emitter slope from the back edge up to the top band
    pts += [(y1 - dep * .58, hz * .92)]
    # flat top band toward the front
    pts += [(y0 + 2.2, hz)]
    # rounded front nose
    for k in range(1, 6):
        a = math.pi / 2 + k * (math.pi / 2) / 6
        pts.append((y0 + 2.2 + 2.2 * math.cos(a), hz - 2.2 + 2.2 * math.sin(a)))
    pts += [(y0, hz * .25), (y0 + .35, .35)]
    return pts


def generate(p):
    o = root("wall_washer_linear")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    hz = h * .80                         # housing height
    y0 = -d / 2                          # front nose
    y1 = -d / 2 + d * .62                # housing back edge (stand-off gap to the wall behind)
    cap = 1.2                            # aluminium end caps
    prof = _housing_profile(y0, y1, hz)
    prism(o, "extruded_housing", prof, -w / 2 + cap, w / 2 - cap, m, 1.2)
    for k, sx in enumerate((-1, 1)):
        xa, xb = (-w / 2, -w / 2 + cap) if sx < 0 else (w / 2 - cap, w / 2)
        prism(o, "end_cap_%d" % k, prof, xa, xb, "metal_light", 2.0)
    # emitter slope geometry
    ya, za = y1, hz * .38
    yb, zb = y1 - (y1 - y0) * .58, hz * .92
    L = math.hypot(ya - yb, zb - za)
    ang = math.atan2(zb - za, ya - yb)     # slope angle (rising toward -Y)
    # outward normal of the slope (toward +Y / +Z)
    ny, nz = math.sin(ang), math.cos(ang)
    cy, cz = (ya + yb) / 2, (za + zb) / 2
    # dark recessed slot frame, then the opal diffuser lens just proud of it
    slot = cube(o, "light_slot_frame", (w - 2 * cap - 1.0, L * .80, .5), (0, cy + ny * .05, cz + nz * .05), "rubber_black", .8, 2)
    slot.rotation_euler[0] = -ang
    lens = cube(o, "opal_diffuser_lens", (w - 2 * cap - 3.0, L * .62, .5), (0, cy + ny * .22, cz + nz * .22), "bulb_opal", 1.5, 2)
    lens.rotation_euler[0] = -ang
    # reflector lip along the top edge of the slot (asymmetric wash optic)
    lip = cube(o, "reflector_lip", (w - 2 * cap - 1.0, .5, 1.3), (0, yb + .55, zb - .1), "metal_light", .6, 2)
    lip.rotation_euler[0] = -.35
    # two stand-off arms and wall plates
    for k, x in enumerate((-w * .36, w * .36)):
        cube(o, "standoff_arm_%d" % k, (3.0, d / 2 - .6 - y1 + .3, 2.4), (x, (y1 - .3 + d / 2 - .6) / 2, hz * .22), "metal_light", 1.0, 2)
        cube(o, "wall_plate_%d" % k, (6.5, .6, hz * .60), (x, d / 2 - .3, hz * .32), m, 1.2, 2)
        for j, dz in enumerate((-1, 1)):
            sc = cylinder(o, "mount_screw_%d_%d" % (k, j), .45, .4, (x, d / 2 - .7, hz * .32 + dz * hz * .24), "stainless", 16, .5)
            sc.rotation_euler[0] = math.pi / 2
    set_dynamic(o, component_rules={"light_distribution": "asymmetric_wash_reference_only",
                                    "material_slots": {"housing": "metal", "diffuser": "opal_emitter", "end_caps": "aluminium"}})
    return o


def install(register):
    spec=base.SPECS["wall_washer"]
    _,w,d,h,role,mount=spec
    from interior_engine.catalog.registry import number,choice
    ps={"width":number("width",w,round(w*.78,1),round(w*1.28,1),"Overall assembled outside width in cm"),"depth":number("depth",d,round(d*.78,1),round(d*1.25,1),"Outside front-to-back depth in cm"),"height":number("height",h,round(h*.80,1),round(h*1.20,1),"Overall model height in cm"),"finish":choice("metal_dark",base.MATS,"Main PBR finish")}
    md={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},"mount":mount,"role":role,"clearance_cm":{"front":40,"side":10,"behind":5},"support_surfaces":[],"description":"Parametric distinct wall_washer/linear topology; illustrative geometry, not structural or electrical certification."}
    register("wall_washer","linear",generate,ps,md,[{"relation":"floor" if mount=="floor" else "wall","description":"Keep access space and verify real installation dimensions."}],catalog_label_params=["width","depth","height","finish"])
