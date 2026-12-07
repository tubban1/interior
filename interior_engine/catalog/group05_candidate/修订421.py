"""壁装花园龙头（不锈钢）：圆形墙封盘、进水六角、铸造阀体与阀盖、压盖螺母、深灰星形手轮、带螺纹出水嘴。

INT-B-421 garden_tap / wall. A wall-mounted bib tap in one satin (or brushed) stainless finish.
Contract frame: width X, depth Y, height Z; the wall is the plane y = 0 (the item lies in
-d <= y <= 0, local -Y is the front), and the box is centred in X and Z:
[-W/2, -D, -H/2] .. [W/2, 0, H/2].

Construction, back to front (all sizes are real centimetres in the finished frame):
* Wall rosette: a round, turned escutcheon whose diameter is the contract width. Flat back on the
  wall with a 0.6 mm chamfer, a 2.8 mm rounded front arris, a conical front face rising to a flat
  seat for the inlet hex. The back carries the inlet core: a recessed socket and a 1.1 cm water
  bore (the threaded supply tail is in the wall, so nothing crosses y = 0). 128 segments.
* Inlet hex (spanner flats, 2.6 cm A/F) seated on the rosette, chamfered both ends.
* Body and spout are ONE swept, closed tube along the water path: the inlet neck, a cast valve
  chamber that swells smoothly (cosine shoulders, no crease) to 3.5 cm, a long taper down to the
  outlet pipe (outer diameter = pipe_diameter_cm), a continuous 3.6 cm-radius bend (24 steps,
  64 sides) and a vertical drop. No separate spout part, so no seam between body and spout.
* Bonnet boss cast on top of the chamber: its foot is a fillet that follows the chamber
  surface (the bottom ring lies on the curved body, 0.2 mm in; 4.2 mm radius), then a round boss, a 2.4 cm A/F
  bonnet hex, a turned neck, a 1.7 cm A/F gland (packing) nut and a short visible spindle.
* Handwheel: a five-lobed star knob in dark graphite glass-filled polymer (rounded arrises, hub
  underneath), with a turned stainless cover cap whose crown is the top of the box.
* Outlet nozzle: a collar, an undercut and a real helical external thread (1/2" BSP form, 1.81
  mm pitch, rounded crests and roots, run-out at both ends), then a chamfered mouth and an open
  bore. The collar's front is the -Y extreme of the box; the mouth is its bottom.

Every part is a closed solid. Parts join the way the real ones do (threaded or cast in): the
spout end sits inside the nozzle collar, the neck inside the inlet hex, the spindle in the knob
hub, the cap in the knob recess; nothing is coplanar with a neighbour. Hard arrises carry small
real-scale chamfers/roundings in the profiles and are marked sharp only where the surface creases.

Finish: satin_stainless (default) or brushed_stainless from primary_material_ref, one metal for
every metal part (the shared recipe mixed brass parts and a pink plastic wheel). Generated here:
a fine directional polish/brush streak base colour and a matching streak normal map, periodic per
half tile. The export tile is set to 0.10 m (about 100 px per cm) through an unconnected noise
probe. Authored UVs (metres) run the streaks along the tube on the body and round the axis on
turned parts (concentric turning marks on the rosette), with a whole number of half tiles round
each circumference so the wrap has no seam. The knob is a matte textured polymer (fine VDI-like
grain). Nothing is downloaded.

All lengths are centimetres in the finished frame, mapped back through the contract calibration,
so the default fit and the calibrated fit used for edited parameters both land exactly on the
contract box. width_cm sets the rosette diameter, depth_cm the reach of the spout, height_cm the
drop of the outlet below the body, pipe_diameter_cm the spout and nozzle (thread) diameter.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'
EXPORT_TILE_M = 0.10        # bake tile of both materials (unconnected noise probe, scale 300/tile)
HALF_M = EXPORT_TILE_M / 2  # generated textures repeat every half tile

# ------------------------------------------------------------------ layout (cm)
STACK = 6.2          # body axis to the top of the cover cap
RC = 1.75            # valve chamber radius
R_NECK = 1.05        # inlet neck radius
PLATEAU = 0.7        # half length of the full chamber radius
FALL_BACK = 1.6      # chamber shoulder towards the wall
FALL_FRONT = 3.4     # chamber taper towards the spout
R_BEND = 3.6         # spout bend radius (centre line)
TUBE_SIDES = 64
# rosette
ROS_T = 0.80         # rosette depth at the hex seat
ROS_EDGE = 0.28      # rounded front arris
# inlet hex
HEX_AF = 2.6
HEX_T0, HEX_T1 = 0.76, 2.10
# bonnet stack, heights above the body axis
RB = 1.15            # boss radius
FIL = 0.42           # boss foot fillet (cast blend into the chamber)
FIL_STEPS = 10       # fillet rings over its quarter arc
BOSS_TOP = RC + 0.55
BON_AF, BON_Z0, BON_Z1 = 2.4, BOSS_TOP - 0.03, BOSS_TOP + 0.77
NECK_R, NECK_Z0, NECK_Z1 = 0.80, BON_Z1 - 0.02, BON_Z1 + 0.39
GLAND_AF, GLAND_Z0, GLAND_Z1 = 1.7, NECK_Z1 - 0.04, NECK_Z1 + 0.46
SPINDLE_R = 0.30
KNOB_Z0 = GLAND_Z1 + 0.23
KNOB_LOBES = 5
CAP_R = 0.94
CAP_H = 0.18         # cap crown above the knob top
# nozzle (h measured down from the collar top)
PITCH = 0.181        # 1/2" BSP, 14 threads per inch
THREAD_DEPTH = 0.11
THREAD_LEN = 1.00
THREAD_STEPS = 9     # rings per pitch
COLLAR_OUT = 0.16    # collar radius beyond the pipe radius
NOZZLE_LEN = 0.48 + THREAD_LEN + 0.05
SHARP_DEG = 27.0
HEX_SHARP_DEG = 8.0  # hex nuts: flats are planar, so every flat/chamfer edge is a crease

# ------------------------------------------------------------------ finishes
METAL_SRGB = {'satin_stainless': 'bcc1c3', 'brushed_stainless': 'b5bbbc'}
METAL_ROUGH = {'satin_stainless': 0.30, 'brushed_stainless': 0.37}
METAL_GRAIN = {'satin_stainless': (0.020, 0.012), 'brushed_stainless': (0.045, 0.032)}
KNOB_MAT = 'garden_tap_graphite_polymer_knob'
KNOB_SRGB = '3b3f42'
KNOB_ROUGH = 0.52


# ------------------------------------------------------------------ small vector helpers
def _add(*vs):
    return tuple(sum(v[k] for v in vs) for k in range(3))


def _mul(v, s):
    return (v[0] * s, v[1] * s, v[2] * s)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _smooth(t):
    """0 -> 1 with zero slope at both ends (cosine shoulder)."""
    t = min(1.0, max(0.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


# ------------------------------------------------------------------ mesh building
class Shell:
    """Closed solid: vertices (cm), faces, per-corner authored UV (m), name and material."""

    def __init__(self, name, mat):
        self.name, self.mat = name, mat
        self.sharp_deg = SHARP_DEG
        self.v, self.f, self.uv = [], [], []

    def add_rings(self, rings, svals, segs, mode, around):
        """rings: list of [point] (pole) or list of segs points; svals: profile length (cm) per ring.
        mode 'turn': u round the axis, v along the profile; 'sweep': u along the path, v round it."""
        idx = []
        for ring in rings:
            ids = []
            for p in ring:
                ids.append(len(self.v))
                self.v.append(tuple(p))
            idx.append(ids)

        def uv(ring, step):
            a = step / segs * around
            s = svals[ring] / 100.0
            return (a, s) if mode == 'turn' else (s, a)

        for i in range(len(idx) - 1):
            a, b = idx[i], idx[i + 1]
            if len(a) == 1 and len(b) == 1:
                continue
            for j in range(segs):
                k = j + 1
                if len(a) == 1:
                    face = (a[0], b[k % segs], b[j])
                    corners = [uv(i, j + .5), uv(i + 1, k), uv(i + 1, j)]
                elif len(b) == 1:
                    face = (a[j], a[k % segs], b[0])
                    corners = [uv(i, j), uv(i, k), uv(i + 1, j + .5)]
                else:
                    face = (a[j], a[k % segs], b[k % segs], b[j])
                    corners = [uv(i, j), uv(i, k), uv(i + 1, k), uv(i + 1, j)]
                self.f.append(face)
                self.uv.append(corners)
        return self

    def orient(self):
        """Make the winding outward (positive enclosed volume)."""
        vol = 0.0
        for f in self.f:
            p0 = self.v[f[0]]
            for a, b in zip(f[1:-1], f[2:]):
                p1, p2 = self.v[a], self.v[b]
                vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
                        + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0]))
        if vol < 0:
            self.f = [tuple(reversed(f)) for f in self.f]
            self.uv = [list(reversed(c)) for c in self.uv]
        return self


def around_m(r_cm):
    """Whole number of half tiles round a circumference of radius r (cm)."""
    return max(1, round(TAU * r_cm / 100.0 / HALF_M)) * HALF_M


def lathe(name, mat, origin, axis, e1, profile, segs, rfn=None, phase=0.0):
    """Turned solid. profile: (r, h[, tag]) from pole to pole (r == 0 is a pole on the axis)."""
    e2 = _cross(axis, e1)
    rings, svals, s = [], [], 0.0
    for k, item in enumerate(profile):
        r, hgt = item[0], item[1]
        if k:
            s += math.hypot(r - profile[k - 1][0], hgt - profile[k - 1][1])
        svals.append(s)
        base = _add(origin, _mul(axis, hgt))
        if r <= 1e-9:
            rings.append([base])
            continue
        ring = []
        for j in range(segs):
            a = phase + TAU * j / segs
            rr = rfn(item, a) if rfn else r
            ring.append(_add(base, _mul(e1, rr * math.cos(a)), _mul(e2, rr * math.sin(a))))
        rings.append(ring)
    rmax = max(item[0] for item in profile)
    return Shell(name, mat).add_rings(rings, svals, segs, 'turn', around_m(rmax)).orient()


def hex_rfn(af, phase=0.0):
    inr = af / 2

    def rfn(item, a):
        dl = (a - phase + math.pi / 6) % (math.pi / 3) - math.pi / 6
        return min(item[0], inr / math.cos(dl))
    return rfn


def hex_profile(af, length, chamfer_h=0.12):
    inr = af / 2
    full = inr / math.cos(math.pi / 6) + 0.2      # beyond the corners: the hex clamp decides
    c0 = inr - 0.03
    return [(0.0, 0.0), (c0, 0.0), (full, chamfer_h), (full, length - chamfer_h), (c0, length), (0.0, length)]


# ------------------------------------------------------------------ parts
def body_radius(y, y_c, rp):
    dy = y - y_c
    if dy >= 0:
        t = (dy - PLATEAU) / FALL_BACK
        return R_NECK + (RC - R_NECK) * (1 - _smooth(t))
    t = (-dy - PLATEAU) / FALL_FRONT
    return rp + (RC - rp) * (1 - _smooth(t))


def layout(w, d, h, p):
    rp = p / 2
    zA = h / 2 - STACK
    y_c = -4.8 * d / 17.0
    y_o = -d + rp + COLLAR_OUT
    y_bs = y_o + R_BEND
    z_ntop = -h / 2 + NOZZLE_LEN
    return dict(rp=rp, zA=zA, y_c=y_c, y_o=y_o, y_bs=y_bs, z_ntop=z_ntop)


def rosette(w, L, mat):
    R = w / 2
    prof = [(0.0, 0.62), (0.55, 0.62), (0.55, 0.26), (0.62, 0.20), (0.98, 0.20), (0.98, 0.05),
            (1.03, 0.0), (R - 0.06, 0.0), (R, 0.06), (R, 0.30)]
    for t in range(1, 7):
        a = math.radians(15 * t)
        prof.append((R - ROS_EDGE + ROS_EDGE * math.cos(a), 0.30 + ROS_EDGE * math.sin(a)))
    # conical front face rising gently to the seat of the inlet hex
    x0, t0 = R - ROS_EDGE, 0.30 + ROS_EDGE
    for k in range(1, 4):
        f = k / 4
        prof.append((x0 + (1.62 - x0) * f, t0 + (ROS_T - t0) * (f * (2 - f))))
    prof += [(1.62, ROS_T), (0.0, ROS_T)]
    return lathe('wall_rosette', mat, (0.0, 0.0, L['zA']), (0.0, -1.0, 0.0), (1.0, 0.0, 0.0), prof, 128)


def _hex_shading(shell):
    # Smooth shading across a flat and its narrow chamfer bent the flat's normals (wavy
    # highlights on the nut faces in c10-r2); a hex nut is shaded flat facet by facet.
    shell.sharp_deg = HEX_SHARP_DEG
    return shell


def inlet_hex(L, mat):
    prof = [(r, HEX_T0 + t) for r, t in hex_profile(HEX_AF, HEX_T1 - HEX_T0)]
    return _hex_shading(lathe('inlet_hex', mat, (0.0, 0.0, L['zA']), (0.0, -1.0, 0.0), (1.0, 0.0, 0.0), prof, 72,
                              hex_rfn(HEX_AF, math.pi / 2)))


def body(L, mat):
    rp, zA, y_c, y_bs, z_ntop = L['rp'], L['zA'], L['y_c'], L['y_bs'], L['z_ntop']
    pts = []      # (point, tangent, radius)
    ys = [-1.30]
    yb = y_c + PLATEAU + FALL_BACK
    ys += [yb - FALL_BACK * k / 11 for k in range(12)]
    ys += [y_c + PLATEAU - 2 * PLATEAU * k / 6 for k in range(1, 7)]
    yf = y_c - PLATEAU
    ys += [yf - FALL_FRONT * k / 20 for k in range(1, 21)]
    y_end = yf - FALL_FRONT
    n_str = max(1, math.ceil((y_end - y_bs) / 0.6))
    ys += [y_end - (y_end - y_bs) * k / n_str for k in range(1, n_str + 1)]
    for y in ys:
        pts.append(((0.0, y, zA), (0.0, -1.0, 0.0), body_radius(y, y_c, rp)))
    for k in range(1, 25):
        phi = math.radians(90 * k / 24)
        pts.append(((0.0, y_bs - R_BEND * math.sin(phi), zA - R_BEND * (1 - math.cos(phi))),
                    (0.0, -math.cos(phi), -math.sin(phi)), rp))
    z_be, z_end = zA - R_BEND, z_ntop - 0.05
    n_v = max(1, math.ceil((z_be - z_end) / 0.6))
    for k in range(1, n_v + 1):
        pts.append(((0.0, y_bs - R_BEND, z_be - (z_be - z_end) * k / n_v), (0.0, 0.0, -1.0), rp))
    B = (1.0, 0.0, 0.0)
    rings, svals, s = [[pts[0][0]]], [0.0], 0.0
    prev = pts[0][0]
    for i, (c, t, r) in enumerate(pts):
        U = _cross(B, t)                     # 0 degrees: under the body, behind the drop
        s += math.dist(c, prev) if i else 0.0
        prev = c
        rings.append([_add(c, _mul(U, r * math.cos(TAU * j / TUBE_SIDES)), _mul(B, r * math.sin(TAU * j / TUBE_SIDES)))
                      for j in range(TUBE_SIDES)])
        svals.append(s)
    rings.append([pts[-1][0]])
    svals.append(s)
    rmean = (RC + rp) / 2
    return Shell('body_and_spout', mat).add_rings(rings, svals, TUBE_SIDES, 'sweep', around_m(rmean)).orient()


def boss(L, mat, segs=64):
    rp, zA, y_c = L['rp'], L['zA'], L['y_c']

    def zs(x, y):
        r = body_radius(y, y_c, rp)
        return zA + math.sqrt(max(r * r - x * x, 0.0))

    def ring_at(rho, zfn):
        out = []
        for j in range(segs):
            a = TAU * j / segs
            x, y = rho * math.cos(a), y_c + rho * math.sin(a)
            out.append((x, y, zfn(x, y)))
        return out
    rings = [[(0.0, y_c, zA + 0.1)], ring_at(RB * 0.9, lambda x, y: zA + 0.3)]
    prof = [(0.0, 0.1), (RB * 0.9, 0.3)]
    for k in range(FIL_STEPS + 1):
        phi = math.radians(90 * k / FIL_STEPS)
        rho = RB + FIL * (1 - math.sin(phi))
        lift = FIL * (1 - math.cos(phi)) - (0.02 if k == 0 else 0.0)
        rings.append(ring_at(rho, lambda x, y, lift=lift: zs(x, y) + lift))
        prof.append((rho, RC + lift))
    top = zA + BOSS_TOP
    for rho, z in ((RB, top - 0.07), (RB - 0.025, top - 0.015), (RB - 0.07, top)):
        rings.append(ring_at(rho, lambda x, y, z=z: z))
        prof.append((rho, z - zA))
    rings.append([(0.0, y_c, top)])
    prof.append((0.0, BOSS_TOP))
    svals, s = [0.0], 0.0
    for a, b in zip(prof, prof[1:]):
        s += math.hypot(b[0] - a[0], b[1] - a[1])
        svals.append(s)
    return Shell('bonnet_boss', mat).add_rings(rings, svals, segs, 'turn', around_m(RB + FIL)).orient()


def bonnet_stack(L, mat):
    zA, y_c = L['zA'], L['y_c']
    up, ex = (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)
    out = []
    o = (0.0, y_c, zA + BON_Z0)
    out.append(_hex_shading(lathe('bonnet_hex', mat, o, up, ex, hex_profile(BON_AF, BON_Z1 - BON_Z0, 0.10), 72,
                                  hex_rfn(BON_AF))))
    hgt = NECK_Z1 - NECK_Z0
    prof = [(0.0, 0.0), (NECK_R, 0.0), (NECK_R, hgt - 0.07), (NECK_R - 0.02, hgt - 0.02), (NECK_R - 0.07, hgt), (0.0, hgt)]
    out.append(lathe('bonnet_neck', mat, (0.0, y_c, zA + NECK_Z0), up, ex, prof, 64))
    out.append(_hex_shading(lathe('gland_nut', mat, (0.0, y_c, zA + GLAND_Z0), up, ex,
                                  hex_profile(GLAND_AF, GLAND_Z1 - GLAND_Z0, 0.08), 72, hex_rfn(GLAND_AF))))
    z0, z1 = GLAND_Z1 - 0.06, KNOB_Z0 + 0.30
    prof = [(0.0, 0.0), (SPINDLE_R, 0.0), (SPINDLE_R, z1 - z0), (0.0, z1 - z0)]
    out.append(lathe('spindle', mat, (0.0, y_c, zA + z0), up, ex, prof, 32))
    return out


def knob(w, L, mat, segs=150):
    zA, y_c = L['zA'], L['y_c']
    rt = min(2.3, w / 2 - 0.3)
    rv = rt - 0.72
    zh = zA + KNOB_Z0
    zt = zA + STACK - CAP_H

    def star(a):
        return rv + (rt - rv) * (0.5 + 0.5 * math.cos(KNOB_LOBES * a))
    spec = [('pole', 0, 0, zh), ('c', 0.72, 0, zh), ('c', 0.78, 0, zh + 0.05), ('c', 0.80, 0, zh + 0.28),
            ('b', 0.80, 0.45, zh + 0.40, 0.35), ('b', 0.80, 0.80, zh + 0.47, 0.22),
            ('s', 0.12, 0, zh + 0.52), ('s', 0.05, 0, zh + 0.58), ('s', 0.0, 0, zh + 0.68),
            ('s', 0.0, 0, zt - 0.30), ('s', 0.03, 0, zt - 0.18), ('s', 0.09, 0, zt - 0.09),
            ('s', 0.18, 0, zt - 0.03), ('s', 0.30, 0, zt),
            ('b', 1.00, 0.45, zt + 0.015, 0.40), ('c', 1.00, 0, zt), ('c', 0.98, 0, zt - 0.02),
            ('c', 0.97, 0, zt - 0.12), ('pole', 0, 0, zt - 0.12)]
    rings, prof = [], []
    for item in spec:
        kind, z = item[0], item[3]
        if kind == 'pole':
            rings.append([(0.0, y_c, z)])
            prof.append((0.0, z))
            continue
        ring = []
        for j in range(segs):
            a = TAU * j / segs
            if kind == 'c':
                r = item[1]
            elif kind == 's':
                r = star(a) - item[1]
            else:
                t = item[2]
                r = (1 - t) * item[1] + t * (star(a) - item[4])
            ring.append((r * math.cos(a), y_c + r * math.sin(a), z))
        rings.append(ring)
        prof.append((sum(math.hypot(p[0], p[1] - y_c) for p in ring) / segs, z))
    svals, s = [0.0], 0.0
    for a, b in zip(prof, prof[1:]):
        s += math.hypot(b[0] - a[0], b[1] - a[1])
        svals.append(s)
    return Shell('star_handwheel', mat).add_rings(rings, svals, segs, 'turn', around_m(rt)).orient()


def cover_cap(L, mat):
    zA, y_c = L['zA'], L['y_c']
    zt = zA + STACK - CAP_H
    base = zt - 0.16
    top = zA + STACK
    prof = [(0.0, 0.0), (CAP_R - 0.02, 0.0), (CAP_R, 0.02), (CAP_R, zt + 0.06 - base)]
    for k in range(1, 6):
        a = math.radians(18 * k)
        prof.append((CAP_R - 0.12 + 0.12 * math.cos(a), zt + 0.06 - base + 0.09 * math.sin(a)))
    prof += [(0.55, top - base - 0.012), (0.28, top - base - 0.003), (0.0, top - base)]
    return lathe('handwheel_cap', mat, (0.0, y_c, base), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), prof, 64)


def nozzle(L, mat, segs=64):
    rp, y_o, z_ntop = L['rp'], L['y_o'], L['z_ntop']
    rm = rp + 0.05
    minor = rm - THREAD_DEPTH
    ri = rp - 0.32
    h0 = 0.48
    h1 = h0 + THREAD_LEN
    hb = NOZZLE_LEN
    prof = [(0.0, -0.30), (rp - 0.10, -0.30), (rp - 0.10, 0.0), (rp + COLLAR_OUT - 0.05, 0.0),
            (rp + COLLAR_OUT, 0.05), (rp + COLLAR_OUT, 0.37), (rp + COLLAR_OUT - 0.05, 0.42),
            (minor, 0.42), (minor, h0)]
    n = round(THREAD_LEN / PITCH * THREAD_STEPS)
    for k in range(1, n + 1):
        prof.append((rm, h0 + THREAD_LEN * k / n, 'T'))
    prof += [(minor - 0.05, hb), (ri + 0.06, hb), (ri, hb - 0.06), (ri, 0.15), (0.0, 0.15)]

    def rfn(item, a):
        if len(item) < 3:
            return item[0]
        hh = item[1]
        # right-hand helix seen from the mouth; crests and roots rounded (cosine form)
        ph = (hh - h0) / PITCH + a / TAU
        r = minor + THREAD_DEPTH * (0.5 + 0.5 * math.cos(TAU * ph))
        lim = minor + 0.9 * min(hh - h0, h1 - hh)        # run-out into the undercut and the mouth chamfer
        return max(minor, min(r, lim))
    return lathe('threaded_outlet', mat, (0.0, y_o, z_ntop), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0), prof, segs, rfn)


def parts(w, d, h, p, metal, polymer):
    L = layout(w, d, h, p)
    out = [rosette(w, L, metal), inlet_hex(L, metal), body(L, metal), boss(L, metal)]
    out += bonnet_stack(L, metal)
    out += [knob(w, L, polymer), cover_cap(L, metal), nozzle(L, metal)]
    return out


# ------------------------------------------------------------------ sharp edges
def _face_normal(verts, f):
    nx = ny = nz = 0.0
    for a, b in zip(f, f[1:] + f[:1]):
        p, q = verts[a], verts[b]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / m, ny / m, nz / m)


def sharp_edges(verts, faces, limit_deg=SHARP_DEG):
    owners = {}
    for fi, f in enumerate(faces):
        f = list(f)
        for a, b in zip(f, f[1:] + f[:1]):
            owners.setdefault(frozenset((a, b)), []).append(fi)
    normals = [_face_normal(verts, list(f)) for f in faces]
    lim = math.cos(math.radians(limit_deg))
    out = set()
    for e, fs in owners.items():
        if len(fs) == 2:
            n1, n2 = normals[fs[0]], normals[fs[1]]
            if n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < lim:
                out.add(e)
    return out


# ------------------------------------------------------------------ calibration
def calibration(n, dims):
    scale, shift = (1., 1., 1.), (0., 0., 0.)
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = tuple(ref['fit_scale'])
        shift = tuple(o * dd / 100 for o, dd in zip(ref['fit_offset_relative'], dims))
    except (OSError, KeyError, ValueError):
        pass
    return list(scale), list(shift)


# ------------------------------------------------------------------ textures (Blender only)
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


def _field(rng, n, along, across):
    """Periodic noise, correlated over `along` px in x (U) and `across` px in y (V)."""
    import numpy as np
    fu = np.fft.fftfreq(n)[None, :]
    fv = np.fft.fftfreq(n)[:, None]
    spec = np.fft.fft2(rng.standard_normal((n, n)))
    spec = spec * np.exp(-(fu * along * 2.2) ** 2) * np.exp(-(fv * across * 2.2) ** 2)
    return spec


def _real(spec):
    import numpy as np
    f = np.real(np.fft.ifft2(spec))
    return f / (f.std() or 1.0)


def _slopes(spec, n):
    import numpy as np
    fx = np.fft.fftfreq(n)[None, :]
    fy = np.fft.fftfreq(n)[:, None]
    sx = np.real(np.fft.ifft2(spec * 2j * np.pi * fx))
    sy = np.real(np.fft.ifft2(spec * 2j * np.pi * fy))
    k = math.sqrt(float((sx ** 2 + sy ** 2).mean())) or 1.0
    return sx / k, sy / k


def _normal_image(sx, sy):
    import numpy as np
    nrm = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm * .5 + .5


def metal_maps(key, n=512):
    """Fine directional polish streaks along U plus a few broader satin bands; faint mottle."""
    import numpy as np
    rng = np.random.default_rng(421 if key.startswith('satin') else 1421)
    amp, slope = METAL_GRAIN.get(key, METAL_GRAIN['satin_stainless'])
    s1 = _field(rng, n, 180, 0.0)
    s2 = _field(rng, n, 70, 1.2)
    s3 = _field(rng, n, 420, 5.0)
    mott = _real(_field(rng, n, 60, 60))
    grain = .55 * _real(s1) + .38 * _real(s2) + .25 * _real(s3)
    grain = np.clip(grain / (grain.std() or 1.0), -2.6, 2.6)
    shade = 1 + amp * grain + .008 * mott
    hx, hy = _slopes(.6 * s1 + .5 * s2 + .2 * s3, n)
    return np.clip(shade, .85, 1.15), _normal_image(slope * hx, slope * hy)


def polymer_maps(n=512):
    """Moulded VDI-like texture: fine isotropic grain (~0.3 mm) and a faint 3 mm mottle."""
    import numpy as np
    rng = np.random.default_rng(4210)
    fine = _field(rng, n, 2.0, 2.0)
    mid = _field(rng, n, 7.0, 7.0)
    mott = _real(_field(rng, n, 40, 40))
    shade = 1 + .035 * _real(fine) + .02 * mott
    hx, hy = _slopes(fine + .5 * mid, n)
    return np.clip(shade, .85, 1.15), _normal_image(.07 * hx, .07 * hy)


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def make_finish(name, srgb, rough, metallic, maps):
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(name)
    if mat is not None and mat.use_nodes and any(nd.type == 'TEX_IMAGE' for nd in mat.node_tree.nodes):
        return name
    mat = mat or bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    p = _principled(mat)
    tint = _lin(srgb)
    p.inputs['Base Color'].default_value = (*tint, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    for key, value in (('Coat Weight', 0.0), ('Sheen Weight', 0.0), ('Transmission Weight', 0.0),
                       ('Emission Strength', 0.0), ('Anisotropic', 0.0)):
        if key in p.inputs:
            p.inputs[key].default_value = value
    mat.diffuse_color = (*tint, 1)
    # The export sizes its bake tile from the first noise node (tile = 300 / scale m); this
    # unconnected probe sets EXPORT_TILE_M. It feeds nothing and is dropped when rebuilt.
    probe = tree.nodes.new('ShaderNodeTexNoise')
    probe.label = 'export tile size'
    probe.inputs['Scale'].default_value = 300.0 / EXPORT_TILE_M
    shade, normal = maps()
    half = shade.shape[0]
    tex = np.ones((half * 2, half * 2, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(np.array(tint, np.float32)[None, None, :] * shade[:, :, None]), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=half * 2, height=half * 2, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    tree.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = np.tile(normal, (2, 2, 1))
    nimg = bpy.data.images.new('Normal_' + name, width=half * 2, height=half * 2, alpha=False, is_data=True)
    nimg.colorspace_settings.name = 'Non-Color'
    nimg.pixels.foreach_set(tex.ravel())
    nimg.pack()
    nnode = tree.nodes.new('ShaderNodeTexImage')
    nnode.image = nimg
    nnode.extension = 'REPEAT'
    nm = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(nnode.outputs['Color'], nm.inputs['Color'])
    tree.links.new(nm.outputs['Normal'], p.inputs['Normal'])
    return name


# ------------------------------------------------------------------ build
def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    p = float(b.params.get('pipe_diameter_cm', 2.0))
    key = str(b.params.get('primary_material_ref') or 'satin_stainless')
    if key not in METAL_SRGB:
        key = 'satin_stainless'
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    metal = make_finish('garden_tap_' + key, METAL_SRGB[key], METAL_ROUGH[key], 1.0, lambda: metal_maps(key))
    polymer = make_finish(KNOB_MAT, KNOB_SRGB, KNOB_ROUGH, 0.0, polymer_maps)
    for part in parts(w, d, h, p, metal, polymer):
        ob = b.create(part.name, [to_m(v) for v in part.v], part.f, part.mat, smooth=True)
        me = ob.data
        sharp = sharp_edges(part.v, part.f, part.sharp_deg)
        attr = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
        attr.data.foreach_set('value', [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
        layer = me.uv_layers.new(name=AUTHORED_UV)
        k = 0
        for corners in part.uv:
            for u, v in corners:
                layer.data[k].uv = (u, v)
                k += 1
        me.update()
