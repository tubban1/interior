"""Propagation seedling tray with twenty-four recessed planting cells and partition grid.

Round 18: modelled as the real two-piece product - a thin-walled moulded 6x4 cell insert (1.4 mm
sheet, thin webs, perimeter flange with a turned-down skirt, tapered pocket cells with a rounded
floor and a real open drain hole) standing in a low drip tray (rolled rim, outward flange, drip lip,
moulded stacking bead). Both are single shell surfaces given real thickness with Solidify (offset 0,
so the outer extents land exactly on the reported bbox)."""
import math
import bpy
from interior_engine.catalog.modeling import root, attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form

T_INSERT = .14   # insert sheet thickness (cm)
T_TRAY = .16     # drip tray wall thickness (cm)


def _shell(o, part, verts_cm, faces, mat, thick):
    me = bpy.data.meshes.new(part)
    me.from_pydata([tuple(v / 100 for v in p) for p in verts_cm], [], faces); me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    so = ob.modifiers.new("moulded_wall", "SOLIDIFY"); so.thickness = thick / 100; so.offset = 0.0
    so.use_even_offset = True
    me.materials.append(create(mat))
    return ob


def _ring8(cx, cy, hx, hy, z):
    # corners + edge midpoints, counter-clockwise seen from above, starting at (-,-)
    return [(cx - hx, cy - hy, z), (cx, cy - hy, z), (cx + hx, cy - hy, z), (cx + hx, cy, z),
            (cx + hx, cy + hy, z), (cx, cy + hy, z), (cx - hx, cy + hy, z), (cx - hx, cy, z)]


def _cell_insert(o, w, d, h, mat):
    t = T_INSERT; nx, ny = 6, 4
    zt = h - t / 2                      # deck mid-surface: top face lands on h
    ex, ey = w / 2 - .9, d / 2 - .9     # deck edge sits just inside the drip-tray lip
    gx, gy = w / 2 - 1.8, d / 2 - 1.8   # cell field
    px, py = 2 * gx / nx, 2 * gy / ny
    web = .55
    ax, ay = (px - web) / 2, (py - web) / 2          # cell mouth half sizes
    zf = T_TRAY + t / 2 + .03                         # cell floors rest on the drip-tray floor
    bx, by = ax * .62, ay * .62                        # tapered pocket floor (wide enough to catch light)
    cxs = [-gx + (i + .5) * px for i in range(nx)]
    cys = [-gy + (j + .5) * py for j in range(ny)]
    xs = sorted(set([round(-ex, 4), round(ex, 4)] + [round(c + k * ax, 4) for c in cxs for k in (-1, 0, 1)]))
    ys = sorted(set([round(-ey, 4), round(ey, 4)] + [round(c + k * ay, 4) for c in cys for k in (-1, 0, 1)]))
    V = []; F = []; idx = {}
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            idx[i, j] = len(V); V.append((x, y, zt))

    def in_cell(x, y):
        return any(abs(x - c) < ax for c in cxs) and any(abs(y - c) < ay for c in cys)
    # deck (normals up)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            if in_cell((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
                continue
            F.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
    # perimeter skirt (turned-down rim of the moulded sheet)
    per = [(i, 0) for i in range(len(xs) - 1)] + [(len(xs) - 1, j) for j in range(len(ys) - 1)] + \
          [(i, len(ys) - 1) for i in range(len(xs) - 1, 0, -1)] + [(0, j) for j in range(len(ys) - 1, 0, -1)]
    low = []
    for k in per:
        x, y, _ = V[idx[k]]; low.append(len(V)); V.append((x, y, h - .95))
    n = len(per)
    for k in range(n):
        a, b = idx[per[k]], idx[per[(k + 1) % n]]
        F.append((b, a, low[k], low[(k + 1) % n]))
    # pocket cells: crisp mouth lip -> tapered wall -> rounded foot -> floor -> open drain hole
    xi = {x: i for i, x in enumerate(xs)}; yi = {y: j for j, y in enumerate(ys)}
    rh = min(bx, by) * .27
    for cx in cxs:
        for cy in cys:
            top = []
            for (x, y, _) in _ring8(cx, cy, ax, ay, zt):
                top.append(idx[xi[round(x, 4)], yi[round(y, 4)]])
            rings = [top]
            # round-shouldered mouth (web tops read as smooth rounded ridges), then ONE continuous smooth taper
            prof = [(ax - .12, ay - .12, zt - .04), (ax - .25, ay - .25, zt - .17), (ax - .34, ay - .34, zt - .4),
                    (ax - .4, ay - .4, zt - .7), (bx + .25, by + .23, zf + .6), (bx + .06, by + .05, zf + .1), (bx, by, zf)]
            for hx, hy, z in prof:
                r = []
                for p in _ring8(cx, cy, hx, hy, z):
                    r.append(len(V)); V.append(p)
                rings.append(r)
            hole = []
            for k in range(8):
                a = math.radians(225 + 45 * k)
                hole.append(len(V)); V.append((cx + rh * math.cos(a), cy + rh * math.sin(a), zf))
            rings.append(hole)
            for r0, r1 in zip(rings, rings[1:]):
                for k in range(8):
                    F.append((r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]))
    return _shell(o, "moulded_24_cell_insert", V, F, mat, t)


def _rrect(hx, hy, rc, z, seg=6):
    pts = []
    for qx, qy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        cx, cy = qx * (hx - rc), qy * (hy - rc)
        for s in range(seg + 1):
            a = math.radians(a0 + 90 * s / seg)
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a), z))
    return pts


def _drip_tray(o, w, d, mat):
    t = T_TRAY; rc = 2.2
    # (inset from outer edge, z) from floor edge, up the wall, over the rolled rim, out the flange, down the lip
    prof = [(1.9, t / 2), (1.58, .28), (1.44, .8), (1.3, 2.55), (1.18, 2.7), (1.1, 4.35),
            (1.0, 4.78), (.84, 4.97), (.4, 5.02), (.14, 4.98), (t / 2, 4.8), (t / 2, 4.15)]
    V = []; F = []; rings = []
    for s, z in prof:
        r = []
        for p in _rrect(w / 2 - s, d / 2 - s, max(rc - s, .25), z):
            r.append(len(V)); V.append(p)
        rings.append(r)
    m = len(rings[0])
    F.append(tuple(reversed(rings[0])))           # floor, outer side facing down
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(m):
            F.append((r0[k], r0[(k + 1) % m], r1[(k + 1) % m], r1[k]))
    return _shell(o, "drip_tray", V, F, mat, t)


def cell_grid(p):
    o = root("seedling_tray_cell_grid"); w, d, h = p["width"], p["depth"], p["height"]
    # a drip tray is moulded plastic: the default dark "hardware" finish renders as matte charcoal plastic
    trim = {"metal_dark": "vinyl_charcoal"}.get(p["trim"], p["trim"])
    _drip_tray(o, w, d, trim)
    _cell_insert(o, w, d, h, p["body"])
    return o


def install(register):
    install_form(register, "seedling_tray", "cell_grid", cell_grid, [54, 32, 11], "Propagation seedling tray with twenty-four recessed planting cells and partition grid", role="storage")
