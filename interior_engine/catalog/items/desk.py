"""Desks: `simple` (top + aprons on tapered legs or a dark-metal trestle) and `with_drawers`
(top over a drawer pedestal on one side, two legs on the other). Back on +Y (wall side), front
(the user's side) faces -Y, centred on x=0, floor at z=0. Inputs in cm.

Built from the casework helpers: boards with 1.5-3 mm edge radii, inset drawer fronts with 3 mm
reveals and real pulls. No random numbers: output is deterministic.
"""
from interior_engine.catalog.modeling import root, attach, tapered_leg
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import (panel, carcass, front, surface, set_dynamic, frame_material,
                                                     FINISHES, PANEL_T, TOP_T)

TOP_TH = 2.8


def integer(default, minimum, maximum, description):
    return {"type": "integer", "default": default, "minimum": minimum, "maximum": maximum, "description": description, "unit": "unitless"}


def _top_surface(w, d, h):
    return [surface("top", "top", h, (w, d), (0, 0, h), 40)]


def _aprons(o, x0, x1, d, h, wood, sides=True):
    zc = h - TOP_TH - 4.5
    panel(o, "apron_back", (x1 - x0, 2.0, 8.0), ((x0 + x1) / 2, d / 2 - 4.5, zc), wood, 1.5)
    panel(o, "apron_front", (x1 - x0, 2.0, 5.0), ((x0 + x1) / 2, -d / 2 + 5.0, h - TOP_TH - 3.0), wood, 1.5)
    if sides:
        for s, side in ((-1, "left"), (1, "right")):
            panel(o, "apron_" + side, (2.0, d - 11, 8.0), (s * ((x1 - x0) / 2 - 0.5) + (x0 + x1) / 2, 0, zc), wood, 1.5)


def simple(p):
    o = root("desk_simple")
    w, d, h, fin = p["width"], p["depth"], p["height"], p["finish"]
    wood = frame_material(fin)
    panel(o, "top", (w, d, TOP_TH), (0, 0, h - TOP_TH / 2), fin, 3.0)
    if p["base"] == "tapered_legs":
        lx, ly = w / 2 - 5, d / 2 - 5
        for i, x in enumerate((-lx, lx)):
            for j, y in enumerate((-ly, ly)):
                tapered_leg(o, "leg_%d_%d" % (i, j), 4.6, 2.8, h - TOP_TH, (x, y, (h - TOP_TH) / 2), wood, 16)
        _aprons(o, -lx + 1.8, lx - 1.8, d, h, wood)
    else:  # trestle_metal: two closed dark-steel frames joined by a rear stretcher
        mat = "metal_dark"; fx = w / 2 - 7; fy = d / 2 - 4; zt = h - TOP_TH - 1.0
        for s, side in ((-1, "left"), (1, "right")):
            x = s * fx
            for j, y in ((0, -fy), (1, fy)):
                rod(o, "post_%s_%d" % (side, j), (x, y, 0.9), (x, y, zt), 1.25, 1.25, mat, 16, .2)
            rod(o, "foot_" + side, (x, -fy - 1.2, 1.0), (x, fy + 1.2, 1.0), 1.25, 1.25, mat, 16, .4)
            rod(o, "top_bar_" + side, (x, -fy - 1.2, zt), (x, fy + 1.2, zt), 1.25, 1.25, mat, 16, .4)
        rod(o, "rear_stretcher", (-fx, fy, zt - 14), (fx, fy, zt - 14), 1.0, 1.0, mat, 16, .2)
    set_dynamic(o, support_surfaces=_top_surface(w, d, h), knee_clearance_cm=round(h - TOP_TH - (9.0 if p["base"] == "tapered_legs" else 1.5), 2))
    return o


def _pedestal_plan(p):
    w, d, h = p["width"], p["depth"], p["height"]
    pw = min(45.0, max(36.0, w * .32))
    side = -1 if p["drawer_side"] == "left" else 1
    px = side * (w / 2 - 2 - pw / 2)
    return w, d, h, pw, side, px


def with_drawers(p):
    o = root("desk_with_drawers")
    w, d, h, pw, side, px = _pedestal_plan(p)
    fin = p["finish"]; wood = frame_material(fin)
    panel(o, "top", (w, d, TOP_TH), (0, 0, h - TOP_TH / 2), fin, 3.0)
    # pedestal carcass in its own sub-root so the casework helpers (centred on x=0) can be reused
    ped = root("ped"); attach(ped, o, "pedestal"); ped.location = (px / 100, 0, 0)
    pd = d - 6; plinth = 7.0; ph = h - TOP_TH
    zi0, zi1, yf = carcass(ped, pw, pd, plinth, ph, fin)
    panel(ped, "plinth", (pw - 4, pd - 5, plinth), (0, 1.0, plinth / 2), wood, 1.5)
    k = p["drawers"]
    # graduated drawers, the bottom one deepest (file drawer when k == 3+)
    weights = [1.0] * (k - 1) + [1.5] if k > 1 else [1.0]
    tot = sum(weights); z = zi1
    for j, wt in enumerate(weights):
        z_lo = z - (zi1 - zi0) * wt / tot
        front(ped, "drawer_%d" % j, -pw / 2 + PANEL_T, pw / 2 - PANEL_T, z_lo, z, yf, fin, "flat", "drawer", p["handle"])
        z = z_lo
    # free end: two tapered legs + aprons between legs and pedestal
    lx = -side * (w / 2 - 5)
    for j, y in enumerate((-d / 2 + 5, d / 2 - 5)):
        tapered_leg(o, "leg_%d" % j, 4.6, 2.8, h - TOP_TH, (lx, y, (h - TOP_TH) / 2), wood, 16)
    a0, a1 = min(lx, px - side * pw / 2), max(lx, px - side * pw / 2)
    zc = h - TOP_TH - 4.5
    panel(o, "apron_back", (a1 - a0, 2.0, 8.0), ((a0 + a1) / 2, d / 2 - 4.5, zc), wood, 1.5)
    panel(o, "apron_front", (a1 - a0, 2.0, 5.0), ((a0 + a1) / 2, -d / 2 + 5.0, h - TOP_TH - 3.0), wood, 1.5)
    panel(o, "apron_end", (2.0, d - 11, 8.0), (lx + side * 0.2, 0, zc), wood, 1.5)
    set_dynamic(o, support_surfaces=_top_surface(w, d, h), knee_clearance_cm=round(h - TOP_TH - 9.0, 2),
                knee_width_cm=round(w - pw - 9, 2))
    return o


def install(register):
    def meta(w, d, h, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]},
                "mount": "floor", "clearance_cm": {"front": 90, "chair_pullback": 75, "side": 10},
                "support_surfaces": _top_surface(w, d, h), "role": "work_surface", "description": desc}
    rules = [
        {"relation": "wall", "description": "Back (+Y) against a wall or under a window, perpendicular to the window when possible so light falls from the side; keep 90 cm free in front for the chair", "room_functions": ["bedroom", "attic_study", "multi_use", "living"]},
        {"relation": "pair", "description": "Pairs with one chair (chair/upholstered or dining_wood) tucked under the front edge; top carries a table lamp, books, tray (support_surfaces 'top')"}]
    common = {"depth": number("depth", 60, 45, 80, "Overall depth"),
              "height": number("height", 75, 70, 78, "Height to the top surface"),
              "finish": choice("oak", FINISHES, "Top and carcass finish (lacquered pieces get oak legs)")}
    sp = {"width": number("width", 120, 80, 180, "Overall width"), **common,
          "base": choice("tapered_legs", ["tapered_legs", "trestle_metal"], "Turned tapered legs with aprons, or two dark-steel trestle frames")}
    register("desk", "simple", simple, sp, meta(120, 60, 75, "Writing desk: rounded-edge top on tapered legs with aprons or on steel trestles. Back on +Y."),
             rules, catalog_label_params=["width", "depth", "base", "finish"])
    dp = {"width": number("width", 140, 100, 180, "Overall width"), **common,
          "drawers": integer(3, 1, 4, "Number of drawers in the pedestal (bottom one deeper)"),
          "drawer_side": choice("right", ["left", "right"], "Pedestal side seen from the user (front)"),
          "handle": choice("bar_brass", ["bar_brass", "bar_dark", "knob_brass", "edge_pull"], "Drawer pull hardware")}
    register("desk", "with_drawers", with_drawers, dp, meta(140, 60, 75, "Desk with a drawer pedestal on one side (inset fronts, pulls, plinth) and two legs on the other. Back on +Y."),
             rules, catalog_label_params=["width", "drawers", "drawer_side", "finish"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_L_corner(params):
    return _group05_create(336, params)
