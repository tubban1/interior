"""活体绿篱屏：浅色实木种植槽 + 修剪成平顶方块的连续常绿绿篱。

A light oiled-ash planter trough (recessed plinth, three horizontal boards with V-joints, a
rounded rim cap and a bark-mulch surface below the rim) holds a row of evergreen shrubs at the
contract plant spacing (round(width / 35 cm), at least three). Each shrub rises from a mulch
mound as a short trunk that splits a few centimetres above the rim into four to six stems with
side branches; they fan out along the row and grow up into one continuous hedge, so the bare
growth zone (about 9 cm between the rim and the clipped underside) visibly carries the canopy.

The hedge is clipped to a flat-topped block: vertical faces with a slight batter (a little
narrower at the top, as hedges are trimmed), square ends and rounded clipped edges. A clipped
living hedge is never a perfect box, so the clipped surface carries a slow, uneven swell (a few
centimetres in and out along the row, a top line that rises and dips, a ragged underside), and
the leaves vary in size per plant and leaf by leaf. Inside it is a dark, shadowed foliage mass
(a lumpy block with a dark leaf texture) clothed in a dense layer of shaded inner leaves (their own
mid-dark green) and threaded with thin twigs, so what shows through gaps reads as leaves and stems
in shade rather than a solid body; over it lies a shell of individual leaves, about two leaf
layers deep, denser on the clipped top, the ends and the clipped edges. Leaves on the faces lean
upwards (shoots grow up before they are clipped); that pull fades smoothly over the rounded edges
to none on the clipped top, so the top and the faces read as one clipped mass, not a cap.
Every leaf is a thin, closed blade (1-4 mm at the midrib, the two faces meet at the margin) with
an ovate outline drawn through nine outline points per side (pointed tip, wedge-shaped base); each
leaf bends its own way (lengthwise arch, tip droop, midrib cup, sideways swing and a twist of up
to about 30 degrees) and is tilted and rolled at random. One leaf texture carries eight leaf
drawings (four greens, a warmer and a cooler vein pattern, a yellower tip on the light ones) with
a soft midrib, faint unevenly spaced lateral veins, a slightly darker margin and a mottle, plus a
matching vein relief; each leaf's UVs are authored so it shows exactly one whole drawing. A low
specular level keeps the leaves green under an even, bright sky. A few longer new shoots stand out
of the clipped surface. In plan all foliage stays at least 1 cm inside the trough's inner rim line.

Textures are generated here (numpy, nothing downloaded). The export bakes every material to one
1024 px tile and cross-fades it with itself rolled by half a tile; every pattern here repeats
every half tile, so it passes through unchanged. Leaf UVs are written to the exporter's
"authored_m" layer, pre-compensated for the exporter's per-island offset, so every leaf lands on
its drawing.

All lengths are centimetres in the finished frame. They are mapped back through the contract
calibration (the fit the runtime uses for edited parameters), so the default fit and the calibrated
fit both land exactly on the contract box: the planter defines the X/Y extent and the hedge top is
scaled to touch the contract height exactly.
"""
import bisect
import hashlib
import math
import random

PLANTER_CM = 32.0        # planter height (rim top)
RIM_CM = 2.6             # rim cap height
RIM_W_CM = 4.0           # rim cap / wall thickness seen from above
WALL_IN_CM = 0.6         # board face sits this far inside the rim cap
SOIL_DROP_CM = 4.5       # mulch surface below the rim top
CORNER_CM = 1.5          # outer corner radius of the trough
GRID_CM = 4.5            # vertex spacing along the trough (mulch relief resolution)

# clipped hedge (outer leaf surface) and the dark foliage mass inside it
HEDGE_END_CM = 7.5       # hedge ends stand this far inside the trough ends
RIM_CLEAR_CM = 1.0       # in plan no leaf reaches nearer than this to the trough's inner rim line
FIELD_MAX, FIELD_MIN = 1.4, 2.4  # outward / inward limits of the canopy swell (cm)
HEDGE_SIDE_CM = 8.0      # long faces stand this far inside the trough faces
HEDGE_BASE_CM = 9.0      # clipped underside above the rim top (the visible growth zone)
CROWN_CM = (2.0, 3.5)    # the trunks split into stems this far above the rim top
HEDGE_TOP_GAP_CM = 4.5   # clipped top below the contract top before the final fit (room for shoots)
HEDGE_EDGE_R_CM = 8.5    # clipped edge radius
BATTER = .06             # the hedge narrows by this share of its depth towards the top
SHELL_CM = 3.2           # leaf shell depth: the dark mass sits this far inside the clipped surface
CLIP_TOL_CM = 1.8        # leaves may stand this far out of the clipped surface
LOOSE_CM = 1.5           # ... and a few loose leaves this much further
LOOSE_SHARE = .1
LEAF_COVER = 2.4         # leaf area / clipped surface area
LEAF_LEN_CM = (8.5, 15.0)  # log-uniform, times a per-plant factor
LEAF_ASPECT = (.36, .48)
LEAF_SPACING_CM = 2.2    # minimum distance between leaf bases (on the inner mass)
INNER_COVER = 2.3        # shaded inner leaves: leaf area / dark mass area
INNER_LEN_CM = (9.0, 14.0)
INNER_SPACING_CM = 2.7
TWIG_AREA_CM2 = 95.0     # one twig in the leaf shell per this much clipped surface
INNER_DEPTH_CM = -1.0     # inner leaves stay at least this far inside the clipped surface (negative)

# leaf texture: one 512 px cell (half the 1024 px export tile) holds 2 x 4 leaf drawings
TEX_PX = 1024
CELL_PX = 512
SUB_W, SUB_H = 256, 128  # one leaf drawing
DRAW_X0, DRAW_LEN = 8, 240
DRAW_ASPECT = .42
LEAF_STATIONS = (.09, .17, .26, .35, .45, .56, .72)  # outline stations along the blade (mesh and drawing)
LEAF_ROWS = ('deep', 'mid', 'fresh', 'new')  # texture row per green
# saturated rather than light greens: under a bright, even sky a light green washes out to mint first
LEAF_SRGB = {'deep': '1e3e18', 'mid': '26501b', 'fresh': '2f6421', 'new': '437c2c'}
LEAF_SHARE = (('deep', .35), ('mid', .32), ('fresh', .25), ('new', .08))
LEAF_MAT = 'fresh_green'  # the contract's leaf slot default
FINISH = {
    LEAF_MAT: ('2f5a22', .5),
    'leaf_dark': ('1b2a16', .9),
    'leaf_shade': ('25401d', .8),
    'bark': ('6b5846', .86),
    'soil': ('4a3a2c', .95),
}
# The export tile follows the first Noise node's scale (300 / scale metres); a bare node sets it.
EXPORT_TILE_M = {'leaf_dark': .60, 'leaf_shade': .30, 'soil': .50}
INNER_PREVIEW = '25401d'  # (only used by an offline preview)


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


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


class Part:
    """Vertices (cm) and faces of one exported object; sharp lists vertex pairs kept crisp.

    uv/isl are only used by the leaf object: the target texture position of each vertex (in export
    tile units) and the index of the leaf (mesh island) it belongs to."""

    def __init__(self, mat):
        self.mat, self.v, self.f, self.sharp, self.slot = mat, [], [], [], []
        self.uv, self.isl = [], []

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


# ----------------------------------------------------------------------------- clipped hedge body
def close_cap(part, base, pts, nx, ny2, c, z, up):
    """Close one rounded-rectangle ring (from ring()) with a centre line along X and end fans."""
    N = len(pts)
    a_end = ny2 + c
    centre = {}
    for k in range(a_end, a_end + nx + 1):
        centre[k] = len(part.v)
        part.v.append((pts[k][0], 0., z))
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
    part.f += faces


def canopy_field(rng):
    """Slow outward swell (cm) of the clipped surface: long waves along the row, a top line that
    rises and dips, front and back faces that differ. Shared by the dark mass and the clip test, so
    the leaf shell keeps its depth while the whole hedge outline is uneven."""
    ph = [rng.uniform(0, 2 * math.pi) for _ in range(6)]
    tau = 2 * math.pi

    def field(x, y, z):
        f = (1.5 * math.sin(tau * x / 97 + ph[0] + .04 * y) * (.7 + .3 * math.sin(tau * z / 61 + ph[1]))
             + .9 * math.sin(tau * x / 43 + ph[2] + .9 * math.sin(tau * z / 77 + ph[3]) + .06 * y)
             + .6 * math.sin(tau * z / 37 + tau * x / 150 + ph[4] + .1 * y)
             + .3 * math.sin(tau * (x + z) / 29 + ph[5] + .12 * y))
        # soft limits: never deeper than the mass's clipped edge radius, never past the rim line
        return FIELD_MAX * math.tanh(f / FIELD_MAX) if f > 0 else -FIELD_MIN * math.tanh(-f / FIELD_MIN)
    return field


def block(hx, hy, zb, zt, rr, rng, step=4.0, field=None):
    """Closed rounded block (flat top and underside, square ends, edges of radius rr) centred on
    x = y = 0, narrowed towards the top by BATTER, swollen by field and gently lumpy, as a clipped
    hedge mass."""
    nx = max(12, round(2 * (hx - rr) / step))
    ny2 = max(2, round((hy - rr) / step))
    c, arcs = 4, 4
    prof = []
    for k in range(arcs + 1):
        a = math.pi / 2 * k / arcs
        prof.append((rr * (1 - math.sin(a)), zb + rr * (1 - math.cos(a))))
    side = zt - zb - 2 * rr
    ns = max(2, round(side / step))
    for k in range(1, ns):
        prof.append((0., zb + rr + side * k / ns))
    for k in range(arcs, -1, -1):
        a = math.pi / 2 * k / arcs
        prof.append((rr * (1 - math.sin(a)), zt - rr * (1 - math.cos(a))))
    part = Part('leaf_dark')
    rings = [ring(2 * hx, 2 * hy, inset, z, rr - inset, nx, ny2, c) for inset, z in prof]
    N = len(rings[0])
    for rr_pts in rings:
        part.v += rr_pts
    for j in range(len(rings) - 1):
        a, b = j * N, (j + 1) * N
        for k in range(N):
            k1 = (k + 1) % N
            part.f.append((a + k, a + k1, b + k1, b + k))
    close_cap(part, 0, rings[0], nx, ny2, c, prof[0][1], False)
    close_cap(part, (len(rings) - 1) * N, rings[-1], nx, ny2, c, prof[-1][1], True)
    # batter, then shallow lumps along the normal (clipped, not sheared flat)
    part.v = [(x, y * (1 - BATTER * (z - zb) / (zt - zb)), z) for x, y, z in part.v]
    normals = vertex_normals(part)
    ph = [rng.uniform(0, 2 * math.pi) for _ in range(6)]
    for i, p in enumerate(part.v):
        x, y, z = p
        h = (.35 * math.sin(.07 * x + ph[0]) * math.sin(.11 * z + ph[1]) + .3 * math.sin(.16 * x + .2 * y + ph[2])
             + .25 * math.sin(.27 * z - .19 * x + ph[3]) + .2 * math.sin(.41 * x + .37 * z + ph[4]) * math.sin(.5 * y + ph[5]))
        if field is not None:
            h += field(x, y, z)
        part.v[i] = add(p, mul(normals[i], h))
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


def shading_normals(v, faces):
    """Smooth vertex normals as Blender shades them: polygon normals weighted by corner angle."""
    acc = [(0., 0., 0.)] * len(v)
    for f in faces:
        pn = norm(face_normal(v, f))
        n = len(f)
        for i in range(n):
            e1, e2 = sub(v[f[i - 1]], v[f[i]]), sub(v[f[(i + 1) % n]], v[f[i]])
            l1, l2 = math.sqrt(dot(e1, e1)), math.sqrt(dot(e2, e2))
            if l1 < 1e-12 or l2 < 1e-12:
                continue
            acc[f[i]] = add(acc[f[i]], mul(pn, math.acos(clamp(dot(e1, e2) / (l1 * l2), -1., 1.))))
    return [norm(a) for a in acc]


def folded_vertices(v, faces, margin=.05):
    """Vertices of faces where some export triangle (either diagonal of a quad) is turned against
    the shading normal of one of its corners, or nearly edge-on to it."""
    vn = shading_normals(v, faces)
    out = set()
    for f in faces:
        splits = [(0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)] if len(f) == 4 else \
            [(0, i, i + 1) for i in range(1, len(f) - 1)]
        for i, j, k in splits:
            a, b, c = f[i], f[j], f[k]
            tn = cross(sub(v[b], v[a]), sub(v[c], v[a]))
            ln = math.sqrt(dot(tn, tn))
            if ln < 1e-9 or min(dot(vn[q], tn) for q in (a, b, c)) < margin * ln:
                out.update(f)
                break
    return out


def unfold(part, rounds=60):
    """Relax only the vertices of folded faces towards their neighbours until no export triangle
    faces against its shading normals (each round widens the moved patch by one ring if needed)."""
    nb = [set() for _ in part.v]
    for f in part.f:
        for i in range(len(f)):
            nb[f[i]].update((f[i - 1], f[(i + 1) % len(f)]))
    moving = set()
    for r in range(rounds):
        bad = folded_vertices(part.v, part.f)
        if not bad:
            return r
        moving |= bad
        if r and r % 15 == 0:
            moving |= {q for p in moving for q in nb[p]}
        v = part.v
        new = list(v)
        for p in moving:
            c = (0., 0., 0.)
            for q in nb[p]:
                c = add(c, v[q])
            c = mul(c, 1. / len(nb[p]))
            new[p] = add(v[p], mul(sub(c, v[p]), .5))
        part.v = new
    return -1


# ----------------------------------------------------------------------------- leaves
def _shape(t):
    # ovate: widest a little below the middle, a pointed tip and a wedge-shaped base (finite slopes
    # at both ends, so the outline polygon turns by at most about 15 degrees at any point)
    return math.sin(math.pi * t ** .85)


LEAF_PROFILE = [(0., 0.)] + [(t, _shape(t)) for t in LEAF_STATIONS] + [(1., 0.)]


def leaf_half(t):
    """Outline half width (share of the blade width) at t along the blade: piecewise linear through
    the mesh stations, so the texture drawing has exactly the mesh outline."""
    t = clamp(t, 0., 1.)
    for (t0, h0), (t1, h1) in zip(LEAF_PROFILE, LEAF_PROFILE[1:]):
        if t <= t1:
            return h0 + (h1 - h0) * (t - t0) / (t1 - t0)
    return 0.


def leaf_area(length, width):
    area = 0.
    for (t0, h0), (t1, h1) in zip(LEAF_PROFILE, LEAF_PROFILE[1:]):
        area += (t1 - t0) * (h0 + h1) * .5
    return area * length * width


def leaf(part, base, d, up, length, width, rng, cell=None, mirror=1, index=0):
    """Thin closed leaf blade: ovate outline, arched along its length, a soft fold at the midrib.

    Local frame: d along the blade, up out of its upper side, s = up x d to the right. Top: base,
    the LEAF_STATIONS x (left, midrib, right), tip; the underside spans left to right, so the blade is
    1-2 mm thick at the midrib and the two faces meet at the margin. cell = (column, row) of the
    leaf drawing in the texture; each vertex gets its texture position in export tile units."""
    s = cross(up, d)
    # every leaf bends its own way: some lie nearly flat, others arch, droop at the tip, cup along
    # the midrib, swing their tip sideways and twist, so the shell does not read as flat cards
    arch = rng.uniform(.02, .12) * length
    droop = rng.uniform(0., .07) * length
    tw = rng.uniform(-.5, .5)          # twist (radians) reached at the tip
    swing = rng.uniform(-.08, .08) * length
    cup = rng.uniform(.02, .045) * width

    def at(t, side):
        half = .5 * width * leaf_half(t)
        lift = arch * 4 * t * (1 - t) - droop * t * t
        axis = add(add(base, mul(d, t * length)), mul(s, swing * t * t))
        if side == 0:
            return add(axis, mul(up, lift + .05 + .08 * (1 - t))), 0.
        curl = cup * (.4 + .6 * t)
        a = tw * t
        return add(add(axis, mul(s, side * half * math.cos(a))),
                   mul(up, lift - curl + side * half * math.sin(a))), side * half
    S = len(LEAF_STATIONS)
    i0 = len(part.v)
    local = [(0., 0.)]
    part.v.append(base)
    B = i0
    L, M, R = [], [], []
    for k, t in enumerate(LEAF_STATIONS):
        # the first and the last station have no midrib vertex: the blade is too narrow there for
        # the fold to show, so the base and the tip close those strips (four triangles fewer)
        for side, store in ((-1, L), (0, M), (1, R)):
            if side == 0 and k in (0, S - 1):
                store.append(None)
                continue
            p, y = at(t, side)
            store.append(len(part.v))
            part.v.append(p)
            local.append((t, y))
    T = len(part.v)
    part.v.append(add(add(add(base, mul(d, length)), mul(s, swing)), mul(up, -droop)))
    local.append((1., 0.))
    if cell is not None:
        col, row = cell
        ky = mirror * .5 * DRAW_ASPECT * DRAW_LEN / (.5 * width)
        for t, y in local:
            part.uv.append(((col * SUB_W + DRAW_X0 + DRAW_LEN * t) / TEX_PX, (row * SUB_H + SUB_H / 2 + y * ky) / TEX_PX))
            part.isl.append(index)
    f = part.f
    # top: fans from the second and the next-to-last midrib vertex close the base and the tip
    # (every top triangle holds a raised midrib vertex, so no top face lies on the underside)
    m, n = M[1], M[S - 2]
    f += [(m, R[1], R[0]), (m, R[0], B), (m, B, L[0]), (m, L[0], L[1])]
    for k in range(1, S - 2):
        f += [(L[k], L[k + 1], M[k + 1]), (L[k], M[k + 1], M[k]), (M[k], M[k + 1], R[k + 1]), (M[k], R[k + 1], R[k])]
    f += [(n, L[-2], L[-1]), (n, L[-1], T), (n, T, R[-1]), (n, R[-1], R[-2])]
    f += [(B, R[0], L[0])]
    for k in range(S - 1):
        f += [(L[k], R[k], R[k + 1]), (L[k], R[k + 1], L[k + 1])]
    f += [(L[-1], R[-1], T)]
    # only the margin is crisp: top and underside meet there; the midrib fold stays smooth
    for chain in ([B] + L + [T], [B] + R + [T]):
        part.sharp += list(zip(chain, chain[1:]))


# ----------------------------------------------------------------------------- whole model
def inner_leaf(part, base, d, up, length, width):
    """Low-detail closed leaf for the shaded interior: an eight-point ovate outline (base, three
    points per side, tip) with a raised midrib point on top; fourteen triangles."""
    s = cross(up, d)
    stations = (.2, .48, .76)
    left = [add(add(base, mul(d, t * length)), mul(s, -.5 * width * _shape(t))) for t in stations]
    right = [add(add(base, mul(d, t * length)), mul(s, .5 * width * _shape(t))) for t in stations]
    i0 = len(part.v)
    part.v += [base] + left + [add(base, mul(d, length))] + right[::-1]
    c = len(part.v)
    part.v.append(add(add(base, mul(d, .45 * length)), mul(up, .18)))
    B, L1, L2, L3, T, R3, R2, R1 = range(i0, i0 + 8)
    ring8 = [B, R1, R2, R3, T, L3, L2, L1]
    part.f += [(c, ring8[k], ring8[(k + 1) % 8]) for k in range(8)]
    part.f += [(B, L1, R1), (L1, L2, R2), (L1, R2, R1), (L2, L3, R3), (L2, R3, R2), (L3, T, R3)]
    part.sharp += list(zip(ring8, ring8[1:] + ring8[:1]))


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
    # each plant has its own vigour: a slightly different leaf size and a lighter or darker cast
    vigour = [(rng.uniform(.9, 1.1), rng.uniform(-.08, .08)) for _ in plants]

    def plant_of(x):
        return min(range(n), key=lambda j: abs(plants[j][0] - x))

    # clipped outer surface and the dark mass one leaf shell inside it, both swollen by one field
    field = canopy_field(rng)
    hx_o, hy_o = W / 2 - HEDGE_END_CM, D / 2 - HEDGE_SIDE_CM
    zb_o, zt_o = P + HEDGE_BASE_CM, H - HEDGE_TOP_GAP_CM
    hx_c, hy_c = hx_o - SHELL_CM, hy_o - SHELL_CM
    zb_c, zt_c = zb_o + SHELL_CM, zt_o - SHELL_CM
    rr_c = max(2.0, HEDGE_EDGE_R_CM - SHELL_CM)
    core = block(hx_c, hy_c, zb_c, zt_c, rr_c, rng, step=5.0, field=field)
    in_x, in_y = W / 2 - RIM_W_CM - .6, D / 2 - RIM_W_CM - .6

    # Each shrub: a short trunk rises from a mulch mound and splits a little above the rim into
    # four to six stems that fan out along the row and up into the hedge, each with a side branch,
    # so the bare growth zone under the clipped underside shows the plants carrying the canopy.
    bark = Part('bark')
    for x, y in plants:
        r0 = rng.uniform(1.7, 2.1)
        crown = (x + rng.uniform(-1.2, 1.2), y + rng.uniform(-.8, .8), P + rng.uniform(*CROWN_CM))
        mid = ((x + crown[0]) / 2 + rng.uniform(-.4, .4), (y + crown[1]) / 2, (zs + crown[2]) / 2)
        tube(bark, [((x, y, zs - 4.0), r0 * 1.2), ((x, y, zs + .2), r0 * 1.3), (mid, r0 * 1.02), (crown, r0 * .92)], 10)
        stems = rng.choice((4, 5, 5, 6))
        phase = rng.uniform(0, 2 * math.pi)
        for k in range(stems):
            a = phase + 2 * math.pi * (k + rng.uniform(-.25, .25)) / stems
            sx, sy = math.cos(a) * rng.uniform(6, 15), math.sin(a) * rng.uniform(2, 6)
            end = (clamp(x + sx, -(hx_c - 3), hx_c - 3), clamp(y + sy, -(hy_c - 2.5), hy_c - 2.5), zb_c + rng.uniform(8, 16))
            start = add(crown, (0, 0, -1.4))
            pts = curve(start, end, (sx * .35, sy * .3, -1.5), 6)
            rr = r0 * rng.uniform(.5, .62)
            tube(bark, [(p, rr * (1 - .55 * i / 6)) for i, p in enumerate(pts)], 7)
            if rng.random() < .8:
                q0 = pts[2]
                q1 = (clamp(q0[0] + sx * .6 + rng.uniform(-3, 3), -(hx_c - 2), hx_c - 2),
                      clamp(q0[1] + sy * .6 + rng.uniform(-2, 2), -(hy_c - 2), hy_c - 2), max(q0[2] + 6, zb_c + rng.uniform(4, 10)))
                q0 = add(q0, mul(norm(sub(q1, q0)), -.3))
                tube(bark, [(p, rr * .55 * (1 - .45 * i / 4)) for i, p in enumerate(curve(q0, q1, (0, 0, -1.0), 4))], 6)

    # triangles of the dark mass with their outward normals and region
    tris = []
    cx_lim = max(0., hx_c - hy_c)
    for f in core.f:
        for i in range(1, len(f) - 1):
            a, b, c = core.v[f[0]], core.v[f[i]], core.v[f[i + 1]]
            nrm = cross(sub(b, a), sub(c, a))
            area = .5 * math.sqrt(dot(nrm, nrm))
            if area < 1e-9:
                continue
            nn = norm(nrm)
            m = mul(add(add(a, b), c), 1 / 3)
            axis = (clamp(m[0], -cx_lim, cx_lim), 0., clamp(m[2], zb_c + hy_c, zt_c - hy_c))
            if dot(nn, sub(m, axis)) < 0:
                nn = mul(nn, -1)
            # leaves per area: the clipped top, the square ends and the clipped edges get more than
            # the long faces (the mass is smaller there than the clipped surface, and leaves there are
            # more often rejected by the clip test); the underside fewer
            if min(abs(nn[0]), abs(nn[1]), abs(nn[2])) > .28:
                region = 'corner'  # where three clipped edges meet
            elif nn[2] < -.6:
                region = 'under'
            elif abs(nn[0]) > .5:
                region = 'end'
            elif nn[2] > .8:
                region = 'top'
            elif nn[2] > .2 or nn[2] < -.2:
                region = 'edge'
            else:
                region = 'face'
            tris.append((a, b, c, nn, area, region))
    WEIGHT = {'under': .8, 'end': 3.4, 'top': 2.6, 'edge': 3.8, 'face': 1.0, 'corner': 5.0}

    def sampler(weights):
        cum, acc = [], 0.
        for t in tris:
            acc += t[4] * weights[t[5]]
            cum.append(acc)

        def pick():
            return min(bisect.bisect_left(cum, rng.random() * acc), len(tris) - 1)
        return pick

    def point_in(t):
        a, b, c = t[0], t[1], t[2]
        r1, r2 = rng.random(), rng.random()
        if r1 + r2 > 1:
            r1, r2 = 1 - r1, 1 - r2
        return add(a, add(mul(sub(b, a), r1), mul(sub(c, a), r2)))

    def spaced(grid, p, cell):
        key = (int(p[0] // cell), int(p[1] // cell), int(p[2] // cell))
        ok = not any(dot(sub(p, q), sub(p, q)) < cell * cell
                     for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                     for q in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()))
        return ok, key

    # in plan every leaf stays inside the trough's inner rim line (seen from above it never covers the rim)
    xlim, ylim = W / 2 - RIM_W_CM - RIM_CLEAR_CM, D / 2 - RIM_W_CM - RIM_CLEAR_CM

    def fits(pts):
        for p in pts:
            if abs(p[0]) > xlim or abs(p[1]) > ylim:
                return False
            if p[2] < P + .4 and (abs(p[0]) > in_x or abs(p[1]) > in_y):
                return False
            if p[2] < zs + 3.0:
                return False
        return True

    count = [0]
    zm, hz_o = (zb_o + zt_o) / 2, (zt_o - zb_o) / 2
    rr_o = HEDGE_EDGE_R_CM

    def clipped(p):
        """Signed distance (cm) outside the clipped hedge surface (swollen rounded block with batter)."""
        frac = clamp((p[2] - zb_o) / (zt_o - zb_o), 0., 1.)
        q = (abs(p[0]) - (hx_o - rr_o), abs(p[1]) / (1 - BATTER * frac) - (hy_o - rr_o), abs(p[2] - zm) - (hz_o - rr_o))
        out = math.sqrt(sum(max(c, 0.) ** 2 for c in q))
        return out + min(max(q), 0.) - rr_o - field(p[0], p[1], p[2])

    # shaded inner leaves lying on the dark mass (seen through gaps between the outer leaves)
    inner = Part('leaf_shade')
    core_area = sum(t[4] * (.4 if t[5] == 'under' else 1.) for t in tris)
    inner_mean = math.exp(sum(math.log(v) for v in INNER_LEN_CM) / 2)
    inner_target = int(INNER_COVER * core_area / (.65 * inner_mean * inner_mean * .42))
    pick = sampler({'under': .8, 'end': 1.5, 'top': 1., 'edge': 1.8, 'face': 1., 'corner': 2.5})  # more on the curved edges
    grid_in = {}
    inner_made = 0
    for _ in range(inner_target * 8):
        if inner_made >= inner_target:
            break
        t = tris[pick()]
        nn = t[3]
        p = point_in(t)
        ok, key = spaced(grid_in, p, INNER_SPACING_CM)
        if not ok:
            continue
        rv = norm((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        tv = sub(rv, mul(nn, dot(rv, nn)))
        if dot(tv, tv) < 1e-4:
            continue
        tv = norm(tv)
        mags = sorted(range(3), key=lambda i: abs(nn[i]))
        if abs(nn[mags[1]]) > .25:  # rounded edges: along the edge
            ax = [0., 0., 0.]
            ax[mags[0]] = 1. if tv[mags[0]] >= 0 else -1.
            tv = norm(add(mul(tv, .35), tuple(ax)))
        elif abs(nn[2]) < .6:  # sides: leaves point upwards
            upt = sub((0., 0., 1.), mul(nn, dot((0., 0., 1.), nn)))
            tv = norm(add(tv, mul(upt, .8)))
        length = math.exp(rng.uniform(*(math.log(v) for v in INNER_LEN_CM))) * (.72 if abs(nn[mags[1]]) > .25 else 1.)
        phi = math.radians(rng.uniform(4, 14))
        d = norm(add(mul(tv, math.cos(phi)), mul(nn, math.sin(phi))))
        up = norm(sub(nn, mul(d, dot(nn, d))))
        trial = Part('tmp')
        inner_leaf(trial, add(p, mul(nn, .2)), d, up, length, length * rng.uniform(.38, .46))
        # they stay in the inner half of the leaf shell, under the outer leaves
        if not fits(trial.v) or max(clipped(q) for q in trial.v) > INNER_DEPTH_CM:
            continue
        off = len(inner.v)
        inner.v += trial.v
        inner.f += [tuple(i + off for i in f) for f in trial.f]
        inner.sharp += [(a + off, b + off) for a, b in trial.sharp]
        grid_in.setdefault(key, []).append(p)
        inner_made += 1

    # outer leaves over the dark mass (area weighted, minimum spacing between leaf bases)
    pick = sampler(WEIGHT)
    outer = 2 * (2 * hx_o) * (zt_o - zb_o) + 2 * (2 * hy_o) * (zt_o - zb_o) + (2 * hx_o) * (2 * hy_o)
    lo_len, hi_len = (math.log(v) for v in LEAF_LEN_CM)
    mean_area = sum(leaf_area(math.exp(lo_len + (hi_len - lo_len) * (k + .5) / 20), 1.) for k in range(20)) / 20
    mean_area *= sum(LEAF_ASPECT) / 2 * math.exp(lo_len + (hi_len - lo_len) / 2)
    target = int(LEAF_COVER * outer / mean_area)
    grid = {}
    leaves = Part(LEAF_MAT)

    def tone(z, j):
        roll = clamp(rng.random() + vigour[j][1], 0., .999)
        if z > zt_o - 12 and rng.random() < .12:
            return 'new'
        acc2 = 0.
        for name, share in LEAF_SHARE:
            acc2 += share
            if roll < acc2:
                return name
        return LEAF_SHARE[-1][0]

    def place_leaf(base, d, up, length, width, shade, clip=CLIP_TOL_CM):
        tmp = Part('tmp')
        cellpos = (rng.randrange(2), LEAF_ROWS.index(shade))
        leaf(tmp, base, d, up, length, width, rng, cellpos, rng.choice((-1, 1)), count[0])
        if not fits(tmp.v):
            return False
        if clip is not None and max(clipped(q) for q in tmp.v) > clip:
            return False
        off = len(leaves.v)
        leaves.v += tmp.v
        leaves.f += [tuple(i + off for i in f) for f in tmp.f]
        leaves.sharp += [(a + off, b + off) for a, b in tmp.sharp]
        leaves.uv += tmp.uv
        leaves.isl += tmp.isl
        count[0] += 1
        return True

    up_axis = (0., 0., 1.)
    placed, tries = 0, 0
    while placed < target and tries < target * 10:
        tries += 1
        t = tris[pick()]
        nn, region = t[3], t[5]
        p = point_in(t)
        ok, key = spaced(grid, p, LEAF_SPACING_CM)
        if not ok:
            continue
        j = plant_of(p[0])
        loose = rng.random() < LOOSE_SHARE
        mags = sorted(range(3), key=lambda i: abs(nn[i]))
        curved = abs(nn[mags[1]]) > .25  # on a rounded clipped edge
        upt = sub(up_axis, mul(nn, dot(up_axis, nn)))  # "upwards" along the surface: full on the faces, none on top
        # towards the clipped top edge the upward pull turns into a downward one: there the leaves
        # spill over the edge and hang down the face, so the face reaches right up into the edge
        band = clamp((p[2] - (zt_c - rr_c - 5.)) / (rr_c + 4.), 0., 1.)
        pull = .8 - 1.3 * band * band * (3 - 2 * band)
        on_top = region == 'top'
        for attempt in range(5 if region == 'face' else 8):  # near the clipped edges a leaf may need another heading
            rv = norm((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            tv = sub(rv, mul(nn, dot(rv, nn)))
            if dot(tv, tv) < 1e-4:
                continue
            tv = norm(tv)
            if attempt < 3:
                # shoots grow upwards before they are clipped: the pull fades smoothly from the faces
                # over the rounded edges to nothing on the clipped top, so the leaf direction changes
                # gradually across the top-to-side transition instead of in one step
                tv = norm(add(tv, mul(upt, pull)))
            elif curved and attempt >= 5:
                # last resort on a rounded edge: lie along the edge, where the surface is straight
                ax = [0., 0., 0.]
                ax[mags[0]] = 1. if tv[mags[0]] >= 0 else -1.
                tv = norm(add(mul(tv, .6), tuple(ax)))
            # on the clipped top the leaves are a little smaller and stand up more (cut shoot tips),
            # so the top reads as rough foliage like the faces, not as a flat layer of cards
            length = math.exp(rng.uniform(lo_len, hi_len)) * vigour[j][0] * (.62 if region == 'corner' else .74 if curved else .8 if on_top else 1.)
            off_n = rng.uniform(.3, 1.8) if on_top else rng.uniform(.5, 2.4)
            tol = CLIP_TOL_CM + (LOOSE_CM if loose else 0.)
            reach = (SHELL_CM + tol - off_n) / length
            phi_max = max(7., min(40. if on_top else 34., math.degrees(math.asin(clamp(reach, .1, 1.)))))
            phi = math.radians(rng.uniform(min(14., phi_max - 1.) if on_top else 6, phi_max))
            if curved:
                # on a rounded clipped edge the leaf follows the curve: it is tipped back into the
                # surface by half the angle the edge turns over its length (none along the edge, full
                # across it, full in every direction on a corner), and its base stands out by the
                # sagitta, so it neither sticks out of the clipped edge nor cuts into the mass
                share = 1. if region == 'corner' else clamp(1. - tv[mags[0]] ** 2, 0., 1.)
                r_eff = (rr_c + 1.6) / max(share, 1e-3)
                theta = math.asin(clamp(.5 * length / r_eff, 0., .95))
                off_n = clamp(max(off_n, r_eff * (1 - math.cos(theta)) + .3), .5, SHELL_CM + tol - .6)
                phi = math.radians(rng.uniform(3, 14)) - theta
            d = norm(add(mul(tv, math.cos(phi)), mul(nn, math.sin(phi))))
            up0 = norm(sub(nn, mul(d, dot(nn, d))))
            roll = math.radians(rng.uniform(-45, 45) if on_top else rng.uniform(-32, 32))
            up = norm(add(mul(up0, math.cos(roll)), mul(cross(d, up0), math.sin(roll))))
            base = add(p, mul(nn, off_n))
            if place_leaf(base, d, up, length, length * rng.uniform(*LEAF_ASPECT), tone(base[2], j), tol):
                grid.setdefault(key, []).append(p)
                placed += 1
                break

    # thin twigs in the leaf shell: the clipped stems the leaves grow on, seen in the gaps between
    # leaves (each starts inside the dark mass and ends under the outer leaves)
    pick = sampler({'under': .3, 'end': 1.2, 'top': 1., 'edge': 1.2, 'face': 1., 'corner': 1.2})
    twigs = int(outer / TWIG_AREA_CM2)
    twig_made = 0
    for _ in range(twigs * 3):
        if twig_made >= twigs:
            break
        t = tris[pick()]
        nn = t[3]
        p = point_in(t)
        upt = sub(up_axis, mul(nn, dot(up_axis, nn)))
        rv = (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))
        dirn = norm(add(add(mul(nn, .55), mul(upt, .6)), mul(rv, .35)))
        if dot(dirn, nn) < .25:
            continue
        start = sub(p, mul(nn, 1.2))
        for reach in (rng.uniform(5., 8.5), rng.uniform(3.5, 5.)):
            tip = add(start, mul(dirn, reach))
            if clipped(tip) < -.9 and fits([tip]):
                break
        else:
            continue
        midp = add(add(start, mul(dirn, reach * .5)), mul(upt, rng.uniform(-.4, .4)))
        r = rng.uniform(.26, .36)
        tube(bark, [(start, r), (midp, r * .78), (tip, r * .5)], 5)
        twig_made += 1

    # a few longer new shoots standing out of the clipped top and upper faces
    shoots = max(6, round(W * .045))
    made = 0
    used = set()  # one shoot per triangle of the mass
    pick = sampler({'under': 0., 'end': .5, 'top': 3., 'edge': 2., 'face': .6, 'corner': 0.})
    for _ in range(shoots * 40):
        if made >= shoots:
            break
        ti = pick()
        a, b, c, nn = tris[ti][:4]
        if ti in used or nn[2] < -.1 or a[2] < zb_c + .6 * (zt_c - zb_c):
            continue
        p = add(a, mul(add(sub(b, a), sub(c, a)), .33))
        reach = rng.uniform(6, 10)
        dirn = norm(add(mul(nn, .6), (rng.uniform(-.45, .45), rng.uniform(-.2, .2), rng.uniform(.6, 1.0))))
        tip = add(p, mul(dirn, reach))
        start = sub(p, mul(nn, 2.0))
        if not fits([tip, add(tip, (0, 0, 3))]):
            continue
        twig = Part('bark')
        tube(twig, [(start, .32), (p, .26), (add(p, mul(dirn, reach * .55)), .18), (tip, .11)], 5)
        specs = []
        side = 1
        for t in (.4, .62, .82, 1.0):
            q = add(p, mul(dirn, reach * t))
            s = norm(cross(dirn, (0, 0, 1)) if abs(dirn[2]) < .95 else (1, 0, 0))
            if t < 1:
                d = norm(add(mul(dirn, .6), mul(s, side * .8)))
                side = -side
            else:
                d = dirn
            up = sub((0, 0, 1), mul(d, dot((0, 0, 1), d)))
            up = norm(up) if dot(up, up) > .04 else norm(cross(s, d))
            length = rng.uniform(6.0, 8.0) if t > .8 else rng.uniform(7.0, 9.5)
            specs.append((q, d, up, length, length * rng.uniform(.38, .44)))
        trial = Part('tmp')
        for args in specs:
            leaf(trial, *args, rng)
        if not fits(trial.v + twig.v) or max(q[2] for q in trial.v + twig.v) > zt_o + HEDGE_TOP_GAP_CM:
            continue
        off = len(bark.v)
        bark.v += twig.v
        bark.f += [tuple(i + off for i in f) for f in twig.f]
        for args in specs:
            place_leaf(*args, 'new' if rng.random() < .6 else 'fresh', clip=None)
        used.add(ti)
        made += 1

    # the hedge top touches the contract height exactly
    foliage = [core, inner, leaves]
    top = max(p[2] for part in foliage + [bark] for p in part.v)
    k = (H - zb_o) / (top - zb_o)

    def zmap(p):
        return p if p[2] <= zb_o else (p[0], p[1], zb_o + (p[2] - zb_o) * k)
    for part in foliage + [bark]:
        part.v = [zmap(p) for p in part.v]
    # Last, once every leaf stands where it belongs: smooth out the few folded corners of the dark
    # mass (the tight cap corners, where neighbouring vertices were pushed apart by the swell), so
    # no exported triangle faces against its own shading normals. Only those vertices move.
    unfold(core)
    return {'trough': trough, 'core': core, 'inner': inner, 'bark': bark, 'leaves': leaves, 'plants': plants, 'zs': zs,
            'placed': placed, 'target': target, 'inner_made': inner_made, 'inner_target': inner_target,
            'shoots': made, 'twigs': twig_made, 'k': k}


# ----------------------------------------------------------------------------- textures (numpy)
def _lin(hexcode):
    s = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in s]


def _to_srgb(a):
    import numpy as np
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def _smooth(x, e0, e1):
    import numpy as np
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _waves(rng, n, kmin, kmax, count, stretch=(1., 1.)):
    """Sum of sinusoids with whole periods across n pixels (periodic), unit standard deviation."""
    import numpy as np
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    out = np.zeros((n, n), np.float32)
    for _ in range(count):
        while True:
            kx, ky = int(rng.integers(-kmax, kmax + 1) * stretch[0]), int(rng.integers(-kmax, kmax + 1) * stretch[1])
            if kmin <= math.hypot(kx, ky) <= kmax * max(stretch):
                break
        out += np.sin(2 * math.pi * (kx * x + ky * y) / n + rng.uniform(0, 2 * math.pi)).astype(np.float32)
    return out / max(float(out.std()), 1e-6)


def leaf_maps():
    """One 512 px cell of 2 x 4 leaf drawings (rows: deep, mid, fresh, light new growth; columns: two
    vein patterns), tiled 2 x 2. Returns (sRGB colour, height) arrays of TEX_PX square."""
    import numpy as np
    rng = np.random.default_rng(3861)
    n = CELL_PX
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32) + .5
    col = (X // SUB_W).astype(int)
    row = (Y // SUB_H).astype(int)
    lx = X - col * SUB_W
    ly = Y - row * SUB_H - SUB_H / 2
    t = (lx - DRAW_X0) / DRAW_LEN
    tc = np.clip(t, 0, 1)
    ts = np.array([p[0] for p in LEAF_PROFILE], np.float32)
    hs = np.array([p[1] for p in LEAF_PROFILE], np.float32)
    half = .5 * DRAW_ASPECT * DRAW_LEN * np.interp(tc, ts, hs)
    inside = (t >= 0) & (t <= 1) & (np.abs(ly) <= half)
    s = np.clip(np.abs(ly) / np.maximum(half, .5), 0, 1)
    base = np.array([_lin(LEAF_SRGB[r]) for r in LEAF_ROWS], np.float32)[row]
    spacing = np.where(col == 0, 17.0, 21.0)
    slant = np.where(col == 0, 1.0, 1.25)
    phase = (tc * DRAW_LEN - slant * np.abs(ly) * (1 + .35 * s)) / spacing
    # uneven vein spacing: a monotonic warp of the vein index (veins stay straight, gaps vary)
    phase = phase + .17 * np.sin(2 * math.pi * phase / 2.6 + row * 1.9 + col * .7)
    dist = (phase - np.round(phase)) * spacing / np.sqrt(1 + slant * slant)
    fade = _smooth(s, .07, .16) * (1 - _smooth(s, .72, .93)) * _smooth(tc, .03, .1) * (1 - _smooth(tc, .86, .96))
    vein = np.exp(-(dist / 1.1) ** 2) * fade * inside * (.75 + .25 * np.sin(2 * math.pi * phase / 3.7 + row))
    width = .7 + 1.3 * (1 - tc)
    mid = np.exp(-(ly / width) ** 2) * inside * (tc < .985)
    mottle = _waves(rng, n, 2, 9, 14)
    pucker = _waves(rng, n, 14, 30, 18)
    fine = rng.standard_normal((n, n)).astype(np.float32)
    rim = np.exp(-(((1 - s) * half) / 1.4) ** 2) * inside
    # blade tone: lighter along the midrib, darker towards the margin and the base, a warmer or a
    # cooler cast per vein pattern, a soft mottle; veins are pale and the tissue between them is
    # slightly puckered (darker just beside each vein)
    cast = np.where(col == 0, 1.0, -1.0)[..., None] * np.array([.07, .02, -.06], np.float32)
    c = base * (1 + cast) * (1 + .14 * (1 - s * s) - .10 * (1 - _smooth(tc, .0, .25)))[..., None]
    # a slightly yellower tip on the lighter rows, a little more mottle
    c = c * (1 + np.array([.06, .025, -.04], np.float32) * (_smooth(tc, .55, 1.) * (row >= 2))[..., None])
    c = c * (1 + .08 * mottle + .015 * fine)[..., None]
    beside = np.exp(-((np.abs(dist) - 2.2) / 1.6) ** 2) * fade * inside
    c = c * (1 - .07 * beside)[..., None]
    # veins are only a little paler than the blade (not printed lines); the margin is a touch darker,
    # where the blade turns, instead of a pale cut edge
    vein_col = base * 1.38 + np.array([.008, .01, 0.], np.float32)
    mid_col = base * 1.6 + np.array([.02, .024, .003], np.float32)
    c = c + (vein_col - c) * (.42 * vein)[..., None]
    c = c + (mid_col - c) * (.62 * mid)[..., None]
    c = c * (1 - .07 * rim)[..., None]
    c = c + np.array([.015, .012, 0.], np.float32) * (np.exp(-tc / .04) * inside)[..., None]
    outside = base * (.96 + .03 * mottle)[..., None]
    c = np.where(inside[..., None], c, outside)
    h = np.where(inside, .5 - .30 * mid - .14 * vein + .03 * pucker * fade + .03 * rim, .5)
    return np.tile(_to_srgb(c), (2, 2, 1)), np.tile(np.clip(h, 0, 1), (2, 2))


def _stamp(img, cy, cx, mask_fn, size, apply):
    """Apply a shape centred at (cy, cx) on a periodic image (wraps at the borders)."""
    import numpy as np
    n = img.shape[0]
    r = int(size) + 2
    rows = (np.arange(int(cy) - r, int(cy) + r + 1)) % n
    cols = (np.arange(int(cx) - r, int(cx) + r + 1)) % n
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    yy += int(cy) - cy
    xx += int(cx) - cx
    m = mask_fn(yy, xx)
    sl = np.ix_(rows, cols)
    img[sl] = apply(img[sl], m)


def _blade(yy, xx, ang, length, aspect, grow=0.):
    """Soft ovate leaf/chip mask (0..1) in a local window; grow widens it (for drop shadows)."""
    import numpy as np
    u = xx * math.cos(ang) + yy * math.sin(ang)
    w = -xx * math.sin(ang) + yy * math.cos(ang)
    t = u / length + .5
    tc = np.clip(t, 0, 1)
    half = .5 * aspect * length * np.clip(np.sin(math.pi * tc ** .8), 0, 1) ** .75 + grow
    inside = np.clip((half - np.abs(w)) / 1.2, 0, 1) * np.clip(np.minimum(t, 1 - t) * length / 1.2 + grow / 1.2, 0, 1)
    return inside, u, w, half


def shadow_foliage_map():
    """Dark interior foliage: overlapping leaf silhouettes in deep greens over shadow (512 px cell)."""
    import numpy as np
    rng = np.random.default_rng(3862)
    n = CELL_PX
    c = np.empty((n, n, 3), np.float32)
    c[:] = _lin('0c130a')
    c *= (1 + .15 * _waves(rng, n, 2, 8, 10))[..., None]
    greens = [_lin(h) for h in ('172512', '1d2e16', '24371b', '2a4020', '314a27', '1e2b17')]
    for _ in range(150):
        cy, cx = rng.uniform(0, n), rng.uniform(0, n)
        ang, length, asp = rng.uniform(0, 2 * math.pi), rng.uniform(140, 220), rng.uniform(.36, .46)
        colour = np.array(greens[int(rng.integers(len(greens)))], np.float32) * rng.uniform(.7, 1.1)
        size = length * .55

        def shade(region, m, ang=ang, length=length, asp=asp):
            sh, _, _, _ = _blade(*m, ang, length, asp, grow=4.0)
            return region * (1 - .45 * sh)[..., None]
        _stamp(c, cy, cx, lambda yy, xx: (yy, xx), size, shade)

        def draw(region, m, ang=ang, length=length, asp=asp, colour=colour):
            ins, u, w, half = _blade(*m, ang, length, asp)
            lit = colour * (1 + .12 * np.clip(1 - np.abs(w) / np.maximum(half, .5), 0, 1))[..., None]
            lit = lit * (1 + .25 * np.exp(-(w / 1.1) ** 2) * (np.abs(u) < .45 * length))[..., None]
            return region + (lit - region) * ins[..., None]
        _stamp(c, cy, cx, lambda yy, xx: (yy, xx), size, draw)
    # deep inside a clipped hedge little light arrives, but the leaves there are still green: dark
    # enough to read as shade, light enough not to read as holes
    return np.tile(_to_srgb(c * .95), (2, 2, 1))


def shade_leaf_map():
    """Shaded inner leaves: a mid-dark green with a soft mottle and faint streaks (512 px cell). The
    leaves are box-projected, so the pattern is only a tone variation, not a leaf drawing."""
    import numpy as np
    rng = np.random.default_rng(3865)
    n = CELL_PX
    c = np.empty((n, n, 3), np.float32)
    c[:] = _lin(FINISH['leaf_shade'][0])
    tone = .16 * _waves(rng, n, 2, 9, 12) + .07 * _waves(rng, n, 12, 40, 16) + .03 * rng.standard_normal((n, n)).astype(np.float32)
    c *= (1 + tone)[..., None]
    c *= (1 + np.array([.05, .02, -.04], np.float32) * _waves(rng, n, 2, 6, 6)[..., None])
    return np.tile(_to_srgb(c), (2, 2, 1))


def mulch_map():
    """Bark-mulch chips (about 0.7-2.7 cm) and crumbly soil between them (512 px cell)."""
    import numpy as np
    rng = np.random.default_rng(3863)
    n = CELL_PX
    c = np.empty((n, n, 3), np.float32)
    c[:] = _lin('2e2219')
    c *= (1 + .18 * _waves(rng, n, 3, 12, 12) + .10 * rng.standard_normal((n, n)).astype(np.float32))[..., None]
    browns = [_lin(h) for h in ('6e4c33', '7d573a', '5b3e2a', '8a6a4a', '6a6052', '4f3726', '957552', '74533a')]
    for _ in range(1300):
        cy, cx = rng.uniform(0, n), rng.uniform(0, n)
        ang, length, asp = rng.uniform(0, 2 * math.pi), rng.uniform(8, 52) * rng.uniform(.6, 1.), rng.uniform(.2, .55)
        colour = np.array(browns[int(rng.integers(len(browns)))], np.float32) * rng.uniform(.8, 1.15)
        fib = rng.uniform(2.5, 4.5)
        ph = rng.uniform(0, 2 * math.pi)
        size = length * .6

        def shade(region, m, ang=ang, length=length, asp=asp):
            sh, _, _, _ = _chip(*m, ang, length, asp, 2.5)
            return region * (1 - .5 * sh)[..., None]
        _stamp(c, cy, cx, lambda yy, xx: (yy, xx), size, shade)

        def draw(region, m, ang=ang, length=length, asp=asp, colour=colour, fib=fib, ph=ph):
            ins, u, w, half = _chip(*m, ang, length, asp, 0.)
            streak = 1 + .10 * np.sin(2 * math.pi * w / fib + ph) + .05 * np.sin(2 * math.pi * w / (fib * .43) + 2 * ph)
            edge = 1 - .22 * np.clip(1 - (half - np.abs(w)) / 2.0, 0, 1)
            lit = colour * (streak * edge)[..., None]
            return region + (lit - region) * ins[..., None]
        _stamp(c, cy, cx, lambda yy, xx: (yy, xx), size, draw)
    return np.tile(_to_srgb(c), (2, 2, 1))


def _chip(yy, xx, ang, length, asp, grow):
    """Elongated, blunt-ended mulch chip mask (superellipse)."""
    import numpy as np
    u = xx * math.cos(ang) + yy * math.sin(ang)
    w = -xx * math.sin(ang) + yy * math.cos(ang)
    a, b = length / 2 + grow, asp * length / 2 + grow
    th = np.arctan2(w / b, u / a)
    jag = 1 + .16 * np.sin(3 * th + length) + .09 * np.sin(5 * th + 23 * asp) + .05 * np.sin(9 * th + length * .7)
    r = ((np.abs(u) / a) ** 2.4 + (np.abs(w) / b) ** 1.8) * jag
    ins = np.clip((1 - r) * 4, 0, 1)
    half = b * np.clip(1 - (np.abs(u) / a) ** 2.4, 0, 1) ** (1 / 1.8)
    return ins, u, w, half


def bark_map():
    """Grey-brown young bark: fine streaks along the stem (U) and small pale lenticels (512 px cell)."""
    import numpy as np
    rng = np.random.default_rng(3864)
    n = CELL_PX
    c = np.empty((n, n, 3), np.float32)
    c[:] = _lin('665343')
    streak = _waves(rng, n, 6, 40, 24, stretch=(.08, 1.))
    c *= (1 + .13 * streak + .05 * _waves(rng, n, 2, 6, 8) + .04 * rng.standard_normal((n, n)).astype(np.float32))[..., None]
    pale = np.array(_lin('a39079'), np.float32)
    for _ in range(140):
        cy, cx = rng.uniform(0, n), rng.uniform(0, n)
        ln, wd = rng.uniform(5, 10), rng.uniform(1.4, 2.4)

        def draw(region, m, ln=ln, wd=wd):
            yy, xx = m
            ins = np.clip(1 - (xx / wd) ** 2 - (yy / ln) ** 2, 0, 1) ** .5
            return region + (pale - region) * (.7 * ins)[..., None]
        _stamp(c, cy, cx, lambda yy, xx: (yy, xx), ln, draw)
    return np.tile(_to_srgb(c), (2, 2, 1))


# ----------------------------------------------------------------------------- Blender side
def _image(name, pixels, data):
    import bpy
    import numpy as np
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    size = pixels.shape[0]
    tex = np.ones((size, size, 4), np.float32)
    tex[:, :, :3] = pixels if pixels.ndim == 3 else pixels[:, :, None]
    img = bpy.data.images.new(name, width=size, height=size, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def _textured(b, key, colour, height=None, bump=(.3, .001), rough=.6, specular=.4):
    """The material made by the builder for key, with an image base colour (and image relief)."""
    mat = b.material(key)
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = _image('Texture_' + key, colour, False)
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    if height is not None:
        hnode = nt.nodes.new('ShaderNodeTexImage')
        hnode.image = _image('Relief_' + key, height, True)
        hnode.extension = 'REPEAT'
        bn = nt.nodes.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump[0]
        if 'Distance' in bn.inputs:
            bn.inputs['Distance'].default_value = bump[1]
        nt.links.new(hnode.outputs['Color'], bn.inputs['Height'])
        nt.links.new(bn.outputs['Normal'], p.inputs['Normal'])
    if key in EXPORT_TILE_M:
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.label = 'export tile size'
        noise.inputs['Scale'].default_value = 300.0 / EXPORT_TILE_M[key]
    p.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in p.inputs:
        p.inputs['Specular IOR Level'].default_value = specular
    return mat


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
    colour, height = leaf_maps()
    # a low specular level keeps the leaves green under a bright, even sky instead of milky
    _textured(b, LEAF_MAT, colour, height, bump=(.3, .0008), rough=FINISH[LEAF_MAT][1], specular=.1)
    _textured(b, 'leaf_dark', shadow_foliage_map(), rough=FINISH['leaf_dark'][1], specular=.25)
    _textured(b, 'leaf_shade', shade_leaf_map(), rough=FINISH['leaf_shade'][1], specular=.2)
    _textured(b, 'soil', mulch_map(), rough=FINISH['soil'][1], specular=.3)
    _textured(b, 'bark', bark_map(), rough=FINISH['bark'][1], specular=.3)
    g = geometry(W, D, H, spacing)

    def emit(name, part, recalc, smooth, extra=()):
        # Bulk creation (foreach_set) instead of per-loop Python: the factory replaces every UV
        # layer with its own box projection before export, except an "authored_m" layer.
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
        if part.uv:
            author_leaf_uv(ob, part)
        return ob
    emit('planter.trough.mulch', g['trough'], True, False, ('soil',))
    emit('hedge.inner.canopy', g['core'], True, True)
    emit('hedge.inner.leaves', g['inner'], True, True)
    emit('hedge.trunks.stems', g['bark'], True, True)
    emit('hedge.leaves', g['leaves'], False, True)


def author_leaf_uv(ob, part):
    """Write each leaf's texture position to the exporter's authored UV layer.

    The exporter maps authored_m / tile + a per-island offset (sha256 of "<object>:<island>"), with
    islands numbered by their lowest vertex index; every leaf is one island and its vertices are
    contiguous, so island k is leaf k. Writing tile * (target - offset) makes every leaf land on its
    drawing whatever the offset."""
    from array import array
    from interior_engine.export.gltf_materials import AUTHORED_UV, tile_size_m
    me = ob.data
    tile = tile_size_m(me.materials[0])
    offsets = {}
    per_vertex = []
    for (u, v), k in zip(part.uv, part.isl):
        if k not in offsets:
            h = hashlib.sha256(f'{ob.name}:{k}'.encode('utf-8')).digest()
            offsets[k] = (h[0] / 255.0 * 2.0, h[1] / 255.0 * 2.0)
        ou, ov = offsets[k]
        per_vertex.append((tile * (u - ou), tile * (v - ov)))
    vi = array('i', [0]) * len(me.loops)
    me.loops.foreach_get('vertex_index', vi)
    flat = array('f')
    for i in vi:
        flat.extend(per_vertex[i])
    layer = me.uv_layers.new(name=AUTHORED_UV)
    layer.data.foreach_set('uv', flat)
    me.update()
