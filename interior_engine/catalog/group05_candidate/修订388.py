"""铰接阁楼检修口（下翻式）：浅色油蜡白蜡木衬框与翻盖、暖白一体式压线框、黑色铰链与杆操作扣锁。

A drop-down loft hatch for a ceiling, seen mainly from the room below. Local -Y is the front, the
contract box is [-W/2, -D/2, -H] .. [W/2, D/2, 0]: z = 0 is the attic-side top of the lining, the
room-side face of the trim is the bottom plane z = -H.

Construction, from the room side up:

* Trim (architrave): ONE closed, mitred ring of warm-white painted moulding, 18 mm thick, whose
  outer edge is the full W x D footprint. Its inner edge stands 3 mm back from the lining (a
  "quirk", as architraves are fixed), with a soft rounded outer edge, an eased inner edge and
  eased (2.5 mm) mitre corners.
* Lining: ONE closed ring of 18 mm oiled-ash boards, mitred at the corners, whose inner faces are
  the clear opening (opening_width_cm x opening_height_cm). It stands on the back of the trim
  (let 0.5 mm into it) and runs up to z = 0. Its arrises and the four mitre corners are rounded
  (1.5-2 mm), so no edge is knife-sharp; the ring has no butt joints for light to leak through.
  Its grain is authored per board, so each board's grain runs along its own length and changes
  direction at the mitres.
* Lid: a separate oiled-ash panel (panel_thickness_cm thick) sized to the opening less a 5 mm
  shadow gap all round, its room face 1.5 mm above the ceiling plane (so the trim, the lining's
  edge and the dark gap read as three steps from below). Small real-scale arrises on every edge.
* Hinges: two cranked black-steel hinges on the front (-Y) edge, axis just below the lid face in
  the gap, so the lid swings down into the room. Each has a five-knuckle barrel with domed ends
  across the gap, a round-cornered leaf screwed under the lid (three dome screws) and a leaf on the
  lining's inner face. The barrel is let into the lid and lining corners (mortise), the leaves
  0.3 mm into the surfaces they are screwed to.
* Pole-operated latch at the back (+Y) edge: on the room side a round rose, boss and a pole eye
  (the ring a hatch pole hooks into); on the attic side the cam it turns. Its round-ended tongue
  reaches into a black steel keeper (a U-channel striker screwed to the lining face with two dome
  screws, its bottom ledge let 0.3 mm into the stop bead top) and rests 0.6 mm over the ledge, so
  the lid cannot drop until the cam is turned; it stays 1.2 mm clear of the keeper's back plate
  and 0.6 mm under its lip. A hex nut caps the cam spindle.
* Stop bead: a mitred warm-white painted bead ring (16 x 14 mm, rounded top arris) round the
  inside of the lining just above the closed lid (1 mm draught gap), let 0.5 mm into the lining.
  The lid overlaps it by 11 mm all round; it is what the lid closes up against and what the
  keeper sits on. Painted like the trim so it reads clearly against the ash lining.

Every length is centimetres in the finished frame and mapped back through the contract calibration,
so the default fit and the calibrated fit used for edited parameters both land exactly on the
contract box. Board, trim, hardware and gap sizes are real-scale; width/depth/height and the
opening follow the parameters. The opening is clamped only when it would leave less than 2.9 cm of
trim each side (the contract allows an opening wider than the outer size); its effect is kept
everywhere else.

Material: one generated, tileable light-ash grain (ring-porous earlywood bands, crisp ring lines,
open pore dashes, slow figure drift) with a matching bump relief; generated in half-tile blocks
and laid 2 x 2 so the export bake's half-tile seam cross-fade leaves it unchanged. Nothing is
downloaded.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------- real-scale sizes (cm)
TT = 1.8          # trim thickness
QUIRK = 0.3       # trim inner edge set back from the lining face
LT = 1.8          # lining board thickness
EMB = 0.05        # let-in of the lining into the trim and of the bead into the lining
LIFT = 0.15       # lid room face above the ceiling plane (trim back)
GAP = 0.5         # shadow gap between lid edge and lining
BEAD_W = 1.6      # stop bead width (into the opening); the lid overlaps it by BEAD_W - GAP
BEAD_H = 1.4      # stop bead height
BEAD_CLEAR = 0.1  # draught gap between lid top and bead
MIN_BORDER = QUIRK + LT + 0.8   # least trim width from the opening edge to the outer edge
LID_EASE = 0.15   # lid arris
LEAF_EASE = 0.04
TRIM_RC = 0.35    # eased vertical (mitre) corners of the trim ring
LINING_RC = 0.25  # ... of the lining boards
BEAD_RC = 0.15    # ... of the stop bead
KEEP_T = 0.25     # keeper (striker) steel thickness
KEEP_HW = 2.4     # keeper half width along the latch edge
KEEP_LET = 0.03   # keeper let into the lining face and into the bead top
LEAF_RC = 0.45    # rounded corners of the hinge leaves

WOOD = 'hatch_oiled_ash'
PAINT = 'hatch_warm_white_paint'
METAL = 'hatch_black_hardware'
WOOD_SRGB = 'caa974'      # warm light oak/ash, yellow- not pink-leaning (the earlier recipe's wood
                          # read pink; 'ceb88c' rendered washed-out cream next to the white trim)
WOOD_ROUGH = .55
PAINT_SRGB = 'efebe2'
PAINT_ROUGH = .50
METAL_SRGB = '2c2e30'
METAL_ROUGH = .40

AUTHORED_UV = 'authored_m'
TEX_PX = 1024

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-388.json'


# ---------------------------------------------------------------- mesh helpers (cm)
def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b, c = verts[f[i]], verts[f[i + 1]]
            vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                    + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return vol / 6.0


def outward(verts, faces, extra=None):
    """Reverse every face (and its per-corner data) when the solid is inside out."""
    if signed_volume(verts, faces) >= 0:
        return faces, extra
    faces = [tuple(reversed(f)) for f in faces]
    if extra is not None:
        extra = [tuple(reversed(e)) for e in extra]
    return faces, extra


def cuboid(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    assert x1 > x0 and y1 > y0 and z1 > z0, (lo, hi)
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def plate(lo, hi, r, axis='z', steps=4):
    """Closed slab between lo and hi whose four edges parallel to `axis` are rounded (radius r),
    like a pressed hinge leaf. Caps are single n-gons; the export triangulates them."""
    ax = 'xyz'.index(axis)
    ua, va = [k for k in range(3) if k != ax]
    u0, u1, v0, v1 = lo[ua], hi[ua], lo[va], hi[va]
    r = min(r, (u1 - u0) / 2 - 1e-4, (v1 - v0) / 2 - 1e-4)
    loop = []
    for cu, cv, a0 in ((u0 + r, v0 + r, 180), (u1 - r, v0 + r, 270), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90.0 * i / steps)
            loop.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    verts = []
    for t in (lo[ax], hi[ax]):
        for u, v in loop:
            p = [0.0, 0.0, 0.0]
            p[ax], p[ua], p[va] = t, u, v
            verts.append(tuple(p))
    n = len(loop)
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    faces, _ = outward(verts, faces)
    return verts, faces


def extrude_x(prof, caps, x0, x1):
    """Closed prism of a (y, z) profile between x0 and x1. prof: counter-clockwise loop seen from
    +x; caps: convex pieces (index tuples into prof, same winding) that tile the profile without
    adding vertices, so the solid stays manifold with no T-junctions."""
    n = len(prof)
    verts = [(x, y, z) for x in (x0, x1) for y, z in prof]
    faces = [tuple(n + i for i in c) for c in caps]                 # +x cap
    faces += [tuple(reversed(c)) for c in caps]                     # -x cap
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces, _ = outward(verts, faces)
    return verts, faces


def lathe(centre, axis, profile, segs):
    """Closed solid of revolution. profile: (radius, t) from pole to pole, t along +axis."""
    cx, cy, cz = centre
    ax = 'xyz'.index(axis)
    others = [k for k in range(3) if k != ax]
    verts, rings = [], []
    for r, t in profile:
        if r < 1e-9:
            p = [cx, cy, cz]
            p[ax] += t
            rings.append([len(verts)])
            verts.append(tuple(p))
            continue
        ring = []
        for j in range(segs):
            a = 2 * math.pi * (j + .5) / segs
            p = [cx, cy, cz]
            p[ax] += t
            p[others[0]] += r * math.cos(a)
            p[others[1]] += r * math.sin(a)
            ring.append(len(verts))
            verts.append(tuple(p))
        rings.append(ring)
    assert len(rings[0]) == 1 and len(rings[-1]) == 1, 'lathe profile must start and end on the axis'
    faces = []
    for ra, rb in zip(rings, rings[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            f = [ra[j % len(ra)], ra[k % len(ra)], rb[k % len(rb)], rb[j % len(rb)]]
            f = list(dict.fromkeys(f))
            faces.append(tuple(f))
    faces, _ = outward(verts, faces)
    return verts, faces


def torus(centre, axis, R, r, seg_major=32, seg_minor=12):
    cx, cy, cz = centre
    ax = 'xyz'.index(axis)
    u_ax, v_ax = [k for k in range(3) if k != ax]
    verts = []
    for i in range(seg_major):
        a = 2 * math.pi * i / seg_major
        for j in range(seg_minor):
            b = 2 * math.pi * j / seg_minor
            rr = R + r * math.cos(b)
            p = [cx, cy, cz]
            p[u_ax] += rr * math.cos(a)
            p[v_ax] += rr * math.sin(a)
            p[ax] += r * math.sin(b)
            verts.append(tuple(p))
    faces = []
    for i in range(seg_major):
        i2 = (i + 1) % seg_major
        for j in range(seg_minor):
            j2 = (j + 1) % seg_minor
            faces.append((i * seg_minor + j, i2 * seg_minor + j, i2 * seg_minor + j2, i * seg_minor + j2))
    faces, _ = outward(verts, faces)
    return verts, faces


def ring_sweep(points, phases=None, rc=0.0, csteps=3):
    """Closed mitred rectangular ring. points: (hx, hy, z, s) per profile point (closed loop),
    hx/hy the half extents of that profile point's rectangle, s its arc length along the profile.
    rc > 0 eases the four vertical corners (the mitres) with a round of that radius in csteps
    segments, so no corner of a board or moulding is knife-sharp.
    Returns verts, faces and per-face corner UVs in metres (grain along each side's length; the
    corner round is split at the mitre, half to each board)."""
    per = csteps + 1 if rc > 0 else 1
    centres = ((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90))
    verts = []
    for hx, hy, z, _ in points:
        for sx, sy, a0 in centres:
            cx, cy = sx * (hx - rc), sy * (hy - rc)
            for i in range(per):
                a = math.radians(a0 + 90.0 * i / csteps) if per > 1 else 0.0
                verts.append((cx + rc * math.cos(a), cy + rc * math.sin(a), z))
    m = 4 * per
    # side owning each segment of the loop: corner c's arc segments go half to side c-1, half
    # to side c; the straight run after corner c is side c (0 front, 1 right, 2 back, 3 left).
    owner = []
    for c in range(4):
        for i in range(per - 1):
            owner.append((c - 1) % 4 if i < (per - 1) / 2 else c)
        owner.append(c)
    n = len(points)
    total = points[-1][3] + math.dist(points[-1][:3], points[0][:3])
    phases = phases or [(0, 0)] * 4
    faces, uvs = [], []
    for k in range(n):
        k2 = (k + 1) % n
        s0, s1 = points[k][3], (points[k2][3] if k2 else total)
        for j in range(m):
            j2 = (j + 1) % m
            f = (m * k + j, m * k + j2, m * k2 + j2, m * k2 + j)
            side = owner[j]
            along = 0 if side in (0, 2) else 1       # front/back boards run along x, ends along y
            pu, pv = phases[side]
            uv = []
            for vi, s in zip(f, (s0, s0, s1, s1)):
                uv.append((verts[vi][along] / 100 + pu, s / 100 + pv))
            faces.append(f)
            uvs.append(tuple(uv))
    faces, uvs = outward(verts, faces, uvs)
    return verts, faces, uvs


def arc(cu, cv, r, a0, a1, steps):
    """Points on a quarter-round from angle a0 to a1 (degrees), excluding the start point."""
    out = []
    for i in range(1, steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        out.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return out


def with_arclength(pts):
    out, s = [], 0.0
    for i, p in enumerate(pts):
        if i:
            s += math.dist(pts[i - 1][:3], p[:3])
        out.append((*p, s))
    return out


# ---------------------------------------------------------------- layout
def plan(dims, params):
    """Resolved sizes (cm) for one parameter set."""
    W, D, H = [float(v) for v in dims]
    T = float(params.get('panel_thickness_cm', 2.4))
    T = max(1.2, min(T, H * .4))
    OW = min(float(params.get('opening_width_cm', 78)), W - 2 * MIN_BORDER)
    OH = min(float(params.get('opening_height_cm', 61)), D - 2 * MIN_BORDER)
    zb = -H
    zc = zb + TT                     # ceiling plane = back of the trim
    zlf = zc + LIFT                  # lid room face
    zlt = zlf + T                    # lid attic face
    zb0 = zlt + BEAD_CLEAR           # stop bead underside
    zb1 = zb0 + BEAD_H               # stop bead top
    return dict(W=W, D=D, H=H, T=T, OW=OW, OH=OH, zb=zb, zc=zc, zlf=zlf, zlt=zlt, zb0=zb0, zb1=zb1)


def trim_ring(p):
    """Warm-white architrave ring, one mitred solid with its moulded profile."""
    W, D, OW, OH, zb = p['W'], p['D'], p['OW'], p['OH'], p['zb']
    ix, iy = OW / 2 + QUIRK, OH / 2 + QUIRK
    ox, oy = W / 2, D / 2

    def inner(off, z):
        return (ix + off, iy + off, zb + z)

    def outer(off, z):
        return (ox - off, oy - off, zb + z)
    ri, ro, ch = .20, .60, .06
    pts = [inner(0, TT - ch), inner(0, ri)]
    pts += [inner(u, v) for u, v in arc(ri, ri, ri, 180, 270, 3)]
    pts += [outer(ro, 0)]
    pts += [outer(-(u - 0), v) for u, v in arc(-ro, ro, ro, 270, 360, 5)]
    pts += [outer(0, TT - ch), outer(ch, TT), inner(ch, TT)]
    return ring_sweep(with_arclength(pts), rc=TRIM_RC)


def lining_ring(p):
    """Oiled-ash lining: one mitred ring of 18 mm boards, inner faces on the clear opening."""
    OW, OH, zb = p['OW'], p['OH'], p['zb']
    z0, z1 = p['zc'] - EMB, 0.0
    hx, hy = OW / 2, OH / 2

    def at(off, z):
        return (hx + off, hy + off, z)
    rb, rt = .15, .30
    pts = [at(0, z0 + rb)]
    pts += [at(u, v) for u, v in arc(rb, z0 + rb, rb, 180, 270, 2)]
    pts += [at(LT, z0), at(LT, z1 - rt)]
    pts += [at(u, v) for u, v in arc(LT - rt, z1 - rt, rt, 0, 90, 2)]
    pts += [at(rt, z1)]
    pts += [at(u, v) for u, v in arc(rt, z1 - rt, rt, 90, 180, 2)]
    phases = [(0.0, 0.0), (0.37, 0.051), (0.71, 0.093), (0.19, 0.137)]
    return ring_sweep(with_arclength(pts), phases, rc=LINING_RC)


def bead_ring(p):
    """Stop bead round the inside of the lining, just above the closed lid."""
    OW, OH = p['OW'], p['OH']
    z0, z1 = p['zb0'], p['zb1']
    hx, hy = OW / 2, OH / 2

    def at(off, z):
        return (hx + off, hy + off, z)
    r, rt = .15, .40      # eased bottom arris, rounded (ovolo-like) top arris that catches light
    pts = [at(EMB, z0), at(-BEAD_W + r, z0)]
    pts += [at(u, v) for u, v in arc(-BEAD_W + r, z0 + r, r, 270, 180, 2)]
    pts += [at(-BEAD_W, z1 - rt)]
    pts += [at(u, v) for u, v in arc(-BEAD_W + rt, z1 - rt, rt, 180, 90, 4)]
    pts += [at(EMB, z1)]
    phases = [(0.53, 0.21), (0.08, 0.17), (0.29, 0.24), (0.86, 0.19)]
    return ring_sweep(with_arclength(pts), phases, rc=BEAD_RC)


def knuckle_profile(length, r, joints=5):
    half = length / 2
    prof = [(0.0, -half)]
    for a in (30, 55, 75):
        t = math.radians(a)
        prof.append((r * math.sin(t), -half + r * (1 - math.cos(t))))
    prof.append((r, -half + r))
    body = length - 2 * r
    for i in range(1, joints):
        tg = -half + r + body * i / joints
        prof += [(r, tg - .05), (r - .07, tg), (r, tg + .05)]
    prof.append((r, half - r))
    for a in (75, 55, 30):
        t = math.radians(a)
        prof.append((r * math.sin(t), half - r * (1 - math.cos(t))))
    prof.append((0.0, half))
    return prof


def hardware(p):
    """Hinges, pole eye and cam latch: list of (name, verts, faces, bevel cm or 0, smooth)."""
    OW, OH, zlf, zlt, zb1 = p['OW'], p['OH'], p['zlf'], p['zlt'], p['zb1']
    out = []
    back = OH / 2
    yk, zk, rk, kl = back - .25, zlf - .22, .42, 6.6
    for side, xh in (('left', -.30 * OW), ('right', .30 * OW)):
        v, f = lathe((xh, yk, zk), 'x', knuckle_profile(kl, rk), 20)
        out.append((f'hinge.knuckle.{side}', v, f, 0, True))
        v, f = plate((xh - 3.1, back - GAP - 3.8, zlf - .2), (xh + 3.1, yk, zlf + .03), LEAF_RC, 'z')
        out.append((f'hinge.leaf.lid.{side}', v, f, LEAF_EASE, True))
        v, f = plate((xh - 3.1, back - .2, zk), (xh + 3.1, back + .03, zlf + 2.0), LEAF_RC, 'y')
        out.append((f'hinge.leaf.lining.{side}', v, f, LEAF_EASE, True))
        screw = [(0.0, .03), (.33, .03), (.33, 0.0), (.29, -.035), (.17, -.06), (0.0, -.068)]
        for k, (dx, dy) in enumerate(((-2.0, -1.1), (0.0, -2.75), (2.0, -1.1))):
            v, f = lathe((xh + dx, back - GAP + dy, zlf - .2), 'z', screw, 16)
            out.append((f'hinge.screw.{side}.{k}', v, f, 0, True))
    yc = -OH / 2 + 4.5
    # Room side: rose, boss and pole eye (t runs down from the lid face).
    rose = [(0.0, .03), (2.0, .03), (2.0, -.06), (1.93, -.13), (1.78, -.17), (0.0, -.17)]
    v, f = lathe((0.0, yc, zlf), 'z', rose, 40)
    out.append(('latch.pole.rose', v, f, 0, True))
    # A slim neck (the spindle end) carries the eye, so the ring reads as a ring, not a knob.
    boss = [(0.0, -.12), (.34, -.12), (.34, -.27), (.30, -.30), (0.0, -.30)]
    v, f = lathe((0.0, yc, zlf), 'z', boss, 24)
    out.append(('latch.pole.boss', v, f, 0, True))
    # 1 cm clear eye for a hatch pole hook; its top is held 0.6 mm into the neck and its bottom
    # stays 0.5 mm above the room face of the trim (the contract's bottom plane).
    R, r = .66, .17
    ze = zlf - (.24 + R + r)
    v, f = torus((0.0, yc, ze), 'y', R, r, 32, 12)      # ring faces the room's front
    out.append(('latch.pole.eye', v, f, 0, True))
    # Attic side: a black steel keeper (striker) screwed to the lining over the stop bead, a
    # U-channel whose bottom ledge lies on the bead top; the cam tongue reaches into the channel
    # and rests over that ledge, so the lid cannot drop until the cam is turned. Hex nut on top.
    yl = -OH / 2                        # lining face on the latch side (before the mirror)
    z0 = zb1 - KEEP_LET                 # ledge underside, let into the bead top
    tz0 = z0 + KEEP_T + .06             # tongue underside, 0.6 mm over the ledge
    tz1 = tz0 + .40                     # tongue top
    z2 = tz1 + .06 + KEEP_T             # lip top
    z3 = z2 + 1.7                       # back plate top (two screws above the lip)
    prof = [(yl - KEEP_LET, z0), (yl + BEAD_W - .15, z0), (yl + BEAD_W - .15, z0 + KEEP_T),
            (yl + KEEP_T, z0 + KEEP_T), (yl + KEEP_T, z2 - KEEP_T), (yl + 1.05, z2 - KEEP_T),
            (yl + 1.05, z2), (yl + KEEP_T, z2), (yl + KEEP_T, z3), (yl - KEEP_LET, z3)]
    caps = [(0, 1, 2, 3), (9, 0, 3), (9, 3, 4), (9, 4, 7), (9, 7, 8), (4, 5, 6, 7)]
    v, f = extrude_x(prof, caps, -KEEP_HW, KEEP_HW)
    out.append(('latch.keeper', v, f, .04, True))
    screw_y = [(0.0, -.03), (.30, -.03), (.30, 0.0), (.26, .032), (.15, .055), (0.0, .062)]
    for k, xs in enumerate((-1.45, 1.45)):
        v, f = lathe((xs, yl + KEEP_T, (z2 + z3) / 2), 'y', screw_y, 16)
        out.append((f'latch.keeper.screw.{k}', v, f, 0, True))
    hc = tz1 + .10 - zlt
    cam = [(0.0, -.03), (1.25, -.03), (1.25, hc - .12), (1.13, hc), (0.0, hc)]
    v, f = lathe((0.0, yc, zlt), 'z', cam, 32)
    out.append(('latch.cam.body', v, f, 0, True))
    v, f = plate((-1.0, yl + KEEP_T + .12, tz0), (1.0, yc, tz1), .5, 'z')
    out.append(('latch.cam.tongue', v, f, LEAF_EASE, True))
    nut = [(0.0, -.03), (.55, -.03), (.55, .22), (.48, .27), (0.0, .27)]
    v, f = lathe((0.0, yc, zlt + hc), 'z', nut, 6)
    out.append(('latch.cam.nut', v, f, 0, False))
    return out


def parts(dims, params):
    """Every part as (name, verts cm, faces, material, bevel cm, smooth, uvs or None)."""
    p = plan(dims, params)
    out = []
    v, f, uv = trim_ring(p)
    out.append(('hatch.trim.architrave', v, f, PAINT, 0, True, None))
    v, f, uv = lining_ring(p)
    out.append(('hatch.lining.boards', v, f, WOOD, 0, True, uv))
    v, f, uv = bead_ring(p)
    out.append(('hatch.stop.bead', v, f, PAINT, 0, True, None))
    hx, hy = p['OW'] / 2 - GAP, p['OH'] / 2 - GAP
    v, f = cuboid((-hx, -hy, p['zlf']), (hx, hy, p['zlt']))
    out.append(('hatch.lid.panel', v, f, WOOD, LID_EASE, False, None))
    # Hardware is laid out with the hinges on +Y and mirrored, so the hinge edge is the front (-Y)
    # and the latch side, whose cam shows from the attic side, is the back (+Y).
    for name, v, f, bevel, smooth in hardware(p):
        v = [(x, -y, z) for x, y, z in v]
        f, _ = outward(v, f)
        out.append((name, v, f, METAL, bevel, smooth, None))
    return out, p


# ---------------------------------------------------------------- shading helpers
def sharp_edges(verts, faces, limit_deg=35.0):
    def normal(f):
        nx = ny = nz = 0.0
        for a, b in zip(f, f[1:] + f[:1]):
            p, q = verts[a], verts[b]
            nx += (p[1] - q[1]) * (p[2] + q[2])
            ny += (p[2] - q[2]) * (p[0] + q[0])
            nz += (p[0] - q[0]) * (p[1] + q[1])
        m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return (nx / m, ny / m, nz / m)
    owners = {}
    for fi, f in enumerate(faces):
        f = list(f)
        for a, b in zip(f, f[1:] + f[:1]):
            owners.setdefault(frozenset((a, b)), []).append(fi)
    normals = [normal(list(f)) for f in faces]
    cos_lim = math.cos(math.radians(limit_deg))
    sharp = set()
    for e, fs in owners.items():
        if len(fs) == 2:
            n1, n2 = normals[fs[0]], normals[fs[1]]
            if n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < cos_lim:
                sharp.add(e)
    return sharp


# ---------------------------------------------------------------- materials (inside Blender)
def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def ash_maps(n=TEX_PX // 2, seed=388):
    """One half-tile (12.5 cm at the 25 cm export tile) of rift-sawn ash, periodic both ways.
    Columns run along the grain. Returns sRGB-space shade multipliers (n,n,3) and relief (n,n).

    Growth rings of lognormal width (about 5.7 mm on average) run nearly straight along the board,
    with only a slight, non-repeating-looking convergence and drift (a fraction of a millimetre to
    about 1 mm). Ash is ring-porous: each ring opens with a band of large pores (short dark dashes)
    that fades into dense, smoother latewood; rings differ slightly in tone. Fine fibre streaks
    run along the grain. Every frequency is an integer per half tile, so the block tiles."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    v, u = np.mgrid[:n, :n].astype(np.float64) / n
    rings = 22
    width = rng.lognormal(0, .38, rings)
    width /= width.sum()
    edges = np.concatenate([[0.0], np.cumsum(width)])
    disp = np.zeros_like(v)
    for ku, kv, amp in ((1, 0, .0018), (1, 1, .0020), (2, 1, .0010), (1, 3, .0014), (2, 3, .0007),
                        (3, 2, .0005), (1, 5, .0006), (0, 2, .0035), (0, 3, .0025), (0, 5, .0012)):
        disp += amp * np.sin(tau * (ku * u + kv * v) + rng.uniform(0, tau))
    vv = np.mod(v + disp, 1.0)
    idx = np.clip(np.searchsorted(edges, vv, side='right') - 1, 0, rings - 1)
    into = (vv - edges[idx]) / width[idx]               # 0 at the ring's start .. 1 at its end
    tone = rng.normal(0, 1, rings)[idx]
    early = np.exp(-into / .16)                         # earlywood pore band
    late = np.clip((into - .55) / .45, 0, 1) ** 2       # latewood darkens a little toward the boundary
    boundary = np.exp(-((1 - into) * width[idx] * n / 1.2) ** 2)   # crisp 1-2 px ring boundary
    # Pores: dashes 1.5-6 mm long along the grain, dense in the earlywood band, sparse elsewhere.
    pores = np.zeros_like(v)
    for length, dens in ((24, 1.0), (10, .8)):
        hits = (rng.random((n, n)) < (.0015 + .040 * early) * dens / length * 10).astype(np.float64)
        run = np.zeros_like(hits)
        for k in range(length):
            run += np.roll(hits, k, axis=1)
        pores += np.clip(run, 0, 1)
    pores = np.clip(pores, 0, 1)
    # Fine fibre streaks: per-row noise, smoothly interpolated along the grain (periodic).
    m = 32
    coarse = rng.standard_normal((n, n // m))
    t = np.arange(m) / m
    t = t * t * (3 - 2 * t)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(t, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    drift = .6 * np.sin(tau * (v + u) + rng.uniform(0, tau)) + .4 * np.sin(tau * (2 * v - u) + rng.uniform(0, tau))
    shade = (1.0 + .030 * tone - .085 * early - .060 * late - .10 * boundary - .17 * pores * (.45 + .55 * early)
             + .018 * fibre + .020 * drift)
    shade = shade / float(shade.mean())
    warm = (1 - shade)[:, :, None] * np.array([-.04, 0.0, .22])[None, None, :]
    rgb = np.clip(shade[:, :, None] - warm, .45, 1.15)
    relief = np.clip(.70 - .25 * early - .15 * boundary - .55 * pores + .04 * fibre, 0, 1)
    return rgb.astype(np.float32), relief.astype(np.float32)


def wood_material():
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(WOOD)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(WOOD)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    rgb, relief = ash_maps()
    rgb, relief = np.tile(rgb, (2, 2, 1)), np.tile(relief, (2, 2))
    s = rgb.shape[0]
    tint = np.array([int(WOOD_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.clip(tint[None, None, :] * rgb, 0, 1)   # byte sRGB image: sRGB values
    img = bpy.data.images.new('Texture_' + WOOD, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = relief[:, :, None]
    himg = bpy.data.images.new('Relief_' + WOOD, width=s, height=s, alpha=False, is_data=True)
    himg.colorspace_settings.name = 'Non-Color'
    himg.pixels.foreach_set(tex.ravel())
    himg.pack()
    hnode = nt.nodes.new('ShaderNodeTexImage')
    hnode.image = himg
    hnode.extension = 'REPEAT'
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .30
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0004
    nt.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = WOOD_ROUGH
    mean = [float(c) for c in tint * rgb.reshape(-1, 3).mean(0)]
    mat.diffuse_color = (*[c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in mean], 1)
    return mat


def flat_material(name, hexcode, rough, metallic=0.0, coat=0.0):
    import bpy
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = _lin(hexcode)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if coat and 'Coat Weight' in p.inputs:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = .3
    mat.diffuse_color = (*lin, 1)
    return mat


# ---------------------------------------------------------------- build
def fit_of(dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def _edge_attr(me, name, kind, values):
    attr = me.attributes.get(name) or me.attributes.new(name, kind, 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def build(n, b):
    import bpy
    dims = [float(v) for v in b.dims]
    items, _ = parts(dims, b.params)
    scale, shift = fit_of(dims)
    raw = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    wood_material()
    flat_material(PAINT, PAINT_SRGB, PAINT_ROUGH)
    flat_material(METAL, METAL_SRGB, METAL_ROUGH, 0.0, .25)
    for name, verts, faces, mat, bevel, smooth, uvs in items:
        ob = b.create(name, [raw(v) for v in verts], faces, mat, smooth, recalc=False)
        me = ob.data
        if smooth:
            sharp = sharp_edges(verts, faces)
            _edge_attr(me, 'sharp_edge', 'BOOLEAN',
                       [frozenset((ed.vertices[0], ed.vertices[1])) in sharp for ed in me.edges])
        if uvs is not None:
            layer = me.uv_layers.new(name=AUTHORED_UV)
            for poly, corners in zip(me.polygons, uvs):
                for li, uv in zip(poly.loop_indices, corners):
                    layer.data[li].uv = uv
        if bevel:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = bevel / 100 / max(scale)
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.use_clamp_overlap = True
            mod.harden_normals = True
