"""Serving / decor trays: round and rect. One turned-or-swept section with REAL wall thickness
(rounded bottom edge, slightly flared wall, rounded lip, filleted inner floor) run around a
circle or a rounded rectangle (same code path, _tabletop.contour_lathe). Rect trays can have two
brass bar handles on the short ends. Centred on x=y=0, standing on z=0 (mount: surface).
metadata.support_surfaces "tray_floor" = the inner floor (tea set, candles, bottles stand on it).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._tabletop import contour, contour_lathe, flat_planar

MATS = ["oak", "walnut", "brass", "travertine", "lacquer_sage", "lacquer_cream", "ceramic"]
# wall thickness / floor thickness (cm) per material class
THICK = {"brass": (.15, .15), "ceramic": (.5, .6), "travertine": (.9, 1.0)}


def _section(H, wall, floor_t, flare):
    """(d, z, scale) relative to the outline (outer bottom edge); bottom centre -> out -> up ->
    lip -> inside down -> inner floor."""
    rb = min(.35, floor_t * .6)
    sec = []
    for k in range(0, 4):                       # rounded bottom edge
        a = math.pi / 2 * k / 3
        sec.append((-rb + rb * math.sin(a), rb - rb * math.cos(a)))
    sec.append((flare * .5, H * .5))
    sec.append((flare, H - wall / 2))
    for k in range(1, 6):                       # rounded lip
        a = math.pi * k / 6
        sec.append((flare - wall / 2 + wall / 2 * math.cos(a), H - wall / 2 + wall / 2 * math.sin(a)))
    sec.append((flare * .5 - wall, H * .5))
    fr = min(.8, (H - floor_t) * .35)           # inner fillet
    for k in range(0, 4):
        a = math.pi / 2 * k / 3
        sec.append((-wall - fr + fr * math.cos(a), floor_t + fr - fr * math.sin(a)))
    sec.append((-wall - fr - .5, floor_t))
    return sec


def _tray(p, name, W, D, rc, handles=False):
    o = root(name)
    mat = p["material"]
    wall, floor_t = THICK.get(mat, (.6, .8))
    H = p["rim_height"]; flare = min(1.2, H * .25)
    out, total = contour(W, D, rc, 1.0)
    V, F, FM = [], [], []
    contour_lathe(V, F, FM, 0, out, _section(H, wall, floor_t, flare), ngon=True)
    flat_planar(mesh_object(o, "tray", V, F, [mat], FM))
    if handles:
        V, F, FM = [], [], []
        for sgn in (-1, 1):
            x0 = sgn * (W / 2 + flare)
            hw = min(D * .3, 7.0)
            pts = [Vector((x0 - sgn * .3, -hw, H * .55)), Vector((x0 + sgn * 1.2, -hw, H * .7)), Vector((x0 + sgn * 2.2, -hw * .8, H * .95)),
                   Vector((x0 + sgn * 2.4, 0, H * 1.0)), Vector((x0 + sgn * 2.2, hw * .8, H * .95)), Vector((x0 + sgn * 1.2, hw, H * .7)),
                   Vector((x0 - sgn * .3, hw, H * .55))]
            add_sweep(V, F, FM, 0, pts, [.3] * len(pts), 10)
        mesh_object(o, "handles", V, F, ["brass"], FM)
    inner = (W - 2 * wall - 2, D - 2 * wall - 2)
    set_dynamic(o, support_surfaces=[{"name": "tray_floor", "max_load_kg": 5, "surface_height_cm": floor_t, "kind": "interior",
                                      "size_cm": [round(inner[0], 1), round(inner[1], 1)], "center_cm": [0, 0, floor_t]}],
                decor=decor_meta(o, "tray", "round" if rc >= min(W, D) / 2 else "rect", "surface", 1))
    return o


def round_tray(p):
    d = p["diameter"]
    return _tray(p, "tray_round", d, d, d / 2)


def rect_tray(p):
    return _tray(p, "tray_rect", p["width"], p["depth"], p["corner_radius"], p["handles"] == "brass")


def install(register):
    rules = [{"relation": "on_top", "description": "On a coffee table, ottoman, sideboard, bed bench or the centre of a dining table / runner; holds a tea set, candles, a carafe or small vase - the tray and what stands on it count as ONE decor group",
              "room_functions": ["living", "dining", "bedroom", "multi_use"]},
             {"relation": "center", "description": "Centred on the host top or on its long axis; keep >= 5 cm from the host edge and >= 10 cm from place settings"}]

    def meta(w, d, h, desc, shape):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, h], "size": [w, d, h]}, "mount": "surface",
                "clearance_cm": {"top": 25}, "role": "decor", "description": desc,
                "support_surfaces": [{"name": "tray_floor", "max_load_kg": 5, "surface_height_cm": .8, "kind": "interior", "size_cm": [w - 3, d - 3], "center_cm": [0, 0, .8]}],
                "decor": {"category": "tray", "footprint_cm": [w, d], "footprint_area_cm2": round(math.pi * w * w / 4, 1) if shape == "round" else w * d,
                          "footprint_shape": shape, "groups": 1, "host_surface": "surface", "canopy_cm": [w, d]}}
    mat = choice("oak", MATS, "Material: oak, walnut, brushed brass, travertine, sage / cream lacquer, ceramic")
    register("tray", "round", round_tray, {
        "diameter": number("diameter", 38, 20, 60, "Outer diameter at the base"),
        "rim_height": number("rim_height", 3.5, 1.5, 7, "Rim height"),
        "material": mat},
        meta(40, 40, 3.5, "Round tray with a real wall thickness, flared wall, rounded lip and filleted inner floor.", "round"),
        rules, catalog_label_params=["diameter", "rim_height", "material"])
    register("tray", "rect", rect_tray, {
        "width": number("width", 45, 25, 70, "Outer width X at the base"),
        "depth": number("depth", 30, 15, 45, "Outer depth Y at the base"),
        "rim_height": number("rim_height", 4, 1.5, 8, "Rim height"),
        "corner_radius": number("corner_radius", 4, 1, 10, "Plan corner radius"),
        "material": choice("walnut", MATS, "Material: oak, walnut, brushed brass, travertine, sage / cream lacquer, ceramic"),
        "handles": choice("brass", ["brass", "none"], "Brass bar handles on the short ends")},
        meta(52, 30, 4, "Rounded-rectangle tray with real wall thickness and brass bar handles on the short ends.", "rect"),
        rules, catalog_label_params=["width", "depth", "material"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_handled(params):
    return _group05_create(363, params)
