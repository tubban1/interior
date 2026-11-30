"""硬质保温板（企口搭接边）：浅灰发泡聚苯板，四边半厚错口，外露棱边小倒角。

A rigid expanded-polystyrene insulation board, 120 x 60 x 6 cm by default, with shiplap
(half-depth rebated) edges on all four sides, as such boards are laid on a wall: the front half of
the board stands proud on the left and bottom edges and is rebated back on the right and top edges,
the back half the other way round, so neighbouring boards lap over each other. The lap width is the
contract's 搭接边宽度 (layout detail, 2 cm); the step is at exactly half the board thickness.

Front = local -Y (the face seen in the room), back plane at y = 0 (the face on the wall), as the
contract's wall mount says. The board is centred on x and z.

Construction: the board is ONE closed, manifold solid with the stepped shiplap profile (two
L-shaped rebate ledges at mid-depth, 5-sided side faces where a rebate ends), so there are no
internal, coincident or coplanar faces anywhere (the earlier recipe stacked two overlapping slabs
plus a separate face sheet, which flickered along the lap edge in the Viewer). Every exposed convex
arris carries a small real-scale rounded bevel (2 mm, two segments); the inner rebate corners stay
sharp, as on a milled board, and so do the four 2 cm stubs where two rebates cross (their saddle
corners would make the bevel fold).

The board is shown as fixed to the wall with two polypropylene plate anchors (6 cm plates, the
usual mechanical fixing of insulation boards), on the horizontal centre line a quarter width either
side of the middle. Each plate is a closed lathe solid pressed 1.5 mm into the soft foam, as plates
are set, with a gently domed face and a recessed pin socket; its 2 mm dome is the front of the
contract envelope, so the foam face itself lies 2 mm behind y = -D. The expansion pins run inside
the board and are not modelled (nothing reaches past the back plane y = 0).

Material: the contract's 保温板芯 slot (light_gray_foam, matte), with a generated periodic texture
of cut expanded-polystyrene beads (about 5 mm cells with fine boundaries, bead-to-bead tone
variation, a few darker flecks and pits and a low mottle) and a matching relief through a Bump node,
which the glTF export bakes into a normal map. Nothing is downloaded. The earlier recipe's three
floating "factory position marks" and the overlapping aluminium face sheet are gone.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration, so both the default fit and the calibrated fit used for edited parameters land
exactly on the contract box [-W/2, -D, -H/2] .. [W/2, 0, H/2]. width_cm / surface_length_cm,
depth_cm and height_cm drive the board outline; the lap width and bevel keep their real size.
"""
import json
import math
from pathlib import Path

FOAM = 'light_gray_foam'      # contract material slot 保温板芯 (proposed default)
FOAM_SRGB = 'c5c7bc'
ROUGHNESS = .92
BEVEL_CM = 0.20
TILE_M = 0.25                 # physical size of one texture tile (export default for this material)
BEAD_CELLS = 52               # bead cells across one tile -> about 4.8 mm beads
TEX_PX = 1024


def lap_width(layout, w, h):
    e = 2.0
    try:
        e = float(layout['detail']['default'])
    except Exception:
        pass
    return max(.5, min(e, w / 6.0, h / 6.0))


# ------------------------------------------------------------------------------ geometry
def board(w, d, h, e, inset=0.0):
    """The shiplap board as one closed solid: verts (cm), faces (outward CCW), stub-corner verts.

    The board face lies `inset` behind the envelope front y = -d (the anchor plates stand there)."""
    W2, H2 = w / 2.0, h / 2.0
    F, K = -d + inset, 0.0                # board face plane, back plane (on the wall)
    M = F / 2.0                           # rebate ledges at exactly half the board thickness
    xl, xr = -W2, W2                      # outer x
    xa, xb = -W2 + e, W2 - e              # rebate lines in x
    zb, zt = -H2, H2                      # outer z
    za, zc = -H2 + e, H2 - e              # rebate lines in z
    names = {}
    verts = []

    def v(key, x, y, z):
        names[key] = len(verts)
        verts.append((x, y, z))

    # front face corners (front half: x xl..xb, z zb..zc)
    v('f_lb', xl, F, zb); v('f_rb', xb, F, zb); v('f_rt', xb, F, zc); v('f_lt', xl, F, zc)
    # back face corners (back half: x xa..xr, z za..zt)
    v('k_lb', xa, K, za); v('k_rb', xr, K, za); v('k_rt', xr, K, zt); v('k_lt', xa, K, zt)
    # mid plane: front-half corners, back-half corners and the two rectangle crossings
    v('A', xl, M, zb); v('B', xb, M, zb); v('X', xb, M, zc); v('T', xl, M, zc)
    v('S', xa, M, za); v('Y', xr, M, za); v('U', xr, M, zt); v('V', xa, M, zt)
    v('P', xb, M, za); v('R', xa, M, zc)
    i = names.__getitem__
    faces = [
        # front face, normal -Y
        ('f_lb', 'f_rb', 'f_rt', 'f_lt'),
        # back face, normal +Y
        ('k_lb', 'k_lt', 'k_rt', 'k_rb'),
        # front-half ledge (exposed back of the proud left and bottom strips), normal +Y
        ('A', 'T', 'R', 'S', 'P', 'B'),
        # back-half ledge (exposed front of the proud right and top strips), normal -Y
        ('U', 'V', 'R', 'X', 'P', 'Y'),
        # front half sides
        ('f_lb', 'f_lt', 'T', 'A'),                    # left, -X
        ('f_lb', 'A', 'B', 'f_rb'),                    # bottom, -Z
        ('f_rb', 'B', 'P', 'X', 'f_rt'),               # right, +X (rebate inner wall above P)
        ('f_lt', 'f_rt', 'X', 'R', 'T'),               # top, +Z (rebate inner wall right of R)
        # back half sides
        ('k_rb', 'k_rt', 'U', 'Y'),                    # right, +X
        ('k_lt', 'V', 'U', 'k_rt'),                    # top, +Z
        ('k_lb', 'S', 'R', 'V', 'k_lt'),               # left, -X (rebate inner wall below R)
        ('k_lb', 'k_rb', 'Y', 'P', 'S'),               # bottom, -Z (rebate inner wall left of P)
    ]
    faces = [tuple(i(k) for k in f) for f in faces]
    return verts, faces, (i('P'), i('R'))


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def face_normal(verts, f):
    """Newell normal (unnormalised) of a planar polygon."""
    nx = ny = nz = 0.0
    for a, b in zip(f, f[1:] + f[:1]):
        p, q = verts[a], verts[b]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    return (nx, ny, nz)


def edge_faces(faces):
    """Directed-edge map {(a, b): face index} and the undirected edge -> faces map."""
    directed, undirected = {}, {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            assert (a, b) not in directed, ('edge used twice in the same direction', a, b)
            directed[(a, b)] = fi
            undirected.setdefault(frozenset((a, b)), []).append(fi)
    return directed, undirected


def convex_edges(verts, faces):
    """Undirected edges whose dihedral is convex (outside angle > 180 deg)."""
    directed, undirected = edge_faces(faces)
    normals = [face_normal(verts, f) for f in faces]
    out = set()
    for (a, b), f1 in directed.items():
        f2 = directed[(b, a)]
        # In f2 the edge runs b -> a; its interior lies on the left: n2 x (a - b).
        inward2 = _cross(normals[f2], _sub(verts[a], verts[b]))
        if _dot(inward2, normals[f1]) < -1e-9:
            out.add(frozenset((a, b)))
    return out


def bevel_edges(verts, faces, saddles):
    keep = set()
    for edge in convex_edges(verts, faces):
        if not edge & set(saddles):
            keep.add(edge)
    return keep


# ------------------------------------------------------------------------------ material
def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def bead_maps(seed=387, n=TEX_PX, cells=BEAD_CELLS):
    """Periodic cut-EPS bead pattern: shade multiplier (linear, mean 1) and relief (0..1), n x n."""
    import numpy as np
    rng = np.random.default_rng(seed)
    jx = rng.uniform(.24, .76, (cells, cells)).astype(np.float32)
    jy = rng.uniform(.24, .76, (cells, cells)).astype(np.float32)
    tone = rng.normal(0, 1, (cells, cells)).astype(np.float32)
    fleck = (rng.uniform(0, 1, (cells, cells)) < .045).astype(np.float32)
    pit = (rng.uniform(0, 1, (cells, cells)) < .03).astype(np.float32)
    c = (np.arange(n, dtype=np.float32) + .5) / n * cells
    U, V = np.meshgrid(c, c)
    ci = np.floor(U).astype(np.int64)
    cj = np.floor(V).astype(np.int64)
    fu = U - ci
    fv = V - cj
    f1 = np.full(U.shape, 9.0, np.float32)
    f2 = np.full(U.shape, 9.0, np.float32)
    owner_i = np.zeros(U.shape, np.int64)
    owner_j = np.zeros(U.shape, np.int64)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            ni = (ci + di) % cells
            nj = (cj + dj) % cells
            px = di + jx[nj, ni]
            py = dj + jy[nj, ni]
            dist = np.hypot(fu - px, fv - py).astype(np.float32)
            closer = dist < f1
            f2 = np.where(closer, f1, np.minimum(f2, dist))
            owner_i = np.where(closer, ni, owner_i)
            owner_j = np.where(closer, nj, owner_j)
            f1 = np.where(closer, dist, f1)
    gap = f2 - f1
    t = np.clip(gap / .12, 0, 1)
    edge = 1 - t * t * (3 - 2 * t)                     # 1 on a bead boundary, 0 inside a bead
    bead_tone = tone[owner_j, owner_i]
    bead_fleck = fleck[owner_j, owner_i]
    bead_pit = pit[owner_j, owner_i] * np.clip(1 - f1 / .38, 0, 1)
    tau = 2 * math.pi
    s = (np.arange(n, dtype=np.float32) + .5) / n
    X, Y = np.meshgrid(s, s)
    mottle = (np.sin(tau * (2 * X + Y) + .7) + .8 * np.sin(tau * (X - 3 * Y) + 2.1)
              + .6 * np.sin(tau * (5 * X + 2 * Y) + 4.0)) / 2.4
    shade = (1 + .035 * bead_tone - .13 * edge - .10 * bead_fleck - .16 * bead_pit
             + .012 * mottle)
    shade = shade / shade.mean()
    dome = np.clip(1 - (f1 / .62) ** 2, 0, 1)
    relief = np.clip(.62 + .22 * dome - .55 * edge - .6 * bead_pit, 0, 1)
    return np.clip(shade, .6, 1.2).astype(np.float32), relief.astype(np.float32)


def _to_srgb(a):
    import numpy as np
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def foam_material():
    """Matte foam with an image base colour and an image relief through a Bump node."""
    import bpy
    import numpy as np
    mat = bpy.data.materials.new(FOAM)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    # The export bake cross-fades each tile with itself rolled by half a tile to hide wrap seams; a
    # pattern that already repeats every half tile passes through that unchanged (no doubled,
    # blurred beads), so one half-tile block is generated and laid 2 x 2.
    shade, relief = bead_maps(n=TEX_PX // 2, cells=BEAD_CELLS // 2)
    shade, relief = np.tile(shade, (2, 2)), np.tile(relief, (2, 2))
    n = shade.shape[0]
    tint = np.array(_lin(FOAM_SRGB), np.float32)
    tex = np.ones((n, n, 4), np.float32)
    # A byte sRGB image takes sRGB-encoded values through .pixels.
    tex[:, :, :3] = _to_srgb(tint[None, None, :] * shade[:, :, None])
    img = bpy.data.images.new('Texture_' + mat.name + '_eps_beads', width=n, height=n, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    node.extension = 'REPEAT'
    nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
    tex[:, :, :3] = relief[:, :, None]
    himg = bpy.data.images.new('Relief_' + mat.name + '_eps_beads', width=n, height=n, alpha=False, is_data=True)
    himg.colorspace_settings.name = 'Non-Color'
    himg.pixels.foreach_set(tex.ravel())
    himg.pack()
    hnode = nt.nodes.new('ShaderNodeTexImage')
    hnode.image = himg
    hnode.extension = 'REPEAT'
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .35
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0006
    nt.links.new(hnode.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = ROUGHNESS
    for name, value in (('Specular IOR Level', .30), ('Coat Weight', 0.0), ('Sheen Weight', 0.0)):
        if name in p.inputs:
            p.inputs[name].default_value = value
    mat.diffuse_color = (*[float(c) for c in tint], 1)
    return mat.name




# ------------------------------------------------------------------------------ anchor plates
ANCHOR = 'white_polymer'      # polypropylene insulation-anchor plate
ANCHOR_PROUD_CM = 0.20        # the plates' domed centre stands this far in front of the board face
# Plate profile (radius cm, height cm above the board face), bottom pole to top pole. The plate is
# pressed 1.5 mm into the soft foam, as plate anchors are set; its slightly domed face rises to a
# flat collar round the recessed socket of the expansion pin.
PLATE = [(0.0, -.15), (2.90, -.15), (3.00, -.08), (3.00, .03), (2.93, .085), (2.78, .115),
         (1.30, ANCHOR_PROUD_CM), (1.00, ANCHOR_PROUD_CM), (.86, .165), (.80, .09), (0.0, .09)]
ANCHOR_SEGMENTS = 48


def anchor_centres(w, h, e):
    """Two plates on the horizontal centre line of the board face, a quarter width either side."""
    cx, cz = -e / 2.0, -e / 2.0            # centre of the face (the front half spans xl..xb, zb..zc)
    return [(cx - w / 4.0, cz), (cx + w / 4.0, cz)]


def plate(cx, cz, face_y, segs=ANCHOR_SEGMENTS):
    """Closed lathe solid around the Y axis: verts (cm), faces (outward), ring (sharp) edges."""
    verts, rings = [], []
    for r, hgt in PLATE:
        y = face_y - hgt
        if r == 0.0:
            rings.append([len(verts)])
            verts.append((cx, y, cz))
            continue
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            ring.append(len(verts))
            verts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
        rings.append(ring)
    faces = []
    for ra, rb in zip(rings, rings[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            f = [ra[j % len(ra)], ra[k % len(ra)], rb[k % len(rb)], rb[j % len(rb)]]
            f = list(dict.fromkeys(f))
            faces.append(tuple(f))
    # Orient outward: the bottom pole fan must face +Y (into the board, away from the room).
    n = face_normal(verts, list(faces[0]))
    if n[1] < 0:
        faces = [tuple(reversed(f)) for f in faces]
    sharp = set()
    for ring in rings:
        if len(ring) > 1:
            for j in range(segs):
                sharp.add(frozenset((ring[j], ring[(j + 1) % segs])))
    return verts, faces, sharp


# ------------------------------------------------------------------------------ build
def fit_of(n, dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def parts(w, d, h, e):
    """Every part as (name, verts cm, faces, material, bevel edges or None, sharp edges or None)."""
    verts, faces, saddles = board(w, d, h, e, ANCHOR_PROUD_CM)
    out = [('insulation.board.shiplap', verts, faces, FOAM, bevel_edges(verts, faces, saddles), None)]
    face_y = -d + ANCHOR_PROUD_CM
    for k, (cx, cz) in enumerate(anchor_centres(w, h, e)):
        pv, pf, sharp = plate(cx, cz, face_y)
        out.append((f'insulation.anchor.plate.{k}', pv, pf, ANCHOR, None, sharp))
    return out


def _edge_attr(me, name, kind, values):
    attr = me.attributes.get(name) or me.attributes.new(name, kind, 'EDGE')
    attr.data.foreach_set('value', values)
    me.update()


def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    e = lap_width(b.layout, w, h)
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    foam = foam_material()
    anchor = b.material(ANCHOR)
    if anchor.use_nodes:
        p = next((nd for nd in anchor.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
        if p is not None:
            p.inputs['Roughness'].default_value = .55
    for name, verts, faces, mat, soft, sharp in parts(w, d, h, e):
        ob = b.create(name, [to_m(v) for v in verts], faces, foam if mat == FOAM else ANCHOR,
                      sharp is not None, recalc=False)
        me = ob.data
        if sharp is not None:
            _edge_attr(me, 'sharp_edge', 'BOOLEAN',
                       [frozenset((ed.vertices[0], ed.vertices[1])) in sharp for ed in me.edges])
        if soft is not None:
            mod = ob.modifiers.new('eased_arris', 'BEVEL')
            mod.width = BEVEL_CM / 100 / max(scale)
            mod.segments = 2
            mod.profile = .7
            mod.use_clamp_overlap = True
            try:
                _edge_attr(me, 'bevel_weight_edge', 'FLOAT',
                           [1.0 if frozenset((ed.vertices[0], ed.vertices[1])) in soft else 0.0 for ed in me.edges])
                mod.limit_method = 'WEIGHT'
                if hasattr(mod, 'edge_weight'):
                    mod.edge_weight = 'bevel_weight_edge'
            except Exception:
                mod.limit_method = 'ANGLE'
                mod.angle_limit = math.radians(30)
            # The L-shaped ledges and 5-sided rebate walls are n-gons; the glTF exporter cannot compute
            # normal-map tangents on n-gons, so they leave the build as triangles (quads stay quads).
            tri = ob.modifiers.new('ngon_triangles', 'TRIANGULATE')
            tri.min_vertices = 5
            for attr, value in (('quad_method', 'BEAUTY'), ('ngon_method', 'BEAUTY')):
                if hasattr(tri, attr):
                    setattr(tri, attr, value)
