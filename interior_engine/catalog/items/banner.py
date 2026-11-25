"""Banner: bunting - a garland of triangular fabric pennants on a jute cord, hung on a wall from
two brass cup hooks in one catenary swag (no lettering). Same wall convention as string_lights:
origin = centre of the hook line on the wall face, wall = plane y=0, item on the -Y side (room),
hangs to -Z. Each pennant is a thin double-layer cloth triangle (~1 mm) folded over the cord
(rounded sleeve at the top), following the cord slope, with a seeded soft curl / flutter and a
slight lean away from the wall. Loose cord tails hang from both hooks. Deterministic.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._tabletop import hook_sweeps

Y_CORD = -3.0
FT = .1   # pennant cloth thickness (cm)
PALETTES = {"sage_clay": ["sofa_fabric", "linen", "fabric_clay", "linen_oat"],
            "neutral": ["cotton_white", "linen_oat", "linen"],
            "blush": ["fabric_blush", "cotton_white", "linen_oat", "fabric_blush", "sofa_fabric"],
            "festive": ["fabric_clay", "fabric_ochre", "sofa_fabric", "cotton_white", "fabric_ink"]}


def _pennant(V, F, FM, mi, top_c, tangent, w, h, r):
    """Triangle hanging from the cord at top_c; tangent = cord direction at that point."""
    t = Vector((tangent.x, 0, tangent.z)).normalized()
    down = Vector((t.z, 0, -t.x))           # perpendicular to the cord in the wall plane, pointing down
    if down.z > 0:
        down = -down
    lean = Vector((0, -1, 0))
    curl = r.uniform(-.8, .8); flutter = r.uniform(-.5, .5); tilt = r.uniform(.02, .07)
    nu, nv = 8, 6
    grid = []
    for i in range(nu + 1):              # i: down the pennant
        u = i / nu
        row = []
        half = w / 2 * (1 - u)
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            q = top_c + t * (v * half) + down * (u * h + .35)
            off = curl * (v * v - .3) * (1 - u) * .8 + flutter * math.sin(math.pi * u) * v + tilt * u * h
            q = q + lean * off
            row.append(q)
        grid.append(row)
    # front (-Y) and back layers, closed around the rim
    nrm = lean
    f0 = len(F)
    idx_f, idx_b = [], []
    for i, row in enumerate(grid):
        rf, rb = [], []
        # The bottom row has zero width (half = 0): one shared tip vertex per layer instead of
        # nv+1 coincident ones, which produced 12 zero-area triangles per pennant (QA 2026-11-11).
        for q in (row[:1] if i == nu else row):
            a = q + nrm * (FT / 2); rf.append(len(V)); V.append((a.x, a.y, a.z))
            b = q - nrm * (FT / 2); rb.append(len(V)); V.append((b.x, b.y, b.z))
        if i == nu:
            rf = rf * (nv + 1); rb = rb * (nv + 1)
        idx_f.append(rf); idx_b.append(rb)
    for i in range(nu):
        for j in range(nv):
            if i == nu - 1:
                F.append((idx_f[i][j], idx_f[i][j + 1], idx_f[nu][0])); FM.append(mi)
                F.append((idx_b[i][j], idx_b[nu][0], idx_b[i][j + 1])); FM.append(mi)
                continue
            F.append((idx_f[i][j], idx_f[i][j + 1], idx_f[i + 1][j + 1], idx_f[i + 1][j])); FM.append(mi)
            F.append((idx_b[i][j], idx_b[i + 1][j], idx_b[i + 1][j + 1], idx_b[i][j + 1])); FM.append(mi)
    # rim: left edge (j=0), right edge (j=nv), top edge (i=0)
    for i in range(nu):
        for j, flip in ((0, False), (nv, True)):
            f = (idx_f[i][j], idx_f[i + 1][j], idx_b[i + 1][j], idx_b[i][j])
            F.append(tuple(reversed(f)) if flip else f); FM.append(mi)
    for j in range(nv):
        F.append((idx_f[0][j], idx_b[0][j], idx_b[0][j + 1], idx_f[0][j + 1])); FM.append(mi)
    F[f0:] = [tuple(reversed(f)) for f in F[f0:]]      # outward normals (built inward above)
    # sleeve folded over the cord
    a = top_c - t * (w / 2); b = top_c + t * (w / 2)
    add_sweep(V, F, FM, mi, [a + down * .2 + t * .2, top_c + down * .15, b + down * .2 - t * .2], [.42, .45, .42], 10)


def bunting(p):
    o = root("banner_bunting")
    r = rng(p["seed"], 401)
    L, sag, n = p["length"], p["sag"], int(p["flags"])
    w, h = p["flag_width"], p["flag_height"]
    pal = PALETTES[p["palette"]]
    a = 1.4; m = 80
    pts = []
    for k in range(m + 1):
        t = k / m
        z = -sag * (math.cosh(a) - math.cosh(a * (2 * t - 1))) / (math.cosh(a) - 1)
        pts.append(Vector((-L / 2 + L * t, Y_CORD, z - .3)))
    seg = [(q1 - q0).length for q0, q1 in zip(pts, pts[1:])]
    total = sum(seg)
    # pennants spaced evenly along the cord with a gap; keep 6 cm free at each hook
    usable = total - 12
    pitch = usable / n
    w = min(w, pitch * .97)
    mats = sorted(set(pal))
    V, F, FM = [], [], []
    for i in range(n):
        target = 6 + pitch * (i + .5)
        acc = 0.0
        for j, sl in enumerate(seg):
            if acc + sl >= target:
                q = pts[j].lerp(pts[j + 1], (target - acc) / sl); tg = (pts[j + 1] - pts[j]).normalized(); break
            acc += sl
        _pennant(V, F, FM, mats.index(pal[i % len(pal)]), q, tg, w, h, r)
    mesh_object(o, "pennants", V, F, mats, FM)
    V, F, FM = [], [], []
    tail = p["tails"]
    cord = list(pts)
    left = [pts[0] + Vector((-.6 * math.sin(math.pi * k / 6), 0, -tail * k / 6)) for k in range(6, 0, -1)]
    right = [pts[-1] + Vector((.6 * math.sin(math.pi * k / 6), 0, -tail * k / 6)) for k in range(1, 7)]
    add_sweep(V, F, FM, 0, left + cord + right, [.16] * (len(left) + len(cord) + len(right)), 6)
    mesh_object(o, "cord", V, F, ["jute_rug"], FM)
    V, F, FM = [], [], []
    hook_sweeps(V, F, FM, [-L / 2, L / 2], add_sweep)
    mesh_object(o, "hooks", V, F, ["brass"], FM)
    set_dynamic(o, decor=decor_meta(o, "wall_garland", "rect", "wall", 1))
    return o


def install(register):
    register("banner", "bunting", bunting, {
        "length": number("length", 160, 60, 320, "Span between the two hooks along the wall"),
        "sag": number("sag", 14, 2, 50, "Sag of the cord below the hooks"),
        "flags": {"type": "integer", "default": 11, "minimum": 4, "maximum": 30, "unit": "unitless", "description": "Number of pennants, evenly spaced (width shrinks if they would overlap)"},
        "flag_width": number("flag_width", 13, 8, 25, "Pennant width at the top"),
        "flag_height": number("flag_height", 17, 10, 30, "Pennant height (top to point)"),
        "palette": choice("sage_clay", list(PALETTES), "Fabric colour sequence (repeats along the garland); no lettering"),
        "tails": number("tails", 14, 0, 40, "Loose cord hanging from each hook"),
        "seed": {"type": "integer", "default": 6, "minimum": 0, "maximum": 9999, "unit": "unitless", "description": "Variation seed (pennant curl / flutter)"}},
        {"bbox_cm": {"min": [-80, -5, -45], "max": [80, 0, 1], "size": [160, 5, 46]}, "mount": "wall",
         "clearance_cm": {"front": 8, "above_floor_min": 140, "to_lamp": 30, "to_flame": 60}, "support_surfaces": [], "role": "decor",
         "description": "Fabric bunting: triangular pennants (no text) folded over a jute cord in one catenary swag between two brass cup hooks. Origin = hook line centre on the wall face (y=0), hangs to -Z, room on -Y.",
         "decor": {"category": "wall_garland", "footprint_cm": [160, 5], "footprint_area_cm2": 800, "footprint_shape": "rect",
                   "groups": 1, "host_surface": "wall", "canopy_cm": [160, 5]}},
        [{"relation": "wall", "description": "Hooks on a free wall above the dining table / sideboard / sofa / bed head: hook line 160-220 cm above the floor, pennant points >= 25 cm above the furniture top and seated head height, >= 30 cm from lamps and string lights, >= 60 cm above candle flames; centred on the furniture below",
          "room_functions": ["dining", "living", "bedroom", "multi_use"]},
         {"relation": "wall", "description": "One festive wall decor group; may share a wall with string lights only if the two do not overlap (bunting below the string-light hook line or on a different wall section)"}],
        catalog_label_params=["length", "flags", "palette"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_flag(params):
    return _group05_create(492, params)
