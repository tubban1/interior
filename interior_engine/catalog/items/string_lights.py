"""String lights: wall_drape - a festoon of warm bulbs hung on a wall in 1-5 catenary swags.

Origin = centre of the hook line on the wall face: the wall is the plane y=0, the item sits in
front of it (-Y side), hooks at z=0 and the cable sags below them (geometry hangs to -Z).
Parts: ``hooks`` (small brass cup hooks), ``cable`` (dark flex along true catenaries, plus a
short lead hanging from the right end), ``sockets`` and ``bulbs`` (Interior/bulb_string, 2200 K,
emission 0 = off; evening / night presets raise its strength). Bulbs are spaced evenly along the
cable length; every bulb is listed in metadata.light_sources. Deterministic (no random numbers).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._festive import lathe_into, sphere_profile

Y_CABLE = -2.8
BULBS = {  # (bulb profile builder, socket length, drop below cable) - cm
    "globe": "G40 globe 4 cm",
    "teardrop": "teardrop 3.2 x 5 cm",
    "fairy": "fairy 1 cm (no socket)"}


def _bulb_profile(style):
    if style == "globe":
        p = sphere_profile(2.0, 12, 0)
        return [(.45, 0)] + p[1:], 4.0
    if style == "teardrop":
        ctrl = [(.45, 0), (.9, .6), (1.45, 1.6), (1.6, 2.6), (1.45, 3.6), (1.0, 4.4), (.5, 4.85), (0, 5.0)]
        return ctrl, 5.0
    return sphere_profile(.5, 8, 0), 1.0


def wall_drape(p):
    o = root("string_lights_wall_drape")
    L, sag, n, swags = p["length"], p["sag"], int(p["bulbs"]), int(p["swags"])
    style = p["bulb_style"]
    hooks = [-L / 2 + L * i / swags for i in range(swags + 1)]
    # catenary per swag: z = -sag * (cosh(a) - cosh(a(2t-1))) / (cosh(a) - 1)
    a = 1.4; pts = []
    for s in range(swags):
        x0, x1 = hooks[s], hooks[s + 1]
        m = 24
        for k in range(m + (1 if s == swags - 1 else 0)):
            t = k / m
            z = -sag * (math.cosh(a) - math.cosh(a * (2 * t - 1))) / (math.cosh(a) - 1)
            pts.append(Vector((x0 + (x1 - x0) * t, Y_CABLE, z - .3)))
    lead = [pts[-1] + Vector((.8 * math.sin(math.pi * k / 8), 0, -p["lead"] * k / 8)) for k in range(1, 9)]
    V, F, FM = [], [], []
    add_sweep(V, F, FM, 0, pts + lead, [.22] * (len(pts) + len(lead)), 6)
    mesh_object(o, "cable", V, F, ["cable_dark"], FM)
    # hooks: screw cup hooks into the wall
    V, F, FM = [], [], []
    for x in hooks:
        hk = [Vector((x, 0, 0)), Vector((x, -1.4, 0)), Vector((x, -2.8, -.35)), Vector((x, -3.4, .1)), Vector((x, -3.4, .8))]
        add_sweep(V, F, FM, 0, hk, [.14] * len(hk), 6)
        add_sweep(V, F, FM, 0, [Vector((x, 0, 0)), Vector((x, -.25, 0))], [.45, .45], 12)
    mesh_object(o, "hooks", V, F, ["brass"], FM)
    # bulbs evenly by arc length (skip the very ends so none sits on a hook)
    seg = [(b - a_).length for a_, b in zip(pts, pts[1:])]
    total = sum(seg)
    prof, bh = _bulb_profile(style)
    sock_l = 0 if style == "fairy" else 2.2
    V, F, FM = [], [], []; SV, SF, SM = [], [], []
    lights = []
    for i in range(n):
        target = total * (i + .5) / n
        acc = 0.0
        for j, sl in enumerate(seg):
            if acc + sl >= target:
                q = pts[j].lerp(pts[j + 1], (target - acc) / sl); break
            acc += sl
        top = q - Vector((0, 0, .15))
        if sock_l:
            sp = [(0, -sock_l), (.6, -sock_l), (.62, -.4), (.35, 0), (0, 0)]
            lathe_into(SV, SF, SM, 0, sp, top, 16)
        base = top - Vector((0, 0, sock_l + bh)) if sock_l else top - Vector((0, 0, bh))
        lathe_into(V, F, FM, 0, prof, base, 20)
        c = base + Vector((0, 0, bh * .5))
        lights.append({"name": "bulb_%02d" % i, "object": "bulbs", "kind": "point",
                       "position_cm": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                       "color_temperature_k": p["color_temperature"], "power_w": .5 if style != "fairy" else .06,
                       "luminous_flux_lm": 40 if style != "fairy" else 5, "glow_objects": ["bulbs"]})
    mesh_object(o, "bulbs", V, F, ["bulb_string"], FM)
    if SV:
        mesh_object(o, "sockets", SV, SF, ["cable_dark"], SM)
    dm = decor_meta(o, "wall_lights", "rect", "wall", 1)
    set_dynamic(o, light_sources=lights, decor=dm)
    return o


def install(register):
    register("string_lights", "wall_drape", wall_drape, {
        "length": number("length", 200, 80, 400, "Span between the outer hooks along the wall"),
        "sag": number("sag", 22, 4, 60, "Sag of each swag below its hooks"),
        "swags": {"type": "integer", "default": 3, "minimum": 1, "maximum": 6, "unit": "unitless", "description": "Number of swags (hooks = swags + 1)"},
        "bulbs": {"type": "integer", "default": 15, "minimum": 4, "maximum": 40, "unit": "unitless", "description": "Number of bulbs, evenly spaced along the cable"},
        "bulb_style": choice("globe", list(BULBS), "G40 globe (4 cm), teardrop (3.2 x 5 cm) or fairy (1 cm, no socket)"),
        "lead": number("lead", 25, 0, 80, "Loose power lead hanging from the right-hand end"),
        "color_temperature": {"type": "number", "default": 2200, "minimum": 1800, "maximum": 3000, "unit": "kelvin",
                              "description": "Bulb colour temperature written to metadata.light_sources"}},
        {"bbox_cm": {"min": [-100, -5, -60], "max": [100, 0, 1], "size": [200, 5, 61]}, "mount": "wall",
         "clearance_cm": {"front": 10, "above_floor_min": 120, "to_lamp": 30}, "support_surfaces": [], "role": "decor",
         "description": "Festoon string lights hung on a wall in catenary swags from brass cup hooks; warm 2200 K bulbs. Origin = hook line centre on the wall face (y=0), hangs to -Z, room on -Y.",
         "light_sources": [{"name": "bulb_00", "object": "bulbs", "kind": "point", "position_cm": [-93, -2.8, -12],
                            "color_temperature_k": 2200, "power_w": .5, "luminous_flux_lm": 40, "glow_objects": ["bulbs"]}],
         "decor": {"category": "wall_lights", "footprint_cm": [200, 5], "footprint_area_cm2": 1000, "footprint_shape": "rect",
                   "groups": 1, "host_surface": "wall", "canopy_cm": [200, 5]}},
        [{"relation": "wall", "description": "Hooks on a free wall above the sofa, bed headboard, sideboard or dining bench: hook line 150-220 cm above the floor, lowest bulb >= 25 cm above the furniture top / head height of seated people and >= 30 cm from lamps, curtains and shelves; centred on the furniture below it",
          "room_functions": ["living", "bedroom", "dining", "multi_use"]},
         {"relation": "wall", "description": "Counts as one wall decor group; do not combine with large art on the same wall section"}],
        catalog_label_params=["length", "sag", "bulbs"])
