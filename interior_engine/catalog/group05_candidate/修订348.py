"""方形收纳篮（扁编片平纹编织）：真实压一挑一的编片、包芯内折翻边、编织内底与两端包边提手孔。

Construction (all strips are one flat natural-fibre strip, 1.4 mm thick, with rounded edges):

* Stakes. Every stake of the front and back walls is one long strip that runs up the front wall,
  across the floor and up the back wall (the side-wall stakes likewise run left to right). On the
  floor the two families are plain-woven with each other; at the bottom edge each stake turns up
  around a round base cane that runs around the inside of the floor edge. A narrower stake is bent
  round each plan corner and tucked in under the base cane.
* Weavers. Horizontal rows go round the basket over one stake and under the next (alternate rows
  start the other way), so every crossing is a real over/under with the strips bending in the gaps.
  The rows are closed rings spliced behind a stake on the inside of the back wall.
* Rim. Above the top row every stake rolls outward and over a round rim cane and is tucked down on
  the inside over the top row, giving a rolled, folded-over edge made of the stakes themselves.
* Hand holds. The two end walls have a hand hole whose clear height is the contract layout
  detail (3.5 cm). Its cut strip ends are wrapped by a bound edge.

The strip finish is the contract material slot (`front_material_ref`) for every part. Its image is
generated here from filtered noise: fine fibres along the strip, fibre bundles, a few darker fibres
and slow tone drift, with a matching tangent-space fibre relief. UVs are authored per strip (written
into the single exported UV map) with U along the strip, so the fibres follow every bend.

Lengths are centimetres in the finished frame and are mapped through the contract calibration, so
the default fit and the calibrated fit used for edited parameters both land on the contract box.
"""
import hashlib
import math

TH = 0.14                    # strip thickness
EPS = 0.02                   # clearance where strips touch
H_W = 0.09                   # weaver centre offset at a crossing (+ outside)
H_S = TH + EPS - H_W         # stake centre offset at a crossing
H_B = (TH + EPS) / 2         # floor crossings
ZB = H_B + TH / 2            # floor strip centre plane (lowest strip face at z = 0)
GAP = 0.35                   # gap between neighbouring strips
STAKE_PITCH = 2.2
ROW_PITCH = 2.1              # minimum row pitch
R_PLAN = 1.4                 # plan corner radius of the wall centre line
R_BEND = 0.5                 # bottom edge bend (stake centre line)
ROD_R = R_BEND - TH / 2 - 0.03
CORE_R = 0.45                # rim cane
R_FOLD = CORE_R + TH / 2 + EPS
RIM_RISE = 1.1               # top row top edge to rim cane centre
FOLD_STRAIGHT = 0.25         # straight run of the fold legs next to the cane
N_IN = H_W + TH + EPS        # tucked leg lies on the inner face of the wall
TUCK = 0.6                   # share of the top row covered by the tucked ends
FIRST_ROW = 1.0              # bottom edge of the first row
E_OUT = R_FOLD + TH / 2      # rim overhang: outer face of the rolled rim to the wall centre line
HOLD_CLEAR_H = 3.5           # contract layout detail: clear height of the hand hole
HOLD_CLEAR_W = 9.0
BIND_N = 0.30                # half thickness of the bound edge across the wall
BIND_CORNER = 0.5
TAB_END = 0.15               # corner stake tab stops this far from the plan corner centre
STRIP = [(1, 0), (.8, 1), (-.8, 1), (-1, 0), (-.8, -1), (.8, -1)]
CORNER_STRIP = [(1, 0), (.8, 1), (.4, 1), (0, 1), (-.4, 1), (-.8, 1), (-1, 0),
                (-.8, -1), (-.4, -1), (0, -1), (.4, -1), (.8, -1)]
TILE_PX = 1024
UV_PER_M = 4.0              # texture tiles per metre of strip: 25 cm tile, 0.24 mm per texel


def smooth(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)


def dsmooth(t):
    return 6 * t * (1 - t) if 0 < t < 1 else 0.


class Plan:
    """Rounded-rectangle wall centre line; s runs anticlockwise from the left end of the front wall."""

    def __init__(self, A, B, R):
        self.A, self.B, self.R = A, B, R
        self.lx, self.ly, self.q = 2 * (A - R), 2 * (B - R), math.pi * R / 2
        a, b = A - R, B - R
        self.segs = [('line', self.lx, (-a, -B), (1, 0), (0, -1)), ('arc', self.q, (a, -b), -math.pi / 2),
                     ('line', self.ly, (A, -b), (0, 1), (1, 0)), ('arc', self.q, (a, b), 0.),
                     ('line', self.lx, (a, B), (-1, 0), (0, 1)), ('arc', self.q, (-a, b), math.pi / 2),
                     ('line', self.ly, (-A, b), (0, -1), (-1, 0)), ('arc', self.q, (-a, -b), math.pi)]
        self.start, acc = [], 0.
        for seg in self.segs:
            self.start.append(acc)
            acc += seg[1]
        self.P = acc

    def frame(self, s):
        s %= self.P
        i = max(k for k in range(8) if self.start[k] <= s + 1e-12)
        seg, t = self.segs[i], s - self.start[i]
        if seg[0] == 'line':
            (x, y), (dx, dy), nrm = seg[2], seg[3], seg[4]
            return (x + t * dx, y + t * dy), nrm
        (cx, cy), a0 = seg[2], seg[3]
        ang = a0 + t / self.R
        nrm = (math.cos(ang), math.sin(ang))
        return (cx + self.R * nrm[0], cy + self.R * nrm[1]), nrm

    def on_arc(self, s):
        s %= self.P
        i = max(k for k in range(8) if self.start[k] <= s + 1e-12)
        return self.segs[i][0] == 'arc'

    def point(self, s, n, z):
        (x, y), (nx, ny) = self.frame(s)
        return (x + n * nx, y + n * ny, z)


def push(path, item, key=lambda p: p):
    if not path or max(abs(a - b) for a, b in zip(key(path[-1]), key(item))) > 1e-7:
        path.append(item)


class Basket:
    def __init__(self, dims):
        W, D, H = dims
        self.W, self.D, self.H = W, D, H
        A, B = W / 2 - E_OUT, D / 2 - E_OUT
        self.plan = pl = Plan(A, B, R_PLAN)
        self.A, self.B = A, B
        # stakes round the perimeter: (lo, hi, centre, width, wall, index on wall)
        nf = max(4, round(pl.lx / STAKE_PITCH))
        ns = max(4, round(pl.ly / STAKE_PITCH))
        self.nf, self.ns = nf, ns
        self.pf, self.ps = pl.lx / nf, pl.ly / ns
        stakes = []
        for wall, base, count, pitch in (('front', 0., nf, self.pf), ('right', pl.lx + pl.q, ns, self.ps),
                                         ('back', pl.lx + 2 * pl.q + pl.ly, nf, self.pf),
                                         ('left', 2 * pl.lx + 3 * pl.q + pl.ly, ns, self.ps)):
            for i in range(count):
                c = base + (i + .5) * pitch
                stakes.append(dict(c=c, w=pitch - GAP, wall=wall, i=i))
            corner = base + count * pitch + pl.q / 2
            stakes.append(dict(c=corner, w=pl.q - GAP, wall='corner', i={'front': 0, 'right': 1, 'back': 2, 'left': 3}[wall]))
        for k, st in enumerate(stakes):
            st['k'] = k
            st['lo'], st['hi'] = st['c'] - st['w'] / 2, st['c'] + st['w'] / 2
        self.stakes = stakes
        # rows
        self.zc = H - R_FOLD - TH / 2
        self.zt = self.zc - RIM_RISE
        span = self.zt - FIRST_ROW + GAP
        self.nr = max(6, int(span / ROW_PITCH))
        self.pitch = span / self.nr
        self.ww = self.pitch - GAP
        self.rows = [FIRST_ROW + self.ww / 2 + r * self.pitch for r in range(self.nr)]
        self.z_tuck = self.zt - TUCK * self.ww
        # hand holds in the two end walls, centred on the wall, two rows high, just under the top row
        m = 5 if ns % 2 else 4
        self.hold = None
        if ns >= m + 4 and self.nr >= 6:
            r1, r2 = self.nr - 3, self.nr - 2
            z_lo = self.rows[r1] - self.ww / 2 - GAP / 2
            z_hi = self.rows[r2] + self.ww / 2 + GAP / 2
            a = (z_hi - z_lo - HOLD_CLEAR_H) / 2
            half = m * self.ps / 2
            assert a >= .3 and half - a > 2 and self.z_tuck > z_hi + a + .1, 'hand hold does not fit'
            first = (ns - m) // 2
            self.hold = dict(rows=(r1, r2), z_lo=z_lo, z_hi=z_hi, a=a, half=half, cut=set(range(first, first + m)),
                             centres={'right': pl.lx + pl.q + pl.ly / 2, 'left': 2 * pl.lx + 3 * pl.q + 1.5 * pl.ly})

    # ---- over/under rule: +1 = weaver outside the stake
    @staticmethod
    def sigma(r, k):
        return 1 if (r + k) % 2 == 0 else -1

    def weaver_n(self, r, s):
        """Weaver centre offset and slope d n / d s at perimeter position s (any real s)."""
        P = self.plan.P
        s0 = s % P
        st = self.stakes
        for j, a in enumerate(st):
            if a['lo'] - 1e-9 <= s0 <= a['hi'] + 1e-9:
                return self.sigma(r, a['k']) * H_W, 0.
            b = st[(j + 1) % len(st)]
            lo, hi = a['hi'], b['lo'] + (P if j == len(st) - 1 else 0)
            for x in (s0, s0 + P):
                if lo < x < hi:
                    t = (x - lo) / (hi - lo)
                    v1, v2 = self.sigma(r, a['k']) * H_W, self.sigma(r, b['k']) * H_W
                    return v1 + (v2 - v1) * smooth(t), (v2 - v1) * dsmooth(t) / (hi - lo)
        raise ValueError(s)

    def weaver_samples(self, sa, sb):
        P, pl = self.plan.P, self.plan
        out = [sa, sb]
        for rep in range(int(math.floor(sa / P)) - 1, int(math.ceil(sb / P)) + 1):
            off = rep * P
            st = self.stakes
            for j, a in enumerate(st):
                lo, hi = a['lo'] + off, a['hi'] + off
                out += [lo, hi]
                if a['wall'] == 'corner':
                    k = max(2, math.ceil(a['w'] / pl.R / math.radians(12)))
                    out += [lo + (hi - lo) * i / k for i in range(1, k)]
                nxt = st[(j + 1) % len(st)]['lo'] + off + (P if j == len(st) - 1 else 0)
                out += [hi + (nxt - hi) * f for f in (.25, .5, .75)]
        out = sorted(x for x in out if sa - 1e-9 <= x <= sb + 1e-9)
        res = []
        for x in out:
            if not res or x - res[-1] > 1e-6:
                res.append(x)
        return res

    # ---- stake meridian: list of (n, z), bottom edge first, then up the wall, over the rim, tucked
    def stake_n(self, k, z):
        """Stake centre offset in the wall zone."""
        zb_top = ZB + R_BEND
        vals = [-self.sigma(r, k) * H_S for r in range(self.nr)]
        if z <= FIRST_ROW:
            return vals[0] * smooth((z - zb_top) / (FIRST_ROW - zb_top))
        for r, zr in enumerate(self.rows):
            lo, hi = zr - self.ww / 2, zr + self.ww / 2
            if z <= hi + 1e-12:
                if z >= lo - 1e-12:
                    return vals[r]
                plo = self.rows[r - 1] + self.ww / 2
                return vals[r - 1] + (vals[r] - vals[r - 1]) * smooth((z - plo) / (lo - plo))
        top = self.zc - FOLD_STRAIGHT
        return vals[-1] + (R_FOLD - vals[-1]) * smooth((z - self.zt) / (top - self.zt))

    def wall_z(self):
        zb_top = ZB + R_BEND
        zs = [zb_top] + [zb_top + (FIRST_ROW - zb_top) * f for f in (.25, .5, .75)]
        for r, zr in enumerate(self.rows):
            lo, hi = zr - self.ww / 2, zr + self.ww / 2
            if r:
                plo = self.rows[r - 1] + self.ww / 2
                zs += [plo + (lo - plo) * f for f in (.25, .5, .75)]
            zs += [lo, hi]
        top = self.zc - FOLD_STRAIGHT
        zs += [self.zt + (top - self.zt) * f for f in (1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6)] + [top, self.zc]
        return zs

    def wall_half(self, k, part='all'):
        """(n, z) from the floor bend start up to the tucked end; part 'lower'/'upper' for hand-hold cuts."""
        bend = [(-R_BEND + R_BEND * math.sin(f), ZB + R_BEND - R_BEND * math.cos(f))
                for f in (math.pi / 2 * i / 6 for i in range(7))]
        zs = self.wall_z()
        h = self.hold
        if part != 'all':
            zs = sorted(set(zs) | {h['z_lo'], h['z_hi']})
            zs = [z for z in zs if (z <= h['z_lo'] + 1e-9 if part == 'lower' else z >= h['z_hi'] - 1e-9)]
        wall = [(self.stake_n(k, z), z) for z in zs]
        fold = [(R_FOLD * math.cos(f), self.zc + R_FOLD * math.sin(f)) for f in (math.pi * i / 12 for i in range(1, 13))]
        top = self.zc - FOLD_STRAIGHT
        inner = [(-R_FOLD, top)]
        for f in (1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6, 1.):
            z = top + (self.zt - top) * f
            inner.append((-R_FOLD + (R_FOLD - N_IN) * smooth(f), z))
        inner.append((-N_IN, self.z_tuck))
        out = []
        if part in ('all', 'lower'):
            for p in bend:
                push(out, p)
        for p in wall:
            push(out, p)
        if part in ('all', 'upper'):
            for p in fold + inner:
                push(out, p)
        return out

    def floor_run(self, span, crossings):
        """(d, z) across the floor between the two bend starts; crossings: (lo, hi, z offset)."""
        pts = [(R_BEND, ZB)]
        prev_d, prev_v = R_BEND, 0.
        for lo, hi, v in crossings:
            n = 4 if prev_v == 0. else 3
            for i in range(1, n + 1):
                f = i / (n + 1)
                pts.append((prev_d + (lo - prev_d) * f, ZB + prev_v + (v - prev_v) * smooth(f)))
            pts += [(lo, ZB + v), (hi, ZB + v)]
            prev_d, prev_v = hi, v
        end = span - R_BEND
        for i in range(1, 5):
            f = i / 5
            pts.append((prev_d + (end - prev_d) * f, ZB + prev_v * (1 - smooth(f))))
        pts.append((end, ZB))
        return pts

    def stake_by(self, wall, i):
        return next(st for st in self.stakes if st['wall'] == wall and st['i'] == i)

    def parts(self):
        """All parts: dicts with name, kind and geometry recipe."""
        pl, out = self.plan, []
        h = self.hold
        # weavers
        for r, zr in enumerate(self.rows):
            if h and r in h['rows']:
                cR, cL = h['centres']['right'], h['centres']['left']
                out.append(dict(name=f'weaver.row{r:02d}.back', kind='weaver', r=r, z=zr, sa=cR + h['half'], sb=cL - h['half'], closed=False))
                out.append(dict(name=f'weaver.row{r:02d}.front', kind='weaver', r=r, z=zr, sa=cL + h['half'], sb=cR - h['half'] + pl.P, closed=False))
                continue
            seam = next(st for st in self.stakes if st['wall'] == 'back' and st['i'] >= self.nf // 2 and self.sigma(r, st['k']) < 0)
            out.append(dict(name=f'weaver.row{r:02d}', kind='weaver', r=r, z=zr, sa=seam['c'], sb=seam['c'] + pl.P, closed=True))
        # front-back stakes: one strip each, front wall -> floor -> back wall
        span_y = 2 * self.B
        for i in range(self.nf):
            f, b = self.stake_by('front', i), self.stake_by('back', self.nf - 1 - i)
            cross = []
            for j in range(self.ns):
                st = self.stake_by('right', j)
                y = st['c'] - (pl.lx + pl.q) - (self.B - pl.R)       # right wall stake centre in y
                cross.append((y - st['w'] / 2 + self.B, y + st['w'] / 2 + self.B, (1 if (i + j) % 2 == 0 else -1) * H_B))
            path = self.join(self.wall_half(f['k']), self.floor_run(span_y, cross), self.wall_half(b['k']), span_y)
            out.append(dict(name=f'stake.front_back.{i:02d}', kind='stake', s=f['c'], w=f['w'], path=path))
        # left-right stakes: left wall -> floor -> right wall, cut round the hand holds
        span_x = 2 * self.A
        for j in range(self.ns):
            right = self.stake_by('right', j)
            left = self.stake_by('left', self.ns - 1 - j)
            cross = []
            for i in range(self.nf):
                st = self.stake_by('front', i)
                x = st['c'] - (self.A - pl.R)
                cross.append((x - st['w'] / 2 + self.A, x + st['w'] / 2 + self.A, -(1 if (i + j) % 2 == 0 else -1) * H_B))
            floor = self.floor_run(span_x, cross)
            if h and j in h['cut']:
                path = self.join(self.wall_half(left['k'], 'lower'), floor, self.wall_half(right['k'], 'lower'), span_x)
                out.append(dict(name=f'stake.left_right.{j:02d}.lower', kind='stake', s=left['c'], w=left['w'], path=path))
                for side, st in (('left', left), ('right', right)):
                    path = [(-n, z) for n, z in self.wall_half(st['k'], 'upper')]
                    out.append(dict(name=f'stake.left_right.{j:02d}.{side}_upper', kind='stake', s=st['c'], w=st['w'], path=path))
            else:
                path = self.join(self.wall_half(left['k']), floor, self.wall_half(right['k']), span_x)
                out.append(dict(name=f'stake.left_right.{j:02d}', kind='stake', s=left['c'], w=left['w'], path=path))
        # corner stakes, bent round the plan corner and tucked under the base cane
        for st in self.stakes:
            if st['wall'] != 'corner':
                continue
            path = [(pl.R - TAB_END, ZB)] + [(-n, z) for n, z in self.wall_half(st['k'])]
            out.append(dict(name=f'stake.corner.{st["i"]}', kind='stake', s=st['c'], w=st['w'], path=path, corner=True))
        out.append(dict(name='rim.cane', kind='ring', n=0., z=self.zc, rad=CORE_R))
        out.append(dict(name='base.cane', kind='ring', n=-R_BEND, z=ZB + R_BEND, rad=ROD_R))
        if h:
            for side in ('right', 'left'):
                out.append(dict(name=f'hand_hold.binding.{side}', kind='binding', c=h['centres'][side]))
        return out

    @staticmethod
    def join(near, floor, far, span):
        path = []
        for n, z in reversed(near):
            push(path, (-n, z))
        for p in floor:
            push(path, p)
        for n, z in far:
            push(path, (span + n, z))
        return path

    # ---- meshes in centimetres: verts, faces, per-corner UV (metres), flat faces
    def mesh(self, part):
        kind = part['kind']
        if kind == 'weaver':
            return self.weaver_mesh(part)
        if kind == 'stake':
            return self.stake_mesh(part)
        if kind == 'ring':
            return self.ring_mesh(part)
        return self.binding_mesh(part)

    def weaver_mesh(self, p):
        pl, r, zr, half = self.plan, p['r'], p['z'], self.ww / 2
        ss = self.weaver_samples(p['sa'], p['sb'])
        if p['closed']:
            ss = ss[:-1]
        rings, us = [], []
        for s in ss:
            n, m = self.weaver_n(r, s)
            L = math.hypot(1, m)
            ns_, nn = -m / L, 1 / L
            rings.append([pl.point(s + v * TH / 2 * ns_, n + v * TH / 2 * nn, zr + u * half) for u, v in STRIP])
            us.append((s - p['sa']) / 100)
        total = (p['sb'] - p['sa']) / 100
        return tube(rings, us, profile_v(STRIP, half, TH / 2), p['closed'], total, cap_uv(STRIP, half, TH / 2))

    def stake_mesh(self, p):
        pl, path, half = self.plan, p['path'], p['w'] / 2
        prof = CORNER_STRIP if p.get('corner') else STRIP
        rings, us, acc = [], [], 0.
        for i, (d, z) in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            td, tz = b[0] - a[0], b[1] - a[1]
            L = math.hypot(td, tz)
            nd, nz = -tz / L, td / L
            if i:
                acc += math.hypot(d - path[i - 1][0], z - path[i - 1][1])
            rings.append([pl.point(p['s'] + u * half, -(d + v * TH / 2 * nd), z + v * TH / 2 * nz) for u, v in prof])
            us.append(acc / 100)
        return tube(rings, us, profile_v(prof, half, TH / 2), False, acc / 100, cap_uv(prof, half, TH / 2))

    def ring_mesh(self, p):
        pl = self.plan
        ss = []
        for k, seg in enumerate(pl.segs):
            a = pl.start[k]
            steps = max(2, math.ceil(seg[1] / (pl.R + p['n']) / math.radians(10))) if seg[0] == 'arc' else 1
            ss += [a + seg[1] * i / steps for i in range(steps)]
        prof = [(math.cos(2 * math.pi * j / 12), math.sin(2 * math.pi * j / 12)) for j in range(12)]
        rings = [[pl.point(s, p['n'] + p['rad'] * c, p['z'] + p['rad'] * sn) for c, sn in prof] for s in ss]
        us = [s / 100 for s in ss]
        vs = [2 * math.pi * p['rad'] * j / 12 / 100 for j in range(13)]
        return tube(rings, us, vs, True, pl.P / 100)

    def binding_mesh(self, p):
        """Bound edge round a hand hole: a rounded rectangle of an oval section wrapping the cut ends."""
        pl, h = self.plan, self.hold
        c, half, a = p['c'], h['half'], h['a']
        zlo, zhi = h['z_lo'], h['z_hi']
        rc = min(BIND_CORNER, half - .01, (zhi - zlo) / 2 - .01)
        pts = []
        corners = [((c + half - rc, zlo + rc), -math.pi / 2), ((c + half - rc, zhi - rc), 0.),
                   ((c - half + rc, zhi - rc), math.pi / 2), ((c - half + rc, zlo + rc), math.pi)]
        for (cs, cz), a0 in corners:
            for i in range(7):
                ang = a0 + math.pi / 2 * i / 6
                pts.append((cs + rc * math.cos(ang), cz + rc * math.sin(ang), math.cos(ang), math.sin(ang)))
        prof = [(math.cos(2 * math.pi * j / 12), math.sin(2 * math.pi * j / 12)) for j in range(12)]
        rings, us, acc = [], [], 0.
        for i, (s, z, ns_, nz) in enumerate(pts):
            if i:
                acc += math.hypot(s - pts[i - 1][0], z - pts[i - 1][1])
            rings.append([pl.point(s + a * cc * ns_, BIND_N * sn, z + a * cc * nz) for cc, sn in prof])
            us.append(acc / 100)
        acc += math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
        per = [math.hypot(a * (math.cos(2 * math.pi * (j + 1) / 12) - math.cos(2 * math.pi * j / 12)),
                          BIND_N * (math.sin(2 * math.pi * (j + 1) / 12) - math.sin(2 * math.pi * j / 12))) for j in range(12)]
        vs = [sum(per[:j]) / 100 for j in range(13)]
        return tube(rings, us, vs, True, acc / 100)


def profile_v(prof, half_w, half_t):
    vs = [0.]
    for j in range(len(prof)):
        (u1, v1), (u2, v2) = prof[j], prof[(j + 1) % len(prof)]
        vs.append(vs[-1] + math.hypot((u2 - u1) * half_w, (v2 - v1) * half_t))
    return [v / 100 for v in vs]


def cap_uv(prof, half_w, half_t):
    return [(v * half_t / 100, u * half_w / 100) for u, v in prof]


def tube(rings, us, vs, closed, total_u, cap=None):
    """Quad tube through the profile rings; open tubes get flat fan caps. Returns verts, faces, uvs, flat."""
    k, m = len(rings[0]), len(rings)
    verts = [p for ring in rings for p in ring]
    faces, uvs, flat = [], [], []
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        ua, ub = us[i], (total_u if i2 == 0 else us[i2])
        for j in range(k):
            j2 = (j + 1) % k
            faces.append((i * k + j, i * k + j2, i2 * k + j2, i2 * k + j))
            uvs.append(((ua, vs[j]), (ua, vs[j + 1]), (ub, vs[j + 1]), (ub, vs[j])))
    if not closed:
        # Flat end caps (fan round the section centre), mapped flat in the plane of the section.
        cap = cap or [(0., 0.)] * k
        for i, sign in ((0, -1), (m - 1, 1)):
            ring = rings[i]
            centre = tuple(sum(p[c] for p in ring) / k for c in range(3))
            ci = len(verts)
            verts.append(centre)
            uv = lambda j: (us[i] + cap[j][0], .05 + cap[j][1])
            for j in range(k):
                j2 = (j + 1) % k
                if sign < 0:
                    faces.append((ci, i * k + j2, i * k + j)); uvs.append(((us[i], .05), uv(j2), uv(j)))
                else:
                    faces.append((ci, i * k + j, i * k + j2)); uvs.append(((us[i], .05), uv(j), uv(j2)))
                flat.append(len(faces) - 1)
    # outward winding: positive enclosed volume
    vol = 0.
    for f in faces:
        p0 = verts[f[0]]
        for a, b in zip(f[1:-1], f[2:]):
            p1, p2 = verts[a], verts[b]
            vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
                    + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0]))
    if vol < 0:
        faces = [tuple(reversed(f)) for f in faces]
        uvs = [tuple(reversed(t)) for t in uvs]
    return verts, faces, uvs, flat


# ---------------------------------------------------------------- material (Blender only)
def fibre_finish(ref):
    """The contract strip finish with a generated fibre image and fibre relief; a separate datablock."""
    import bpy
    import numpy as np
    from .geometry import FORM_PBR, PALETTE
    name = f'{ref}_plaited_fibre'
    if bpy.data.materials.get(name):
        return name
    swatch = (FORM_PBR.get(ref, {}).get('sRGB') or '').lstrip('#') or PALETTE.get(str(ref).lower()) or 'c1a074'
    tint = np.array([int(swatch[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    half = TILE_PX
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big'))
    fu = np.fft.fftfreq(half)[None, :]     # columns: along the strip (U)
    fv = np.fft.fftfreq(half)[:, None]     # rows: across the strip (V)

    def streaks(along, across):
        spec = np.fft.fft2(rng.standard_normal((half, half)))
        spec = spec * np.exp(-2 * (math.pi * along * fu) ** 2 - 2 * (math.pi * across * fv) ** 2)
        f = np.real(np.fft.ifft2(spec))
        return (f - f.mean()) / f.std()
    # One tile covers 25 cm of strip (UV_PER_M): 0.24 mm per texel. The noise is periodic over the
    # full tile, so it wraps without a seam and nothing repeats inside one 25 cm tile.
    fine = streaks(40, .8)                 # single fibres, about 0.3 mm wide and 1 cm long
    bundle = streaks(120, 2.6)             # fibre bundles
    drift = streaks(260, 60) + .7 * streaks(500, 160)   # slow tone change between strips and along them
    dark = np.clip(streaks(70, .7) - 2.2, 0, 1.)         # occasional darker fibres
    nodes = np.clip(streaks(6, 3) - 3.0, 0, 1.)          # small flecks
    shade = 1 + .09 * fine + .045 * bundle + .04 * drift / drift.std() - .22 * dark - .30 * nodes
    shade = shade / float(shade.mean())
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0, .30], np.float32)[None, None, :]
    colour = np.clip(tint[None, None, :] * (shade[:, :, None] - warm), 0, 1)
    tex = np.ones((TILE_PX, TILE_PX, 4), np.float32)
    tex[:, :, :3] = colour
    img = bpy.data.images.new('Texture_' + name, width=TILE_PX, height=TILE_PX, alpha=False)
    img.pixels.foreach_set(tex.ravel()); img.pack()
    # Relief: fibres stand proud, darker fibres and flecks lie lower. Slopes per texel.
    height = .8 * fine + .6 * bundle - 1.2 * dark - 1.5 * nodes
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    k = .13 / math.sqrt(float((gx * gx + gy * gy).mean()))
    nrm = np.stack((-k * gx, -k * gy, np.ones_like(gx)), -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    tex[:, :, :3] = nrm * .5 + .5
    relief = bpy.data.images.new('Relief_' + name, width=TILE_PX, height=TILE_PX, alpha=False, is_data=True)
    relief.colorspace_settings.name = 'Non-Color'
    relief.pixels.foreach_set(tex.ravel()); relief.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node = tree.nodes.new('ShaderNodeTexImage'); node.image = img
    tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    rnode = tree.nodes.new('ShaderNodeTexImage'); rnode.image = relief
    nmap = tree.nodes.new('ShaderNodeNormalMap'); nmap.uv_map = 'UVMap'; nmap.inputs['Strength'].default_value = .6  # full strength reads as carved ridges
    tree.links.new(rnode.outputs['Color'], nmap.inputs['Color'])
    tree.links.new(nmap.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Roughness'].default_value = .72
    shader.inputs['Metallic'].default_value = 0.
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in colour.reshape(-1, 3).mean(0).tolist()]
    mat.diffuse_color = (*lin, 1)
    return name


def build(n, b):
    from .runtime import definition
    ref = definition(n)['calibration']
    scale, offset = ref['fit_scale'], ref['fit_offset_relative']
    dims = list(b.dims)
    shift = [o * d / 100 for o, d in zip(offset, dims)]
    to_m = lambda p: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(p))
    finish = fibre_finish(b.params['front_material_ref'])
    basket = Basket(dims)
    for part in basket.parts():
        verts, faces, uvs, flat = basket.mesh(part)
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, finish, smooth=True)
        mesh = ob.data
        for i in flat:
            mesh.polygons[i].use_smooth = False
        # Overwrite the builder's box projection in the one exported UV map: U runs along each strip,
        # V round its section, one texture tile per 25 cm (UV_PER_M), so the fibres follow every bend.
        layer = mesh.uv_layers['UVMap']
        for poly, corner_uvs in zip(mesh.polygons, uvs):
            for li, (u, v) in zip(poly.loop_indices, corner_uvs):
                layer.data[li].uv = (u * UV_PER_M, v * UV_PER_M)
        mesh.update()
