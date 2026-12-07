"""直跑楼梯（白蜡木）：两根按踏步实际坡度开齿的斜梁、带圆润踏步鼻的踏板与踢面板、嵌入式防滑条。

A straight-run stair with a balustrade on both sides, width W (X) x run D (Y) x rise H (Z), standing on the floor, foot of the flight
at the front (local -Y), top tread at the back (+Y) with its walking surface at the full height H.
It replaces the shared recipe, whose two sloping stringer boards did not follow the pitch of the steps
and showed through the treads as triangular wedges on the lower steps.

Layout, all real-scale centimetres:
* The rise drives the number of steps: n = round(H / 16.8) rises (11 at the default 184 cm, about
  16.7 cm each). Every rise ends on a tread, the last one being the top tread whose walking surface is
  the arrival level H (the last-step landing point). The going is G = (D - nosing - riser) / n, so the
  front of the first nosing is at the front of the box and the back of the top tread at its back.
* Treads: full width W, panel_thickness_cm thick, with a 2.5 cm nosing over the riser below. Front
  edges carry 4.5 mm rounded arrises, the rest 2.5 mm. A 14 mm wide, 4 mm deep groove 3 cm behind each
  nosing holds a flush graphite anti-slip insert (0.3 mm clear of the groove, 0.2 mm below the surface).
* Risers: 18 mm closed riser boards set back 1.2 cm from the tread ends. Riser k stands on the back
  of tread k-1 and carries the front of tread k (the first one stands on the floor).
* Stringers: two 4.4 cm cut stringers, outer faces 7 cm inside the tread ends. Their saw-tooth top
  is derived from the same rise and going as the steps: every horizontal seat lies 0.3 mm under its
  tread and every plumb cut 0.3 mm behind its riser, so nothing rises above the walking surface on
  any step. Below the notches the stringer keeps a 10 cm waist parallel to the pitch; it bears on the
  floor behind the first riser and ends in a plumb cut under the back of the top tread.
* Parts never share a face: supports stop 0.3 mm short of the parts they carry, tread backs stop
  2 mm in front of the riser back faces, inserts are 0.2 mm below the tread surface.
* Balustrade on both open sides, cut-string style (newels and balusters stand on the tread ends,
  1 cm inside them, outboard of the stringers): a 7 cm square newel on the first tread and one on
  tread k, 2 cm square balusters (3 or 4 per tread, every gap under 10 cm, all clear of the
  anti-slip groove and the next riser) with raked tops 0.3 mm under the rail, and a 5.4 x 4.4 cm
  ash handrail (flat underside with 6 mm rounded arrises, elliptical grip) whose top runs 90 cm plumb
  above the nosing line, cut plumb 0.3 mm short of both newels; the newel tops stand 3 cm above the
  rail. Newels, balusters: warm-white satin paint; handrail: the tread ash, grain along the rail.
  CONTRACT LIMIT: the rail and the top newel must stay under the contract height H (the top tread's
  walking surface is H itself), so the rail ends on the highest tread whose newel still fits (the top newel stands just behind
  that tread's anti-slip groove): tread k = 4 of 11 at the default 184 cm (newel top 179.8 cm), i.e.
  the lower five treads are railed (3 or 4 of 10 at the lowest height, 6 of 12 at the highest). A
  rail at a 90 cm guard height over the top tread would reach H + 90 = 274 cm, above the contract
  maximum height of 206.08 cm; the upper treads need the guard of the floor they arrive at.
* Step check: every rise is the same, H / n (16.73 cm at the default, first one included: the first
  tread top is at H / n above the floor, the floor-standing first riser is the same board as the
  others), and the last rise lands on the top tread at H.

Material: one original procedural light white-oiled ash (mean about sRGB 216/199/162, a light
straw tone instead of the earlier peach) for treads, risers, stringers and handrails (so risers match
the treads), only faint board-scale tone variation, straight rift-sawn grain with ring-porous earlywood pore bands, latewood, pore streaks and
fibre, generated here as a 512 px period tiled 2 x 2 into one 1024 px image (the export's seamless
pass leaves a half-tile-periodic image unchanged) plus a matching normal map. One period is 16 cm:
32 texels per cm. Every part has its own grain coordinates in the glTF step's AUTHORED_UV layer
(grain along the treads and risers, along the pitch on the stringers, folded over the edges; on the
handrails along the pitch and wrapped round the section by arc length, seam on the underside) and its
own offset into the image. The inserts are a plain matte graphite.

All sizes are centimetres in the finished frame and are mapped back through the contract calibration,
so the default fit and the calibrated fit used for edited parameters both land exactly on the contract
box [-W/2, -D/2, 0] .. [W/2, D/2, H]. width sets the tread length, depth the going, height the rise
(and the step count), panel_thickness_cm the tread thickness.
"""
import hashlib
import json
import math
from pathlib import Path

RISE_NOM = 16.8        # target rise; the step count follows the height
NOSE = 2.5             # nosing projection past the riser face
RISER_T = 1.8          # riser board thickness
RISER_END = 1.2        # riser ends set back from the tread ends
TREAD_BACK = 0.2       # tread back stops this far in front of the riser back face
AIR = 0.03             # supports stop this far short of the parts they carry
STRINGER_T = 4.4
STRINGER_IN = 7.0      # stringer outer face inside the tread ends
WAIST = 10.0           # stringer depth under the notch corners, square to the pitch
STRINGER_BACK = 0.5    # plumb cut inside the back of the top tread
GROOVE_AT = 3.0        # anti-slip groove front edge behind the nosing
GROOVE_W = 1.4
GROOVE_D = 0.4
INSERT_CLEAR = 0.03
INSERT_RECESS = 0.02
INSERT_END = 0.2       # insert ends inside the tread ends

TREAD_BEVEL = 0.45     # weight 1 (nosing); other tread edges use the weights below
W_NOSE, W_EDGE, W_LIP, W_GROOVE = 1.0, .55, .22, 0.0
RISER_BEVEL = 0.20
STRINGER_BEVEL = 0.30
INSERT_BEVEL = 0.05

# Balustrade on both open sides (cut-string style: newels and balusters stand on the tread ends).
RAIL_H = 90.0          # handrail top, measured plumb above the nosing line
RAIL_W = 5.4           # handrail section (square to the pitch): width
RAIL_T = 4.4           # handrail section: height
RAIL_SIDE = 2.2        # straight flank height of the handrail section above its underside
RAIL_RC = 0.6          # radius of the underside arrises
NEWEL = 7.0            # square newel post
NEWEL_OUT = 1.0        # newel outer face inside the tread end
NEWEL_ABOVE = 3.0      # newel top above the handrail top where the rail meets it
TOP_NEWEL_GAP = 1.0    # top newel front face behind the anti-slip groove
TOP_CLEAR = 0.2        # the top newel stays at least this far under the contract height
BAL = 2.0              # square baluster
BAL_FIRST = 6.2        # first baluster centre behind the nosing front (clear of the anti-slip groove)
BAL_PITCH = 9.8        # largest baluster spacing along a tread (gaps stay under 10 cm)
NEWEL_BEVEL = 0.40
BAL_BEVEL = 0.15

ASH = 'stair_oiled_ash_board'
ASH_SRGB = 'd8c7a2'    # light white-oiled ash; the earlier cbae86 rendered peach
ASH_ROUGH = .50
PAINT = 'stair_warm_white_paint'
PAINT_SRGB = 'ece6da'
PAINT_ROUGH = .45
INSERT = 'stair_graphite_antislip_insert'
INSERT_SRGB = '595b5a'
INSERT_ROUGH = .88
AUTHORED_UV = 'authored_m'
TEX_PX = 1024
BLOCK_CM = 16.0        # physical size of one 512 px texture period


# ----------------------------------------------------------------------------- layout (cm)
def steps(d, h):
    n = max(3, int(round(h / RISE_NOM)))
    return n, h / n, (d - NOSE - RISER_T) / n


def plan(w, d, h, t):
    """Every part as dict(name, kind, x0, x1, profile [(y, z)...], mat, bevel, weights, grain)."""
    n, R, G = steps(d, h)
    t = max(1.0, min(float(t), R - 4.0))
    y0 = -d / 2.0
    yf = lambda j: y0 + j * G                       # nosing front of tread j
    parts = []
    for j in range(n):
        zt = (j + 1) * R
        zb = zt - t
        a = yf(j)
        b = d / 2.0 if j == n - 1 else a + G + NOSE + RISER_T - TREAD_BACK
        g0, g1 = a + GROOVE_AT, a + GROOVE_AT + GROOVE_W
        prof = [(a, zb), (b, zb), (b, zt), (g1, zt), (g1, zt - GROOVE_D), (g0, zt - GROOVE_D), (g0, zt), (a, zt)]
        longw = [W_NOSE, W_EDGE, W_EDGE, W_LIP, W_GROOVE, W_GROOVE, W_LIP, W_NOSE]
        capw = [W_EDGE, W_EDGE, W_EDGE, W_LIP, W_LIP, W_LIP, W_EDGE, W_EDGE]
        parts.append(dict(name=f'ash.tread.{j:02d}', kind='tread', x0=-w / 2, x1=w / 2, profile=prof,
                          mat=ASH, bevel=TREAD_BEVEL, segments=3, weights=(longw, capw),
                          grain=('x', a, b, zb, zt)))
        c = INSERT_CLEAR
        parts.append(dict(name=f'antislip.insert.{j:02d}', kind='insert', x0=-w / 2 + INSERT_END,
                          x1=w / 2 - INSERT_END,
                          profile=[(g0 + c, zt - GROOVE_D + c), (g1 - c, zt - GROOVE_D + c),
                                   (g1 - c, zt - INSERT_RECESS), (g0 + c, zt - INSERT_RECESS)],
                          mat=INSERT, bevel=INSERT_BEVEL, segments=1, weights=None, grain=None))
        ra = yf(j) + NOSE
        rb = ra + RISER_T
        r0 = 0.0 if j == 0 else j * R + AIR
        r1 = zb - AIR
        parts.append(dict(name=f'ash.riser.{j:02d}', kind='riser', x0=-w / 2 + RISER_END, x1=w / 2 - RISER_END,
                          profile=[(ra, r0), (rb, r0), (rb, r1), (ra, r1)], mat=ASH, bevel=RISER_BEVEL,
                          segments=2, weights=None, grain=('xv', ra, rb, r0, r1)))
    # Cut stringer: seats under every tread, plumb cuts behind every riser.
    yc = [yf(j) + NOSE + RISER_T + AIR for j in range(n)]
    zs = [(j + 1) * R - t - AIR for j in range(n)]
    y_end = d / 2.0 - STRINGER_BACK
    slope = R / G
    theta = math.atan2(R, G)
    drop = WAIST / math.cos(theta)
    corner_y, corner_z = yc[1], zs[0]                  # notch corners lie on this pitch line
    zbot = lambda y: corner_z + (y - corner_y) * slope - drop
    y_foot = corner_y + (drop - corner_z) / slope
    assert yc[0] + 3.0 < y_foot < y_end - 3.0, (yc[0], y_foot, y_end)
    prof = [(yc[0], 0.0), (y_foot, 0.0), (y_end, zbot(y_end)), (y_end, zs[n - 1])]
    for j in range(n - 1, 0, -1):
        prof += [(yc[j], zs[j]), (yc[j], zs[j - 1])]
    prof.append((yc[0], zs[0]))
    assert zbot(y_end) < zs[n - 1] - 3.0
    xo = w / 2 - STRINGER_IN
    for side, (x0, x1) in (('left', (-xo, -xo + STRINGER_T)), ('right', (xo - STRINGER_T, xo))):
        parts.append(dict(name=f'ash.cut.stringer.{side}', kind='stringer', x0=x0, x1=x1, profile=prof,
                          mat=ASH, bevel=STRINGER_BEVEL, segments=2, weights=None,
                          grain=('pitch', theta, -xo if side == 'left' else xo, -1 if side == 'left' else 1)))
    parts += balustrade(w, d, h, n, R, G)
    return parts


def balustrade_layout(w, d, h, n, R, G):
    """Newel and baluster stations of one side (cm). Rail top = nosing line + RAIL_H."""
    y0 = -d / 2.0
    yf = lambda j: y0 + j * G
    theta = math.atan2(R, G)
    nose = lambda y: R + (y - y0) * R / G               # nosing line through every nosing top edge
    rail_top = lambda y: nose(y) + RAIL_H
    nb = max(2, int(math.ceil(G / BAL_PITCH)))          # balusters per tread
    s = G / nb
    post = lambda j: (yf(j) + BAL_FIRST + .5 * s - NEWEL / 2, yf(j) + BAL_FIRST + .5 * s + NEWEL / 2)
    # The top newel stands just behind the anti-slip groove, as far forward as it can, so that it
    # (and the rail) fit under the contract height H on the highest possible tread: a rail at full
    # guard height over the upper treads would rise above H.
    top_post = lambda j: (yf(j) + GROOVE_AT + GROOVE_W + TOP_NEWEL_GAP,
                          yf(j) + GROOVE_AT + GROOVE_W + TOP_NEWEL_GAP + NEWEL)
    k = None
    for j in range(2, n - 1):
        if rail_top(top_post(j)[0]) + NEWEL_ABOVE <= h - TOP_CLEAR:
            k = j
    assert k is not None, (w, d, h)
    p0, pk = post(0), top_post(k)
    bal = [yf(0) + BAL_FIRST + i * s for i in range(2, nb)]
    for j in range(1, k):
        bal += [yf(j) + BAL_FIRST + i * s for i in range(nb)]
    tread_top = lambda y: (int(math.floor((y - y0) / G)) + 1) * R
    return dict(theta=theta, rail_top=rail_top, k=k, s=s, nb=nb, posts=(p0, pk), balusters=bal,
                tread_top=tread_top, rail=(p0[1] + AIR, pk[0] - AIR),
                post_tops=(rail_top(p0[1]) + NEWEL_ABOVE, rail_top(pk[0]) + NEWEL_ABOVE))


def rail_section():
    """Handrail section square to the pitch: (x, n), n = 0 at the top of the rail, n < 0 below."""
    a, rc, top = RAIL_W / 2.0, RAIL_RC, RAIL_T - RAIL_SIDE
    pts = []
    for i in range(4):                                  # right underside arris
        t = math.radians(-90 + 30 * i)
        pts.append((a - rc + rc * math.cos(t), -RAIL_T + rc + rc * math.sin(t)))
    for i in range(13):                                 # elliptical grip, right flank over the top
        t = math.radians(15 * i)
        pts.append((a * math.cos(t), -top + top * math.sin(t)))
    for i in range(4):                                  # left underside arris
        t = math.radians(180 + 30 * i)
        pts.append((-a + rc + rc * math.cos(t), -RAIL_T + rc + rc * math.sin(t)))
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    if math.dist(out[0], out[-1]) < 1e-6:
        out.pop()
    return out


def box_prism(x0, x1, profile):
    m = len(profile)
    verts = [(x, y, z) for x in (x0, x1) for y, z in profile]
    faces = [tuple(reversed(range(m))), tuple(range(m, 2 * m))]
    faces += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
    return verts, faces


def balustrade(w, d, h, n, R, G):
    L = balustrade_layout(w, d, h, n, R, G)
    theta, rail_top = L['theta'], L['rail_top']
    sec = rail_section()
    kc = 1.0 / math.cos(theta)                           # plumb distance per unit distance square to the pitch
    under = lambda y: rail_top(y) - RAIL_T * kc        # flat underside of the rail
    parts = []
    for side, sx in (('left', -1.0), ('right', 1.0)):
        xc = sx * (w / 2.0 - NEWEL_OUT - NEWEL / 2.0)
        # newels: bottom on tread 0, top on tread k, each a separate square post standing on its tread
        for tag, (ya, yb), ztop in (('bottom', L['posts'][0], L['post_tops'][0]),
                                    ('top', L['posts'][1], L['post_tops'][1])):
            zb = L['tread_top'](.5 * (ya + yb)) + AIR
            parts.append(dict(name=f'paint.newel.{tag}.{side}', kind='newel', x0=xc - NEWEL / 2, x1=xc + NEWEL / 2,
                              profile=[(ya, zb), (yb, zb), (yb, ztop), (ya, ztop)], mat=PAINT,
                              bevel=NEWEL_BEVEL, segments=3, weights=None, grain=None))
        # balusters: one mesh per side, raked tops 0.3 mm under the rail
        verts, faces = [], []
        for yc in L['balusters']:
            ya, yb = yc - BAL / 2, yc + BAL / 2
            zb = L['tread_top'](yc) + AIR
            v, f = box_prism(xc - BAL / 2, xc + BAL / 2,
                             [(ya, zb), (yb, zb), (yb, under(yb) - AIR), (ya, under(ya) - AIR)])
            base = len(verts)
            verts += v
            faces += [tuple(base + i for i in face) for face in f]
        parts.append(dict(name=f'paint.balusters.{side}', kind='baluster', verts=verts, faces=faces,
                          mat=PAINT, bevel=BAL_BEVEL, segments=2, weights=None, grain=None))
        # handrail: the section swept along the pitch, cut plumb against the two newels
        ys = L['rail']
        verts = [(xc + px, y, rail_top(y) + pn * kc) for y in ys for px, pn in sec]
        m = len(sec)
        faces = [tuple(reversed(range(m))), tuple(range(m, 2 * m))]
        faces += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
        parts.append(dict(name=f'ash.handrail.{side}', kind='rail', verts=verts, faces=faces, mat=ASH,
                          bevel=None, segments=0, weights=None,
                          grain=('rail', theta, xc, rail_top(0.0), math.tan(theta))))
    return parts


def prism(part):
    """Closed prism: the (y, z) profile extruded along X. verts (cm), faces."""
    if 'verts' in part:
        return part['verts'], part['faces']
    prof = part['profile']
    n = len(prof)
    verts = [(x, y, z) for x in (part['x0'], part['x1']) for y, z in prof]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def edge_weights(part, edges):
    """Bevel weight per mesh edge (pairs of prism vertex indices)."""
    longw, capw = part['weights']
    n = len(part['profile'])
    out = []
    for a, b in edges:
        ia, ib = a % n, b % n
        if a // n != b // n:
            out.append(longw[ia])
        else:
            lo, hi = min(ia, ib), max(ia, ib)
            seg = hi if (lo == 0 and hi == n - 1) else lo
            out.append(capw[seg])
    return out


# ----------------------------------------------------------------------------- grain coordinates
def grain_uv(part, x, y, z, normal):
    """Grain coordinates (cm): U along the grain, V across it, folded over the edges."""
    g = part['grain']
    ax = max(range(3), key=lambda k: abs(normal[k]))
    if g[0] == 'x':                                    # tread: grain along X, face up
        _, a, b, zb, zt = g
        if ax == 2:
            return x, y
        if ax == 1:
            return (x, a - (zt - z)) if normal[1] < 0 else (x, b + (zt - z))
        sx = 1 if normal[0] > 0 else -1
        return x + sx * (zt - z), y
    if g[0] == 'xv':                                   # riser: grain along X, face to the front
        _, a, b, z0, z1 = g
        if ax == 1:
            return x, z
        if ax == 2:
            return (x, z1 + (y - a)) if normal[2] > 0 else (x, z0 - (y - a))
        sx = 1 if normal[0] > 0 else -1
        return x + sx * (y - a), z
    if g[0] == 'rail':                                 # handrail end caps only (see rail_uv)
        theta, xc = g[1], g[2]
        c, s = math.cos(theta), math.sin(theta)
        u = y * c + z * s
        v = -y * s + z * c
        if ax == 0:
            return u, v + (x - xc)
        if ax == 1:                                    # plumb end cuts (hidden against the newels)
            return x, v
        return u, (x - xc) + (v if normal[2] > 0 else -v)
    _, theta, xo, so = g                               # stringer: grain along the pitch
    c, s = math.cos(theta), math.sin(theta)
    u = y * c + z * s
    v = -y * s + z * c
    if ax == 0:
        return u, v
    return u, v + so * (x - xo)


def rail_perimeter():
    """Cumulative arc length (cm) round the handrail section at each section point, and the total."""
    sec = rail_section()
    acc = [0.0]
    for i in range(1, len(sec)):
        acc.append(acc[-1] + math.dist(sec[i - 1], sec[i]))
    return sec, acc, acc[-1] + math.dist(sec[-1], sec[0])


def rail_uv_cm(part, cos, polys):
    """Handrail grain coordinates (cm) per polygon loop: U along the pitch, V the arc length round
    the section, so the grain wraps the rounded grip at one constant scale without folds (folding
    the flank and top projections into each other squeezed V to almost nothing on the 45 degree
    shoulders, which stretched single pore texels into visible blocks). The seam lies on the
    flat underside; the plumb end caps (hidden against the newels) keep a planar projection.

    cos: vertex coordinates (cm); polys: [(normal, [vertex index, ...]), ...]."""
    _, theta, xc, za, ta = part['grain']
    c, s = math.cos(theta), math.sin(theta)
    sec, acc, total = rail_perimeter()
    m = len(sec)

    def station(x, y, z):
        px, pn = x - xc, (z - (za + y * ta)) * c       # back to the section frame (pn square to the pitch)
        return min(range(m), key=lambda k: (sec[k][0] - px) ** 2 + (sec[k][1] - pn) ** 2)
    ks = [station(*p) for p in cos]
    out = []
    for normal, vids in polys:
        along = abs(normal[1] * c + normal[2] * s) / (math.sqrt(sum(q * q for q in normal)) or 1.0)
        if along > .5:                                 # plumb end cut
            out.append([grain_uv(part, *cos[i], normal) for i in vids])
            continue
        kk = [ks[i] for i in vids]
        wrap = (m - 1) in kk and 0 in kk
        out.append([(cos[i][1] * c + cos[i][2] * s,
                     total if (wrap and k == 0) else acc[k]) for i, k in zip(vids, kk)])
    return out


def part_offset(name):
    h = hashlib.sha256(f'402:{name}'.encode()).digest()
    return h[0] / 255.0, h[1] / 255.0


# ----------------------------------------------------------------------------- material
def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _to_srgb(a):
    import numpy as np
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def ash_block(seed=402, n=TEX_PX // 2, rings=40):
    """One periodic n x n period of rift-sawn ash: linear colour (n, n, 3) and relief (m).

    Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    s = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(s, s)
    ph = rng.uniform(0, tau, 16)
    wander = (.0070 * np.sin(tau * (U + .25 * np.sin(tau * V + ph[0])) + ph[1])
              + .0035 * np.sin(tau * (2 * U + V) + ph[2])
              + .0012 * np.sin(tau * (4 * U - V) + ph[3])
              + .0030 * np.sin(tau * 2 * V + ph[4]))
    width = rng.lognormal(0, .30, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.70, 1.15, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.clip(1.0 - into / .38, 0, 1) ** 1.4 * depth[idx]      # ring-porous earlywood band
    late = np.exp(-(1 - into) / .07) * .6                             # dense latewood at the ring end

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    pores = (streaks(.002 + .040 * np.minimum(early, 1), 7)
             + .6 * streaks(.0005 + .010 * np.minimum(early, 1), 18)
             + .20 * streaks(.0006, 30))
    pores = np.minimum(pores, 1.4)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    # gentle board-to-board tone only: stronger low-frequency terms read as blotchy bands from afar
    tone = (.016 * np.sin(tau * V + ph[5]) + .007 * np.sin(tau * 2 * V + ph[6])
            + .005 * np.sin(tau * U + ph[7]) + .004 * np.sin(tau * (U + 2 * V) + ph[8]))
    shade = 1 - .28 * early - .14 * late - .22 * pores + .020 * fibre + tone
    shade = shade / shade.mean()
    tint = np.array(_lin(ASH_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.02, -.01, -.20])[None, None, :])
    relief = -(10e-6 * np.minimum(early, 1) + 28e-6 * np.minimum(pores, 1))
    return np.clip(col, 0, 1), relief


def ash_material():
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(ASH)
    if mat is not None and any(nd.type == 'TEX_IMAGE' for nd in mat.node_tree.nodes):
        return mat
    col, relief = ash_block()
    n = col.shape[0]
    mat = mat or bpy.data.materials.new(ASH)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tex = np.ones((2 * n, 2 * n, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(col), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + ASH, width=2 * n, height=2 * n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    dx = BLOCK_CM / 100 / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * dx)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dx)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(nrm * .5 + .5, (2, 2, 1))
    nimg = bpy.data.images.new('Relief_' + ASH, width=2 * n, height=2 * n, alpha=False, is_data=True)
    nimg.colorspace_settings.name = 'Non-Color'
    nimg.pixels.foreach_set(tex.ravel())
    nimg.pack()
    nnode = nt.nodes.new('ShaderNodeTexImage')
    nnode.image = nimg
    nnode.extension = 'REPEAT'
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nnode.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = ASH_ROUGH
    mean = [float(c) for c in col.reshape(-1, 3).mean(0)]
    mat.diffuse_color = (*mean, 1)
    return mat


def plain_material(name, srgb, rough):
    import bpy
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = _lin(srgb)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = rough
    mat.diffuse_color = (*lin, 1)
    return mat


# ----------------------------------------------------------------------------- UVs
def export_frame(material, obname):
    tile, shift = .25, (0.0, 0.0)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{obname}:0')
    except Exception:
        h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
        shift = (h[0] / 255 * 2, h[1] / 255 * 2)
    return tile, shift


def author_uv(mesh, part, to_cm, tile, shift):
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    ou, ov = part_offset(part['name'])
    cos = [to_cm(v.co) for v in mesh.vertices]
    if part['kind'] == 'rail':
        polys = list(mesh.polygons)
        uvs = rail_uv_cm(part, cos, [(tuple(p.normal), [mesh.loops[li].vertex_index for li in p.loop_indices])
                                     for p in polys])
        for poly, puv in zip(polys, uvs):
            for li, (u, v) in zip(poly.loop_indices, puv):
                U = .5 * u / BLOCK_CM + ou
                V = .5 * v / BLOCK_CM + ov
                layer.data[li].uv = ((U - shift[0]) * tile, (V - shift[1]) * tile)
        return
    for poly in mesh.polygons:
        nrm = tuple(poly.normal)
        for li in poly.loop_indices:
            x, y, z = cos[mesh.loops[li].vertex_index]
            u, v = grain_uv(part, x, y, z, nrm)
            U = .5 * u / BLOCK_CM + ou
            V = .5 * v / BLOCK_CM + ov
            layer.data[li].uv = ((U - shift[0]) * tile, (V - shift[1]) * tile)


# ----------------------------------------------------------------------------- build
def fit_of(n, dims):
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = list(ref['fit_scale'])
        shift = [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('panel_thickness_cm', 4.0))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    ash = ash_material()
    plain_material(INSERT, INSERT_SRGB, INSERT_ROUGH)
    plain_material(PAINT, PAINT_SRGB, PAINT_ROUGH)
    for part in plan(w, d, h, t):
        verts, faces = prism(part)
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, part['mat'], recalc=True)
        me = ob.data
        if part['kind'] == 'rail':
            # The rounded section is modelled in the profile; smooth along it, flat plumb end cuts
            # (an edge next to a flat face is split, so the end caps keep their own flat normal).
            tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
            tri.min_vertices = 5
            bpy.context.view_layer.update()
            graph = bpy.context.evaluated_depsgraph_get()
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph,
                                                   preserve_all_data_layers=True)
            ob.modifiers.clear()
            ob.data = mesh
            g = part['grain']
            along = (0.0, math.cos(g[1]), math.sin(g[1]))
            for poly in mesh.polygons:
                nn = [poly.normal[k] / scale[k] for k in range(3)]
                ln = math.sqrt(sum(c * c for c in nn)) or 1.0
                poly.use_smooth = abs(sum(nn[k] * along[k] for k in range(3))) / ln < .5
            mesh.update()
            tile, frame = export_frame(ash, ob.name)
            author_uv(mesh, part, to_cm, tile, frame)
            continue
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['bevel'] / 100 / max(scale)
        mod.segments = part['segments']
        mod.use_clamp_overlap = True
        mod.harden_normals = False
        if part['weights'] is not None:
            values = edge_weights(part, [tuple(e.vertices) for e in me.edges])
            attr = me.attributes.get('bevel_weight_edge') or me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
            attr.data.foreach_set('value', values)
            me.update()
            mod.limit_method = 'WEIGHT'
            if hasattr(mod, 'edge_weight'):
                mod.edge_weight = 'bevel_weight_edge'
        else:
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(25)
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear()
        ob.data = mesh
        if part['grain'] is not None:
            tile, frame = export_frame(ash, ob.name)
            author_uv(mesh, part, to_cm, tile, frame)
