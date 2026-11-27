"""String lights: wall_drape - a festoon of warm bulbs hung on a wall in 1-5 catenary swags.

Origin = centre of the hook line on the wall face: the wall is the plane y=0, the item sits in
front of it (-Y side), hooks at z=0 and the cable sags below them (geometry hangs to -Z).
Parts: ``hooks`` (black steel cup hooks with wall roses), ``cable`` (6 mm dark flex along true
catenaries riding over each hook cup, end cap on the left, a J-curved lead with a tapered strain
relief on the right), ``plug_body`` and ``plug_pins`` (moulded plug, flat brass blades),
``sockets``, ``bulb_glass`` (hollow amber-tinted glass envelopes, alpha-blended), ``filaments``
(brass leads inside the glass) and ``bulbs`` (the LED filament cores, Interior/bulb_string_lit,
2200 K, lit by default since repair r5). Bulbs are spaced evenly along the
cable length; every bulb is listed in metadata.light_sources. Deterministic (no random numbers).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._festive import lathe_into, sphere_profile, rounded_box
from interior_engine.catalog.items.tableware import clear_glass, use_material

Y_CABLE = -2.8
BULBS = {  # visible description per style
    "globe": "G50 globe 5 cm",
    "teardrop": "teardrop 3.2 x 5 cm",
    "fairy": "fairy 1 cm (no socket)"}
SHELL_T = .14      # glass envelope wall (cm)
SOCK_L = 2.4       # socket length (cm)
NECK_R = .5        # glass neck radius entering the socket (cm)


def _bulb_outer(style):
    """Outer glass envelope (r, z) from the bottom pole up to the neck (z=bh), plus bh.
    2026-11-17 repair r3: G50 globe (5 cm, was a 4 cm near-white dot)."""
    if style == "globe":
        R = 2.5
        tn = math.pi - math.asin(NECK_R / R)
        pts = [(R * math.sin(tn * k / 16), R - R * math.cos(tn * k / 16)) for k in range(17)]
        pts[0] = (0.0, 0.0)
        return pts, pts[-1][1]
    if style == "teardrop":
        return [(0.0, 0.0), (.75, .12), (1.3, .6), (1.6, 1.5), (1.55, 2.5), (1.25, 3.4), (.8, 4.25),
                (.55, 4.72), (NECK_R, 5.0)], 5.0
    return sphere_profile(.5, 8, 0), 1.0


def _shell_profile(outer, bh, t):
    """Closed counter-clockwise section of a hollow glass envelope with wall t: outer surface
    bottom pole -> neck, neck lip (runs .35 cm up into the socket), inner surface back down to
    an inner pole t above the bottom."""
    top = bh + .35
    inner = []
    for i in range(1, len(outer) - 1):
        (r0, z0), (r1, z1) = outer[i - 1], outer[i + 1]
        tr, tz = r1 - r0, z1 - z0
        L = math.hypot(tr, tz) or 1.0
        r, z = outer[i]
        inner.append((max(.05, r - t * tz / L), z + t * tr / L))
    inner = [q for q in inner if q[1] < bh - .05]
    return list(outer) + [(NECK_R, top), (NECK_R - t, top), (NECK_R - t, bh)] + inner[::-1] + [(0.0, t)]


def _core_profile(z0, z1, r=.45):
    """LED filament core (rounded capsule) - the part that glows (Interior/bulb_string)."""
    return [(0.0, z0), (r * .55, z0 + .06), (r * .93, z0 + .3), (r, z0 + .6), (r, z1 - .6),
            (r * .93, z1 - .3), (r * .55, z1 - .06), (0.0, z1)]


def _box(V, F, FM, mat, lo, hi):
    """Closed axis-aligned box with outward normals (cm)."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    b = len(V)
    V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
          (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        F.append(tuple(b + i for i in f)); FM.append(mat)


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
    # 2026-11-17 repair r3 (bare vertical stub plug): the power lead leaves the right hook in a
    # soft J-curve away from the wall line, then hangs to a tapered strain relief and a moulded
    # rectangular plug with two clearly visible flat brass blades.
    # 2026-11-17 repair r5 (the lead still left the hook abruptly): it now continues the cable's
    # own direction off the hook (cubic Hermite from the cable tangent to plumb, no kink) through
    # a wide quarter turn, then hangs with the slight bow of a cord that was coiled, to the same
    # plug position as before (bbox unchanged).
    lead = []
    if p["lead"] > .5:
        ld = p["lead"]
        ax, az = 3.2, min(8.0, ld * .5)
        t0v = Vector((1.0, 0.0, -.8 * s)).normalized()
        mag = 1.15 * math.hypot(ax, az)
        for k in range(1, 13):
            t = k / 12
            h10, h01, h11 = t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
            lead.append(end_r + Vector((min(ax, h10 * mag * t0v.x + h01 * ax), 0,
                                        h10 * mag * t0v.z - h01 * az - h11 * mag)))
        for k in range(1, 11):
            u = k / 10
            lead.append(end_r + Vector((ax - .45 * math.sin(math.pi * u), 0, -az - (ld - az) * u)))
    V, F, FM = [], [], []
    add_sweep(V, F, FM, 0, pts + lead, [CR] * (len(pts) + len(lead)), 8)
    # end cap on the left end (moulded strain relief)
    cap = [end_l + Vector((-.05, 0, -.05)), end_l + Vector((-.9, 0, -.45)), end_l + Vector((-1.5, 0, -.8))]
    add_sweep(V, F, FM, 0, cap, [.42, .45, .38], 10)
    if lead:
        tip = lead[-1]
        add_sweep(V, F, FM, 0, [tip + Vector((0, 0, .4)), tip + Vector((0, 0, -.5)), tip + Vector((0, 0, -1.6))],
                  [.34, .42, .56], 12)                                                   # tapered strain relief
    mesh_object(o, "cable", V, F, ["cable_dark"], FM)
    if lead:
        tip = lead[-1]
        rounded_box(o, "plug_body", (2.3, 1.5, 3.0), (tip.x, tip.y, tip.z - 3.05), "cable_dark", .35)
        PV, PF, PM = [], [], []
        for dx in (-.64, .64):
            _box(PV, PF, PM, 0, (tip.x + dx - .32, tip.y - .08, tip.z - 6.15), (tip.x + dx + .32, tip.y + .08, tip.z - 4.35))
        mesh_object(o, "plug_pins", PV, PF, ["brass"], PM, smooth=False)
    # 2026-11-17 repair r3 (hooks read as minute brass specks, cable seemed to float): larger
    # black-steel cup hooks (6 mm wire, 2 cm round wall rose); the cable's underside sits in the cup.
    V, F, FM = [], [], []
    for x in hooks:
        hk = [Vector((x, 0, 0)), Vector((x, -1.4, 0)), Vector((x, -2.25, -.32)), Vector((x, -2.8, -.45)),
              Vector((x, -3.35, -.32)), Vector((x, -3.72, .15)), Vector((x, -3.72, 1.3))]
        add_sweep(V, F, FM, 0, hk, [.3] * len(hk), 12)
        add_sweep(V, F, FM, 0, [Vector((x, 0, 0)), Vector((x, -.45, 0))], [1.0, .95], 24)
    mesh_object(o, "hooks", V, F, ["metal_dark"], FM)
    # bulbs evenly by arc length along the swags (not on the hooks / lead)
    seg = [(b - a_).length for a_, b in zip(pts, pts[1:])]
    total = sum(seg)
    outer, bh = _bulb_outer(style)
    sock_l = 0 if style == "fairy" else SOCK_L
    # 2026-11-17 repair r3 (flat pale-cream dots, no glass shell / filament): socketed bulbs are a
    # hollow clear glass envelope (bulb_glass) around a warm LED filament core (bulbs, the
    # Interior/bulb_string emitter that glows in evening / night / lit presets) on two brass leads.
    V, F, FM = [], [], []; SV, SF, SM = [], [], []; WV, WF, WM = [], [], []; GV, GF, GM = [], [], []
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
            sp = [(0, -sock_l), (.74, -sock_l), (.78, -sock_l + .4), (.74, -.55), (.42, 0), (0, 0)]
            lathe_into(SV, SF, SM, 0, sp, top, 20)
        base = top - Vector((0, 0, sock_l + bh))
        c = base + Vector((0, 0, bh * .5))
        if sock_l:
            lathe_into(GV, GF, GM, 0, _shell_profile(outer, bh, SHELL_T), base, 28)
            # r5 (bulbs read as small, low-contrast grey dots): a larger warm filament cluster
            # (1.5 cm across, was 0.9 cm) fills more of the envelope.
            z0, z1 = bh * .2, bh * .78
            lathe_into(V, F, FM, 0, _core_profile(z0, z1, .75 if style == "globe" else .6), base, 16)
            nk = base + Vector((0, 0, bh + .2))
            for dx in (-.22, .22):
                add_sweep(WV, WF, WM, 0, [nk + Vector((dx, 0, 0)), base + Vector((dx * .8, 0, z1 - .15))], [.045, .045], 6)
        else:
            lathe_into(V, F, FM, 0, outer, base, 20)
        lights.append({"name": "bulb_%02d" % i, "object": "bulbs", "kind": "point",
                       "position_cm": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                       "color_temperature_k": p["color_temperature"], "power_w": .5 if style != "fairy" else .06,
                       "luminous_flux_lm": 40 if style != "fairy" else 5, "glow_objects": ["bulbs"]})
    # 2026-11-17 repair r5 (bulb glass opaque white / grey, no glow): the white transmissive glass
    # rendered as an opaque pale solid that hid the core. The envelopes are now alpha-blended
    # amber-tinted glass (see tableware.clear_glass; vintage festoon bulbs), so the filament core
    # is seen inside and the bulbs contrast with a light wall; and the core is the lit emitter
    # (Interior/bulb_string_lit, 2200 K) by default, so the string glows in the catalogue view.
    # The "bulbs" child / slot 0 is unchanged for the string_lights_lit preset and light_sources.
    mesh_object(o, "bulbs", V, F, ["bulb_string_lit"], FM)
    if GV:
        use_material(mesh_object(o, "bulb_glass", GV, GF, ["glass"], GM),
                     clear_glass("bulb_glass_amber", "#E2AA5C", .5, .08))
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
        "bulb_style": choice("globe", list(BULBS), "G50 globe (5 cm), teardrop (3.2 x 5 cm) or fairy (1 cm, no socket)"),
        "lead": number("lead", 25, 0, 80, "Loose power lead hanging from the right-hand end"),
        "color_temperature": {"type": "number", "default": 2200, "minimum": 1800, "maximum": 3000, "unit": "kelvin",
                              "description": "Bulb colour temperature written to metadata.light_sources"}},
        {"bbox_cm": {"min": [-102.171, -5.291, -31.335], "max": [104.83, 0, 1.3], "size": [207.001, 5.291, 32.635]}, "mount": "wall",
         "clearance_cm": {"front": 10, "above_floor_min": 120, "to_lamp": 30}, "support_surfaces": [], "role": "decor",
         "description": "Festoon string lights hung on a wall in catenary swags from black steel cup hooks; clear glass bulbs with warm 2200 K LED filament cores. Origin = hook line centre on the wall face (y=0), hangs to -Z, room on -Y.",
         "light_sources": [{"name": "bulb_00", "object": "bulbs", "kind": "point", "position_cm": [-95.24, -2.8, -10.95],
                            "color_temperature_k": 2200, "power_w": .5, "luminous_flux_lm": 40, "glow_objects": ["bulbs"]}],
         "decor": {"category": "wall_lights", "footprint_cm": [207.19, 5.29], "footprint_area_cm2": 1096.0, "footprint_shape": "rect",
                   "groups": 1, "host_surface": "wall", "canopy_cm": [207.19, 5.29]}},
        [{"relation": "wall", "description": "Hooks on a free wall above the sofa, bed headboard, sideboard or dining bench: hook line 150-220 cm above the floor, lowest bulb >= 25 cm above the furniture top / head height of seated people and >= 30 cm from lamps, curtains and shelves; centred on the furniture below it",
          "room_functions": ["living", "bedroom", "dining", "multi_use"]},
         {"relation": "wall", "description": "Counts as one wall decor group; do not combine with large art on the same wall section"}],
        catalog_label_params=["length", "sag", "bulbs"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_festoon(params):
    return _group05_create(359, params)
