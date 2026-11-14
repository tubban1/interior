"""String lights: wall_drape - a festoon of warm bulbs hung on a wall in 1-5 catenary swags.

Origin = centre of the hook line on the wall face: the wall is the plane y=0, the item sits in
front of it (-Y side), hooks at z=0 and the cable sags below them (geometry hangs to -Z).
Parts: ``hooks`` (brass cup hooks), ``cable`` (6 mm dark flex along true catenaries riding over
each hook cup, end cap on the left, a lead with a moulded plug on the right), ``plug_pins``,
``sockets``, ``filaments`` (visible inside the glass) and ``bulbs`` (Interior/bulb_string, 2200 K,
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


def _cat(t, a, sag):
    return -sag * (math.cosh(a) - math.cosh(a * (2 * t - 1))) / (math.cosh(a) - 1)


def wall_drape(p):
    o = root("string_lights_wall_drape")
    L, sag, n, swags = p["length"], p["sag"], int(p["bulbs"]), int(p["swags"])
    style = p["bulb_style"]
    hooks = [-L / 2 + L * i / swags for i in range(swags + 1)]
    span = L / swags
    # catenary per swag: z = -sag * (cosh(a) - cosh(a(2t-1))) / (cosh(a) - 1)
    # 2026-11-14 form-QA r2: the cable no longer meets each hook in a sharp V (folded tube rings ->
    # opposed normals): within R0 of a hook it rides over the hook cup on a parabola tangent to both
    # catenaries, its underside resting in the cup. Thicker 6 mm flex (was 4.4 mm, read as hairline).
    a = 1.4; R0 = min(.6, span * .05); CR = .3
    t0 = R0 / span
    slope = (_cat(t0 + 1e-4, a, sag) - _cat(t0, a, sag)) / (1e-4 * span)       # dz/dx just past a hook (<0)
    s = abs(slope)
    zoff = .1 - (_cat(t0, a, sag) + s * R0 / 2)                                # parabola apex at z = +0.1
    apex = .1

    def over_hook(xh, x0, x1, k=7):
        c = s / (2 * R0)
        return [Vector((x0 + (x1 - x0) * j / k, Y_CABLE, apex - c * (x0 + (x1 - x0) * j / k - xh) ** 2)) for j in range(k + 1)]

    m = 28
    pts = []
    # left end: cable rides over the first hook and ends in a moulded end cap just beyond it
    pts += over_hook(hooks[0], hooks[0] - .8 * R0, hooks[0] + R0, 6)
    for sw in range(swags):
        x0 = hooks[sw]
        for k in range(1, m):
            u = k / m
            t = t0 + (1 - 2 * t0) * (1 - math.cos(math.pi * u)) / 2          # denser near the hooks
            pts.append(Vector((x0 + span * t, Y_CABLE, _cat(t, a, sag) + zoff)))
        xh = hooks[sw + 1]
        if sw < swags - 1:
            pts += over_hook(xh, xh - R0, xh + R0, 8)
        else:
            pts += over_hook(xh, xh - R0, xh + .8 * R0, 6)
    end_l, end_r = pts[0], pts[-1]
    # power lead: drops off the right hook with a soft bend and ends in a moulded plug
    lead = []
    if p["lead"] > .5:
        ld = p["lead"]
        for k in range(1, 11):
            u = k / 10
            lead.append(end_r + Vector((.9 * math.sin(math.pi / 2 * min(1, u * 3)) + .25 * u, 0, -ld * u ** 1.15)))
    V, F, FM = [], [], []
    add_sweep(V, F, FM, 0, pts + lead, [CR] * (len(pts) + len(lead)), 8)
    # end cap on the left end (moulded strain relief)
    cap = [end_l + Vector((-.05, 0, -.05)), end_l + Vector((-.9, 0, -.45)), end_l + Vector((-1.5, 0, -.8))]
    add_sweep(V, F, FM, 0, cap, [.42, .45, .38], 10)
    if lead:
        tip = lead[-1]
        add_sweep(V, F, FM, 0, [tip + Vector((0, 0, .3)), tip + Vector((0, 0, -.6))], [.45, .45], 10)   # strain relief
        add_sweep(V, F, FM, 0, [tip + Vector((0, 0, -.6)), tip + Vector((0, 0, -3.2))], [.85, .85], 12)  # plug body
    mesh_object(o, "cable", V, F, ["cable_dark"], FM)
    if lead:
        PV, PF, PM = [], [], []
        tip = lead[-1]
        for dx in (-.32, .32):
            add_sweep(PV, PF, PM, 0, [tip + Vector((dx, 0, -3.1)), tip + Vector((dx, 0, -4.1))], [.1, .1], 6)
        mesh_object(o, "plug_pins", PV, PF, ["brass"], PM)
    # hooks: screw cup hooks into the wall (thicker 4.4 mm brass wire, round wall rose)
    V, F, FM = [], [], []
    for x in hooks:
        hk = [Vector((x, 0, 0)), Vector((x, -1.4, 0)), Vector((x, -2.4, -.38)), Vector((x, -2.8, -.45)),
              Vector((x, -3.3, -.3)), Vector((x, -3.62, .15)), Vector((x, -3.62, 1.0))]
        add_sweep(V, F, FM, 0, hk, [.22] * len(hk), 10)
        add_sweep(V, F, FM, 0, [Vector((x, 0, 0)), Vector((x, -.35, 0))], [.6, .55], 16)
    mesh_object(o, "hooks", V, F, ["brass"], FM)
    # bulbs evenly by arc length along the swags (not on the hooks / lead)
    seg = [(b - a_).length for a_, b in zip(pts, pts[1:])]
    total = sum(seg)
    prof, bh = _bulb_profile(style)
    sock_l = 0 if style == "fairy" else 2.2
    V, F, FM = [], [], []; SV, SF, SM = [], [], []; WV, WF, WM = [], [], []
    lights = []
    for i in range(n):
        target = total * (i + .5) / n
        acc = 0.0
        q = pts[-1]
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
        if sock_l:
            # visible filament: two lead-in wires and a short coil bridge inside the glass
            nk = base + Vector((0, 0, bh))
            for dx in (-.32, .32):
                add_sweep(WV, WF, WM, 0, [nk + Vector((dx * .6, 0, .05)), c + Vector((dx, 0, .15))], [.035, .035], 5)
            add_sweep(WV, WF, WM, 0, [c + Vector((-.32, 0, .15)), c + Vector((0, 0, .05)), c + Vector((.32, 0, .15))],
                      [.05, .05, .05], 5)
        lights.append({"name": "bulb_%02d" % i, "object": "bulbs", "kind": "point",
                       "position_cm": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                       "color_temperature_k": p["color_temperature"], "power_w": .5 if style != "fairy" else .06,
                       "luminous_flux_lm": 40 if style != "fairy" else 5, "glow_objects": ["bulbs"]})
    mesh_object(o, "bulbs", V, F, ["bulb_string"], FM)
    if SV:
        mesh_object(o, "sockets", SV, SF, ["cable_dark"], SM)
    if WV:
        mesh_object(o, "filaments", WV, WF, ["brass"], WM)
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
