"""Cakes: round_single and round_tiered, frosted, on a plate / pedestal stand.

Each tier is a turned body with a soft rounded top edge, a piped bead border at the top and the
base (torus whose tube pulses bead by bead), and optionally a ganache / frosting drip skirt with
seeded drips of varied length. Optional berries ring the top; birthday candles (spiral-free thin
wax sticks) stand in a ring on the top tier, each with a wick, and their flames are ONE separately
named emissive child ``flame`` (Interior/flame, 1900 K); metadata.light_sources lists every flame.
Centred on x=y=0, standing on z=0 (mount: surface). Deterministic: variation only from `seed`.
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import lathe, _round
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, decor_meta
from interior_engine.catalog.items.tableware import dish_profile
from interior_engine.catalog.items._festive import lathe_into, sphere_profile, bead_ring, flame_profile, wick, flame_light

FROSTING = {"cream": "frosting_cream", "blush": "frosting_blush", "cocoa": "frosting_cocoa", "sage": "frosting_sage"}
WAX = ["wax_ivory", "wax_blush", "wax_sage", "wax_charcoal"]


def _stand(o, kind, R):
    """Returns the height of the top the cake sits on."""
    if kind == "none":
        return 0.0
    if kind == "plate":
        prof, _ = dish_profile(R + 3.5, .8, 1.5, .5, .55, .3, 18)
        lathe(o, "stand", prof, "ceramic", 96)
        return .3 + .5
    Rp = R + 3.0; H = 9.0
    ctrl = [(0, 0), (R * .55, 0), (R * .55, .5), (R * .3, 1.4), (1.6, 2.6), (1.4, H * .55), (1.9, H - 1.6),
            (Rp - 1.0, H - .9), (Rp, H - .6), (Rp, H), (Rp - .6, H + .2), (Rp - .8, H), (0, H)]
    lathe(o, "stand", _round(ctrl, .3), "ceramic", 96)
    return H


def _hand_finish(V, start, R, z0, H, r):
    """Palette-knife finish on a turned tier (2026-11-11 P1: the bodies were perfect cylinders).
    Side: horizontal scraper ridges (~1.2 cm pitch, <=0.7 mm) and a slightly out-of-round radius;
    top: a shallow spatula swirl. Displacement is radial / vertical only, so the shell stays closed."""
    ph = [r.uniform(0, 6.283) for _ in range(5)]
    for i in range(start, len(V)):
        x, y, z = V[i]
        rr = math.hypot(x, y)
        if rr < 1e-6:
            continue
        th = math.atan2(y, x)
        side = max(0.0, min(1.0, (rr - (R - 1.5)) / 1.5))          # 1 on the side wall
        top = max(0.0, min(1.0, (z - (z0 + H - .8)) / .8)) * (1 - side)
        dr = side * (.07 * math.sin(z * 5.2 + ph[0] + .6 * math.sin(th * 3 + ph[1]))
                     + .12 * math.sin(th * 2 + ph[2]) + .05 * math.sin(th * 5 + ph[3]))
        dz = top * .09 * math.sin(rr * 1.9 - th * 1.0 + ph[4]) * min(1.0, rr / (R * .4))
        k = (rr + dr) / rr
        V[i] = (x * k, y * k, z + dz)


def _tier(V, F, FM, R, z0, H, drip, r, top_tier):
    """Frosted tier body (mat 0) + bead borders (mat 0) + drip skirt (mat 1)."""
    body = _round([(0, z0), (R, z0), (R, z0 + H), (0, z0 + H)], min(1.2, R * .12), 4)
    start = len(V)
    lathe_into(V, F, FM, 0, body, (0, 0, 0), 96)
    _hand_finish(V, start, R, z0, H, r)
    tube = max(.45, min(.8, R * .06))
    star = dict(ridges=7, twist=.55, vary=.08)
    bead_ring(V, F, FM, 0, R + tube * .2, z0 + tube * .8, tube, max(18, int(2 * math.pi * R / (tube * 2.3))), **star)
    if not (drip and top_tier):
        bead_ring(V, F, FM, 0, R - tube * .9, z0 + H + tube * .15, tube * .8, max(14, int(2 * math.pi * R / (tube * 2.1))), **star)
    if drip and top_tier:
        # ganache cap over the top + skirt with drips (seeded lengths), rounded drip tips
        seg = 144; zt = z0 + H
        drips = [(r.uniform(0, 2 * math.pi), r.uniform(.25, 1.0) * H * .45, r.uniform(.07, .12)) for _ in range(int(R * 1.1))]

        def drop(th):
            d = .5
            for c, L, w in drips:
                dd = math.atan2(math.sin(th - c), math.cos(th - c)) / w
                d = max(d, .5 + L * math.exp(-dd * dd))
            return d
        cap = [(0, zt + .45), (R * .7, zt + .45), (R - .2, zt + .35), (R + .3, zt - .05)]
        rows = []
        for i in range(seg):
            th = 2 * math.pi * i / seg; zb = zt - drop(th)
            col = [(rr, zz) for rr, zz in cap]
            n = 8
            for k in range(1, n + 1):
                col.append((R + .3, zt - .05 - (zt - .05 - zb) * k / n))
            for k in range(1, 5):          # rounded tip back into the cake side
                a = math.pi / 2 * k / 4
                col.append((R + .3 - .32 * (1 - math.cos(a)), zb - .3 * math.sin(a)))
            row = []
            for rr, zz in col:
                if rr < 1e-4:
                    row.append(None)
                else:
                    row.append(len(V)); V.append((rr * math.cos(th), rr * math.sin(th), zz))
            rows.append(row)
        pole = len(V); V.append((0, 0, zt + .45))
        for i in range(seg):
            a, b = rows[i], rows[(i + 1) % seg]
            F.append((pole, a[1], b[1])); FM.append(1)
            for k in range(1, len(a) - 1):
                F.append((a[k], a[k + 1], b[k + 1], b[k])); FM.append(1)
        bead_ring(V, F, FM, 1, R - .9, zt + .6, .5, max(16, int(2 * math.pi * R / 1.3)))


def _top_dressing(o, p, R, ztop, r):
    lights = []
    n = int(p["candles"])
    if p["topping"] == "berries":
        V, F, FM = [], [], []
        nb = max(8, int(2 * math.pi * R * .78 / 2.2))
        for i in range(nb):
            a = 2 * math.pi * i / nb + r.uniform(-.08, .08)
            rad = r.uniform(.75, 1.0)
            rr = R * .8 + r.uniform(-.3, .3)
            c = (rr * math.cos(a), rr * math.sin(a), ztop - .25)
            s0 = len(V)
            lathe_into(V, F, FM, 0, sphere_profile(rad, 8), c, 12)
            # Irregular fruit (2026-11-11 P1: identical round beads): own squash, lean and lumps.
            sx, sy, sz = r.uniform(.86, 1.08), r.uniform(.86, 1.08), r.uniform(.82, 1.12)
            lean = r.uniform(-.25, .25); ph = r.uniform(0, 6.283)
            for k in range(s0, len(V)):
                x, y, z = (V[k][q] - c[q] for q in range(3))
                lump = 1 + .06 * math.sin(3 * math.atan2(y, x) + ph) * math.sin(z * 2.5 + ph)
                x, y, z = x * sx * lump, y * sy * lump, z * sz
                x, z = x + lean * z, z
                V[k] = (c[0] + x, c[1] + y, c[2] + z)
        mesh_object(o, "berries", V, F, ["berry_red"], FM)
    if n:
        V, F, FM = [], [], []; W, WF, WM = [], [], []; L, LF, LM = [], [], []
        ring_r = 0 if n == 1 else min(R * .55, max(1.6, .55 * n))
        for i in range(n):
            a = 2 * math.pi * i / n + .3
            x, y = ring_r * math.cos(a), ring_r * math.sin(a)
            h = 6.0
            prof = [(0, 0), (.3, 0), (.3, h - .1), (.22, h), (0, h)]
            lathe_into(V, F, FM, i % 2, prof, (x, y, ztop - .6), 12)
            tip = wick(W, WF, WM, 0, (x, y, ztop - .6 + h - .05), .8, .1)
            if p["lit"] == "on":
                base = (tip.x - .02, tip.y, tip.z - .35)
                lathe_into(L, LF, LM, 0, flame_profile(.62, 1.7), base, 14)
                lights.append(flame_light("flame_%d" % i, (base[0], base[1], base[2] + .6)))
        mesh_object(o, "candles", V, F, [p["candle_wax"], "wax_ivory"], FM)
        mesh_object(o, "wicks", W, WF, ["wick_black"], WM)
        if L:
            mesh_object(o, "flame", L, LF, ["flame"], LM)
    return lights


def _finish(o, p, R, ztop, r):
    lights = _top_dressing(o, p, R, ztop, r)
    set_dynamic(o, light_sources=lights, decor=decor_meta(o, "cake", "round", "surface", 1,
                                                          base_part="stand" if p["stand"] != "none" else "cake"))
    return o


def round_single(p):
    o = root("cake_round_single"); r = rng(p["seed"], 131)
    R, H = p["diameter"] / 2, p["height"]
    z0 = _stand(o, p["stand"], R)
    V, F, FM = [], [], []
    _tier(V, F, FM, R, z0, H, p["drip"] == "on", r, True)
    mesh_object(o, "cake", V, F, [FROSTING[p["frosting"]], "frosting_cocoa" if p["frosting"] != "cocoa" else "frosting_cream"], FM)
    return _finish(o, p, R, z0 + H + (.45 if p["drip"] == "on" else 0), r)


def round_tiered(p):
    o = root("cake_round_tiered"); r = rng(p["seed"], 137)
    R0, H = p["diameter"] / 2, p["tier_height"]
    n = int(p["tiers"]); step = p["tier_ratio"]
    z0 = _stand(o, p["stand"], R0)
    V, F, FM = [], [], []
    z = z0; R = R0
    for i in range(n):
        Ri = R0 * step ** i
        _tier(V, F, FM, Ri, z, H * (1 - .08 * i), p["drip"] == "on", r, i == n - 1)
        z += H * (1 - .08 * i); R = Ri
    mesh_object(o, "cake", V, F, [FROSTING[p["frosting"]], "frosting_cocoa" if p["frosting"] != "cocoa" else "frosting_cream"], FM)
    return _finish(o, p, R, z + (.45 if p["drip"] == "on" else 0), r)


def install(register):
    common = {
        "frosting": choice("cream", list(FROSTING), "Buttercream colour: cream / blush / cocoa / sage"),
        "drip": choice("off", ["on", "off"], "Ganache drip on the top tier (cocoa, or cream on a cocoa cake)"),
        "candles": {"type": "integer", "default": 6, "minimum": 0, "maximum": 12, "unit": "unitless",
                    "description": "Birthday candles on the top (0 = no candles)"},
        "candle_wax": choice("wax_blush", WAX, "Candle colour (alternates with ivory)"),
        "lit": choice("on", ["on", "off"], "Candles lit: emissive flame child (1900 K) + light sources"),
        "topping": choice("berries", ["berries", "none"], "Ring of berries on the top"),
        "stand": choice("stand", ["stand", "plate", "none"], "Pedestal cake stand, flat ceramic plate, or none"),
        "seed": {"type": "integer", "default": 3, "minimum": 0, "maximum": 9999, "unit": "unitless",
                 "description": "Variation seed (drip lengths, berry jitter)"}}
    rules = [{"relation": "on_top", "description": "Centrepiece on a dining / coffee table or sideboard support_surface, stand fully on the surface >= 8 cm from the edge; one cake (with its stand and candles) = one decor group; with candles lit keep >= 30 cm clear above",
              "room_functions": ["dining", "living", "multi_use"]}]

    def meta(d, h, desc, zf):
        return {"bbox_cm": {"min": [-d / 2, -d / 2, 0], "max": [d / 2, d / 2, h], "size": [d, d, h]}, "mount": "surface",
                "clearance_cm": {"top": 30}, "support_surfaces": [], "role": "decor", "description": desc,
                "light_sources": [flame_light("flame_0", (0, 0, zf))],
                "decor": {"category": "cake", "footprint_cm": [d, d], "footprint_area_cm2": round(math.pi * d * d / 4, 1),
                          "footprint_shape": "round", "groups": 1, "host_surface": "surface", "canopy_cm": [d, d]}}

    sp = dict(common)
    sp.update({"diameter": number("diameter", 20, 14, 30, "Cake diameter"),
               "height": number("height", 10, 6, 15, "Cake height (frosted)")})
    register("cake", "round_single", round_single, sp,
             meta(26, 28, "Round frosted birthday cake: soft top edge, piped bead borders, optional ganache drip, berries and lit candles, on a pedestal stand or plate.", 26),
             rules, catalog_label_params=["diameter", "frosting", "candles"])
    tp = dict(common)
    tp.update({"diameter": number("diameter", 24, 18, 34, "Bottom tier diameter"),
               "tiers": {"type": "integer", "default": 3, "minimum": 2, "maximum": 4, "unit": "unitless", "description": "Number of tiers"},
               "tier_height": number("tier_height", 9, 6, 13, "Bottom tier height (upper tiers 8 % lower each)"),
               "tier_ratio": dict(number("tier_ratio", .72, .6, .82, "Each tier's diameter as a fraction of the one below"), unit="unitless"),
               "candles": dict(common["candles"], default=0)})
    tp["stand"] = dict(common["stand"], default="plate")
    register("cake", "round_tiered", round_tiered, tp,
             meta(31, 32, "Tiered round celebration cake (2-4 frosted tiers, bead borders, optional drip on the top tier, berries, candles).", 32),
             rules, catalog_label_params=["diameter", "tiers", "frosting"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_standard(params):
    return _group05_create(494, params)
