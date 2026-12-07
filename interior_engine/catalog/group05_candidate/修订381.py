"""INT-B-381 double-leaf swing gate: timber posts on cast plinths, welded steel leaf frames with
light timber infill boards, pintle hinges, a slide-bolt latch with pull handles and a cane bolt.

Construction (front is local -Y, the gate stands on the floor at z = 0):
* Two square timber posts are set into light cast-concrete plinths (the plinths carry the full
  contract depth and their outer faces are the X extremes) and are capped with hipped,
  powder-coated steel caps.
* Each leaf frame is one welded rectangular-hollow-section frame (stiles, top, middle and bottom
  rail) built as a single closed mesh, so no rail and stile faces overlap (the old recipe's
  overlapping boxes rendered as black squares at every joint). Its depth is panel_thickness_cm.
* Vertical light-timber boards sit in the two frame fields, housed 1 cm into the rails and
  recessed behind both frame faces; nothing projects above the top rail.
* Hinges: a two-knuckle barrel on a pin. The lower knuckle is welded to an angle bracket bolted to
  the inner and front faces of the post; the upper knuckle is welded to a strap bolted to the
  front of the hinge stile.
* Active (right) leaf: a slide bolt on the middle rail shoots into a keeper on the passive leaf,
  and D pull handles are fitted to the front and rear of its meeting stile. Each handle is turned
  work (lathe profiles with many segments): a round grip bar with rounded ends on two stand-off
  pins with domed roses. Passive (left) leaf: a cane (drop) bolt that drops into a ground socket.

Finishes (all generated here as images; nothing is downloaded):
* Leaf frames and post caps: warm white fine-texture powder coat on steel (soft orange peel and
  a fine sand texture in the normal map, a faint pigment speckle), so the frame reads as coated
  steel, not flat PVC, and sits with the light timber as the brief asks.
* Hinge brackets and straps, knuckles, bolt heads, latch plates, keeper and cane-bolt guides:
  hot-dip galvanised steel (fully metallic; zinc spangle crystals with their own tilt and
  brightness, feathered dendrites, faint grain boundaries).
* Pins, slide bolt, cane-bolt rod and the turned pull handles: zinc-plated satin steel.
* Posts and boards: pale oiled ash, one procedurally generated flat-sawn plank (irregular growth
  rings, cathedral figure near the pith, straight grain towards the edges, open earlywood pores,
  slow tone changes). Every infill board is cut from its own place in that plank (board_row):
  straight-grain, edge-figure, off-centre and centred cathedral boards are mixed, never the same
  figure twice in a row, about two in five are turned end for end, and each board has its own
  slight ring spacing and taper. Board coordinates cancel the export step's per-island offset,
  so the picks hold in the GLB. The posts keep the export step's random offset.

Parts of one kind (all boards of a leaf, all bolt heads of a side, ...) are merged into one object
as separate closed islands, which keeps the item at about 26 objects.

All lengths are centimetres in the finished frame. They are mapped back through the stored
contract calibration, so the default fit and the calibrated fit used for edited parameters both
land exactly on the contract box. Hardware keeps real-world sizes when the outline changes.
"""
import hashlib
import math

# -- posts ---------------------------------------------------------------------------------
POST = 12.0          # timber post section along X
POST_INSET_Y = 2.5   # post faces stand in from the plinth's front and rear faces
PLINTH_X = 15.0      # cast plinth along X; its outer face is the X extreme
PLINTH_H = 8.0
CAP_X = 14.4         # hipped post cap
CAP_INSET_Y = 0.6
CAP_H = 4.0
CAP_SKIRT = 2.2      # vertical skirt of the cap, the hip rises above it
CAP_HIP_IN = 3.2     # horizontal run of each hip
# -- leaves --------------------------------------------------------------------------------
HINGE_GAP = 2.5      # post face to hinge stile
MEET_GAP = 1.0       # each meeting stile stands this far from the centre line
LEAF_FOOT = 6.5      # ground clearance under the leaves
LEAF_HEAD = 13.0     # leaf top below the cap top
STILE = 5.5
TOP_RAIL = 5.5
MID_RAIL = 5.0
BOTTOM_RAIL = 8.0
MID_SHARE = .47      # middle-rail centre as a share of the leaf height
BOARD_T = 2.0        # infill board thickness, centred in the frame
BOARD_GAP = 1.6
BOARD_TARGET = 7.5
HOUSING = 1.0        # boards run this far into the rails
# -- hardware ------------------------------------------------------------------------------
KNUCKLE_R = 1.5      # hinge barrel radius
KNUCKLE_HALF = 6.0   # each knuckle's length
PIN_R = .55
PIN_HEAD = .5        # domed-off pin head sitting on the leaf knuckle
EMBED = .05          # a fixing plate sinks this far into the part it is fixed to
GRIP_R = .9          # pull-handle grip bar radius (18 mm bar)
GRIP_END = .42       # radius of the rounded grip ends
ROSE_R = 1.3         # handle rose radius
ROSE_T = .5          # rose projection in front of the stile
TURNED = 40          # segments around turned handle parts

# 'none': no bevel modifier (turned parts carry their own rounded profile).
EASE = {'post': .6, 'plinth': .8, 'cap': .3, 'frame': .35, 'board': .3, 'hardware': .12, 'knuckle': .15, 'none': 0}

# -- timber grain (one generated plank; coordinates follow the glTF step's AUTHORED_UV convention:
# a UV layer of that name in metres, divided there by the material tile) --------------------
AUTHORED_UV = 'authored_m'
PLANK_LEN_M = 1.1    # one plank repeat along the grain (512 px: ~4.7 px per cm along the board)
PLANK_WIDE_M = .24   # one plank repeat across the grain (512 px: ~21 px per cm; a board is ~7.4 cm of it)
PLANK_RISE = .95     # the pith depth rises over this share of the plank and drops back over the rest
RING_M = .0050       # mean growth-ring spacing (widths vary log-normally around it)
TILE_PX = 1024
WOOD_SRGB = (.862, .770, .628)   # pale oiled ash, mean colour of the plank
# Each face direction starts at a different place in the plank (front and back of a board differ).
FACE_SHIFT = {(0, -1): (.13, .19), (0, 1): (.41, .61), (1, -1): (0., 0.), (1, 1): (.29, .37),
              (2, -1): (.71, .53), (2, 1): (.57, .83)}
# Where each infill board is cut from the plank (across = distance of the board centre from the
# pith line as a share of PLANK_WIDE_M): a real gate mixes straight-grain boards, boards with the
# figure running off one edge, off-centre and centred cathedral boards.
FIGURES = (('straight', .34, (.38, .50)), ('edge', .24, (.20, .29)), ('off', .22, (.08, .15)), ('centre', .20, (0., .035)))
CLEAR_U = .05        # plank start kept off the board: the pith low point there draws closed ovals


def board_row(side, field, face, count, length_cm):
    """Deterministic plank picks for one row of boards:
    [(start along, centre across, flipped, along stretch, across stretch)].

    Neighbours never get the same figure, the along start keeps the pith low point (closed oval
    figure) and the steep return off the board wherever the board length allows, and about
    two boards in five are turned end for end, so the cathedral arches do not all point up.
    Each board also gets its own slight scale (a log grows faster or slower, and its taper
    differs), so the arches differ in length and the rings in spacing from board to board."""
    import random
    rnd = random.Random(int.from_bytes(hashlib.sha256(f'381:{side}:{field}:{face}'.encode()).digest()[:8], 'big'))
    picks, last = [], None
    for _ in range(count):
        stretch = rnd.uniform(.88, 1.35)
        ring = rnd.uniform(.9, 1.1)
        span = length_cm / (PLANK_LEN_M * 100 * stretch)
        hi = max(CLEAR_U, PLANK_RISE - CLEAR_U * .4 - span)
        kind = last
        while kind == last:
            r, kind = rnd.random(), FIGURES[-1][0]
            for name, weight, _rng in FIGURES:
                if r < weight:
                    kind = name
                    break
                r -= weight
        lo_c, hi_c = next(f[2] for f in FIGURES if f[0] == kind)
        across = rnd.uniform(lo_c, hi_c) * rnd.choice((-1, 1))
        picks.append((rnd.uniform(CLEAR_U, hi), across, rnd.random() < .4, stretch, ring))
        last = kind
    return picks


# ------------------------------------------------------------------------------ primitives
def _box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def _sorted_box(a, b):
    return tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b))


def _frame_of(p1, p2):
    d = [b - a for a, b in zip(p1, p2)]
    length = math.sqrt(sum(c * c for c in d))
    axis = [c / length for c in d]
    helper = (1, 0, 0) if abs(axis[0]) < .9 else (0, 1, 0)
    u = [axis[1] * helper[2] - axis[2] * helper[1], axis[2] * helper[0] - axis[0] * helper[2], axis[0] * helper[1] - axis[1] * helper[0]]
    ul = math.sqrt(sum(c * c for c in u))
    u = [c / ul for c in u]
    v = [axis[1] * u[2] - axis[2] * u[1], axis[2] * u[0] - axis[0] * u[2], axis[0] * u[1] - axis[1] * u[0]]
    return axis, u, v


def _cylinder(p1, p2, r, seg=24):
    """Closed cylinder between two points (cm)."""
    axis, u, v = _frame_of(p1, p2)
    vs = []
    for end in (p1, p2):
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ca, sa = math.cos(a) * r, math.sin(a) * r
            vs.append(tuple(end[k] + ca * u[k] + sa * v[k] for k in range(3)))
    fs = [tuple(reversed(range(seg))), tuple(range(seg, 2 * seg))]
    fs += [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
    return vs, fs


def _lathe(p1, p2, profile, seg=TURNED):
    """Closed turned solid around the axis p1 -> p2 (cm). `profile` is [(radius, distance from p1)]
    from one pole (radius 0) to the other; every ring has `seg` vertices, each pole one."""
    axis, u, v = _frame_of(p1, p2)
    vs, rings = [], []
    for r, t in profile:
        c = [p1[k] + axis[k] * t for k in range(3)]
        if r <= 1e-9:
            rings.append([len(vs)])
            vs.append(tuple(c))
            continue
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring.append(len(vs))
            vs.append(tuple(c[k] + r * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
        rings.append(ring)
    fs = []
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            face = list(dict.fromkeys([a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]))
            fs.append(tuple(face))
    return vs, fs


def _rounded_bar(p1, p2, r, end, steps=6):
    """Round bar with fully rounded (quarter-round) ends."""
    length = math.dist(p1, p2)
    arc = [(r - end + end * math.sin(math.pi / 2 * i / steps), end - end * math.cos(math.pi / 2 * i / steps)) for i in range(steps + 1)]
    prof = [(0, 0), ((r - end) * .5, 0)] + arc
    prof += [(rr, length - t) for rr, t in reversed(arc)] + [((r - end) * .5, length), (0, length)]
    return _lathe(p1, p2, prof)


def _rose(p1, p2, r, depth, edge=.22, steps=4):
    """Round rose plate from its back (p1, sunk into the stile) towards p2; rounded front edge."""
    # The back ring and its support ring stay inside the stile, so the smooth side shades evenly.
    prof = [(0, 0), (r * .6, 0), (r, 0), (r, .1), (r, depth - edge)]
    prof += [(r - edge + edge * math.cos(math.pi / 2 * i / steps), depth - edge + edge * math.sin(math.pi / 2 * i / steps)) for i in range(1, steps + 1)]
    prof += [(r * .5, depth), (0, depth)]
    return _lathe(p1, p2, prof)


def _sphere(c, r, seg=24, rings=12):
    vs = [(c[0], c[1], c[2] - r)]
    for i in range(1, rings):
        t = math.pi * i / rings
        z, rr = -math.cos(t) * r, math.sin(t) * r
        for j in range(seg):
            a = 2 * math.pi * j / seg
            vs.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + z))
    vs.append((c[0], c[1], c[2] + r))
    top = len(vs) - 1
    fs = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    for i in range(rings - 2):
        a0, a1 = 1 + i * seg, 1 + (i + 1) * seg
        fs += [(a0 + j, a0 + (j + 1) % seg, a1 + (j + 1) % seg, a1 + j) for j in range(seg)]
    last = 1 + (rings - 2) * seg
    fs += [(last + j, last + (j + 1) % seg, top) for j in range(seg)]
    return vs, fs


def _extrude_z(outline, z0, z1):
    # Counter-clockwise outline, so every face of the prism points outwards.
    if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1])) < 0:
        outline = outline[::-1]
    n = len(outline)
    vs = [(x, y, z) for z in (z0, z1) for x, y in outline]
    fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    fs += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return vs, fs


def _grid_frame(xs, zs, holes, y0, y1):
    """Closed welded frame in the XZ plane: a grid of cells minus the open `holes`, extruded in Y.

    Vertices are shared, so the frame is one manifold solid without internal faces."""
    nx = len(xs)
    vs = [(x, y, z) for y in (y0, y1) for z in zs for x in xs]
    back = len(xs) * len(zs)
    at = lambda i, j: j * nx + i
    fs, edges = [], {}
    for j in range(len(zs) - 1):
        for i in range(nx - 1):
            if (i, j) in holes:
                continue
            quad = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
            fs.append(quad)
            fs.append(tuple(back + q for q in reversed(quad)))
            for a, c in zip(quad, quad[1:] + quad[:1]):
                edges[(a, c)] = edges.get((a, c), 0) + 1
    for (a, c), count in edges.items():
        if (c, a) not in edges:
            # Boundary edge of the front face: the side wall runs the opposite way round.
            fs.append((c, a, back + a, back + c))
    return vs, fs


def _hip_cap(xc, hx, hy, z0, zs, z1, run):
    vs = []
    for z, ix, iy in ((z0, hx, hy), (zs, hx, hy), (z1, hx - run, hy - run)):
        vs += [(xc - ix, -iy, z), (xc + ix, -iy, z), (xc + ix, iy, z), (xc - ix, iy, z)]
    fs = [(3, 2, 1, 0), (8, 9, 10, 11)]
    for tier in (0, 4):
        fs += [(tier + k, tier + (k + 1) % 4, tier + 4 + (k + 1) % 4, tier + 4 + k) for k in range(4)]
    return vs, fs


# ------------------------------------------------------------------------------ layout
def layout(dims, thickness):
    """All parts in centimetres: (group, verts, faces, finish, ease key, smooth, bevel angle).

    Parts that share a group become one object (separate closed islands in one mesh)."""
    w, d, h = dims
    t = thickness
    parts = []

    def add(group, mesh, finish, ease, smooth=False, angle=30):
        parts.append((group, mesh[0], mesh[1], finish, ease, smooth, angle))

    def box(group, a, b, finish, ease):
        add(group, _box(*_sorted_box(a, b)), finish, ease)

    xc = w / 2 - PLINTH_X / 2
    x_post = xc - POST / 2                    # inner face of the post
    post_y = d / 2 - POST_INSET_Y
    leaf_x0, leaf_x1 = MEET_GAP, x_post - HINGE_GAP
    zb, zt = LEAF_FOOT, h - LEAF_HEAD
    zm = zb + MID_SHARE * (zt - zb)
    front = -t / 2

    for s, side in ((-1, 'left'), (1, 'right')):
        X = lambda x: s * x
        # Post, plinth and cap.
        box(f'{side} post plinth', (X(xc - PLINTH_X / 2), -d / 2, 0), (X(xc + PLINTH_X / 2), d / 2, PLINTH_H), 'concrete', 'plinth')
        box(f'{side} timber post', (X(xc - POST / 2), -post_y, PLINTH_H - 1.0), (X(xc + POST / 2), post_y, h - CAP_H + .5), 'timber', 'post')
        add(f'{side} post cap', _hip_cap(X(xc), CAP_X / 2, d / 2 - CAP_INSET_Y, h - CAP_H, h - CAP_H + CAP_SKIRT, h, CAP_HIP_IN), 'frame', 'cap', angle=20)

        # Leaf frame: one welded frame with two open fields.
        xs = sorted(X(x) for x in (leaf_x0, leaf_x0 + STILE, leaf_x1 - STILE, leaf_x1))
        zs = [zb, zb + BOTTOM_RAIL, zm - MID_RAIL / 2, zm + MID_RAIL / 2, zt - TOP_RAIL, zt]
        add(f'{side} leaf frame', _grid_frame(xs, zs, {(1, 1), (1, 3)}, -t / 2, t / 2), 'frame', 'frame')

        # Infill boards, the same columns in both fields.
        inner = (leaf_x1 - STILE) - (leaf_x0 + STILE)
        count = max(4, round((inner - BOARD_GAP) / (BOARD_TARGET + BOARD_GAP)))
        bw = (inner - (count + 1) * BOARD_GAP) / count
        for field, (z0, z1) in enumerate(((zs[1], zs[2]), (zs[3], zs[4]))):
            for k in range(count):
                a = leaf_x0 + STILE + BOARD_GAP + k * (bw + BOARD_GAP)
                box(f'{side} infill boards', (X(a), -BOARD_T / 2, z0 - HOUSING), (X(a + bw), BOARD_T / 2, z1 + HOUSING), 'timber', 'board')

        # Hinges.
        # Hinge axis: in front of the leaf face, close to the post; the post knuckle is welded to the
        # bracket leg on the post's inner face (it overlaps that leg by 0.3 cm).
        px, py = x_post - 1.7, front - .1 - KNUCKLE_R
        for zc in (zb + 15.0, zt - 15.0):
            add(f'{side} hinge knuckles', _cylinder((X(px), py, zc - KNUCKLE_HALF), (X(px), py, zc - .15), KNUCKLE_R), 'hardware', 'knuckle', True)
            add(f'{side} hinge knuckles', _cylinder((X(px), py, zc + .15), (X(px), py, zc + KNUCKLE_HALF), KNUCKLE_R), 'hardware', 'knuckle', True)
            add(f'{side} hinge pins', _cylinder((X(px), py, zc - KNUCKLE_HALF + .5), (X(px), py, zc + KNUCKLE_HALF + .1), PIN_R, 16), 'pin', 'hardware', True)
            add(f'{side} hinge pins', _cylinder((X(px), py, zc + KNUCKLE_HALF - .05), (X(px), py, zc + KNUCKLE_HALF + PIN_HEAD), KNUCKLE_R + .05, 24), 'pin', 'hardware', True)
            # Angle bracket around the post's inner front corner; the post knuckle is welded to it.
            outline = [(x_post - .5, py + 2.6), (x_post + EMBED, py + 2.6), (x_post + EMBED, -post_y + EMBED),
                       (x_post + 6.5, -post_y + EMBED), (x_post + 6.5, -post_y - .5), (x_post - .5, -post_y - .5)]
            outline = [(X(x), y) for x, y in outline]
            if s < 0:
                outline.reverse()
            add(f'{side} hinge brackets', _extrude_z(outline, zc - 9.0, zc - .4), 'hardware', 'hardware')
            for j, zz in enumerate((zc - 7.0, zc - 2.4)):
                add(f'{side} hinge bolts', _cylinder((X(x_post + 3.6), -post_y - .45, zz), (X(x_post + 3.6), -post_y - .95, zz), .7, 16), 'hardware', 'hardware', True)
            add(f'{side} hinge bolts', _cylinder((X(x_post - .45), py - 1.6, zc - 7.6), (X(x_post - .95), py - 1.6, zc - 7.6), .6, 16), 'hardware', 'hardware', True)
            # Strap from the leaf knuckle across the front of the hinge stile.
            box(f'{side} hinge brackets', (X(px), front - .5, zc + .7), (X(leaf_x1 - STILE + .6), front + EMBED, zc + 4.7), 'hardware', 'hardware')
            for j, xx in enumerate((leaf_x1 - 1.6, leaf_x1 - 4.0)):
                add(f'{side} hinge bolts', _cylinder((X(xx), front - .45, zc + 2.7), (X(xx), front - .85, zc + 2.7), .5, 16), 'hardware', 'hardware', True)

    # Slide-bolt latch on the active (right) leaf's middle rail, keeper on the passive leaf.
    yb = front - 1.3
    box('latch plates', (MEET_GAP + .6, front - .4, zm - 1.9), (13.0, front + EMBED, zm + 1.9), 'hardware', 'hardware')
    for j, (a, c) in enumerate(((2.2, 4.2), (9.6, 11.6))):
        box('latch plates', (a, front - 2.2, zm - 1.25), (c, front - .35, zm + 1.25), 'hardware', 'hardware')
    add('latch bolt', _cylinder((-5.0, yb, zm), (12.4, yb, zm), .6, 28), 'pin', 'hardware', True)
    add('latch knob', _cylinder((7.0, yb, zm), (7.0, yb - 2.8, zm), .42, 20), 'hardware', 'hardware', True)
    add('latch knob', _sphere((7.0, yb - 3.2, zm), .8), 'hardware', 'hardware', True)
    box('latch plates', (-6.0, front - 2.4, zm - 1.5), (-MEET_GAP - .7, front + .06, zm + 1.5), 'hardware', 'hardware')

    # D pull handles on both faces of the active leaf's meeting stile: turned roses, stand-off pins
    # and a round grip bar with rounded ends (no bevel modifier: the profiles carry the rounding).
    hx = MEET_GAP + STILE / 2
    for face, sign in (('front', -1), ('rear', 1)):
        skin = sign * t / 2
        out = skin + sign * 4.2
        for j, zz in enumerate((zm + 11.0, zm + 27.0)):
            add(f'{face} pull handle', _rose((hx, skin - sign * .08, zz), (hx, skin + sign * ROSE_T, zz), ROSE_R, ROSE_T + .08), 'pin', 'none', True)
            add(f'{face} pull handle', _cylinder((hx, skin + sign * .2, zz), (hx, out, zz), .55, 32), 'pin', 'none', True)
        add(f'{face} pull handle', _rounded_bar((hx, out, zm + 9.0), (hx, out, zm + 29.0), GRIP_R, GRIP_END), 'pin', 'none', True)

    # Cane bolt on the passive (left) leaf, dropping into a ground socket.
    cx, cy = -(MEET_GAP + STILE / 2), front - 1.3
    for j, zz in enumerate((zb + 4.0, zb + 24.0)):
        box('cane bolt guides', (cx - 1.25, front - 2.2, zz - 1.1), (cx + 1.25, front + .07, zz + 1.1), 'hardware', 'hardware')
    add('cane bolt rod', _cylinder((cx, cy, .4), (cx, cy, zb + 30.4), .65, 20), 'pin', 'hardware', True)
    add('cane bolt fittings', _cylinder((cx, cy, zb + 30.0), (cx, cy - 3.0, zb + 30.0), .45, 20), 'hardware', 'hardware', True)
    add('cane bolt fittings', _sphere((cx, cy - 3.4, zb + 30.0), .75), 'hardware', 'hardware', True)
    add('cane bolt fittings', _cylinder((cx, cy, 0.0), (cx, cy, .9), 2.0, 32), 'hardware', 'hardware', True)
    return parts


# ------------------------------------------------------------------------------ timber plank
def plank_tile(seed, n=TILE_PX // 2, su=8, sv=2):
    """One flat-sawn ash plank, periodic both ways: shade multipliers (n, n, 3) and relief in metres (n, n).

    Rows run across the plank (PLANK_WIDE_M), columns along the grain (PLANK_LEN_M). Growth rings are
    level lines of the distance to a pith that sinks slowly along the plank: soft cathedral arches
    near the centre line, straight grain towards the edges. Ring widths are irregular (log-normal),
    the earlywood band of each ring is darker and open-pored (ash is ring-porous), and the tone drifts
    slowly across the plank, so boards cut from different places differ. The fine detail is
    super-sampled and box-filtered, so no line is thinner than a texel (no aliasing, no moire)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    wide = PLANK_WIDE_M
    nu, nv = n * su, n * sv
    u = (np.arange(nu, dtype=np.float32) + .5) / nu
    v = (np.arange(nv, dtype=np.float32) + .5) / nv - .5
    uu, vv = u[None, :], v[:, None]
    ph = rng.uniform(0, tau, 20)

    def smooth(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    g = np.where(u < PLANK_RISE, u / PLANK_RISE, .5 * (1 + np.cos(math.pi * (u - PLANK_RISE) / (1 - PLANK_RISE))))
    k = np.fft.rfftfreq(nu, 1 / nu)
    g = np.fft.irfft(np.fft.rfft(g) * np.exp(-.5 * (tau * k * .014) ** 2), nu).astype(np.float32)
    dd = .018 + .046 * g + .0010 * np.sin(tau * 3 * u + ph[0]) + .0004 * np.sin(tau * 7 * u + ph[1])
    centre = .006 * np.sin(tau * u + ph[2]) + .0018 * np.sin(tau * 3 * u + ph[3])
    a = np.abs(vv * wide - centre[None, :] * (1 - smooth(np.abs(vv) * wide, .04, .09)))
    wobble = (.0011 * np.sin(tau * 2 * uu + 1.7 * np.sin(tau * vv + ph[4]) + ph[5])
              + .0005 * np.sin(tau * (5 * uu + 2 * vv) + ph[6]) + .00025 * np.sin(tau * (11 * uu - 3 * vv) + ph[7]))
    wobble = wobble * smooth(a, 0, .012)
    edge = smooth(a, .045, .095)
    deep = dd[None, :] * (1 - edge) + float(dd.mean()) * edge
    q = np.sqrt((a + wobble) ** 2 + deep ** 2) / RING_M + .6 * np.sin(tau * vv + ph[8]) + .3 * np.sin(tau * 2 * vv + ph[9])
    rings = 120
    width = rng.lognormal(0, .42, rings)
    width /= width.mean()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.65, 1.15, rings).astype(np.float32)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx].astype(np.float32)) / width[idx].astype(np.float32)
    early = np.exp(-into / .22) * depth[idx]
    late = np.exp(-(1 - into) / .12)

    def streaks(prob, length):
        hit = (rng.random((nv, nu), dtype=np.float32) < prob).astype(np.float32)
        hit = np.maximum(hit, np.roll(hit, 1, axis=0))
        run = np.cumsum(np.concatenate([hit[:, -length:], hit], axis=1), axis=1)
        return np.minimum(run[:, length:] - run[:, :-length], 1.0)
    pores = streaks(.0010 + .014 * np.minimum(early, 1), 20) + .6 * streaks(.0003 + .0035 * np.minimum(early, 1), 44)

    def box(x):
        return x.reshape(n, sv, n, su).mean(axis=(1, 3))
    early, late, pores = box(early), box(late), box(np.minimum(pores, 1.4))
    m = 16
    coarse = rng.standard_normal((n, n // m)).astype(np.float32)
    t = np.arange(m, dtype=np.float32) / m
    t = t * t * (3 - 2 * t)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(t, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    uu, vv = uu[:, su // 2::su], vv[sv // 2::sv, :]
    drift = (.55 * np.sin(tau * (uu + .3 * np.sin(tau * vv + ph[10])) + ph[11]) + .45 * np.sin(tau * (2 * vv + uu) + ph[12])
             + .35 * np.sin(tau * (3 * vv - 2 * uu) + ph[13]))
    # Slow tone change across the plank: boards taken from different places differ a little.
    tone = .040 * np.sin(tau * vv + ph[14]) + .025 * np.sin(tau * 2 * vv + ph[15]) + .015 * np.sin(tau * 3 * vv + ph[16])
    shade = 1 - .22 * early - .05 * late - .07 * pores + .010 * fibre + .018 * drift + tone
    shade = shade / float(shade.mean())
    warm = (1 - shade)[:, :, None] * np.array([-.20, 0, .45], np.float32)[None, None, :]
    relief = -(16e-6 * np.minimum(early, 1) + 34e-6 * pores)
    return np.clip(shade[:, :, None] - warm, .5, 1.12), relief


# ------------------------------------------------------------------------------ finishes
IMAGE_TILE_M = .25    # export tile of an image-only material (gltf_materials.tile_size_m)
FRAME_SRGB = (.878, .851, .800)   # warm white powder coat (leaf frames and post caps)
ZINC_SRGB = (.690, .712, .712)    # hot-dip galvanised zinc, slightly blue-grey


def _bands(rng, n, metres_per_px):
    """Periodic band-limited noise fields (unit deviation) with features of a given size (m)."""
    import numpy as np
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.rfftfreq(n)[None, :]

    def band(size_m):
        size = size_m / metres_per_px
        spec = np.fft.rfft2(rng.standard_normal((n, n))) * np.exp(-2 * (fx * fx + fy * fy) * size * size)
        field = np.fft.irfft2(spec, s=(n, n)).astype(np.float32)
        return field / float(field.std())
    return band


def _slope_normal(height, metres_per_px):
    import numpy as np
    sx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) / (2 * metres_per_px)
    sy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) / (2 * metres_per_px)
    normal = np.stack([-sx, -sy, np.ones_like(sx)], axis=2)
    return normal / np.linalg.norm(normal, axis=2, keepdims=True)


def _rms_slope(field, metres_per_px):
    import numpy as np
    sx = (np.roll(field, -1, axis=1) - np.roll(field, 1, axis=1)) / (2 * metres_per_px)
    sy = (np.roll(field, -1, axis=0) - np.roll(field, 1, axis=0)) / (2 * metres_per_px)
    return float(np.sqrt((sx * sx + sy * sy).mean()))


def powder_tile(seed, n=TILE_PX // 2, half_m=IMAGE_TILE_M / 2):
    """Fine-texture powder coat, half a tile, periodic: sRGB colour (n, n, 3) and normals (n, n, 3).

    A soft orange peel (~4 mm undulation, ~1.7 deg slope) under a fine sand texture (~0.7 mm,
    ~3.5 deg), a faint speckle of the pigment and very soft cloudiness of the spray coat."""
    import numpy as np
    rng = np.random.default_rng(seed)
    mpp = half_m / n
    band = _bands(rng, n, mpp)
    peel, sand = band(.004), band(.0007)
    height = peel * (.030 / _rms_slope(peel, mpp)) + sand * (.062 / _rms_slope(sand, mpp))
    shade = 1 + .016 * band(.0005) + .007 * band(.02) - .010 * np.clip(sand, 0, None)
    colour = np.clip(np.array(FRAME_SRGB, np.float32)[None, None, :] * shade[:, :, None], 0, 1)
    return colour, _slope_normal(height, mpp)


def spangle_tile(seed, n=TILE_PX // 2, half_m=IMAGE_TILE_M / 2, cell_m=.009):
    """Hot-dip galvanised zinc, half a tile, periodic: sRGB colour and normals.

    Zinc crystals (spangles, ~9 mm) are facets with their own slight tilt and brightness, with
    thin darker grain boundaries and a faint fern-like texture inside each crystal."""
    import numpy as np
    rng = np.random.default_rng(seed)
    mpp = half_m / n
    count = max(8, int(round((half_m / cell_m) ** 2)))
    pts = rng.random((count, 2)).astype(np.float32)
    y, x = (np.mgrid[:n, :n].astype(np.float32) + .5) / n
    best = np.full((n, n), np.inf, np.float32)
    second = np.full((n, n), np.inf, np.float32)
    idx = np.zeros((n, n), np.int32)
    for i, (px, py) in enumerate(pts):
        dx = (x - px + .5) % 1 - .5
        dy = (y - py + .5) % 1 - .5
        dist = dx * dx + dy * dy
        closer = dist < best
        second = np.where(closer, best, np.minimum(second, dist))
        idx = np.where(closer, i, idx)
        best = np.where(closer, dist, best)
    edge_px = (np.sqrt(second) - np.sqrt(best)) * n * .5      # half gap to the neighbour cell, px
    bright = 1 + .028 * rng.standard_normal(count).astype(np.float32)
    tilt = .022 * np.sqrt(rng.random(count)).astype(np.float32)
    turn = rng.uniform(0, 2 * math.pi, count).astype(np.float32)
    band = _bands(rng, n, mpp)
    # Feathery dendrites: fine streaks along each crystal's own growth direction.
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.rfftfreq(n)[None, :]

    def streak(long_px, short_px):
        spec = np.fft.rfft2(rng.standard_normal((n, n))) * np.exp(-2 * ((fx * long_px) ** 2 + (fy * short_px) ** 2))
        field = np.fft.irfft2(spec, s=(n, n)).astype(np.float32)
        return field / float(field.std())
    along_x, along_y = streak(9, 1.2), streak(1.2, 9).astype(np.float32)
    c2 = np.cos(turn[idx]) ** 2
    feather = c2 * along_x + (1 - c2) * along_y
    boundary = np.exp(-(edge_px / .9) ** 2)
    shade = bright[idx] * (1 + .022 * feather + .012 * band(.0004)) * (1 - .035 * boundary) * (1 + .02 * band(.03))
    colour = np.clip(np.array(ZINC_SRGB, np.float32)[None, None, :] * shade[:, :, None], 0, 1)
    tx = tilt[idx] * np.cos(turn[idx]) + .010 * feather
    ty = tilt[idx] * np.sin(turn[idx]) + .010 * band(.0005)
    normal = np.stack([tx, ty, np.ones_like(tx)], axis=2)
    return colour, normal / np.linalg.norm(normal, axis=2, keepdims=True)


def _image_material(name, colour, normal, metallic, roughness):
    """Material from half-tile sRGB colour and normal images, tiled 2 x 2 (the export step's
    seamless crossfade then changes nothing)."""
    import bpy
    import numpy as np
    s = TILE_PX
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(colour, (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    node = tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    if normal is not None:
        tex[:, :, :3] = np.tile(normal * .5 + .5, (2, 2, 1))
        bump = bpy.data.images.new('Relief_' + name, width=s, height=s, alpha=False, is_data=True)
        bump.colorspace_settings.name = 'Non-Color'
        bump.pixels.foreach_set(tex.ravel())
        bump.pack()
        relief_node = tree.nodes.new('ShaderNodeTexImage')
        relief_node.image = bump
        normal_node = tree.nodes.new('ShaderNodeNormalMap')
        tree.links.new(relief_node.outputs['Color'], normal_node.inputs['Color'])
        tree.links.new(normal_node.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    mean = colour.reshape(-1, 3).mean(axis=0).tolist()
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in mean]
    mat.diffuse_color, mat.roughness = (*lin, 1), roughness
    return mat.name


def _concrete(name):
    """Light cast concrete plinth: plain matte colour (a speckle texture would not show at this
    size and would cost an export bake)."""
    import bpy
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    lin = [int('c9c5b9'[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in lin]
    p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Roughness'].default_value = .86
    mat.diffuse_color = (*lin, 1)
    return mat.name


def _timber(name, roughness=.52):
    """Pale oiled ash: the generated plank as a colour image and a pore/earlywood normal image.

    Both images hold the plank twice in each direction, so the export step's seamless crossfade
    (which blends each tile with itself rolled by half a tile) changes nothing and leaves no ghost
    lines. The images are sampled through the AUTHORED_UV layer that build() writes on every
    timber face."""
    import bpy
    import numpy as np
    existing = bpy.data.materials.get(name)
    if existing:
        return existing.name
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')
    shade, relief = plank_tile(seed)
    s = TILE_PX
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(np.array(WOOD_SRGB, np.float32)[None, None, :] * shade, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + name, width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    half = s // 2
    du, dv = PLANK_LEN_M / half, PLANK_WIDE_M / half
    slope_u = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * du)
    slope_v = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dv)
    normal = np.stack([-slope_u, -slope_v, np.ones_like(slope_u)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    tex[:, :, :3] = np.tile(normal * .5 + .5, (2, 2, 1))
    bump = bpy.data.images.new('Relief_' + name, width=s, height=s, alpha=False, is_data=True)
    bump.colorspace_settings.name = 'Non-Color'
    bump.pixels.foreach_set(tex.ravel())
    bump.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(nd for nd in tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    colour = tree.nodes.new('ShaderNodeTexImage')
    colour.image = img
    tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    relief_node = tree.nodes.new('ShaderNodeTexImage')
    relief_node.image = bump
    normal_node = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(relief_node.outputs['Color'], normal_node.inputs['Color'])
    tree.links.new(normal_node.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value = 0
    shader.inputs['Roughness'].default_value = roughness
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in WOOD_SRGB]
    mat.diffuse_color, mat.roughness = (*lin, 1), roughness
    return mat.name


def _steel(name):
    """Zinc-plated (bright galvanised) steel for pins, bolts and the turned pull handles: plain,
    fully metallic, satin."""
    import bpy
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (.53, .54, .53, 1)
    p.inputs['Metallic'].default_value = 1
    p.inputs['Roughness'].default_value = .30
    mat.diffuse_color = (.53, .54, .53, 1)
    return mat.name


def _seed(name):
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')


def finishes(b):
    """Warm white powder-coated steel frames and caps, pale oiled ash posts and boards, hot-dip
    galvanised hinges, plates and guides, zinc-plated pins, bolts and handles, cast plinths."""
    frame = 'warm_white_powder_coat'
    zinc = 'hot_dip_galvanised_steel'
    return {
        'frame': _image_material(frame, *powder_tile(_seed(frame)), metallic=0, roughness=.50),
        'hardware': _image_material(zinc, *spangle_tile(_seed(zinc)), metallic=1, roughness=.42),
        'timber': _timber('pale_oiled_ash'),
        'concrete': _concrete('light_cast_concrete'),
        'pin': _steel('satin_galvanised_steel'),
    }


# ------------------------------------------------------------------------------ grain coordinates
def _export_tile(material):
    try:
        from interior_engine.export import gltf_materials
        return gltf_materials.tile_size_m(material)
    except Exception:
        return .25


def grain_uv(mesh, scale, shift, tile):
    """Plank coordinates (AUTHORED_UV, metres x tile) on every face of a timber part.

    The grain runs along Z (posts and boards are vertical). Across the grain each face uses its own
    horizontal coordinate, and every face direction starts at a different place in the plank. The
    export step adds a different offset for every island (board), so no two boards match."""
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    cos = [tuple(v.co[k] * scale[k] + shift[k] for k in range(3)) for v in mesh.vertices]
    for poly in mesh.polygons:
        nrm = poly.normal
        facing = max(range(3), key=lambda k: abs(nrm[k]))
        out = 1 if nrm[facing] > 0 else -1
        su, sv = FACE_SHIFT[(facing, out)]
        for i in poly.loop_indices:
            x, y, z = cos[mesh.loops[i].vertex_index]
            if facing == 2:          # end grain (housed in the rails or under caps)
                along, across = x, y
            else:
                along, across = z, (y if facing == 0 else x)
            layer.data[i].uv = ((along / (2 * PLANK_LEN_M) + su * .5) * tile,
                                (across / (2 * PLANK_WIDE_M) + sv * .5) * tile)


def _island_roots(mesh):
    """Lowest vertex index of each vertex's connected island (the export step's own rule)."""
    parent = list(range(len(mesh.vertices)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in mesh.edges:
        a, c = find(e.vertices[0]), find(e.vertices[1])
        if a != c:
            parent[max(a, c)] = min(a, c)
    return [find(i) for i in range(len(mesh.vertices))]


def _export_offset(name, rank):
    """The per-island texture offset (in tiles) the glTF step adds; the board coordinates subtract
    it, so every board shows exactly the part of the plank picked for it."""
    try:
        from interior_engine.export import gltf_materials
        return gltf_materials._offset(f'{name}:{rank}')
    except Exception:
        h = hashlib.sha256(f'{name}:{rank}'.encode('utf-8')).digest()
        return h[0] / 255 * 2, h[1] / 255 * 2


def board_uv(ob, scale, shift, tile, side, split_z):
    """Plank coordinates for the infill boards of one leaf: each board (island) is cut from its own
    place in the plank (board_row), separately for its front and its back face."""
    mesh = ob.data
    layer = mesh.uv_layers.get(AUTHORED_UV) or mesh.uv_layers.new(name=AUTHORED_UV)
    cos = [tuple(v.co[k] * scale[k] + shift[k] for k in range(3)) for v in mesh.vertices]
    roots = _island_roots(mesh)
    box = {}
    for i, r in enumerate(roots):
        lo, hi = box.setdefault(r, ([1e9] * 3, [-1e9] * 3))
        for k in range(3):
            lo[k] = min(lo[k], cos[i][k])
            hi[k] = max(hi[k], cos[i][k])
    rank = {r: j for j, r in enumerate(sorted(box))}
    rows = {}
    for r, (lo, hi) in box.items():
        field = 0 if (lo[2] + hi[2]) / 2 < split_z else 1
        rows.setdefault(field, []).append(r)
    pick = {}
    for field, members in rows.items():
        members.sort(key=lambda r: abs(box[r][0][0] + box[r][1][0]))   # from the meeting stile outwards
        length = max(box[r][1][2] - box[r][0][2] for r in members) * 100
        for face in ('front', 'back'):
            for r, choice in zip(members, board_row(side, field, face, len(members), length)):
                pick[(r, face)] = choice
    offset = {r: _export_offset(ob.name, rank[r]) for r in box}
    for poly in mesh.polygons:
        nrm = poly.normal
        facing = max(range(3), key=lambda k: abs(nrm[k]))
        out = 1 if nrm[facing] > 0 else -1
        r = roots[mesh.loops[poly.loop_indices[0]].vertex_index]
        lo, hi = box[r]
        xc = (lo[0] + hi[0]) / 2
        face = 'back' if facing == 1 and out > 0 else 'front'
        start, centre, flip, stretch, ring = pick[(r, face)]
        ou, ov = offset[r]
        for i in poly.loop_indices:
            x, y, z = cos[mesh.loops[i].vertex_index]
            along = hi[2] - z if flip else z - lo[2]
            if face == 'back':
                across = xc - x
            elif facing == 0:            # long edge: the front's grain carries round the corner
                across = x - xc + out * (y - lo[1])
            else:
                across = x - xc
            u = (start + along / (PLANK_LEN_M * stretch)) / 2
            v = (centre + across / (PLANK_WIDE_M * ring) + .5) / 2
            layer.data[i].uv = ((u - ou) * tile, (v - ov) * tile)


# ------------------------------------------------------------------------------ build
def fit_of(n, dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    from .runtime import definition
    ref = definition(n)['calibration']
    return list(ref['fit_scale']), [r * d / 100 for r, d in zip(ref['fit_offset_relative'], dims)]


def groups(parts):
    """Merge the parts of each group into one mesh; returns {(group, finish, ease, smooth, angle): (verts, faces)}."""
    merged = {}
    for group, verts, faces, finish, ease, smooth, angle in parts:
        vs, fs = merged.setdefault((group, finish, ease, smooth, angle), ([], []))
        base = len(vs)
        vs.extend(verts)
        fs.extend(tuple(base + i for i in f) for f in faces)
    names = [k[0] for k in merged]
    assert len(names) == len(set(names)), 'one finish and edge treatment per group'
    return merged


def build(n, b):
    import bpy
    w, d, h = b.dims
    thickness = float(b.params.get('panel_thickness_cm', 4.0))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda p: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(p))
    mats = finishes(b)
    timber = []
    for (name, finish, ease, smooth, angle), (verts, faces) in groups(layout((w, d, h), thickness)).items():
        ob = b.create(name, [to_m(v) for v in verts], faces, mats[finish], smooth=smooth, recalc=True)
        if smooth:
            # Round parts: smooth sides, flat end discs (the only n-gons), so the caps do not shade
            # like domes.
            for poly in ob.data.polygons:
                if len(poly.vertices) > 4:
                    poly.use_smooth = False
        if not EASE[ease]:
            continue
        mod = ob.modifiers.new('edge_softening', 'BEVEL')
        mod.width = EASE[ease] / 100
        mod.segments = 3 if EASE[ease] >= .25 else 2
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(angle)
        # Hardened normals keep flat faces flat; on round parts they would show the facets.
        mod.harden_normals = not smooth
        if finish == 'timber':
            timber.append(ob)
    if timber:
        # Freeze the eased edges of the timber parts now, so the grain coordinates are written on
        # the final faces (the runtime keeps every data layer when it freezes the rest).
        tile = _export_tile(bpy.data.materials[mats['timber']])
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        zb, zt = LEAF_FOOT, h - LEAF_HEAD
        split_z = (zb + MID_SHARE * (zt - zb)) / 100
        for ob in timber:
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
            ob.modifiers.clear()
            ob.data = mesh
            if 'infill boards' in ob.name:
                board_uv(ob, scale, shift, tile, ob.name.split()[0], split_z)
            else:
                grain_uv(mesh, scale, shift, tile)
