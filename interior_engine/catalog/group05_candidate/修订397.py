"""砌块挡土墙：浅暖白预制混凝土砌块逐皮错缝（两端半砖收头、端面平齐）、凹缝砂浆、双坡滴水压顶。

A dry-looking garden retaining wall of precast concrete walling blocks, 260 x 47 x 94 cm by
default (front = local -Y, the contract box is centred on x and y and stands on z = 0).

Bond: courses in running (stretcher) bond with real 1 cm mortar joints. Every course has the
same number of joints along the wall: the even courses are n whole blocks, the odd courses a half
block at each end and n - 1 whole blocks between, so every course stops exactly at the wall end
planes x = +/-W/2 and both ends are square and flush with the coping end (no stepped teeth, no
slivers). All courses share one face plane front and back (no step in depth). The number of courses
is the shared recipe's (round((H - 6) / 16), at least 3, the contract's 16 cm course detail); the
course pitch takes up the rest of the height under the coping. Block count follows the length
(blocks about 44 cm long).

Mortar: recessed (raked) joints. Bed joints run the full length between courses and under the
coping, head joints fill every perpend; both stand 5 mm behind the block faces and the wall ends,
and are let 0.3 mm into the blocks they bed (an explained contact, so no coplanar faces and no
see-through slits). The coping slabs are bedded the same way and their joints are filled with
mortar recessed 3 mm, following the weathered top.

Coping: precast cast-stone slabs (about 43 cm long), twice weathered (1.2 cm fall from a centre
ridge to each face), 3 cm overhang on both faces with a drip groove underneath each overhang, flush
with the wall ends. The ridge is the top of the contract box, the coping faces its front and back.

Finishes (all generated here from seeded numpy noise, nothing downloaded): blocks are a warm
off-white fine cast concrete (two close tones mixed over the units, as delivered blocks vary), the
coping a darker warm greige cast stone (so it reads apart from the wall), the mortar a sandy grey. Each texture is isotropic
(soft mottle, fine sand grain, small aggregate flecks and pinholes) with a matching relief through a
Bump node, which the glTF export bakes into a normal map. The textures repeat every half tile, so
the exporter's half-tile cross-fade leaves them unchanged; coordinates are authored per face in
metres (layer AUTHORED_UV) at a 44 cm tile (about 23 texels per cm), each unit with its own offset
and orientation, so neighbouring blocks never show the same patch the same way round.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so both the default fit and the calibrated fit used for edited parameters land
exactly on the contract box. Joints, bevels, overhang and coping section are real-scale; only the
lengths, course heights and block depth follow width/depth/height.
"""
import hashlib
import json
import math
from pathlib import Path

JOINT = 1.0            # mortar joint
LET_IN = 0.03          # mortar let into the units it beds
RECESS = 0.5           # raked joint: mortar face behind the block faces and the wall ends
HEAD_BACK = 0.05       # head joints stand a further 0.5 mm back (never coplanar with the beds)
BOTTOM_GAP = 0.25      # perpends of the bottom course stop just above the ground plane
OVERHANG = 3.0         # coping overhang on each face
COPING_T = 8.0         # coping thickness at the ridge
COPING_FALL = 1.2      # weathering fall from ridge to each face
DRIP_IN = 1.0          # drip groove: distance from the coping face
DRIP_W = 1.0
DRIP_D = 0.8
COPING_RECESS = 0.3    # coping joint mortar behind the coping surfaces
BLOCK_CM = 44.0        # target block length
COPING_CM = 43.0       # target coping slab length
COURSE_CM = 16.0       # contract layout detail (单皮砌块高), as the shared recipe
BLOCK_EASE = 0.40      # rounded arris of the blocks
COPING_EASE = 0.35
SEGMENTS = 2

AUTHORED_UV = 'authored_m'
TILE_EFF_M = 0.44      # physical size of one 1024 px texture image (pattern period = half of it)
TEX_PX = 1024
VERSION = 'int-b-397-c07-r3'

BLOCK = 'light_cast_concrete'           # contract slot 挡土砌块 (proposed default)
BLOCK_TONE = 'light_cast_concrete_tone'  # the same block, a slightly warmer / darker delivery
COPING = 'gray_cast_concrete'           # contract alternative, used for the coping
MORTAR = 'mortar'

FINISH = {
    # key: (sRGB, roughness, seed, recipe)
    BLOCK: ('d3cec1', .86, 3971, 'block'),
    BLOCK_TONE: ('cbc4b4', .86, 3972, 'block'),
    COPING: ('9c9282', .78, 3973, 'coping'),   # warm greige cast stone, clearly darker than the blocks
    MORTAR: ('aaa496', .93, 3974, 'mortar'),
}
TONE_SHARE = .38

RECIPES = {
    #           mottle  mid    grain  sand/cm2 sand  pits/cm2 pit   pit    hue    bump
    #           amp     amp    amp    count    amp   count    shade  depth  amp    strength
    'block':  dict(mottle=.040, mid=.020, grain=.022, sand=5.0, sand_amp=.055, pits=.30, pit_shade=.20, pit_depth=.55, hue=.014, bump=.32),
    'coping': dict(mottle=.042, mid=.020, grain=.024, sand=6.0, sand_amp=.070, pits=.22, pit_shade=.22, pit_depth=.50, hue=.014, bump=.30),
    'mortar': dict(mottle=.030, mid=.020, grain=.060, sand=14.0, sand_amp=.090, pits=.50, pit_shade=.22, pit_depth=.60, hue=.016, bump=.0),
}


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


# ------------------------------------------------------------------------------ layout
def courses(h):
    count = max(3, int(round((h - 6.0) / COURSE_CM)))
    wall_top = h - COPING_T
    pitch = wall_top / count
    return count, wall_top, pitch, pitch - JOINT


def block_runs(w):
    n = max(4, int(round((w + JOINT) / (BLOCK_CM + JOINT))))
    full = (w - (n - 1) * JOINT) / n
    half = (full - JOINT) / 2.0
    return n, full, half


def course_spans(w, k):
    """(x0, x1) of every unit in course k, left to right; both ends at -/+W/2."""
    n, full, half = block_runs(w)
    x = -w / 2.0
    out = []
    if k % 2 == 0:
        for _ in range(n):
            out.append((x, x + full)); x += full + JOINT
    else:
        out.append((x, x + half)); x += half + JOINT
        for _ in range(n - 1):
            out.append((x, x + full)); x += full + JOINT
        out.append((x, x + half))
    out[-1] = (out[-1][0], w / 2.0)
    return out


def coping_spans(w):
    n = max(3, int(round((w + JOINT) / (COPING_CM + JOINT))))
    length = (w - (n - 1) * JOINT) / n
    out, x = [], -w / 2.0
    for _ in range(n):
        out.append((x, x + length)); x += length + JOINT
    out[-1] = (out[-1][0], w / 2.0)
    return out


BOX_FACES = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def cuboid(lo, hi):
    vs = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    return vs, list(BOX_FACES)


def prism_x(outline, x0, x1):
    """Closed extrusion along X of a simple (y, z) polygon given counter-clockwise."""
    m = len(outline)
    vs = [(x, y, z) for x in (x0, x1) for (y, z) in outline]
    faces = [tuple(reversed(range(m))), tuple(range(m, 2 * m))]
    faces += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
    return vs, faces


def coping_outline(d, h, zc0):
    e = h - COPING_FALL
    y0 = d / 2.0
    g0, g1, gz = y0 - DRIP_IN - DRIP_W, y0 - DRIP_IN, zc0 + DRIP_D
    return [(-y0, zc0), (-g1, zc0), (-g1, gz), (-g0, gz), (-g0, zc0),
            (g0, zc0), (g0, gz), (g1, gz), (g1, zc0), (y0, zc0),
            (y0, e), (0.0, h), (-y0, e)]


def coping_joint_outline(d, h, zc0, bd):
    r = COPING_RECESS
    y0 = d / 2.0 - r
    ys = bd / 2.0 - 0.8
    zb = zc0 + LET_IN / 2.0          # stands on the coping bed, 0.15 mm into it

    def top(y):
        return h - r - COPING_FALL * abs(y) / (d / 2.0)
    return [(-y0, zc0 + r), (-ys, zc0 + r), (-ys, zb), (ys, zb), (ys, zc0 + r), (y0, zc0 + r),
            (y0, top(y0)), (0.0, h - r), (-y0, top(y0))]


def layout(w, d, h):
    """Objects as (name, [(verts cm, faces, material key, uv key)], ease cm, smooth)."""
    count, wall_top, pitch, bh = courses(h)
    bd = d - 2 * OVERHANG
    objs = []
    for k in range(count):
        z0 = k * pitch
        parts = []
        for i, (x0, x1) in enumerate(course_spans(w, k)):
            v, f = cuboid((x0, -bd / 2, z0), (x1, bd / 2, z0 + bh))
            tone = _hash01('tone', k, i)[0] < TONE_SHARE
            parts.append((v, f, BLOCK_TONE if tone else BLOCK, ('block', k, i)))
        objs.append((f'retaining.block.course.{k}', parts, BLOCK_EASE, True))
    mortar = []
    yb = bd / 2 - RECESS
    xb = w / 2 - RECESS
    for k in range(count):
        z0 = k * pitch
        top = (k + 1) * pitch          # next course bottom, or the coping bottom (= wall_top)
        v, f = cuboid((-xb, -yb, z0 + bh - LET_IN), (xb, yb, top + LET_IN))
        mortar.append((v, f, MORTAR, ('bed', k)))
        spans = course_spans(w, k)
        for i, ((_, a), (b, _)) in enumerate(zip(spans, spans[1:])):
            # Ends stop half-way into the bed joints (never in a block's bed face plane).
            v, f = cuboid((a - LET_IN, -(yb - HEAD_BACK), z0 + (BOTTOM_GAP if k == 0 else LET_IN / 2)),
                          (b + LET_IN, yb - HEAD_BACK, z0 + bh - LET_IN / 2))
            mortar.append((v, f, MORTAR, ('head', k, i)))
    copes = []
    spans = coping_spans(w)
    outline = coping_outline(d, h, wall_top)
    for i, (x0, x1) in enumerate(spans):
        v, f = prism_x(outline, x0, x1)
        copes.append((v, f, COPING, ('coping', i)))
    joint = coping_joint_outline(d, h, wall_top, bd)
    for i, ((_, a), (b, _)) in enumerate(zip(spans, spans[1:])):
        v, f = prism_x(joint, a - LET_IN, b + LET_IN)
        mortar.append((v, f, MORTAR, ('coping_joint', i)))
    objs.append(('precast.coping.slabs', copes, COPING_EASE, True))
    objs.append(('mortar.joints', mortar, 0.0, False))
    return objs


def merged(parts):
    verts, faces, mats, keys = [], [], [], []
    for v, f, mat, key in parts:
        base = len(verts)
        verts.extend(v)
        for face in f:
            faces.append(tuple(base + i for i in face))
            mats.append(mat)
            keys.append(key)
    return verts, faces, mats, keys


# ------------------------------------------------------------------------------ textures
def _to_srgb(a):
    import numpy as np
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def concrete_maps(seed, recipe, n=TEX_PX // 2, period_cm=TILE_EFF_M * 50):
    """Periodic (n x n) cast-concrete pattern: shade multiplier (mean 1), warm/cool hue, height 0..1."""
    import numpy as np
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    kx, ky = np.meshgrid(f, f)
    kk = np.hypot(kx, ky) * n                       # cycles per period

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

    r = recipe
    px_cm = n / period_cm
    mottle = field(period_cm / 5.0)                  # soft clouds a few cm across
    mid = field(period_cm / 1.1, period_cm / 3.0)    # cm-scale unevenness
    grain = field(n / 2.5)                           # sand grain, a couple of texels
    sand = spots(r['sand'], .045 * px_cm, True) + .6 * spots(r['sand'] * .4, .09 * px_cm, True)
    pits = np.clip(spots(r['pits'] * .7, .05 * px_cm, False) + spots(r['pits'] * .3, .10 * px_cm, False), 0, 1)
    hue = field(period_cm / 4.0)
    shade = (1 + r['mottle'] * mottle + r['mid'] * mid + r['grain'] * grain
             + r['sand_amp'] * sand - r['pit_shade'] * pits)
    shade = np.clip(shade / shade.mean(), .55, 1.3)
    height = .55 + .10 * mid + .14 * grain + .18 * sand - r['pit_depth'] * pits
    height = np.clip(height, 0, 1)
    return shade.astype(np.float32), (r['hue'] * hue).astype(np.float32), height.astype(np.float32)


def concrete_material(key):
    """Image base colour (and relief through a Bump node) for one finish; returns the material name."""
    import bpy
    import numpy as np
    srgb, rough, seed, kind = FINISH[key]
    recipe = RECIPES[kind]
    old = bpy.data.materials.get(key)
    if old is not None and old.get('int_b_397') == VERSION:
        return old.name
    mat = bpy.data.materials.new(key)
    mat['int_b_397'] = VERSION
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    shade, hue, height = concrete_maps(seed, recipe)
    # One period is half the image: laid 2 x 2 it passes the exporter's half-tile cross-fade unchanged.
    shade, hue, height = (np.tile(a, (2, 2)) for a in (shade, hue, height))
    n = shade.shape[0]
    tint = np.array(_lin(srgb), np.float32)
    warm = np.array([1.0, 0.0, -1.0], np.float32)
    col = tint[None, None, :] * shade[:, :, None] * (1 + hue[:, :, None] * warm[None, None, :])
    tex = np.ones((n, n, 4), np.float32)
    tex[:, :, :3] = _to_srgb(col)                    # byte sRGB image takes sRGB values via .pixels
    img = bpy.data.images.new('Texture_' + mat.name + '_cast', width=n, height=n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    if recipe['bump'] > 0:
        tex[:, :, :3] = height[:, :, None]
        himg = bpy.data.images.new('Relief_' + mat.name + '_cast', width=n, height=n, alpha=False, is_data=True)
        himg.colorspace_settings.name = 'Non-Color'
        himg.pixels.foreach_set(tex.ravel())
        himg.pack()
        hnode = nt.nodes.new('ShaderNodeTexImage')
        hnode.image = himg
        hnode.extension = 'REPEAT'
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = recipe['bump']
        if 'Distance' in bump.inputs:
            bump.inputs['Distance'].default_value = .0005
        nt.links.new(hnode.outputs['Color'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = rough
    for name, value in (('Specular IOR Level', .32), ('Coat Weight', 0.0), ('Sheen Weight', 0.0)):
        if name in p.inputs:
            p.inputs[name].default_value = value
    mat.diffuse_color = (*[float(c) for c in tint], 1)
    return mat.name


def export_tile(mat):
    """Tile (m) the glTF step divides AUTHORED_UV by for this material."""
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return .25


# ------------------------------------------------------------------------------ build
def author_uv(me, keys, scale, shift, tiles):
    """Per-face box projection in metres of the finished frame, with a per-unit offset/orientation.

    Values are pre-multiplied by (export tile / TILE_EFF_M) so that one image covers TILE_EFF_M."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    pos = [tuple(v.co[k] * scale[k] + shift[k] for k in range(3)) for v in me.vertices]
    for poly in me.polygons:
        key = keys[poly.index]
        r = _hash01('uv', *key)
        nrm = poly.normal
        axis = max(range(3), key=lambda k: abs(nrm[k]))
        ua, va = ((1, 2), (0, 2), (0, 1))[axis]
        k = tiles[poly.material_index] / TILE_EFF_M
        for li in poly.loop_indices:
            q = pos[me.loops[li].vertex_index]
            u, v = q[ua], q[va]
            if r[2] < .5:
                u, v = v, u
            u = -u if r[3] < .5 else u
            v = -v if r[4] < .5 else v
            layer.data[li].uv = ((u + r[0] * TILE_EFF_M) * k, (v + r[1] * TILE_EFF_M) * k)


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    names = {key: concrete_material(key) for key in FINISH}
    for name, parts, ease, smooth in layout(w, d, h):
        verts, faces, mats, keys = merged(parts)
        used = list(dict.fromkeys(mats))
        ob = b.create(name, [to_m(v) for v in verts], faces, names[used[0]], smooth, recalc=True)
        me = ob.data
        for key in used[1:]:
            me.materials.append(bpy.data.materials[names[key]])
        slot = {key: i for i, key in enumerate(used)}
        for poly in me.polygons:
            poly.material_index = slot[mats[poly.index]]
        tiles = [export_tile(m) for m in me.materials]
        author_uv(me, keys, scale, shift, tiles)
        if ease:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = ease / 100 / max(scale)
            mod.segments = SEGMENTS
            mod.profile = .5
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.use_clamp_overlap = True
            mod.harden_normals = True
        # n-gons (prism caps) leave the build as triangles so the exporter can compute tangents.
        tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
        tri.min_vertices = 5
        for attr, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
            if hasattr(tri, attr):
                setattr(tri, attr, value)
