"""Table linen: fitted_drop (a cloth sized to a table top that falls over the edge) and runner.

Both are HOST items (mount: host, metadata.attach targets "table"): origin = centre of the table
top SURFACE (z=0 is the wood); the cloth lies on it (top face at z = thickness) and hangs to -Z
over the edge. Place the item at the table's support-surface centre; the layout engine sizes the
cloth from the table footprint (table_width / table_depth / shape) - see metadata.attach.

fitted_drop: one closed cloth shell (real ~3 mm thickness, underside follows a 1 cm rounded table
edge), a skirt with gravity folds whose amplitude grows toward the hem (seeded, continuous around
the table), deeper cascades at the corners of a rectangular cloth (the corners hang lower), a
rolled hem with a stitched ridge, optional gathered ruffle at the bottom.
runner: soft slub-woven band (relaxed ripples, raised saddle-stitched hems) lying along X over the
centre of the table, rolling over both short ends into softly folded hangs; optional tassel fringe. Approximate shapes (not a cloth simulation). Deterministic.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._festive import strip, lathe_into, sphere_profile
from interior_engine.catalog.items._tabletop import contour, contour_lathe, flat_planar

FABRICS = ["linen", "linen_oat", "cotton_white", "sofa_fabric", "fabric_clay"]
T = .3          # cloth thickness (double-hemmed linen, cm)
R = .6          # cloth roll radius over the table edge (cm)
EASE = .4       # cloth outline sits this far outside the table edge (covers square corners)


def fitted_drop(p):
    o = root("tablecloth_fitted_drop")
    r = rng(p["seed"], 211)
    rnd = p["shape"] == "round"
    W = p["table_width"]; D = W if rnd else p["table_depth"]
    drop = p["drop"]; ruffle = p["edge"] == "ruffle"
    out, total = contour(W + 2 * EASE, D + 2 * EASE, (W / 2 + EASE) if rnd else 1.2, .8 if ruffle else 1.2)
    # skirt depth samples (z below the table top, both layers use the same list)
    m = max(8, int(drop / 2.2))
    zs = [-(R + (drop - R) * (j / m) ** 1.0) for j in range(1, m + 1)]
    sec = []
    sec.append((-R, 0))
    for k in range(1, 6):
        a = math.pi / 2 * k / 6
        sec.append((-R + R * math.sin(a), -R + R * math.cos(a)))
    sec.append((0, -R))
    sec += [(0, z) for z in zs]                                   # inner face going down
    sec += [(T * .5, -drop - T * .45)]                            # rolled hem
    outer = [(T, z) for z in reversed(zs)]
    # stitched hem ridge 2.5 cm above the hem (or at the ruffle seam)
    seam_z = -drop + (8.0 if ruffle else 2.5)
    outer = [(d + (.07 if abs(z - seam_z) < (drop - R) / m * .55 else 0), z) for d, z in outer]
    sec += outer + [(T, -R)]
    for k in range(1, 6):
        a = math.pi / 2 * (6 - k) / 6
        sec.append((-R + (R + T) * math.sin(a), -R + (R + T) * math.cos(a)))
    sec.append((-R, T))
    # folds: integer numbers of waves around the closed outline, seeded phases
    waves = []
    for wl, amp in ((26, .6), (14, .32), (41, .3)):
        n = max(3, round(total / wl)); waves.append((n, amp, r.uniform(0, 2 * math.pi)))
    if ruffle:
        nrf = max(12, round(total / 4.6))
    fold = p["fold"]
    # corner centres (arc length) of a rectangle: the cloth corners hang lower and fold deeper
    corners = []
    if not rnd:
        rc = 1.2; hx, hy = W / 2 + EASE - rc, D / 2 + EASE - rc; q = math.pi / 2 * rc
        s0 = hy
        corners = [s0 + q / 2, s0 + q + 2 * hx + q / 2, s0 + 2 * q + 2 * hx + 2 * hy + q / 2, s0 + 3 * q + 4 * hx + 2 * hy + q / 2]

    def cfac(sk):
        best = 0.0
        for c in corners:
            dd = min(abs(sk - c), total - abs(sk - c))
            best = max(best, math.exp(-(dd / max(6.0, drop * .9)) ** 2))
        return best

    cf = [cfac(sk) for _, _, sk in out]
    fval = [sum(a * math.sin(2 * math.pi * n * sk / total + ph) for n, a, ph in waves) for _, _, sk in out]

    def warp(k, i, q):
        z = q.z
        if z >= -R + 1e-6:
            return q
        u = min(1.0, (-z - R) / max(1.0, drop - R))
        nrm = out[k][1]
        disp = fold * u ** 1.4 * fval[k] * (1 + 1.1 * cf[k]) + fold * .9 * cf[k] * u ** 1.2
        zz = -R + (z + R) * (1 + .28 * cf[k])
        if ruffle:
            ur = max(0.0, (u * (drop - R) - (drop - R - 8.0)) / 8.0)
            if ur > 0:
                disp += ur ** .8 * (1.1 * math.sin(2 * math.pi * nrf * out[k][2] / total) + 1.6)
        return Vector((q.x + nrm.x * disp, q.y + nrm.y * disp, zz))

    V, F, FM = [], [], []
    contour_lathe(V, F, FM, 0, out, sec, warp=warp, ngon=True)
    flat_planar(mesh_object(o, "cloth", V, F, [p["fabric"]], FM))
    top = T
    set_dynamic(o, support_surfaces=[{"name": "cloth_top", "max_load_kg": 40, "surface_height_cm": top, "kind": "top",
                                      "size_cm": [round(W - 2 * R, 1), round(D - 2 * R, 1)], "center_cm": [0, 0, top]}],
                decor=decor_meta(o, "table_linen", "round" if rnd else "rect", "surface", 0))
    return o


RUN_R = 1.8      # runner roll radius over the table end (a soft woven band, not a creased board)
RUN_EASE = 1.0   # the hang stands this far off the table end so the roll clears the table edge
RUN_THREAD = {"linen": "sofa_fabric", "linen_oat": "sofa_fabric", "cotton_white": "sofa_fabric",
              "sofa_fabric": "linen", "fabric_clay": "linen"}     # saddle-stitch thread per fabric


def _runner_path(L, drop):
    """Centre line of the runner in the XZ plane (cm): hem -> up the hanging end -> roll over the
    table end -> along the top -> mirrored. ~1.2 cm steps (fine enough for the woven relief)."""
    hx = L / 2 + RUN_EASE
    rr = RUN_R + T / 2
    path = []
    if drop >= 1.5:
        hang = max(.3, drop - RUN_R)            # a very short drop still ends below the roll
        nh = max(8, int(round(hang / 1.2)))
        for j in range(nh, 0, -1):
            path.append(Vector((-(hx + T / 2), 0, -RUN_R - hang * j / nh)))
        for k in range(0, 9):
            a = math.pi / 2 * (1 - k / 8)
            path.append(Vector((-hx + RUN_R - rr * math.sin(a), 0, -RUN_R + rr * math.cos(a))))
    else:
        path.append(Vector((-hx + 3 + RUN_EASE, 0, T / 2)))
    n = max(4, int(L / 1.2))
    x0 = path[-1].x
    x1 = -x0
    for k in range(1, n):
        path.append(Vector((x0 + (x1 - x0) * k / n, 0, T / 2)))
    path += [Vector((-q.x, 0, q.z)) for q in reversed(path[:len(path) - n + 1])]
    return path


def _run_hash(i, salt):
    v = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return v - math.floor(v)


def _run_slub(s, y, salt=3.7):
    """Relief of an irregular plain weave in [0, ~1.3] (s = length along the runner, y = across):
    slubs (thicker stretches of yarn) on gently wandering lengthwise rows 1.6 cm apart, on about
    half of the rows, each with its own strength, fading in and out; fewer, weaker cross slubs."""
    def one(a, b, pitch, k):
        t = b / pitch + .3 * math.sin(a * .04 + k)
        row = math.floor(t)
        h = _run_hash(row, k)
        strength = max(0.0, h - .4) / .6
        if strength <= 0:
            return 0.0
        along = max(0.0, math.sin(a * (.12 + .16 * _run_hash(row, k + 3.1)) + 6.283 * _run_hash(row, k + 7.7)))
        return strength * math.sin(math.pi * (t - row)) ** 2 * along
    return one(s, y, 1.6, salt) + .45 * one(y, s, 3.6, salt + 11.0)


def runner(p):
    """The runner is a soft woven band. On the table it lies with low, lifted relaxation ripples
    and double-turned hems along both long edges; over each table end it rolls into a hang.
    2026-11-17 review r5 (flat cloth with no weave or hem stitching; stiff boxy end drape; thin
    sparse fringe):
    - woven relief: irregular lengthwise slubs (0.6 mm) on a ~0.5 x 1.2 cm mesh;
    - hems that read: the double-turned hem is a raised 1.6 cm band on both long edges and a
      3 cm band above each fringe, with a stitch groove and a contrast saddle stitch (thread
      dashes 0.9 cm long every 1.6 cm) sewn along it;
    - softer ends: the cloth rolls over the table end on a 1.8 cm radius and hangs in three
      uneven gravity folds that start under the roll and open to ~2 cm at the hem, the side
      edges curling in slightly;
    - full fringe: tassels every 0.8 cm, five plied strands each (3 mm), 6.5 cm long.
    The item is a host item (origin = table-top surface); it is modelled as it lies on a table."""
    o = root("tablecloth_runner")
    L, wd, drop = p["table_length"], p["width"], p["drop"]
    hanging_end = drop >= 1.5
    path = _runner_path(L, drop)
    npth = len(path)
    V, F, FM = [], [], []
    across = max(48, min(96, int(round(wd / .49))))
    span = max(.3, drop - RUN_R)
    # arc length and outward normal (in the XZ plane) of every path point
    arc = [0.0]
    for i in range(1, npth):
        arc.append(arc[-1] + (path[i] - path[i - 1]).length)
    total = arc[-1]
    nrm = []
    for i in range(npth):
        t = (path[min(i + 1, npth - 1)] - path[max(i - 1, 0)]).normalized()
        nrm.append(Vector((-t.z, 0, t.x)))

    def smooth(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

    rows = []
    for i, q in enumerate(path):
        hanging = q.z < -RUN_R
        u = min(1.0, max(0.0, (-q.z - RUN_R) / span)) if hanging else 0.0
        sgn = -1 if q.x < 0 else 1
        d_end = min(arc[i], total - arc[i]) if hanging_end else 1e9      # cm from the nearer end hem
        row = []
        for j in range(across + 1):
            v = j / across - .5                      # -.5 .. .5 across the width
            y = wd * v
            x, z = q.x, q.z
            if hanging:
                # gravity folds (uneven, different at the two ends) opening toward the hem
                fold = (.62 * math.sin(2 * math.pi * 1.5 * v + .9 * sgn) + .28 * math.sin(2 * math.pi * 2.6 * v + 1.8 + .6 * sgn)
                        + .16 * math.sin(2 * math.pi * 4.1 * v + 2.9 * sgn))
                curl = (2 * abs(v)) ** 4                                 # side edges curl in toward the table
                x += sgn * (u ** 1.5 * .03 * drop + u ** 1.15 * fold * (.55 + .07 * drop) - u * curl * (.3 + .03 * drop))
                y *= 1 - .035 * u ** 1.3                                 # the hang gathers a little narrower
            elif abs(q.z - T / 2) < 1e-6:
                # relaxation ripples: lifted only (the underside never dips into the table)
                rip = .5 + .5 * math.sin(q.x * .085 + 1.7 * math.sin(y * .11) + .6)
                z += .22 * rip * rip * (1 - (2 * abs(v)) ** 6 * .5)
            # woven relief, raised hem bands and stitch grooves, along the cloth normal
            e = wd * (.5 - abs(v))                                       # cm from the long edge
            band = smooth((2.0 - e) / .4)
            groove = math.exp(-((e - 1.2) / .22) ** 2)
            if hanging_end:
                band = max(band, smooth((3.4 - d_end) / .4))
                groove = max(groove, math.exp(-((d_end - 2.6) / .3) ** 2))
            disp = .12 * band - .06 * groove + .06 * _run_slub(arc[i], wd * v)
            x += nrm[i].x * disp; z += nrm[i].z * disp
            row.append(len(V)); V.append((x, y, z))
        rows.append(row)
    for i in range(npth - 1):
        for j in range(across):
            a = i * (across + 1) + j
            b = a + across + 1
            F.append((a, b, b + 1, a + 1)); FM.append(0)
    runner_obj = mesh_object(o, "runner", V, F, [p["fabric"]], FM)
    thickness = runner_obj.modifiers.new("woven_fabric_thickness", "SOLIDIFY")
    thickness.thickness = T / 100; thickness.offset = 0.0
    # hem rolls: both long edges (double-turned, 2.2 mm), and the two short ends (2.6 mm)
    HV, HF, HM = [], [], []
    for j, inward in ((0, 1), (across, -1)):
        pts = [Vector(V[r[j]]) + Vector((0, inward * .12, .08)) for r in rows]   # underside stays on the table
        add_sweep(HV, HF, HM, 0, pts, [.22] * len(pts), 8)
    hem_pts = {}
    if hanging_end:
        for sgn, r in ((-1, rows[0]), (1, rows[-1])):
            pts = [Vector(V[k]) for k in r]
            hem_pts[sgn] = pts
            add_sweep(HV, HF, HM, 0, [q + Vector((0, 0, .1)) for q in pts], [.26] * len(pts), 8)
    mesh_object(o, "hems", HV, HF, [p["fabric"]], HM)

    # contrast saddle stitch along the hems: thread dashes lying on the cloth surface
    def surf(fi, fj):
        """Point on the upper cloth surface at fractional (row, column), lifted to the thread."""
        i0 = max(0, min(npth - 2, int(fi))); a = fi - i0
        j0 = max(0, min(across - 1, int(fj))); b = fj - j0
        p00, p01 = Vector(V[rows[i0][j0]]), Vector(V[rows[i0][j0 + 1]])
        p10, p11 = Vector(V[rows[i0 + 1][j0]]), Vector(V[rows[i0 + 1][j0 + 1]])
        pt = (p00 * (1 - b) + p01 * b) * (1 - a) + (p10 * (1 - b) + p11 * b) * a
        n = (nrm[i0] * (1 - a) + nrm[i0 + 1] * a).normalized()
        return pt + n * (T / 2 + .03)

    def row_at(s):
        """Fractional row index at arc length s."""
        lo, hi = 0, npth - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if arc[mid] <= s:lo = mid
            else:hi = mid
        return lo + (s - arc[lo]) / max(1e-9, arc[hi] - arc[lo])

    SV, SF, SM = [], [], []
    cell = wd / across
    s0, s1 = (3.6, total - 3.6) if hanging_end else (1.4, total - 1.4)
    for fj in (1.2 / cell, across - 1.2 / cell):
        k = 0
        while s0 + 1.6 * k + .9 <= s1:
            a0 = s0 + 1.6 * k
            add_sweep(SV, SF, SM, 0, [surf(row_at(a0 + .45 * m), fj) for m in range(3)], [.1] * 3, 5)
            k += 1
    if hanging_end:
        nd = max(3, int((wd - 3.4) / 1.6))
        for s_line in (2.6, total - 2.6):
            fi = row_at(s_line)
            for k in range(nd):
                y0 = -wd / 2 + 1.7 + (wd - 3.4 - .9) * k / (nd - 1)
                add_sweep(SV, SF, SM, 0, [surf(fi, (y0 + .45 * m + wd / 2) / cell) for m in range(3)], [.1] * 3, 5)
    mesh_object(o, "hem_stitch", SV, SF, [RUN_THREAD[p["fabric"]]], SM)

    if p["end"] == "fringe":
        V, F, FM = [], [], []
        r = rng(7, 223)
        pitch = .8 if hanging_end else 1.2
        cnt = max(4, int((wd - 1.2) / pitch) + 1)
        for sgn in (-1, 1):
            e = path[0] if sgn < 0 else path[-1]
            for i in range(cnt):
                t = i / (cnt - 1)
                ln = (6.5 if hanging_end else 5.0) + r.uniform(-.4, .4)
                lean = r.uniform(-.2, .2)
                if hanging_end:
                    hp = hem_pts[sgn]
                    fpos = t * (len(hp) - 1); i0 = min(len(hp) - 2, int(fpos)); ff = fpos - i0
                    h0 = hp[i0].lerp(hp[i0 + 1], ff)
                    lim = abs(hp[0].y) - .6
                    if abs(h0.y) > lim:
                        h0 = Vector((h0.x, math.copysign(lim, h0.y), h0.z))
                    knot = h0 + Vector((0, 0, -.7))
                    lathe_into(V, F, FM, 0, sphere_profile(.4, 6, 0), knot - Vector((0, 0, .4)), 10)
                    for k in range(5):
                        ang = 2 * math.pi * k / 5 + .6 * i
                        dy, dx = .17 * math.cos(ang), .13 * math.sin(ang)
                        tw = .08 * math.sin(i * 1.7 + k * 2.1)
                        pts = [h0 + Vector((dx * .4, dy * .4, .05)),
                               knot + Vector((dx * .8, dy * .7, -.2)),
                               knot + Vector((dx * 1.3 + sgn * .08 + tw, dy * 1.4 + lean * .4, -ln * .5)),
                               knot + Vector((dx * 1.7 + sgn * .15 + tw, dy * 1.9 + lean, -ln))]
                        add_sweep(V, F, FM, 0, pts, [.15, .16, .15, .13], 6)
                else:
                    y = -wd / 2 + .8 + (wd - 1.6) * t
                    base = Vector((e.x, y, T / 2))
                    knot = Vector((base.x + sgn * .7, y, .33))
                    ln = min(ln, 2.2)            # stays on the table top (ends 3 cm inside the edge)
                    lathe_into(V, F, FM, 0, sphere_profile(.3, 6, 0), knot - Vector((0, 0, .3)), 10)
                    for k, dy in enumerate((-.2, .2, 0)):
                        pts = [base + Vector((-sgn * .3, dy * .5, 0)), knot + Vector((0, dy * .6, 0)),
                               knot + Vector((sgn * ln * .5, dy * 1.1 + lean * .5, -.12)),
                               knot + Vector((sgn * ln, dy * 1.5 + lean, -.2))]
                        pts = [Vector((q.x, q.y, max(.14, q.z))) for q in pts]
                        add_sweep(V, F, FM, 0, pts, [.15, .15, .14, .13], 6)
        mesh_object(o, "fringe", V, F, [p["fabric"]], FM)
    set_dynamic(o, support_surfaces=[{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": T, "kind": "top",
                                      "size_cm": [round(L - 2 * R, 1), round(wd, 1)], "center_cm": [0, 0, T]}],
                decor=decor_meta(o, "table_linen", "rect", "surface", 0))
    return o


def install(register):
    seed = {"type": "integer", "default": 4, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed (fold phases)"}
    attach_rule = {"relation": "attach_to", "description": "Depends on a table: placed at the table's table_top support-surface centre, same yaw; size it from the table (table_width / table_depth / shape = the table's top). Never placed on its own or on the floor",
                   "room_functions": ["dining", "living", "multi_use", "kitchen"]}
    register("tablecloth", "fitted_drop", fitted_drop, {
        "shape": choice("rect", ["rect", "round"], "Shape of the table top it is cut for"),
        "table_width": number("table_width", 160, 60, 240, "Table top width X (diameter when round)"),
        "table_depth": number("table_depth", 84, 50, 120, "Table top depth Y (ignored when round)"),
        "drop": number("drop", 25, 8, 60, "Overhang hanging below the table top edge (corners of a rect cloth hang ~28% lower)"),
        "fabric": choice("linen", FABRICS, "Cloth: linen, oat linen, white cotton, sage, clay"),
        "fold": number("fold", 1.8, .4, 4, "Gravity-fold amplitude at the hem"),
        "edge": choice("hem", ["hem", "ruffle"], "Plain rolled hem or a gathered 8 cm ruffle at the bottom"),
        "seed": seed},
        {"bbox_cm": {"min": [-84, -46, -32], "max": [84, 46, .3], "size": [168, 92, 32]}, "mount": "host",
         "clearance_cm": {"floor_min": 15}, "role": "decor",
         "support_surfaces": [{"name": "cloth_top", "max_load_kg": 40, "surface_height_cm": .3, "kind": "top", "size_cm": [158, 82], "center_cm": [0, 0, .3]}],
         "attach": {"targets": ["table"], "extend_cm": {"left": 25, "right": 25, "front": 25, "back": 25},
                    "size_rule": "table_width/table_depth = the table top; drop = overhang on every side; keep >= 15 cm above the floor and above chair seats"},
         "description": "Tablecloth cut to a table top (rect or round) falling over the edge with gravity folds, lower cascading corners, rolled hem; optional ruffle. Origin = table-top surface centre; items standing on the table move up by 0.3 cm.",
         "decor": {"category": "table_linen", "footprint_cm": [168, 92], "footprint_area_cm2": 15456, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [168, 92]}},
        [attach_rule, {"relation": "on_top", "description": "Everything on the table (place settings, cake, candles, trays) stands on cloth_top; the cloth does not count as a decor group and does not reduce the free table area"}],
        catalog_label_params=["shape", "drop", "edge"])
    register("tablecloth", "runner", runner, {
        "table_length": number("table_length", 160, 60, 240, "Length of the table along the runner (X)"),
        "width": number("width", 35, 25, 50, "Runner width"),
        "drop": number("drop", 20, 0, 40, "Overhang below the table top at each end (0 = lies flat, ends 3 cm inside the edge)"),
        "fabric": choice("sofa_fabric", FABRICS, "Fabric: linen, oat linen, white cotton, sage, clay"),
        "end": choice("fringe", ["fringe", "hem"], "Knotted fringe or plain hem at both ends")},
        {"bbox_cm": {"min": [-83.91, -17.6, -27.6], "max": [83.86, 17.6, .69], "size": [167.77, 35.2, 28.29]}, "mount": "host",
         "clearance_cm": {"floor_min": 20}, "role": "decor",
         "support_surfaces": [{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": .3, "kind": "top", "size_cm": [158, 35], "center_cm": [0, 0, .3]}],
         "attach": {"targets": ["table", "sideboard", "coffee_table"], "extend_cm": {"left": 20, "right": 20},
                    "size_rule": "runs along the long axis of the table, centred; table_length = table length; drop = overhang at each end"},
         "description": "Soft slub-woven table runner along the centre of a table: relaxed ripples, raised saddle-stitched hems, rolls over both short ends into softly folded hangs with a full knotted tassel fringe. Origin = table-top surface centre, long axis = X.",
         "decor": {"category": "table_linen", "footprint_cm": [167.77, 35.2], "footprint_area_cm2": 5905.5, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [167.77, 35.2]}},
        [dict(attach_rule, description="Depends on a table (or sideboard / coffee table): centred on the top along its long axis, same yaw; can lie on top of a tablecloth (raise by the cloth thickness)"),
         {"relation": "on_top", "description": "Centrepiece (flowers, candles, tray) stands on the runner; place settings stay beside it"}],
        catalog_label_params=["table_length", "width", "end"])
