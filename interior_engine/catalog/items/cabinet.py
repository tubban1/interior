"""Cabinets (storage casework): sideboard, low TV console, nightstand.

Built as real casework: top board with a small front overhang, sides, bottom, back panel and
partitions, all with 1.2-2.5 mm edge radii; doors / drawers / flaps are inset fronts with a 3 mm
reveal (visible seams) and a pull (brass or dark bar, brass knob, or a solid-wood edge pull).
Optional reeded (fluted) fronts. Stands on turned tapered legs or a recessed plinth.
Back on +Y (wall side), front faces -Y, centred on x=0, floor at z=0. Inputs in cm.
Every top and visible interior shelf is written to metadata.support_surfaces with its height,
usable size, centre and clear height (measured per instance via interior_dynamic_metadata).
"""
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import (carcass, base, bays, front, surface, set_dynamic,
                                                     PANEL_T, BACK_T, TOP_T, FINISHES)


def integer(default, minimum, maximum, description):
    return {"type": "integer", "default": default, "minimum": minimum, "maximum": maximum, "description": description, "unit": "unitless"}


def _top(w, d, h, load):
    return surface("top", "top", h, (w, d + .8), (0, -.4, h), load)


def _door_side(x0, x1):
    return 1 if (x0 + x1) / 2 <= 0.01 else -1


# ---------------------------------------------------------------- sideboard
def _sideboard_plan(p):
    w, d, h, bh = p["width"], p["depth"], p["height"], p["base_height"]
    n = max(2, min(5, round(w / 46)))
    if p["layout"] == "all_doors":
        drawer_bays = []
    elif n == 2:
        drawer_bays = [0]
    elif n % 2:
        drawer_bays = [n // 2]
    else:
        drawer_bays = [n // 2 - 1, n // 2]
    return w, d, h, bh, n, drawer_bays


def sideboard(p):
    o = root("cabinet_sideboard")
    w, d, h, bh, n, drawer_bays = _sideboard_plan(p)
    fin = p["finish"]
    edges, dividers = bays(w, n)
    zi0, zi1, yf = carcass(o, w, d, bh, h, fin, dividers)
    base(o, w, d, bh, p["base"], fin)
    for i, (x0, x1) in enumerate(edges):
        if i in drawer_bays:
            k = 3 if zi1 - zi0 >= 45 else 2
            # graduated drawers: deeper towards the bottom (proportions 0.28 / 0.33 / 0.39)
            props = [.28, .33, .39] if k == 3 else [.45, .55]
            z = zi1
            for j, f in enumerate(props):
                z_lo = z - (zi1 - zi0) * f
                front(o, "drawer_%d_%d" % (i, j), x0, x1, z_lo, z, yf, fin, p["front_style"], "drawer", p["handle"])
                z = z_lo
        else:
            front(o, "door_%d" % i, x0, x1, zi0, zi1, yf, fin, p["front_style"], "door", p["handle"], _door_side(x0, x1))
    set_dynamic(o, support_surfaces=_sideboard_surfaces(p))
    return o


def _sideboard_surfaces(p):
    w, d, h, bh, n, _ = _sideboard_plan(p)
    return [_top(w, d, h, 45)]


# ---------------------------------------------------------------- TV console
def _tv_plan(p):
    w, d, h, bh = p["width"], p["depth"], p["height"], p["base_height"]
    n = 3 if p["layout"] == "flaps_open_center" else max(2, min(4, round(w / 60)))
    edges, dividers = bays(w, n)
    zi0, zi1 = bh + PANEL_T, h - TOP_T
    mid_shelf = None
    if p["layout"] == "flaps_open_center" and zi1 - zi0 >= 30:
        mid_shelf = round(zi0 + (zi1 - zi0) * .5 + PANEL_T / 2, 2)
    return w, d, h, bh, n, edges, dividers, zi0, zi1, mid_shelf


def tv_console(p):
    o = root("cabinet_tv_console")
    w, d, h, bh, n, edges, dividers, zi0, zi1, mid = _tv_plan(p)
    fin = p["finish"]
    shelves = [(edges[1][0], edges[1][1], mid)] if mid else []
    carcass(o, w, d, bh, h, fin, dividers, shelves)
    base(o, w, d, bh, p["base"], fin)
    yf = -d / 2
    for i, (x0, x1) in enumerate(edges):
        if p["layout"] == "flaps_open_center":
            if i == 1:
                continue  # open media niche
            front(o, "flap_%d" % i, x0, x1, zi0, zi1, yf, fin, p["front_style"], "flap", p["handle"])
        else:
            front(o, "drawer_%d" % i, x0, x1, zi0, zi1, yf, fin, p["front_style"], "drawer", p["handle"])
    set_dynamic(o, support_surfaces=_tv_surfaces(p))
    return o


def _tv_surfaces(p):
    w, d, h, bh, n, edges, dividers, zi0, zi1, mid = _tv_plan(p)
    out = [_top(w, d, h, 60)]
    if p["layout"] == "flaps_open_center":
        x0, x1 = edges[1]; cy = -BACK_T / 2; dd = d - BACK_T
        if mid:
            out.append(surface("media_niche_lower", "interior", zi0, (x1 - x0, dd), (0, cy, zi0), 15, mid - PANEL_T - zi0))
            out.append(surface("media_niche_upper", "interior", mid, (x1 - x0, dd - 1), (0, cy + .5, mid), 10, zi1 - mid))
        else:
            out.append(surface("media_niche", "interior", zi0, (x1 - x0, dd), (0, cy, zi0), 15, zi1 - zi0))
    return out


# ---------------------------------------------------------------- nightstand
def _ns_plan(p):
    w, d, h, bh = p["width"], p["depth"], p["height"], p["base_height"]
    k = p["drawers"]
    zi0, zi1 = bh + PANEL_T, h - TOP_T
    if p["lower"] == "open_niche":
        dz = min((zi1 - zi0) * .62, 15.5 * k)
        rail = zi1 - dz  # top face of the rail shelf under the drawers
    else:
        rail = None
    return w, d, h, bh, k, zi0, zi1, rail


def nightstand(p):
    o = root("cabinet_nightstand")
    w, d, h, bh, k, zi0, zi1, rail = _ns_plan(p)
    fin = p["finish"]
    x0, x1 = -w / 2 + PANEL_T, w / 2 - PANEL_T
    shelves = [(x0, x1, rail)] if rail else []
    carcass(o, w, d, bh, h, fin, (), shelves)
    base(o, w, d, bh, p["base"], fin)
    yf = -d / 2
    top_of_fronts = zi1; bottom_of_fronts = rail if rail else zi0
    step = (top_of_fronts - bottom_of_fronts) / k
    for j in range(k):
        z1 = top_of_fronts - j * step
        front(o, "drawer_%d" % j, x0, x1, z1 - step, z1, yf, fin, p["front_style"], "drawer", p["handle"])
    set_dynamic(o, support_surfaces=_ns_surfaces(p))
    return o


def _ns_surfaces(p):
    w, d, h, bh, k, zi0, zi1, rail = _ns_plan(p)
    out = [_top(w, d, h, 15)]
    if rail:
        out.append(surface("open_niche", "interior", zi0, (w - 2 * PANEL_T, d - BACK_T), (0, -BACK_T / 2, zi0), 8, rail - PANEL_T - zi0))
    return out


# ---------------------------------------------------------------- registration
def install(register):
    def common(finish, style, handle, base_kind, base_h, base_rng):
        return {
            "finish": choice(finish, FINISHES, "Carcass and front finish (lacquered pieces stand on oak legs)"),
            "front_style": choice(style, ["flat", "reeded"], "Front panel style: flat slab or vertical reeded (fluted) battens"),
            "handle": choice(handle, ["bar_brass", "bar_dark", "knob_brass", "edge_pull"], "Pull hardware: brass bar, dark-metal bar, brass knob, or solid-wood edge pull"),
            "base": choice(base_kind, ["legs", "plinth"], "Turned tapered legs or recessed plinth"),
            "base_height": number("base_height", base_h, base_rng[0], base_rng[1], "Leg / plinth height (underside of the carcass above the floor)"),
        }

    def meta(w, d, h, clear, surfaces, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2 - .8, 0], "max": [w / 2, d / 2, h], "size": [w, d + .8, h]},
                "mount": "floor", "clearance_cm": clear, "support_surfaces": surfaces, "role": "storage", "description": desc}

    # sideboard
    sp = {"width": number("width", 180, 120, 220, "Overall width (bays of ~46 cm: 2-5)"),
          "depth": number("depth", 45, 38, 52, "Overall depth"),
          "height": number("height", 78, 68, 92, "Height to the top surface"),
          "layout": choice("doors_drawers", ["doors_drawers", "all_doors"], "Centre drawer stack with doors either side, or doors only"),
          **common("oak", "reeded", "bar_brass", "legs", 14, (6, 22))}
    sd = {k: v["default"] for k, v in sp.items()}
    register("cabinet", "sideboard", sideboard, sp,
             meta(180, 45, 78, {"front": 90, "door_swing": 45}, _sideboard_surfaces(sd),
                  "Dining / living sideboard: inset doors and graduated drawers with 3 mm reveals, pulls, legs or plinth. Back on +Y."),
             [{"relation": "wall", "description": "Back (+Y) against a wall, 1-2 cm gap; keep 90 cm free in front for doors and drawers", "room_functions": ["dining", "living", "multi_use"]},
              {"relation": "zone", "description": "Dining zone wall facing or beside the table, at least 90 cm from the table edge; top holds lamp / vase / tray (support_surfaces)", "room_functions": ["dining", "living"]}],
             catalog_label_params=["width", "height", "layout"])
    # TV console
    tp = {"width": number("width", 180, 120, 240, "Overall width"),
          "depth": number("depth", 40, 34, 48, "Overall depth"),
          "height": number("height", 48, 38, 60, "Height to the top surface"),
          "layout": choice("flaps_open_center", ["flaps_open_center", "all_drawers"], "Two drop-flap doors with an open media niche in the centre, or a row of drawers"),
          **common("oak", "flat", "edge_pull", "legs", 12, (4, 20))}
    td = {k: v["default"] for k, v in tp.items()}
    register("cabinet", "tv_console", tv_console, tp,
             meta(180, 40, 48, {"front": 80, "viewing_distance_min": 200}, _tv_surfaces(td),
                  "Low TV / media console: flap doors or drawers, open centre niche with shelf. Back on +Y."),
             [{"relation": "wall", "description": "Back (+Y) against the wall opposite the main sofa; centre on the sofa axis; keep 80 cm in front", "room_functions": ["living", "multi_use", "bedroom"]},
              {"relation": "facing", "description": "Faces the sofa / bed at 200-350 cm viewing distance; not in front of a window", "room_functions": ["living", "multi_use", "bedroom"]}],
             catalog_label_params=["width", "height", "layout"])
    # nightstand
    np_ = {"width": number("width", 48, 38, 62, "Overall width"),
           "depth": number("depth", 40, 32, 46, "Overall depth"),
           "height": number("height", 55, 42, 68, "Height to the top; match the mattress top within +/- 5 cm"),
           "drawers": integer(1, 1, 3, "Number of drawers"),
           "lower": choice("open_niche", ["open_niche", "drawers"], "Open niche under the drawers, or drawers over the full front"),
           **common("oak", "flat", "knob_brass", "legs", 14, (4, 22))}
    nd = {k: v["default"] for k, v in np_.items()}
    register("cabinet", "nightstand", nightstand, np_,
             meta(48, 40, 55, {"front": 50, "to_bed": 0}, _ns_surfaces(nd),
                  "Bedside table with drawer(s) and optional open niche. Back on +Y."),
             [{"relation": "beside", "description": "Beside the bed head, back (+Y) to the headboard wall, 0-5 cm from the bed side; top within +/-5 cm of the mattress top; mirrored pair on double beds", "room_functions": ["bedroom", "multi_use", "attic_study"]},
              {"relation": "floor", "description": "Legs / plinth on the floor; top carries a table lamp (support_surfaces 'top')"}],
             catalog_label_params=["width", "height", "drawers", "lower"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_display(params):
    return _group05_create(344, params)
