"""模块化落地搁架：暖白粉末涂装方管梯形框架、实木层板、背面 X 形拉杆。

Construction (all lengths in centimetres; the runtime fits the contract box with scale 1 because
the board ends, the uprights' front/back faces, the floor glides and the upright tops are exactly
the contract extents):

* Module pitch.  module_spacing_cm (相邻模块横向节距) is the centre-to-centre pitch of adjacent
  modules, and it is what the frame shows: the frame lines (end ladders and the shared joint
  ladders between modules) stand exactly module_spacing_cm apart, so each module's bay is one pitch
  wide.  The width that the modules do not take up becomes an even overhang of every board past
  the two end ladders (the original recipe's rule: "additional width becomes end overhang"); at the
  default 122 cm and 2 x 55 cm the boards run 4.7 cm past the outside of the end uprights.  Only
  when the overhang would leave the range END_MIN..END_MAX is the pitch adjusted to keep it there
  (for example three modules in a narrow unit).  A single module has no neighbour, so its bay fills
  the width less a nominal END_SINGLE overhang.
* Every frame line is a ladder: a front and a back square-tube upright on a moulded floor glide,
  tied front-to-back by a side rail (rung) under every board level.  The rungs are the side-frame
  stiffeners of the 178 cm unit; they are narrower than the tubes and welded into them.
* In every bay each board rests on a front and a back rail that run between the uprights and are
  welded into their inner faces; at the end ladders the overhanging boards also rest on the rung.
  Boards are separate parts: between modules they stop CLEAR short of the shared upright, and at
  the end ladders they are notched round the uprights with the same clearance, so a board never
  touches a tube.  Boards stand back from the upright front faces and end in front of the bracing
  plane, and bed 0.3 mm into their rails and rungs (no coincident faces).
* Board count per bay = shelf_count adjustable shelves (可调层板) + two fixed boards: the base deck
  and the top deck that closes the frame.  The adjustable shelves keep the shelf_spacing_cm pitch
  and sit centred between the fixed decks (the pitch shrinks evenly only when the count would not
  fit the height).
* Each bay is braced by a symmetric X of two thin rods that cross in a ring boss and end in welded
  tabs on the back uprights, in a plane behind the boards and rails.  Steep bays get stacked Xs.
* Boards carry a generated flat-sawn plank texture (ring-porous ash or oak figure with open-pore
  streaks and a matching pore relief).  The image repeats every half tile, so the export's seamless
  cross-fade leaves it unchanged, and the boards get authored plank coordinates in metres: grain
  along every board's length, folded over its edges, at PLANK_LEN_M x PLANK_WIDE_M per repeat
  (about 8.5 texels per cm along the grain and 21 across), with a different plank offset per board.
"""
import hashlib
import math

POST = 2.6            # square tube uprights
GLIDE_H = 1.2         # floor glide below each upright
BOARD = 1.8           # solid board thickness
RAIL_Z = 2.4          # rail and rung height
FRONT_RAIL_Y = 1.4
BACK_RAIL_Y = 1.2
TIE_X = 1.8           # side rungs are narrower than the uprights
WELD = 0.3            # rails and rungs sink this far into the uprights
SEAT = 0.03           # boards bed this far into their rails (no coincident contact faces)
CLEAR = 0.35          # visible clearance between a board and any upright
BOARD_FRONT_SET = 0.3 # boards stand back from the upright front faces
BASE_RAIL_LOW = 4.0   # floor clearance under the base rails
TOP_SET = 0.4         # top deck surface below the upright tops
BRACE_SET = 0.65      # bracing plane in front of the rear faces
ROD_R = 0.25
BOSS_R = 1.15
BOSS_T = 0.8
TAB_X, TAB_Y, TAB_Z = 0.6, 1.0, 3.6
TAB_BACK_SET = 0.15   # tab rear face in front of the upright rear face
END_MIN = 3.0         # board overhang past the outside of an end upright
END_MAX = 14.0
END_SINGLE = 5.0
EASE_M = 0.0022       # eased board arrises (metres)
FRAME = 'warm_white_powder_coat'
PLATE = 'warm_gray_powder_coat'
GLIDE = 'warm_gray_molded_polymer'
WOOD_SRGB = {'oiled_ash': 'cbab7f', 'smoked_oak': '7f6347'}

# Plank texture (layout of the glTF step: UV layer AUTHORED_UV in metres, divided there by the tile).
AUTHORED_UV = 'authored_m'
PLANK_LEN_M = 0.60
PLANK_WIDE_M = 0.24
PLANK_RISE = 0.92
RING_M = 0.0034
TILE_PX = 1024
END_RING_V = 0.10     # plank row band (m from the plank centre) used for the board ends


# ----------------------------------------------------------------------------- layout
def _levels(h, count, spacing):
    """Board centre heights: base deck, adjustable shelves centred between the decks, top deck."""
    base = BASE_RAIL_LOW + RAIL_Z + BOARD / 2
    top = h - TOP_SET - BOARD / 2
    span = top - base
    pitch = min(float(spacing), span / (count + 1))
    margin = (span - (count - 1) * pitch) / 2
    return base, [base + margin + k * pitch for k in range(count)], top


def frame_lines(w, count, spacing):
    """Frame-line centres (x) and the board overhang past the end uprights.

    Adjacent frame lines stand module_spacing_cm apart; the rest of the width is end overhang,
    kept within END_MIN..END_MAX by adjusting the pitch only when it would fall outside."""
    count = max(1, int(count))
    free = w - POST
    if count == 1:
        end = min(END_SINGLE, max(0.5, (free - 20.0) / 2))
        pitch = free - 2 * end
    else:
        pitch = float(spacing)
        end = (free - count * pitch) / 2
        if end < END_MIN or end > END_MAX:
            end = min(max(end, END_MIN), END_MAX)
            pitch = (free - 2 * end) / count
    lines = [(k - count / 2) * pitch for k in range(count + 1)]
    return lines, end, pitch


def board_plan(xa, xb, notch_l, notch_r, y0, y1, yfn, ybn):
    """Plan grid of one board from xa to xb: cells (x-range, y-range), with the front and back
    cells over an end upright left out (the notches).  notch_l / notch_r are (x0, x1) or None."""
    xs = [xa]
    for nt in (notch_l, notch_r):
        if nt:
            xs += [nt[0], nt[1]]
    xs.append(xb)
    xs = sorted(set(round(v, 6) for v in xs))
    ys = [y0, yfn, ybn, y1]
    notches = [nt for nt in (notch_l, notch_r) if nt]
    cells = []
    for i in range(len(xs) - 1):
        mid = (xs[i] + xs[i + 1]) / 2
        cut = any(nt[0] < mid < nt[1] for nt in notches)
        for j in range(3):
            if cut and j in (0, 2):
                continue
            cells.append((i, j))
    return xs, ys, cells


def prism(xs, ys, cells, z0, z1):
    """Closed, manifold slab over the plan cells (shared grid vertices, outward faces)."""
    idx = {}
    verts = []

    def v(i, j, k):
        key = (i, j, k)
        if key not in idx:
            idx[key] = len(verts)
            verts.append((xs[i], ys[j], (z0, z1)[k]))
        return idx[key]
    have = set(cells)
    faces = []
    for i, j in cells:
        faces.append((v(i, j, 1), v(i + 1, j, 1), v(i + 1, j + 1, 1), v(i, j + 1, 1)))   # top, +Z
        faces.append((v(i, j, 0), v(i, j + 1, 0), v(i + 1, j + 1, 0), v(i + 1, j, 0)))   # bottom, -Z
        if (i, j - 1) not in have:     # -Y side
            faces.append((v(i, j, 0), v(i + 1, j, 0), v(i + 1, j, 1), v(i, j, 1)))
        if (i, j + 1) not in have:     # +Y side
            faces.append((v(i + 1, j + 1, 0), v(i, j + 1, 0), v(i, j + 1, 1), v(i + 1, j + 1, 1)))
        if (i - 1, j) not in have:     # -X side
            faces.append((v(i, j + 1, 0), v(i, j, 0), v(i, j, 1), v(i, j + 1, 1)))
        if (i + 1, j) not in have:     # +X side
            faces.append((v(i + 1, j, 0), v(i + 1, j + 1, 0), v(i + 1, j + 1, 1), v(i + 1, j, 1)))
    return verts, faces


def bays(w, d, count, spacing):
    """Per bay: (x left upright centre, x right upright centre, board x0, board x1, notch l, notch r)."""
    lines, end, pitch = frame_lines(w, count, spacing)
    half = POST / 2
    out = []
    for j, (left, right) in enumerate(zip(lines, lines[1:])):
        first, last = j == 0, j == len(lines) - 2
        x0 = -w / 2 if first else left + half + CLEAR
        x1 = w / 2 if last else right - half - CLEAR
        nl = (left - half - CLEAR, left + half + CLEAR) if first else None
        nr = (right - half - CLEAR, right + half + CLEAR) if last else None
        out.append((left, right, x0, x1, nl, nr))
    return lines, end, pitch, out


# ----------------------------------------------------------------------------- finishes
def plank_tile(seed, n=TILE_PX // 2, su=8, sv=2):
    """One flat-sawn plank block, periodic both ways: shade multipliers (n,n,3) and relief in metres.

    Rows run across the plank, columns along the grain.  Growth rings are level lines of the distance
    to a pith that sinks slowly along the plank: soft cathedral arches near the centre line, straight
    parallel grain towards the edges.  Ash and oak are ring-porous, so the earlywood band of each ring
    is a clearly darker, open-pored stripe.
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
    shade = 1 - .26 * early - .06 * late - .15 * pores + .016 * fibre + .020 * drift
    shade = shade / float(shade.mean())
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0, .30], np.float32)[None, None, :]
    relief = -(18e-6 * np.minimum(early, 1) + 40e-6 * pores)
    return np.clip(shade[:, :, None] - warm, .5, 1.12), relief


def board_finish(ref):
    """A board material for `ref`: its coarse generated grain image replaced by the plank block laid
    2 x 2 and a pore relief through a Normal Map.  A separate datablock named f'{ref}_shelf_board'."""
    import bpy
    import numpy as np
    from .geometry import make_material
    name = f'{ref}_shelf_board'
    if bpy.data.materials.get(name):
        return name
    base = make_material(ref)
    if not base.use_nodes or not any(nd.type == 'TEX_IMAGE' for nd in base.node_tree.nodes):
        return ref
    mat = base.copy(); mat.name = name
    tree = mat.node_tree
    node = next(nd for nd in tree.nodes if nd.type == 'TEX_IMAGE')
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    swatch = WOOD_SRGB.get(ref)
    if swatch:
        tint = [int(swatch[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    else:
        tint = [c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055 for c in base.diffuse_color[:3]]
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')
    shade, relief = plank_tile(seed)
    s = TILE_PX
    tex = np.ones((s, s, 4), np.float32)
    # sRGB tint times shade, written into a byte image (stored sRGB): the figure keeps its contrast.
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
    return name


def material_tile(mat):
    try:
        from interior_engine.export import gltf_materials
        return gltf_materials.tile_size_m(mat)
    except Exception:
        return .25


def grain_uv(mesh, tile, shift):
    """Plank coordinates (metres x tile / plank size) on the final bevelled board: grain along X,
    folded over the long edges so it runs on from the top face; the ends show ring lines that
    run across the board end, parallel to its faces."""
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    cos = [tuple(v.co) for v in mesh.vertices]
    z_top = max(c[2] for c in cos)
    y_mid = (max(c[1] for c in cos) + min(c[1] for c in cos)) / 2
    for poly in mesh.polygons:
        nrm = poly.normal
        facing = max(range(3), key=lambda k: abs(nrm[k]))
        out = 1 if nrm[facing] > 0 else -1
        for i in poly.loop_indices:
            x, y, z = cos[mesh.loops[i].vertex_index]
            folded = z_top - z
            g, w = x, y
            if facing == 0:
                # End grain: growth rings as fine lines parallel to the faces, taken from the
                # straight-grained edge of the plank rather than continuing the top-face lines.
                g, w = y, y_mid + END_RING_V + folded
            elif facing == 1:
                w = y + out * folded
            layer.data[i].uv = (((g + shift[0]) / (2 * PLANK_LEN_M)) * tile,
                                (((w - y_mid) / PLANK_WIDE_M + .5) / 2 + shift[1]) * tile)


# ----------------------------------------------------------------------------- build
def build(n, b):
    import bpy
    from .geometry import FORM_PBR
    if n != 347:
        raise ValueError(n)
    W, D, H = b.dims
    p = b.params
    wood = str(p['front_material_ref'])
    FORM_PBR[FRAME] = {'sRGB': 'e8e3d7', 'roughness': .52}
    FORM_PBR[PLATE] = {'sRGB': 'a39d91', 'roughness': .5}
    FORM_PBR[GLIDE] = {'sRGB': 'a59f95', 'roughness': .6}
    if wood in WOOD_SRGB:
        FORM_PBR[wood] = {'sRGB': WOOD_SRGB[wood], 'roughness': .58 if wood == 'oiled_ash' else .55}
    finish = board_finish(wood)
    tile = material_tile(bpy.data.materials[finish]) if finish in bpy.data.materials else .25

    def N(x, y, z):
        return (x / W, y / D, z / H)

    def box(name, x0, x1, y0, y1, z0, z1, mat, bevel):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        return b.box(name, N((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                     ((x1 - x0) / W, (y1 - y0) / D, (z1 - z0) / H), mat, bevel)

    def rod(name, a, e, r, mat):
        return b.rod(name, N(*a), N(*e), r / min(W, D, H), mat)

    serial = [0]

    def board(name, xs, ys, cells, z0, z1):
        verts, faces = prism(xs, ys, cells, z0, z1)
        ob = b.create(name, [(x / 100, y / 100, z / 100) for x, y, z in verts], faces, finish, recalc=True)
        mod = ob.modifiers.new('eased_edge', 'BEVEL')
        mod.width = EASE_M; mod.segments = 3; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(30)
        mod.harden_normals = True
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        old = ob.data
        keep = old.name
        ob.modifiers.clear(); ob.data = mesh
        bpy.data.meshes.remove(old)
        mesh.name = keep
        serial[0] += 1
        h = hashlib.sha256(f'347-board-{serial[0]}'.encode()).digest()
        grain_uv(mesh, tile, (h[0] / 255 * 2 * PLANK_LEN_M, h[1] / 255 * .5))
        return ob

    cols = int(p['module_count'])
    lines, end, pitch, bay_list = bays(W, D, cols, float(p['module_spacing_cm']))
    half = POST / 2
    yf, yb = -D / 2 + half, D / 2 - half          # upright centre lines, front and back
    base, shelves, top = _levels(H, int(p['shelf_count']), p['shelf_spacing_cm'])
    levels = [('fixed.base_deck', base)] + [('bay.shelf', z) for z in shelves] + [('fixed.top_deck', top)]
    back_rail = (D / 2 - POST + 0.05, D / 2 - POST + 0.05 + BACK_RAIL_Y)
    by0, by1 = -D / 2 + BOARD_FRONT_SET, back_rail[1] + 0.1
    yfn, ybn = -D / 2 + POST + CLEAR, D / 2 - POST - CLEAR

    # Ladder frames: uprights on glides, a side rail (rung) under every board level.
    for x in lines:
        for y in (yf, yb):
            box('upright', x - half, x + half, y - half, y + half, GLIDE_H, H, FRAME, .10)
            b.cyl('floor.glide', N(x, y, (GLIDE_H + 0.1) / 2), (2.2 / W, 2.2 / D, (GLIDE_H + 0.1) / H), GLIDE, 'Z', 20)
        for _, zc in levels:
            z0 = zc - BOARD / 2
            box('side.rail', x - TIE_X / 2, x + TIE_X / 2, yf + half - WELD, yb - half + WELD,
                z0 - RAIL_Z + SEAT, z0 + SEAT, FRAME, .08)

    # Bays: boards, rails, module fixing plates, bracing.
    y_brace = D / 2 - BRACE_SET
    for left, right, x0, x1, nl, nr in bay_list:
        xl, xr = left + half, right - half
        xs, ys, cells = board_plan(x0, x1, nl, nr, by0, by1, yfn, ybn)
        for name, zc in levels:
            z0, z1 = zc - BOARD / 2, zc + BOARD / 2
            board(name, xs, ys, cells, z0, z1)
            r0, r1 = z0 - RAIL_Z + SEAT, z0 + SEAT
            box('shelf.rail', xl - WELD, xr + WELD, yf - FRONT_RAIL_Y / 2, yf + FRONT_RAIL_Y / 2, r0, r1, FRAME, .12)
            box('shelf.rail', xl - WELD, xr + WELD, back_rail[0], back_rail[1], r0, r1, FRAME, .12)
            cx = (left + right) / 2      # module centre: the modules stand at module pitch
            box('module.fixing_plate', cx - 1.5, cx + 1.5, back_rail[0] - 0.35, back_rail[0] + 0.05,
                (r0 + r1) / 2 - 0.8, (r0 + r1) / 2 + 0.8, PLATE, .15)
        # Symmetric X bracing behind the boards, stacked when the bay is tall and narrow.
        lo, hi = base, H - 3.0
        stack = max(1, math.ceil((hi - lo) / (3.5 * (xr - xl))))
        ends = [lo + (hi - lo) * k / stack for k in range(stack + 1)]
        ax, ex = xl + 0.25, xr - 0.25
        for zt in ends:
            for xx, sign in ((xl, 1), (xr, -1)):
                t0 = xx - sign * 0.1
                box('brace.tab', t0, t0 + sign * TAB_X, D / 2 - TAB_BACK_SET - TAB_Y, D / 2 - TAB_BACK_SET,
                    zt - TAB_Z / 2, zt + TAB_Z / 2, FRAME, .10)
        for za, ze in zip(ends, ends[1:]):
            rod('rack.crossbrace', (ax, y_brace, za), (ex, y_brace, ze), ROD_R, FRAME)
            rod('rack.crossbrace', (ex, y_brace, za), (ax, y_brace, ze), ROD_R, FRAME)
            b.cyl('brace.boss', N((ax + ex) / 2, y_brace, (za + ze) / 2), (2 * BOSS_R / W, BOSS_T / D, 2 * BOSS_R / H), FRAME, 'Y', 24)
