"""INT-B-420 厚板花园台阶：三级天然花岗岩厚踏板（前缘出挑、防滑锯槽），坐在一体浇筑的阶梯形浅暖灰混凝土基座上。

Thick-slab garden steps, W (X) x D (Y) x H (Z), front = local -Y, standing on the ground; the
contract box is [-W/2, -D/2, 0] .. [W/2, D/2, H].  This revision replaces the shared recipe (three
separate concrete boxes with gaps between them, slabs with a chevron print) with the way such steps
are built:

* Base: ONE stepped cast-concrete mass (a closed prism of the stepped section, extruded across the
  width), so the supports read as a single stepped plinth with no slits between blocks.  Its sides
  and back stand 6 mm behind the slab ends (a crisp shadow line, never a coplanar face).
* Treads: three natural granite slabs of thickness_cm, each bedded on its seat of the base.  Every
  slab has a deliberate 2.5 cm front nosing over the riser below and runs back to the next riser
  (the slab back meets the riser face, the slab underside meets the seat: opposite-facing contact,
  no overlap); the top slab runs to the back of the box.  Rise = H / 3, going = D / 3.
* Anti-slip: two sawn grooves (7 mm wide, 4 mm deep) cut into each slab top behind the nosing,
  running the full width, in the stone itself (no inset strips).
* Real-scale eased arrises: 4 mm on the slab edges, 1 mm on the groove lips, 3 mm on the convex
  edges of the base; concave edges are not bevelled (bevel weights), so nothing grows into a
  neighbouring part.  Shading is flat; n-gon caps are triangulated by Blender's polyfill; the bevel is
  frozen in this module so UVs can be authored on the final faces.

Finishes (generated here from seeded numpy noise; nothing downloaded):
* Stone (primary_material_ref): a flamed granite - a non-directional mosaic of feldspar, quartz and
  dark mica crystals of 1-4 mm (two periodic Worley layers), faint tonal clouds and a crystal-scale
  micro-relief normal map.  gray_stone is a soft mid grey with a slight warm cast, warm_stone a
  buff granite.  One period is 20 cm over 512 px (about 26 px/cm), laid 2 x 2 in the exporter's
  1024 px tile so its half-tile cross-fade changes nothing.  UVs are authored per face in physical
  units (layer AUTHORED_UV) on the final, bevelled faces, the same scale on every face; every slab
  gets its own rotation and offset.  Roughness 0.78.
* Base: a warm light-grey fine cast concrete (soft mottle, sand grain, pinholes) with relief, one
  period 32 cm over 512 px.  Roughness 0.86.

All lengths are centimetres in the finished frame and are mapped back through the stored contract
calibration, so the default fit and the calibrated fit used for edited parameters both land exactly
on the contract box.  width/depth/height set the outline, rise and going; thickness_cm sets the slab
thickness; nosing, grooves, joints and bevels keep their real size.
"""
import hashlib
import json
import math
from pathlib import Path

STEPS = 3
NOSE = 2.5            # front overhang of each slab over the riser below
SIDE_SET = 0.6        # base sides stand behind the slab ends
REAR_SET = 0.6        # base back stands behind the top slab back
GROOVES = ((3.5, 0.7), (6.0, 0.7))   # (distance of the groove front from the slab front, width)
GROOVE_DEPTH = 0.4
TREAD_EASE = 0.40
GROOVE_WEIGHT = 0.25  # groove lips get 1 mm
BASE_EASE = 0.30
SEGMENTS = 3

AUTHORED_UV = 'authored_m'
TEX_PX = 1024
STONE_IMG_M = 0.40    # one 1024 px image (2 x 2 periods of 20 cm)
BASE_IMG_M = 0.64     # one 1024 px image (2 x 2 periods of 32 cm)
VERSION = 'int-b-420-c10'

STONE_ROUGH = .78
BASE_NAME = 'stepped_base_cast_concrete'
BASE_SRGB = 'bfb9ac'
BASE_ROUGH = .86
STONE_TINT = {'gray_stone': '7a7770', 'warm_stone': 'a08e71'}


# ------------------------------------------------------------------------------ calibration
def fit_of(n, dims):
    """Scale and shift (metres) the runtime applies when a parameter is edited."""
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = [float(s) for s in ref['fit_scale']]
        shift = [float(o) * float(d) / 100 for o, d in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


def _hash01(*key):
    h = hashlib.sha256(':'.join(str(k) for k in key).encode()).digest()
    return [b / 255.0 for b in h[:6]]


# ------------------------------------------------------------------------------ layout (cm)
def prism_x(profile, x0, x1):
    """Closed prism: a (y, z) section extruded along X. verts, faces."""
    n = len(profile)
    verts = [(x, y, z) for x in (x0, x1) for y, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def tread_profile(yf, yb, zb, zt):
    """Slab section (y, z), counter-clockwise seen from +X, with the two sawn grooves in the top."""
    pts = [(yf, zb), (yb, zb), (yb, zt)]
    for off, gw in sorted(GROOVES, reverse=True):
        g0, g1 = yf + off, yf + off + gw
        pts += [(g1, zt), (g1, zt - GROOVE_DEPTH), (g0, zt - GROOVE_DEPTH), (g0, zt)]
    pts.append((yf, zt))
    return pts


def layout(w, d, h, t):
    """Parts in finished cm: dicts(name, verts, faces, role, zone)."""
    rise = h / STEPS
    going = d / STEPS
    t = max(1.0, min(float(t), rise - 1.0))
    yr = [-d / 2 + NOSE + j * going for j in range(STEPS)]          # riser faces of the base
    parts = []
    for j in range(STEPS):
        zt = (j + 1) * rise
        zb = zt - t
        yf = yr[j] - NOSE
        yb = yr[j + 1] if j + 1 < STEPS else d / 2
        assert yb - yf > GROOVES[-1][0] + GROOVES[-1][1] + 2, 'slab too shallow'
        v, f = prism_x(tread_profile(yf, yb, zb, zt), -w / 2, w / 2)
        zone = [(yf + off, yf + off + gw, zt - GROOVE_DEPTH) for off, gw in GROOVES]
        parts.append(dict(name=f'granite_tread_slab.{j}', verts=v, faces=f, role='stone', zone=zone,
                          ease=TREAD_EASE))
    yB = d / 2 - REAR_SET
    sec = [(yr[0], 0.0), (yB, 0.0), (yB, h - t)]
    for j in range(STEPS - 1, 0, -1):
        seat = (j + 1) * rise - t
        below = j * rise - t
        sec += [(yr[j], seat), (yr[j], below)]
    sec.append((yr[0], rise - t))
    v, f = prism_x(sec, -(w / 2 - SIDE_SET), w / 2 - SIDE_SET)
    parts.append(dict(name='stepped_concrete_base', verts=v, faces=f, role='base', zone=[], ease=BASE_EASE))
    return parts


def edge_weights(verts, faces, zone):
    """Bevel weight per undirected edge: 1 convex, GROOVE_WEIGHT on groove lips, 0 concave."""
    def normal(f):
        p = [verts[i] for i in f]
        nx = ny = nz = 0.0
        for a, b in zip(p, p[1:] + p[:1]):
            nx += (a[1] - b[1]) * (a[2] + b[2])
            ny += (a[2] - b[2]) * (a[0] + b[0])
            nz += (a[0] - b[0]) * (a[1] + b[1])
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return (nx / L, ny / L, nz / L)

    def centre(f):
        return tuple(sum(verts[i][k] for i in f) / len(f) for k in range(3))
    # orient faces outward using the solid's centroid is unsafe for stepped sections; use winding:
    # prism_x builds caps and sides with a consistent winding, which recalc may flip globally only.
    info = [(normal(f), centre(f)) for f in faces]
    vol = 0.0
    for f in faces:
        p0 = verts[f[0]]
        for a, b in zip(f[1:-1], f[2:]):
            p1, p2 = verts[a], verts[b]
            vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
                    + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0]))
    sign = 1.0 if vol > 0 else -1.0
    adj = {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            adj.setdefault(frozenset((a, b)), []).append(fi)
    out = {}
    for key, fs in adj.items():
        assert len(fs) == 2, 'open edge'
        (n1, c1), (_, c2) = info[fs[0]], info[fs[1]]
        dot = sign * sum(n1[k] * (c2[k] - c1[k]) for k in range(3))
        if dot >= -1e-9:
            out[key] = 0.0
            continue
        a, b = (verts[i] for i in key)
        lip = any(all(g0 - 1e-6 <= p[1] <= g1 + 1e-6 and p[2] >= zl - 1e-6 for p in (a, b)) for g0, g1, zl in zone)
        out[key] = GROOVE_WEIGHT if lip else 1.0
    return out


def face_uv(verts, f, nrm, rot, off, img_cm):
    """Per-face box projection in cm, rotated/offset per part, in units of one texture image."""
    ax = max(range(3), key=lambda k: abs(nrm[k]))
    ua, va = ((1, 2), (0, 2), (0, 1))[ax]
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for i in f:
        u, v = verts[i][ua], verts[i][va]
        out.append(((c * u - s * v) / img_cm + off[0], (s * u + c * v) / img_cm + off[1]))
    return out


# ------------------------------------------------------------------------------ textures (numpy)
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


def _noise(rng, c, n):
    """Periodic smooth isotropic noise, unit std, correlation length c px."""
    import numpy as np
    k = np.fft.fftfreq(n)
    filt = np.exp(-.5 * ((2 * math.pi * k[None, :] * c) ** 2 + (2 * math.pi * k[:, None] * c) ** 2))
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filt).real
    return (f - f.mean()) / (f.std() + 1e-12)


def _blur(a, sigma):
    import numpy as np
    n = a.shape[0]
    k = np.fft.fftfreq(n)
    g = np.exp(-2 * (math.pi * sigma) ** 2 * (k[None, :] ** 2 + k[:, None] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * g).real


def _worley(rng, n, cell, warp=0.0):
    """Periodic jittered-grid Voronoi: (cell id, F1, F2) per pixel; warp (px) roughens the cell walls."""
    import numpy as np
    m = n // cell
    jit = rng.uniform(.08, .92, (m, m, 2))
    y, x = np.mgrid[:n, :n].astype(np.float64) + .5
    if warp:
        y = y + warp * _noise(rng, 1.6, n)
        x = x + warp * _noise(rng, 1.6, n)
    ci, cj = (y // cell).astype(int), (x // cell).astype(int)
    best = np.full((n, n), np.inf)
    second = np.full((n, n), np.inf)
    ident = np.zeros((n, n), int)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ii, jj = ci + di, cj + dj
            wi, wj = ii % m, jj % m
            py = (ii + jit[wi, wj, 0]) * cell
            px = (jj + jit[wi, wj, 1]) * cell
            dist = np.hypot(y - py, x - px)
            closer = dist < best
            second = np.where(closer, best, np.minimum(second, dist))
            ident = np.where(closer, wi * m + wj, ident)
            best = np.where(closer, dist, best)
    return ident, best, second


GRANITE = {
    # class: (probability, linear multiplier, spread, rgb hue, relief)
    'gray_stone': [(.50, 1.46, .08, (1.012, 1.0, .975), .55), (.16, 1.00, .07, (1.0, 1.0, .99), .45),
                   (.24, .58, .07, (.985, 1.0, 1.02), .85), (.10, .13, .05, (1.0, 1.0, 1.03), .15)],
    'warm_stone': [(.50, 1.30, .07, (1.03, 1.0, .93), .55), (.15, 1.08, .06, (1.07, .98, .90), .50),
                   (.27, .68, .06, (.99, 1.0, 1.01), .85), (.08, .26, .06, (1.02, 1.0, .97), .15)],
}


def granite_maps(key, seed, n=TEX_PX // 2):
    """Flamed granite: linear rgb multiplier (n, n, 3) with mean 1, and slopes (sx, sy)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    classes = GRANITE.get(key, GRANITE['gray_stone'])
    prob = np.array([c[0] for c in classes])
    prob = prob / prob.sum()

    def layer(cell):
        ident, f1, f2 = _worley(rng, n, cell, .22 * cell)
        count = (n // cell) ** 2
        cls = rng.choice(len(classes), size=count, p=prob)
        mult = np.array([classes[c][1] for c in cls]) * (1 + rng.standard_normal(count) * np.array([classes[c][2] for c in cls]))
        hue = np.array([classes[c][3] for c in cls])
        rel = np.array([classes[c][4] for c in cls]) + .25 * rng.standard_normal(count)
        return mult[ident], hue[ident], rel[ident], f2 - f1, ident
    m1, h1, r1, e1, _ = layer(4)       # fine crystals ~1.9 mm
    m2, h2, r2, e2, ident8 = layer(8)  # larger crystals ~3.8 mm, on 42 % of the coarse cells
    big = rng.random((n // 8) ** 2) < .42
    mask = big[ident8]
    mult = np.where(mask, m2, m1)
    hue = np.where(mask[:, :, None], h2, h1)
    rel = np.where(mask, r2, r1)
    edge = np.where(mask, e2, e1)
    boundary = np.exp(-(edge / .9) ** 2)            # thin darker seams between crystals
    fine = _noise(rng, .8, n)
    inner = _noise(rng, 2.2, n)
    cloud = _noise(rng, 45, n)
    drift = _noise(rng, 14, n)
    shade = mult * (1 - .10 * boundary) * (1 + .045 * fine + .06 * inner) * (1 + .025 * cloud + .018 * drift)
    shade = _blur(shade, .45)
    shade = shade / shade.mean()
    rgb = shade[:, :, None] * _blur_stack(hue, .45)
    rgb = rgb / rgb.reshape(-1, 3).mean(0)[None, None, :]
    height = _blur(rel - .35 * boundary + .25 * fine, .7)
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .5
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .5
    k = math.sqrt(float((gx ** 2 + gy ** 2).mean())) or 1.0
    return np.clip(rgb, .05, 2.0), .09 * gx / k, .09 * gy / k


def _blur_stack(a, sigma):
    import numpy as np
    return np.stack([_blur(a[:, :, c], sigma) for c in range(a.shape[2])], axis=2)


def concrete_maps(seed, n=TEX_PX // 2, period_cm=BASE_IMG_M * 50):
    """Fine cast concrete: linear rgb multiplier (mean 1) and slopes (sx, sy)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    kx, ky = np.meshgrid(f, f)
    kk = np.hypot(kx, ky) * n

    def field(k0, k1=None):
        spec = np.fft.fft2(rng.standard_normal((n, n)))
        filt = np.exp(-(kk / k0) ** 2)
        if k1:
            filt = filt * (1 - np.exp(-(kk / k1) ** 2))
        out = np.real(np.fft.ifft2(spec * filt))
        out -= out.mean()
        return out / (out.std() + 1e-9)

    def spots(per_cm2, sigma_px, signed):
        count = max(1, int(per_cm2 * period_cm * period_cm))
        img = np.zeros((n, n))
        idx = rng.integers(0, n, (count, 2))
        amp = rng.uniform(.45, 1.0, count)
        if signed:
            amp = amp * np.where(rng.uniform(0, 1, count) < .62, -1.0, 1.0)
        np.add.at(img, (idx[:, 0], idx[:, 1]), amp)
        g = np.exp(-2 * (math.pi * sigma_px) ** 2 * (kx ** 2 + ky ** 2))
        return np.real(np.fft.ifft2(np.fft.fft2(img) * g)) * (2 * math.pi * sigma_px ** 2)

    px_cm = n / period_cm
    mottle = field(period_cm / 9.0)
    mid = field(period_cm / 1.1, period_cm / 3.0)
    grain = field(n / 2.5)
    sand = spots(5.0, .045 * px_cm, True) + .6 * spots(2.0, .09 * px_cm, True)
    pits = np.clip(spots(.21, .05 * px_cm, False) + spots(.09, .10 * px_cm, False), 0, 1)
    hue = field(period_cm / 4.0)
    shade = 1 + .018 * mottle + .014 * mid + .022 * grain + .050 * sand - .20 * pits
    shade = np.clip(shade / shade.mean(), .55, 1.3)
    rgb = shade[:, :, None] * (1 + .012 * hue[:, :, None] * np.array([1.0, 0.0, -1.0])[None, None, :])
    height = .10 * mid + .14 * grain + .18 * sand - .55 * pits
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .5
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .5
    k = math.sqrt(float((gx ** 2 + gy ** 2).mean())) or 1.0
    return rgb, .10 * gx / k, .10 * gy / k


def texture_arrays(srgb, maps):
    """1024 px base colour (sRGB values) and normal (encoded) arrays, 2 x 2 periods."""
    import numpy as np
    rgb, sx, sy = maps
    tint = np.array(_lin(srgb))
    col = _to_srgb(tint[None, None, :] * rgb)
    nrm = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return np.tile(col, (2, 2, 1)), np.tile(nrm * .5 + .5, (2, 2, 1))


def material(name, srgb, rough, maps):
    import bpy
    import numpy as np
    old = bpy.data.materials.get(name)
    if old is not None:
        if old.get('int_b_420') == VERSION + srgb:
            return old
        old.name = name + '.superseded'
    mat = bpy.data.materials.new(name)
    mat['int_b_420'] = VERSION + srgb
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    col, nrm = texture_arrays(srgb, maps)
    s = col.shape[0]
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = col
    img = bpy.data.images.new('Texture_' + name + '_420', width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = nrm
    nimg = bpy.data.images.new('Relief_' + name + '_420', width=s, height=s, alpha=False, is_data=True)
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
    p.inputs['Roughness'].default_value = rough
    for key, value in (('Coat Weight', 0.0), ('Sheen Weight', 0.0), ('Transmission Weight', 0.0),
                       ('Emission Strength', 0.0), ('Specular IOR Level', .4)):
        if key in p.inputs:
            p.inputs[key].default_value = value
    mat.diffuse_color = (*_lin(srgb), 1)
    mat.roughness = rough
    return mat


def export_tile(mat):
    """Tile (m) the glTF step divides AUTHORED_UV by for this material."""
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return .25


# ------------------------------------------------------------------------------ build
def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('thickness_cm', 8.0))
    key = str(b.params.get('primary_material_ref', 'gray_stone'))
    srgb = STONE_TINT.get(key)
    if srgb is None:
        from .geometry import PALETTE
        srgb = PALETTE.get(key, '95938a')
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    seed = 4200 + (0 if key == 'gray_stone' else 17)
    mats = {'stone': material(key, srgb, STONE_ROUGH, granite_maps(key, seed)),
            'base': material(BASE_NAME, BASE_SRGB, BASE_ROUGH, concrete_maps(4231))}
    img_cm = {'stone': STONE_IMG_M * 100, 'base': BASE_IMG_M * 100}
    for part in layout(w, d, h, t):
        verts, faces, role = part['verts'], part['faces'], part['role']
        mat = mats[role]
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mat.name, recalc=True)
        me = ob.data
        weights = edge_weights(verts, faces, part['zone'])
        attr = me.attributes.get('bevel_weight_edge') or me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
        attr.data.foreach_set('value', [weights[frozenset(e.vertices)] for e in me.edges])
        me.update()
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = part['ease'] / 100 / max(scale)
        mod.segments = SEGMENTS
        mod.profile = .5
        mod.limit_method = 'WEIGHT'
        if hasattr(mod, 'edge_weight'):
            mod.edge_weight = 'bevel_weight_edge'
        mod.use_clamp_overlap = True
        mod.harden_normals = False
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        for attr_name, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
            if hasattr(tri, attr_name):
                setattr(tri, attr_name, value)
        # Freeze the bevel here so the UVs are authored on the final faces: every face, bevel
        # facets included, gets its own projection at the true physical scale (no UV stretched
        # across a 1-4 mm arris between two different projections).
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph,
                                               preserve_all_data_layers=True)
        ob.modifiers.clear()
        old = ob.data
        ob.data = mesh
        bpy.data.meshes.remove(old)
        bw = mesh.attributes.get('bevel_weight_edge')
        if bw is not None:
            mesh.attributes.remove(bw)
        r = _hash01('420', part['name'])
        rot, off = r[0] * 2 * math.pi, (r[1], r[2])
        k = export_tile(mat)           # the exporter divides by its tile: final UV = image units
        cms = [to_cm(v.co) for v in mesh.vertices]
        layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
        for poly in mesh.polygons:
            vids = [mesh.loops[li].vertex_index for li in poly.loop_indices]
            uvs = face_uv(cms, vids, tuple(poly.normal), rot, off, img_cm[role])
            for li, (u, v) in zip(poly.loop_indices, uvs):
                layer.data[li].uv = (u * k, v * k)
        mesh.update()
