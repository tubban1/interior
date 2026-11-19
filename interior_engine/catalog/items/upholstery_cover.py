"""A fitted, freestanding slipcover on a conventional armchair.

2026-11-18 repair r11 (review: skirt was four loose slabs with gaps and an open slot at the back,
the back panel stopped short of seat and arms, seam piping stuck out as floating sticks, cushions
floated with mismatched sizes, flat colour, no legs). Rebuilt as one tailored body:
- one continuous covered base (all four sides closed) with a box skirt band at the hem and a
  welt round its top, standing on four short walnut bun feet that peek below the hem;
- two rolled arms and a full-width back that all sit ON the base deck and overlap each other at
  the rear corners (no gaps), each arm front framed by a welt panel seam;
- a seat cushion that fills the space between the arms and runs back to the backrest, and a
  loose back cushion resting on the seat cushion against the backrest;
- all piping is a closed welt loop lying on a flat cover face (half embedded), never a free rod;
- the textile is a Form-local variant of the chosen fabric with stronger weave contrast / bump.
Front = -Y, x centred, floor z = 0.
"""
import math
from interior_engine.catalog.modeling import root, cube, soft, line, tapered_leg, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.tableware import material_variant, use_material

WEAVE = {"linen_oat": ("#9A8466", "#DCCBAE"), "sofa_fabric": ("#5E6F56", "#A9B79C"),
         "fabric_clay": ("#8A503F", "#CC9577")}
WELT = 4.5          # piping radius, mm


def _rrect(c, hu, hv, r, axes, fixed, n=6):
    """Closed rounded rectangle (centre c=(u, v), half sizes hu, hv, corner radius r) in the plane
    spanned by world axes `axes` (e.g. (0, 1) = XY) at world coordinate `fixed` on the third axis.
    Last point repeats the first, so modeling.line() builds a welded cyclic welt."""
    r = min(r, hu * .9, hv * .9)
    pts = []
    for cu, cv, a0 in ((hu - r, hv - r, 0), (-(hu - r), hv - r, 90), (-(hu - r), -(hv - r), 180), (hu - r, -(hv - r), 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((c[0] + cu + r * math.cos(a), c[1] + cv + r * math.sin(a)))
    pts.append(pts[0])
    third = 3 - axes[0] - axes[1]
    out = []
    for u, v in pts:
        q = [0.0, 0.0, 0.0]; q[axes[0]] = u; q[axes[1]] = v; q[third] = fixed
        out.append(tuple(q))
    return out


def _fabric(textile):
    """Form-local coarse woven slipcover cloth: contrast ramp, thread pitch x0.5, full bump."""
    import bpy
    key = "slipcover_r13_" + textile
    fresh = bpy.data.materials.get("Interior/" + key) is None
    m = material_variant(textile, key, ramp=WEAVE.get(textile), bump_strength=1.0)
    if fresh:
        for n in m.node_tree.nodes:
            if n.type == "TEX_WAVE":
                n.inputs["Scale"].default_value *= .5
    return m


def armchair(p):
    # 2026-11-19 repair r13 (review: salmon piping drawn as flat rectangles on the back panel, arm
    # ends and back cushion; crude boxy slab arms / tall flat back / deep plinth; weave invisible;
    # bun feet hidden under the skirt). Now a conventional slipcovered armchair:
    # - piping only where a slipcover really has seams: round the seat cushion and the back
    #   cushion at mid-thickness (the welt follows their rounded outline) and on the skirt top;
    # - rolled arms (a narrower arm panel under a 14.5 cm diameter roll that overhangs it) and a
    #   backrest with a rolled top; the back cushion stops 13 cm below the top so the roll shows;
    # - short 7.5 cm dressmaker skirt on a raised base, standing on 10 cm tapered walnut legs;
    # - coarser, higher-contrast weave (Form-local variant). Bbox unchanged.
    o = root("upholstery_cover_armchair")
    w, d, h = p["width"], p["depth"], p["height"]
    textile, piping = p["textile"], p["piping"]
    fab = _fabric(textile)
    parts = []
    foot = 10.0                      # visible leg height under the skirt
    deck = h * .40                   # top of the covered base (seat deck)
    seat_t = 12.0
    arm_top = h * .70
    aw = 15.0                        # arm width (roll diameter 14.5)
    bt = 17.0                        # backrest thickness
    yb = d / 2 - bt                  # front face of the backrest
    xi = w / 2 - .5 - aw             # inner face of each arm (cushion edge)
    # ---- covered base, short skirt and legs
    parts.append(soft(o, "fitted_base_cover", (w - 1, d - 1, deck - foot), (0, 0, (foot + deck) / 2), textile, 2.5))
    s0, s1 = foot - .5, foot + 7.0
    parts.append(cube(o, "box_skirt_band", (w, d, s1 - s0), (0, 0, (s0 + s1) / 2), textile, 6, 3))
    line(o, "skirt_top_welt", _rrect((0, 0), (w - .9) / 2, (d - .9) / 2, 2.5, (0, 1), s1), WELT, piping)
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            tapered_leg(o, "bun_foot_%d_%d" % (i, j), 4.4, 3.0, foot + .4, (sx * (w / 2 - 7), sy * (d / 2 - 7), (foot + .4) / 2), "walnut", 20)
    # ---- rolled arms (panel + overhanging roll, both run into the backrest)
    rr = 7.25
    for sign, side in ((-1, "left"), (1, "right")):
        y0, y1 = -d / 2 + .5, yb + 3.0
        px0, px1 = w / 2 - 14.0, w / 2 - 1.0            # arm panel, inset under the roll
        cxp = sign * (px0 + px1) / 2
        parts.append(soft(o, side + "_fitted_arm_cover", (px1 - px0, y1 - y0, arm_top - rr - deck + 1.0), (cxp, (y0 + y1) / 2, (deck + arm_top - rr + 1.0) / 2), textile, 3))
        roll = cylinder(o, side + "_arm_roll", rr, y1 - y0, (sign * (w / 2 - .25 - rr), (y0 + y1) / 2, arm_top - rr), textile, 48, 25)
        roll.rotation_euler[0] = math.pi / 2
        parts.append(roll)
    # ---- backrest on the deck with a rolled top
    rb = (bt - .5) / 2
    ybc = (yb + d / 2 - .5) / 2
    parts.append(soft(o, "back_upper_fitted_panel", (w - 1.4, bt - .5, h - rb - deck), (0, ybc, (deck + h - rb) / 2), textile, 4))
    top = cylinder(o, "back_top_roll", rb, w - 1.4, (0, ybc, h - rb), textile, 48, 25)
    top.rotation_euler[1] = math.pi / 2
    parts.append(top)
    # ---- seat cushion between the arms, back cushion on it against the backrest
    sy0, sy1 = -d / 2 + 1.0, yb + .5
    parts.append(soft(o, "seat_fitted_cushion", (2 * xi + .6, sy1 - sy0, seat_t), (0, (sy0 + sy1) / 2, deck + seat_t / 2), textile, 4))
    line(o, "seat_cushion_welt", _rrect((0, (sy0 + sy1) / 2), xi + .3, (sy1 - sy0) / 2, 4.0, (0, 1), deck + seat_t / 2), WELT, piping)
    by0 = yb - 13.0
    bz0, bz1 = deck + seat_t, h - 13.0
    cd = yb + .5 - by0
    parts.append(soft(o, "back_loose_cushion", (2 * xi + .6, cd, bz1 - bz0), (0, (by0 + yb + .5) / 2, (bz0 + bz1) / 2), textile, 5))
    # welt round the cushion at mid-thickness, on its rounded outline (soft radius = cd/3)
    line(o, "back_cushion_welt", _rrect((0, (bz0 + bz1) / 2), xi + .3, (bz1 - bz0) / 2, min(5, cd / 3), (0, 2), (by0 + yb + .5) / 2), WELT, piping)
    for ob in parts:
        use_material(ob, fab)
    return o


def install(register):
    params = {
        "width": number("width", 84, 72, 105, "Overall fitted armchair width in cm"),
        "depth": number("depth", 86, 70, 102, "Overall fitted cover depth in cm"),
        "height": number("height", 91, 76, 108, "Overall fitted cover height in cm"),
        "textile": choice("linen_oat", ("linen_oat", "fabric_clay", "sofa_fabric"), "Fitted woven fabric"),
        "piping": choice("fabric_clay", ("fabric_clay", "linen_oat"), "Visible sewn-edge piping"),
    }
    metadata = {
        "bbox_cm": {"min": [-42, -43, 0], "max": [42, 43, 91], "size": [84, 86, 91]},
        "mount": "floor", "role": "decor",
        "clearance_cm": {"front": 58, "behind": 8}, "support_surfaces": [],
        "description": "Self-generated upholstered armchair slipcover with fitted back, seat, separate draped arms, side/front/back skirts and seams; not load bearing."
    }
    register("upholstery_cover", "armchair", armchair, params, metadata,
             [{"relation": "floor", "description": "Represent textile wrapped on a pre-existing freestanding armchair. Not structurally load-bearing."}],
             catalog_label_params=["width", "depth", "height", "textile"])
