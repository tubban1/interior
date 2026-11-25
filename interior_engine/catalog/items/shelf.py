"""Shelving: floor-standing bookcase (adjustable number of levels) and wall shelf (mount: wall).

bookcase: back on +Y, front -Y, centred on x=0, floor z=0. Two constructions:
  wood_box    - sides to the floor, recessed kick plinth, top, back panel (or open back),
                shelves set back 1 cm from the front edge;
  metal_frame - four dark square-tube posts on levelling feet, side rails under every board,
                wood boards, back X-brace.
wall_shelf: origin is on the wall plane (y=0, geometry extends to -Y) at the TOP surface of the
lowest board (z=0); extra tiers stack upward, brackets hang below. The scene sets the mount height.
Every board top is written to metadata.support_surfaces (height, usable size, centre, clear height).
No random numbers. Inputs in cm.
"""
import math
from interior_engine.catalog.modeling import root, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import (panel, prism, surface, set_dynamic, frame_material,
                                                     BACK_T, FINISHES)

SIDE_T = 2.0
BOARD_T = 2.2
MIN_CLEAR = 18.0   # smallest useful compartment (paperbacks)


def integer(default, minimum, maximum, description):
    return {"type": "integer", "default": default, "minimum": minimum, "maximum": maximum, "description": description, "unit": "unitless"}


# ---------------------------------------------------------------- bookcase
def _bookcase_plan(p):
    """Board top heights (bottom..top) for either construction; the shelf count is reduced if the
    compartments would be lower than MIN_CLEAR (reported as shelf_count_effective)."""
    w, d, h, n = p["width"], p["depth"], p["height"], p["shelf_count"]
    if p["construction"] == "wood_box":
        lo = 8.0 + BOARD_T            # top of the bottom board (kick plinth 8 cm)
        hi = h - BOARD_T              # underside of the top board
    else:
        lo = 10.0 + BOARD_T
        hi = h - BOARD_T
    n = max(1, min(n, int((hi - lo + BOARD_T) // (MIN_CLEAR + BOARD_T))))
    clear = (hi - lo - (n - 1) * BOARD_T) / n
    levels = [round(lo + i * (clear + BOARD_T), 3) for i in range(n)]  # top faces of usable boards
    return w, d, h, n, levels, clear


def bookcase(p):
    o = root("shelf_bookcase")
    w, d, h, n, levels, clear = _bookcase_plan(p)
    fin = p["finish"]
    if p["construction"] == "wood_box":
        for s, name in ((-1, "side_left"), (1, "side_right")):
            panel(o, name, (SIDE_T, d, h - BOARD_T), (s * (w / 2 - SIDE_T / 2), 0, (h - BOARD_T) / 2), fin, 2.0)
        panel(o, "top", (w, d, BOARD_T), (0, 0, h - BOARD_T / 2), fin, 2.5)
        iw = w - 2 * SIDE_T
        panel(o, "kick_plinth", (iw, 1.8, 8.0), (0, -d / 2 + 2.5, 4.0), fin, 1.2)
        sd = d - (BACK_T if p["back"] == "panel" else 0) - 1.0
        cy = -d / 2 + 1.0 + sd / 2
        panel(o, "bottom", (iw, sd + 1.0, BOARD_T), (0, cy - .5, levels[0] - BOARD_T / 2), fin, 1.5)
        for i, z in enumerate(levels[1:]):
            panel(o, "shelf_%d" % i, (iw - .2, sd, BOARD_T), (0, cy, z - BOARD_T / 2), fin, 2.0)
            # 2026-11-11 P2: brass shelf pins in the sides carry each adjustable shelf (visible fixing)
            for s in (-1, 1):
                for k, yp in enumerate((cy - sd / 2 + 4.0, cy + sd / 2 - 4.0)):
                    xi = s * iw / 2
                    rod(o, "shelf_%d_pin_%d_%d" % (i, (s + 1) // 2, k), (xi, yp, z - BOARD_T - .3), (xi - s * 1.2, yp, z - BOARD_T - .3), .3, .3, "brass", 12, .1)
        if p["back"] == "panel":
            panel(o, "back_panel", (iw, BACK_T, h - BOARD_T - levels[0] + BOARD_T), (0, d / 2 - BACK_T / 2, (levels[0] - BOARD_T + h - BOARD_T) / 2), fin, .8)
        else:  # open back: a rear stretcher under the top keeps the case square
            panel(o, "rear_stretcher", (iw, 1.8, 6.0), (0, d / 2 - .9, h - BOARD_T - 3.0), fin, 1.2)
    else:
        wood = frame_material(fin)
        px, py = w / 2 - 1.0, d / 2 - 1.0
        for i, x in enumerate((-px, px)):
            for j, y in enumerate((-py, py)):
                panel(o, "post_%d_%d" % (i, j), (2.0, 2.0, h - 1.2), (x, y, 1.2 + (h - 1.2) / 2), "metal_dark", 1.0)
                cylinder(o, "foot_%d_%d" % (i, j), 1.1, 1.2, (x, y, .6), "metal_dark", 24, .5)
        boards = levels + [h]
        for k, z in enumerate(boards):
            name = "top" if k == len(boards) - 1 else ("bottom" if k == 0 else "shelf_%d" % (k - 1))
            panel(o, name, (w - 4.4, d, BOARD_T), (0, 0, z - BOARD_T / 2), wood, 2.0)
            for s, side in ((-1, "l"), (1, "r")):
                panel(o, "rail_%d_%s" % (k, side), (1.4, d - 4.0, 1.6), (s * px, 0, z - BOARD_T - .8), "metal_dark", .8)
                # 2026-11-11 P2: hex bolt heads on the rail's inner face where it meets each post
                # (inside the footprint, visible in the bays)
                for q, y in enumerate((-py + 1.6, py - 1.6)):
                    rod(o, "bolt_%d_%s_%d" % (k, side, q), (s * (px - .7), y, z - BOARD_T - .8), (s * (px - 1.05), y, z - BOARD_T - .8), .38, .38, "stainless", 6, .05)
        zb, zt = levels[0] - BOARD_T - 1.6, h - BOARD_T - 1.6
        rod(o, "brace_a", (-px, py, zb), (px, py, zt), .35, .35, "metal_dark", 12, .1)
        rod(o, "brace_b", (px, py, zb), (-px, py, zt), .35, .35, "metal_dark", 12, .1)
    set_dynamic(o, support_surfaces=_bookcase_surfaces(p))  # len(level_*) = effective shelf count
    return o


def _bookcase_surfaces(p):
    w, d, h, n, levels, clear = _bookcase_plan(p)
    if p["construction"] == "wood_box":
        iw = w - 2 * SIDE_T; sd = d - (BACK_T if p["back"] == "panel" else 0) - 1.0; cy = -d / 2 + 1.0 + sd / 2
    else:
        iw = w - 4.4; sd = d; cy = 0
    out = [surface("level_%d" % i, "shelf", z, (iw, sd), (0, cy, z), 30, clear) for i, z in enumerate(levels)]
    out.append(surface("top", "top", h, (w if p["construction"] == "wood_box" else w - 4.4, d), (0, 0, h), 20))
    return out


# ---------------------------------------------------------------- wall shelf
def _wall_plan(p):
    w, d, th, t, sp = p["width"], p["depth"], p["thickness"], p["tiers"], p["tier_spacing"]
    if p["bracket"] == "hidden":
        th = max(th, 4.0)  # floating shelves need a thick board to hide the steel rods
    bx = w / 2 - min(12.0, w * .2)
    return w, d, th, t, sp, bx


def wall_shelf(p):
    o = root("shelf_wall_shelf")
    w, d, th, t, sp, bx = _wall_plan(p)
    fin = p["finish"]; wood = frame_material(fin)
    for k in range(t):
        z = k * sp
        name = "board" if t == 1 else "board_%d" % k
        panel(o, name, (w, d, th), (0, -d / 2, z - th / 2), fin, 2.5)
        zb = z - th
        for s, side in ((-1, "l"), (1, "r")):
            x = s * bx; tag = "%d_%s" % (k, side)
            if p["bracket"] == "brass_bracket":
                arm = d * .78; drop = min(14.0, max(9.0, d * .6))
                panel(o, "bracket_plate_" + tag, (2.2, .45, drop), (x, -.225, zb - drop / 2), "brass", 1.0)
                panel(o, "bracket_arm_" + tag, (2.2, arm, .45), (x, -arm / 2, zb - .225), "brass", 1.0)
                rod(o, "bracket_strut_" + tag, (x, -.5, zb - drop + 1.5), (x, -arm * .62, zb - .5), .3, .3, "brass", 12, .1)
                for q, zz in enumerate((zb - 2.5, zb - drop + 2.5)):
                    cylinder(o, "screw_%s_%d" % (tag, q), .45, .3, (x, -.6, zz), "brass", 16, .2).rotation_euler[0] = math.pi / 2
            elif p["bracket"] == "wood_bracket":
                kd = d * .72; kh = kd * .85
                prism(o, "bracket_knee_" + tag, [(0, zb), (-kd, zb), (-kd * .82, zb - kh * .18), (0, zb - kh)], x - 1.2, x + 1.2, wood, 1.5)
        if p["bracket"] == "wood_bracket":
            panel(o, "wall_cleat" if t == 1 else "wall_cleat_%d" % k, (2 * bx - 2.6, 1.8, 4.0), (0, -.9, zb - 2.0), wood, 1.2)
            # 2026-11-11 P2: countersunk screws through the cleat into the wall
            for q, xs in enumerate((-bx * .5, 0.0, bx * .5)):
                rod(o, "cleat_screw_%d_%d" % (k, q), (xs, -1.75, zb - 2.0), (xs, -1.95, zb - 2.0), .42, .36, "brass", 16, .08)
    set_dynamic(o, support_surfaces=_wall_surfaces(p))
    return o


def _wall_surfaces(p):
    w, d, th, t, sp, bx = _wall_plan(p)
    out = []
    for k in range(t):
        clear = sp - th if k < t - 1 else None
        out.append(surface("board" if t == 1 else "board_%d" % k, "shelf", k * sp, (w, d), (0, -d / 2, k * sp), 12 if p["bracket"] != "hidden" else 8, clear))
    return out


# ---------------------------------------------------------------- registration
def install(register):
    bp = {"width": number("width", 80, 50, 120, "Overall width"),
          "depth": number("depth", 32, 24, 42, "Overall depth"),
          "height": number("height", 190, 90, 220, "Overall height"),
          "shelf_count": integer(5, 2, 8, "Usable levels (compartments) incl. the bottom board; reduced automatically so each is at least 18 cm high"),
          "construction": choice("wood_box", ["wood_box", "metal_frame"], "Solid wood case, or dark steel frame with wood boards"),
          "back": choice("panel", ["panel", "open"], "Back panel or open back (wood_box only)"),
          "finish": choice("oak", FINISHES, "Case / board finish (metal_frame boards use oak if a lacquer is chosen)")}
    bd = {k: v["default"] for k, v in bp.items()}
    register("shelf", "bookcase", bookcase, bp,
             {"bbox_cm": {"min": [-40, -16, 0], "max": [40, 16, 190], "size": [80, 32, 190]}, "mount": "floor",
              "clearance_cm": {"front": 80}, "support_surfaces": _bookcase_surfaces(bd), "role": "storage",
              "description": "Floor bookcase with adjustable number of levels; every level is a support surface for books / decor. Back on +Y."},
             [{"relation": "wall", "description": "Back (+Y) against a solid wall and anchored (anti-tip); keep 80 cm free in front; not across a window or door", "room_functions": ["living", "attic_study", "bedroom", "multi_use", "dining"]},
              {"relation": "floor", "description": "Plinth / feet on the floor; books and decor go on support_surfaces level_* (use clear_height_cm), max ~30 kg per level"}],
             catalog_label_params=["width", "height", "shelf_count", "construction"])
    wp = {"width": number("width", 80, 40, 150, "Board length"),
          "depth": number("depth", 22, 15, 32, "Board depth (out from the wall)"),
          "thickness": number("thickness", 3, 2, 5, "Board thickness (floating shelves use at least 4)"),
          "tiers": integer(1, 1, 3, "Number of stacked boards"),
          "tier_spacing": number("tier_spacing", 32, 22, 45, "Vertical distance between board tops"),
          "bracket": choice("brass_bracket", ["brass_bracket", "wood_bracket", "hidden"], "Brass L-brackets with strut, solid-wood knees with a wall cleat, or hidden (floating)"),
          "finish": choice("oak", ["oak", "walnut", "dark_wood", "lacquer_cream"], "Board finish")}
    wd = {k: v["default"] for k, v in wp.items()}
    register("shelf", "wall_shelf", wall_shelf, wp,
             {"bbox_cm": {"min": [-40, -22, -14], "max": [40, 0, 0], "size": [80, 22, 14]}, "mount": "wall",
              "clearance_cm": {"above_top_board": 25, "headroom_if_over_walkway": 190}, "support_surfaces": _wall_surfaces(wd), "role": "storage",
              "description": "Wall shelf: origin on the wall plane at the top of the lowest board; geometry extends to -Y; brackets below."},
             [{"relation": "wall", "description": "Fixed to a solid wall, lowest board top 120-170 cm above the floor (above a desk / sideboard: 35-50 cm above its top); not over a bed headboard", "room_functions": ["living", "attic_study", "bedroom", "dining", "multi_use"]},
              {"relation": "above", "description": "Optionally centred above a desk, sideboard or bench; light decor only (support_surfaces board*, ~12 kg)"}],
             catalog_label_params=["width", "depth", "tiers", "bracket"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_modular(params):
    return _group05_create(347, params)
