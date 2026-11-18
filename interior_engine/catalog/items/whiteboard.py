"""Mobile double-sided whiteboard: two upright tubes on caster foot bars joined by a low stretcher,
a framed glossy melamine board held between the uprights by pivot collars, and a lipped marker
tray bolted to the bottom rail.

2026-11-18 repair r11 (review: casters hung 4.6 cm below and beside the feet, tubes floated
2.5 cm above their bases, the marker tray floated in front of the board, the frame was thin and
the board a flat cream panel, and two separate feet had no cross bracing):
- each caster (wheel, axle, fork plates, top plate) sits directly under its foot bar and its
  top plate touches the bar's underside; the uprights run down INTO the foot bars;
- a stretcher tube joins the two uprights low down, so the stand is one rigid frame;
- the board frame (3.5 cm rails) spans exactly between the uprights and is carried by pivot
  collars that wrap the uprights at mid height;
- the marker tray is an extruded L / lip profile whose back flange is fixed to the bottom rail;
- the writing surface is a glossy white melamine variant, the metal a satin variant.
Front = -Y, x centred, floor z = 0.
"""
import math
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items._casework import prism
from interior_engine.catalog.items.tableware import material_variant, use_material


def rolling(p):
    o = root("whiteboard_rolling"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    metal = material_variant(t, "whiteboard_satin_" + t, rough=.24)
    board = material_variant("lacquer_cream", "whiteboard_melamine", color="#F4F3EF", rough=.12)
    M = lambda ob: use_material(ob, metal)
    ur = 1.6                                         # upright tube radius
    xs = w / 2 - ur                                  # upright axes
    bar_z0, bar_z1 = 9.0, 12.2                       # foot bar underside / top
    # ---- foot bars, casters, uprights, stretcher
    for i, s in enumerate((-1, 1)):
        x = s * xs
        M(cube(o, "caster_foot_%d" % i, (2 * ur, d - 1, bar_z1 - bar_z0), (x, 0, (bar_z0 + bar_z1) / 2), t, 3, 2))
        for j, sy in enumerate((-1, 1)):
            y = sy * (d / 2 - 4.5)
            wh = cylinder(o, "caster_%d_%d" % (i, j), 3.5, 2.2, (x, y, 3.5), "rubber_black", 32, 4)
            wh.rotation_euler[1] = math.pi / 2
            ax = cylinder(o, "caster_axle_%d_%d" % (i, j), .5, 3.1, (x, y, 3.5), t, 16, .5)
            ax.rotation_euler[1] = math.pi / 2; M(ax)
            for k, dx in enumerate((-1.4, 1.4)):
                M(cube(o, "caster_fork_%d_%d_%d" % (i, j, k), (.35, 2.6, 6.5), (x + dx, y, 5.75), t, .5, 1))
            M(cube(o, "caster_top_plate_%d_%d" % (i, j), (2 * ur, 4.4, .7), (x, y, bar_z0 - .3), t, .8, 1))
        L = h - (bar_z1 - 1.5)
        M(cylinder(o, "vertical_support_tube_%d" % i, ur, L, (x, 0, bar_z1 - 1.5 + L / 2), t, 32, 4))
        M(cylinder(o, "upright_base_collar_%d" % i, ur + .7, .9, (x, 0, bar_z1 + .45), t, 32, 2))
    st = cylinder(o, "lower_stretcher_tube", 1.3, 2 * xs, (0, 0, 26.0), t, 24, 1)
    st.rotation_euler[1] = math.pi / 2; M(st)
    # ---- framed board between the uprights
    fx = xs - ur                                     # frame outer half width (touches the uprights)
    rail, fd = 3.5, 3.2
    zb0 = h * .36; zb1 = zb0 + h * .56 + 2 * rail
    W = 2 * fx
    for s, name in ((-1, "bottom"), (1, "top")):
        z = zb0 + rail / 2 if s < 0 else zb1 - rail / 2
        M(cube(o, "top_bottom_frame_" + name, (W, fd, rail), (0, 0, z), t, 3, 2))
    for s in (-1, 1):
        M(cube(o, "aluminium_side_rail_%d" % (0 if s < 0 else 1), (rail, fd, zb1 - zb0 - 2 * rail), (s * (fx - rail / 2), 0, (zb0 + zb1) / 2), t, 3, 2))
    pnl = cube(o, "erasable_white_panel", (W - 2 * rail + 1.0, 1.8, zb1 - zb0 - 2 * rail + 1.0), (0, 0, (zb0 + zb1) / 2), "lacquer_cream", 1.0, 2)
    use_material(pnl, board)
    zm = (zb0 + zb1) / 2
    for i, s in enumerate((-1, 1)):
        # pivot collar wrapping the upright, its boss bolted to the side rail
        M(cylinder(o, "pivot_collar_%d" % i, ur + .8, 5.0, (s * xs, 0, zm), t, 32, 2))
        bo = cylinder(o, "pivot_boss_%d" % i, 1.4, ur + .5, (s * (fx - .5 + xs) / 2, 0, zm), t, 24, 1)
        bo.rotation_euler[1] = math.pi / 2; M(bo)
    # ---- marker tray: back flange fixed to the bottom rail's front face, floor and lip
    r0, r1 = zb0, zb0 + rail
    yf = -fd / 2
    prof = [(yf - 6.0, r0 - 1.0), (yf, r0 - 1.0), (yf, r1), (yf - .3, r1), (yf - .3, r0 - .6),
            (yf - 5.6, r0 - .6), (yf - 5.6, r0 + 1.2), (yf - 6.0, r0 + 1.2)]
    tl = W * .5
    M(prism(o, "marker_tray", prof, -tl / 2, tl / 2, t, 0))
    for j in range(3):
        c = cylinder(o, "marker_pen_%d" % j, .9, 13, ((j - 1) * 15.0, yf - 3.0 - (j - 1) * .4, r0 - .6 + .9), ("brass" if j == 0 else "metal_dark"), 16, .2)
        c.rotation_euler[1] = math.pi / 2
    return o


def install(register): install_form(register, "whiteboard", "rolling", rolling, (120, 55, 180), "Double-sided mobile whiteboard with genuine caster wheels, rigid tube supports, marker tray and framed writing surface", role="equipment")
