"""壁挂衣钩板：实木背板（缓圆边、沿板长连续的木纹）、圆形铜底座与弯管 J 形挂钩、两端铜圆头螺钉。

One solid board, flat on the wall (back plane y = 0, front faces local -Y).  Each hook is a round
brass rose let into the board face with a single bent rod: it leaves the rose square to the board,
runs out level, turns up through one smooth bend and ends in a domed tip of the rod's own diameter.
The outermost point of every tip is the contract depth.  Two dome-headed brass screws fix the board
near its ends.  Hooks and screws share one satin brass finish; the board takes front_material_ref,
re-cut as one plank whose grain runs unbroken along the whole length.

Geometry is authored in final centimetres and mapped back through the contract calibration, so the
default fit and the calibrated fit used for edited parameters both land exactly on the contract box.
Part sizes (board thickness, rod, rose, bevel) are real-scale and do not follow the outer size.
"""
import hashlib
import json
import math
from pathlib import Path

BOARD_T = 2.2          # board thickness
EASE_M = 0.003         # eased board edges, metres
ROSE_R = 1.75          # round rose under each hook
ROSE_T = 0.55          # its projection in front of the board
ROSE_EDGE = 0.22       # rounded front edge of the rose
SEAT = 0.05            # roses and screw heads are let this far into the board face
ROD_R = 0.50           # 10 mm bent rod
BEND_R = 2.3           # centre-line radius of the bend
RISE = 2.0             # straight upright between the bend and the domed tip
ARM_Z_SHARE = -0.08    # arm height on the board, as a share of the board height
SIDES = 24             # around the rod
ARC_STEP = 6.0         # degrees per ring along the bend
SCREW_R = 0.55
SCREW_H = 0.28
SCREW_INSET = 3.0      # screw centre from the board end
SCREW_CLEAR = 0.6      # least gap between a screw head and the nearest rose
SCREW_RAISED = 0.30    # screw height (share of board height) when the end hooks crowd the board ends
END_MARGIN = 4.0       # nearest a hook centre comes to a board end
# Board grain (the plank image and its coordinates follow the convention of the glTF step:
# a layer named AUTHORED_UV in metres, divided there by the material tile).
AUTHORED_UV = 'authored_m'
PLANK_LEN_M = 1.0
PLANK_WIDE_M = 0.24
PLANK_RISE = 0.92
PLANK_START_M = 0.05
RING_M = 0.0034
TILE_PX = 1024
CHROMA = 0.92
LIGHTER = 1.0
BRASS_SRGB = 'c0b190'  # soft satin brass: warm, low saturation, not orange


# ----------------------------------------------------------------------------- calibration
def calibration(n, dims):
    scale, shift = (1., 1., 1.), (0., 0., 0.)
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = tuple(ref['fit_scale']); shift = tuple(o * d / 100 for o, d in zip(ref['fit_offset_relative'], dims))
    except (OSError, KeyError, ValueError):
        pass
    return list(scale), list(shift)


# ----------------------------------------------------------------------------- layout
def hook_pitch(w, count, spacing):
    """Contract spacing, unless that would push the end hooks off the board."""
    if count <= 1:
        return 0.
    return min(spacing, (w - 2 * END_MARGIN) / (count - 1))


def hook_path(d, z0):
    """Centre line of one hook in the YZ plane as (point, unit tangent), from the rose outwards."""
    yv = -d + ROD_R                    # upright centre line: its front edge is the contract depth
    yc, zc = yv + BEND_R, z0 + BEND_R  # bend centre
    start = -BOARD_T - ROSE_T * .45    # buried in the rose
    path = [((start, z0), (-1., 0.)), ((-BOARD_T - ROSE_T - .25, z0), (-1., 0.))]
    if yc < path[-1][0][0] - .5:
        path.append(((yc, z0), (-1., 0.)))
    steps = max(4, int(round(90 / ARC_STEP)))
    for k in range(1, steps + 1):
        a = math.radians(-90 - 90 * k / steps)
        path.append(((yc + BEND_R * math.cos(a), zc + BEND_R * math.sin(a)), (math.sin(a), -math.cos(a))))
    path.append(((yv, zc + RISE * .5), (0., 1.)))
    path.append(((yv, zc + RISE), (0., 1.)))
    return path


def tube(x, path, r, sides):
    """Closed rod along a YZ path: flat buried start, domed tip.  Returns verts, faces (final cm)."""
    def ring(p, t, rad):
        ny, nz = -t[1], t[0]           # in-plane normal; index 0 points forward on the upright
        return [(x + rad * math.sin(2 * math.pi * j / sides),
                 p[0] + rad * math.cos(2 * math.pi * j / sides) * ny,
                 p[1] + rad * math.cos(2 * math.pi * j / sides) * nz) for j in range(sides)]
    rings = [[(x, path[0][0][0], path[0][0][1])]]
    rings += [ring(p, t, r) for p, t in path]
    p, t = path[-1]
    for k in range(1, 6):
        a = math.radians(15 * k)
        rings.append(ring((p[0] + t[0] * r * math.sin(a), p[1] + t[1] * r * math.sin(a)), t, r * math.cos(a)))
    rings.append([(x, p[0] + t[0] * r, p[1] + t[1] * r)])
    return skin(rings, sides)


def skin(rings, sides):
    verts, index, faces = [], [], []
    for rg in rings:
        index.append(list(range(len(verts), len(verts) + len(rg)))); verts.extend(rg)
    for a, b in zip(index, index[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            if len(a) == 1:
                faces.append((a[0], b[k], b[j]))
            elif len(b) == 1:
                faces.append((a[j], a[k], b[0]))
            else:
                faces.append((a[j], a[k], b[k], b[j]))
    return verts, faces


def turned(x, z, profile, sides):
    """Solid turned about the -Y axis through (x, -BOARD_T, z); profile is (radius, distance out)."""
    rings = []
    for rad, s in profile:
        y = -BOARD_T - s
        if rad < 1e-9:
            rings.append([(x, y, z)])
        else:
            rings.append([(x + rad * math.cos(2 * math.pi * j / sides), y, z + rad * math.sin(2 * math.pi * j / sides)) for j in range(sides)])
    return skin(rings, sides)


def rose_profile():
    e = ROSE_EDGE
    prof = [(0., -SEAT), (ROSE_R - .04, -SEAT), (ROSE_R, -SEAT + .04), (ROSE_R, ROSE_T - e)]
    for k in range(1, 7):
        a = math.radians(90 * k / 6)
        prof.append((ROSE_R - e + e * math.cos(a), ROSE_T - e + e * math.sin(a)))
    prof += [(ROSE_R - e - .08, ROSE_T), (0., ROSE_T)]
    return prof


def screw_profile():
    # Low dome on a short straight skirt.
    ball = (SCREW_R ** 2 + (SCREW_H - .06) ** 2) / (2 * (SCREW_H - .06))
    spread = math.asin(SCREW_R / ball)
    prof = [(0., -SEAT), (SCREW_R, -SEAT), (SCREW_R, .06)]
    for k in range(1, 6):
        a = spread * (1 - k / 6)
        prof.append((ball * math.sin(a), SCREW_H - ball * (1 - math.cos(a))))
    prof.append((0., SCREW_H))
    return prof


def layout(dims, params):
    """Every part in final centimetres: (name, kind, verts, faces)."""
    w, d, h = dims
    count = int(params['module_count'])
    pitch = hook_pitch(w, count, float(params['module_spacing_cm']))
    z0 = ARM_Z_SHARE * h
    parts = []
    for j in range(count):
        x = (j - (count - 1) / 2) * pitch
        v, f = turned(x, z0, rose_profile(), 40)
        parts.append((f'hook_rose.{j + 1:02d}', 'metal', v, f))
        v, f = tube(x, hook_path(d, z0), ROD_R, SIDES)
        parts.append((f'bent_rod_hook.{j + 1:02d}', 'metal', v, f))
    # Screws sit at mid-height near the ends; when many or widely spaced hooks reach the ends, the
    # screw moves up above the rose so the two never touch.
    xs = w / 2 - SCREW_INSET
    outer = (count - 1) / 2 * pitch + ROSE_R
    zs = 0. if xs - SCREW_R - outer >= SCREW_CLEAR else SCREW_RAISED * h
    for side, tag in ((-1, 'left'), (1, 'right')):
        v, f = turned(side * xs, zs, screw_profile(), 24)
        parts.append((f'fixing_screw_{tag}', 'metal', v, f))
    return parts


def board_box(dims):
    w, d, h = dims
    lo, hi = (-w / 2, -BOARD_T, -h / 2), (w / 2, 0., h / 2)
    verts = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return lo, hi, verts, faces


# ----------------------------------------------------------------------------- finishes
def plank_tile(seed, n=TILE_PX // 2, su=8, sv=2):
    """One flat-sawn ash plank, periodic both ways: shade multipliers (n,n,3) and relief in metres (n,n).

    Rows run across the plank, columns along the grain.  Growth rings are level lines of the distance
    to a pith that sinks slowly along the plank: soft cathedral arches near the centre line, straight
    parallel grain towards the edges.  Ash is ring-porous, so the earlywood band of each ring is a
    clearly darker, open-pored stripe.
    """
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    wide = PLANK_WIDE_M
    nu, nv = n * su, n * sv
    u = (np.arange(nu, dtype=np.float32) + .5) / nu
    v = (np.arange(nv, dtype=np.float32) + .5) / nv - .5
    uu, vv = u[None, :], v[:, None]
    ph = rng.uniform(0, tau, 16)

    def smooth(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    g = np.where(u < PLANK_RISE, u / PLANK_RISE, .5 * (1 + np.cos(math.pi * (u - PLANK_RISE) / (1 - PLANK_RISE))))
    k = np.fft.rfftfreq(nu, 1 / nu)
    g = np.fft.irfft(np.fft.rfft(g) * np.exp(-.5 * (tau * k * .014) ** 2), nu).astype(np.float32)
    dd = .020 + .050 * g + .0010 * np.sin(tau * 3 * u + ph[0]) + .0004 * np.sin(tau * 7 * u + ph[1])
    centre = .005 * np.sin(tau * u + ph[2]) + .0015 * np.sin(tau * 3 * u + ph[3])
    a = np.abs(vv * wide - centre[None, :] * (1 - smooth(np.abs(vv) * wide, .04, .09)))
    wobble = (.0010 * np.sin(tau * 2 * uu + 1.7 * np.sin(tau * vv + ph[4]) + ph[5])
              + .0005 * np.sin(tau * (5 * uu + 2 * vv) + ph[6]) + .00025 * np.sin(tau * (11 * uu - 3 * vv) + ph[7]))
    wobble = wobble * smooth(a, 0, .012)
    edge = smooth(a, .045, .095)
    deep = dd[None, :] * (1 - edge) + float(dd.mean()) * edge
    q = np.sqrt((a + wobble) ** 2 + deep ** 2) / RING_M + .6 * np.sin(tau * vv + ph[8]) + .3 * np.sin(tau * 2 * vv + ph[9])
    rings = 90
    width = rng.lognormal(0, .38, rings); width /= width.mean()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.7, 1.2, rings).astype(np.float32)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx].astype(np.float32)) / width[idx].astype(np.float32)
    early = np.exp(-into / .22) * depth[idx]
    late = np.exp(-(1 - into) / .12)

    def streaks(prob, length):
        hit = (rng.random((nv, nu), dtype=np.float32) < prob).astype(np.float32)
        hit = np.maximum(hit, np.roll(hit, 1, axis=0))
        run = np.cumsum(np.concatenate([hit[:, -length:], hit], axis=1), axis=1)
        return np.minimum(run[:, length:] - run[:, :-length], 1.0)
    pores = streaks(.0010 + .016 * np.minimum(early, 1), 20) + .6 * streaks(.0003 + .0040 * np.minimum(early, 1), 44)

    def box(x):
        return x.reshape(n, sv, n, su).mean(axis=(1, 3))
    early, late, pores = box(early), box(late), box(np.minimum(pores, 1.4))
    m = 16
    coarse = rng.standard_normal((n, n // m)).astype(np.float32)
    t = np.arange(m, dtype=np.float32) / m; t = t * t * (3 - 2 * t)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(t, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    uu, vv = uu[:, su // 2::su], vv[sv // 2::sv, :]
    drift = (.55 * np.sin(tau * (uu + .3 * np.sin(tau * vv + ph[10])) + ph[11]) + .45 * np.sin(tau * (2 * vv + uu) + ph[12])
             + .35 * np.sin(tau * (3 * vv - 2 * uu) + ph[13]))
    shade = 1 - .24 * early - .055 * late - .14 * pores + .014 * fibre + .018 * drift
    shade = shade / float(shade.mean())
    warm = (1 - shade)[:, :, None] * np.array([-.20, 0, .45], np.float32)[None, None, :]
    relief = -(18e-6 * np.minimum(early, 1) + 40e-6 * pores)
    return np.clip(shade[:, :, None] - warm, .5, 1.12), relief


def tint_of(linear):
    top = max(linear)
    lifted = [min((top - CHROMA * (top - c)) * LIGHTER, 1) for c in linear]
    return [c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055 for c in lifted]


def board_finish(ref):
    """The shared finish `ref` with its coarse grain image replaced by one long plank and its pore relief.
    A separate datablock, so other items using `ref` in the same session are unchanged."""
    import bpy
    import numpy as np
    from .geometry import make_material
    base = make_material(ref)
    name = f'{ref}_coat_board'
    if bpy.data.materials.get(name):
        return name
    if not base.use_nodes or not any(nd.type == 'TEX_IMAGE' for nd in base.node_tree.nodes):
        return ref
    mat = base.copy(); mat.name = name
    tree = mat.node_tree
    node = next(nd for nd in tree.nodes if nd.type == 'TEX_IMAGE')
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    tint = tint_of(base.diffuse_color[:3])
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')
    shade, relief = plank_tile(seed)
    s = TILE_PX
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(np.array(tint, np.float32)[None, None, :] * shade, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel()); img.pack()
    node.image = img
    half = s // 2
    du, dv = PLANK_LEN_M / half, PLANK_WIDE_M / half
    slope_u = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    slope_v = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dv)
    normal = np.stack([-slope_u, -slope_v, np.ones_like(slope_u)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(normal * .5 + .5, (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + name, width=s, height=s, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel()); bump.pack()
    relief_node = tree.nodes.new('ShaderNodeTexImage'); relief_node.image = bump
    normal_node = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(relief_node.outputs['Color'], normal_node.inputs['Color'])
    tree.links.new(normal_node.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Roughness'].default_value = max(shader.inputs['Roughness'].default_value, .58)
    return name


def satin_brass(b):
    """Fully metallic, softly satin brass: a muted warm yellow, not the saturated palette orange."""
    key = 'satin_brass_hook'
    mat = b.material(key)
    shader = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    srgb = [int(BRASS_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in srgb]
    shader.inputs['Base Color'].default_value = (*lin, 1)
    shader.inputs['Metallic'].default_value = 1.0
    shader.inputs['Roughness'].default_value = .40
    mat.diffuse_color = (*lin, 1)
    return key


def export_frame(material, name):
    seed = hashlib.sha256(f'{name}:0'.encode('utf-8')).digest()
    tile, shift = .25, (seed[0] / 255 * 2, seed[1] / 255 * 2)
    try:
        from interior_engine.export import gltf_materials
        tile, shift = gltf_materials.tile_size_m(material), gltf_materials._offset(f'{name}:0')
    except Exception:
        pass
    return tile, shift


def grain_uv(mesh, scale, shift, tile, phase, lo, hi):
    """Plank coordinates per face of the (bevelled) board.  Grain runs along X over the full length;
    the front face is the show side, whose grain folds over the long edges and the ends."""
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    cos = [tuple(v.co[k] * scale[k] + shift[k] for k in range(3)) for v in mesh.vertices]
    x0, x1 = lo[0] / 100, hi[0] / 100
    z0, z1 = lo[2] / 100, hi[2] / 100
    front = lo[1] / 100
    mid = (z0 + z1) / 2
    u0, vc = PLANK_START_M, .018
    for poly in mesh.polygons:
        nrm = poly.normal
        facing = max(range(3), key=lambda k: abs(nrm[k]))
        out = 1 if nrm[facing] > 0 else -1
        for i in poly.loop_indices:
            x, y, z = cos[mesh.loops[i].vertex_index]
            folded = abs(y - front)
            g, w = x, z
            if facing == 0:
                g = x1 + folded if out > 0 else x0 - folded
            elif facing == 2:
                w = z1 + folded if out > 0 else z0 - folded
            along = u0 + (g - x0)
            across = vc + (w - mid)
            layer.data[i].uv = ((along / (2 * PLANK_LEN_M) - phase[0]) * tile,
                                ((across / PLANK_WIDE_M + .5) / 2 - phase[1]) * tile)


# ----------------------------------------------------------------------------- build
def build(n, b):
    import bpy
    dims = list(b.dims)
    scale, shift = calibration(n, dims)
    raw = lambda p: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(p))
    finish = board_finish(b.params['front_material_ref'])
    brass = satin_brass(b)
    lo, hi, verts, faces = board_box(dims)
    board = b.create('solid_wood_backboard', [raw(v) for v in verts], faces, finish, recalc=True)
    mod = board.modifiers.new('eased_edge', 'BEVEL')
    mod.width = EASE_M / max(scale); mod.segments = 3; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(30)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(board.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
    board.modifiers.clear(); board.data = mesh
    tile, phase = export_frame(bpy.data.materials[finish], board.name)
    grain_uv(mesh, scale, shift, tile, phase, lo, hi)
    for name, kind, v, f in layout(dims, b.params):
        b.create(name, [raw(p) for p in v], f, brass, smooth=True, recalc=True)
