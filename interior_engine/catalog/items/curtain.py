"""Curtain: `straight` - a curtain rod on two (three when long) wall brackets with finials, rings,
and one or two fabric panels with vertical ripple pleats.

Origin = centre of the rod line on the wall face: wall = plane y=0, room on -Y, z=0 is the rod
centre and the fabric hangs to z = -drop. `mount: wall`; place the origin `drop + 1.5` cm above
the floor (hem clears the floor by ~1.5 cm) or 10-15 cm above the window head.

Pleats: each panel is a sheet whose flat width = covered width x fullness, gathered into soft
ripple folds (one per ~26 cm of cloth, never tighter than 12 cm, depth capped at 6.2 cm so a
stacked panel does not turn into a sharp zigzag). Each fold is a full round tube toward the room
with a narrower valley toward the wall; folds vary in depth along the height, lean and wander
sideways, flare toward the hem; seed gives each fold its own depth and sway. Each fold hangs from
a clip ring on the rod; the top edge has a folded heading; the hem is straight.
`open` = how far the curtain is pulled open (0 = closed, 90 = fully stacked). Lined cloth, 6 mm
thick (Solidify), 1 cm rolled hem. Variation only from random.Random(seed).
"""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.lamp import rod, lathe, _round
from interior_engine.catalog.items._decor import mesh_object, add_sweep, rng
from interior_engine.catalog.items._casework import set_dynamic

FABRICS = ["linen", "linen_oat", "linen_sheer", "cotton_white", "sofa_fabric", "fabric_clay", "fabric_ochre", "velvet_rust"]
RING_R = 2.4      # inner radius of the curtain rings
TOP_GAP = 4.2     # rod centre -> top of fabric
PER = 20          # mesh columns per fold (fine enough to keep the crests round)


def _ring_loop(V, F, x, yc, zc, R, r, seg=20, sides=8):
    """Closed torus around the rod (axis along X), centre (x, yc, zc); no open seam."""
    base = len(V)
    for k in range(seg):
        a = 2 * math.pi * k / seg
        cy, cz = math.sin(a), math.cos(a)
        for m in range(sides):
            b = 2 * math.pi * m / sides
            rr = R + r * math.cos(b)
            V.append((x + r * math.sin(b), yc + rr * cy, zc + rr * cz))
    for k in range(seg):
        k2 = (k + 1) % seg
        for m in range(sides):
            m2 = (m + 1) % sides
            F.append((base + k * sides + m, base + k * sides + m2, base + k2 * sides + m2, base + k2 * sides + m))


ROUND_K = .32     # crest rounding: x is re-timed so crests are soft arcs (was .55: steep straight flanks read as a zigzag)
# 2026-11-17 review r5 (uniform rigid accordion that read as paper; thin flat profile): fewer,
# fuller folds (>= 12 cm pitch, up to 6.2 cm half-depth) with tube-shaped fronts, see _fold_shape.
FOLD_CLOTH = 26.0 # flat cloth per fold (cm): ~13 cm ripple pitch when closed at fullness 2
LAM_MIN = 12.0    # tightest fold pitch at the rod (cm)
RATIO_MAX = 2.05  # cloth per unit of stack width drawn at most (more reads as a sharp zigzag)
A_CAP = 6.2       # deepest ripple half-depth (cm); per-fold variation reaches ~1.35x on single folds
CLOTH_T = .6      # lined drapery cloth thickness (cm)


def _fold_shape(ph):
    """One ripple fold (phase ph) in [-1, 1]: a full, round tube toward the room and a narrower
    valley toward the wall, instead of a symmetric sine zigzag. Smooth (a polynomial of sin), so
    the flanks carry no crease."""
    s = math.sin(ph)
    return s + .3 * (1 - s * s)


def _round_f(f):
    """Monotone re-timing of one pleat (0..1 -> 0..1): slow x on the flanks, fast at the crests."""
    return f - ROUND_K * math.sin(4 * math.pi * f) / (4 * math.pi)


def _arc_len(A, lam, n=96):
    """Length of one wavelength of the rounded ripple profile (x re-timed by _round_f)."""
    s = 0.0
    for i in range(n):
        a, b = i / n, (i + 1) / n
        dx = lam * (_round_f(b) - _round_f(a)); dy = A * (math.sin(2 * math.pi * b) - math.sin(2 * math.pi * a))
        s += math.hypot(dx, dy)
    return s


def _solve_depth(lam, ratio, cap):
    """Amplitude A so that a wavelength lam holds lam * ratio of fabric (bisection)."""
    if ratio <= 1.0:return 0.0
    lo, hi = 0.0, cap
    if _arc_len(hi, lam) < lam * ratio:return cap
    for _ in range(40):
        mid = (lo + hi) / 2
        if _arc_len(mid, lam) < lam * ratio:lo = mid
        else:hi = mid
    return (lo + hi) / 2


def _densify(pts):
    """Catmull-Rom midpoints between every pair (open polyline, ends kept): the roll's centre line
    follows the round crest instead of the mesh's chords."""
    out = [pts[0]]
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        out.append(tuple((-p0[c] + 9 * p1[c] + 9 * p2[c] - p3[c]) / 16 for c in range(3)))
        out.append(p2)
    return out


def _turns(q):
    """tan(half turn angle) at every point of an open polyline (0 at the ends)."""
    t = [0.0]
    for i in range(1, len(q) - 1):
        u = [q[i][k] - q[i - 1][k] for k in range(3)]; v = [q[i + 1][k] - q[i][k] for k in range(3)]
        lu, lv = math.sqrt(sum(x * x for x in u)), math.sqrt(sum(x * x for x in v))
        c = 1.0 if lu < 1e-9 or lv < 1e-9 else max(-1.0, min(1.0, sum(x * y for x, y in zip(u, v)) / (lu * lv)))
        t.append(math.tan(min(math.acos(c), 3.0) / 2))
    return t + [0.0]


def _smooth(pts, passes):
    """[1, 2, 1] smoothing of an open polyline, ends fixed."""
    for _ in range(passes):
        pts = [pts[0]] + [tuple((pts[i - 1][c] + 2 * pts[i][c] + pts[i + 1][c]) / 4 for c in range(3))
                          for i in range(1, len(pts) - 1)] + [pts[-1]]
    return pts


def _safe_radii(q, tube, floor=.15):
    """Per-point roll radius along q: `tube`, thinned only where a crest is too tight for it, so
    the swept roll never turns inside out (on each segment the inner-side shortening at both
    joints, r * (tan(a0 / 2) + tan(a1 / 2)), stays below 85 % of the segment length)."""
    t = _turns(q)
    lim = [tube] * len(q)
    for i in range(len(q) - 1):
        s = t[i] + t[i + 1]
        if s > 1e-9:
            r = max(floor, .85 * math.dist(q[i], q[i + 1]) / s)
            lim[i] = min(lim[i], r); lim[i + 1] = min(lim[i + 1], r)
    # ease the thinning over the neighbours (never thicker than the local limit)
    out = list(lim)
    for i in range(len(q)):
        for d in (1, 2, 3):
            for j in (i - d, i + d):
                if 0 <= j < len(q):
                    out[i] = min(out[i], lim[j] + .08 * d)
    return out


def _panel_geom(x_stack0, x_stack1, cover, p, r, y_rod, hem_side):
    """Pure geometry of one panel (cm): verts, quads, cols, rows, N (folds), top depth A.

    2026-11-17 review r3 (rigid regular zigzag like vertical blinds, ~19 cm deep slabs, straight
    sharp hem, weak heading): the number of folds follows the CLOTH (one per ~23 cm of flat
    fabric) and the depth is capped, so panels are ~10-15 cm deep instead of 18-19 cm; crests
    are soft (ROUND_K .32); each fold has its own depth that also breathes along the height, its
    crest line wanders sideways, a seeded secondary drape wave grows toward the hem, and the
    lower third flares out (wider fan, hem kicked out from the wall, hem dipping under the deeper
    folds). The top edge swags slightly between the clip rings (a real ring heading)."""
    drop = p["drop"]; full = p["fullness"]
    s_top = x_stack1 - x_stack0
    flat = cover * full
    # ...but never tighter than ~10 cm at the rod: a stacked panel keeps 10 cm folds of at most
    # 4.8 cm amplitude (a soft crest radius) instead of conserving every centimetre of cloth.
    N = max(3, min(int(round(flat / FOLD_CLOTH)), int(s_top / LAM_MIN)))
    lam_top = s_top / N
    cap = max(1.0, min(abs(y_rod) - 4.0, A_CAP))
    A_top = _solve_depth(lam_top, min(RATIO_MAX, flat / s_top), cap)
    fan = .10 + .12 * (p["open"] / 90.0)
    s_bot = s_top * (1 + fan)
    lam_bot = s_bot / N
    A_bot = _solve_depth(lam_bot, min(RATIO_MAX, flat / s_bot), cap)
    amp = [.62 + .70 * r.random() for _ in range(N + 1)]
    amp_hem = [.62 + .70 * r.random() for _ in range(N + 1)]
    # the fold lines also swing sideways on their way down (a slow wave whose phase advances
    # from fold to fold), so folds lean, open and close against their neighbours instead of
    # hanging as ruled parallel lines; neighbours differ by < .26 pitch, so a row never doubles back
    lean_f = r.uniform(.55, 1.0); lean_p = r.uniform(0, 6.28)
    breathe = [r.uniform(0, 6.28) for _ in range(N + 1)]
    wander = r.uniform(0, 6.28)
    sway = [r.uniform(-1, 1) for _ in range(N + 1)]
    pitches = [.78 + .44 * r.random() for _ in range(N)]
    factor = N / sum(pitches)
    pitches = [v * factor for v in pitches]
    knots = [0.0]
    for v in pitches:knots.append(knots[-1] + v)
    drift = [r.uniform(-.16, .16) for _ in range(N + 1)]
    bow = r.uniform(.6, 1.4) * (1 if r.random() < .5 else -1)
    w2_ph = r.uniform(0, 6.28); w2_f = r.uniform(.42, .58)
    cols = N * PER; rows = 60
    z_top, z_bot = -TOP_GAP, -drop
    V = []; F = []
    for j in range(rows + 1):
        t = (j / rows) ** 1.2                     # denser rows at the heading
        z = z_top + (z_bot - z_top) * t
        ease = t ** 1.3
        lam = lam_top + (lam_bot - lam_top) * ease
        A = A_top + (A_bot - A_top) * ease
        width = lam * N
        if hem_side > 0:x0 = x_stack0
        else:x0 = x_stack1 - width
        head = max(0.0, 1 - (z_top - z) / 9.0)    # 1 at the heading, 0 below 9 cm
        low = max(0.0, (t - .62) / .38)           # lower third: flare
        for i in range(cols + 1):
            u = i / cols * N
            k = min(int(u), N - 1)
            f = u - k
            def lin(arr):
                return arr[k] * (1 - f) + arr[k + 1] * f
            a = lin(amp) + (lin(amp_hem) - lin(amp)) * ease
            a *= 1 + .24 * math.sin(2 * math.pi * 1.4 * t + lin(breathe)) * min(1.0, t * 4)
            # crest lines wander sideways along the height; smooth in u (|dx/du| << the fold's own
            # advance) so a row never doubles back on itself
            sw = lin(sway) * 1.2 * ease + .12 * lam * math.sin(2 * math.pi * .8 * t + 2.3 * u + wander) * t
            lean = [math.sin(math.pi * lean_f * t + lean_p + .9 * q) for q in (k, k + 1)]
            sw += .5 * lam * (lean[0] * (1 - f) + lean[1] * f) * min(1.0, t * 2.5)
            dr = lin(drift) * ease
            # drift moves the fold sideways (x), not its phase: a phase shift slid the crests out of
            # the fast-x (round) part of _round_f and pinched them at the hem
            ph = 2 * math.pi * u
            y = y_rod - A * a * (_fold_shape(ph) + .10 * math.sin(2 * ph + .7))
            # secondary drape wave (incommensurate with the pleats) growing toward the hem
            y -= A * .16 * ease * math.sin(2 * math.pi * w2_f * u + w2_ph + 2.1 * t)
            y -= bow * math.sin(math.pi * i / cols) * ease
            y -= 1.2 * low * low                    # hem kicks out from the wall
            x = x0 + (knots[k] + _round_f(f) * pitches[k] + dr) * lam + sw * .6
            if i and x < x_prev + .04:
                x = x_prev + .04                  # a row always advances: the sheet cannot fold over
            x_prev = x
            # r5 (sawtooth hem): the hem is cut and sewn straight; it no longer dips under each
            # fold. Only a faint, panel-wide settle (<= 3 mm) remains.
            zz = z - .3 * ease * math.sin(math.pi * i / cols) ** 2
            zz -= .7 * head * math.sin(math.pi * f) ** 2   # swag between clip rings
            V.append((x, y, zz))
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            F.append((a, a + 1, a + cols + 2, a + cols + 1))
    return V, F, cols, rows, N, A_top


def _trims(V, cols, rows):
    """Rolled hem (1 cm roll, tucked up so its underside is level with the cloth edge) and the
    folded heading roll the top row runs inside; centre lines smoothed so each roll keeps a larger
    radius than itself at the deepest crests (no tube turned inside out; the roll thins locally
    where a crest is tighter, see _safe_radii)."""
    HV, HF, HM = [], [], []
    hem = [V[rows * (cols + 1) + i] for i in range(0, cols + 1)]
    hem = _smooth(_densify([(x, y, z + .5) for x, y, z in hem]), 3)
    add_sweep(HV, HF, HM, 0, hem, _safe_radii(hem, .5), sides=10)
    top = _smooth(_densify([(x, y, z - .15) for x, y, z in V[:cols + 1]]), 3)
    add_sweep(HV, HF, HM, 0, top, _safe_radii(top, .5), sides=10)
    return HV, HF


def _panel(o, part, x_stack0, x_stack1, cover, p, r, y_rod, hem_side):
    """One panel gathered between x_stack0..x_stack1 (top), hanging to -drop. Returns the clip
    points (x, y, z) on the heading, one per fold, and the top pleat depth."""
    V, F, cols, rows, N, A_top = _panel_geom(x_stack0, x_stack1, cover, p, r, y_rod, hem_side)
    ob = mesh_object(o, part, V, F, [p["fabric"]], smooth=True)
    # QA34: flat-fabric UVs (metres): u = arc length along each row, v = height. Box projection put
    # a texture seam down every pleat flank; the exporter uses this layer instead (AUTHORED_UV).
    # Solidify copies it to the back face and interpolates it on the 3 mm edge.
    uvl = ob.data.uv_layers.new(name="authored_m")
    arc = []
    for j in range(rows + 1):
        row = [0.0]
        for i in range(1, cols + 1):
            row.append(row[-1] + math.dist(V[j * (cols + 1) + i - 1], V[j * (cols + 1) + i]))
        arc.append(row)
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            vi = ob.data.loops[li].vertex_index
            j, i = divmod(vi, cols + 1)
            uvl.data[li].uv = (arc[j][i] / 100, V[vi][2] / 100)
    so = ob.modifiers.new("cloth_thickness", "SOLIDIFY"); so.thickness = CLOTH_T / 100; so.offset = 0.0
    HV, HF = _trims(V, cols, rows)
    mesh_object(o, part + "_hem", HV, HF, [p["fabric"]], smooth=True)
    return [V[k * PER] for k in range(N + 1)], A_top


def _rings_into(RV, RF, cx, y_rod, cy, cz):
    """Ring (axis X) on the rod + drop wire + clip jaw across the heading at (cx, cy, cz)."""
    RM = []
    _ring_loop(RV, RF, cx, y_rod, -.9, RING_R, .4)
    jaw_z = cz - .15
    ring_bot = -.9 - RING_R + .1
    add_sweep(RV, RF, RM, 0, [(cx, y_rod, ring_bot), (cx, (y_rod + cy) / 2, (ring_bot + jaw_z) / 2 + .15),
                              (cx, cy, jaw_z + .5)], [.2, .2, .2], sides=8)
    add_sweep(RV, RF, RM, 0, [(cx, cy - .85, jaw_z), (cx, cy + .85, jaw_z)], [.55, .55], sides=12)


def straight(p):
    o = root("curtain_straight")
    r = rng(p["seed"], 1009)
    W = p["width"]; proj = p["projection"]; y_rod = -proj
    rmat = p["rod"]
    ext = 8.0                     # rod runs 8 cm past the covered width each side
    L = W + 2 * ext
    rod(o, "rod", (-L / 2, y_rod, 0), (L / 2, y_rod, 0), 1.4, 1.4, rmat, 32, .2)
    # finials: turned ball with a collar, axis along X
    fin_prof = _round([(0, 0), (1.9, 0), (1.9, .8), (1.3, 1.3), (2.6, 3.4), (2.6, 4.6), (1.4, 6.6), (0, 7.0)], .5, 3)
    for s, side in ((-1, "left"), (1, "right")):
        f = lathe(o, "finial_" + side, fin_prof, rmat, 32)
        f.location = (s * L / 2 / 100, y_rod / 100, 0); f.rotation_euler[1] = s * math.pi / 2
    # brackets: wall rose + arm + saddle under the rod
    bx = [-W / 2 - 3, W / 2 + 3] + ([0.0] if W > 240 else [])
    for i, x in enumerate(bx):
        rose = lathe(o, "bracket_rose_%d" % i, _round([(0, 0), (3.2, 0), (3.2, .6), (2.2, 1.4), (0, 1.5)], .3), rmat, 32)
        rose.location = (x / 100, 0, -1.5 / 100); rose.rotation_euler[0] = math.pi / 2
        rod(o, "bracket_arm_%d" % i, (x, -1.2, -1.5), (x, y_rod - .8, -1.5), .7, .7, rmat, 16, .2)
        rod(o, "bracket_cup_%d" % i, (x, y_rod, -3.0), (x, y_rod, -1.2), 1.3, 1.8, rmat, 24, .3)
    # panels
    op = p["open"] / 100.0 * 0.9 / 0.9
    panels = []
    if p["panels"] == "pair":
        half = W / 2 + 3.0                              # 3 cm centre overlap when closed
        for s in (-1, 1):
            stack = max(half * (1 - op), half * p["fullness"] * .12)
            if s < 0:panels.append(("panel_left", -W / 2, -W / 2 + stack, half, 1))
            else:panels.append(("panel_right", W / 2 - stack, W / 2, half, -1))
    else:
        side = p["panels"]
        stack = max(W * (1 - op), W * p["fullness"] * .12)
        if side == "single_left":panels.append(("panel", -W / 2, -W / 2 + stack, W, 1))
        else:panels.append(("panel", W / 2 - stack, W / 2, W, -1))
    RV, RF, RM = [], [], []
    depth = 0.0; coverage = []
    for name, a, b, cover, hs in panels:
        clips, A = _panel(o, name, a, b, cover, p, r, y_rod, hs)
        depth = max(depth, A); coverage.append([round(a, 2), round(b, 2)])
        for cx, cy, cz in clips:
            # 2026-11-17 r3 (attachment hard to read; the old hook ended in mid air when the cloth
            # top sat off the rod line): ring around the rod, a drop wire from the ring to a clip
            # whose jaw grips the heading roll at the real cloth position
            _rings_into(RV, RF, cx, y_rod, cy, cz)
    mesh_object(o, "rings", RV, RF, [rmat], smooth=True)
    set_dynamic(o, window_coverage_x_cm=coverage, pleat_depth_cm=round(depth, 2),
                hem_above_floor_hint_cm=1.5, rod_length_cm=round(L + 14, 2))
    return o


def install(register):
    params = {
        "width": number("width", 200, 80, 400, "Covered width (window width + 15-25 cm each side); the rod runs 8 cm further plus finials"),
        "drop": number("drop", 240, 120, 300, "Rod centre to hem"),
        "open": {"type": "number", "default": 40, "minimum": 0, "maximum": 90, "description": "How far the curtain is pulled open, % of travel (0 closed, 90 fully stacked)", "unit": "unitless"},
        "fullness": {"type": "number", "default": 2.0, "minimum": 1.4, "maximum": 2.6, "description": "Flat fabric width / covered width (ripple fullness)", "unit": "unitless"},
        "panels": choice("pair", ["pair", "single_left", "single_right"], "Two panels meeting in the middle, or one panel stacking to the left / right"),
        "fabric": choice("linen_oat", FABRICS, "Curtain fabric"),
        "rod": choice("brass", ["brass", "metal_dark", "oak", "walnut"], "Rod, brackets, finials and rings"),
        "projection": number("projection", 12, 8, 20, "Rod centre distance from the wall"),
        "seed": {"type": "integer", "default": 5, "minimum": 0, "maximum": 9999, "description": "Pleat irregularity seed", "unit": "unitless"},
    }
    register("curtain", "straight", straight, params,
             {"bbox_cm": {"min": [-115, -21.62, -240.3], "max": [115, 0, 3.5], "size": [230, 21.62, 243.8]}, "mount": "wall",
              "clearance_cm": {"front": 10, "stack_side": 0}, "support_surfaces": [], "role": "textile",
              "mount_height_cm": {"origin_above_floor": "drop + 1.5", "above_window_head": [10, 15]},
              "description": "Rod-hung straight curtain: brackets, finials, rings, one or two softly draped ripple-fold panels with clip rings, folded heading and rolled hem; width, drop and open amount adjustable. Origin = rod centre line on the wall face; hangs to -Z on the -Y side."},
             [{"relation": "window", "description": "Centred on a window: width = window width + 30-50 cm, origin 10-15 cm above the window head (or just below the ceiling), hem 1-2 cm above the floor (drop = origin height - 1.5)", "room_functions": ["living", "bedroom", "dining", "multi_use", "attic_study"]},
              {"relation": "wall", "description": "Keep furniture >= projection + pleat depth (metadata pleat_depth_cm) from the wall under the curtain; open panels stack beside the window, not across it"}],
             catalog_label_params=["width", "drop", "open", "panels"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_pleated(params):
    return _group05_create(364, params)
