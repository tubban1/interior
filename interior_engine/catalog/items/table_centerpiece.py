"""Table centerpiece: three wax pillar candles and river pebbles on a low oval glazed tray.

2026-11-18 repair r11 (review: candles overlapped in the back view, pebbles were flat black
coins, candles were bare cylinders with no wax pool / drips / wick, the tray a flat sage slab):
- the tray is a turned oval dish (flat well, rising rolled rim, foot ring) in a glazed ceramic
  for the lacquer finishes, so it reads as a real ceramic tray;
- three ivory wax pillars with a sunken melt pool, a rounded rim, wax drips down the side and a
  real black wick, each standing on a small metal drip plate (trim finish), spaced with clear
  gaps so they never touch from any view;
- six rounded, flattened river pebbles in stone tones nestle between the candles on the well.
Everything scales with width / depth / height; the bbox fills the declared 38 x 22 x 26 cm.
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe, rod
from interior_engine.catalog.items.tableware import dish_profile, material_variant, use_material, _film_segments
from interior_engine.catalog.modeling import line

TRAY = {"lacquer_sage": "ceramic_sage", "lacquer_cream": "ceramic"}


def _pebble(o, part, x, y, z0, a, b, c, rot, mat):
    """Flattened river pebble: an ellipsoid (semi-axes a, b, c cm) resting at z0, yawed by rot."""
    prof = [(math.cos(t), math.sin(t)) for t in [-math.pi / 2 + math.pi * k / 10 for k in range(11)]]
    prof[0] = (0, -1.0); prof[-1] = (0, 1.0)
    ob = lathe(o, part, prof, mat, 28)
    cr, sr = math.cos(rot), math.sin(rot)
    for v in ob.data.vertices:
        px, py, pz = v.co.x * 100 * a, v.co.y * 100 * b, v.co.z * 100 * c
        # a slightly flatter underside, like a stone settled on its belly
        if pz < 0:
            pz *= .7
        v.co = ((x + px * cr - py * sr) / 100, (y + px * sr + py * cr) / 100, (z0 + c * .7 + pz) / 100)
    ob.data.update()
    return ob


def _wax():
    """Warm ivory pillar wax (r13: flat uniform white): soft mottled cream with a waxy sheen and
    subsurface glow; the melt pool is a deeper, more translucent-looking amber cream."""
    import bpy
    fresh = bpy.data.materials.get("Interior/wax_ivory_pillar_r13") is None
    body = material_variant("wax_ivory", "wax_ivory_pillar_r13", ramp=("#E6D6BA", "#FAF2E2"), rough=.34,
                            noise_scale=160, noise_detail=3, bump_strength=.12, bump_distance=.00018)
    pool = material_variant("wax_ivory", "wax_ivory_pool_r13", ramp=("#D9C29A", "#EEDDBE"), rough=.18,
                            noise_scale=90, bump_strength=.05)
    if fresh:
        for m in (body, pool):
            p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            p.inputs["Subsurface Weight"].default_value = .35
            p.inputs["Subsurface Radius"].default_value = (1.0, .55, .3)
            p.inputs["Subsurface Scale"].default_value = .006
            p.inputs["Sheen Weight"].default_value = .25
            p.inputs["Sheen Tint"].default_value = (1.0, .93, .82, 1.0)
    return body, pool


def _candle(o, j, x, y, z0, r, H, wax, wick):
    """Pillar candle standing at z0: sunken melt pool, softly melted rim, wax runs moulded INTO
    the wall and a round wick.
    2026-11-19 r13 (review: drips were blocky clipped notches, wicks flat black slivers, wax
    flat white): the drips are smooth bulges of the candle's own surface (dense wall rings near
    the top, displaced outward with a rounded drop at the end of each run), the rim dips in a
    soft wave, the wick is a 2.6 mm round curled cord with a charred tip, and the wax is a
    warm mottled ivory with a deeper amber melt pool."""
    zt = z0 + H
    wall = [z0 + .25]
    zz = z0 + .25
    while zz + 1.5 < zt - 6.0:
        zz += 1.5; wall.append(zz)
    zz = max(zz, zt - 6.0)
    while zz + .3 < zt - .3:
        zz += .3; wall.append(zz)
    prof = [(0, z0), (r - .25, z0)] + [(r, w) for w in wall] + [(r, zt - .3), (r - .1, zt - .05),
            (r - .3, zt), (r - .6, zt - .12), (r * .55, zt - .5), (r * .25, zt - .6), (0, zt - .6)]
    seg = 128
    ob = lathe(o, "candle_body_%d" % j, prof, "wax_ivory", seg)
    body, pool = wax
    use_material(ob, body)
    k_pool = len(prof) - 5                         # segments from the inner rim edge inward
    _film_segments(ob, prof, seg, pool, lambda k, a, b: k >= k_pool)
    drips = [(.6 + j, min(5.4, H * .16)), (2.4 + j, min(5.4, H * .09)), (4.3 + j, min(5.4, H * .12))]
    for v in ob.data.vertices:
        px, py, pz = v.co.x * 100, v.co.y * 100, v.co.z * 100
        rr = math.hypot(px, py)
        if rr < r * .5 or pz < zt - 6.2:
            continue
        th = math.atan2(py, px)
        if pz > zt - .2:                           # softly melted, wavy rim
            pz -= .07 * (1 + math.sin(3 * th + 1.7 * j))
        grow = 0.0
        for ang, L in drips:
            dth = math.atan2(math.sin(th - ang), math.cos(th - ang))
            u = (zt - pz) / L
            if u > 1.15:
                continue
            u = max(0.0, u)
            tip = math.exp(-((u - .9) / .12) ** 2)
            wd = .42 * (1 + .45 * tip)
            t = .2 * math.sqrt(max(0.0, 1 - min(1.0, u / 1.12) ** 6)) + .08 * tip
            grow += t * math.exp(-(dth * r / wd) ** 2)
        s = (rr + grow) / rr
        v.co = (px * s / 100, py * s / 100, pz / 100)
    ob.data.update()
    ob.location = (x / 100, y / 100, 0)
    # wick: round braided cord rooted in the melt pool, curling over with a charred tip
    line(o, "unlit_wick_%d" % j, [(x, y, zt - .7), (x, y, zt - .1), (x + .03, y, zt + .15),
                                 (x + .1, y, zt + .32), (x + .2, y, zt + .42)], 1.3, wick)


def candle(p):
    o = root("table_centerpiece_candle")
    w, d, h = p["width"], p["depth"], p["height"]
    b, t = p["body"], p["trim"]
    sx, sy = w / 38.0, d / 22.0
    # oval turned tray: outer half-length w/2, half-width d/2
    tt = .6
    R = w / 2 - tt / 2
    prof, _ = dish_profile(R, .82, 2.2, tt, .7, .3, 12)
    tray = lathe(o, "low_tray", prof, TRAY.get(b, b), 128)
    ky = (d / 2) / (w / 2)
    for v in tray.data.vertices:
        v.co.y *= ky
    tray.data.update()
    zf = .3 + tt                                     # top of the tray well
    # candles on drip plates, clear gaps between them
    r = 3.2 * min(sx, sy) ** .5
    H2 = h - zf - .3 - .55                           # tallest wick tip touches the declared height
    spots = ((-10.0 * sx, 1.5 * sy, H2 * .68), (0.0, -1.0 * sy, H2), (10.0 * sx, 2.0 * sy, H2 * .5))
    wax = _wax()
    for j, (x, y, H) in enumerate(spots):
        plate = [(0, zf), (r + .45, zf), (r + .6, zf + .12), (r + .55, zf + .3), (0, zf + .3)]
        pl = lathe(o, "candle_drip_plate_%d" % j, plate, t, 64)
        pl.location = (x / 100, y / 100, 0)
        _candle(o, j, x, y, zf + .3, r, H, wax, "wick_black")
    # river pebbles resting on the tray well between the candles
    stones = ((-5.2, -4.4, 1.7, 1.2, .85, .4, "travertine"), (-2.6, -6.1, 1.2, .9, .7, 1.2, "ceramic_charcoal"),
              (5.2, -4.9, 1.5, 1.1, .8, -.3, "stone_light"), (4.6, 5.4, 1.4, 1.0, .75, .9, "ceramic_charcoal"),
              (12.8, -3.4, 1.3, 1.0, .7, .2, "travertine"), (-12.6, -3.6, 1.1, .8, .6, 2.0, "stone_light"))
    for j, (x, y, a, bb, c, rot, mat) in enumerate(stones):
        _pebble(o, "decorative_pebble_%d" % j, x * sx, y * sy, zf, a, bb, c, rot, mat)
    return o


def install(register):
    install_form(register, "table_centerpiece", "candle", candle, [38, 22, 26], 'Three unlit candles on a low decorative centerpiece tray', role='decor')
