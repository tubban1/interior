"""活体绿篱屏：浅色实木种植槽 + 修剪成型的连续常绿绿篱。

A light oiled-ash planter trough (recessed plinth, three horizontal boards with V-joints, a
rounded rim cap and a mulched soil surface below the rim) holds a row of evergreen shrubs at the
contract plant spacing (round(width / 35 cm), at least three). Each shrub rises from a root flare in
a small soil mound as a tapered, slightly leaning trunk that forks into two or three stems; the stems
disappear into one continuous, clipped hedge body. The hedge is a dark, lumpy inner canopy (the
shadowed depth seen through gaps) carrying a dense shell of individual leaves. Every leaf is a
closed, ovate leaf blade with a pointed tip, a raised midrib, slightly curled margins and a gentle
lengthwise arch; leaves come in four greens (mature, fresh, mid and light new growth near the top),
and a few longer new shoots stand out of the clipped surface. The foliage starts a few centimetres above the rim,
so only a short growth zone of trunks shows above the soil.

All lengths are centimetres in the finished frame. They are mapped back through the contract
calibration (the fit the runtime uses for edited parameters), so the default fit and the calibrated
fit both land exactly on the contract box: the planter defines the X/Y extent and the hedge top is
scaled to touch the contract height exactly.
"""
import math
import random

PLANTER_CM = 32.0        # planter height (rim top)
RIM_CM = 2.6             # rim cap height
RIM_W_CM = 4.0           # rim cap / wall thickness seen from above
WALL_IN_CM = 0.6         # board face sits this far inside the rim cap
SOIL_DROP_CM = 4.5       # mulch surface below the rim top
CORNER_CM = 1.5          # outer corner radius of the trough
GRID_CM = 4.5            # vertex spacing along the trough (mulch relief resolution)
LEAF_TRIS = 24
LEAF_SHADES = (('deep_green', .42), ('fresh_green', .33), ('forest', .17), ('new_growth_leaf', .08))
FINISH = {
    'deep_green': ('3f6338', .52),
    'fresh_green': ('6d9150', .50),
    'forest': ('4f7346', .54),
    'new_growth_leaf': ('8fb06a', .48),
    'leaf_dark': ('263d24', .9),
    'bark': ('6e5a47', .86),
    'soil': ('4a3a2c', .95),
}


# ----------------------------------------------------------------------------- small vector helpers
def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    length = math.sqrt(dot(a, a))
    return mul(a, 1 / length) if length > 1e-12 else (0., 0., 1.)


class Part:
    """Vertices (cm) and faces of one exported object; sharp lists vertex pairs kept crisp."""

    def __init__(self, mat):
        self.mat, self.v, self.f, self.sharp, self.slot = mat, [], [], [], []

    def tri_count(self):
        return sum(len(f) - 2 for f in self.f)


# ----------------------------------------------------------------------------- planter trough
def ring(W, D, inset, z, r, nx, ny2, c, relief=None):
    """Rounded rectangle at height z, symmetric about y = 0: index k mirrors index N - k."""
    hx, hy = W / 2 - inset, D / 2 - inset
    r = max(.3, min(r, hy - .3))
    pts = []
    for i in range(ny2):
        pts.append((hx, (hy - r) * i / ny2))
    for q, (ox, oy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        a0 = q * math.pi / 2
        for k in range(c):
            a = a0 + math.pi / 2 * k / c
            pts.append((ox * (hx - r) + r * math.cos(a), oy * (hy - r) + r * math.sin(a)))
        if q == 0:
            pts += [((hx - r) - 2 * (hx - r) * i / nx, hy) for i in range(nx)]
        elif q == 1:
            pts += [(-hx, (hy - r) - 2 * (hy - r) * i / (2 * ny2)) for i in range(2 * ny2)]
        elif q == 2:
            pts += [(-(hx - r) + 2 * (hx - r) * i / nx, -hy) for i in range(nx)]
        else:
            pts += [(hx, -(hy - r) + (hy - r) * i / ny2) for i in range(ny2)]
    return [(x, y, z + (relief(x, y) if relief else 0.)) for x, y in pts]


def planter(W, D, rng, trunks):
    P = PLANTER_CM
    nx = max(8, round((W - 2 * RIM_W_CM) / GRID_CM))
    ny2 = max(3, round((D / 2 - RIM_W_CM) / GRID_CM))
    c = 4
    zr = P - RIM_CM
    zs = P - SOIL_DROP_CM
    profile = [(2.0, 0.0), (2.0, 3.0), (.95, 3.0), (WALL_IN_CM, 3.35)]
    lo, hi = 3.35, zr - .3
    joints = [lo + (hi - lo) * k / 3 for k in (1, 2)]
    for zj in joints:
        profile += [(WALL_IN_CM, zj - .32), (WALL_IN_CM + .28, zj - .1), (WALL_IN_CM + .28, zj + .1), (WALL_IN_CM, zj + .32)]
    profile += [(WALL_IN_CM, zr - .3), (WALL_IN_CM - .3, zr), (.25, zr), (0., zr + .25), (0., P - .45),
                (.13, P - .13), (.45, P), (RIM_W_CM - .45, P), (RIM_W_CM - .13, P - .13), (RIM_W_CM, P - .45)]
    wall_rings = len(profile)
    hy_in = D / 2 - RIM_W_CM
    soil_insets = [RIM_W_CM]
    step = 1.2
    while soil_insets[-1] + step < D / 2 - .9:
        soil_insets.append(soil_insets[-1] + step)
        step = min(step * 1.45, 4.0)
    soil_insets.append(D / 2 - .8)
    phase = [rng.uniform(0, 2 * math.pi) for _ in range(6)]

    def mulch(x, y):
        h = (.22 * math.sin(.71 * x + phase[0]) * math.sin(.93 * y + phase[1])
             + .16 * math.sin(1.9 * x + 1.3 * y + phase[2]) + .12 * math.sin(2.7 * x - 2.1 * y + phase[3])
             + .10 * math.sin(4.3 * x + phase[4]) * math.cos(3.7 * y + phase[5]))
        for tx, ty in trunks:
            d2 = (x - tx) ** 2 + (y - ty) ** 2
            h += 1.3 * math.exp(-d2 / 30.0)
        edge = min(hy_in - abs(y), W / 2 - RIM_W_CM - abs(x))
        return h * min(1., max(0., edge / 2.5)) + .35 * math.exp(-max(edge, 0) / 1.2)

    part = Part('Interior/oiled_ash')
    rings = []
    for inset, z in profile:
        r = CORNER_CM - inset if inset < CORNER_CM - .3 else .3
        rings.append(ring(W, D, inset, z, r, nx, ny2, c))
    for inset in soil_insets[1:]:
        rings.append(ring(W, D, inset, zs, .3, nx, ny2, c, mulch))
    # inner wall goes straight down to the mulch edge
    rings.insert(wall_rings, ring(W, D, RIM_W_CM, zs, .3, nx, ny2, c))
    N = len(rings[0])
    for rr in rings:
        part.v += rr
    soil_from = None
    for j in range(len(rings) - 1):
        if j == wall_rings:
            soil_from = len(part.f)
        a, b = j * N, (j + 1) * N
        for k in range(N):
            k1 = (k + 1) % N
            part.f.append((a + k, a + k1, b + k1, b + k))
    # close the bottom and the innermost mulch ring: a centre line along X, fans at both ends
    a_end = ny2 + c
    last = len(rings) - 1
    for ri, up, relief in ((0, False, None), (last, True, mulch)):
        base = ri * N
        z0 = rings[ri][0][2] if relief is None else zs
        centre = {}
        for k in range(a_end, a_end + nx + 1):
            x = rings[ri][k][0]
            centre[k] = len(part.v)
            part.v.append((x, 0., z0 + (relief(x, 0.) if relief else 0.)))
        faces = []
        for k in range(a_end, a_end + nx):
            faces.append((base + k, base + k + 1, centre[k + 1], centre[k]))
            faces.append((centre[k], centre[k + 1], base + (N - k - 1) % N, base + (N - k) % N))
        chain = [(N - a_end + i) % N for i in range(2 * a_end + 1)]
        faces += [(centre[a_end], base + chain[i], base + chain[i + 1]) for i in range(len(chain) - 1)]
        chain = list(range(a_end + nx, N - a_end - nx + 1))
        faces += [(centre[a_end + nx], base + chain[i], base + chain[i + 1]) for i in range(len(chain) - 1)]
        if not up:
            faces = [tuple(reversed(f)) for f in faces]
        if up:
            soil_close = len(part.f)
        part.f += faces
    part.slot = [0] * len(part.f)
    for i in range(soil_from, len(part.f)):
        part.slot[i] = 1
    bottom_from = soil_close - (len(part.f) - soil_close)
    for i in range(bottom_from, soil_close):
        part.slot[i] = 0
    return part, zs


# ----------------------------------------------------------------------------- tubes (trunks, stems, shoots)
def tube(part, pts, sides):
    """Closed tapered tube along [(point, radius), ...] with flat end caps."""
    base = len(part.v)
    prev = None
    for i, (p, r) in enumerate(pts):
        d = norm(sub(pts[min(i + 1, len(pts) - 1)][0], pts[max(i - 1, 0)][0]))
        if prev is None:
            ref = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
            u = norm(cross(d, ref))
        else:
            u = norm(sub(prev, mul(d, dot(prev, d))))
        prev = u
        w = cross(d, u)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            part.v.append(add(p, add(mul(u, r * math.cos(a)), mul(w, r * math.sin(a)))))
    n = len(pts)
    for i in range(n - 1):
        a, b = base + i * sides, base + (i + 1) * sides
        for k in range(sides):
            k1 = (k + 1) % sides
            part.f.append((a + k, a + k1, b + k1, b + k))
    c0 = len(part.v); part.v.append(pts[0][0])
    c1 = len(part.v); part.v.append(pts[-1][0])
    last = base + (n - 1) * sides
    for k in range(sides):
        k1 = (k + 1) % sides
        part.f.append((c0, base + k1, base + k))
        part.f.append((c1, last + k, last + k1))


def curve(p0, p1, bend, steps):
    """Points from p0 to p1 bowed sideways by the vector bend at mid length."""
    out = []
    for i in range(steps + 1):
        t = i / steps
        out.append(add(add(p0, mul(sub(p1, p0), t)), mul(bend, 4 * t * (1 - t))))
    return out


# ----------------------------------------------------------------------------- hedge canopy body
def canopy(W, D, zb, zt, rng):
    """Clipped hedge body: a lumpy, rounded box (superellipsoid) along X."""
    ax, ay = W / 2 - 5.5, D / 2 - 8.5
    az, zc = (zt - zb) / 2, (zt + zb) / 2
    e1, e2 = .42, .22
    NU, NV = 26, 112

    def C(w, e):
        c = math.cos(w)
        return math.copysign(abs(c) ** e, c)

    def S(w, e):
        s = math.sin(w)
        return math.copysign(abs(s) ** e, s)
    part = Part('leaf_dark')
    v = part.v
    v.append((0., 0., zc - az))
    for j in range(1, NU):
        u = -math.pi / 2 + math.pi * j / NU
        for k in range(NV):
            w = 2 * math.pi * k / NV
            v.append((ax * C(u, e1) * C(w, e2), ay * C(u, e1) * S(w, e2), zc + az * S(u, e1)))
    v.append((0., 0., zc + az))
    top = len(v) - 1
    for k in range(NV):
        k1 = (k + 1) % NV
        part.f.append((0, 1 + k1, 1 + k))
        part.f.append((top, 1 + (NU - 2) * NV + k, 1 + (NU - 2) * NV + k1))
    for j in range(NU - 2):
        a, b = 1 + j * NV, 1 + (j + 1) * NV
        for k in range(NV):
            k1 = (k + 1) % NV
            part.f.append((a + k, a + k1, b + k1, b + k))
    # lumps along the outward normal
    normals = vertex_normals(part)
    ph = [rng.uniform(0, 2 * math.pi) for _ in range(9)]
    for i, p in enumerate(v):
        x, y, z = p
        h = (1.5 * math.sin(.105 * x + ph[0]) * math.sin(.13 * z + ph[1]) + 1.0 * math.sin(.21 * x + .17 * y + ph[2])
             + .9 * math.sin(.29 * z - .23 * x + ph[3]) + .7 * math.sin(.47 * x + .41 * z + ph[4]) * math.sin(.5 * y + ph[5])
             + .5 * math.sin(.83 * x + .2 * z + ph[6]) * math.sin(.77 * z - .3 * y + ph[7]) + .35 * math.sin(1.3 * x - 1.1 * z + ph[8]))
        v[i] = add(p, mul(normals[i], h))
    return part


def vertex_normals(part):
    acc = [(0., 0., 0.)] * len(part.v)
    for f in part.f:
        n = face_normal(part.v, f)
        for i in f:
            acc[i] = add(acc[i], n)
    return [norm(a) for a in acc]


def face_normal(v, f):
    n = (0., 0., 0.)
    for i in range(1, len(f) - 1):
        n = add(n, cross(sub(v[f[i]], v[f[0]]), sub(v[f[i + 1]], v[f[0]])))
    return n


# ----------------------------------------------------------------------------- leaves
def leaf(part, base, d, up, length, width, rng):
    """Closed ovate leaf blade: raised midrib, curled margins, arched along its length.

    Local frame: d along the blade, up out of its upper side, s = up x d to the right.
    Top: base, 4 stations x (left, midrib, right), tip. The underside spans left to right."""
    s = cross(up, d)
    stations = (.13, .34, .58, .80)
    arch = rng.uniform(.04, .09) * length
    droop = rng.uniform(.02, .07) * length
    tw = rng.uniform(-.25, .25)

    def at(t, side):
        half = .5 * width * (math.sin(math.pi * t ** .85) ** .9) * (1.06 - .12 * t)
        lift = arch * 4 * t * (1 - t) - droop * t * t
        if side == 0:
            off = .12 * width * (1 - .4 * t) + .25 * width * .1
            return add(add(base, mul(d, t * length)), mul(up, lift + off * .35))
        curl = .09 * width * (.4 + t)
        twist = tw * side * half * .25
        return add(add(add(base, mul(d, t * length)), mul(s, side * half)), mul(up, lift - curl + twist))
    i0 = len(part.v)
    part.v.append(base)
    for t in stations:
        part.v += [at(t, -1), at(t, 0), at(t, 1)]
    part.v.append(add(add(base, mul(d, length)), mul(up, -droop)))
    B, T = i0, i0 + 13
    L = [i0 + 1 + 3 * k for k in range(4)]
    M = [i0 + 2 + 3 * k for k in range(4)]
    R = [i0 + 3 + 3 * k for k in range(4)]
    f = part.f
    f += [(B, L[0], M[0]), (B, M[0], R[0])]
    for k in range(3):
        f += [(L[k], L[k + 1], M[k + 1]), (L[k], M[k + 1], M[k]), (M[k], M[k + 1], R[k + 1]), (M[k], R[k + 1], R[k])]
    f += [(L[3], T, M[3]), (M[3], T, R[3])]
    f += [(B, R[0], L[0])]
    for k in range(3):
        f += [(L[k], R[k], R[k + 1]), (L[k], R[k + 1], L[k + 1])]
    f += [(L[3], R[3], T)]
    outline = [B] + L + [T]
    part.sharp += list(zip(outline, outline[1:])) + list(zip([B] + R + [T], ([B] + R + [T])[1:]))
    part.sharp += list(zip([B] + M + [T], ([B] + M + [T])[1:]))


# ----------------------------------------------------------------------------- whole model
def geometry(W, D, H, spacing):
    rng = random.Random(386)
    P = PLANTER_CM
    zs = P - SOIL_DROP_CM
    n = max(3, round(W / spacing))
    pitch = W / n
    plants = []
    for j in range(n):
        x = -W / 2 + (j + .5) * pitch + rng.uniform(-.06, .06) * pitch
        plants.append((x, rng.uniform(-2.0, 2.0)))
    trough, zs = planter(W, D, rng, plants)
    zb, zt = P + 5.0, H - 5.5
    core = canopy(W, D, zb, zt, rng)

    # trunks, forks and stems (bark)
    bark = Part('bark')
    for x, y in plants:
        lean = (rng.uniform(-1.2, 1.2), rng.uniform(-.8, .8), 0)
        r0 = rng.uniform(1.55, 1.85)
        fork = (x + lean[0], y + lean[1], zs + rng.uniform(4.5, 6.0))
        tube(bark, [((x, y, zs - 4.0), r0 * 1.15), ((x, y, zs + .2), r0 * 1.25), ((x + lean[0] * .3, y + lean[1] * .3, zs + 1.6), r0),
                    (fork, r0 * .86)], 9)
        stems = rng.choice((2, 3, 3))
        for k in range(stems):
            a = 2 * math.pi * (k + rng.uniform(-.2, .2)) / stems + rng.uniform(0, 2 * math.pi)
            spread = rng.uniform(5, 11)
            end = (x + spread * math.cos(a) * 1.3, y + spread * math.sin(a) * .5, zb + rng.uniform(10, 16))
            start = add(fork, (0, 0, -1.5))
            bend = (spread * .25 * math.cos(a), spread * .25 * math.sin(a), 0)
            pts = curve(start, end, bend, 4)
            rr = r0 * rng.uniform(.62, .72)
            tube(bark, [(p, rr * (1 - .45 * i / 4)) for i, p in enumerate(pts)], 7)

    # leaf placement over the canopy surface (area weighted, with a minimum spacing)
    tris = []
    for f in core.f:
        for i in range(1, len(f) - 1):
            a, b, c = core.v[f[0]], core.v[f[i]], core.v[f[i + 1]]
            nrm = cross(sub(b, a), sub(c, a))
            area = .5 * math.sqrt(dot(nrm, nrm))
            if area < 1e-9:
                continue
            nn = norm(nrm)
            weight = area * (.55 if nn[2] < -.6 else 1.0)
            tris.append((a, b, c, nn, weight))
    total = sum(t[4] for t in tris)
    cum, acc = [], 0.
    for t in tris:
        acc += t[4]
        cum.append(acc)
    target = int(total * .058)
    spacing_min = 2.3
    cell = spacing_min
    grid = {}
    shades = {name: Part(name) for name, _ in LEAF_SHADES}
    up_axis = (0., 0., 1.)
    xlim, ylim = W / 2 - .4, D / 2 - .4
    rim_x, rim_y = W / 2 - RIM_W_CM - .4, D / 2 - RIM_W_CM - .4

    def fits(pts):
        for p in pts:
            if abs(p[0]) > xlim or abs(p[1]) > ylim:
                return False
            if p[2] < P + .4 and (abs(p[0]) > rim_x or abs(p[1]) > rim_y):
                return False
            if p[2] < zs + 2.5:
                return False
        return True

    def shade_for(z):
        roll = rng.random()
        if z > zt - 10 and roll < .22:
            return 'new_growth_leaf'
        acc2 = 0.
        for name, share in LEAF_SHADES:
            acc2 += share
            if roll < acc2:
                return name
        return LEAF_SHADES[0][0]

    def place_leaf(base, d, up, length, width):
        tmp = Part('tmp')
        leaf(tmp, base, d, up, length, width, rng)
        if not fits(tmp.v):
            return False
        part = shades[shade_for(base[2])]
        off = len(part.v)
        part.v += tmp.v
        part.f += [tuple(i + off for i in f) for f in tmp.f]
        part.sharp += [(a + off, b + off) for a, b in tmp.sharp]
        return True

    import bisect
    placed, tries = 0, 0
    while placed < target and tries < target * 6:
        tries += 1
        pick = bisect.bisect_left(cum, rng.random() * total)
        a, b, c, nn, _ = tris[min(pick, len(tris) - 1)]
        r1, r2 = rng.random(), rng.random()
        if r1 + r2 > 1:
            r1, r2 = 1 - r1, 1 - r2
        p = add(a, add(mul(sub(b, a), r1), mul(sub(c, a), r2)))
        key = (int(p[0] // cell), int(p[1] // cell), int(p[2] // cell))
        close = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                        if dot(sub(p, q), sub(p, q)) < spacing_min ** 2:
                            close = True
                            break
        if close:
            continue
        # random tangent with an upward bias, tilted out of the surface
        rv = norm((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        upt = sub(up_axis, mul(nn, dot(up_axis, nn)))
        t = sub(rv, mul(nn, dot(rv, nn)))
        t = norm(add(norm(t), mul(upt, .7)))
        phi = math.radians(rng.uniform(6, 32))
        d = norm(add(mul(t, math.cos(phi)), mul(nn, math.sin(phi))))
        up0 = norm(sub(nn, mul(d, dot(nn, d))))
        roll = math.radians(rng.uniform(-32, 32))
        up = norm(add(mul(up0, math.cos(roll)), mul(cross(d, up0), math.sin(roll))))
        base = add(p, mul(nn, rng.uniform(-.9, .5)))
        length = rng.uniform(9.0, 12.5)
        if place_leaf(base, d, up, length, length * rng.uniform(.38, .46)):
            grid.setdefault(key, []).append(p)
            placed += 1

    # longer new shoots standing out of the clipped surface, mostly on top and the long faces
    shoots = round(W * .2)
    made = 0
    used = set()  # one shoot per canopy triangle: two shoots there would share a coincident base cap
    for _ in range(shoots * 8):
        if made >= shoots:
            break
        pick = min(bisect.bisect_left(cum, rng.random() * total), len(tris) - 1)
        a, b, c, nn, _ = tris[pick]
        if nn[2] < -.3 or pick in used:
            continue
        p = add(a, mul(add(sub(b, a), sub(c, a)), .33))
        reach = rng.uniform(4, 9)
        dirn = norm(add(nn, (rng.uniform(-.4, .4), rng.uniform(-.25, .25), rng.uniform(.3, .9))))
        tip = add(p, mul(dirn, reach))
        start = sub(p, mul(nn, 2.0))
        if not fits([tip, add(tip, (0, 0, 3))]):
            continue
        twig = Part('bark')
        tube(twig, [(start, .3), (p, .24), (add(p, mul(dirn, reach * .55)), .17), (tip, .1)], 5)
        ok = True
        tmp_leaves = []
        side = 1
        for k, t in enumerate((.45, .7, .9, 1.0)):
            q = add(p, mul(dirn, reach * t))
            s = norm(cross(dirn, (0, 0, 1)) if abs(dirn[2]) < .95 else (1, 0, 0))
            if t < 1:
                d = norm(add(mul(dirn, .6), mul(s, side * .8)))
                side = -side
            else:
                d = dirn
            up = sub((0, 0, 1), mul(d, dot((0, 0, 1), d)))
            up = norm(up) if dot(up, up) > .04 else norm(cross(s, d))
            length = rng.uniform(5.5, 7.5) if t > .8 else rng.uniform(6.5, 8.5)
            tmp_leaves.append((q, d, up, length, length * rng.uniform(.38, .44)))
        for args in tmp_leaves:
            tl = Part('tmp')
            leaf(tl, *args, rng)
            if not fits(tl.v):
                ok = False
                break
        if not ok:
            continue
        off = len(bark.v)
        bark.v += twig.v
        bark.f += [tuple(i + off for i in f) for f in twig.f]
        for args in tmp_leaves:
            q, d, up, length, width = args
            part = shades['new_growth_leaf' if rng.random() < .55 else 'fresh_green']
            leaf(part, q, d, up, length, width, rng)
        used.add(pick)
        made += 1

    # the hedge top touches the contract height exactly
    foliage = [core] + list(shades.values())
    top = max(p[2] for part in foliage + [bark] for p in part.v)
    k = (H - zb) / (top - zb)

    def zmap(p):
        return p if p[2] <= zb else (p[0], p[1], zb + (p[2] - zb) * k)
    for part in foliage + [bark]:
        part.v = [zmap(p) for p in part.v]
    return {'trough': trough, 'core': core, 'bark': bark, 'leaves': shades, 'plants': plants, 'zs': zs,
            'placed': placed, 'target': target, 'shoots': made, 'k': k}


# ----------------------------------------------------------------------------- Blender side
def build(n, b):
    from .geometry import FORM_PBR
    from .finishes import finish_material
    W, D, H = b.dims
    spacing = float(b.layout.get('detail', {}).get('default', 35.0))
    try:
        from .runtime import definition
        ref = definition(n)['calibration']
        fit, shift = ref['fit_scale'], ref['fit_offset_relative']
    except Exception:
        fit, shift = (1.0, 1.0, 1.0), (0.0, 0.0, 0.0)
    dims = (W, D, H)

    def to_m(p):
        return tuple((p[j] / 100 - shift[j] * dims[j] / 100) / fit[j] for j in range(3))
    for key, (colour, rough) in FINISH.items():
        FORM_PBR[key] = {'sRGB': colour, 'roughness': rough}
    finish_material('oiled_ash', b.material)
    g = geometry(W, D, H, spacing)

    def emit(name, part, recalc, smooth, extra=()):
        # Bulk creation (foreach_set) instead of per-loop Python: the factory replaces every UV
        # layer with its own box projection before export, so no UVs are authored here.
        import bpy
        import bmesh
        from array import array
        me = bpy.data.meshes.new(name)
        me.from_pydata([to_m(p) for p in part.v], [], part.f)
        me.update()
        if recalc:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bm.to_mesh(me)
            bm.free()
        me.materials.append(b.material(part.mat))
        for mat in extra:
            me.materials.append(b.material(mat))
        if extra:
            me.polygons.foreach_set('material_index', array('i', part.slot))
        if smooth:
            me.shade_smooth()
        if part.sharp:
            keys = {(min(a, c), max(a, c)) for a, c in part.sharp}
            ev = array('i', [0]) * (2 * len(me.edges))
            me.edges.foreach_get('vertices', ev)
            flags = [((ev[i], ev[i + 1]) if ev[i] < ev[i + 1] else (ev[i + 1], ev[i])) in keys for i in range(0, len(ev), 2)]
            attr = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
            attr.data.foreach_set('value', flags)
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        b.objects.append(ob)
        return ob
    emit('planter.trough.mulch', g['trough'], True, False, ('soil',))
    emit('hedge.inner.canopy', g['core'], True, True)
    emit('hedge.trunks.stems', g['bark'], True, True)
    for name, part in g['leaves'].items():
        if part.f:
            emit('hedge.leaves.' + name, part, False, True)
