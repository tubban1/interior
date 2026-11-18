"""Table linen: fitted_drop (a cloth sized to a table top that falls over the edge) and runner.

Both are HOST items (mount: host, metadata.attach targets "table"): origin = centre of the table
top SURFACE (z=0 is the wood); the cloth lies on it (top face at z = thickness) and hangs to -Z
over the edge. Place the item at the table's support-surface centre; the layout engine sizes the
cloth from the table footprint (table_width / table_depth / shape) - see metadata.attach.

fitted_drop: one closed cloth shell (real ~3 mm thickness, underside follows a 1 cm rounded table
edge), a skirt with gravity folds whose amplitude grows toward the hem (seeded, continuous around
the table), deeper cascades at the corners of a rectangular cloth (the corners hang lower), a
rolled hem with a stitched ridge, optional gathered ruffle at the bottom.
runner: soft rib-woven band (storage creases, relaxed ripples, plain raised hems) lying along X over
the centre of the table, rolling over both short ends into softly folded hangs; optional dense yarn
fringe. Approximate shapes (not a cloth simulation). Deterministic.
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


RUN_RIB = .16    # height of the woven ribs (cm)
RUN_T = .5       # runner cloth thickness: a chunky rib-woven table runner (cm)
# r9: runner-only cloth tones (dark thread, light thread) for the weave fabrics
# r12: low-contrast thread pairs (the r9 high-contrast, 3.5x coarser pairs baked to a gingham
# check that moired at catalogue distance); the stock thread pitch is kept.
RUN_TONES = {"sofa_fabric": ("#7A8B6F", "#9AA98D"), "linen": ("#B9A688", "#D3C3A8"), "linen_oat": ("#BBA98C", "#D5C6AD"),
             "fabric_clay": ("#A7654F", "#C08470")}


def _runner_fabric(fabric):
    """Runner-only named variant "Interior/runner_cloth_<fabric>" of a weave fabric (same warp /
    weft graph, stock thread pitch and bake path; pbr.py, the fitted cloth and every other user
    of the fabric are untouched). 2026-11-18 r12 (review r11: the r9 coarse high-contrast
    variant read as a moire-ing gingham): an even, low-contrast two-tone of the fabric colour
    with a soft thread bump, so the runner reads as one solid woven cloth. Fabrics without a
    thread graph (cotton_white) are used as they are."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    if fabric not in RUN_TONES:
        return create(fabric)
    name = "Interior/runner_cloth_" + fabric
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create(fabric).copy(); m.name = name
    nodes = list(m.node_tree.nodes)
    cr = next((nd for nd in nodes if nd.type == "VALTORGB"), None)
    dark, light = RUN_TONES[fabric]
    if cr is not None:
        cr.color_ramp.elements[0].color = rgba(dark)
        cr.color_ramp.elements[-1].color = rgba(light)
        m.diffuse_color = tuple((a + b) / 2 for a, b in zip(rgba(dark)[:3], rgba(light)[:3])) + (1.0,)
    bump = next((nd for nd in nodes if nd.type == "BUMP"), None)
    if bump is not None:
        bump.inputs["Strength"].default_value = .5
        bump.inputs["Distance"].default_value = .0003
    return m


def _run_hash(i, salt):
    v = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return v - math.floor(v)


def _run_smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _runner_rows(L, drop, T=T):
    """Centre line of the runner in the XZ plane (cm), from the -X hem to the +X hem, mirror
    symmetric: hem -> up the hanging end -> a long soft roll over the table end -> along the top.
    Returns (rows, xe); a row is (x, z, nx, nz, on_top, u): outward cloth normal, and u = 0 where
    the roll leaves the table .. 1 at the hem (0 on the table)."""
    zt = T / 2
    half = []                                  # centre -> +X hem: (x, z, nx, nz, on_top, d)
    if drop >= 1.5:
        az = min(6.0, drop * .7)               # the roll is a quarter ellipse az tall, ax wide:
        ax = .64 * az                          # the cloth leaves the table before the edge and
        xe = L / 2 + .75 * ax - ax             # hangs .75 ax off it (clears the table edge)
    else:
        az = ax = 0.0
        xe = L / 2 - 3.0                       # lies flat, ends 3 cm inside the table edge
    n = max(2, int(round(xe / .8)))
    for k in range(n + 1):
        half.append((xe * k / n, zt, 0.0, 1.0, True, 0.0))
    if drop >= 1.5:
        d = 0.0; px, pz = xe, zt
        for k in range(1, 13):
            a = math.pi / 2 * k / 12
            x, z = xe + ax * math.sin(a), zt - az + az * math.cos(a)
            nx, nz = az * math.sin(a), ax * math.cos(a)
            nl = math.hypot(nx, nz)
            d += math.hypot(x - px, z - pz); px, pz = x, z
            half.append((x, z, nx / nl, nz / nl, False, d))
        hl = drop + zt - az
        nh = max(2, int(round(hl / .8)))
        for k in range(1, nh + 1):
            half.append((px, pz - hl * k / nh, 1.0, 0.0, False, d + hl * k / nh))
        dmax = d + hl
    else:
        dmax = 1.0
    half = [(x, z, nx, nz, top, d / dmax) for x, z, nx, nz, top, d in half]
    rows = [(-x, z, -nx, nz, top, u) for x, z, nx, nz, top, u in reversed(half[1:])] + half
    return rows, xe


def _run_strand(V, F, pts, radii, sides=6):
    """Round tapering yarn bundle along pts (lying roughly in an XZ plane), closed at both ends."""
    n = len(pts); base = len(V)
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        t = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        tl = math.sqrt(t[0] ** 2 + t[1] ** 2 + t[2] ** 2) or 1.0
        t = (t[0] / tl, t[1] / tl, t[2] / tl)
        s1 = (t[2], 0.0, -t[0])                                   # (0,1,0) x t
        sl = math.hypot(s1[0], s1[2]) or 1.0
        s1 = (s1[0] / sl, 0.0, s1[2] / sl)
        s2 = (t[1] * s1[2] - t[2] * s1[1], t[2] * s1[0] - t[0] * s1[2], t[0] * s1[1] - t[1] * s1[0])
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            c, sn = radii[i] * math.cos(ang), radii[i] * math.sin(ang)
            V.append((pts[i][0] + s1[0] * c + s2[0] * sn, pts[i][1] + s1[1] * c + s2[1] * sn, pts[i][2] + s1[2] * c + s2[2] * sn))
    for i in range(n - 1):
        A = base + i * sides; B = A + sides
        for k in range(sides):
            k2 = (k + 1) % sides
            F.append((A + k, A + k2, B + k2, B + k))
    c0 = len(V); V.append(tuple(pts[0])); c1 = len(V); V.append(tuple(pts[-1]))
    last = base + (n - 1) * sides
    for k in range(sides):
        k2 = (k + 1) % sides
        F.append((base + k2, base + k, c0)); F.append((last + k, last + k2, c1))


def _runner_shell(L, wd, drop, T):
    """tablecloth/runner cloth (2026-11-18 repair r12), pure maths (cm).
    Review r11: plastic-bristle fringe narrower than the cloth; a rigid bent sheet with dead
    straight 20 cm drops and a sharp roll; a high-frequency gingham weave that moired.
    Now a plain heavy table runner as a catalogue photographs it:
    - smooth top (no modelled ribs) with low, broad relaxation ripples;
    - the cloth wraps the table edge tightly (centre-line radius R + T/2 round a 0.6 cm edge)
      and then HANGS: the drop swings out a little toward the hem, carries soft gravity folds
      (two and a half irregular waves across the width, growing from nothing at the edge to
      ~1.6 cm at the hem, always outward so they never cut into the table end) and the hem
      corners hang ~0.8 cm lower than the middle; both ends are mirror images;
    - one closed shell with real thickness T.
    Returns V, F and the hem centre points of both ends [(x, y, z)] for the fringe."""
    xr = L / 2 - R                                 # roll centre (x), at z = -R
    rr = R + T / 2                                 # centre-line radius over the edge
    zt = T / 2
    hanging = drop >= 1.5
    half = []                                      # (x, z, nx, nz, kind, t): kind 0 top, 1 roll, 2 hang
    xe = xr if hanging else L / 2 - 3.0
    n = max(2, int(round(xe / .8)))
    for k in range(n + 1):
        half.append((xe * k / n, zt, 0.0, 1.0, 0, 0.0))
    if hanging:
        for k in range(1, 9):
            a_ = math.pi / 2 * k / 8
            half.append((xr + rr * math.sin(a_), -R + rr * math.cos(a_), math.sin(a_), math.cos(a_), 1, 0.0))
        hl = drop - R
        nh = max(4, int(round(hl / .7)))
        for k in range(1, nh + 1):
            half.append((xr + rr, -R - hl * k / nh, 1.0, 0.0, 2, k / nh))
    rows = [(-x, z, -nx, nz, kd, t, -1) for x, z, nx, nz, kd, t in reversed(half[1:])] +            [(x, z, nx, nz, kd, t, 1) for x, z, nx, nz, kd, t in half]
    nrow = len(rows)
    nc = max(24, int(round(wd / .7)))
    af = min(1.6, .35 + .06 * drop)                # fold depth at the hem
    flare = min(1.4, .07 * drop)                   # outward swing of the hem
    TOP, BOT = [], []
    for (qx, qz, nx, nz, kd, t, sgn) in rows:
        trow, brow = [], []
        for j in range(nc + 1):
            v = j / nc - .5
            y = wd * v
            x, z = qx, qz
            if kd == 0:
                win = max(0.0, min(1.0, (xe - abs(qx)) / 12.0))
                rip = .5 + .5 * math.sin(qx * .061 + 1.2 * math.sin(y * .09) + .6)
                z += .2 * rip * rip * win
                y += .2 * math.sin(qx * .052 + .8) * win
            elif kd == 2:
                ph = .9 if sgn > 0 else 2.3                # the two ends fold a little differently
                fold = .5 + .5 * (.75 * math.sin(2 * math.pi * 2.5 * (v + .5) + ph) + .25 * math.sin(2 * math.pi * 4.0 * (v + .5) + 2 * ph))
                x += sgn * (flare * t * t + af * t ** 1.5 * fold)
                z -= .8 * t * (2 * abs(v)) ** 4      # corners hang a little lower
            trow.append((x + nx * T / 2, y, z + nz * T / 2))
            brow.append((x - nx * T / 2, y, z - nz * T / 2))
        TOP.append(trow); BOT.append(brow)
    V, F = [], []
    w1 = nc + 1
    for grid in (TOP, BOT):
        for row in grid:
            V.extend(row)
    B0 = nrow * w1
    for i in range(nrow - 1):
        for j in range(nc):
            a_ = i * w1 + j; b_ = a_ + w1
            F.append((a_, b_, b_ + 1, a_ + 1))
            F.append((B0 + a_, B0 + a_ + 1, B0 + b_ + 1, B0 + b_))
    ring = [i * w1 for i in range(nrow)] + [(nrow - 1) * w1 + j for j in range(1, w1)] +            [i * w1 + nc for i in range(nrow - 2, -1, -1)] + [j for j in range(nc - 1, 0, -1)]
    for k in range(len(ring)):
        a_, b_ = ring[k], ring[(k + 1) % len(ring)]
        F.append((b_, a_, B0 + a_, B0 + b_))
    hems = []
    for irow in (0, nrow - 1):
        hems.append([((p[0] + q[0]) / 2, p[1], (p[2] + q[2]) / 2) for p, q in zip(TOP[irow], BOT[irow])])
    return V, F, hems, hanging


def _runner_fringe(hems, wd, hanging, T):
    """Fine thread fringe across the FULL hem width (r12): a 1.4 mm twisted thread every ~4.5 mm,
    rooted 0.3 cm up inside the hem at the hem's own points (so it follows the cloth edge and its
    folds), hanging with a little sway; lengths vary 5-6.5 cm. Flat-lying runners (drop < 1.5)
    get short threads lying on the table past the hem."""
    FV, FF = [], []
    for e, hem in enumerate(hems):
        sgn = -1 if e == 0 else 1
        nc = len(hem) - 1
        ns = max(10, int(round(wd / .45)))
        for k in range(ns):
            hsh = _run_hash(k + 101 * e, 3.7)
            f = min(nc - 1e-6, max(0.0, ((k + .5 + .35 * (hsh - .5)) / ns) * nc))
            j0 = min(nc - 1, int(f)); t = f - j0
            c = tuple(hem[j0][m] + (hem[j0 + 1][m] - hem[j0][m]) * t for m in range(3))
            if hanging:
                ln = 5.0 + 1.5 * _run_hash(k + 101 * e, 4.1)
                sw = sgn * .35 * (_run_hash(k + 101 * e, 5.3) - .3)
                jy = .25 * (_run_hash(k + 101 * e, 6.7) - .5)
                pts = [(c[0], c[1], c[2] + .3)]
                for q in range(1, 6):
                    u = q / 5
                    pts.append((c[0] + sw * u ** 1.5, c[1] + jy * u ** 2, c[2] - ln * u))
                rad = [.07, .07, .07, .068, .064, .055]
            else:
                ln = 1.7 + .5 * _run_hash(k, 4.1)
                pts = [(c[0] - sgn * .3, c[1], T / 2), (c[0] + sgn * .4, c[1], .12),
                       (c[0] + sgn * ln * .6, c[1], .1), (c[0] + sgn * ln, c[1], .1)]
                rad = [.07, .08, .08, .07]
                if sgn < 0:
                    pts = pts[::-1]; rad = rad[::-1]
            _run_strand(FV, FF, pts, rad, 6)
    return FV, FF


def runner(p):
    """Plain heavy table runner (2026-11-18 repair r12; see _runner_shell / _runner_fringe and
    _runner_fabric): a soft cloth that wraps the table ends and hangs in gentle folds, an evenly
    woven low-contrast fabric, and a fine full-width thread fringe."""
    T = RUN_T
    o = root("tablecloth_runner")
    L, wd, drop = p["table_length"], p["width"], p["drop"]
    V, F, hems, hanging = _runner_shell(L, wd, drop, T)
    cloth = _runner_fabric(p["fabric"])
    mesh_object(o, "runner", V, F, [p["fabric"]]).data.materials[0] = cloth
    if p["end"] == "fringe":
        FV, FF = _runner_fringe(hems, wd, hanging, T)
        mesh_object(o, "fringe", FV, FF, [p["fabric"]]).data.materials[0] = cloth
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
        {"bbox_cm": {"min": [-83.42, -17.7, -27.2], "max": [83.37, 17.7, .7], "size": [166.8, 35.4, 27.9]}, "mount": "host",  # r12: computed default build
         "clearance_cm": {"floor_min": 20}, "role": "decor",
         "support_surfaces": [{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": RUN_T, "kind": "top", "size_cm": [158, 35], "center_cm": [0, 0, RUN_T]}],
         "attach": {"targets": ["table", "sideboard", "coffee_table"], "extend_cm": {"left": 20, "right": 20},
                    "size_rule": "runs along the long axis of the table, centred; table_length = table length; drop = overhang at each end"},
         "description": "Heavy woven table runner along the centre of a table: an even low-contrast weave, relaxed ripples on the top, wraps both short ends and hangs in soft gravity folds, with a fine full-width thread fringe. Origin = table-top surface centre, long axis = X.",
         "decor": {"category": "table_linen", "footprint_cm": [166.8, 35.4], "footprint_area_cm2": 5904.7, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [166.8, 35.4]}},
        [dict(attach_rule, description="Depends on a table (or sideboard / coffee table): centred on the top along its long axis, same yaw; can lie on top of a tablecloth (raise by the cloth thickness)"),
         {"relation": "on_top", "description": "Centrepiece (flowers, candles, tray) stands on the runner; place settings stay beside it"}],
        catalog_label_params=["table_length", "width", "end"])
