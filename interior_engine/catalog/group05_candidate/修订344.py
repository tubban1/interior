"""展示柜（双开玻璃门）：浅色白蜡木柜体、内嵌斜接框玻璃门、木层板、暖白背板、黄铜圆钮与明铰、内收深色踢脚。

INT-B-344 cabinet / display, W (X) x D (Y) x H (Z), front = local -Y, standing on the floor.
It replaces the shared recipe (a shell with overlay doors pushed 0.9 cm into the carcass, frosted
transmissive glass, glass shelves and one pull copied to the same edge of every door) with a
display cabinet built the way a solid-wood one is:

* Carcass of real boards: two full-height sides (grain vertical), a top board over the full width
  (grain along X, its front edge flush with the sides, so there is no ledge or band above the
  doors), a bottom board and a back panel set 3 mm into the back. Boards meet as butt joints that
  only touch (opposite faces), each board carries a 2 mm eased arris, so the joints read as fine
  V lines.
* module_count (并排展示分格数) = number of compartments side by side. Between compartments a
  full-height partition (same board) divides the case; each compartment has its own door.
* Doors are inset in the compartment openings (3 mm reveal all round, 1.5 mm behind the carcass
  front). Each door is a mitred frame (4.5 cm members, one closed ring mesh, grain runs along each
  member and changes direction at the mitre) holding a 4 mm clear glass pane whose edges run 6 mm
  into the frame (glazing groove).
* Glass: clear, near-neutral float glass, low roughness, no transmission lobe and a low alpha, so the
  shelves and the back show through in Cycles and in the web viewer alike.
* Hardware is mirrored per door pair: doors left of the middle are hinged on their left edge and
  doors right of it on their right edge, so for two doors both knobs sit at the centre. Each door
  hangs on three visible barrel (knuckle) hinges in the hinge-side reveal and has a turned
  satin-brass knob (2.8 cm) on its free stile.
* shelf_count solid wood shelves per compartment, shelf_spacing_cm apart, centred between the
  bottom board and the top (the pitch shrinks evenly only when the count would not fit the height).
  They span between the side/partition faces (contact, no gap), behind the doors, and stand out
  against the warm-white back panel.
* Recessed plinth in warm graphite, set back 4 cm at the front, 1.5 cm at the sides.

Real-scale sizes (boards, reveals, frame members, knob, hinges) do not stretch with the envelope;
only lengths follow W/D/H. The extremes are exactly the contract box: sides and top at x = +-W/2,
knob fronts at y = -D/2, sides/top backs at y = +D/2, plinth at z = 0 and the top at z = H. Parts are
mapped through the contract calibration, so the default fit and the calibrated fit used for edited
parameters both land on the contract box.

Wood: a generated flat-sawn ash/oak plank figure (ring-porous earlywood bands, pores, slow tone
drift) laid 2 x 2 in one tile with a matching pore relief, mapped through AUTHORED_UV along each
board's grain (about 21 texels per cm across the grain), one plank block stretched over the
length of every member longer than a block (no plank ends inside a board), with a per-part offset.
"""
import hashlib
import json
import math
from pathlib import Path

T = 1.8              # side, bottom, partition, shelf board
TOP_T = 2.2          # top board
PL = 6.0             # plinth height
PLINTH_FRONT = 4.0   # plinth set back behind the carcass front
PLINTH_SIDE = 1.5
PLINTH_BACK = 2.0
BACK_T = 0.9         # back panel
BACK_SET = 0.3       # back panel set in from the rear edges
KNOB_L = 2.6         # knob projection from the door face
RECESS = 0.15        # door face behind the carcass front
DT = 2.0             # door frame thickness
G = 0.3              # door reveal
SW = 4.5             # door frame member width
GLASS_T = 0.4
GLASS_E = 0.6        # glass edge depth in the frame groove
SHELF_SET = 1.0      # shelf front behind the door back face
HINGE_R = 0.42
HINGE_L = 6.0
HINGE_IN = 14.0      # top/bottom hinge centre from the door ends
EASE = 0.2           # board arris (cm)

WOOD_SRGB = {'oiled_ash': 'cbab7f', 'smoked_oak': '7f6347'}
GLASS = 'display_clear_glass'
BACK = 'warm_white_lacquer'
PLINTH = 'plinth_warm_graphite'
BRASS = 'satin_brass'
FINISH = {BACK: ('ece6da', .50), PLINTH: ('57554f', .55), BRASS: ('b99c6b', .32)}

AUTHORED_UV = 'authored_m'
PLANK_LEN_M = 0.60
PLANK_WIDE_M = 0.24
PLANK_RISE = 0.92
RING_M = 0.0034
TILE_PX = 1024
END_RING_V = 0.10

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-344.json'


# ----------------------------------------------------------------------------- mesh primitives (cm)
def cuboid(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    assert x1 > x0 and y1 > y0 and z1 > z0, (lo, hi)
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def ring_xz(outer, inner, y0, y1):
    """Mitred frame: closed ring in the XZ plane from y0 to y1. outer/inner = (x0, z0, x1, z1)."""
    def corners(r):
        x0, z0, x1, z1 = r
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    vs = []
    for y in (y0, y1):
        for x, z in corners(outer) + corners(inner):
            vs.append((x, y, z))
    fs = []
    for k in range(4):
        j = (k + 1) % 4
        fs.append((k, j, 4 + j, 4 + k))                  # front trapezoid (member k)
        fs.append((8 + k, 12 + k, 12 + j, 8 + j))        # back trapezoid
        fs.append((k, 8 + k, 8 + j, j))                  # outer edge
        fs.append((4 + k, 4 + j, 12 + j, 12 + k))        # inner edge
    return vs, fs


def lathe(profile, place, seg):
    """Surface of revolution. profile = [(r, t)] from pole to pole; place(r, angle, t) -> xyz.
    Returns verts, faces and the indices of faces that touch a flat end (to be shaded flat)."""
    vs, rings = [], []
    for r, t in profile:
        if r < 1e-9:
            rings.append([len(vs)]); vs.append(place(0.0, 0.0, t))
        else:
            ring = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                ring.append(len(vs)); vs.append(place(r, a, t))
            rings.append(ring)
    fs = []
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            face = list(dict.fromkeys([a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]))
            if len(face) >= 3:
                fs.append(tuple(face))
    return vs, fs


# ----------------------------------------------------------------------------- layout (cm)
def shelf_levels(zb, zt, count, spacing):
    span = zt - zb
    pitch = min(float(spacing), span / (count + 1))
    margin = (span - (count - 1) * pitch) / 2
    return [zb + margin + k * pitch for k in range(count)], pitch


def layout(w, d, h, mods, count, spacing):
    """Every part as dict(name, verts, faces, mat, bevel, grain, flat)."""
    parts = []

    def add(name, mesh, mat, bevel, grain=None, flat=None, smooth=False):
        parts.append(dict(name=name, verts=mesh[0], faces=mesh[1], mat=mat, bevel=bevel,
                          grain=grain, flat=flat or [], smooth=smooth))

    yc0 = -d / 2 + KNOB_L - RECESS          # carcass front plane
    ydf = yc0 + RECESS                      # door front face
    ybp0 = d / 2 - BACK_SET - BACK_T        # back panel front face
    zb0, zt0 = PL + T, h - TOP_T            # compartment bottom and top
    xi0, xi1 = -w / 2 + T, w / 2 - T

    add('plinth', cuboid((-w / 2 + PLINTH_SIDE, yc0 + PLINTH_FRONT, 0), (w / 2 - PLINTH_SIDE, d / 2 - PLINTH_BACK, PL)), PLINTH, .15)
    for s in (-1, 1):
        x0, x1 = sorted((s * w / 2, s * (w / 2 - T)))
        add('carcass.side', cuboid((x0, yc0, PL), (x1, d / 2, zt0)), 'WOOD', EASE, ('box', 2))
    add('carcass.top', cuboid((-w / 2, yc0, zt0), (w / 2, d / 2, h)), 'WOOD', EASE, ('box', 0))
    add('carcass.bottom', cuboid((xi0, yc0, PL), (xi1, ybp0, zb0)), 'WOOD', EASE, ('box', 0))
    add('carcass.back_panel', cuboid((xi0, ybp0, PL), (xi1, d / 2 - BACK_SET, zt0)), BACK, .1)

    cw = (xi1 - xi0 - (mods - 1) * T) / mods
    comps = [(xi0 + j * (cw + T), xi0 + j * (cw + T) + cw) for j in range(mods)]
    for j in range(1, mods):
        x0 = comps[j - 1][1]
        add('carcass.partition', cuboid((x0, yc0, zb0), (x0 + T, ybp0, zt0)), 'WOOD', EASE, ('box', 2))

    levels, pitch = shelf_levels(zb0, zt0, count, spacing)
    ys0 = ydf + DT + SHELF_SET
    for cx0, cx1 in comps:
        for zt in levels:
            add('display.shelf', cuboid((cx0, ys0, zt - T), (cx1, ybp0, zt)), 'WOOD', EASE, ('box', 0))

    knobs = []
    for j, (cx0, cx1) in enumerate(comps):
        x0, x1, z0, z1 = cx0 + G, cx1 - G, zb0 + G, zt0 - G
        inner = (x0 + SW, z0 + SW, x1 - SW, z1 - SW)
        add('door.frame', ring_xz((x0, z0, x1, z1), inner, ydf, ydf + DT), 'WOOD', .15, ('ring', (x0, z0, x1, z1)))
        ym = ydf + DT / 2
        add('door.glass', cuboid((inner[0] - GLASS_E, ym - GLASS_T / 2, inner[1] - GLASS_E),
                                 (inner[2] + GLASS_E, ym + GLASS_T / 2, inner[3] + GLASS_E)), GLASS, .05)
        hinge_left = j < mods / 2
        kx = x1 - SW / 2 if hinge_left else x0 + SW / 2
        kz = (z0 + z1) / 2
        knobs.append((kx, kz))
        prof = [(0, -.05), (.85, -.05), (.88, .12), (.62, .40), (.48, .85), (.55, 1.15), (.95, 1.45),
                (1.30, 1.80), (1.40, 2.08), (1.32, 2.36), (1.02, 2.53), (.50, 2.595), (0, KNOB_L)]
        vs, fs = lathe(prof, lambda r, a, t, kx=kx, kz=kz: (kx + r * math.cos(a), ydf - t, kz + r * math.sin(a)), 32)
        add('door.knob', (vs, fs), BRASS, 0, flat=[i for i, f in enumerate(fs) if 0 in f], smooth=True)
        hx = (x0 - G / 2) if hinge_left else (x1 + G / 2)
        hy = ydf - .2
        for hz in (z0 + HINGE_IN, (z0 + z1) / 2, z1 - HINGE_IN):
            hp = [(0, 0), (.30, 0), (HINGE_R, .12), (HINGE_R, HINGE_L - .12), (.30, HINGE_L), (0, HINGE_L)]
            vs, fs = lathe(hp, lambda r, a, t, hx=hx, hz=hz: (hx + r * math.cos(a), hy + r * math.sin(a), hz - HINGE_L / 2 + t), 16)
            last = len(vs) - 1
            add('door.hinge', (vs, fs), BRASS, 0, flat=[i for i, f in enumerate(fs) if 0 in f or last in f], smooth=True)
    info = dict(carcass_front=yc0, door_front=ydf, shelves=levels, pitch=pitch, knobs=knobs, compartments=comps)
    return parts, info


# ----------------------------------------------------------------------------- finishes
def plank_tile(seed, n=TILE_PX // 2, su=8, sv=2):
    """One flat-sawn plank block, periodic both ways: shade multipliers (n,n,3) and relief (m).
    Rows run across the plank, columns along the grain."""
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
    dd = .020 + .045 * g + .0010 * np.sin(tau * 3 * u + ph[0]) + .0004 * np.sin(tau * 7 * u + ph[1])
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
    pores = streaks(.0010 + .016 * np.minimum(early, 1), 24) + .6 * streaks(.0003 + .0040 * np.minimum(early, 1), 52)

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
    shade = 1 - .30 * early - .07 * late - .16 * pores + .018 * fibre + .024 * drift
    shade = shade / float(shade.mean())
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0, .30], np.float32)[None, None, :]
    relief = -(18e-6 * np.minimum(early, 1) + 40e-6 * pores)
    return np.clip(shade[:, :, None] - warm, .5, 1.12), relief


def wood_finish(ref):
    """Cabinet wood material for `ref`: plank block laid 2 x 2 plus a pore relief (Normal Map)."""
    import bpy
    import numpy as np
    from .geometry import make_material, FORM_PBR
    name = f'{ref}_display_wood'
    if bpy.data.materials.get(name):
        return name
    swatch = WOOD_SRGB.get(ref, 'cbab7f')
    FORM_PBR[name] = {'sRGB': swatch, 'roughness': .56 if ref == 'oiled_ash' else .54}
    mat = make_material(name)
    tree = mat.node_tree
    node = next((nd for nd in tree.nodes if nd.type == 'TEX_IMAGE'), None)
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    if node is None:
        node = tree.nodes.new('ShaderNodeTexImage')
        tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    tint = [int(swatch[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')
    shade, relief = plank_tile(seed)
    s = TILE_PX
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(np.array(tint, np.float32)[None, None, :] * shade, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name + '_plank', width=s, height=s, alpha=False)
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
    return name


def tune_materials(b):
    from .geometry import FORM_PBR

    def lin(c):
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4

    def put(p, name, value):
        if name in p.inputs:
            p.inputs[name].default_value = value

    for key, (hexcode, rough) in FINISH.items():
        FORM_PBR[key] = {'sRGB': hexcode, 'roughness': rough}
        b.material(key)
    # Clear float glass: no transmission lobe (frosts in Cycles at any roughness and is dropped by
    # the web viewer's transmission pass), a near-neutral faintly green body, low roughness, blended.
    mat = b.material(GLASS)
    p = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    tint, alpha = (.20, .25, .245), .18
    put(p, 'Base Color', (*tint, 1)); put(p, 'Metallic', 0.0); put(p, 'Roughness', .03)
    put(p, 'Transmission Weight', 0.0); put(p, 'IOR', 1.52); put(p, 'Specular IOR Level', 1.0)
    put(p, 'Alpha', alpha)
    mat.diffuse_color = (*tint, alpha)
    if hasattr(mat, 'surface_render_method'):
        mat.surface_render_method = 'BLENDED'
    mat.use_backface_culling = False


def material_tile(mat):
    try:
        from interior_engine.export import gltf_materials
        return gltf_materials.tile_size_m(mat)
    except Exception:
        return .25


def fit_of(dims):
    """Scale and shift (metres) that the runtime applies when a parameter is edited."""
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def grain_of(spec, centre_cm, size_cm, poly_cm):
    """(grain axis, member centre cm, member size cm) for a face at poly_cm."""
    kind, arg = spec
    if kind == 'box':
        return arg, centre_cm, size_cm
    x0, z0, x1, z1 = arg
    x, _, z = poly_cm
    dist = [z - z0, x1 - x, z1 - z, x - x0]          # bottom rail, right stile, top rail, left stile
    k = min(range(4), key=lambda i: dist[i])
    if k in (0, 2):
        zc = z0 + SW / 2 if k == 0 else z1 - SW / 2
        return 0, ((x0 + x1) / 2, centre_cm[1], zc), (x1 - x0, size_cm[1], SW)
    xc = x1 - SW / 2 if k == 1 else x0 + SW / 2
    return 2, (xc, centre_cm[1], (z0 + z1) / 2), (SW, size_cm[1], z1 - z0)


def island_offset(name):
    """The glTF step's deterministic per-island UV offset (seed f'{object}:{island}'); each part
    here is one island, so it is removed again to keep the chosen plank position."""
    h = hashlib.sha256(f'{name}:0'.encode('utf-8')).digest()
    return h[0] / 255.0 * 2.0, h[1] / 255.0 * 2.0


def author_uv(mesh, spec, to_cm, tile, seed, obname):
    """Plank coordinates (metres scaled by tile / plank size) along each member's grain. One plank
    block is stretched over each member's whole length when it is longer than a block, so no
    board shows a plank end inside its length; narrow members take the straight-grained plank
    edge, wide boards a cathedral figure at a per-part position."""
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    cos = [to_cm(v.co) for v in mesh.vertices]
    lo = [min(c[k] for c in cos) for k in range(3)]
    hi = [max(c[k] for c in cos) for k in range(3)]
    centre = tuple((lo[k] + hi[k]) / 2 for k in range(3))
    size = tuple(hi[k] - lo[k] for k in range(3))
    ou, ov = island_offset(obname)
    members = {}
    for poly in mesh.polygons:
        pc = [sum(cos[i][k] for i in poly.vertices) / len(poly.vertices) for k in range(3)]
        ga, mc, ms = grain_of(spec, centre, size, pc)
        key = (ga, round(mc[0], 3), round(mc[2], 3))
        if key not in members:
            hsh = hashlib.sha256(f'{seed}:{key}'.encode()).digest()
            across = [k for k in range(3) if k != ga]
            narrow = min(ms[k] for k in across) < 3 and max(ms[k] for k in across) < 12
            sv = .25 + (hsh[1] / 255 - .5) * .04 if narrow else .08 + hsh[1] / 255 * .34
            length = ms[ga] / 100
            stretch = max(1.0, length / (.94 * PLANK_LEN_M))
            start = (mc[ga] - ms[ga] / 2) / 100
            u0 = (.03 + hsh[0] / 255 * max(0.0, .94 - length / PLANK_LEN_M)) * PLANK_LEN_M
            members[key] = (start, stretch, u0, sv)
        start, stretch, u0, sv = members[key]
        nrm = poly.normal
        fa = max(range(3), key=lambda k: abs(nrm[k]))
        across = [k for k in range(3) if k != ga]
        for i in poly.loop_indices:
            c = cos[mesh.loops[i].vertex_index]
            if fa == ga:
                wide, thin = sorted(across, key=lambda k: -ms[k])
                g = c[wide] / 100
                wv = END_RING_V + (c[thin] - mc[thin]) / 100
            else:
                third = next(k for k in range(3) if k not in (fa, ga))
                g = (c[ga] / 100 - start) / stretch + u0
                wv = (c[third] - mc[third]) / 100
            layer.data[i].uv = ((g / (2 * PLANK_LEN_M) - ou) * tile,
                                ((wv / PLANK_WIDE_M + .5) / 2 + sv - ov) * tile)


# ----------------------------------------------------------------------------- build
def build(n, b):
    import bpy
    if n != 344:
        raise ValueError(n)
    w, d, h = b.dims
    p = b.params
    parts, _ = layout(w, d, h, int(p['module_count']), int(p['shelf_count']), float(p['shelf_spacing_cm']))
    scale, shift = fit_of(b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    to_cm = lambda co: tuple(100 * (co[k] * scale[k] + shift[k]) for k in range(3))
    tune_materials(b)
    wood = wood_finish(str(p['front_material_ref']))
    tile = material_tile(bpy.data.materials[wood])
    for serial, part in enumerate(parts):
        mat = wood if part['mat'] == 'WOOD' else part['mat']
        ob = b.create(part['name'], [to_m(v) for v in part['verts']], part['faces'], mat, part['smooth'], recalc=True)
        for i in part['flat']:
            ob.data.polygons[i].use_smooth = False
        if part['bevel']:
            mod = ob.modifiers.new('eased_edge', 'BEVEL')
            mod.width = part['bevel'] / 100 / max(scale)
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.harden_normals = True
        if part['grain']:
            bpy.context.view_layer.update()
            graph = bpy.context.evaluated_depsgraph_get()
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
            old = ob.data
            keep = old.name
            ob.modifiers.clear(); ob.data = mesh
            bpy.data.meshes.remove(old)
            mesh.name = keep
            author_uv(mesh, part['grain'], to_cm, tile, f'344-{serial}', ob.name)
