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
  and D pull handles are fitted to the front and rear of its meeting stile. Passive (left) leaf:
  a cane (drop) bolt that drops into a ground socket.

Materials stay within the contract: the leaf frames and caps use the contract's alternative
warm_gray_powder_coat, the hardware its default graphite_powder_coat. Both are matte powder-coat
paint; the large frame also carries a fine orange-peel normal.
Pins and bolts are satin galvanised steel. The posts and boards are a pale oiled timber with grain
along each board (generated from the shared procedural oak, re-tinted). Everything is procedural;
no image or model is downloaded.

Parts of one kind (all boards of a leaf, all bolt heads of a side, ...) are merged into one object
as separate closed islands, which keeps the item at about 26 objects.

All lengths are centimetres in the finished frame. They are mapped back through the stored
contract calibration, so the default fit and the calibrated fit used for edited parameters both
land exactly on the contract box. Hardware keeps real-world sizes when the outline changes.
"""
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

EASE = {'post': .6, 'plinth': .8, 'cap': .3, 'frame': .35, 'board': .3, 'hardware': .12, 'knuckle': .15}


# ------------------------------------------------------------------------------ primitives
def _box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def _sorted_box(a, b):
    return tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b))


def _cylinder(p1, p2, r, seg=24):
    """Closed cylinder between two points (cm)."""
    d = [b - a for a, b in zip(p1, p2)]
    length = math.sqrt(sum(c * c for c in d))
    axis = [c / length for c in d]
    helper = (1, 0, 0) if abs(axis[0]) < .9 else (0, 1, 0)
    u = [axis[1] * helper[2] - axis[2] * helper[1], axis[2] * helper[0] - axis[0] * helper[2], axis[0] * helper[1] - axis[1] * helper[0]]
    ul = math.sqrt(sum(c * c for c in u))
    u = [c / ul for c in u]
    v = [axis[1] * u[2] - axis[2] * u[1], axis[2] * u[0] - axis[0] * u[2], axis[0] * u[1] - axis[1] * u[0]]
    vs = []
    for end in (p1, p2):
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ca, sa = math.cos(a) * r, math.sin(a) * r
            vs.append(tuple(end[k] + ca * u[k] + sa * v[k] for k in range(3)))
    fs = [tuple(reversed(range(seg))), tuple(range(seg, 2 * seg))]
    fs += [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
    return vs, fs


def _sphere(c, r, seg=16, rings=8):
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
    add('latch bolt', _cylinder((-5.0, yb, zm), (12.4, yb, zm), .6, 20), 'pin', 'hardware', True)
    add('latch knob', _cylinder((7.0, yb, zm), (7.0, yb - 2.8, zm), .42, 16), 'hardware', 'hardware', True)
    add('latch knob', _sphere((7.0, yb - 3.2, zm), .8), 'hardware', 'hardware', True)
    box('latch plates', (-6.0, front - 2.4, zm - 1.5), (-MEET_GAP - .7, front + .06, zm + 1.5), 'hardware', 'hardware')

    # D pull handles on both faces of the active leaf's meeting stile.
    hx = MEET_GAP + STILE / 2
    for face, sign in (('front', -1), ('rear', 1)):
        skin = sign * t / 2
        out = skin + sign * 4.2
        for j, zz in enumerate((zm + 11.0, zm + 27.0)):
            add(f'{face} pull handle', _cylinder((hx, skin - sign * .08, zz), (hx, skin + sign * .45, zz), 1.3, 20), 'hardware', 'hardware', True)
            add(f'{face} pull handle', _cylinder((hx, skin - sign * .1, zz), (hx, out, zz), .55, 16), 'hardware', 'hardware', True)
        add(f'{face} pull handle', _cylinder((hx, out, zm + 9.0), (hx, out, zm + 29.0), .9, 20), 'hardware', 'hardware', True)

    # Cane bolt on the passive (left) leaf, dropping into a ground socket.
    cx, cy = -(MEET_GAP + STILE / 2), front - 1.3
    for j, zz in enumerate((zb + 4.0, zb + 24.0)):
        box('cane bolt guides', (cx - 1.25, front - 2.2, zz - 1.1), (cx + 1.25, front + .07, zz + 1.1), 'hardware', 'hardware')
    add('cane bolt rod', _cylinder((cx, cy, .4), (cx, cy, zb + 30.4), .65, 16), 'pin', 'hardware', True)
    add('cane bolt fittings', _cylinder((cx, cy, zb + 30.0), (cx, cy - 3.0, zb + 30.0), .45, 16), 'hardware', 'hardware', True)
    add('cane bolt fittings', _sphere((cx, cy - 3.4, zb + 30.0), .75), 'hardware', 'hardware', True)
    add('cane bolt fittings', _cylinder((cx, cy, 0.0), (cx, cy, .9), 2.0, 24), 'hardware', 'hardware', True)
    return parts


# ------------------------------------------------------------------------------ finishes
def _paint(name, hexcode, roughness, mottle=0, peel=None):
    """Powder-coat paint: optionally a fine orange-peel normal and a faint large-scale tonal mottle.

    Each procedural input costs one Cycles bake at export, so small parts stay plain."""
    import bpy
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    lin = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in lin]
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    if peel:
        # The first noise sets the export bake tile (gltf_materials.tile_size_m): ~0.46 m here.
        peel_noise = nt.nodes.new('ShaderNodeTexNoise')
        peel_noise.inputs['Scale'].default_value = 650
        peel_noise.inputs['Detail'].default_value = 2
        nt.links.new(geo.outputs['Position'], peel_noise.inputs['Vector'])
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .14
        bump.inputs['Distance'].default_value = peel
        nt.links.new(peel_noise.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    if mottle:
        cloud = nt.nodes.new('ShaderNodeTexNoise')
        cloud.inputs['Scale'].default_value = 9
        cloud.inputs['Detail'].default_value = 3
        nt.links.new(geo.outputs['Position'], cloud.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = .3
        ramp.color_ramp.elements[0].color = (*[c * (1 - mottle) for c in lin], 1)
        ramp.color_ramp.elements[1].position = .7
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + mottle)) for c in lin], 1)
        nt.links.new(cloud.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    else:
        p.inputs['Base Color'].default_value = (*lin, 1)
    p.inputs['Metallic'].default_value = 0
    p.inputs['Roughness'].default_value = roughness
    mat.diffuse_color = (*lin, 1)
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


def _timber(name, desired='#D6BE99', roughness=.52):
    """Pale oiled timber: the shared procedural oak (grain along each part's long axis), re-tinted."""
    import bpy
    from interior_engine.materials import pbr
    mat = pbr.create('oak').copy()
    mat.name = name
    tint, original = pbr.rgba(desired), pbr.rgba('#C99B68')
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    socket = shader.inputs['Base Color']
    old = socket.links[0].from_socket
    scale = mat.node_tree.nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = tuple(a / b for a, b in zip(tint[:3], original[:3]))
    mat.node_tree.links.new(old, scale.inputs[0])
    mat.node_tree.links.new(scale.outputs['Vector'], socket)
    shader.inputs['Roughness'].default_value = roughness
    mat.diffuse_color, mat.roughness = tint, roughness
    return mat.name


def _steel(name):
    import bpy
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (.50, .50, .48, 1)
    p.inputs['Metallic'].default_value = 1
    p.inputs['Roughness'].default_value = .34
    mat.diffuse_color = (.50, .50, .48, 1)
    return mat.name


def finishes(b):
    frame_key = str(b.layout.get('material', {}).get('alternative') or 'warm_gray_powder_coat')
    hardware_key = str(b.layout.get('material', {}).get('proposed_default') or 'graphite_powder_coat')
    from .geometry import PALETTE
    return {
        'frame': _paint(frame_key, PALETTE.get(frame_key, 'a09b8f'), .46, peel=.000035),
        'hardware': _paint(hardware_key, PALETTE.get(hardware_key, '4e5354'), .40),
        'timber': _timber('pale_oiled_ash'),
        'concrete': _concrete('light_cast_concrete'),
        'pin': _steel('satin_galvanised_steel'),
    }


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
    w, d, h = b.dims
    thickness = float(b.params.get('panel_thickness_cm', 4.0))
    scale, shift = fit_of(n, b.dims)
    to_m = lambda p: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(p))
    mats = finishes(b)
    for (name, finish, ease, smooth, angle), (verts, faces) in groups(layout((w, d, h), thickness)).items():
        ob = b.create(name, [to_m(v) for v in verts], faces, mats[finish], smooth=smooth, recalc=True)
        if smooth:
            # Round parts: smooth sides, flat end discs (the only n-gons), so the caps do not shade
            # like domes.
            for poly in ob.data.polygons:
                if len(poly.vertices) > 4:
                    poly.use_smooth = False
        mod = ob.modifiers.new('edge_softening', 'BEVEL')
        mod.width = EASE[ease] / 100
        mod.segments = 3 if EASE[ease] >= .25 else 2
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(angle)
        # Hardened normals keep flat faces flat; on round parts they would show the facets.
        mod.harden_normals = not smooth
