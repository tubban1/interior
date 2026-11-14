"""S1 slot 82: water_dispenser/floor, true distinct topology and authorized PBR slots.

2026-11-14 form QA r1b: self-contained generator (no longer forwards to the shared batch 74-83).
Bottled-water cooler: a cabinet with rounded (15 mm) edges built as a lower body, a recessed
dispensing alcove (dark back panel, side cheeks) and an upper head; two push-lever taps with
colour-coded caps hang from the alcove ceiling; the drip tray with a grille sits ON the alcove
floor (supported, inside the footprint). The inverted bottle is a thin-walled turned shell
(neck, shoulder, two grip ribs, domed base) partly filled with water, seated in a collar.
Front = -Y, centred on x=y=0, floor at z=0. Inputs in cm.
"""
import math
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items.lamp import lathe, _spline
from interior_engine.catalog.items import _win_batch_74_83 as base


def generate(p):
    o = root("water_dispenser_floor")
    w, d, h, m = p["width"], p["depth"], p["height"], p["finish"]
    base_h = h * .66
    foot = 1.2
    rb = 15                                         # body edge radius, mm
    zl = base_h * .44                               # alcove floor
    zu = base_h * .80                               # alcove ceiling
    ad = 9.0                                        # alcove depth
    cube(o, "lower_body", (w, d, zl - foot), (0, 0, foot + (zl - foot) / 2), m, rb, 3)
    cube(o, "alcove_back_body", (w, d - ad, zu - zl + 1.0), (0, ad / 2, (zl + zu) / 2), m, rb, 3)
    for k, sx in enumerate((-1, 1)):
        cube(o, "alcove_cheek_%d" % k, (3.0, ad + 1.0, zu - zl + 1.0), (sx * (w / 2 - 1.5), -d / 2 + (ad + 1.0) / 2, (zl + zu) / 2), m, rb * .5, 3)
    cube(o, "upper_head", (w, d, base_h - zu), (0, 0, zu + (base_h - zu) / 2), m, rb, 3)
    for i, x in enumerate((-w / 2 + 4, w / 2 - 4)):
        for j, y in enumerate((-d / 2 + 4, d / 2 - 4)):
            cylinder(o, "foot_%d_%d" % (i, j), 1.8, foot + .3, (x, y, (foot + .3) / 2), "rubber_black", 24, 1.5)
    yab = -d / 2 + ad                                # alcove back plane
    cube(o, "alcove_back_panel", (w - 6.0, .8, zu - zl - .4), (0, yab - .4, (zl + zu) / 2), "ceramic_charcoal", 2, 2)
    # drip tray resting on the alcove floor, with grille ribs
    tw = w - 7.0
    cube(o, "drip_tray", (tw, ad - .8, 1.8), (0, -d / 2 + (ad - .8) / 2 + .4, zl + .9), "ceramic_charcoal", 4, 3)
    for j in range(6):
        cube(o, "drip_grille_rib_%d" % j, (tw - 2.0, .5, .4), (0, -d / 2 + 1.5 + j * (ad - 3.0) / 5, zl + 1.9), "stainless", .5, 2)
    # two push-lever taps hanging from the alcove ceiling
    for i, (x, cap) in enumerate(((-w * .20, "berry_red"), (w * .20, "fabric_ink"))):
        ty = yab - 2.6
        cube(o, "tap_body_%d" % i, (3.4, 4.2, 4.6), (x, ty + .5, zu - 2.3), "stainless", 8, 3)
        cylinder(o, "tap_nozzle_%d" % i, .8, 2.2, (x, ty - .6, zu - 5.6), "stainless", 24, 1.5)
        lever = cube(o, "tap_push_lever_%d" % i, (2.6, .7, 5.0), (x, ty - 1.9, zu - 4.2), "stainless", 3, 2)
        lever.rotation_euler[0] = -.25
        cylinder(o, "tap_colour_cap_%d" % i, 1.2, .6, (x, ty + .5, zu - 4.9), cap, 24, 1.5)
    # indicator lights on the head front
    for i, (x, mat) in enumerate(((-w * .10, "berry_red"), (w * .10, "bulb_opal"))):
        led = cylinder(o, "indicator_light_%d" % i, .6, .5, (x, -d / 2 + .25, zu + (base_h - zu) * .55), mat, 20, 1)
        led.rotation_euler[0] = math.pi / 2
    # bottle collar and inverted bottle (thin turned shell) with water inside
    cr = w * .30
    cylinder(o, "bottle_collar", cr, 3.0, (0, 0, base_h + 1.5), "stainless", 64, 3)
    z0 = base_h + 1.0                               # neck mouth (inside the collar)
    bh = h - z0                                     # bottle height to the top of its dome
    R = min(w * .34, d * .34)
    nr = R * .22
    outer = _spline([(nr, 0), (nr, bh * .08), (nr * 1.6, bh * .14), (R * .92, bh * .24), (R, bh * .32), (R, bh * .48),
                     (R * .955, bh * .52), (R, bh * .56), (R, bh * .76), (R * .955, bh * .80), (R, bh * .84),
                     (R * .97, bh * .95), (R * .55, bh * .995), (0.0, bh)], 64)
    prof = [(r, z0 + z) for r, z in outer]
    lathe(o, "water_bottle", prof, "glass", 64, .3)
    # water fills the inverted bottle from the neck up to ~70 % (air gap under the dome)
    lvl = bh * .70
    wprof = [(0.0, z0 + .4)] + [(max(.05, r - .4), z0 + z) for r, z in outer if .4 < z < lvl] + [(0.0, z0 + lvl)]
    if len(wprof) > 3:
        last_r = wprof[-2][0]
        wprof.insert(-1, (last_r, z0 + lvl))
        lathe(o, "bottle_water", wprof, "water", 64)
    return base.metadata(o, w, d, h, None, parts={"water_bottle": "inverted thin-walled shell with water", "hot_cold_taps": 2,
                                                  "drip_tray": "on the alcove floor", "fluid": "illustrative only"})


def install(register):
    w,d,h=40,42,125
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("lacquer_cream",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"water_dispenser/floor: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("water_dispenser","floor",generate,params,metadata,
        [{"relation":"floor","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
