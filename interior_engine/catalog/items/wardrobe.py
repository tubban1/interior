"""Wardrobes: `two_door` (inset hinged doors, optional bottom drawer) and `sliding` (two by-passing
sliding doors on top / bottom tracks). Back on +Y (wall side), front faces -Y, centred on x=0, floor
at z=0. Inputs in cm.

Real casework from the shared helpers: top, sides, bottom, back panel, a hat shelf and a brass
hanging rail inside, fronts with 3 mm reveals, pulls, plinth or legs. No random numbers.
"""
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._casework import (panel, carcass, base, front, handle, surface, set_dynamic,
                                                     frame_material, FINISHES, PANEL_T, BACK_T, TOP_T, FRONT_T)


def _interior(o, w, d, zi1, fin, rail_mat="brass"):
    """Hat shelf 30 cm below the top and a hanging rail under it (behind the doors)."""
    zs = zi1 - 30
    panel(o, "hat_shelf", (w - 2 * PANEL_T, d - BACK_T - 2, PANEL_T), (0, -BACK_T / 2 + 1, zs - PANEL_T / 2), fin, 1.0)
    rod(o, "hanging_rail", (-w / 2 + PANEL_T, 0, zs - 6), (w / 2 - PANEL_T, 0, zs - 6), .95, .95, rail_mat, 20, .1)
    return zs


def _top_surface(w, d, h):
    return [surface("top", "top", h, (w, d + .8), (0, -.4, h), 10)]


def two_door(p):
    o = root("wardrobe_two_door")
    w, d, h, bh, fin = p["width"], p["depth"], p["height"], p["base_height"], p["finish"]
    shelves = []
    zi0_guess = bh + PANEL_T
    drawer = p["lower"] == "drawer"
    zd = zi0_guess + 24 if drawer else None
    if drawer:
        shelves = [(-w / 2 + PANEL_T, w / 2 - PANEL_T, zd + PANEL_T)]
    zi0, zi1, yf = carcass(o, w, d, bh, h, fin, (), shelves)
    base(o, w, d, bh, p["base"], fin)
    _interior(o, w, d, zi1, fin)
    zdoor0 = zd + PANEL_T if drawer else zi0
    for i, (x0, x1) in enumerate(((-w / 2 + PANEL_T, 0), (0, w / 2 - PANEL_T))):
        # meeting stiles: each door stops 1.5 mm short of the centre line
        a, b = (x0, x1 + .15) if i == 0 else (x0 - .15, x1)
        front(o, "door_%d" % i, a, b, zdoor0, zi1, yf, fin, p["front_style"], "door", p["handle"], 1 if i == 0 else -1)
        # 2026-11-11 P2: inset doors hang on knuckle hinges that sit in the reveal at the outer edge
        hm = "metal_dark" if p["handle"] == "bar_dark" else "brass"
        xh = x0 + .15 if i == 0 else x1 - .15
        for k, zh in enumerate((zi1 - 14, (zdoor0 + zi1) / 2, zdoor0 + 14)):
            rod(o, "door_%d_hinge_%d" % (i, k), (xh, yf - .25, zh - 3.5), (xh, yf - .25, zh + 3.5), .32, .32, hm, 16, .12)
    if drawer:
        front(o, "drawer", -w / 2 + PANEL_T, w / 2 - PANEL_T, zi0, zd, yf, fin, p["front_style"], "drawer", p["handle"])
    set_dynamic(o, support_surfaces=_top_surface(w, d, h), hanging_length_cm=round(zi1 - 36 - zdoor0, 1))
    return o


def sliding(p):
    o = root("wardrobe_sliding")
    w, d, h, bh, fin = p["width"], p["depth"], p["height"], p["base_height"], p["finish"]
    zi0, zi1, yf = carcass(o, w, d, bh, h, fin, (0.0,))
    base(o, w, d, bh, "plinth", fin)
    _interior(o, w, d, zi1, fin)
    wood = frame_material(fin)
    # track fascia (top) and floor track, both proud of the carcass by the two door planes
    proud = 2 * FRONT_T + 1.2
    panel(o, "top_track", (w, proud, 6.0), (0, yf - proud / 2, zi1 - 3.0), wood, 2.0)
    panel(o, "bottom_track", (w, proud, 2.0), (0, yf - proud / 2, zi0 + 1.0), wood, 1.5)
    rod(o, "track_groove_0", (-w / 2 + 1, yf - .9, zi0 + 2.05), (w / 2 - 1, yf - .9, zi0 + 2.05), .25, .25, "metal_dark", 8, .05)
    rod(o, "track_groove_1", (-w / 2 + 1, yf - FRONT_T - 1.5, zi0 + 2.05), (w / 2 - 1, yf - FRONT_T - 1.5, zi0 + 2.05), .25, .25, "metal_dark", 8, .05)
    # 2026-11-11 P2: aluminium top-track channel under the fascia
    panel(o, "top_track_channel", (w - 2.0, proud - .8, .3), (0, yf - proud / 2, zi1 - 6.15), "stainless", .5)
    overlap = 4.0
    dz0, dz1 = zi0 + 2.3, zi1 - 6.3
    dh = dz1 - dz0
    for i in (0, 1):
        # door 0 (left) runs on the rear track, door 1 (right) on the front track; they overlap at the centre
        x0, x1 = (-w / 2 + .3, overlap / 2) if i == 0 else (-overlap / 2, w / 2 - .3)
        yb = yf - .4 - i * (FRONT_T + .4)
        cx = (x0 + x1) / 2
        panel(o, "door_%d" % i, (x1 - x0, FRONT_T, dh), (cx, yb - FRONT_T / 2, dz0 + dh / 2), fin, 1.6)
        if p["door_style"] == "framed":
            # applied 6 cm stile-and-rail frame with a recessed-looking centre panel
            fw = 6.0; t = .6; yf2 = yb - FRONT_T - t / 2
            panel(o, "door_%d_rail_top" % i, (x1 - x0, t, fw), (cx, yf2, dz1 - fw / 2), fin, 1.2)
            panel(o, "door_%d_rail_bottom" % i, (x1 - x0, t, fw), (cx, yf2, dz0 + fw / 2), fin, 1.2)
            panel(o, "door_%d_rail_mid" % i, (x1 - x0 - 2 * fw, t, fw * .7), (cx, yf2, dz0 + dh * .38), fin, 1.2)
            for s in (-1, 1):
                panel(o, "door_%d_stile_%d" % (i, (s + 1) // 2), (fw, t, dh - 2 * fw), (cx + s * ((x1 - x0) / 2 - fw / 2), yf2, dz0 + dh / 2), fin, 1.2)
            face = yb - FRONT_T - t
        else:
            face = yb - FRONT_T
        # bottom guide shoes at each door corner, running in the floor-track groove
        for k, gx in enumerate((x0 + 6, x1 - 6)):
            panel(o, "door_%d_guide_%d" % (i, k), (4.0, 1.0, 1.0), (gx, yb - FRONT_T / 2, dz0 - .4), "metal_dark", .6)
        hx = x0 + 5 if i == 0 else x1 - 5
        handle(o, "door_%d_pull" % i, hx, dz0 + dh * .52, face, p["handle"], False, 30.0, fin)
    set_dynamic(o, support_surfaces=_top_surface(w, d, h), hanging_length_cm=round(zi1 - 36 - zi0, 1))
    return o


def install(register):
    def meta(w, d, h, front_clear, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2 - 5, 0], "max": [w / 2, d / 2, h], "size": [w, d + 5, h]},
                "mount": "floor", "clearance_cm": {"front": front_clear, "top_to_ceiling_min": 5},
                "support_surfaces": _top_surface(w, d, h), "role": "storage", "description": desc}
    common = {"depth": number("depth", 60, 52, 66, "Carcass depth (55-60 cm fits coat hangers)"),
              "height": number("height", 210, 180, 240, "Overall height; keep >= 5 cm below the ceiling"),
              "finish": choice("lacquer_cream", FINISHES, "Carcass and door finish (lacquered pieces get oak plinth / legs)"),
              "base_height": number("base_height", 8, 4, 18, "Plinth / leg height")}
    rules_hinged = [
        {"relation": "wall", "description": "Back (+Y) against a solid wall, not across a window or radiator; keep door swing (half the width) + 60 cm free in front", "room_functions": ["bedroom", "multi_use", "attic_study"]},
        {"relation": "zone", "description": "Bedroom storage zone: beside the door or on the wall opposite / beside the bed, never blocking the bed's side access (>= 60 cm)", "room_functions": ["bedroom", "multi_use"]}]
    tp = {"width": number("width", 100, 80, 130, "Overall width (two doors)"), **common,
          "front_style": choice("flat", ["flat", "reeded"], "Door style: flat slab or vertical reeds"),
          "handle": choice("bar_brass", ["bar_brass", "bar_dark", "knob_brass", "edge_pull"], "Pull hardware"),
          "base": choice("plinth", ["plinth", "legs"], "Recessed plinth or turned legs"),
          "lower": choice("none", ["none", "drawer"], "Full-height doors, or doors over one wide bottom drawer")}
    register("wardrobe", "two_door", two_door, tp,
             meta(100, 60, 210, 110, "Two-door hinged wardrobe: inset doors with reveals, hat shelf and hanging rail, optional bottom drawer, plinth or legs. Back on +Y."),
             rules_hinged, catalog_label_params=["width", "height", "lower", "finish"])
    sp = {"width": number("width", 180, 140, 240, "Overall width (two by-passing doors)"), **common,
          "door_style": choice("framed", ["framed", "flat"], "Applied stile-and-rail frame or flat slab doors"),
          "handle": choice("bar_dark", ["bar_dark", "bar_brass"], "Vertical bar pull")}
    sp["finish"] = choice("oak", FINISHES, "Carcass and door finish (lacquered pieces get an oak plinth)")
    register("wardrobe", "sliding", sliding, sp,
             meta(180, 60, 210, 60, "Sliding-door wardrobe: two by-passing doors on top / floor tracks (no swing clearance), centre divider, hat shelves and rails. Back on +Y."),
             [{"relation": "wall", "description": "Back (+Y) against a solid wall; only 60 cm free in front needed (no door swing) - preferred in narrow bedrooms and beside the bed", "room_functions": ["bedroom", "multi_use", "attic_study"]},
              rules_hinged[1]], catalog_label_params=["width", "height", "door_style", "finish"])
