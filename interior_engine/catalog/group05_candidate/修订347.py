"""模块化落地搁架：暖白粉末涂装方管梯形框架、实木层板、背面 X 形拉杆。

Construction (all lengths in centimetres; the runtime fits the contract box with scale 1 because
the outer faces of the end uprights, the uprights' front/back faces, the floor glides and the
upright tops are exactly the contract extents):

* Every frame line (the two ends and each joint between modules) is a ladder: a front and a back
  square tube upright standing on a moulded floor glide, tied front-to-back at the base and at the
  top by side ties that are narrower than the tubes (no coplanar faces) and welded into them.
* In every bay each board rests on a front and a back rail that run between the uprights and are
  welded into their inner faces. Boards stop short of the uprights by a 1 mm shadow gap, sit 3 mm
  behind the upright front faces and end in front of the bracing plane, so nothing passes through
  a board.
* Boards bed 0.3 mm into their rails, so no board face lies exactly on a rail face.
* Board UVs are re-projected after building (apply): the grain runs along every board's length on
  the top, bottom and long edges with a repeat longer than a bay, and each board gets its own grain
  offset so neighbouring boards do not show the same figure.
* Board count per bay = shelf_count adjustable shelves (可调层板) + two fixed boards: the base deck
  and the top deck that closes the frame. The adjustable shelves keep the shelf_spacing_cm pitch
  and sit centred between the fixed decks (the pitch shrinks evenly only when the count would not
  fit the height).
* Each bay is braced by a symmetric X of two thin rods that cross in a ring boss and end in welded
  tabs on the back uprights. The rods lie in a plane behind the boards' rear edges and behind the
  rails. Steep bays get stacked Xs so the rods never cross at a narrow angle.
* module_spacing_cm keeps its original meaning: the module joint uprights of a three-module unit
  stand at the contracted pitch, and each module's fixing plate on the rear rails sits at its
  module centre. The original feasibility check is kept unchanged.
"""
import math

POST = 2.6            # square tube uprights
GLIDE_H = 1.2         # floor glide below each upright
BOARD = 1.8           # solid board thickness
RAIL_Z = 2.4          # rail and tie height
FRONT_RAIL_Y = 1.4
BACK_RAIL_Y = 1.2
TIE_X = 1.8           # side ties are narrower than the uprights
WELD = 0.3            # rails and ties sink this far into the uprights
SEAT = 0.03           # boards bed this far into their rails (no coincident contact faces)
GAP = 0.1             # shadow gap between a board end and the upright face
BOARD_FRONT_SET = 0.3 # boards stand back from the upright front faces
BASE_RAIL_LOW = 4.0   # floor clearance under the base rails
TOP_SET = 0.4         # top deck surface below the upright tops
BRACE_SET = 0.65      # bracing plane in front of the rear faces
ROD_R = 0.25
BOSS_R = 1.15
BOSS_T = 0.8
TAB_X, TAB_Y, TAB_Z = 0.6, 1.0, 3.6
TAB_BACK_SET = 0.15   # tab rear face in front of the upright rear face
FRAME = 'warm_white_powder_coat'
PLATE = 'warm_gray_powder_coat'
GLIDE = 'warm_gray_molded_polymer'


def _levels(h, count, spacing):
    """Board centre heights: base deck, adjustable shelves centred between the decks, top deck."""
    base = BASE_RAIL_LOW + RAIL_Z + BOARD / 2
    top = h - TOP_SET - BOARD / 2
    span = top - base
    pitch = min(float(spacing), span / (count + 1))
    margin = (span - (count - 1) * pitch) / 2
    return base, [base + margin + k * pitch for k in range(count)], top


def build(n, b):
    from .geometry import FORM_PBR
    if n != 347:
        raise ValueError(n)
    W, D, H = b.dims
    p = b.params
    wood = str(p['front_material_ref'])
    FORM_PBR[FRAME] = {'sRGB': 'e8e3d7', 'roughness': .52}
    FORM_PBR[PLATE] = {'sRGB': 'a39d91', 'roughness': .5}
    FORM_PBR[GLIDE] = {'sRGB': 'a59f95', 'roughness': .6}
    if wood == 'oiled_ash':
        # Oiled ash: a pale honey tone rather than a whitewashed board.
        FORM_PBR[wood] = {'sRGB': 'ccb085', 'roughness': .58}

    def N(x, y, z):
        return (x / W, y / D, z / H)

    def box(name, x0, x1, y0, y1, z0, z1, mat, bevel):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        return b.box(name, N((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                     ((x1 - x0) / W, (y1 - y0) / D, (z1 - z0) / H), mat, bevel)

    def rod(name, a, e, r, mat):
        return b.rod(name, N(*a), N(*e), r / min(W, D, H), mat)

    cols = int(p['module_count']); pitch = float(p['module_spacing_cm'])
    centres = [(j - (cols - 1) / 2) * pitch for j in range(cols)]
    # Original feasibility rule and joint pitch (uprights of the original 3 cm section).
    joints = [(j - cols / 2) * pitch for j in range(1, cols)]
    check = [-(W - 3) / 2] + joints + [(W - 3) / 2]
    if any(right - left < 5 or not left - 0.75 <= c <= right + 0.75 for left, right, c in zip(check, check[1:], centres)):
        raise ValueError('module fixing points exceed available frame width')
    posts = [-(W - POST) / 2] + joints + [(W - POST) / 2]
    half = POST / 2
    yf, yb = -D / 2 + half, D / 2 - half          # upright centre lines, front and back
    base, shelves, top = _levels(H, int(p['shelf_count']), p['shelf_spacing_cm'])

    # Ladder frames.
    for x in posts:
        for y in (yf, yb):
            box('upright', x - half, x + half, y - half, y + half, GLIDE_H, H, FRAME, .10)
            b.cyl('floor.glide', N(x, y, (GLIDE_H + 0.1) / 2), (2.2 / W, 2.2 / D, (GLIDE_H + 0.1) / H), GLIDE, 'Z', 20)
        for zc in (base, top):
            z1 = zc - BOARD / 2
            box('side.tie', x - TIE_X / 2, x + TIE_X / 2, yf + half - WELD, yb - half + WELD, z1 - RAIL_Z, z1, FRAME, .12)

    # Bays: rails, boards, module fixing plates, bracing.
    y_brace = D / 2 - BRACE_SET
    back_rail = (D / 2 - half * 2 + 0.05, D / 2 - half * 2 + 0.05 + BACK_RAIL_Y)
    board_y = (-D / 2 + BOARD_FRONT_SET, back_rail[1] + 0.1)
    levels = [('fixed.base_deck', base)] + [('bay.shelf', z) for z in shelves] + [('fixed.top_deck', top)]
    for j, (left, right) in enumerate(zip(posts, posts[1:])):
        xl, xr = left + half, right - half
        for name, zc in levels:
            z0, z1 = zc - BOARD / 2, zc + BOARD / 2
            box(name, xl + GAP, xr - GAP, board_y[0], board_y[1], z0, z1, wood, .12)
            r0, r1 = z0 - RAIL_Z + SEAT, z0 + SEAT
            box('shelf.rail', xl - WELD, xr + WELD, yf - FRONT_RAIL_Y / 2, yf + FRONT_RAIL_Y / 2, r0, r1, FRAME, .12)
            box('shelf.rail', xl - WELD, xr + WELD, back_rail[0], back_rail[1], r0, r1, FRAME, .12)
            for c in centres:
                if left - 0.75 <= c <= right + 0.75:
                    cx = min(max(c, xl + 2.5), xr - 2.5)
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


GRAIN_STRETCH = 0.35  # along-length UV scale: the texture repeat becomes ~71 cm instead of 25 cm


def apply(b):
    """Re-project the board UVs: grain along X on top/bottom/long edges, per-board grain offsets."""
    k = 0
    for ob in b.objects:
        if not ob.name.startswith(('bay.shelf', 'fixed.')):
            continue
        me = ob.data
        uv = me.uv_layers.get('UVMap') or me.uv_layers.active
        if uv is None:
            continue
        k += 1
        ou, ov = (k * 0.6180339) % 1.0, (k * 0.3819660) % 1.0
        for poly in me.polygons:
            nrm = poly.normal
            axis = max(range(3), key=lambda j: abs(nrm[j]))
            for li in poly.loop_indices:
                x, y, z = me.vertices[me.loops[li].vertex_index].co
                if axis == 0:      # board ends: banding lines run front to back
                    u, v = y * 4 * GRAIN_STRETCH, z * 4
                elif axis == 1:    # long edges: grain continues along the length
                    u, v = x * 4 * GRAIN_STRETCH, z * 4
                else:              # top and bottom faces
                    u, v = x * 4 * GRAIN_STRETCH, y * 4
                uv.data[li].uv = (u + ou, v + ov)
        me.update()
