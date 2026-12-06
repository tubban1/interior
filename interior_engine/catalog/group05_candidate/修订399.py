"""固定式防撞柱（底板安装）：暖白粉末喷涂钢管柱、焊接圆顶帽、琥珀色微棱镜反光带、方形底板与 M12 盖形螺母。

A fixed, surface-mounted security bollard, 18 x 18 x 95 cm by default (width = depth: the
contract keeps the plan square). Front = local -Y, the base sits on the floor at z = 0 and the
contract box is [-W/2, -D/2, 0] .. [W/2, D/2, H].

Construction, as such bollards are built:
* a 12 cm steel tube (the contract's 露明圆柱外径 detail) welded into a 12 mm square base plate
  with radiused corners and a rounded top arris; the plate is the full plan envelope, so
  width_cm / depth_cm set the plate and the four fixings follow its corners. The tube runs 6 mm
  into the plate (a welded socket) and a 4 mm concave weld fillet runs round its foot.
* a pressed domed cap with a 1.2 mm proud collar, separated from the tube by a small V joint,
  whose crown is the top of the contract box (height_cm moves the top, the band and the joint;
  the plate, tube diameter, tape and fixings keep their real size).
* a 4 cm band of amber micro-prismatic retroreflective tape, 0.5 mm proud of the tube, about
  12-15 cm below the crown. It is a non-emissive, glossy material with the faint diamond seal
  grid of prismatic sheeting (the earlier band glowed).
* four M12 anchor fixings on the plate diagonals: a 24 mm washer seated 0.3 mm into the plate and
  a 19 mm A/F hex domed cap nut (DIN 1587 type) seated on it, chamfered top and bottom. They
  replace the earlier tall thin hex "pins".
Tube, collar, weld, tape and cap are ONE closed lathe solid (tape faces carry the tape material),
so there are no coincident or coplanar faces between them. Every part is a closed solid; hard
arrises carry real-scale roundings in the profiles (no bevel modifier) and are marked sharp only
where the surface really creases.

Finish: tube, cap and plate are coated together in a warm-white powder coat (fits the warm-white
catalogue palette better than the cool grey of the earlier recipe) with a generated, periodic
orange-peel and fine-texture relief exported as a normal map, and a faint pigment mottle; the
fixings are satin stainless. The tube carries authored cylindrical UVs in metres (the glTF step's
AUTHORED_UV convention), with a whole number of texture half-tiles round the circumference so
the wrap has no seam on the shaft. Nothing is downloaded.

All lengths are centimetres in the finished frame, mapped back through the contract calibration,
so the default fit and the calibrated fit used for edited parameters both land exactly on the
contract box.
"""
import json
import math
from pathlib import Path

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'

# ------------------------------------------------------------------ real-scale sizes (cm)
TUBE_D_DEFAULT = 12.0    # contract detail 露明圆柱外径
PLATE_T = 1.2            # base plate thickness
PLATE_CORNER_R = 1.9     # plan radius of the plate corners
PLATE_EDGE_R = 0.25      # rounded top arris of the plate
PLATE_FOOT = 0.10        # small chamfer on the bottom arris
SOCKET = 0.6             # tube runs this far into the plate
WELD_R = 0.4             # concave weld fillet at the tube foot
POST_SEGS = 96
BAND_FROM_TOP = 11.5     # top of the tape below the crown
BAND_H = 4.0
TAPE_T = 0.05            # tape thickness (proud of the tube)
JOINT_FROM_TOP = 7.2     # cap joint below the crown
CAP_LIP = 0.12           # collar stands this much proud of the tube
COLLAR_H = 1.8
DOME_STEPS = 16
BOLT_INSET = 1.9         # fixing centres from the plate edges (concentric with the corner radius)
NUT_AF = 1.9             # M12 nut across flats
NUT_HEX_H = 0.92
NUT_DOME_R = 0.90
NUT_DOME_H = 0.78
NUT_SEGS = 36            # every 10 degrees: hits all six hex corners
WASHER_R = 1.2
WASHER_T = 0.25
WASHER_SEAT = 0.03       # washer let into the plate
NUT_SEAT = 0.02          # nut let into the washer

# ------------------------------------------------------------------ finishes
COAT = 'bollard_warm_white_powder_coat'
COAT_SRGB = 'ddd6c7'
COAT_ROUGH = 0.50
TAPE = 'bollard_amber_prismatic_tape'
TAPE_SRGB = 'c47f1d'
TAPE_ROUGH = 0.24
STEEL = 'bollard_satin_stainless_fixing'
STEEL_SRGB = 'b3b8b7'
STEEL_ROUGH = 0.30
TILE_DEFAULT = 0.25      # export tile (m) of materials without noise nodes
TEX_HALF = 512           # generated half-tile block; laid 2 x 2 into the 1024 px tile


# ------------------------------------------------------------------ calibration
def calibration(n, dims):
    scale, shift = (1., 1., 1.), (0., 0., 0.)
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = tuple(ref['fit_scale'])
        shift = tuple(o * d / 100 for o, d in zip(ref['fit_offset_relative'], dims))
    except (OSError, KeyError, ValueError):
        pass
    return list(scale), list(shift)


# ------------------------------------------------------------------ mesh helpers
def sweep(rings):
    """Closed solid from rings of 2D points at heights; a ring of one point is a pole.

    rings: list of (points [(x, y), ...] counter-clockwise, z). Returns verts, faces and per
    face (ring pair index, list of (ring index, unwrapped step) per corner)."""
    verts, idx = [], []
    for pts, z in rings:
        ids = []
        for x, y in pts:
            ids.append(len(verts))
            verts.append((x, y, z))
        idx.append(ids)
    faces, meta = [], []
    for i in range(len(idx) - 1):
        a, b = idx[i], idx[i + 1]
        n = max(len(a), len(b))
        for j in range(n):
            k = (j + 1) % n
            corners = [(i, a[j % len(a)], j), (i, a[k % len(a)], j + 1),
                       (i + 1, b[k % len(b)], j + 1), (i + 1, b[j % len(b)], j)]
            seen, face, info = set(), [], []
            for ring, v, step in corners:
                if v in seen:
                    continue
                seen.add(v)
                face.append(v)
                pole = len(idx[ring]) == 1
                info.append((ring, j + .5 if pole else step))
            if len(face) >= 3:
                faces.append(tuple(face))
                meta.append((i, info))
    return verts, faces, meta


def lathe_rings(profile, segs, cx=0.0, cy=0.0, theta0=0.0):
    rings = []
    for r, z in profile:
        if r <= 1e-9:
            rings.append(([(cx, cy)], z))
        else:
            rings.append(([(cx + r * math.cos(theta0 + TAU * j / segs), cy + r * math.sin(theta0 + TAU * j / segs))
                           for j in range(segs)], z))
    return rings


def face_normal(verts, f):
    nx = ny = nz = 0.0
    for a, b in zip(f, f[1:] + f[:1]):
        p, q = verts[a], verts[b]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / m, ny / m, nz / m)


def sharp_edges(verts, faces, limit_deg=35.0):
    owners = {}
    for fi, f in enumerate(faces):
        f = list(f)
        for a, b in zip(f, f[1:] + f[:1]):
            owners.setdefault(frozenset((a, b)), []).append(fi)
    normals = [face_normal(verts, list(f)) for f in faces]
    lim = math.cos(math.radians(limit_deg))
    out = set()
    for e, fs in owners.items():
        if len(fs) == 2:
            n1, n2 = normals[fs[0]], normals[fs[1]]
            if n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < lim:
                out.add(e)
    return out


# ------------------------------------------------------------------ parts
def tube_profile(R, h):
    """(r, z) from the bottom pole (inside the plate) to the crown pole; tape segment indices."""
    W = WELD_R
    zs = PLATE_T - SOCKET
    p = [(0.0, zs), (R + W, zs), (R + W, PLATE_T - 0.05)]
    for t in range(5):                       # concave weld fillet, plate top to the tube wall
        a = math.radians(270 - 22.5 * t)
        p.append((R + W + W * math.cos(a), PLATE_T + W + W * math.sin(a)))
    zb1 = h - BAND_FROM_TOP
    zb0 = zb1 - BAND_H
    tape_from = len(p)                       # segment (R, zb0) -> ... -> (R, zb1)
    p += [(R, zb0), (R + TAPE_T, zb0 + .02), (R + TAPE_T, zb1 - .02), (R, zb1)]
    tape_to = len(p) - 1
    zc = h - JOINT_FROM_TOP
    Rc = R + CAP_LIP
    p += [(R, zc - .10), (R - .025, zc - .04), (R - .06, zc),          # tube top rounded into the joint
          (R - .02, zc + .04), (R + .04, zc + .07), (R + .09, zc + .11), (Rc, zc + .18)]   # cap collar arris
    zd = zc + COLLAR_H
    p.append((Rc, zd))
    for t in range(1, DOME_STEPS):
        a = math.radians(90.0 * t / DOME_STEPS)
        p.append((Rc * math.cos(a), zd + (h - zd) * math.sin(a)))
    p.append((0.0, h))
    tape_pairs = set(range(tape_from, tape_to))
    return p, tape_pairs


def tube(R, h, tile):
    prof, tape_pairs = tube_profile(R, h)
    theta0 = math.pi / 2                     # texture wrap seam (dome only) faces the rear (+Y)
    verts, faces, meta = sweep(lathe_rings(prof, POST_SEGS, theta0=theta0))
    # Authored UV (metres): u round the tube with a whole number of half-tiles over the shaft
    # circumference, v = arc length along the profile. Above the shaft (dome) u shrinks with the
    # radius so the relief keeps its real size towards the crown.
    half = tile / 2
    u_total = max(1, round(TAU * R / 100 / half)) * half
    s = [0.0]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        s.append(s[-1] + math.hypot(r1 - r0, z1 - z0) / 100)
    ref = R - .1
    frac = [min(1.0, r / ref) for r, _ in prof]
    uv = []
    for _, info in meta:
        uv.append([(step / POST_SEGS * u_total * frac[ring], s[ring]) for ring, step in info])
    mat_index = [1 if pair in tape_pairs else 0 for pair, _ in meta]
    return dict(name='bollard.tube.cap.tape', verts=verts, faces=faces, mats=[COAT, TAPE],
                mat_index=mat_index, uv=uv)


def rrect(a, b, rc, inset, k):
    pts = []
    r = rc - inset
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cx, cy = sx * (a - rc), sy * (b - rc)
        for t in range(k + 1):
            ang = math.radians(start + 90.0 * t / k)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def plate(w, d):
    a, b = w / 2, d / 2
    rc, er, k = PLATE_CORNER_R, PLATE_EDGE_R, 10
    prof = [(None, 0.0), (PLATE_FOOT, 0.0), (0.0, PLATE_FOOT), (0.0, PLATE_T - er)]
    for t in range(1, 5):
        ang = math.radians(22.5 * t)
        prof.append((er * (1 - math.cos(ang)), PLATE_T - er + er * math.sin(ang)))
    prof.append((None, PLATE_T))
    rings = [([(0.0, 0.0)], z) if o is None else (rrect(a, b, rc, o, k), z) for o, z in prof]
    verts, faces, _ = sweep(rings)
    return dict(name='bollard.base.plate', verts=verts, faces=faces, mats=[COAT])


def nut(cx, cy, z0, phi):
    inr = NUT_AF / 2
    def rhex(theta):
        dl = (theta - phi + math.pi / 6) % (math.pi / 3) - math.pi / 6
        return inr / math.cos(dl)
    full = 9.0
    prof = [(None, 0.0), (1.02, 0.0), (full, 0.06), (full, NUT_HEX_H), (1.0, NUT_HEX_H + .08),
            (NUT_DOME_R, NUT_HEX_H + .08)]
    zt = NUT_HEX_H + .08
    for deg in (15, 30, 45, 60, 75):
        a = math.radians(deg)
        prof.append((NUT_DOME_R * math.cos(a), zt + NUT_DOME_H * math.sin(a)))
    prof.append((None, zt + NUT_DOME_H))
    rings = []
    for c, z in prof:
        if c is None:
            rings.append(([(cx, cy)], z0 + z))
            continue
        pts = []
        for j in range(NUT_SEGS):
            th = phi + TAU * j / NUT_SEGS
            r = min(rhex(th), c)
            pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        rings.append((pts, z0 + z))
    verts, faces, _ = sweep(rings)
    return verts, faces


def washer(cx, cy, z0):
    R = WASHER_R
    prof = [(0.0, 0.0), (R, 0.0), (R, WASHER_T - .09), (R - .03, WASHER_T - .03), (R - .10, WASHER_T), (0.0, WASHER_T)]
    verts, faces, _ = sweep(lathe_rings([(r, z0 + z) for r, z in prof], NUT_SEGS, cx, cy))
    return verts, faces


def fixings(w, d):
    out = []
    zw = PLATE_T - WASHER_SEAT
    zn = zw + WASHER_T - NUT_SEAT
    bx, by = w / 2 - BOLT_INSET, d / 2 - BOLT_INSET
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        cx, cy = sx * bx, sy * by
        phi = math.atan2(cy, cx)
        v, f = washer(cx, cy, zw)
        out.append(dict(name=f'anchor.washer.{k}', verts=v, faces=f, mats=[STEEL]))
        v, f = nut(cx, cy, zn, phi)
        out.append(dict(name=f'anchor.cap_nut.{k}', verts=v, faces=f, mats=[STEEL]))
    return out


def tube_radius(layout, w, d):
    dia = TUBE_D_DEFAULT
    try:
        dia = float(layout['detail']['default'])
    except Exception:
        pass
    # Keep a clear ring of plate round the weld at the smallest plan size.
    return min(dia / 2, min(w, d) / 2 - 1.6)


def parts(w, d, h, layout=None, tile=TILE_DEFAULT):
    R = tube_radius(layout or {}, w, d)
    return [plate(w, d), tube(R, h, tile)] + fixings(w, d)


# ------------------------------------------------------------------ textures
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


def _band(rng, n, px_m, lam_m, bw=.45):
    """Periodic band-pass height field (spectrum) around wavelength lam_m."""
    import numpy as np
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f, f)
    fr = np.hypot(fx, fy)
    f0 = px_m / lam_m
    spec = np.fft.fft2(rng.standard_normal((n, n)))
    return spec * np.exp(-((fr - f0) / (bw * f0)) ** 2)


def _slopes(spec, n, px_m):
    """Height and its slopes (dimensionless), scaled so the slope rms is 1."""
    import numpy as np
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f, f)
    hgt = np.real(np.fft.ifft2(spec))
    sx = np.real(np.fft.ifft2(spec * 2j * np.pi * fx)) / px_m
    sy = np.real(np.fft.ifft2(spec * 2j * np.pi * fy)) / px_m
    k = math.sqrt(float((sx ** 2 + sy ** 2).mean())) or 1.0
    return hgt / k, sx / k, sy / k


def _normal_image(sx, sy):
    import numpy as np
    nrm = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm * .5 + .5


def coat_maps(tile, n=TEX_HALF, seed=399):
    """Powder coat: orange peel (~3 mm), fine texture (~1 mm), slow waviness; faint pigment mottle."""
    import numpy as np
    rng = np.random.default_rng(seed)
    px = tile / 2 / n
    h1, x1, y1 = _slopes(_band(rng, n, px, .0030), n, px)
    h2, x2, y2 = _slopes(_band(rng, n, px, .0010, .5), n, px)
    _, x3, y3 = _slopes(_band(rng, n, px, .012), n, px)
    sx = .060 * x1 + .040 * x2 + .012 * x3
    sy = .060 * y1 + .040 * y2 + .012 * y3
    speck = np.real(np.fft.ifft2(_band(rng, n, px, .0008, .6)))
    speck /= speck.std() or 1.0
    shade = 1 + .006 * h1 / (h1.std() or 1) + .010 * speck
    return np.clip(shade, .9, 1.1), _normal_image(sx, sy)


def tape_maps(tile, n=TEX_HALF, seed=1399):
    """Micro-prismatic sheeting: diamond grid of seal lines (~5 mm cells) and fine prism sparkle."""
    import numpy as np
    rng = np.random.default_rng(seed)
    px = tile / 2 / n
    cells = 18                                   # whole cells per half tile: periodic
    y, x = np.mgrid[:n, :n].astype(np.float64)
    p = (x + y) / n * cells
    q = (x - y) / n * cells
    spacing = n / (cells * math.sqrt(2))         # px between parallel seal lines
    def line(t):
        dist = np.abs(t - np.round(t)) * spacing
        return np.exp(-(dist / 1.1) ** 2)
    seal = np.maximum(line(p), line(q))
    sparkle = np.real(np.fft.ifft2(_band(rng, n, px, .0006, .7)))
    sparkle /= sparkle.std() or 1.0
    shade = 1 - .17 * seal + .045 * sparkle
    depth = .00003                               # 0.03 mm deep seal lines
    hgt = -depth * seal
    sx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) / (2 * px)
    sy = (np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) / (2 * px)
    s2 = _band(rng, n, px, .0005, .7)
    _, fx, fy = _slopes(s2, n, px)
    sx = sx + .03 * fx
    sy = sy + .03 * fy
    return np.clip(shade, .7, 1.1), _normal_image(sx, sy)


def export_tile(mat):
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return TILE_DEFAULT


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def _plain(name, srgb, rough, metallic):
    import bpy
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    p = _principled(mat)
    tint = _lin(srgb)
    p.inputs['Base Color'].default_value = (*tint, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if 'Emission Strength' in p.inputs:
        p.inputs['Emission Strength'].default_value = 0.0
    for key, value in (('Coat Weight', 0.0), ('Sheen Weight', 0.0), ('Transmission Weight', 0.0)):
        if key in p.inputs:
            p.inputs[key].default_value = value
    mat.diffuse_color = (*tint, 1)
    return mat


def textured(name, srgb, rough, maps):
    """Image base colour (tint x shade) and an image normal map, both periodic per half tile."""
    import bpy
    import numpy as np
    mat = bpy.data.materials.get(name)
    if mat is not None and any(nd.type == 'TEX_IMAGE' for nd in mat.node_tree.nodes):
        return name, export_tile(mat)
    mat = _plain(name, srgb, rough, 0.0)
    tile = export_tile(mat)
    shade, normal = maps(tile)
    tint = np.array(_lin(srgb), np.float32)
    n = shade.shape[0] * 2
    tex = np.ones((n, n, 4), np.float32)
    tex[:, :, :3] = np.tile(_to_srgb(tint[None, None, :] * shade[:, :, None]), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=n, height=n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    tree = mat.node_tree
    p = _principled(mat)
    node = tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    tree.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = np.tile(normal, (2, 2, 1))
    nimg = bpy.data.images.new('Normal_' + name, width=n, height=n, alpha=False, is_data=True)
    nimg.colorspace_settings.name = 'Non-Color'
    nimg.pixels.foreach_set(tex.ravel())
    nimg.pack()
    nnode = tree.nodes.new('ShaderNodeTexImage')
    nnode.image = nimg
    nnode.extension = 'REPEAT'
    nm = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(nnode.outputs['Color'], nm.inputs['Color'])
    tree.links.new(nm.outputs['Normal'], p.inputs['Normal'])
    return name, tile


# ------------------------------------------------------------------ build
def _edge_attr(me, name, kind, values):
    attr = me.attributes.get(name) or me.attributes.new(name, kind, 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    _, tile = textured(COAT, COAT_SRGB, COAT_ROUGH, coat_maps)
    textured(TAPE, TAPE_SRGB, TAPE_ROUGH, tape_maps)
    steel = _plain(STEEL, STEEL_SRGB, STEEL_ROUGH, 1.0)
    if 'Specular IOR Level' in _principled(steel).inputs:
        _principled(steel).inputs['Specular IOR Level'].default_value = .5
    for part in parts(w, d, h, getattr(b, 'layout', None), tile):
        verts, faces, mats = part['verts'], part['faces'], part['mats']
        ob = b.create(part['name'], [to_m(v) for v in verts], faces, mats[0], smooth=True)
        me = ob.data
        for extra in mats[1:]:
            me.materials.append(bpy.data.materials[extra])
        if 'mat_index' in part:
            me.polygons.foreach_set('material_index', part['mat_index'])
        sharp = sharp_edges(verts, faces)
        _edge_attr(me, 'sharp_edge', 'BOOLEAN',
                   [frozenset((e.vertices[0], e.vertices[1])) in sharp for e in me.edges])
        if 'uv' in part:
            layer = me.uv_layers.new(name=AUTHORED_UV)
            k = 0
            for corners in part['uv']:
                for u, v in corners:
                    layer.data[k].uv = (u, v)
                    k += 1
        me.update()
