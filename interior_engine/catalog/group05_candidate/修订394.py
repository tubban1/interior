"""透屏隐私墙：带边框的竖条屏板，安装在两根钢靴木柱的前面。

A freestanding slatted privacy screen. The screen is one framed panel that runs the full
width: two end stiles, a bottom rail, a top rail and a top cap board (the border frame,
边框, of the construction notes), with vertical oiled-ash slats housed in the top and bottom
rails and fixed to one mid-height batten at the back. The panel is bolted to the front faces
of two oak posts at the post spacing (端柱中心距). The posts stand on welded steel post shoes:
a base plate the full depth of the screen with four floor anchors and two side cheeks
bolted through the post, the post end held 1 cm above the plate. Everything the old recipe
had is kept: light ash slats, warmer oak posts and rails, grey steel shoes, three horizontal
members, about a quarter of the area open.

All sizes are centimetres in the finished (fitted) frame and are mapped back through the
contract calibration, so the default fit and the calibrated fit used for edited parameters
both land exactly on the contract box: the cap board sets the width and height, the shoe
plates the depth. Profiles are real-scale and do not stretch with the envelope.
panel_thickness_cm is the slat thickness; post_spacing_cm is the post centre distance. When a
spacing would put a post outside the panel's end stiles (wide spacing on a narrow screen), the
posts stop just inside the stiles.

Every part is a closed mesh with its own small rounded arrises (2-3 mm wood, 1-2 mm steel)
authored here, so they stay real-scale under the anisotropic calibration. Joints never share
a face: members let into each other by 0.3-0.6 mm, and members that meet are 2 mm shallower
on each face than the member they meet.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------- real-scale profiles (cm)
CAP_T = 2.4          # top cap board thickness
CAP_OV = 0.6         # cap overhang past the frame on every side
FD = 4.6             # frame (stiles) depth, front to back
SW = 4.5             # stile width
RHB = 7.0            # bottom rail height
RHT = 6.0            # top rail height
BH = 6.0             # mid batten height
ZB = 9.5             # stile bottom above the floor (post legs and shoes show below)
PX = 8.0             # post width (x)
PY_MAX = 9.0         # post depth (y) upper limit; it follows the depth below that
SLAT_W = 8.0         # slat width
GAP = 2.4            # target gap between slats
SLAT_SET = 0.4       # slat front face behind the stile front face
HOUSE = 1.0          # slat ends housed in the rails
EMB = 0.05           # let-in of butt joints
INSET = 0.2          # members are this much shallower on each face than the member they meet
PLATE_T = 0.8        # shoe base plate
PLATE_W = 14.0       # shoe base plate width (x)
STANDOFF = 1.0       # post end above the base plate
CHEEK_T = 0.6
CHEEK_TOP = 15.0
POST_TOP_DROP = 1.5  # post top below the cap underside

SLAT = 'oiled_ash'                 # contract material slot 屏条
FRAME = 'screen_frame_oak'
STEEL = 'graphite_powder_coat'
BOLT = 'galvanised_bolt'

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-394.json'


# ---------------------------------------------------------------- mesh primitives (cm)
def rounded_box(lo, hi, r):
    """Closed box with every edge rounded to radius r in two facets (all quads).

    Returns vertices, faces and the set of sharp edges (the borders of each flat face), so the
    flat faces shade flat and the rounded arrises shade smooth.
    """
    half = [(hi[k] - lo[k]) / 2 for k in range(3)]
    cen = [(hi[k] + lo[k]) / 2 for k in range(3)]
    assert min(half) > 0, (lo, hi)
    r = min(r, .45 * min(half))
    grid = [[-hk, -(hk - r), hk - r, hk] for hk in half]
    index = {}
    verts = []

    def vid(ijk):
        if ijk in index:
            return index[ijk]
        p = [grid[k][ijk[k]] for k in range(3)]
        c = [max(-(half[k] - r), min(half[k] - r, p[k])) for k in range(3)]
        dv = [p[k] - c[k] for k in range(3)]
        ln = math.sqrt(sum(x * x for x in dv))
        q = [cen[k] + c[k] + r * dv[k] / ln for k in range(3)]
        index[ijk] = len(verts)
        verts.append(tuple(q))
        return index[ijk]

    faces = []
    sharp = set()
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for side, ia in ((1, 3), (-1, 0)):
            for i in range(3):
                for j in range(3):
                    quad = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        ijk = [0, 0, 0]
                        ijk[a] = ia; ijk[b] = i + di; ijk[c] = j + dj
                        quad.append(vid(tuple(ijk)))
                    if side < 0:
                        quad.reverse()
                    faces.append(tuple(quad))
                    if i == 1 and j == 1:
                        for k in range(4):
                            sharp.add(frozenset((quad[k], quad[(k + 1) % 4])))
    return verts, faces, sharp


def lathe(axis, base, direction, profile, seg):
    """Closed solid of revolution about a coordinate axis.

    profile: (radius, distance along the axis from base, in `direction` = +1/-1); the first and
    last entries have radius 0 (poles). Pole caps are triangle fans; edges sharper than 35
    degrees are returned as sharp.
    """
    others = [k for k in range(3) if k != axis]
    verts, rings = [], []
    for rad, t in profile:
        if rad <= 1e-9:
            p = list(base); p[axis] += direction * t
            rings.append([len(verts)]); verts.append(tuple(p)); continue
        ring = []
        for j in range(seg):
            ang = 2 * math.pi * (j + .5) / seg
            p = list(base); p[axis] += direction * t
            p[others[0]] += rad * math.cos(ang); p[others[1]] += rad * math.sin(ang)
            ring.append(len(verts)); verts.append(tuple(p))
        rings.append(ring)
    faces = []
    for ra, rb in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = [ra[j % len(ra)], ra[k % len(ra)], rb[k % len(rb)], rb[j % len(rb)]]
            f = list(dict.fromkeys(f))
            faces.append(tuple(f))
    # The faces are consistently wound; turn them all outward if the solid came out inside-out.
    if _volume(verts, faces) < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces, _angle_sharp(verts, faces, 35)


def _volume(verts, faces):
    s = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            b, c = verts[f[i]], verts[f[i + 1]]
            s += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return s


def _normal(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        x0, y0, z0 = pts[i]; x1, y1, z1 = pts[(i + 1) % len(pts)]
        nx += (y0 - y1) * (z0 + z1); ny += (z0 - z1) * (x0 + x1); nz += (x0 - x1) * (y0 + y1)
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
    return (nx / ln, ny / ln, nz / ln)


def _angle_sharp(verts, faces, deg):
    normals = [_normal([verts[i] for i in f]) for f in faces]
    edge = {}
    for fi, f in enumerate(faces):
        for k in range(len(f)):
            edge.setdefault(frozenset((f[k], f[(k + 1) % len(f)])), []).append(fi)
    lim = math.cos(math.radians(deg))
    return {e for e, fs in edge.items()
            if len(fs) == 2 and sum(a * b for a, b in zip(normals[fs[0]], normals[fs[1]])) < lim}


def hex_nut(axis, base, direction, across_flats, height, chamfer=.08):
    """Hexagon nut / bolt head as a closed prism with lightly chamfered top, triangle-fan caps."""
    r = across_flats / 2 / math.cos(math.pi / 6)
    prof = [(0, 0), (r, 0), (r, height - chamfer), (r - chamfer * 1.6, height), (0, height)]
    return lathe(axis, base, direction, prof, 6)


# ---------------------------------------------------------------- layout
def layout(w, d, h, t, spacing):
    """Every part as (name, vertices cm, faces, material, sharp edges), plus a summary."""
    parts = []

    def add(name, mesh, mat):
        parts.append((name, mesh[0], mesh[1], mat, mesh[2]))

    hw = w / 2
    py = min(PY_MAX, d - 2 * FD - 2 * CAP_OV + .5 - .4)     # cap front stays 2 mm inside the box
    assert py > 4.0, py
    # y: posts centred on y = 0 (and on their shoe plates); the panel stands in front of them.
    yp0, yp1 = -py / 2, py / 2
    yr1 = yp0 + EMB                  # rail / batten back faces, let into the post fronts
    yf1 = yr1 + INSET                # stile back face (stiles never reach the posts)
    yf0 = yf1 - FD                   # stile front face
    yr0 = yf0 + INSET                # rail front face
    ys0 = yf0 + SLAT_SET             # slat front face
    ys1 = ys0 + t                    # slat back face
    assert yr1 - ys1 > 1.2, (yr1, ys1)
    yc0, yc1 = yf0 - CAP_OV, yf1 + CAP_OV
    assert yc0 >= -d / 2 + .1, (yc0, d)

    # x: cap to the full width, stiles under its ends, posts at the spacing.
    xs1 = hw - CAP_OV                # stile outer face
    xs0 = xs1 - SW                   # stile inner face
    xp = min(spacing / 2, xs0 - PX / 2 - .5)

    # z
    zc0 = h - CAP_T                  # cap underside
    zbr0, zbr1 = ZB + INSET, ZB + INSET + RHB          # bottom rail
    ztr0, ztr1 = zc0 - RHT + .03, zc0 + .03             # top rail, let 0.3 mm into the cap
    zm = (zbr1 + ztr0) / 2
    zbt0, zbt1 = zm - BH / 2, zm + BH / 2               # mid batten
    zpost0, zpost1 = PLATE_T + STANDOFF, zc0 - POST_TOP_DROP

    # ---------------- framed panel
    add('screen.top.cap', rounded_box((-hw, yc0, zc0), (hw, yc1, h), .35), FRAME)
    for s in (-1, 1):
        x0, x1 = sorted((s * xs0, s * xs1))
        add('screen.end.stile', rounded_box((x0, yf0, ZB), (x1, yf1, zc0 + .06), .3), FRAME)
    add('screen.bottom.rail', rounded_box((-xs0 - EMB, yr0, zbr0), (xs0 + EMB, yr1, zbr1), .3), FRAME)
    add('screen.top.rail', rounded_box((-xs0 - EMB, yr0, ztr0), (xs0 + EMB, yr1, ztr1), .3), FRAME)
    add('screen.mid.batten', rounded_box((-xs0 - EMB, ys1 - EMB, zbt0), (xs0 + EMB, yr1, zbt1), .25), FRAME)
    inner = 2 * xs0
    n = max(8, round((inner - GAP) / (SLAT_W + GAP)))
    gap = (inner - n * SLAT_W) / (n + 1)
    zs0, zs1 = zbr1 - HOUSE, ztr0 + HOUSE
    for i in range(n):
        x0 = -xs0 + gap + i * (SLAT_W + gap)
        add('screen.slat', rounded_box((x0, ys0, zs0), (x0 + SLAT_W, ys1, zs1), .25), SLAT)

    # ---------------- posts and steel shoes
    for s in (-1, 1):
        cx = s * xp
        add('post', rounded_box((cx - PX / 2, yp0, zpost0), (cx + PX / 2, yp1, zpost1), .4), FRAME)
        add('post.shoe.plate', rounded_box((cx - PLATE_W / 2, -d / 2, 0), (cx + PLATE_W / 2, d / 2, PLATE_T), .2), STEEL)
        cy0, cy1 = yp0 + .5, yp1 - .5
        for e in (-1, 1):
            xa, xb = sorted((cx + e * (PX / 2 - EMB), cx + e * (PX / 2 + CHEEK_T)))
            add('post.shoe.cheek', rounded_box((xa, cy0, PLATE_T - EMB), (xb, cy1, CHEEK_TOP), .12), STEEL)
            # Through bolts: domed head on one cheek, hex nut on the other.
            for zb in (PLATE_T + STANDOFF + 3.5, CHEEK_TOP - 3.5):
                face = cx + e * (PX / 2 + CHEEK_T - .03)
                if e < 0:
                    add('post.shoe.bolt.head', lathe(0, (face, 0, zb), -1, [(0, 0), (1.05, 0), (1.0, .2), (.75, .42), (0, .5)], 16), BOLT)
                else:
                    add('post.shoe.bolt.nut', hex_nut(0, (face, 0, zb), 1, 1.7, .9), BOLT)
        # Floor anchors through the plate corners.
        for ax in (cx - PLATE_W / 2 + 2.0, cx + PLATE_W / 2 - 2.0):
            for ay in (-d / 2 + 2.0, d / 2 - 2.0):
                add('post.shoe.anchor.washer', lathe(2, (ax, ay, PLATE_T - .02), 1, [(0, 0), (1.1, 0), (1.1, .16), (0, .16)], 16), BOLT)
                add('post.shoe.anchor.head', hex_nut(2, (ax, ay, PLATE_T + .12), 1, 1.3, .55, .06), BOLT)
        # Carriage bolts from the back of each post into the rails and the batten.
        for zb in ((zbr0 + zbr1) / 2, zm, (ztr0 + ztr1) / 2):
            add('post.fixing.bolt', lathe(1, (cx, yp1 - .03, zb), 1, [(0, 0), (1.15, 0), (1.12, .12), (.85, .38), (.4, .5), (0, .52)], 16), BOLT)
    summary = dict(slats=n, slat_gap=gap, post_x=xp, post_depth=py, panel_front=yc0,
                   open_ratio=(n + 1) * gap / inner)
    return parts, summary


def fit_of(dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


# ---------------------------------------------------------------- materials
def grain_texture(name, base_hex, seed, rings, late, streak, pore):
    """Tileable straight-grain timber image, generated here (nothing is downloaded).

    Grain lines run along U (the export lays U along each board's length). One 512 px block is
    laid 2 x 2: the export's seamless pass cross-fades each tile with itself rolled by half a
    tile, which leaves a half-tile-periodic image unchanged (no doubled, blurred lines). With the
    export's 25 cm tile that is about 41 px per cm, so the grain stays crisp at 45 cm.
    """
    import bpy
    import numpy as np
    s = 512
    tau = 2 * math.pi
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:s, :s].astype(np.float32) / s
    # Growth rings across the board (v), uneven widths, wandering slowly along it (u).
    ring = rings * v + .30 * np.sin(tau * v + rng.uniform(0, tau)) + .14 * np.sin(tau * 3 * v + rng.uniform(0, tau)) \
        + .022 * np.sin(tau * (u + .2 * np.sin(tau * v))) + .012 * np.sin(tau * (2 * u + 3 * v))
    frac = ring - np.floor(ring)
    latewood = np.exp(-((frac - .82) / .035) ** 2) + .45 * np.exp(-((frac - .70) / .10) ** 2)
    early = np.exp(-frac / .12)
    # Fine straight streaks: one value per row, lightly smoothed, so they stay one or two px thin.
    rows = rng.standard_normal(s).astype(np.float32)
    rows = (np.roll(rows, 1) + 2 * rows + np.roll(rows, -1)) / 4
    lines = rows[:, None] * np.ones((1, s), np.float32)
    # Open pores: short dark dashes along the grain, denser in the earlywood.
    dash = np.zeros((s, s), np.float32)
    count = 9000
    ry = rng.integers(0, s, count); rx = rng.integers(0, s, count); ln = rng.integers(5, 22, count)
    keep = rng.random(count) < (.25 + .75 * early[ry, rx])
    for y0, x0, l in zip(ry[keep], rx[keep], ln[keep]):
        idx = (x0 + np.arange(l)) % s
        dash[y0, idx] = np.maximum(dash[y0, idx], .6 + .4 * np.sin(np.linspace(0, math.pi, l)))
    # Broad, soft colour drift across the board.
    drift = .025 * np.sin(tau * (2 * v + .1 * np.sin(tau * u))) + .015 * np.sin(tau * (5 * v) + 1.3)
    shade = 1.03 - late * latewood - .03 * early + streak * lines - pore * dash + drift
    base = np.array([int(base_hex[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    warm = np.clip(1 - shade, 0, None)[:, :, None] * np.array([-.06, .02, .22], np.float32)
    rgb = np.clip(base[None, None, :] * shade[:, :, None] - warm * base[None, None, :], 0, 1)
    tex = np.ones((2 * s, 2 * s, 4), np.float32)
    tex[:, :, :3] = np.tile(rgb, (2, 2, 1))
    img = bpy.data.images.new(name, width=2 * s, height=2 * s, alpha=False)
    img.pixels.foreach_set(tex.ravel()); img.pack()
    return img


def timber(b, key, base_hex, seed, rings, late, streak, pore, rough):
    mat = b.material(key)
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    node = next((nd for nd in tree.nodes if nd.type == 'TEX_IMAGE'), None)
    if node is None:
        node = tree.nodes.new('ShaderNodeTexImage')
        tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    node.image = grain_texture('Texture_' + key + '_grain394', base_hex, seed, rings, late, streak, pore)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = 0.0
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .22
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0004
    tree.links.new(node.outputs['Color'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
           for c in (int(base_hex[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    mat.diffuse_color = (*lin, 1)


def tune_materials(b):
    # Pale oiled ash slats; a warmer natural-oak frame and posts.
    timber(b, SLAT, 'dcc6a0', 394, 9, .20, .035, .10, .56)
    timber(b, FRAME, 'b99470', 3941, 11, .26, .04, .12, .52)
    steel = b.material(STEEL)
    p = next(nd for nd in steel.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = .5
    bolt = b.material(BOLT)
    p = next(nd for nd in bolt.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value = .38


def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    p = b.params
    parts, _ = layout(w, d, h, float(p['panel_thickness_cm']), float(p['post_spacing_cm']))
    scale, shift = fit_of(b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    tune_materials(b)
    for name, verts, faces, mat, sharp in parts:
        ob = b.create(name, [to_m(v) for v in verts], faces, mat, True, recalc=False)
        me = ob.data
        attr = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
        attr.data.foreach_set('value', [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
        me.update()
