"""单箱信箱立柱：暖白钣金拱顶信箱、浅色白蜡木方柱与托板、45° 斜撑、暖白钢底板与套筒、四颗地脚螺栓。

INT-B-389 mailbox post (single). Front = local -Y, the post stands on the floor at z = 0.

Box: a warm-white powder-coated sheet-steel tunnel (flat floor, straight sides, a true semicircular
roof) closed by a rear panel with a rolled 3.5 mm edge. Just behind the door's hem the tunnel has
a swaged seating groove (2.2 mm deep, 4.6 mm long), so the door seam shows a shadow line. The roof is a 64-segment arc, smooth
shaded, with support loops so the flat faces stay flat. The front door is a hollow cap of sheet
steel of panel_thickness_cm: a flat front with a 4 mm rounded edge and a 2.6 cm flange that laps
over the box tunnel. The flange ends in a hem curled inward into a 3.5 mm bead (thicker sheet, larger
bead) that rides the tunnel with a 0.3 mm running clearance, so the door stands proud of the body by
the bead and its seam reads as a stepped, beaded edge all round the arch, not a seamless skin.
The door pivots on two domed brass rivets low on the side flanges; their crowns are the X extremes
of the contract box. On the door: a satin-brass letter plate (raised frame ring, a dark recessed
throat in its opening and a hinged flap hanging from a rolled barrel between two lugs) and an
ash pull bar on two brass roses near the top (the bar's front is the -Y extreme). The standoffs
are screwed into the bar (they end at its axis inside the wood, as a threaded insert would).

Support: the box rests on a light ash mounting board on top of a square ash post (3.2 mm eased
vertical arrises, 2 mm rounded ends), stiffened front
and back by 45-degree ash knee braces let 2 mm into the post and the board. The post stands in a
welded warm-white steel socket on a 28 cm square base plate (0.8 x width), fixed to the floor by
four anchor studs with washers and hex nuts; two domed carriage-bolt heads pin the post in the
socket. Contacts are faces resting on faces (opposite-facing), except the let-in brace ends, the
socket welded 0.2 mm into the plate and the roses' threaded ends inside the pull bar.

Timber: one generated, original pale-ash image (straight rift-sawn grain with uneven ring spacing,
earlywood pore bands, pore streaks, fibre and a faint tonal drift; the rings drift sideways by well
under a millimetre, so long members read straight, not wavy) plus its pore relief as a
tangent normal map. The export bakes each material to one 1024 px tile; this one is set to a
0.30 m tile (34 px per cm, enough for crisp grain in the 45 cm material shot). The image repeats
every half tile, so the export's half-tile crossfade leaves it unchanged; the grain runs at 45
degrees in that period, so along a part it only repeats every 21 cm and across every 10.6 cm.
Grain coordinates are authored per face (authored_m layer) along each part's length, with
different offsets per face direction; the export adds a different offset per part.

All lengths are centimetres in the finished frame, mapped back through the contract calibration,
so the default fit and the calibrated fit for edited parameters both land exactly on the contract
box [-W/2, -D/2, 0] .. [W/2, D/2, H]. width/depth/height scale the box, post and base;
panel_thickness_cm is the door sheet thickness (and so the door lap). Hardware keeps real size.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

# --------------------------------------------------------------------------- finishes
WHITE = 'mailbox_warm_white_coat'
ASH = 'mailbox_pale_ash'
BRASS = 'mailbox_satin_brass'
ZINC = 'mailbox_satin_zinc'
THROAT = 'mailbox_slot_throat'
WHITE_SRGB = 'ebe5d8'
BRASS_SRGB = 'c2ae84'
ZINC_SRGB = 'a9aba5'
THROAT_SRGB = '2a2826'
ASH_SRGB = (0.835, 0.712, 0.540)
WOOD_TILE_M = 0.30           # export bake tile of the ash finish (set through a noise-scale probe)
WOOD_PX = 512                # one period of the grain image = half a tile
RINGS = 24                   # growth rings per grain strand (10.6 cm across -> about 4.4 mm)
GRAIN_ANGLE = math.pi / 4    # the grain runs along the (1, 1) diagonal of the periodic block

FACE_SHIFT = {(1, 1): (.031, .047), (1, -1): (.092, .013), (2, 1): (.058, .101),
              (2, -1): (.117, .072), (0, 1): (.011, .083), (0, -1): (.074, .029)}


def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


# --------------------------------------------------------------------------- 2D outlines
def _arc_count(turn, per_quarter):
    return max(1, int(round(turn / (math.pi / 2) * per_quarter)))


def hull_outline(circles, inset=0.0, delta=0.0):
    """CCW outline of the convex hull of circles [(cx, cy, r, segments)], every radius reduced by
    `inset` (an inward offset). Straight runs get two support points `delta` from their ends.
    The point count and layout do not depend on `inset`, so offset rings loft into quads."""
    m = len(circles)
    normals = []
    for i in range(m):
        cx, cy, r, _ = circles[i]
        dx, dy, rj, _ = circles[(i + 1) % m]
        ex, ey = dx - cx, dy - cy
        L = math.hypot(ex, ey)
        s = (r - rj) / L
        ux, uy = ex / L, ey / L
        c = math.sqrt(max(0.0, 1 - s * s))
        normals.append((s * ux + c * uy, s * uy - c * ux))
    pts = []
    for i in range(m):
        cx, cy, r, k = circles[i]
        nin, nout = normals[i - 1], normals[i]
        a0 = math.atan2(nin[1], nin[0])
        a1 = math.atan2(nout[1], nout[0])
        while a1 < a0 - 1e-9:
            a1 += TAU
        rr = r - inset
        assert rr > 1e-4, ('inset exceeds a corner radius', r, inset)
        for j in range(k + 1):
            a = a0 + (a1 - a0) * j / k
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        jx, jy, rj, _ = circles[(i + 1) % m]
        nx, ny = nout
        P = (cx + rr * nx, cy + rr * ny)
        Q = (jx + (rj - inset) * nx, jy + (rj - inset) * ny)
        L = math.hypot(Q[0] - P[0], Q[1] - P[1])
        if delta > 0 and L > 3 * delta:
            ux, uy = (Q[0] - P[0]) / L, (Q[1] - P[1]) / L
            pts.append((P[0] + delta * ux, P[1] + delta * uy))
            pts.append((Q[0] - delta * ux, Q[1] - delta * uy))
    return pts


def rounded_polygon(poly, radii, per_quarter=4):
    """Circles for a convex CCW polygon whose corners are rounded with the given radii."""
    n = len(poly)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    out = []
    for i in range(n):
        vx, vy = poly[i]
        px, py = poly[i - 1]
        qx, qy = poly[(i + 1) % n]
        e1 = (px - vx, py - vy)
        e2 = (qx - vx, qy - vy)
        l1, l2 = math.hypot(*e1), math.hypot(*e2)
        e1 = (e1[0] / l1, e1[1] / l1)
        e2 = (e2[0] / l2, e2[1] / l2)
        interior = math.acos(max(-1.0, min(1.0, e1[0] * e2[0] + e1[1] * e2[1])))
        bx, by = e1[0] + e2[0], e1[1] + e2[1]
        bl = math.hypot(bx, by)
        r = radii[i]
        dist = r / math.sin(interior / 2)
        out.append((vx + bx / bl * dist, vy + by / bl * dist, r, _arc_count(math.pi - interior, per_quarter)))
    return out


def rounded_rect(cx, cy, hx, hy, r, per_quarter=4):
    return [(cx + hx - r, cy - hy + r, r, per_quarter), (cx + hx - r, cy + hy - r, r, per_quarter),
            (cx - hx + r, cy + hy - r, r, per_quarter), (cx - hx + r, cy - hy + r, r, per_quarter)]


# --------------------------------------------------------------------------- solids
def _centroid(pts):
    n = len(pts)
    return tuple(sum(p[k] for p in pts) / n for k in range(3))


def loft(rings, cap0=True, cap1=True, closed=False):
    verts, faces = [], []
    N = len(rings[0])
    for ring in rings:
        assert len(ring) == N
        verts.extend(ring)
    R = len(rings)
    pairs = [(i, i + 1) for i in range(R - 1)] + ([(R - 1, 0)] if closed else [])
    for a, b in pairs:
        for j in range(N):
            k = (j + 1) % N
            faces.append((a * N + j, a * N + k, b * N + k, b * N + j))
    if cap0:
        ci = len(verts)
        verts.append(_centroid(rings[0]))
        faces.extend((ci, (j + 1) % N, j) for j in range(N))
    if cap1:
        ci = len(verts)
        verts.append(_centroid(rings[-1]))
        base = (R - 1) * N
        faces.extend((ci, base + j, base + (j + 1) % N) for j in range(N))
    return verts, faces


def placer(axis):
    """Map (p, q) outline coordinates and the sweep coordinate s to a 3D point."""
    if axis == 'Z':
        return lambda p, q, s: (p, q, s)
    if axis == 'Y':
        return lambda p, q, s: (p, s, q)
    return lambda p, q, s: (s, p, q)


def sweep(circles, specs, axis, delta, cap0=True, cap1=True, closed=False):
    put = placer(axis)
    rings = [[put(p, q, s) for p, q in hull_outline(circles, inset, delta)] for inset, s in specs]
    return loft(rings, cap0, cap1, closed)


def slab_specs(s0, s1, re, d, k=4):
    """Rounded-edge slab from s0 to s1: cap support ring, quarter round, side supports, quarter
    round, cap support ring."""
    out = [(re + d, s0)]
    out += [(re - re * math.sin(f), s0 + re - re * math.cos(f)) for f in (math.pi / 2 * j / k for j in range(k + 1))]
    out += [(0.0, s0 + re + d), (0.0, s1 - re - d)]
    out += [(re - re * math.sin(f), s1 - re + re * math.cos(f)) for f in (math.pi / 2 * j / k for j in range(k, -1, -1))]
    out.append((re + d, s1))
    return out


def slab(circles, s0, s1, re, d, axis, k=4):
    return sweep(circles, slab_specs(s0, s1, re, d, k), axis, d)


def lathe(profile, origin, axis, e1, seg):
    """Turned solid: profile [(r, s)] from pole to pole; e1 is the direction of angle 0."""
    e2 = (axis[1] * e1[2] - axis[2] * e1[1], axis[2] * e1[0] - axis[0] * e1[2], axis[0] * e1[1] - axis[1] * e1[0])
    verts, rings = [], []
    for r, s in profile:
        c = tuple(origin[k] + s * axis[k] for k in range(3))
        if r < 1e-9:
            rings.append([len(verts)])
            verts.append(c)
            continue
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            ca, sa = math.cos(a), math.sin(a)
            ring.append(len(verts))
            verts.append(tuple(c[k] + r * (ca * e1[k] + sa * e2[k]) for k in range(3)))
        rings.append(ring)
    faces = []
    for ra, rb in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = list(dict.fromkeys([ra[j % len(ra)], ra[k % len(ra)], rb[k % len(rb)], rb[j % len(rb)]]))
            faces.append(tuple(f))
    return verts, faces


def signed_volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b, c = verts[f[i]], verts[f[i + 1]]
            vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                    + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return vol / 6


def oriented(shell):
    verts, faces = shell
    if signed_volume(verts, faces) < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def transformed(shell, fn):
    verts, faces = shell
    return [fn(v) for v in verts], faces


def merge(*shells):
    verts, faces = [], []
    for v, f in shells:
        base = len(verts)
        verts.extend(v)
        faces.extend(tuple(base + i for i in face) for face in f)
    return verts, faces


# --------------------------------------------------------------------------- layout
def layout(W, D, H, t):
    L = {}
    L['t'] = t
    L['db'] = max(0.35, 2 * t + 0.05)    # rolled hem bead on the door rim (curled inward)
    L['g'] = L['db'] + 0.03               # hem bead + running clearance over the tunnel
    L['a_d'] = W / 2 - 0.15               # door outer half width (rivet crowns reach W/2)
    L['zb'] = 0.728 * H                   # box floor = top of the mounting board
    L['z_db'] = L['zb'] - L['g']          # door bottom flange
    L['rc_d'] = 1.2                       # door bottom corner radius
    L['z_c'] = H - L['a_d']               # roof arc centre
    L['r_h'] = 0.95                       # pull bar radius
    L['stand'] = 3.2                      # door face to pull bar axis
    L['y_ax'] = -D / 2 + L['r_h']
    L['y_df'] = L['y_ax'] + L['stand']    # door front face
    L['y_dr'] = L['y_df'] + 2.6           # door rim
    L['y_bf'] = L['y_df'] + t + 0.3       # tunnel front end, inside the door
    L['y_c'] = (L['y_df'] + D / 2) / 2    # post centre under the box
    L['p'] = 0.12 * W + 0.085 * D         # square post
    L['rp'] = 0.32                        # eased (rounded) vertical arrises of the post
    L['zbt'] = L['zb'] - 2.6              # board underside = post top
    L['bw'] = min(0.33 * W, L['a_d'] - L['g'] - 2.0)
    L['yb0'] = L['y_dr'] + 0.6
    L['yb1'] = D / 2 - 1.2
    hb = L['zb'] - L['z_db']
    L['box_h'] = H - L['zb']
    L['z_lp'] = L['zb'] + 0.42 * L['box_h']
    L['z_h'] = L['zb'] + 0.76 * L['box_h']
    L['lp_hw'] = min(11.2, L['a_d'] - 2.5)
    side = max(0.0, L['p'] / 2)
    reach_f = (L['y_c'] - side) - (L['yb0'] + 1.2)
    reach_r = (L['yb1'] - 1.2) - (L['y_c'] + side)
    L['reach'] = max(4.0, min(12.0, reach_f, reach_r))
    L['plate'] = min(0.8 * W, 2 * (D / 2 - abs(L['y_c']) - 1.0))
    del hb
    return L


def door_outline(L, H):
    a, rc, z0 = L['a_d'], L['rc_d'], L['z_db']
    return [(a - rc, z0 + rc, rc, 6), (0.0, L['z_c'], a, 64), (-(a - rc), z0 + rc, rc, 6)]


def parts(W, D, H, t):
    """Every object as (name, [shells], material, grain) with shells already outward-oriented.

    grain: None, ('box', g, c1, c2) or ('turned', origin, axis, e1, radius)."""
    L = layout(W, D, H, t)
    out = []
    g, yd, yr, yb = L['g'], L['y_df'], L['y_dr'], L['y_bf']
    door = door_outline(L, H)

    # ---- door cap: front, rounded edge, flange, rolled rim, inner skin
    re, d = 0.4, 0.2
    specs = [(re + d, yd)]
    specs += [(re - re * math.sin(f), yd + re - re * math.cos(f)) for f in (math.pi / 2 * j / 5 for j in range(6))]
    db = L['db']
    R = db / 2
    ycb = yr - R
    specs += [(0.0, yd + re + d), (0.0, ycb - 0.12)]
    specs += [(R - R * math.cos(f), ycb + R * math.sin(f)) for f in (math.pi * j / 8 for j in range(9))]
    specs += [(db, ycb - 0.06), (t + 0.55 * (db - t), ycb - R - 0.05), (t, ycb - 2 * R - 0.1), (t, yd + t)]
    out.append(('mailbox.front.door', [oriented(sweep(door, specs, 'Y', 0.2))], WHITE, None))

    # ---- tunnel body: hidden eased front end inside the door, a swaged seating groove just
    # behind the door's hem bead (a 2.2 mm deep, 4.6 mm long cove that gives the door seam a
    # shadow line all round the arch), straight run, rolled rear edge
    rf, df = 0.25, 0.15
    specs = [(g + rf + df, yb)]
    specs += [(g + rf - rf * math.sin(f), yb + rf - rf * math.cos(f)) for f in (math.pi / 2 * j / 4 for j in range(5))]
    hg = 0.22
    specs += [(g, yb + rf + df), (g, yr - 0.06), (g + 0.04, yr - 0.01), (g + 0.12, yr + 0.03), (g + hg, yr + 0.08),
              (g + hg, yr + 0.28), (g + 0.12, yr + 0.35), (g + 0.04, yr + 0.40), (g, yr + 0.46), (g, yr + 0.52)]
    rb, d = 0.35, 0.2
    specs += [(g, D / 2 - rb - d)]
    specs += [(g + rb - rb * math.sin(f), D / 2 - rb + rb * math.cos(f)) for f in (math.pi / 2 * j / 4 for j in range(4, -1, -1))]
    specs.append((g + rb + d, D / 2))
    out.append(('arched.mailbox.body', [oriented(sweep(door, specs, 'Y', 0.2))], WHITE, None))

    # ---- pivot rivets on the side flanges (crowns at x = +-W/2)
    z_r = L['z_db'] + L['rc_d'] + 1.0
    y_r = (yd + yr) / 2 + 0.15
    rivet = [(0.0, 0.0), (0.45, 0.0), (0.45, 0.02)]
    rivet += [(0.45 * math.cos(f), 0.02 + 0.13 * math.sin(f)) for f in (math.radians(a) for a in (18, 36, 54, 72))]
    rivet.append((0.0, 0.15))
    shells = []
    for sgn in (1, -1):
        shells.append(oriented(lathe(rivet, (sgn * L['a_d'], y_r, z_r), (sgn, 0, 0), (0, 0, 1), 20)))
    out.append(('door.pivot.rivets', shells, BRASS, None))

    # ---- letter plate: frame ring + dark throat (2nd material), flap on a rolled barrel, lugs
    zl, hw, hh, fw, Tf = L['z_lp'], L['lp_hw'], 2.7, 1.4, 0.35
    frame = rounded_rect(0.0, zl, hw, hh, 1.6, 4)
    ro, ri = 0.12, 0.1
    q = math.pi / 2
    specs = [(0.0, yd), (0.0, yd - 0.06), (0.0, yd - (Tf - ro - 0.05))]
    specs += [(ro * (1 - math.cos(f)), yd - (Tf - ro + ro * math.sin(f))) for f in (q * j / 3 for j in range(4))]
    specs += [(ro + 0.05, yd - Tf), (fw - ri - 0.05, yd - Tf)]
    specs += [(fw - ri + ri * math.sin(f), yd - (Tf - ri + ri * math.cos(f))) for f in (q * j / 3 for j in range(4))]
    specs += [(fw, yd - (Tf - ri - 0.05)), (fw, yd - 0.06), (fw, yd)]
    frame_shell = oriented(sweep(frame, specs, 'Y', 0.1, cap0=False, cap1=False, closed=True))
    throat = oriented(sweep(frame, [(fw + .05 + .035, yd), (fw + .05 + .02, yd), (fw + .05, yd - .015),
                                    (fw + .05, yd - .035), (fw + .05 + .02, yd - .05), (fw + .05 + .035, yd - .05)],
                            'Y', 0.05))
    y_bax = yd - Tf - 0.24
    z_bax = zl + 2.04
    flap_hw = hw - fw + 0.5
    # 1.6 mm flap: edge round + support (0.075) fits twice into the thickness with a 0.1 mm flat
    # band between, so the edge profile runs forward and does not fold back on itself.
    flap = slab(rounded_rect(0.0, -2.04, flap_hw, 1.8, 0.5, 3), -0.08, 0.08, 0.05, 0.025, 'Y', 3)
    tilt = math.radians(4.0)
    ct, st = math.cos(tilt), math.sin(tilt)
    flap = transformed(flap, lambda v: (v[0], y_bax + v[1] * ct + v[2] * st, z_bax - v[1] * st + v[2] * ct))
    bl = flap_hw - 0.7
    barrel = lathe([(0.0, -bl), (0.2, -bl), (0.24, -bl + 0.04), (0.24, -bl + 0.1), (0.24, bl - 0.1),
                    (0.24, bl - 0.04), (0.2, bl), (0.0, bl)], (0.0, y_bax, z_bax), (1, 0, 0), (0, 0, 1), 20)
    lug_c = rounded_rect(y_bax, z_bax, 0.24, 0.3, 0.1, 2)
    lugs = [slab(lug_c, bl, bl + 0.8, 0.04, 0.03, 'X', 2), slab(lug_c, -bl - 0.8, -bl, 0.04, 0.03, 'X', 2)]
    brass_shells = [frame_shell, oriented(flap), oriented(barrel)] + [oriented(s) for s in lugs]
    out.append(('letter.flap.plate', brass_shells + [throat], BRASS, None, {'second': THROAT, 'second_from': len(brass_shells)}))

    # ---- pull bar (ash) and its brass roses/standoffs
    zh, Lh, rh, el = L['z_h'], 13.0, L['r_h'], 0.7
    prof = [(0.0, -Lh / 2)]
    prof += [(rh * math.sin(f), -Lh / 2 + el * (1 - math.cos(f))) for f in (math.radians(a) for a in (15, 30, 45, 60, 75, 90))]
    prof += [(rh, -Lh / 2 + el + 0.25), (rh, Lh / 2 - el - 0.25)]
    prof += [(rh * math.sin(f), Lh / 2 - el * (1 - math.cos(f))) for f in (math.radians(a) for a in (90, 75, 60, 45, 30, 15))]
    prof.append((0.0, Lh / 2))
    bar_origin = (0.0, L['y_ax'], zh)
    out.append(('door.pull.bar', [oriented(lathe(prof, bar_origin, (1, 0, 0), (0, -1, 0), 32))], ASH,
                ('turned', bar_origin, (1, 0, 0), (0, -1, 0), rh)))
    stand = L['stand']
    rose = [(0.0, 0.0), (0.8, 0.0), (0.8, 0.04), (0.8, 0.12), (0.74, 0.2), (0.6, 0.24), (0.42, 0.26),
            (0.40, 0.31), (0.40, 0.4), (0.40, stand - 0.2), (0.40, stand), (0.0, stand)]
    shells = [oriented(lathe(rose, (x, yd, zh), (0, -1, 0), (1, 0, 0), 24)) for x in (-5.2, 5.2)]
    out.append(('door.pull.roses', shells, BRASS, None))

    # ---- ash mounting board under the box
    yc, p = L['y_c'], L['p']
    board = rounded_rect(0.0, (L['yb0'] + L['yb1']) / 2, L['bw'], (L['yb1'] - L['yb0']) / 2, 0.6, 4)
    out.append(('mounting.board', [oriented(slab(board, L['zbt'], L['zb'], 0.3, 0.15, 'Z'))], ASH,
                ('box', (0, 1, 0), (1, 0, 0), (0, 0, 1))))

    # ---- square ash post
    rp = L['rp']
    post = rounded_rect(0.0, yc, p / 2, p / 2, rp, 4)
    out.append(('square.mail.post', [oriented(slab(post, 1.2, L['zbt'], 0.2, 0.08, 'Z'))], ASH,
                ('box', (0, 0, 1), (1, 0, 0), (0, 1, 0))))

    # ---- 45 degree knee braces, let 2 mm into the post and the board
    e, wb, Z = 0.2, 4.2, L['reach']
    hcut = wb * math.sqrt(2)
    zt = L['zbt']
    for tag, sgn in (('front', -1), ('rear', 1)):
        yf = yc + sgn * p / 2
        A = (yf - sgn * e, zt - Z)
        B = (yf - sgn * e, zt - Z + hcut)
        C = (yf + sgn * (Z - hcut), zt + e)
        Dp = (yf + sgn * Z, zt + e)
        poly = [A, B, C, Dp] if sgn < 0 else [A, Dp, C, B]
        radii = [0.2, 0.35, 0.35, 0.2] if sgn < 0 else [0.2, 0.2, 0.35, 0.35]
        circ = rounded_polygon(poly, radii, 4)
        shell = oriented(slab(circ, -1.8, 1.8, 0.12, 0.06, 'X'))
        gdir = (0.0, sgn / math.sqrt(2), 1 / math.sqrt(2))
        across = (0.0, 1 / math.sqrt(2), -sgn / math.sqrt(2))
        out.append((f'knee.brace.{tag}', [shell], ASH, ('box', gdir, (1, 0, 0), across)))

    # ---- welded socket sleeve on the base plate
    so, si = 0.55, 0.5
    sleeve = rounded_rect(0.0, yc, p / 2 + so, p / 2 + so, L['rp'] + so, 6)
    z0, z1, r_o, r_i = 1.18, 10.2, 0.2, 0.12
    specs = [(0.0, z0), (0.0, z0 + 0.05), (0.0, z1 - r_o - 0.08)]
    specs += [(r_o * (1 - math.cos(f)), z1 - r_o + r_o * math.sin(f)) for f in (q * j / 3 for j in range(4))]
    specs += [(r_o + 0.06, z1), (si - r_i - 0.06, z1)]
    specs += [(si - r_i + r_i * math.sin(f), z1 - r_i + r_i * math.cos(f)) for f in (q * j / 3 for j in range(4))]
    specs += [(si, z1 - r_i - 0.08), (si, z0 + 0.05), (si, z0)]
    out.append(('post.socket.sleeve', [oriented(sweep(sleeve, specs, 'Z', 0.1, cap0=False, cap1=False, closed=True))],
                WHITE, None))

    # ---- base plate
    S = L['plate']
    plate = rounded_rect(0.0, yc, S / 2, S / 2, 2.0, 8)
    out.append(('floor.base.plate', [oriented(slab(plate, 0.0, 1.2, 0.25, 0.12, 'Z'))], WHITE, None))

    # ---- zinc hardware: carriage-bolt domes on the socket, anchor washers, nuts and studs
    dome = [(0.0, 0.0), (0.6, 0.0), (0.6, 0.02)]
    dome += [(0.6 * math.cos(f), 0.02 + 0.23 * math.sin(f)) for f in (math.radians(a) for a in (20, 40, 60, 80))]
    dome.append((0.0, 0.25))
    shells = []
    for sgn in (-1, 1):
        shells.append(oriented(lathe(dome, (0.0, yc + sgn * (p / 2 + so), 6.2), (0, sgn, 0), (1, 0, 0), 20)))
    washer = [(0.0, 0.0), (1.1, 0.0), (1.1, 0.03), (1.1, 0.13), (1.06, 0.19), (1.0, 0.2), (0.9, 0.2), (0.0, 0.2)]
    stud = [(0.0, 0.0), (0.42, 0.0), (0.42, 0.03), (0.42, 0.22), (0.38, 0.3), (0.25, 0.36), (0.0, 0.38)]
    hexagon = [(0.866 * math.cos(math.radians(30 + 60 * k)), 0.866 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    off = S / 2 - 3.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * off, yc + sy * off
            shells.append(oriented(lathe(washer, (x, y, 1.2), (0, 0, 1), (1, 0, 0), 28)))
            nut = rounded_polygon([(x + hx, y + hy) for hx, hy in hexagon], 0.1, 2)
            shells.append(oriented(slab(nut, 1.4, 2.15, 0.07, 0.02, 'Z', 2)))
            shells.append(oriented(lathe(stud, (x, y, 2.15), (0, 0, 1), (1, 0, 0), 20)))
    out.append(('anchor.and.socket.bolts', shells, ZINC, None))
    return out


# --------------------------------------------------------------------------- materials
def _plain(name, hexcode, roughness, metallic):
    import bpy
    mat = bpy.data.materials.get(name)
    if mat:
        return name
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    lin = _lin(hexcode)
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = roughness
    mat.diffuse_color = (*lin, 1)
    mat.roughness = roughness
    return name


def ash_maps(seed=389, n=WOOD_PX):
    """One periodic block of pale rift-sawn ash: shade (n, n, 3) multipliers and relief (m).

    Rows are V, columns U. Grain runs along the (1, 1) diagonal; every term is periodic on the
    block, so the tiled image has no seams and survives the export's half-tile crossfade."""
    import numpy as np
    rng = np.random.default_rng(seed)
    c = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(c, c)
    s = V - U            # across the grain (one strand per unit)
    t = U + V            # along the grain
    ph = rng.uniform(0, TAU, 16)
    # Ring spacing varies about +-20 % across the strand. Along the length the rings drift
    # sideways by well under a millimetre: the along-grain period is only 10.6 cm, so any larger
    # drift reads as a wavy, warped board (c08 review: the post looked bent).
    phase = (RINGS * s + .62 * np.sin(TAU * s + ph[0]) + .20 * np.sin(TAU * 2 * s + ph[1])
             + .035 * np.sin(TAU * t + ph[2]) + .025 * np.sin(TAU * V + ph[3])
             + .012 * np.sin(TAU * (3 * V - U) + ph[4]) + .008 * np.sin(TAU * (3 * U - V) + ph[9]))
    idx = np.floor(phase)
    f = phase - idx
    amp = rng.uniform(.55, 1.35, RINGS)[(idx.astype(np.int64)) % RINGS]
    early = np.exp(-f / .20) * amp
    late = np.exp(-(1 - f) / .06) * (.6 + .4 * amp)

    def streak(field, length):
        acc = np.zeros_like(field)
        for j in range(length):
            acc += np.roll(field, (j, j), axis=(0, 1))
        return acc

    hits = (rng.random((n, n)) < (.003 + .030 * np.minimum(early, 1))).astype(np.float64)
    pores = np.minimum(streak(hits, 16), 1.0) + .5 * np.minimum(streak((rng.random((n, n)) < .0012).astype(np.float64), 40), 1.0)
    fibre = streak(rng.standard_normal((n, n)), 24) / math.sqrt(24)
    fibre = (fibre + np.roll(fibre, 1, axis=1)) * .5
    # Slow tone kept faint: a 10.6 cm tonal band on an 8 cm post face reads as a shading bulge.
    drift = (.010 * np.sin(TAU * t + ph[5]) + .009 * np.sin(TAU * s + ph[6])
             + .005 * np.sin(TAU * (2 * U + V) + ph[7]) + .004 * np.sin(TAU * (U - 2 * V) + ph[8]))
    shade = 1 - .25 * early - .10 * late - .12 * np.minimum(pores, 1.2) + .022 * fibre + drift
    shade = shade / shade.mean()
    warm = (1 - shade)[:, :, None] * np.array([-.16, 0.0, .30])[None, None, :]
    col = np.clip(np.array(ASH_SRGB)[None, None, :] * shade[:, :, None] - warm, 0, 1)
    relief = -(22e-6 * np.minimum(early, 1) + 40e-6 * np.minimum(pores, 1))
    return col.astype(np.float32), relief


def ash_material():
    import bpy
    import numpy as np
    if bpy.data.materials.get(ASH):
        return ASH
    col, relief = ash_maps()
    n = col.shape[0]
    S = 2 * n
    tex = np.ones((S, S, 4), np.float32)
    tex[:, :, :3] = np.tile(col, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + ASH, width=S, height=S, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    du = (WOOD_TILE_M / 2) / n
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * du)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile((nrm * .5 + .5).astype(np.float32), (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + ASH, width=S, height=S, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel())
    bump.pack()
    mat = bpy.data.materials.new(ASH)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    # The export sizes its bake tile from the first noise node (tile = 300 / scale m); this
    # unconnected probe sets 0.30 m. It feeds nothing and is dropped when the material is rebuilt.
    probe = tree.nodes.new('ShaderNodeTexNoise')
    probe.inputs['Scale'].default_value = 300.0 / WOOD_TILE_M
    colour = tree.nodes.new('ShaderNodeTexImage')
    colour.image = img
    colour.extension = 'REPEAT'
    tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    relief_node = tree.nodes.new('ShaderNodeTexImage')
    relief_node.image = bump
    relief_node.extension = 'REPEAT'
    nmap = tree.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 1.0
    tree.links.new(relief_node.outputs['Color'], nmap.inputs['Color'])
    tree.links.new(nmap.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = 0.0
    shader.inputs['Roughness'].default_value = .56
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in ASH_SRGB]
    mat.diffuse_color = (*lin, 1)
    mat.roughness = .56
    return ASH


def finishes():
    _plain(WHITE, WHITE_SRGB, .44, 0.0)
    _plain(BRASS, BRASS_SRGB, .38, 1.0)
    _plain(ZINC, ZINC_SRGB, .45, 1.0)
    _plain(THROAT, THROAT_SRGB, .70, 0.0)
    ash_material()


# --------------------------------------------------------------------------- grain coordinates
def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _uv(along_m, across_m):
    ca, sa = math.cos(GRAIN_ANGLE), math.sin(GRAIN_ANGLE)
    return (along_m * ca - across_m * sa, along_m * sa + across_m * ca)


def grain_uv(me, to_cm, grain):
    """authored_m coordinates (metres) with U along the part's grain direction."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    cos = [to_cm(v.co) for v in me.vertices]
    if grain[0] == 'turned':
        _, o, ax, e1, r = grain
        e2 = (ax[1] * e1[2] - ax[2] * e1[1], ax[2] * e1[0] - ax[0] * e1[2], ax[0] * e1[1] - ax[1] * e1[0])
        for poly in me.polygons:
            pts = [cos[me.loops[li].vertex_index] for li in poly.loop_indices]
            angs = []
            for p in pts:
                d = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
                angs.append(math.atan2(_dot(d, e2), _dot(d, e1)))
            ref = angs[0]
            angs = [ref + (a - ref + math.pi) % TAU - math.pi for a in angs]
            for li, p, a in zip(poly.loop_indices, pts, angs):
                d = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
                layer.data[li].uv = _uv(_dot(d, ax) / 100 + .021, a * r / 100 + .057)
        return
    _, gdir, c1, c2 = grain
    axes = (gdir, c1, c2)
    for poly in me.polygons:
        nrm = poly.normal
        dots = [_dot(nrm, a) for a in axes]
        k = max(range(3), key=lambda j: abs(dots[j]))
        su, sv = FACE_SHIFT[(k, 1 if dots[k] > 0 else -1)]
        for li in poly.loop_indices:
            p = cos[me.loops[li].vertex_index]
            if k == 1:
                along, across = _dot(p, gdir), _dot(p, c2)
            elif k == 2:
                along, across = _dot(p, gdir), _dot(p, c1)
            else:
                along, across = _dot(p, c1), _dot(p, c2)
            layer.data[li].uv = _uv(along / 100 + su, across / 100 + sv)


# --------------------------------------------------------------------------- build
def fit_of(n, dims):
    """Scale and shift (metres) the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def build(n, b):
    W, D, H = [float(v) for v in b.dims]
    t = float(b.params.get('panel_thickness_cm', 0.15))
    scale, shift = fit_of(n, (W, D, H))
    raw = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    finishes()
    for entry in parts(W, D, H, t):
        name, shells, mat, grain = entry[:4]
        extra = entry[4] if len(entry) > 4 else None
        verts, faces = merge(*shells)
        ob = b.create(name, [raw(v) for v in verts], faces, mat, smooth=True, recalc=False)
        me = ob.data
        if extra:
            me.materials.append(b.material(extra['second']))
            first = sum(len(f) for _, f in shells[:extra['second_from']])
            for i, poly in enumerate(me.polygons):
                poly.material_index = 1 if i >= first else 0
        if grain is not None:
            grain_uv(me, to_cm, grain)
        me.update()
