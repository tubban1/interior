"""Curtain: `straight` - a curtain rod on two (three when long) wall brackets with finials, rings,
and one or two fabric panels with vertical ripple pleats.

Origin = centre of the rod line on the wall face: wall = plane y=0, room on -Y, z=0 is the rod
centre and the fabric hangs to z = -drop. `mount: wall`; place the origin `drop + 1.5` cm above
the floor (hem clears the floor by ~1.5 cm) or 10-15 cm above the window head.

Pleats: each panel is a sheet whose flat width = covered width x fullness. Gathered to its stack
width it forms a sine ripple whose depth is solved so the arc length matches the flat width
(fabric is conserved when the curtain is opened: the stack gets narrower and the pleats deeper).
Pleats relax and widen slightly toward the hem; seed gives each pleat its own depth and sway.
`open` = how far the curtain is pulled open (0 = closed, 90 = fully stacked). Fabric thickness
3 mm (Solidify), rolled hem. Variation only from random.Random(seed).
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


ROUND_K = .55     # crest rounding: x is re-timed so crests are wide arcs, not knife creases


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


def _panel(o, part, x_stack0, x_stack1, cover, p, r, y_rod, hem_side):
    """One panel gathered between x_stack0..x_stack1 (top), hanging to -drop."""
    drop = p["drop"]; full = p["fullness"]
    s_top = x_stack1 - x_stack0
    flat = cover * full
    N = max(3, int(round(s_top / 11.0)))             # one ripple per ~11 cm at the rod
    lam_top = s_top / N
    cap = max(1.0, min(abs(y_rod) - 3.0, 14.0))
    A_top = _solve_depth(lam_top, flat / s_top, cap)
    # hem: pleats relax and fan out ~6 % (more when the panel is stacked)
    fan = .06 + .10 * (p["open"] / 90.0)
    s_bot = s_top * (1 + fan)
    lam_bot = s_bot / N
    A_bot = _solve_depth(lam_bot, flat / s_bot, cap)
    amp = [.82 + .36 * r.random() for _ in range(N + 1)]
    sway = [r.uniform(-1, 1) for _ in range(N + 1)]
    # Pleat *spacing* varies as well as amplitude: normalized so panel width is conserved.
    pitches = [.74 + .52 * r.random() for _ in range(N)]
    factor = N / sum(pitches)
    pitches = [v * factor for v in pitches]
    knots = [0.0]
    for v in pitches:knots.append(knots[-1] + v)
    # 2026-11-11 P1 (read as rigid corrugated plates): each pleat drifts sideways a little toward
    # the hem (pleats are not plumb lines), crests are rounder than the troughs (2nd harmonic) and
    # the whole panel bows gently out of plane under its own weight.
    drift = [r.uniform(-.14, .14) for _ in range(N + 1)]
    bow = r.uniform(.8, 1.8) * (1 if r.random() < .5 else -1)
    # 2026-11-14 form QA r2 (read as rigid accordion blinds): every pleat changes depth from rod to
    # hem on its own (some open up, some close), so the folds are not identical extrusions.
    amp_hem = [.82 + .36 * r.random() for _ in range(N + 1)]
    cols = N * 14; rows = 46
    z_top, z_bot = -TOP_GAP, -drop
    # the hem edge away from the stack swings slightly (hem_side = +1 / -1: direction of the free edge)
    V = []; F = []
    for j in range(rows + 1):
        t = j / rows
        z = z_top + (z_bot - z_top) * t
        ease = t ** 1.3
        lam = lam_top + (lam_bot - lam_top) * ease
        A = A_top + (A_bot - A_top) * ease
        width = lam * N
        if hem_side > 0:x0 = x_stack0
        else:x0 = x_stack1 - width
        for i in range(cols + 1):
            u = i / cols * N
            k = min(int(u), N - 1)
            f = u - k
            a_top = amp[k] * (1 - f) + amp[k + 1] * f
            a_hem = amp_hem[k] * (1 - f) + amp_hem[k + 1] * f
            a = a_top + (a_hem - a_top) * ease
            sw = (sway[k] * (1 - f) + sway[k + 1] * f) * 1.2 * ease
            dr = (drift[k] * (1 - f) + drift[k + 1] * f) * ease
            ph = 2 * math.pi * (u + dr)
            y = y_rod - A * a * (math.sin(ph) + .18 * math.sin(2 * ph + .7)) / 1.08 + sw * .3
            y -= bow * math.sin(math.pi * i / cols) * ease
            x = x0 + (knots[k] + _round_f(f) * pitches[k]) * lam + sw * .6
            # hem dips 0-0.8 cm where pleats are deepest (cloth weight), top stays on the rings
            zz = z - .8 * ease * (.5 + .5 * math.sin(ph + 1.3)) * a
            V.append((x, y, zz))
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            F.append((a, a + 1, a + cols + 2, a + cols + 1))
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
    so = ob.modifiers.new("cloth_thickness", "SOLIDIFY"); so.thickness = .003; so.offset = 0.0
    # rolled hem along the bottom row
    HV, HF, HM = [], [], []
    hem = [V[rows * (cols + 1) + i] for i in range(0, cols + 1)]
    # visible rolled hem (0.8 cm roll), tucked up so its underside is level with the cloth edge
    hem = [(x, y, z + .4) for x, y, z in hem]
    # 2026-11-16 batch1 QA (one folded face on the left hem): at the deepest crests the pleat
    # radius (~0.4 cm) equals the 0.4 cm roll radius, so the swept tube turned inside out. Two
    # [1, 2, 1] smoothing passes (ends fixed) open the crest radius of the roll's centre line.
    for _ in range(2):
        hem = [hem[0]] + [tuple((hem[i - 1][c] + 2 * hem[i][c] + hem[i + 1][c]) / 4 for c in range(3))
                          for i in range(1, len(hem) - 1)] + [hem[-1]]
    add_sweep(HV, HF, HM, 0, hem, [.4] * len(hem), sides=10)
    mesh_object(o, part + "_hem", HV, HF, [p["fabric"]], smooth=True)
    # ring x positions: one ring per wavelength at the top edge
    xs = [x_stack0 + v * lam_top for v in knots]
    return xs, A_top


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
        xs, A = _panel(o, name, a, b, cover, p, r, y_rod, hs)
        depth = max(depth, A); coverage.append([round(a, 2), round(b, 2)])
        for x in xs:
            # ring around the rod (axis along X) + a short hook down to the fabric top
            _ring_loop(RV, RF, x, y_rod, -.9, RING_R, .32)
            RM.extend([0] * (20 * 8))
            add_sweep(RV, RF, RM, 0, [(x, y_rod, -RING_R - 1.1), (x, y_rod, -TOP_GAP - .4)], [.18, .18], sides=6)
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
             {"bbox_cm": {"min": [-115, -20, -240], "max": [115, 0, 3.5], "size": [230, 20, 243.5]}, "mount": "wall",
              "clearance_cm": {"front": 10, "stack_side": 0}, "support_surfaces": [], "role": "textile",
              "mount_height_cm": {"origin_above_floor": "drop + 1.5", "above_window_head": [10, 15]},
              "description": "Rod-hung straight curtain: brackets, finials, rings, one or two ripple-pleated panels with rolled hem; width, drop and open amount adjustable. Origin = rod centre line on the wall face; hangs to -Z on the -Y side."},
             [{"relation": "window", "description": "Centred on a window: width = window width + 30-50 cm, origin 10-15 cm above the window head (or just below the ceiling), hem 1-2 cm above the floor (drop = origin height - 1.5)", "room_functions": ["living", "bedroom", "dining", "multi_use", "attic_study"]},
              {"relation": "wall", "description": "Keep furniture >= projection + pleat depth (metadata pleat_depth_cm) from the wall under the curtain; open panels stack beside the window, not across it"}],
             catalog_label_params=["width", "drop", "open", "panels"])
