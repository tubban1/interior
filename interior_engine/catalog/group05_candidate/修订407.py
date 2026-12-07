"""方形墙砖：象牙白釉面 + 软圆边（cushion edge）+ 素烧坯体侧边与背面 + 背面七道粘结键肋。

A single square glazed ceramic wall tile, W (X) x D (Y) x H (Z), mounted on a wall: the back plane
(the tops of the key ribs) is at y = 0, the glazed face looks to local -Y at y = -D, and the tile
is centred on the anchor in X and Z.  It replaces the shared recipe (a separate 0.65 mm "glaze"
box in front of a box body, with seven rib boxes pushed into the back) with a tile built the way a
pressed, glazed wall tile is:

* Tile body: ONE closed solid, finish_thickness_cm thick (the contract's 单砖厚度), with
  - slightly rounded plan corners (4.5 mm radius on the outline),
  - a soft cushion edge round the face: an elliptical round 3.5 mm across the face and 2.0 mm
    deep, so the face rolls over into the edge instead of meeting it at a hard 90 degree arris
    and the glossy roll catches a thin highlight line, as on a real soft-edge wall tile,
  - straight unglazed sides and a 0.35 mm eased back arris.
  The glaze is a surface finish of that same solid, not a separate slab: the face and the whole
  cushion carry the glaze material, and the glaze rolls 0.45 mm further down the edge, so on the
  side a crisp glaze/biscuit break shows a white rolled-over glaze (about 2.5 mm) over the buff
  biscuit body.  Nothing sits in front
  of the face and there are no internal faces anywhere in the body.
* Rear key ribs: seven parallel ribs (1.2 cm wide at the root, sides drafted about 30 degrees as
  on a pressed tile back, 0.25 mm chamfered top arrises) running vertically, stopping 9 mm short
  of the top and bottom edges.  Each rib is one closed solid whose root is pressed 0.2 mm into the
  body (the key is part of the same pressing), so no rib face lies on the back face; their tops are
  the mounting plane y = 0 and their visible height is depth_cm - finish_thickness_cm.  The steep
  draft also turns the rib flanks away from a viewer in front of the tile, so in the single-sided
  WebGL export almost nothing behind the glazed face faces the camera.

Shading: the planar face, back and all rib faces are flat; the rounded/cushion bands carry exact
analytic normals (custom split normals), so the large flat face never gets normals interpolated
from its rounded border.  Both materials are exported single-sided (closed solids, outward
normals): the WebGL viewer then draws the far side of the tile into its shadow map instead of the
lit face itself, and nothing behind the face faces the camera except rib flanks.

Materials (each one 1024 px export tile covering 25 cm, about 41 px per cm, single roughness):
* ivory_glaze (contract slot 砖面, proposed default ivory_glaze): a glossy warm ivory glaze,
  roughness .12, with faint glaze-thickness clouding (1-6 cm, about 2.4 % in tone, slightly warmer
  where thicker), a fine grain, sparse small iron specks with a soft halo (a natural fired-glaze
  detail), and a fine orange-peel relief in the normal map, stronger where the glaze is thin, that
  breaks up reflections the way a real glaze does.
* fired_buff_biscuit: the unglazed body on the edges and the back, a warm buff fired clay (not a
  saturated terracotta), roughness .86, with tonal mottle (about 6 %), fine and coarse grain, dense 0.4 -
  1.2 mm dark and light grog specks and a few larger iron specks, plus a granular relief in the
  normal map.
Both are generated here as a 512 px block periodic over 12.5 cm and laid 2 x 2 into the 1024 px
tile, so the exporter's half-tile offset-and-crossfade (make_seamless) maps the image onto itself
and blurs or doubles nothing; the exporter box-projects them with a per-part offset.  Nothing is
downloaded.

Parameters: width_cm and height_cm set the outline (the rib pitch follows the width, the rib
length the height), depth_cm the overall depth to the mounting plane (rib height = depth -
finish thickness), finish_thickness_cm the thickness of the tile body itself.  Corner radius,
cushion, arrises and rib section stay real-scale.

All sizes are centimetres in the finished frame and are mapped back through the contract
calibration, so the default fit and the calibrated fit used for edited parameters both land
exactly on the contract box [-W/2, -D, -H/2] .. [W/2, 0, H/2].
"""
import json
import math
from pathlib import Path

RC = 0.45             # plan corner radius of the outline (must exceed CUSH_W, stay below RIB_END)
CUSH_W = 0.35         # cushion width on the face
CUSH_D = 0.20         # cushion depth
CUSH_SEG = 8
GLAZE_RUN = 0.045     # glaze rolls this far down the edge below the cushion
BACK_E = 0.035        # eased back arris
BACK_SEG = 2
ARC_SEG = 6           # segments per plan corner
RIB_COUNT = 7
RIB_W = 1.2           # rib width at the root
RIB_MARGIN = 2.1      # outer rib centre to the tile edge
RIB_END = 0.9         # rib ends to the top and bottom edges

GLAZE = 'ivory_glaze'
GLAZE_SRGB = 'e9e2d1'
GLAZE_ROUGH = .12
BODY = 'fired_buff_biscuit'
BODY_SRGB = 'b8936f'
BODY_ROUGH = .86
SPECK_SRGB = '6f4e35'
TEX_PX = 1024
TILE_CM = 25.0        # export tile for a non-wood material without noise nodes
HALF_PX = TEX_PX // 2 # textures repeat every half tile, so the exporter's half-tile cross-fade
PERIOD_CM = TILE_CM / 2  # (make_seamless) maps the image onto itself and changes nothing
RIB_EMBED = 0.02      # rib roots are pressed 0.2 mm into the body (no coplanar contact faces)


# ----------------------------------------------------------------------------- geometry (cm)
def profile_rings(d, t):
    """Rings of the swept tile body, front to back: (inset, y, n_out, n_y)."""
    yf, yb = -d, -d + t
    out = []
    for i in range(CUSH_SEG + 1):
        p = math.pi / 2 * i / CUSH_SEG
        no, ny = CUSH_D * math.sin(p), -CUSH_W * math.cos(p)
        ln = math.hypot(no, ny)
        out.append((CUSH_W * (1 - math.sin(p)), yf + CUSH_D * (1 - math.cos(p)), no / ln, ny / ln))
    out[0] = (CUSH_W, yf, 0.0, -1.0)
    out[-1] = (0.0, out[-1][1], 1.0, 0.0)
    out.append((0.0, yf + CUSH_D + GLAZE_RUN, 1.0, 0.0))
    out.append((0.0, yb - BACK_E, 1.0, 0.0))
    for j in range(1, BACK_SEG):
        q = math.pi / 2 * j / BACK_SEG
        out.append((BACK_E * (1 - math.cos(q)), yb - BACK_E + BACK_E * math.sin(q), math.cos(q), math.sin(q)))
    out.append((BACK_E, yb, 0.0, 1.0))
    return out


def rib_layout(w, h):
    pitch = (w - 2 * RIB_MARGIN) / (RIB_COUNT - 1)
    centres = [(k - (RIB_COUNT - 1) / 2) * pitch for k in range(RIB_COUNT)]
    edges = []
    for c in centres:
        edges += [c - RIB_W / 2, c + RIB_W / 2]
    return edges, -h / 2 + RIB_END, h / 2 - RIB_END


def outline(s, w, h, edges, z0, z1):
    """Rounded-square outline at inset s, counter-clockwise in (x, z) seen from the front.

    Every ring has the same point structure: straight-side points at the rib ends (z0, z1) and at
    the rib edges, so consecutive rings join with quads and the caps can be split into quads."""
    cx, cz = w / 2 - RC, h / 2 - RC
    ax, az = w / 2 - s, h / 2 - s
    r = RC - s
    pts, key = [], {}

    def add(x, z, nx, nz, k=None):
        if k is not None:
            key[k] = len(pts)
        pts.append((x, z, nx, nz))

    def arc(xc, zc, a0):
        for k in range(1, ARC_SEG):
            a = a0 + math.pi / 2 * k / ARC_SEG
            add(xc + r * math.cos(a), zc + r * math.sin(a), math.cos(a), math.sin(a))

    for name, z in (('rb', -cz), ('r0', z0), ('r1', z1), ('rt', cz)):
        add(ax, z, 1.0, 0.0, name)
    arc(cx, cz, 0.0)
    add(cx, az, 0.0, 1.0, 'tr')
    for j in range(len(edges) - 1, -1, -1):
        add(edges[j], az, 0.0, 1.0, ('t', j))
    add(-cx, az, 0.0, 1.0, 'tl')
    arc(-cx, cz, math.pi / 2)
    for name, z in (('lt', cz), ('l1', z1), ('l0', z0), ('lb', -cz)):
        add(-ax, z, -1.0, 0.0, name)
    arc(-cx, -cz, math.pi)
    add(-cx, -az, 0.0, -1.0, 'bl')
    for j in range(len(edges)):
        add(edges[j], -az, 0.0, -1.0, ('b', j))
    add(cx, -az, 0.0, -1.0, 'br')
    arc(cx, -cz, 1.5 * math.pi)
    return pts, key


def cap_faces(base, n, key, inner, ne):
    """Quads and small corner fans filling one ring, counter-clockwise in (x, z)."""
    R = lambda k: base + key[k]
    col0 = [R('l0')] + [inner + 2 * j for j in range(ne)] + [R('r0')]
    col1 = [R('l1')] + [inner + 2 * j + 1 for j in range(ne)] + [R('r1')]
    faces = [(col0[i], col0[i + 1], col1[i + 1], col1[i]) for i in range(ne + 1)]
    for j in range(ne - 1):
        faces.append((inner + 2 * j + 1, inner + 2 * j + 3, R(('t', j + 1)), R(('t', j))))
        faces.append((R(('b', j)), R(('b', j + 1)), inner + 2 * j + 2, inner + 2 * j))

    def walk(a, b):
        out, i = [], key[a]
        while True:
            out.append(base + i)
            if i == key[b]:
                return out
            i = (i + 1) % n
    for centre, a, b in ((inner + 1, ('t', 0), 'l1'), (inner + 2 * (ne - 1) + 1, 'r1', ('t', ne - 1)),
                         (inner, 'l0', ('b', 0)), (inner + 2 * (ne - 1), ('b', ne - 1), 'r0')):
        seq = walk(a, b)
        faces += [(centre, seq[i], seq[i + 1]) for i in range(len(seq) - 1)]
    return faces


def tile_body(w, d, h, t):
    """verts (cm), faces, material index per face (0 glaze, 1 body), smooth flag per face,
    analytic vertex normal (or None) per vertex."""
    edges, z0, z1 = rib_layout(w, h)
    ne = len(edges)
    rings = profile_rings(d, t)
    verts, vnorm, faces, mats, smooth = [], [], [], [], []
    bases = []
    n = None
    for s, y, no, ny in rings:
        pts, key = outline(s, w, h, edges, z0, z1)
        n = len(pts)
        bases.append(len(verts))
        for x, z, nx, nz in pts:
            verts.append((x, y, z))
            v = (no * nx, ny, no * nz)
            ln = math.sqrt(sum(c * c for c in v))
            vnorm.append(tuple(c / ln for c in v))
    glaze_bands = CUSH_SEG + 1
    for i in range(len(rings) - 1):
        a, b = bases[i], bases[i + 1]
        for k in range(n):
            k1 = (k + 1) % n
            faces.append((a + k, b + k, b + k1, a + k1))
            mats.append(0 if i < glaze_bands else 1)
            smooth.append(True)
    for which, ring in (('front', 0), ('back', len(rings) - 1)):
        s, y = rings[ring][0], rings[ring][1]
        pts, key = outline(s, w, h, edges, z0, z1)
        inner = len(verts)
        for x in edges:
            verts += [(x, y, z0), (x, y, z1)]
            vnorm += [None, None]
        cf = cap_faces(bases[ring], n, key, inner, ne)
        if which == 'back':
            cf = [tuple(reversed(f)) for f in cf]
        faces += cf
        mats += [0 if which == 'front' else 1] * len(cf)
        smooth += [False] * len(cf)
    return dict(verts=verts, faces=faces, mats=mats, smooth=smooth, vnorm=vnorm)


def key_ribs(w, d, h, t):
    """Closed drafted ribs on the back face; each root is pressed RIB_EMBED into the body, so no
    rib face is coplanar with the back face (the visible root line is where the flanks meet it)."""
    edges, z0, z1 = rib_layout(w, h)
    yb = -d + t
    rh = d - t
    draft = min(.20, .55 * rh)
    cham = min(.025, .30 * rh)
    i1 = draft * (rh - cham) / rh
    levels = [(-RIB_EMBED * draft / rh, yb - RIB_EMBED), (i1, -cham), (i1 + cham, 0.0)]
    verts, faces = [], []
    for k in range(RIB_COUNT):
        xl, xr = edges[2 * k], edges[2 * k + 1]
        base = len(verts)
        for ins, y in levels:
            verts += [(xl + ins, y, z0 + ins), (xr - ins, y, z0 + ins), (xr - ins, y, z1 - ins), (xl + ins, y, z1 - ins)]
        faces.append((base, base + 1, base + 2, base + 3))
        for m in range(len(levels) - 1):
            a, b = base + 4 * m, base + 4 * (m + 1)
            for q in range(4):
                q1 = (q + 1) % 4
                faces.append((a + q, b + q, b + q1, a + q1))
        top = base + 4 * (len(levels) - 1)
        faces.append((top + 3, top + 2, top + 1, top))
    return dict(verts=verts, faces=faces)


# ----------------------------------------------------------------------------- textures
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


def _band(rng, n, lo_cm, hi_cm, slope=0.0):
    """Periodic n x n noise holding only wavelengths lo_cm..hi_cm (soft edges), unit std."""
    import numpy as np
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    r = np.hypot(fx, fy)
    r[0, 0] = 1e-9
    lam = PERIOD_CM / r
    lo = np.clip((lam - lo_cm * .8) / (lo_cm * .4), 0, 1)
    hi = np.clip((hi_cm * 1.25 - lam) / (hi_cm * .5), 0, 1)
    weight = lo * hi * r ** (-slope)
    weight[0, 0] = 0.0
    out = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * weight).real
    return out / max(out.std(), 1e-12)


def _specks(rng, n, count, r_lo, r_hi, halo=0.0):
    """Periodic soft round dots (radius r_lo..r_hi cm), peak about 1; optional wider halo field."""
    import numpy as np
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f, f)
    rr = fx * fx + fy * fy
    core = np.zeros((n, n))
    soft = np.zeros((n, n))
    classes = 4
    for c in range(classes):
        sig = (r_lo + (r_hi - r_lo) * (c + .5) / classes) / PERIOD_CM * n * .7
        k = max(1, count // classes)
        imp = np.zeros((n, n))
        np.add.at(imp, (rng.integers(0, n, k), rng.integers(0, n, k)), rng.uniform(.35, 1.0, k))
        spec = np.fft.fft2(imp)
        core += np.fft.ifft2(spec * np.exp(-2 * math.pi ** 2 * sig ** 2 * rr)).real * (2 * math.pi * max(sig, .6) ** 2)
        if halo:
            s2 = sig * halo
            soft += np.fft.ifft2(spec * np.exp(-2 * math.pi ** 2 * s2 ** 2 * rr)).real * (2 * math.pi * s2 ** 2)
    return np.clip(core, 0, 1.2), np.clip(soft, 0, 1.2)


def _normal_rgb(relief):
    import numpy as np
    texel = PERIOD_CM / 100 / relief.shape[0]
    su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * texel)
    sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * texel)
    nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm * .5 + .5


def _slope_scaled(height, target):
    """Scale a height field (arbitrary units) so its rms surface slope is `target`."""
    import numpy as np
    texel = PERIOD_CM / 100 / height.shape[0]
    su = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) / (2 * texel)
    sv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) / (2 * texel)
    rms = float(np.sqrt((su * su + sv * sv).mean()))
    return height * (target / max(rms, 1e-12))


def glaze_tile(n=HALF_PX):
    """Linear colour (n, n, 3) and relief height (m) of the ivory glaze tile."""
    import numpy as np
    rng = np.random.default_rng(4071)
    cloud = _band(rng, n, 1.0, 6.0, .8)
    fine = _band(rng, n, .05, .3, 0.0)
    warm = _band(rng, n, 1.5, 8.0, .5)
    shade = 1 + .024 * cloud + .005 * fine
    tint = np.array(_lin(GLAZE_SRGB))
    col = tint[None, None, :] * shade[:, :, None] * (1 + .011 * warm[:, :, None] * np.array([1.0, .2, -1.2])[None, None, :])
    core, halo = _specks(rng, n, 20, .015, .050, halo=3.0)
    a = np.clip(.62 * core + .10 * halo, 0, .75)[:, :, None]
    col = col * (1 - a) + np.array(_lin(SPECK_SRGB))[None, None, :] * a
    # Orange-peel relief whose strength follows the glaze-thickness clouding: thin glaze keeps more
    # of the pressed body's texture, thick glaze flows out smoother (a faint gloss variation, since
    # the exporter allows one roughness value per material).
    peel = _band(rng, n, .10, .45, .3)
    gate = 1 + .45 * np.tanh(-.8 * cloud)
    relief = _slope_scaled(peel * gate, .024)
    return np.clip(col, 0, 1), relief


def body_tile(n=HALF_PX):
    """Linear colour (n, n, 3) and relief height (m) of the unglazed buff biscuit tile."""
    import numpy as np
    rng = np.random.default_rng(4072)
    mottle = _band(rng, n, 1.0, 5.0, .6)
    grain = _band(rng, n, .03, .12, 0.0)
    coarse = _band(rng, n, .15, .50, 0.0)
    warm = _band(rng, n, 1.0, 6.0, .4)
    shade = 1 + .060 * mottle + .040 * grain + .025 * coarse
    tint = np.array(_lin(BODY_SRGB))
    col = tint[None, None, :] * shade[:, :, None] * (1 + .022 * warm[:, :, None] * np.array([1.0, 0.0, -1.0])[None, None, :])
    # Fired-clay grog: dense small dark and light grains (0.4 - 1.2 mm) and a few larger iron specks.
    dark, _ = _specks(rng, n, 420, .022, .060)
    light, _ = _specks(rng, n, 260, .018, .045)
    iron, _ = _specks(rng, n, 40, .050, .090)
    a = np.clip(.62 * dark, 0, .65)[:, :, None]
    col = col * (1 - a) + np.array(_lin('6e5240'))[None, None, :] * a
    b = np.clip(.45 * light, 0, .5)[:, :, None]
    col = col * (1 - b) + np.array(_lin('eadfcb'))[None, None, :] * b
    c = np.clip(.70 * iron, 0, .75)[:, :, None]
    col = col * (1 - c) + np.array(_lin('5a3a26'))[None, None, :] * c
    rough = _band(rng, n, .02, .10, 0.0) - .8 * dark + .4 * light - .6 * iron
    relief = _slope_scaled(rough, .09)
    return np.clip(col, 0, 1), relief


def _textured_material(name, col_lin, relief, rough):
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    size = 2 * col_lin.shape[0]   # one half-tile period laid 2 x 2 into the export tile
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    # Closed solids: single-sided export, so the viewer's shadow pass draws the far side of the
    # tile rather than the lit face itself.
    mat.use_backface_culling = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    tex = np.ones((size, size, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(col_lin), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=size, height=size, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = np.tile(_normal_rgb(relief), (2, 2, 1))
    nimg = bpy.data.images.new('Relief_' + name, width=size, height=size, alpha=False, is_data=True)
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
    mat.diffuse_color = (*[float(c) for c in col_lin.reshape(-1, 3).mean(0)], 1)
    return mat


def glaze_material():
    col, relief = glaze_tile()
    return _textured_material(GLAZE, col, relief, GLAZE_ROUGH)


def body_material():
    col, relief = body_tile()
    return _textured_material(BODY, col, relief, BODY_ROUGH)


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


def _set_normals(mesh, vnorm):
    """Flat faces keep their face normal; smooth (rounded) faces get the analytic normals."""
    loops = []
    for poly in mesh.polygons:
        fn = tuple(poly.normal)
        for li in poly.loop_indices:
            v = mesh.loops[li].vertex_index
            loops.append(vnorm[v] if poly.use_smooth and vnorm[v] is not None else fn)
    mesh.normals_split_custom_set(loops)


def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('finish_thickness_cm', 0.85))
    t = max(.30, min(t, d - .05))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    glaze = glaze_material()
    body = body_material()

    tile = tile_body(w, d, h, t)
    ob = b.create('glazed_ceramic_tile', [to_m(v) for v in tile['verts']], tile['faces'], glaze.name, recalc=True)
    me = ob.data
    me.materials.append(body)
    me.polygons.foreach_set('material_index', tile['mats'])
    me.polygons.foreach_set('use_smooth', tile['smooth'])
    me.update()
    _set_normals(me, tile['vnorm'])
    me.update()

    ribs = key_ribs(w, d, h, t)
    rb = b.create('rear_key_ribs', [to_m(v) for v in ribs['verts']], ribs['faces'], body.name, recalc=True)
    rb.data.polygons.foreach_set('use_smooth', [False] * len(rb.data.polygons))
    rb.data.update()
