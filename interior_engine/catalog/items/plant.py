"""Plants: floor_pot (large floor plant), tabletop (small potted plant), hanging (trailing plant in a
cord-hung pot).

Foliage is procedural: every leaf is a blade with its own outline (fiddle-leaf obovate, strelitzia
paddle, sansevieria sword, peperomia ovate, pothos heart), a folded midrib and a progressive droop;
length, width, pitch, droop and plan angle vary per leaf (random.Random(seed), golden-angle
phyllotaxis + jitter), and leaves alternate between two greens. All leaves of a plant are ONE mesh
child ("leaves", two materials); stems / trunks / vines are one swept mesh ("stems").
Pots are turned sections with a real wall thickness (terracotta with a rolled rim, straight
glazed ceramic cylinder, or a low ceramic bowl) filled with a slightly domed soil disc.

Conventions: centred on x=y=0. floor_pot / tabletop stand on z=0 (mount floor / surface).
hanging: origin = ceiling hook point, everything hangs to -Z (mount ceiling).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import (rng, mesh_object, add_leaf, add_sweep, curve_pts,
                                                   vessel_profile, decor_meta, GOLDEN, SHAPES)

POTS = ["terracotta_rim", "ceramic_cylinder", "ceramic_bowl"]
GLAZES = ["ceramic", "ceramic_sage", "ceramic_charcoal", "terracotta"]


def pot(o, style, d, h, glaze, z0=0.0):
    """Pot standing at z0; returns (soil_z, inner radius at the soil, rim radius, rim z)."""
    R = d / 2
    if style == "terracotta_rim":
        rim_h = min(h * .2, 5.0)
        outer = [(R * .74, 0), (R * .80, h * .3), (R * .88, h - rim_h - .6), (R * .90, h - rim_h), (R, h - rim_h + .5), (R, h - .4), (R - .15, h)]
        wall, mat = max(.7, d * .025), "terracotta"
    elif style == "ceramic_bowl":
        outer = [(R * .55, 0), (R * .80, h * .25), (R * .96, h * .6), (R, h)]
        wall, mat = max(.6, d * .03), glaze
    else:
        outer = [(R * .94, 0), (R * .97, h * .1), (R, h * .5), (R, h)]
        wall, mat = max(.6, d * .025), glaze
    prof = vessel_profile(_round(outer, .6), wall, max(1.0, h * .07), .3, min(1.2, R * .15))
    ob = lathe(o, "pot", [(r, z + z0) for r, z in prof], mat, 64)
    soil_z = z0 + h - max(1.5, h * .09)
    # inner radius at the soil line
    r_in = None
    for (r1, z1), (r2, z2) in zip(outer, outer[1:]):
        if z1 <= soil_z - z0 <= z2:
            r_in = r1 + (r2 - r1) * ((soil_z - z0 - z1) / max(1e-6, z2 - z1)) - wall - .05
    r_in = r_in or outer[-1][0] - wall - .05
    soil = [(0, soil_z - 1.2), (r_in, soil_z - 1.2), (r_in, soil_z), (r_in * .7, soil_z + .35), (r_in * .3, soil_z + .55), (0, soil_z + .6)]
    lathe(o, "soil", soil, "soil", 48)
    return soil_z, r_in, outer[-1][0], z0 + h


def _foliage(o, V, F, FM, SV, SF, SM):
    if V:
        mesh_object(o, "leaves", V, F, ["leaf_green", "leaf_dark"], FM)
    if SV:
        mesh_object(o, "stems", SV, SF, ["stem_green", "walnut", "linen"], SM)


def _fiddle(r, base, top, spread, V, F, FM, SV, SF, SM, leaf_scale):
    """Two slightly S-curved trunks with large obovate leaves on the upper 60 %."""
    trunks = [(0.0, 1.0), (2.6, .80), (-2.2, .64)]
    for ti, (lean, frac) in enumerate(trunks):
        yaw0 = r.uniform(0, 2 * math.pi)
        hgt = (top - base.z) * frac
        pts = []
        for k in range(9):
            u = k / 8
            sway = math.sin(u * math.pi * 1.2) * 2.0 + lean * u * 2.5
            pts.append(base + Vector((math.cos(yaw0) * sway + (ti % 2) * 2.0 - (ti // 2) * 1.6, math.sin(yaw0) * sway + (ti // 2) * 1.4, u * hgt)))
        add_sweep(SV, SF, SM, 1, pts, [1.5 - .9 * k / 8 for k in range(9)], 7)
        n = int(round(17 * frac + 5))
        for i in range(n):
            u = .30 + .68 * (i + r.uniform(0, .6)) / n
            seg = min(7, int(u * 8)); t = u * 8 - seg
            p = pts[seg].lerp(pts[seg + 1], t)
            yaw = i * GOLDEN + yaw0 + r.uniform(-.35, .35)
            L = r.uniform(22, 32) * leaf_scale * (1.15 - .35 * u)
            pitch = math.radians(r.uniform(5, 40) + 20 * u)
            pet = p + Vector((math.cos(yaw), math.sin(yaw), .5)) * (3.0 + 4.0 * spread * (1 - u))
            add_sweep(SV, SF, SM, 0, [p, pet], [.32, .26], 5)
            # 2026-11-11 P1: leaves were flat repeated plates. Real fiddle-leaf blades are leathery
            # with a sunken midrib, rippled margins and uneven droop/twist.
            add_leaf(V, F, FM, r.randrange(2), pet, yaw, pitch, L, L * r.uniform(.55, .68) * spread, "obovate",
                     r.uniform(.2, .85), r.uniform(.22, .42), 12, 4, r.uniform(-.25, .25),
                     twist=r.uniform(-.35, .35), wave=r.uniform(.05, .11), waves=r.uniform(1.6, 2.6),
                     wave_phase=r.uniform(0, 6.28))


def _strelitzia(r, base, top, spread, V, F, FM, SV, SF, SM, leaf_scale, n):
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.3, .3)
        lean = math.radians(r.uniform(6, 26) * spread)
        hgt = (top - base.z) * r.uniform(.42, .64)
        d = Vector((math.sin(lean) * math.cos(yaw), math.sin(lean) * math.sin(yaw), math.cos(lean)))
        start = base + Vector((math.cos(yaw), math.sin(yaw), 0)) * r.uniform(.5, 3.0)
        pts = curve_pts(start, d, hgt / math.cos(lean), -math.radians(4), 6)
        add_sweep(SV, SF, SM, 0, pts, [.9 - .45 * k / 6 for k in range(7)], 7)
        tip = pts[-1]; dd = (pts[-1] - pts[-2]).normalized()
        L = min(r.uniform(34, 52) * leaf_scale, (top - tip.z) * 1.15 + 10)
        pitch = math.asin(max(-1, min(1, dd.z))) - math.radians(r.uniform(4, 18))
        add_leaf(V, F, FM, r.randrange(2), tip, yaw, pitch, L, L * r.uniform(.30, .38), "oblong",
                 r.uniform(.5, 1.0), r.uniform(.25, .45), 14, 4, r.uniform(-.3, .3),
                 twist=r.uniform(-.3, .3), wave=r.uniform(.04, .09), waves=r.uniform(3, 5), wave_phase=r.uniform(0, 6.28))


def _snake(r, base, top, spread, V, F, FM, n, rad):
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.4, .4)
        off = r.uniform(.2, .75) * rad
        b = base + Vector((math.cos(yaw), math.sin(yaw), -.3)) * 1.0 + Vector((math.cos(yaw) * off, math.sin(yaw) * off, 0))
        L = (top - base.z) * r.uniform(.6, 1.0)
        pitch = math.radians(90 - r.uniform(3, 14) * spread)
        # 2026-11-11 P1: blades read as hard strips; Sansevieria leaves twist along their length,
        # are channelled (V section) and show slight marginal undulation.
        add_leaf(V, F, FM, r.randrange(2), b, yaw, pitch, L, L * r.uniform(.14, .19), "sword",
                 r.uniform(.05, .3), r.uniform(.45, .65), 14, 3, r.uniform(-.6, .6),
                 twist=r.uniform(.35, .9) * (1 if r.random() < .5 else -1), wave=r.uniform(.03, .07),
                 waves=r.uniform(2, 3.5), wave_phase=r.uniform(0, 6.28))


SNAKE_MATS = ["leaf_dark", "leaf_green", "leaf_sage", "book_cloth_ochre"]


def _snake_banded(r, base, top, spread, V, F, FM, n, rad):
    """tabletop-only Sansevieria (2026-11-14 form QA r1b: blades were plain two-tone strips without
    the snake-plant cross-banding / yellow margin). Same rng call order and blade parameters as
    _snake (floor_pot / hanging never use either), but each blade is finer (nu 60, nv 5) and every
    face gets a material from its position: irregular zig-zag pale cross-bands (leaf_sage) over a
    dark / mid green ground, and a narrow yellow (book_cloth_ochre) margin on the outer columns.
    FM indices refer to SNAKE_MATS. Deterministic (bands from the leaf index, no extra rng draws)."""
    NU, NV = 60, 5
    w_of = SHAPES["sword"]
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.4, .4)
        off = r.uniform(.2, .75) * rad
        b = base + Vector((math.cos(yaw), math.sin(yaw), -.3)) * 1.0 + Vector((math.cos(yaw) * off, math.sin(yaw) * off, 0))
        L = (top - base.z) * r.uniform(.6, 1.0)
        pitch = math.radians(90 - r.uniform(3, 14) * spread)
        ground = r.randrange(2)
        f0 = len(F)
        add_leaf(V, F, FM, ground, b, yaw, pitch, L, L * r.uniform(.14, .19), "sword",
                 r.uniform(.05, .3), r.uniform(.45, .65), NU, NV, r.uniform(-.6, .6),
                 twist=r.uniform(.35, .9) * (1 if r.random() < .5 else -1), wave=r.uniform(.03, .07),
                 waves=r.uniform(2, 3.5), wave_phase=r.uniform(0, 6.28))
        # Face labels in add_leaf's emission order: (row u, column k) for front then back layer.
        single = [w_of(q / NU) < .015 for q in range(NU + 1)]
        labels = []
        for q in range(NU):
            if single[q] and single[q + 1]:
                continue
            for k in range(2 * NV):
                labels.append(((q + .5) / NU, k))
        labels = labels + labels
        period = 1.5 / max(L, 1.0)          # ~1.5 cm band pitch along the blade
        for fi, (u, k) in zip(range(f0, len(F)), labels):
            if k == 0 or k == 2 * NV - 1:
                if u > .08:
                    FM[fi] = 3                  # yellow margin
                continue
            zig = .35 * abs(((k * .37 + i * .61) % 1.0) - .5) + .12 * math.sin(i * 2.1 + k * 1.3)
            ph = (u / period + zig + i * .29) % 1.0
            if ph < .34:
                FM[fi] = 2                      # pale grey-green cross-band
            elif ph < .42 and ground == 1:
                FM[fi] = 0


def _rosette(r, base, top, spread, V, F, FM, SV, SF, SM, n, leaf_scale):
    for i in range(n):
        yaw = i * GOLDEN + r.uniform(-.3, .3)
        inner = i < n * .4
        el = math.radians(r.uniform(55, 75) if inner else r.uniform(28, 50))
        plen = (top - base.z) * (r.uniform(.40, .55) if inner else r.uniform(.25, .4))
        d = Vector((math.cos(el) * math.cos(yaw), math.cos(el) * math.sin(yaw), math.sin(el)))
        pts = curve_pts(base, d, plen, math.radians(25), 5)
        add_sweep(SV, SF, SM, 0, pts, [.22] * 6, 5)
        dd = (pts[-1] - pts[-2]).normalized()
        L = r.uniform(7, 10.5) * leaf_scale * (0.85 if inner else 1.0)
        add_leaf(V, F, FM, r.randrange(2), pts[-1], yaw, math.asin(dd.z) - math.radians(r.uniform(15, 35)), L,
                 L * r.uniform(.6, .72) * spread, "ovate", r.uniform(.2, .5), r.uniform(.2, .4), 8, 3,
                 twist=r.uniform(-.2, .2), wave=r.uniform(.03, .07), waves=2.0, wave_phase=r.uniform(0, 6.28))


def _vines(r, centre, rim_r, rim_z, trail, n, V, F, FM, SV, SF, SM, leaf_scale):
    """Pothos-like strands: rise from the soil, roll over the rim and hang down with a sway."""
    for i in range(n):
        yaw = i * 2 * math.pi / n + r.uniform(-.3, .3)
        c, s = math.cos(yaw), math.sin(yaw)
        length = trail * r.uniform(.55, 1.0)
        pts = [centre + Vector((c * rim_r * .4, s * rim_r * .4, -1.0)),
               centre + Vector((c * rim_r * .85, s * rim_r * .85, rim_z - centre.z + 2.0)),
               centre + Vector((c * (rim_r + 1.8), s * (rim_r + 1.8), rim_z - centre.z + .6))]
        k = 0; zt = pts[-1].z
        while zt > pts[2].z - length:
            k += 1; zt -= 4.0
            sw = math.sin(k * .7 + i) * 1.4
            pts.append(Vector((pts[2].x + c * (1.2 + .25 * k) - s * sw, pts[2].y + s * (1.2 + .25 * k) + c * sw, zt)))
        add_sweep(SV, SF, SM, 0, pts, [.2] * len(pts), 5)
        side = 1
        for j in range(2, len(pts) - 1):
            p = pts[j]; tdir = (pts[j + 1] - pts[j]).normalized()
            out = Vector((c, s, 0))
            lyaw = math.atan2(out.y, out.x) + side * r.uniform(.5, 1.1); side = -side
            L = r.uniform(4.5, 7.0) * leaf_scale * (1 - .3 * j / len(pts))
            add_leaf(V, F, FM, r.randrange(2), p, lyaw, math.radians(r.uniform(-25, 25)), L, L * r.uniform(.62, .75),
                     "heart", r.uniform(.4, .9), .2, 7, 2)
    for i in range(int(n * 1.3)):   # crown over the soil
        yaw = i * GOLDEN
        b = centre + Vector((math.cos(yaw), math.sin(yaw), 0)) * r.uniform(0, rim_r * .5)
        L = r.uniform(5, 7.5) * leaf_scale
        add_leaf(V, F, FM, r.randrange(2), b, yaw, math.radians(r.uniform(35, 65)), L, L * .7, "heart", .7, .2, 7, 2)


def floor_pot(p):
    o = root("plant_floor_pot")
    r = rng(p["seed"], 31)
    soil_z, r_in, rim_r, rim_z = pot(o, p["pot_style"], p["pot_diameter"], p["pot_height"], p["pot_glaze"])
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    base = Vector((0, 0, soil_z))
    if p["species"] == "fiddle_leaf":
        _fiddle(r, base, p["height"] - 8, p["spread"], V, F, FM, SV, SF, SM, p["leaf_scale"])
    else:
        _strelitzia(r, base, p["height"], p["spread"], V, F, FM, SV, SF, SM, p["leaf_scale"], 9)
    _foliage(o, V, F, FM, SV, SF, SM)
    set_dynamic(o, decor=decor_meta(o, "plant", "round", "floor", base_part="pot"))
    return o


def tabletop(p):
    o = root("plant_tabletop")
    r = rng(p["seed"], 47)
    soil_z, r_in, rim_r, rim_z = pot(o, p["pot_style"], p["pot_diameter"], p["pot_height"], p["pot_glaze"])
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    base = Vector((0, 0, soil_z))
    sp = p["species"]
    if sp == "snake":
        _snake_banded(r, base, p["height"], p["spread"], V, F, FM, 9, r_in)
        mesh_object(o, "leaves", V, F, SNAKE_MATS, FM)
        set_dynamic(o, decor=decor_meta(o, "plant", "round", "surface", base_part="pot"))
        return o
    elif sp == "rosette":
        _rosette(r, base, p["height"], p["spread"], V, F, FM, SV, SF, SM, 15, p["leaf_scale"])
    else:  # trailing pothos on a shelf edge
        _vines(r, base, rim_r, rim_z, max(8.0, p["height"] - p["pot_height"]), 5, V, F, FM, SV, SF, SM, p["leaf_scale"])
    _foliage(o, V, F, FM, SV, SF, SM)
    set_dynamic(o, decor=decor_meta(o, "plant", "round", "surface", base_part="pot"))
    return o


def hanging(p):
    o = root("plant_hanging")
    r = rng(p["seed"], 59)
    d, h = p["pot_diameter"], p["pot_height"]
    z0 = -p["drop"] - h
    soil_z, r_in, rim_r, rim_z = pot(o, p["pot_style"], d, h, p["pot_glaze"], z0)
    V, F, FM, SV, SF, SM = [], [], [], [], [], []
    # ceiling hook ring + three cords from a top knot down to the rim, then cradling the pot to a bottom knot
    lathe(o, "ceiling_hook", _round([(0, -.6), (1.6, -.6), (1.6, 0), (0, 0)], .2), "brass", 32)
    knot_top = Vector((0, 0, -4.0))
    add_sweep(SV, SF, SM, 2, [Vector((0, 0, -.6)), knot_top], [.35, .35], 6)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        rr = rim_r + .45
        pts = [knot_top]
        for z, rad in ((rim_z + .4, rr), (z0 + h * .6, rim_r * .95 + .45), (z0 + h * .25, rim_r * .80 + .45), (z0 - .3, rim_r * .45)):
            pts.append(Vector((c * rad, s * rad, z)))
        pts.append(Vector((0, 0, z0 - 2.0)))
        add_sweep(SV, SF, SM, 2, pts, [.3] * len(pts), 6)
    add_sweep(SV, SF, SM, 2, [Vector((0, 0, z0 - 2.0)), Vector((0, 0, z0 - 2.8))], [.9, .7], 8)   # bottom knot
    add_sweep(SV, SF, SM, 2, [Vector((0, 0, -3.2)), knot_top + Vector((0, 0, -.8))], [.8, .7], 8)  # top knot
    _vines(r, Vector((0, 0, soil_z)), rim_r, rim_z, p["trail"], p["strands"], V, F, FM, SV, SF, SM, p["leaf_scale"])
    _foliage(o, V, F, FM, SV, SF, SM)
    set_dynamic(o, decor=decor_meta(o, "plant", "round", "ceiling", base_part="pot"))
    return o


def install(register):
    seed = lambda d: {"type": "integer", "default": d, "minimum": 0, "maximum": 9999, "unit": "unitless",
                      "description": "Variation seed: leaf sizes, angles, droop, colour mix and stem sway (deterministic)"}
    unitless = lambda d: (d.__setitem__("unit", "unitless") or d)

    def meta(w, h, mount, host, desc, clear):
        z0, z1 = (0, h) if mount != "ceiling" else (-h, 0)
        return {"bbox_cm": {"min": [-w / 2, -w / 2, z0], "max": [w / 2, w / 2, z1], "size": [w, w, h]},
                "mount": mount, "clearance_cm": clear, "support_surfaces": [], "role": "decor", "description": desc,
                "decor": {"category": "plant", "footprint_cm": [w, w], "footprint_area_cm2": round(math.pi * w * w / 4, 1),
                          "footprint_shape": "round", "groups": 1, "host_surface": host, "canopy_cm": [w, w]}}

    fp = {"species": choice("fiddle_leaf", ["fiddle_leaf", "strelitzia"], "Fiddle-leaf fig (two trunks, big obovate leaves) or bird of paradise (paddle leaves on long petioles)"),
          "height": number("height", 150, 90, 200, "Overall plant height incl. pot"),
          "pot_diameter": number("pot_diameter", 34, 24, 50, "Pot outer diameter at the rim"),
          "pot_height": number("pot_height", 32, 22, 50, "Pot height"),
          "pot_style": choice("terracotta_rim", POTS, "Terracotta with rolled rim, straight glazed cylinder, or low bowl"),
          "pot_glaze": choice("ceramic", GLAZES, "Glaze of ceramic pots (terracotta_rim is always terracotta)"),
          "spread": unitless(number("spread", 1.0, .7, 1.3, "Canopy spread multiplier (leaf width / lean)")),
          "leaf_scale": unitless(number("leaf_scale", 1.0, .75, 1.25, "Leaf length multiplier")),
          "seed": seed(3)}
    register("plant", "floor_pot", floor_pot, fp,
             meta(80, 150, "floor", "floor", "Large floor plant in a pot: fiddle-leaf fig or strelitzia, procedural varied leaves.", {"perimeter": 10}),
             [{"relation": "corner", "description": "In a free room corner or beside a sofa / window, 10-25 cm from walls; canopy must not block a window or walkway; 1-3 visible plants per medium room", "room_functions": ["living", "bedroom", "dining", "multi_use", "study"]},
              {"relation": "beside", "description": "Beside a sofa arm or sideboard end as a vertical accent; keep 10 cm from the furniture"}],
             catalog_label_params=["height", "pot_diameter", "species"])

    tp = {"species": choice("snake", ["snake", "rosette", "trailing"], "Sansevieria (upright swords), rosette (peperomia-like) or trailing pothos"),
          "height": number("height", 38, 18, 60, "Overall height incl. pot (trailing: pot height + trail length)"),
          "pot_diameter": number("pot_diameter", 13, 9, 22, "Pot outer diameter"),
          "pot_height": number("pot_height", 12, 8, 20, "Pot height"),
          "pot_style": choice("ceramic_cylinder", POTS, "Pot shape"),
          "pot_glaze": choice("ceramic", GLAZES, "Glaze"),
          "spread": unitless(number("spread", 1.0, .7, 1.3, "Spread / leaf width multiplier")),
          "leaf_scale": unitless(number("leaf_scale", 1.0, .75, 1.25, "Leaf length multiplier (rosette / trailing)")),
          "seed": seed(5)}
    register("plant", "tabletop", tabletop, tp,
             meta(22, 38, "surface", "surface", "Small potted plant for a table, sideboard or shelf.", {"top": 3}),
             [{"relation": "on_top", "description": "On a side table, sideboard, desk or shelf support_surface; trailing species belongs on a shelf edge or high surface (vines hang over the front)", "room_functions": ["living", "bedroom", "dining", "study", "multi_use"]}],
             catalog_label_params=["height", "pot_diameter", "species"])

    hp = {"drop": number("drop", 45, 15, 120, "Cord length from the ceiling hook to the pot rim"),
          "trail": number("trail", 45, 15, 90, "Longest vine length below the rim"),
          "strands": {"type": "integer", "default": 7, "minimum": 4, "maximum": 10, "unit": "unitless", "description": "Number of trailing vines"},
          "pot_diameter": number("pot_diameter", 18, 12, 28, "Pot diameter"),
          "pot_height": number("pot_height", 15, 10, 24, "Pot height"),
          "pot_style": choice("ceramic_bowl", POTS, "Pot shape"),
          "pot_glaze": choice("ceramic", GLAZES, "Glaze"),
          "leaf_scale": unitless(number("leaf_scale", 1.0, .75, 1.25, "Leaf size multiplier")),
          "seed": seed(9)}
    register("plant", "hanging", hanging, hp,
             meta(40, 110, "ceiling", "ceiling", "Trailing pothos in a pot hung on three cords from a ceiling hook (origin = hook, hangs to -Z).", {"below": 30}),
             [{"relation": "ceiling", "description": "Hung from the ceiling near a window or in a corner, lowest leaf >= 190 cm above the floor where people walk (or over a sideboard / shelf); never over a walkway below head height", "room_functions": ["living", "bedroom", "dining", "multi_use"]}],
             catalog_label_params=["drop", "trail", "pot_style"])
