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
                                                     frame_material, FINISHES, PANEL_T, BACK_T, TOP_T, FRONT_T, boxes)


def _interior(o, w, d, zi1, fin, rail_mat="brass"):
    """Hat shelf 30 cm below the top and a hanging rail under it (behind the doors)."""
    zs = zi1 - 30
    panel(o, "hat_shelf", (w - 2 * PANEL_T, d - BACK_T - 2, PANEL_T), (0, -BACK_T / 2 + 1, zs - PANEL_T / 2), fin, 1.0)
    rod(o, "hanging_rail", (-w / 2 + PANEL_T, 0, zs - 6), (w / 2 - PANEL_T, 0, zs - 6), .95, .95, rail_mat, 20, .1)
    return zs


def _top_surface(w, d, h):
    return [surface("top", "top", h, (w, d + .8), (0, -.4, h), 10)]


def _tall_door(o, part, x0, x1, z0, z1, yf, fin, style, handle_kind, side):
    """2026-11-14 form QA r1b (two_door only): inset door with a 4 mm reveal and a 3 mm edge radius
    so the seams read, and a full-length bar pull (30-45 cm) centred ~105 cm above the floor
    instead of the 16 cm cabinet pull. Used for the bar handles only; other pulls use front()."""
    g = .4
    fx0, fx1, fz0, fz1 = x0 + g, x1 - g, z0 + g, z1 - g
    w, h = fx1 - fx0, fz1 - fz0; cx, cz = (fx0 + fx1) / 2, (fz0 + fz1) / 2
    panel(o, part, (w, FRONT_T, h), (cx, yf + FRONT_T / 2, cz), fin, 3.0)
    face = yf
    if style == "reeded":
        pitch = 1.6; n = max(3, int((w - 1.6) / pitch))
        start = cx - (n - 1) * pitch / 2
        boxes(o, part + "_reeds", [((1.3, .6, h - 1.6), (start + i * pitch, yf - .3, cz)) for i in range(n)], fin, 2.8, 3)
        face = yf - .6
    L = min(45.0, max(30.0, h * .22))
    hz = min(fz1 - L / 2 - 8, max(fz0 + L / 2 + 8, 105.0))
    hx = fx1 - 4.5 if side > 0 else fx0 + 4.5
    handle(o, part + "_pull", hx, hz, face, handle_kind, False, L, fin)


def _reveal_shadows(o, w, z0, z1, yf):
    """Dark strips just behind every door seam (inside the carcass) so the reveals read as real
    shadow gaps instead of cream-on-cream lines."""
    yb = yf + FRONT_T + .2
    xi = w / 2 - PANEL_T
    hz = z1 - z0
    for k, (x, sx) in enumerate(((-xi + .9, 1.8), (0.0, 2.4), (xi - .9, 1.8))):
        panel(o, "reveal_shadow_v%d" % k, (sx, .3, hz), (x, yb, (z0 + z1) / 2), "ceramic_charcoal", 0)
    for k, z in enumerate((z0 + .9, z1 - .9)):
        panel(o, "reveal_shadow_h%d" % k, (2 * xi, .3, 1.8), (0, yb, z), "ceramic_charcoal", 0)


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
        if p["handle"] in ("bar_brass", "bar_dark"):
            _tall_door(o, "door_%d" % i, a, b, zdoor0, zi1, yf, fin, p["front_style"], p["handle"], 1 if i == 0 else -1)
        else:
            front(o, "door_%d" % i, a, b, zdoor0, zi1, yf, fin, p["front_style"], "door", p["handle"], 1 if i == 0 else -1)
        # 2026-11-14 form QA r1b: inset doors hang on CONCEALED cup hinges (mounting plate on the
        # side panel's inner face + cup on the door back), so nothing shows on the outer edge.
        xs = -w / 2 + PANEL_T if i == 0 else w / 2 - PANEL_T
        sgn = 1 if i == 0 else -1
        for k, zh in enumerate((zi1 - 14, (zdoor0 + zi1) / 2, zdoor0 + 14)):
            panel(o, "door_%d_hinge_%d" % (i, k), (1.0, 5.0, 6.0), (xs + sgn * .5, yf + FRONT_T + 3.0, zh), "stainless", .5)
            panel(o, "door_%d_hinge_cup_%d" % (i, k), (4.0, 1.2, 4.0), (xs + sgn * 2.6, yf + FRONT_T + .6, zh), "stainless", .5)
    _reveal_shadows(o, w, zdoor0, zi1, yf)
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

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_corner(params):
    return _group05_create(349, params)
