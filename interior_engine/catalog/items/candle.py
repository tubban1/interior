"""Candles: pillar, taper (in a turned candlestick), tealight (aluminium cup, optional votive).

Wax bodies are turned sections with a rounded base edge and a melted top (raised lip, shallow
melt pool); the wick is a curved charred cord. The flame is a separately named emissive child
``flame`` (material Interior/flame, Blackbody 1900 K) and metadata.light_sources carries its
measured position, colour temperature 1900 K and ~12 lm (power_w 0: not electric).
lit=off removes the flame and its light source. Centred on x=y=0, standing on z=0 (mount: surface).
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round, _spline
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object, vessel_profile, decor_meta
from interior_engine.catalog.items.tableware import dish_profile, clear_glass, use_material
from interior_engine.catalog.items._festive import lathe_into, flame_profile, wick, flame_light

WAX = ["wax_ivory", "wax_blush", "wax_sage", "wax_charcoal"]


def _wick(V, F, FM, base, h, lean, r0):
    """Local wick (form QA r2: the shared 0.5 mm wick vanished under the flame): same curved
    cord, but thicker (r0 cm at the root) with a charred, slightly tapered tip."""
    from mathutils import Vector
    from interior_engine.catalog.items._decor import add_sweep
    b = Vector(base)
    pts = [b + Vector((lean * h * (k / 4) ** 2, 0, h * k / 4)) for k in range(5)]
    add_sweep(V, F, FM, 0, pts, [r0, r0 * .95, r0 * .9, r0 * .85, r0 * .7], 8)
    return pts[-1]


def _wick_flame(o, z_pool, fw, fh, lit, lean=.12, wl=1.0, overlap=.45, wr=None):
    V, F, FM = [], [], []
    if wr is None:
        tip = wick(V, F, FM, 0, (0, 0, z_pool - .1), wl, lean)
    else:
        tip = _wick(V, F, FM, (0, 0, z_pool - .1), wl, lean, wr)
    mesh_object(o, "wick", V, F, ["wick_black"], FM)
    lights = []
    if lit == "on":
        V, F, FM = [], [], []
        base = (tip.x * .6, tip.y, tip.z - overlap)
        lathe_into(V, F, FM, 0, flame_profile(fw, fh), base, 20)
        mesh_object(o, "flame", V, F, ["flame"], FM)
        lights.append(flame_light("flame", (base[0], base[1], base[2] + fh * .35)))
    return lights


def _melt_top(R, H, pool=.7, lip=.35):
    """Outer side up to the rim, rounded lip, shallow melt pool to the centre."""
    return [(R, H - lip), (R - lip * .25, H - lip * .1), (R - lip * .7, H), (R - lip * 1.3, H - lip * .5),
            (R * .6, H - pool * .85), (R * .25, H - pool), (0, H - pool)]


def pillar(p):
    o = root("candle_pillar")
    R, H = p["diameter"] / 2, p["height"]
    z0 = 0.0
    if p["dish"] != "none":
        Rd = R + 2.2
        prof, hd = dish_profile(Rd, .72, 1.3, .45, .55, .25, 14)
        lathe(o, "dish", prof, "ceramic" if p["dish"] == "ceramic" else "brass", 64)
        z0 = .25 + .45
    # Form QA r2: melt detail was too shallow to read -> deeper pool (1.2 cm) under a taller
    # rounded lip, a few wax runs over the rim, and a thicker wick standing clear of the flame.
    pool = 1.2
    prof = [(0, z0), (R - .4, z0), (R - .1, z0 + .08), (R, z0 + .4)] + [(r, z + z0) for r, z in _melt_top(R, H, pool, .55)]
    lathe(o, "wax", prof, p["wax"], 64)
    V, F, FM = [], [], []
    for k, (a, ln) in enumerate(((.4, 2.6), (2.3, 1.5), (4.1, 3.4))):
        # each run: a slim teardrop hugging the side wall, starting just under the lip
        zt = z0 + H - .45; zb = zt - ln
        cx, cy = (R - .02) * math.cos(a), (R - .02) * math.sin(a)
        drip = [(0, zb), (.18, zb + .12), (.24, zb + .4), (.2, zb + ln * .6), (.16, zt - .1), (0, zt)]
        lathe_into(V, F, FM, 0, drip, (cx, cy, 0), 12)
    mesh_object(o, "wax_drips", V, F, [p["wax"]], FM)
    lights = _wick_flame(o, z0 + H - pool, 1.05, 2.7, p["lit"], wl=1.25, overlap=.25, wr=.1)
    set_dynamic(o, light_sources=lights, decor=decor_meta(o, "candle", "round", "surface", 1, base_part="dish" if p["dish"] != "none" else "wax"))
    return o


HOLDERS = {"brass": "brass", "ceramic": "ceramic", "oak": "oak", "metal_dark": "metal_dark"}


def taper(p):
    o = root("candle_taper")
    hh = p["holder_height"]; mat = HOLDERS[p["holder"]]
    Rb = 4.6
    # turned candlestick: stepped foot, knopped column, drip pan, socket cup (outside then inside)
    ctrl = [(0, 0), (Rb, 0), (Rb, .5), (Rb * .78, 1.0), (Rb * .42, 1.6), (1.1, hh * .32), (1.55, hh * .45),
            (1.0, hh * .58), (.95, hh * .78), (1.3, hh * .86), (3.6, hh - .7), (3.7, hh - .35), (3.2, hh - .25),
            (1.55, hh), (1.55, hh + 1.6), (1.32, hh + 1.6), (1.32, hh - .4), (0, hh - .4)]
    lathe(o, "holder", _round(ctrl, .25), mat, 64)
    R0, Ht = p["candle_diameter"] / 2, p["candle_height"]
    zb = hh - .4
    side = _spline([(R0, zb), (R0, zb + Ht * .35), (R0 * .9, zb + Ht * .8), (R0 * .78, zb + Ht - .3)], 10)
    prof = [(0, zb), (R0 - .1, zb)] + side + [(R0 * .55, zb + Ht - .05), (R0 * .25, zb + Ht), (0, zb + Ht)]
    lathe(o, "wax", prof, p["wax"], 40)
    # Form QA r2: wick was hidden inside the flame -> thicker charred wick with ~0.8 cm
    # showing between the wax tip and the flame base (flame top stays < declared 38 cm).
    lights = _wick_flame(o, zb + Ht + .05, .85, 2.4, p["lit"], .08, wl=1.1, overlap=.15, wr=.085)
    set_dynamic(o, light_sources=lights, decor=decor_meta(o, "candle", "round", "surface", 1, base_part="holder"))
    return o


def tealight(p):
    o = root("candle_tealight")
    z0 = 0.0; Rc, Hc = 1.95, 1.6
    if p["holder"] != "none":
        Rv, Hv = p["holder_diameter"] / 2, p["holder_height"]
        mat = "glass" if p["holder"] == "glass" else "ceramic_sage"
        # 2026-11-17 repair r3 (votive read as a dark opaque tube, no wall / base, white glass):
        # pressed-glass votive with a 5.5 mm wall and a solid ~1 cm base, the rolled lip ending
        # exactly at the declared height, in faintly tinted glass (transmission 0.88) so the cup,
        # wax and flame show through in EEVEE and the browser viewer. The tealight stands on the
        # thick base, which also lifts the flame towards the middle of the glass.
        wall = .55 if mat == "glass" else .5
        floor_t = max(.9, min(1.4, Hv * .15)) if mat == "glass" else .7
        outer = _round([(Rv * .95, 0), (Rv, Hv * .1), (Rv, Hv * .85), (Rv * .975, Hv - wall / 2)], .6)
        vot = lathe(o, "votive", vessel_profile(outer, wall, floor_t, .08, .5), mat, 96)
        if mat == "glass":
            # 2026-11-17 repair r5 (glass still grey and murky, tealight hidden from the side): the
            # transmissive glass rendered as one solid lens; alpha-blended clear glass instead, so
            # the aluminium cup, wax and flame are seen through the wall from every side.
            use_material(vot, clear_glass("glass_votive_clear", "#9CBFB7", .32, .05))
        z0 = floor_t + .01      # 0.1 mm above the inner floor: no coplanar faces
    cup = [(0, z0), (Rc - .15, z0), (Rc, z0 + .15), (Rc + .03, z0 + Hc), (Rc + .12, z0 + Hc + .02),
           (Rc - .05, z0 + Hc + .03), (Rc - .05, z0 + .2), (0, z0 + .2)]
    lathe(o, "cup", cup, "stainless", 48)
    wax = [(0, z0 + .2), (Rc - .06, z0 + .2), (Rc - .06, z0 + Hc - .25), (Rc - .3, z0 + Hc - .22), (Rc * .5, z0 + Hc - .3), (0, z0 + Hc - .32)]
    lathe(o, "wax", wax, p["wax"], 48)
    # 2026-11-16 batch1 QA r2 (flame read as a faint streak beside a hair-thin wick): the tealight
    # now uses the charred local wick (0.7 mm root) standing ~0.6 cm clear of the wax, with the
    # flame seated on its tip (small overlap), like the taper. Pillar/taper are unchanged.
    lights = _wick_flame(o, z0 + Hc - .32, .9, 2.3, p["lit"], .05, wl=.8, overlap=.15, wr=.07)
    set_dynamic(o, light_sources=lights, decor=decor_meta(o, "candle", "round", "surface", 1, base_part="votive" if p["holder"] != "none" else "cup"))
    return o


def install(register):
    lit = choice("on", ["on", "off"], "Lit: adds the emissive flame child (1900 K) and its light source")
    wax = lambda d: choice(d, WAX, "Wax colour")
    rules = [{"relation": "on_top", "description": "On a dining / coffee / side table, sideboard or tray support_surface, >= 8 cm from the edge and >= 30 cm below any shelf, shade or textile above the flame; on a dining table between the two place settings, not in front of a diner; candles of one cluster (odd numbers, varied heights) count as ONE decor group",
              "room_functions": ["dining", "living", "bedroom", "multi_use"]}]

    def meta(d, h, desc, zf):
        return {"bbox_cm": {"min": [-d / 2, -d / 2, 0], "max": [d / 2, d / 2, h], "size": [d, d, h]},
                "mount": "surface", "clearance_cm": {"top": 30, "flame_to_textile": 30}, "support_surfaces": [], "role": "decor",
                "description": desc,
                "light_sources": [flame_light("flame", (0, 0, zf))],
                "decor": {"category": "candle", "footprint_cm": [d, d], "footprint_area_cm2": round(math.pi * d * d / 4, 1),
                          "footprint_shape": "round", "groups": 1, "host_surface": "surface", "canopy_cm": [d, d]}}

    register("candle", "pillar", pillar, {
        "diameter": number("diameter", 7.5, 5, 10, "Pillar diameter"),
        "height": number("height", 15, 7, 25, "Wax height"),
        "wax": wax("wax_ivory"),
        "dish": choice("ceramic", ["ceramic", "brass", "none"], "Shallow dish under the pillar"),
        "lit": lit},
        meta(12, 19, "Pillar candle with a melted top (lip and pool), curved wick and teardrop flame, on an optional shallow dish.", 16),
        rules, catalog_label_params=["diameter", "height", "wax"])
    register("candle", "taper", taper, {
        "candle_height": number("candle_height", 25, 15, 32, "Taper candle length"),
        "candle_diameter": number("candle_diameter", 2.2, 1.8, 2.6, "Taper diameter at the socket"),
        "holder_height": number("holder_height", 10, 5, 22, "Candlestick height to the socket rim"),
        "holder": choice("brass", list(HOLDERS), "Turned candlestick material"),
        "wax": wax("wax_ivory"), "lit": lit},
        meta(9.2, 38, "Taper candle in a turned candlestick (stepped foot, knopped column, drip pan, socket cup), with flame.", 36),
        rules, catalog_label_params=["candle_height", "holder_height", "holder"])
    register("candle", "tealight", tealight, {
        "holder": choice("glass", ["glass", "ceramic", "none"], "Votive holder around the tealight"),
        "holder_diameter": number("holder_diameter", 7, 5.5, 10, "Votive outer diameter"),
        "holder_height": number("holder_height", 7, 4, 11, "Votive height"),
        "wax": wax("wax_ivory"), "lit": lit},
        meta(7, 7, "Tealight in an aluminium cup, optionally in a thick-walled tinted glass or ceramic votive with a solid base; small flame.", 3.7),
        rules, catalog_label_params=["holder", "holder_diameter", "holder_height"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_standard(params):
    return _group05_create(357, params)
