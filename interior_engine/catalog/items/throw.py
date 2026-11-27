"""Throws (blankets): folded, draped. Both are ONE continuous cloth sheet with real thickness, swept
along a centre-line path in the YZ plane and extruded across X - no physics simulation, the shape is
driven by parameters:

- folded: the sheet runs back and forth in a serpentine (each layer joined to the next by a rounded
  fold), so the stack shows real fold loops at the front and back edges, a free top edge and slightly
  puffed, irregular layers that are thinner at the open ends.
- draped: the sheet lies across a host top of depth `top_depth` (sofa arm, bed foot), rolls over both
  rounded edges and hangs down; vertical folds grow with the hanging depth, the cloth gathers a little
  in width and the hem is uneven. Optional knotted fringe on the hems.

Knit throws get geometric ribs (2.5 cm pitch) across the width. Deterministic: all variation comes
from random.Random(seed).
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_sweep, decor_meta

FABRICS = ["wool_knit_oat", "wool_knit_charcoal", "linen_oat", "fabric_clay", "cotton_white", "fabric_ochre"]
RIB_PITCH = 2.5


def _path_normals(P):
    """2-D (y, z) polyline -> unit normals (left of travel direction)."""
    N = []
    n = len(P)
    for i in range(n):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        ty, tz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ty, tz) or 1.0
        N.append((-tz / L, ty / L))
    return N


def _sheet(P, W, cols, thick, deform):
    """Sweep a cloth strip: path P [(y, z)], extruded over x in [-W/2, W/2] with `cols` columns.
    thick(x, s_index) -> thickness (cm); deform(x, y, z, s_index, nrm) -> (x, y, z).
    Returns verts, faces (closed solid: two faces, rolled edges, end caps)."""
    Nm = _path_normals(P)
    S = len(P)
    V, F = [], []
    rings = []
    for c in range(cols + 1):
        xs = -1 + 2 * c / cols
        x = W / 2 * xs
        ring = []
        for side in (1, -1):
            idx = range(S) if side == 1 else range(S - 1, -1, -1)
            for i in idx:
                t = thick(x, i) / 2 * side
                y, z = P[i][0] + Nm[i][0] * t, P[i][1] + Nm[i][1] * t
                q = deform(x, y, z, i, Nm[i])
                ring.append(len(V)); V.append(q)
        rings.append(ring)
    R = 2 * S
    for a, b in zip(rings, rings[1:]):
        for k in range(R):
            F.append((a[k], a[(k + 1) % R], b[(k + 1) % R], b[k]))
    # end caps: quads between the upper and lower face at each path station
    for ring, flip in ((rings[0], False), (rings[-1], True)):
        for i in range(S - 1):
            up0, up1 = ring[i], ring[i + 1]
            lo0, lo1 = ring[R - 1 - i], ring[R - 2 - i]
            f = (up0, lo0, lo1, up1)
            F.append(tuple(reversed(f)) if flip else f)
    return V, F


def _arc(cy, cz, r, a0, a1, n):
    return [(cy + r * math.cos(a0 + (a1 - a0) * k / n), cz + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def _line(p0, p1, step):
    n = max(1, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / step))
    return [(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n) for k in range(n + 1)]


def _rib(x, on):
    return 1 + (.16 * math.cos(2 * math.pi * x / RIB_PITCH) if on else 0)


def _cols(W, ribs):
    return max(24, int(W / (RIB_PITCH / 4 if ribs else 1.6)))


def folded(p):
    o = root("throw_folded")
    W, D, n, th = p["width"], p["depth"], int(p["layers"]), p["thickness"]
    r = rng(p["seed"], 31)
    gap = th * (1 + p["loft"])          # centre-to-centre layer spacing
    rad = gap / 2
    half = D / 2 - rad
    P = []
    for k in range(n):
        z = th / 2 + k * gap
        forward = k % 2 == 0
        y0, y1 = (-half, half) if forward else (half, -half)
        if k == n - 1:                   # free top edge stops short of the fold line
            y1 = y1 - (1 if forward else -1) * D * .06
        seg = _line((y0, z), (y1, z), 1.4)
        P += seg if not P else seg[1:]
        if k < n - 1:
            cy = half if forward else -half
            a0, a1 = (-math.pi / 2, math.pi / 2) if forward else (3 * math.pi / 2, math.pi / 2)
            P += _arc(cy, z + rad, rad, a0, a1, 9)[1:]
    ph = [r.uniform(0, 6.28) for _ in range(8)]
    # Continuous layer coordinate (0 = bottom layer): per-layer offsets blend smoothly through
    # each fold arc instead of jumping where a rounded layer index changes (pinched normals).
    lay_f = [min(n - 1.0, max(0.0, (pz - th / 2) / gap)) for _, pz in P]
    ribs = p["knit_ribs"] == "on"

    def thick(x, i):
        xn = 2 * x / W
        return th * (.62 + .38 * (1 - xn ** 6)) * _rib(x, ribs)

    def blend(kf, fn):
        k0 = int(math.floor(kf)); k1 = min(n - 1, k0 + 1); t = kf - k0
        return fn(k0) * (1 - t) + fn(k1) * t

    def deform(x, y, z, i, nrm):
        xn = 2 * x / W
        kf = lay_f[i]
        z2 = z * (1 + .35 * p["loft"] * (1 - xn * xn)) + blend(kf, lambda k: .25 * k * math.sin(1.7 * xn + ph[k % 8])) * p["loft"]
        # 2026-11-11 P1 (read as stacked thick sheets): upper layers sag at the side corners, each
        # fold sits slightly off the one below and the free edge ripples.
        z2 -= min(kf, 2.0) * gap * .35 * xn ** 6
        y2 = y * (1 + .02 * (1 - xn * xn)) + blend(kf, lambda k: .35 * math.sin(2.1 * xn + ph[(k + 3) % 8]))
        top = max(0.0, kf - (n - 2))          # 0 below the top layer -> 1 on it
        y2 += top * .5 * math.sin(4.3 * xn + ph[6]) * max(0.0, abs(y) / max(1.0, D / 2))
        shift = blend(kf, lambda k: 1.1 * math.sin(ph[(k + 5) % 8]) if k else 0.0)
        wob = blend(kf, lambda k: math.sin(math.pi * y / D + ph[k % 8]))
        return (x + shift + .4 * wob * xn * xn, y2, max(0.0, z2))

    V, F = _sheet(P, W, _cols(W, ribs), thick, deform)
    mesh_object(o, "cloth", V, F, [p["fabric"]])
    set_dynamic(o, decor=decor_meta(o, "throw", "rect", "surface"),
                support_surfaces=[])
    return o


def draped(p):
    o = root("throw_draped")
    W, td, th = p["width"], p["top_depth"], p["thickness"]
    R = min(p["edge_radius"], td / 2 - .5)
    fd, bd = p["front_drop"], p["back_drop"]
    r = rng(p["seed"], 37)
    d = th / 2 + .1
    hy = td / 2
    P = []
    if bd > R + .5:
        P += _line((hy + d, -bd), (hy + d, -R), 1.6)
    P += _arc(hy - R, -R, R + d, 0, math.pi / 2, 10)[(1 if P else 0):]
    P += _line((hy - R, d), (-(hy - R), d), 1.6)[1:]
    P += _arc(-(hy - R), -R, R + d, math.pi / 2, math.pi, 10)[1:]
    P += _line((-(hy + d), -R), (-(hy + d), -fd), 1.6)[1:]
    ph = [r.uniform(0, 6.28) for _ in range(10)]
    nf, fdep = p["folds"], p["fold_depth"]
    ribs = p["knit_ribs"] == "on"
    # 2026-11-14 form-QA r2 (knit read as a grey sheet with faint ribs): draped-only knit relief -
    # deeper rounded rib columns (2.5 cm pitch) crossed by stitch rows every ~2.4 cm along the
    # cloth, giving a chunky knit surface; the shared _rib() used by `folded` is unchanged.
    acc = [0.0]
    for a_, b_ in zip(P, P[1:]):
        acc.append(acc[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    if ribs:
        Pd = [P[0]]
        for a_, b_ in zip(P, P[1:]):
            seg = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); k = max(1, int(round(seg / .8)))
            Pd += [(a_[0] + (b_[0] - a_[0]) * j / k, a_[1] + (b_[1] - a_[1]) * j / k) for j in range(1, k + 1)]
        P = Pd
        acc = [0.0]
        for a_, b_ in zip(P, P[1:]):
            acc.append(acc[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))

    def hang(z):
        return max(0.0, -z - R) if z < -R else 0.0

    def thick(x, i):
        if not ribs:
            return th
        col = abs(math.cos(math.pi * x / RIB_PITCH)) ** .6            # rounded rib columns
        row = .5 + .5 * math.cos(2 * math.pi * acc[i] / 2.4 + (math.pi if (x // RIB_PITCH) % 2 else 0))
        return th * (.62 + .52 * col) * (.86 + .22 * row)

    def deform(x, y, z, i, nrm):
        xn = 2 * x / W
        h = hang(z)
        if h <= 0:
            # light crosswise wrinkles on the top
            return (x, y + .3 * math.sin(3.1 * xn + ph[0]), z + .25 * max(0, math.sin(5.3 * xn + ph[1])) * th)
        side = -1 if y < 0 else 1
        ramp = min(1.0, h / 25) ** 1.2
        ph0 = ph[2] if side < 0 else ph[3]
        wave = math.sin(math.pi * nf * xn + ph0) + .35 * math.sin(math.pi * (2 * nf + 1) * xn + ph[4])
        # 2026-11-11 P1 (uniform folded plate): fold depth varies across the width and one diagonal
        # pull fold runs from the support edge toward a hem corner.
        wave *= .7 + .55 * (.5 + .5 * math.sin(1.3 * xn + ph[7]))
        wave += .5 * math.sin(math.pi * (1.4 * xn - h / 28.0) + ph[8]) * min(1.0, h / 15)
        y2 = y + side * (fdep * ramp * wave + .06 * h)          # folds + slight outward flare
        x2 = x * (1 - .06 * ramp * min(1, fdep / 3))            # cloth gathers into the folds
        drop = fd if side < 0 else bd
        hem = 1.4 * math.sin(2.3 * xn + ph[5]) + .8 * math.sin(5.1 * xn + ph[6])
        z2 = z - (hem * (h / max(1.0, drop - R)) ** 3 if drop > R else 0)
        return (x2, y2, z2)

    V, F = _sheet(P, W, _cols(W, ribs), thick, deform)
    mesh_object(o, "cloth", V, F, [p["fabric"]])
    if p["fringe"] == "on":
        # 2026-11-14 form-QA r2 (stiff needle spikes): each tassel is a knot bead tied at the hem
        # and a bundle of three soft, thick, blunt-ended yarn strands that hang straight down
        # under gravity with a slight twist and an outward kink, ~3 cm apart.
        from interior_engine.catalog.items._festive import lathe_into, sphere_profile
        FV, FF, FM = [], [], []
        cols = _cols(W, ribs); S = len(P)
        hems = [(S - 1, -1)] + ([(0, 1)] if bd > R + .5 else [])
        step = max(1, int(round(3.0 / (W / cols))))
        for si, side in hems:
            for c in range(step // 2, cols + 1, step):
                x, y, z = V[c * 2 * S + si]
                x = max(-W / 2 + 1.0, min(W / 2 - 1.0, x)) if abs(x) > W / 2 - 1.0 else x
                L = 5.4 + 1.8 * abs(math.sin(c * 2.399 + ph[9]))
                knot = Vector((x, y + side * .05, z - .7))
                lathe_into(FV, FF, FM, 0, sphere_profile(.55, 6, 0), knot - Vector((0, 0, .55)), 10)
                sway = .35 * math.sin(c * 1.31 + ph[5])
                for k, (ox, oy) in enumerate(((-.3, 0), (.3, 0), (0, side * .28))):
                    tw = .2 * math.sin(c * .9 + k * 2.2)
                    pts = [Vector((x + ox * .4, y + oy * .4, z + .3)), knot + Vector((ox * .6, oy * .6, -.3)),
                           knot + Vector((ox + tw, oy + side * .25, -L * .45)),
                           knot + Vector((ox * 1.25 + sway + tw, oy * 1.2 + side * .45, -L * .85)),
                           knot + Vector((ox * 1.3 + sway, oy * 1.25 + side * .5, -L))]
                    add_sweep(FV, FF, FM, 0, pts, [.2, .21, .21, .2, .19], 7)
        mesh_object(o, "fringe", FV, FF, [p["fabric"]], FM)
    set_dynamic(o, decor=decor_meta(o, "throw", "rect", "surface"))
    return o


def install(register):
    seed = {"type": "integer", "default": 6, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed for layer irregularity, fold phase and hem (deterministic)"}
    fab = lambda dflt: choice(dflt, FABRICS, "Throw fabric: chunky wool knit (oat / charcoal), linen, cotton or wool flannel colours")
    ribs = choice("on", ["on", "off"], "Knit ribs in the geometry (2.5 cm pitch); off for woven linen / cotton")

    fp = {"width": number("width", 45, 30, 70, "Folded width (across the fold lines)"),
          "depth": number("depth", 34, 22, 50, "Folded depth (fold line to fold line)"),
          "layers": {"type": "integer", "default": 4, "minimum": 2, "maximum": 8, "unit": "unitless", "description": "Number of folded layers in the stack"},
          "thickness": number("thickness", 1.0, .25, 1.6, "Cloth thickness (chunky knit ~0.8-1.2, linen ~0.3)"),
          "loft": dict(number("loft", .9, 0, 1.5, "Air between layers as a fraction of the cloth thickness"), unit="unitless"),
          "fabric": fab("wool_knit_oat"), "knit_ribs": ribs, "seed": dict(seed)}
    register("throw", "folded", folded, fp,
             {"bbox_cm": {"min": [-22.5, -17, 0], "max": [22.5, 17, 9], "size": [45, 34, 9]},
              "mount": "surface", "clearance_cm": {"top": 2}, "support_surfaces": [], "role": "decor",
              "description": "Folded throw: serpentine-folded cloth stack with visible fold loops, puffy irregular layers and a free top edge.",
              "decor": {"category": "throw", "footprint_cm": [45, 34], "footprint_area_cm2": 1530, "footprint_shape": "rect", "groups": 1, "host_surface": "surface", "canopy_cm": [45, 34]}},
             [{"relation": "on_top", "description": "On a bed foot / bench / ottoman / basket lid or a sofa seat corner, aligned with the host edge (rotate with the host); 0-1 throw per sofa; one throw = one decor group",
               "room_functions": ["living", "bedroom", "multi_use"]}],
             catalog_label_params=["width", "layers", "fabric"])

    dp = {"width": number("width", 120, 50, 160, "Throw width along the host edge"),
          "top_depth": number("top_depth", 22, 6, 90, "Depth of the host top it lies across (sofa arm ~15-30, bed foot 30-90)"),
          "front_drop": number("front_drop", 55, 5, 110, "Hanging length below the host top on the front (-Y) side"),
          "back_drop": number("back_drop", 18, 0, 70, "Hanging length on the back (+Y) side; 0 = ends on the top"),
          "edge_radius": number("edge_radius", 5, 1, 15, "Roundover radius of the host edges the cloth rolls over"),
          "folds": {"type": "integer", "default": 4, "minimum": 0, "maximum": 9, "unit": "unitless", "description": "Number of vertical folds across the width of the hanging parts"},
          "fold_depth": number("fold_depth", 2.6, 0, 7, "Depth of the hanging folds at full hang"),
          "thickness": number("thickness", .6, .25, 1.4, "Cloth thickness"),
          "fabric": fab("wool_knit_charcoal"), "knit_ribs": ribs,
          "fringe": choice("on", ["on", "off"], "Knotted fringe tassels on the hanging hems"),
          "seed": dict(seed)}
    register("throw", "draped", draped, dp,
             {"bbox_cm": {"min": [-60, -15, -62], "max": [60, 15, 1], "size": [120, 30, 63]}, "mount": "surface", "clearance_cm": {"front": 5},
              "support_surfaces": [], "role": "decor",
              "description": "Throw draped over a sofa arm or bed foot. ORIGIN = centre of the host top (z=0 is the host top surface, the cloth hangs below it to -front_drop); set top_depth to the host's depth.",
              "decor": {"category": "throw", "footprint_cm": [120, 30], "footprint_area_cm2": 3600, "footprint_shape": "rect", "groups": 1, "host_surface": "surface", "canopy_cm": [120, 30]}},
             [{"relation": "on_top", "description": "Over a sofa arm (rotate so X runs along the arm, top_depth = arm width, front_drop to ~10 cm above the floor) or across a bed foot (top_depth 30-90, back_drop 0, front_drop over the footboard); place origin at the host top centre; 0-1 throw per sofa / bed; one throw = one decor group",
               "room_functions": ["living", "bedroom", "multi_use"]}],
             catalog_label_params=["width", "front_drop", "fabric"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_knitted(params):
    return _group05_create(369, params)
