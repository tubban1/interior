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


RUN_T = .5       # runner cloth thickness: a heavy woven table runner (cm)
RUN_BEND = 1.2   # inner radius of the soft roll over the table end (cm); the drop hangs this far off the end
RUN_HEM = 1.6    # width of the double-folded hem band along every edge (cm)
RUN_HEM_UP = .32 # the hem band stands this much proud of the cloth (cm)
# r14: runner-only cloth tones (dark thread, light thread): a little more contrast than r12 so the
# weave reads, plus low-frequency slub streaks (see _runner_fabric); stock thread pitch kept.
RUN_TONES = {"sofa_fabric": ("#6F8164", "#A2B195"), "linen": ("#B09C7D", "#D6C7AC"), "linen_oat": ("#B29F82", "#D8C9B0"),
             "fabric_clay": ("#9E5D48", "#C68A75")}


def _runner_fabric(fabric, fringe=False):
    """Runner-only named variant "Interior/runner_cloth_<fabric>" (or "runner_fringe_<fabric>")
    of a weave fabric (same warp / weft graph and stock thread pitch; pbr.py, the fitted cloth and
    every other user of the fabric are untouched). r14 (review: flat, paper-like, no weave):
    medium-contrast two-tone threads, irregular slub streaks along the length and a stronger
    thread bump so the cloth reads as woven linen at catalogue distance. The fringe variant is the
    same yarn a shade deeper with no sheen (thin yarn under grazing sheen rendered grey-white);
    it also dresses the hem band so the border reads as a folded hem.
    Fabrics without a thread graph (cotton_white) are used as they are."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    if fabric not in RUN_TONES:
        return create(fabric)
    name = ("Interior/runner_fringe_" if fringe else "Interior/runner_cloth_") + fabric
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create(fabric).copy(); m.name = name
    nt = m.node_tree; nodes = list(nt.nodes)
    cr = next((nd for nd in nodes if nd.type == "VALTORGB"), None)
    dark, light = RUN_TONES[fabric]
    k = .86 if fringe else 1.0
    cd = tuple(c * k for c in rgba(dark)[:3]) + (1.0,)
    cl = tuple(c * k for c in rgba(light)[:3]) + (1.0,)
    bsdf = next((nd for nd in nodes if nd.type == "BSDF_PRINCIPLED"), None)
    if cr is not None:
        cr.color_ramp.elements[0].color = cd
        cr.color_ramp.elements[-1].color = cl
        m.diffuse_color = tuple((a + b) / 2 for a, b in zip(cd[:3], cl[:3])) + (1.0,)
        noise0 = next((nd for nd in nodes if nd.type == "TEX_NOISE"), None)
        if bsdf is not None and noise0 is not None and noise0.inputs["Vector"].links:
            # slubs: thick/thin yarn streaks ~1-3 cm long, a few mm wide, along X
            vec = noise0.inputs["Vector"].links[0].from_socket
            mp = nt.nodes.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY"
            mp.inputs[1].default_value = (6.0, 90.0, 90.0)
            nt.links.new(vec, mp.inputs[0])
            sl = nt.nodes.new("ShaderNodeTexNoise")
            sl.inputs["Scale"].default_value = 4.0
            sl.inputs["Detail"].default_value = 2.0
            nt.links.new(mp.outputs["Vector"], sl.inputs["Vector"])
            rp = nt.nodes.new("ShaderNodeMapRange")
            rp.inputs["From Min"].default_value = .35; rp.inputs["From Max"].default_value = .65
            rp.inputs["To Min"].default_value = .82; rp.inputs["To Max"].default_value = 1.12
            nt.links.new(sl.outputs["Fac"], rp.inputs["Value"])
            mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"
            mul.inputs["Fac"].default_value = 1.0
            nt.links.new(cr.outputs["Color"], mul.inputs["Color1"])
            nt.links.new(rp.outputs["Result"], mul.inputs["Color2"])
            nt.links.new(mul.outputs["Color"], bsdf.inputs["Base Color"])
    if bsdf is not None:
        if fringe:
            bsdf.inputs["Sheen Weight"].default_value = 0.0
        else:
            bsdf.inputs["Sheen Tint"].default_value = cl
    bump = next((nd for nd in nodes if nd.type == "BUMP"), None)
    if bump is not None:
        bump.inputs["Strength"].default_value = .7
        bump.inputs["Distance"].default_value = .0005
    return m


def _run_hash(i, salt):
    v = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return v - math.floor(v)


def _run_smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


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


def _runner_columns(wd):
    """Across-width sample positions (cm): an even ~0.7 cm grid plus extra columns that shape the
    rounded selvedge, the hem band and its stitch groove."""
    h = wd / 2
    special = [0.0, .1, .3, RUN_HEM - .45, RUN_HEM - .3, RUN_HEM - .15, RUN_HEM, RUN_HEM + .35]
    ys = set()
    for d in special:
        ys.add(round(-h + d, 4)); ys.add(round(h - d, 4))
    nc = max(24, int(round(wd / .7)))
    for j in range(nc + 1):
        y = -h + wd * j / nc
        if all(abs(y - s) > .12 for s in ys):
            ys.add(round(y, 4))
    return sorted(ys)


def _runner_hem(d):
    """(extra top thickness, edge rounding factor) at distance d (cm) from a cloth edge."""
    band = 1.0 - _run_smooth((d - RUN_HEM) / .35)
    groove = math.exp(-((d - (RUN_HEM - .3)) / .1) ** 2)
    up = RUN_HEM_UP * band - .09 * groove
    f = 1.0 if d >= .3 else .4 + .6 * math.sqrt(max(0.0, 1 - ((.3 - d) / .3) ** 2))
    return up, f


def _runner_shell(L, wd, drop, T):
    """tablecloth/runner cloth (2026-11-19 repair r14), pure maths (cm).
    Review r13: razor-sharp edge folds, flat paper-like top without thickness or hem, stiff
    planar drops. Now:
    - the cloth lies on the top, rolls over each table end in a soft quarter round (inner radius
      RUN_BEND, 12 segments: tangent to the top AT the edge, so the table corner never pierces
      it) and hangs RUN_BEND off the end;
    - the top carries subtle relaxation ripples, two faint storage creases and fan wrinkles
      pulled toward the ends (all lift the cloth, none cut into the table);
    - each drop flares out toward the hem and breaks into three-harmonic soft gravity folds
      (in and out, ~2.5 cm at the hem, growing from nothing at the roll), the width gathers a
      little, the hem line undulates and the corners hang lower; the two ends differ;
    - one closed shell: real thickness T measured along the true surface normal, a raised
      double-folded hem band (RUN_HEM wide, stitch groove) round all four edges and a rounded
      selvedge.
    Returns V, F, face material indices (1 = hem band and cut edges), the hem centre lines of
    both ends [[(x, y, z)]] and hanging."""
    zt = T / 2
    hanging = drop >= 1.5
    half = []                                      # (x, z, kind, t): kind 0 top, 1 roll, 2 hang
    xe = L / 2 if hanging else L / 2 - 3.0
    n = max(2, int(round(xe / .8)))
    for k in range(n + 1):
        half.append((xe * k / n, zt, 0, 0.0))
    if hanging:
        rr = RUN_BEND + zt                         # centre-line radius round (L/2, -RUN_BEND)
        for k in range(1, 13):
            a_ = math.pi / 2 * k / 12
            half.append((L / 2 + rr * math.sin(a_), -RUN_BEND + rr * math.cos(a_), 1, 0.0))
        hl = drop - RUN_BEND
        nh = max(6, int(round(hl / .6)))
        for k in range(1, nh + 1):
            half.append((L / 2 + rr, -RUN_BEND - hl * k / nh, 2, k / nh))
    # arc length from the hem along the half path (for the end hem band)
    s = [0.0]
    for k in range(1, len(half)):
        s.append(s[-1] + math.hypot(half[k][0] - half[k - 1][0], half[k][1] - half[k - 1][1]))
    send = [s[-1] - q for q in s]
    rows = [(-x, z, kd, t, -1, se) for (x, z, kd, t), se in zip(reversed(half[1:]), reversed(send[1:]))] + \
           [(x, z, kd, t, 1, se) for (x, z, kd, t), se in zip(half, send)]
    nrow = len(rows)
    ys = _runner_columns(wd)
    w1 = len(ys)
    af = min(2.6, .6 + .1 * drop)                  # fold depth at the hem
    flare = min(1.6, .08 * drop)                   # outward swing of the hem
    C = []
    for (qx, qz, kd, t, sgn, se) in rows:
        row = []
        for y0 in ys:
            v = y0 / wd
            x, y, z = qx, y0, qz
            if kd == 0:
                ax = abs(qx)
                win = _run_smooth((xe - ax) / 6.0)
                rip = .5 + .5 * math.sin(qx * .047 + .9 * math.sin(y * .11) + .6)
                crease = math.exp(-((ax - L / 6) / 1.1) ** 2) * (.75 + .25 * math.sin(y * .23 + qx))
                fan = max(0.0, math.sin(.33 * (ax * .85 + y * .55 * sgn) + 1.3)) ** 2 * math.exp(-((xe - ax - 9.0) / 6.0) ** 2)
                z += (.32 * rip * rip + .16 * crease + .28 * fan) * win
                y += .26 * math.sin(qx * .052 + .8) * win
            elif kd == 2:
                ph = .9 if sgn > 0 else 2.3        # the two ends fold differently
                u = v + .5 + .05 * t
                fold = (.6 * math.sin(2 * math.pi * 2.0 * u + ph) + .3 * math.sin(2 * math.pi * 3.3 * u + 2.1 * ph)
                        + .12 * math.sin(2 * math.pi * 5.1 * u + 3 * ph))
                x += sgn * (flare * t * t + af * t ** 1.4 * (fold + .35))
                y = y0 * (1 - .035 * t)            # folds gather the width a little
                z -= .8 * t * (2 * abs(v)) ** 4 + .35 * t * t * (1 + math.sin(2 * math.pi * 1.5 * (v + .5) + ph))
            row.append((x, y, z))
        C.append(row)
    TOP, BOT, DH = [], [], []
    for i in range(nrow):
        i0, i1 = max(0, i - 1), min(nrow - 1, i + 1)
        se = rows[i][5]
        trow, brow, drow = [], [], []
        for j in range(w1):
            j0, j1 = max(0, j - 1), min(w1 - 1, j + 1)
            dr = [C[i1][j][m] - C[i0][j][m] for m in range(3)]
            dc = [C[i][j1][m] - C[i][j0][m] for m in range(3)]
            nv = (dr[1] * dc[2] - dr[2] * dc[1], dr[2] * dc[0] - dr[0] * dc[2], dr[0] * dc[1] - dr[1] * dc[0])
            nl = math.sqrt(sum(c * c for c in nv)) or 1.0
            nv = [c / nl for c in nv]
            d = min(wd / 2 - abs(ys[j]), se)       # distance to the nearest cloth edge
            up, f = _runner_hem(d)
            drow.append(d)
            c = C[i][j]
            to, bo = (zt + up) * f, zt * f
            trow.append(tuple(c[m] + nv[m] * to for m in range(3)))
            brow.append(tuple(c[m] - nv[m] * bo for m in range(3)))
        TOP.append(trow); BOT.append(brow); DH.append(drow)
    V, F, FM = [], [], []
    for grid in (TOP, BOT):
        for row in grid:
            V.extend(row)
    B0 = nrow * w1
    nc = w1 - 1
    for i in range(nrow - 1):
        for j in range(nc):
            a_ = i * w1 + j; b_ = a_ + w1
            F.append((a_, b_, b_ + 1, a_ + 1))
            F.append((B0 + a_, B0 + a_ + 1, B0 + b_ + 1, B0 + b_))
            hem = max(DH[i][j], DH[i][j + 1], DH[i + 1][j], DH[i + 1][j + 1]) <= RUN_HEM + .01
            FM += [1 if hem else 0, 0]
    ring = [i * w1 for i in range(nrow)] + [(nrow - 1) * w1 + j for j in range(1, w1)] + \
           [i * w1 + nc for i in range(nrow - 2, -1, -1)] + [j for j in range(nc - 1, 0, -1)]
    for k in range(len(ring)):
        a_, b_ = ring[k], ring[(k + 1) % len(ring)]
        F.append((b_, a_, B0 + a_, B0 + b_)); FM.append(1)
    hems = []
    for irow in (0, nrow - 1):
        hems.append([((p[0] + q[0]) / 2, p[1], (p[2] + q[2]) / 2) for p, q in zip(TOP[irow], BOT[irow])])
    return V, F, FM, hems, hanging


def _hem_at(hem, y):
    """Interpolated hem centre point at width position y (hem sorted by y)."""
    for k in range(len(hem) - 1):
        a, b = hem[k], hem[k + 1]
        if a[1] <= y <= b[1] or k == len(hem) - 2:
            t = 0.0 if b[1] == a[1] else max(0.0, min(1.0, (y - a[1]) / (b[1] - a[1])))
            return tuple(a[m] + (b[m] - a[m]) * t for m in range(3))
    return hem[0]


def _runner_fringe(hems, wd, hanging, T):
    """Knotted tassel fringe (r14): a tassel every ~2.4 cm across the hem, each one thick yarn
    bundle of the cloth's own yarn (whipped 0.7 cm knot rooted up inside the hem band, a flared
    0.75 cm skirt 5.5-6.5 cm long) with a few loose yarns, swaying a little. Flat-lying runners (drop < 1.5) get short tassels lying on the
    table past the hem."""
    FV, FF = [], []
    for e, hem in enumerate(hems):
        sgn = -1 if e == 0 else 1
        lo, hi = hem[0][1] + .9, hem[-1][1] - .9
        nt = max(6, int(round((hi - lo) / 2.4)) + 1)
        for k in range(nt):
            key = k + 101 * e
            y = lo + (hi - lo) * k / (nt - 1)
            c = _hem_at(hem, y)
            ln = 5.5 + 1.0 * _run_hash(key, 4.1)
            if hanging:
                sw = sgn * .5 * (_run_hash(key, 5.3) - .3)
                cx, cz = c[0], c[2]
                # one thick tassel: whipped knot just below the hem, then a flared yarn skirt
                prof = [(.55, .22), (.1, .3), (-.3, .36), (-.75, .36), (-1.05, .27), (-1.35, .26),
                        (-2.2, .31), (-3.3, .36), (-4.4, .39), (-ln + .25, .38), (-ln, .2)]
                pts = [(cx + sw * max(0.0, -dz / ln) ** 1.5, c[1], cz + dz) for dz, _ in prof]
                _run_strand(FV, FF, pts, [r_ for _, r_ in prof], 10)
                for q in range(3):                 # a few loose yarns escaping the bundle
                    ang = 2 * math.pi * (q / 3 + .2 * _run_hash(key, 7 + q))
                    ox, oy = math.cos(ang), math.sin(ang)
                    lq = ln * (.9 + .12 * _run_hash(key, 9 + q))
                    pts, rad = [], []
                    for m in range(6):
                        u = m / 5
                        spread = .2 + .28 * u
                        dz = -1.4 - (lq - 1.4) * u
                        pts.append((cx + sw * (-dz / ln) ** 1.5 + ox * spread, c[1] + oy * spread, cz + dz))
                        rad.append(.12 - .03 * u)
                    _run_strand(FV, FF, pts, rad, 6)
            else:
                cx = c[0]
                _run_strand(FV, FF, [(cx - sgn * .5, c[1], .3), (cx + sgn * .3, c[1], .3), (cx + sgn * .9, c[1], .28)],
                            [.24, .3, .2], 8)
                for q in range(4):
                    oy = (q - 1.5) * .16
                    lq = 2.2 + .5 * _run_hash(key + q, 4.1)
                    pts = [(cx + sgn * (.6 + lq * m / 4), c[1] + oy * (1 + m / 4), .12) for m in range(5)]
                    if sgn < 0:
                        pts = pts[::-1]
                    _run_strand(FV, FF, pts, [.11] * 5, 6)
    return FV, FF


def runner(p):
    """Heavy woven table runner (2026-11-19 repair r14; see _runner_shell / _runner_fringe and
    _runner_fabric): a soft cloth with a raised hem that rolls round the table ends and hangs in
    soft gravity folds, a slubbed woven fabric, and knotted tassels of the same yarn."""
    T = RUN_T
    o = root("tablecloth_runner")
    L, wd, drop = p["table_length"], p["width"], p["drop"]
    V, F, FM, hems, hanging = _runner_shell(L, wd, drop, T)
    cloth, band = _runner_fabric(p["fabric"]), _runner_fabric(p["fabric"], True)
    mats = mesh_object(o, "runner", V, F, [p["fabric"], p["fabric"]], FM).data.materials
    mats[0] = cloth; mats[1] = band                # the hem band in the deeper yarn shade
    if p["end"] == "fringe":
        FV, FF = _runner_fringe(hems, wd, hanging, T)
        mesh_object(o, "fringe", FV, FF, [p["fabric"]]).data.materials[0] = band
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
        {"bbox_cm": {"min": [-87.06, -17.76, -27.36], "max": [86.87, 17.76, 1.19], "size": [173.93, 35.52, 28.55]}, "mount": "host",  # r14: computed default build
         "clearance_cm": {"floor_min": 20}, "role": "decor",
         "support_surfaces": [{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": RUN_T, "kind": "top", "size_cm": [158, 35], "center_cm": [0, 0, RUN_T]}],
         "attach": {"targets": ["table", "sideboard", "coffee_table"], "extend_cm": {"left": 20, "right": 20},
                    "size_rule": "runs along the long axis of the table, centred; table_length = table length; drop = overhang at each end"},
         "description": "Heavy woven table runner along the centre of a table: an even low-contrast weave, relaxed ripples on the top, wraps both short ends and hangs in soft gravity folds, with a fine full-width thread fringe. Origin = table-top surface centre, long axis = X.",
         "decor": {"category": "table_linen", "footprint_cm": [173.93, 35.52], "footprint_area_cm2": 6178.0, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [173.93, 35.52]}},
        [dict(attach_rule, description="Depends on a table (or sideboard / coffee table): centred on the top along its long axis, same yaw; can lie on top of a tablecloth (raise by the cloth thickness)"),
         {"relation": "on_top", "description": "Centrepiece (flowers, candles, tray) stands on the runner; place settings stay beside it"}],
        catalog_label_params=["table_length", "width", "end"])
