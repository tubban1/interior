"""S1 slot 79: vacuum/cylinder, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared batch 74-83).
One rounded canister body (deep-radius shell) on two large rear wheels and a front swivel caster,
a top carry handle, a dust-bin window and buttons; a ribbed flexible hose runs from the body's
front inlet round the left side to the wand grip, and the wand ends in a floor head joined by a
neck swivel. The whole set lies within the declared width x depth x height box (parked on the floor).
Front = -Y, centred on x=y=0, floor at z=0. Inputs in cm.
"""
import math
from mathutils import Vector
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root, cube, cylinder, line
from interior_engine.catalog.items import _win_batch_74_83 as base
from interior_engine.catalog.items._decor import add_sweep, mesh_object


def _catmull(ctrl, per_seg):
    pts = [Vector(c) for c in ctrl]; pts = [pts[0]] + pts + [pts[-1]]
    out = []
    for k in range(len(ctrl) - 1):
        p0, p1, p2, p3 = pts[k], pts[k + 1], pts[k + 2], pts[k + 3]
        for i in range(per_seg):
            t = i / per_seg
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(ctrl[-1]))
    return out


def _ribbed_hose(o, name, ctrl, r, mat):
    path = _catmull(ctrl, 14)
    # resample to ~0.9 cm steps so the corrugation pitch is even
    dense = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(1, int((b - a).length / .9))
        for i in range(1, n + 1):
            dense.append(a + (b - a) * (i / n))
    radii = [r * (1.0 if i % 2 == 0 else .86) for i in range(len(dense))]
    radii[0] = radii[-1] = r
    V, F, FM = [], [], []
    add_sweep(V, F, FM, 0, dense, radii, 14)
    return mesh_object(o, name, V, F, [mat], FM)


def generate(p):
    o = root("vacuum_cylinder")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    # ---- canister body: one deep-radius rounded shell
    bw, bl, bh = w * .56, d * .60, h * .66
    rw = h * .27                       # rear wheel radius
    x0 = w / 2 - bw / 2 - 3.4          # body centre x (wheel hubs end just inside +w/2)
    yc = d / 2 - bl / 2 - .5           # body centre y (rear at +d/2)
    bz = 3.6                           # ground clearance under the body
    top = bz + bh
    rad = min(bw, bh) * .30
    cube(o, "canister_body", (bw, bl, bh), (x0, yc, bz + bh / 2), m, rad * 10, 6)
    # dust-bin window in a dark rim, seated on the flat crown of the shell
    cylinder(o, "dust_bin_rim", bw * .30, 1.0, (x0, yc + bl * .16, top + .1), "metal_dark", 64, 3)
    cylinder(o, "dust_bin_window", bw * .26, 1.4, (x0, yc + bl * .16, top + .35), "glass_opal", 64, 4)
    # top carry handle (arched tube) and two foot buttons
    hy0, hy1 = yc - bl * .30, yc - bl * .05
    line(o, "carry_handle", [(x0, hy0, top - 1.2), (x0, hy0 + 1.2, h - 2.6), (x0, hy1 - 1.2, h - 2.6), (x0, hy1, top - 1.2)], 11, m)
    for k, sx in enumerate((-1, 1)):
        cylinder(o, "foot_button_%d" % k, 1.9, 1.4, (x0 + sx * bw * .24, yc - bl * .16, top - .45), "stainless" if k else "rubber_black", 40, 3)
    # exhaust grille slats on the rear face
    for k in range(4):
        cube(o, "exhaust_slat_%d" % k, (bw * .42, .6, .7), (x0, yc + bl / 2 + .05, bz + bh * (.38 + .1 * k)), "metal_dark", .8, 2)
    # ---- running gear
    for k, sx in enumerate((-1, 1)):
        xw = x0 + sx * (bw / 2 + 1.6)
        yw = yc + bl / 2 - rw - 2.0
        wh = cylinder(o, "rear_wheel_%d" % k, rw, 3.2, (xw, yw, rw), "rubber_black", 64, 4)
        wh.rotation_euler[1] = math.pi / 2
        hub = cylinder(o, "rear_wheel_hub_%d" % k, rw * .55, 3.5, (xw, yw, rw), "stainless", 48, 3)
        hub.rotation_euler[1] = math.pi / 2
    yf = yc - bl / 2 + 6.0
    cw = cylinder(o, "front_caster_wheel", 2.0, 1.8, (x0, yf, 2.0), "rubber_black", 32, 2)
    cw.rotation_euler[1] = math.pi / 2
    cube(o, "front_caster_housing", (3.2, 3.6, 2.4), (x0, yf, bz + .6), "metal_dark", 4, 3)
    # ---- hose inlet socket on the front face
    yfront = yc - bl / 2
    zs = bz + bh * .64
    sock = cylinder(o, "hose_inlet_socket", 2.9, 3.0, (x0 - bw * .12, yfront - .6, zs), "metal_dark", 48, 3)
    sock.rotation_euler[0] = math.pi / 2
    # ---- wand, grip and floor head parked along the left side, all connected
    xw = -w / 2 + 5.5
    grip = (xw, d / 2 - 4.5, bz + 10.0)
    wand_end = (xw + 3.0, -d / 2 + 13.0, 6.2)
    line(o, "hand_grip", [(grip[0], grip[1] - 6.0, grip[2] - 1.0), (grip[0], grip[1], grip[2])], 17, "rubber_black")
    cube(o, "suction_slider", (1.6, 3.0, 1.0), (grip[0], grip[1] - 3.0, grip[2] + 1.1), "stainless", 3, 2)
    gtop = (grip[0], grip[1] - 6.0, grip[2] - 1.0)
    line(o, "telescopic_wand", [gtop, wand_end], 16, "stainless")
    line(o, "wand_lock_collar", [tuple(Vector(gtop) + (Vector(wand_end) - Vector(gtop)) * .48),
                                 tuple(Vector(gtop) + (Vector(wand_end) - Vector(gtop)) * .52)], 19, "metal_dark")
    hw = w * .50; hd = 8.0
    hx = -w / 2 + hw / 2
    hy = -d / 2 + hd / 2
    cube(o, "floor_head", (hw, hd, 3.6), (hx, hy, 1.8 + .25), "metal_dark", 12, 3)
    cube(o, "floor_head_bristle_strip", (hw - 3.0, hd - 3.0, .5), (hx, hy, .25), "rubber_black", 1.5, 2)
    neck = cylinder(o, "floor_head_neck_swivel", 1.9, 4.4, (wand_end[0], hy + 1.5, 4.4), "metal_dark", 32, 3)
    neck.rotation_euler[0] = math.pi / 2
    line(o, "neck_elbow", [(wand_end[0], hy + 1.5, 4.4), wand_end], 17, "metal_dark")
    # ---- flexible hose from the inlet, round the front-left of the body, back to the grip
    s0 = (x0 - bw * .12, yfront - 2.0, zs)
    hz = top - 1.0
    ctrl = [s0, (s0[0], yfront - 7.0, zs + 2.5), (x0 - bw * .55, yfront - 9.0, hz),
            (xw + 2.5, yc - bl * .20, hz), (xw + 1.0, yc + bl * .18, hz - 4.0),
            (grip[0], grip[1] - .5, grip[2] + 3.5), (grip[0], grip[1] + .6, grip[2])]
    _ribbed_hose(o, "ribbed_flexible_hose", ctrl, 1.75, "rubber_black")
    return base.metadata(o, w, d, h, None, parts={"canister": "one rounded shell with dust-bin window", "hose": "ribbed flexible hose inlet -> grip, rigid wand -> floor head", "wheels": 3})


def install(register):
    w,d,h=50,72,39
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("metal_dark",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"vacuum/cylinder: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("vacuum","cylinder",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
