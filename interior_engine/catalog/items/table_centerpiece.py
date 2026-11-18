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
from interior_engine.catalog.items.tableware import dish_profile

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


def _candle(o, j, x, y, z0, r, H, wax, wick):
    """Pillar candle standing at z0: sunken melt pool, rounded rim, drips and a wick."""
    prof = [(0, z0), (r - .25, z0), (r, z0 + .25), (r, z0 + H - .3), (r - .1, z0 + H - .05),
            (r - .3, z0 + H), (r - .6, z0 + H - .12), (r * .55, z0 + H - .5), (r * .25, z0 + H - .6), (0, z0 + H - .6)]
    ob = lathe(o, "candle_body_%d" % j, prof, wax, 64)
    ob.location = (x / 100, y / 100, 0)
    # wax drips running down from the rim (tapered, rounded runs hugging the wall)
    for k, (ang, L) in enumerate(((.6 + j, H * .16), (2.4 + j, H * .09), (4.3 + j, H * .12))):
        cx, cy = x + (r - .05) * math.cos(ang), y + (r - .05) * math.sin(ang)
        rod(o, "candle_%d_wax_drip_%d" % (j, k), (cx, cy, z0 + H - .15), (cx, cy, z0 + H - .15 - L), .3, .16, wax, 16, .15)
    # wick: rooted in the melt pool, slightly bent, charred tip
    rod(o, "unlit_wick_%d" % j, (x, y, z0 + H - .65), (x + .12, y, z0 + H + .55), .09, .07, wick, 12, .05)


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
    for j, (x, y, H) in enumerate(spots):
        plate = [(0, zf), (r + .45, zf), (r + .6, zf + .12), (r + .55, zf + .3), (0, zf + .3)]
        pl = lathe(o, "candle_drip_plate_%d" % j, plate, t, 64)
        pl.location = (x / 100, y / 100, 0)
        _candle(o, j, x, y, zf + .3, r, H, "wax_ivory", "wick_black")
    # river pebbles resting on the tray well between the candles
    stones = ((-5.2, -4.4, 1.7, 1.2, .85, .4, "travertine"), (-2.6, -6.1, 1.2, .9, .7, 1.2, "ceramic_charcoal"),
              (5.2, -4.9, 1.5, 1.1, .8, -.3, "stone_light"), (4.6, 5.4, 1.4, 1.0, .75, .9, "ceramic_charcoal"),
              (12.8, -3.4, 1.3, 1.0, .7, .2, "travertine"), (-12.6, -3.6, 1.1, .8, .6, 2.0, "stone_light"))
    for j, (x, y, a, bb, c, rot, mat) in enumerate(stones):
        _pebble(o, "decorative_pebble_%d" % j, x * sx, y * sy, zf, a, bb, c, rot, mat)
    return o


def install(register):
    install_form(register, "table_centerpiece", "candle", candle, [38, 22, 26], 'Three unlit candles on a low decorative centerpiece tray', role='decor')
