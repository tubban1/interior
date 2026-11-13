"""Shared helpers for the decor families books, plant and vase (private module: the registry skips
names starting with "_", so it registers nothing).

- mesh_object(): one mesh child from (cm) vertex / face lists, several materials by face index.
- add_leaf(): procedural leaf blade (outline function, midrib fold, progressive droop) appended to
  vertex / face lists, so a whole plant's foliage is ONE mesh object ("leaves").
- add_sweep(): tapered round stem / twig / cord along a polyline (parallel-transport frames).
- vessel_profile(): turned (r, z) section with a REAL wall thickness (outside up, lip, inside down)
  and a recessed foot ring; feed it to lamp.lathe().
- decor_meta(): metadata.decor (plan footprint + decor-group count, visual_standard section D).

All inputs are centimetres; Blender vertices are metres. Variation uses random.Random(seed) only,
so the same parameters always produce the same geometry.
"""
import math, random
import bpy
from mathutils import Vector
from interior_engine.catalog.modeling import attach, bounds
from interior_engine.materials.pbr import create

GOLDEN = math.radians(137.508)
BLADE_T = 0.04   # leaf blade thickness (cm)


def rng(seed, salt):
    """Deterministic generator per (seed, salt); never touches the global random state."""
    return random.Random(int(seed) * 1000003 + salt)


def mesh_object(parent, part, verts, faces, mats, face_mats=None, smooth=True, bevel_mm=0):
    me = bpy.data.meshes.new(part)
    me.from_pydata([(x / 100, y / 100, z / 100) for x, y, z in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob)
    attach(ob, parent, part)
    for m in mats:
        me.materials.append(create(m))
    if face_mats:
        for poly, i in zip(me.polygons, face_mats):
            poly.material_index = i
    for poly in me.polygons:
        poly.use_smooth = smooth
    if bevel_mm:
        bv = ob.modifiers.new("real_edge_radius", "BEVEL"); bv.width = bevel_mm / 1000; bv.segments = 2
        bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
        ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    return ob


# ------------------------------------------------------------------ leaves
SHAPES = {
    "ovate": lambda u: math.sin(math.pi * u ** 0.72) ** 0.85,
    "obovate": lambda u: math.sin(math.pi * u ** 1.45) ** 0.75,      # fiddle-leaf: widest near the tip
    "oblong": lambda u: math.sin(math.pi * u) ** 0.42,               # strelitzia paddle
    "sword": lambda u: min(1.0, u * 7) ** 0.5 * (1 - u) ** 0.45,     # sansevieria
    "lanceolate": lambda u: math.sin(math.pi * u ** 0.9) ** 1.2,
    "heart": lambda u: math.sin(math.pi * (0.16 + 0.84 * u) ** 0.85) ** 0.8,  # pothos: lobed base
    "round": lambda u: math.sin(math.pi * u) ** 0.65,                # eucalyptus coin leaf
    "petal": lambda u: math.sin(math.pi * u ** 0.6) ** 0.7,
}


def add_leaf(V, F, FM, mat, base, yaw, pitch, length, width, shape="ovate", droop=0.4, fold=0.25,
             nu=10, nv=3, roll=0.0, twist=0.0, wave=0.0, waves=2.5, wave_phase=0.0):
    """Leaf blade from `base` (cm). yaw: plan direction; pitch: elevation of the blade at its base;
    droop: total downward bend (radians) accumulated to the tip; fold: V-depth of the midrib as a
    fraction of the half width (positive = cupped up). Appends to V/F and per-face material FM.
    twist: extra roll (radians) accumulated base -> tip; wave: margin ripple amplitude as a fraction
    of the half width (waves = ripples along the blade). Both default 0 (unchanged geometry)."""
    w_of = SHAPES[shape]
    cy, sy = math.cos(yaw), math.sin(yaw)
    side = Vector((-sy, cy, 0))
    rows = []; nrms = []
    c = Vector((0.0, 0.0))  # (along-plan, up) centreline in the leaf's vertical plane
    for i in range(nu + 1):
        u = i / nu
        ang = pitch - droop * u ** 1.4
        if i:
            c = c + Vector((math.cos(ang), math.sin(ang))) * (length / nu)
        n2 = Vector((-math.sin(ang), math.cos(ang)))   # blade normal in the vertical plane
        nrms.append(Vector((cy * n2.x, sy * n2.x, n2.y)))
        wu = w_of(u)
        if wu < .015:
            # zero-width row (pointed tip / base): ONE vertex, so no zero-area quads with
            # undefined smooth normals (they render as black specks in EEVEE / Cycles)
            p = Vector(base) + Vector((cy * c.x, sy * c.x, c.y))
            rows.append([len(V)]); V.append((p.x, p.y, p.z))
            continue
        half = wu * width / 2
        row = []
        rl = roll + twist * u
        for j in range(-nv, nv + 1):
            v = j / nv
            off_side = v * half * math.cos(rl)
            lift = fold * abs(v) * half + v * half * math.sin(rl)
            if wave:
                side_ph = wave_phase + (1.7 if v > 0 else 0.0)
                lift += wave * half * abs(v) ** 1.5 * math.sin(2 * math.pi * waves * u + side_ph) * math.sin(math.pi * u)
            along = c.x + n2.x * lift
            up = c.y + n2.y * lift
            p = Vector(base) + Vector((cy * along, sy * along, up)) + side * off_side
            row.append(len(V)); V.append((p.x, p.y, p.z))
        rows.append(row)
    # back layer 0.4 mm below the upper surface: both sides of the blade get outward normals
    # (no reliance on double-sided materials in Blender or glTF viewers)
    back = []
    for row, nr in zip(rows, nrms):
        br = []
        for vi in row:
            q = Vector(V[vi]) - nr * BLADE_T
            br.append(len(V)); V.append((q.x, q.y, q.z))
        back.append(br)

    def quads(rs, flip):
        for a, b in zip(rs, rs[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            for k in range(2 * nv):
                if len(a) == 1:
                    f = (a[0], b[k], b[k + 1])
                elif len(b) == 1:
                    f = (a[k], b[0], a[k + 1])
                else:
                    f = (a[k], b[k], b[k + 1], a[k + 1])   # side x along -> upper-surface normal
                F.append(tuple(reversed(f)) if flip else f); FM.append(mat)
    quads(rows, False)
    quads(back, True)
    last = rows[-1]
    return Vector(V[last[len(last) // 2]])


# ------------------------------------------------------------------ stems
def add_sweep(V, F, FM, mat, pts, radii, sides=6, cap=True):
    """Round tube along pts (cm) with per-point radius (cm), parallel-transported frames."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    tang = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        tang.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    ref = Vector((1, 0, 0)) if abs(tang[0].x) < .9 else Vector((0, 1, 0))
    nrm = tang[0].cross(ref).normalized()
    rings = []
    for i in range(n):
        if i:
            nrm = (nrm - tang[i] * nrm.dot(tang[i]))
            nrm = nrm.normalized() if nrm.length > 1e-9 else tang[i].orthogonal().normalized()
        bi = tang[i].cross(nrm)
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            p = pts[i] + (nrm * math.cos(a) + bi * math.sin(a)) * radii[i]
            ring.append(len(V)); V.append((p.x, p.y, p.z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            F.append((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k])); FM.append(mat)
    if cap:
        for ring, p, flip in ((rings[0], pts[0], True), (rings[-1], pts[-1], False)):
            c = len(V); V.append((p.x, p.y, p.z))
            for k in range(sides):
                f = (ring[k], ring[(k + 1) % sides], c)
                F.append(tuple(reversed(f)) if flip else f); FM.append(mat)


def curve_pts(p0, direction, length, bend, n=8, bend_axis=None):
    """Gently arching polyline: starts along `direction`, bends by `bend` radians (towards -Z by
    default, i.e. gravity) over its length."""
    d = Vector(direction).normalized()
    horiz = Vector((d.x, d.y, 0))
    horiz = horiz.normalized() if horiz.length > 1e-6 else Vector((1, 0, 0))
    elev = math.asin(max(-1, min(1, d.z)))
    pts = [Vector(p0)]
    for i in range(1, n + 1):
        u = i / n
        e = elev - bend * u ** 1.3
        step = (horiz * math.cos(e) + Vector((0, 0, math.sin(e)))) * (length / n)
        pts.append(pts[-1] + step)
    return pts


# ------------------------------------------------------------------ vessels
def vessel_profile(outer, wall, floor_t, foot_recess=0.25, foot_ring=0.7):
    """Closed lathe section with real wall thickness. outer: (r, z) list from the base edge up to
    the lip (z increasing). Returns bottom centre -> recessed foot -> outside -> rounded lip ->
    inside -> inner floor centre (counter-clockwise: outward normals outside, inward inside)."""
    rb = outer[0][0]
    prof = [(0, foot_recess), (max(.1, rb - foot_ring - .3), foot_recess), (rb - foot_ring, 0), (rb - .25, 0)]
    prof += list(outer)
    r_lip, z_lip = outer[-1]
    lip = []
    for k in range(1, 6):
        a = math.pi * k / 6
        lip.append((r_lip - wall / 2 + wall / 2 * math.cos(a), z_lip + wall / 2 * math.sin(a)))
    prof += lip
    inner = []
    for r, z in reversed(outer[:-1]):
        # QA34 (candle/tealight votive, 192 opposed corner normals at z=0.971 cm): the floor fillet
        # below starts at floor_t + .3, so an inside-wall point at or below that height made the
        # section step back UP (0.971 -> 1.0 cm), folding a 0.29 mm reversed sliver into the wall.
        # Profiles with no inside point in (floor_t+.2, floor_t+.3] are unchanged.
        if z <= floor_t + .3 + 1e-6:
            break
        inner.append((max(.15, r - wall), z))
    prof += [(max(.15, r_lip - wall), z_lip)] + inner
    last_r = inner[-1][0] if inner else max(.15, r_lip - wall)
    prof += [(last_r, floor_t + .3), (max(.1, last_r - .3), floor_t), (0, floor_t)]
    return prof


def bisque_foot(ob, prof, zmax=.6, material="ceramic_bisque"):
    """2026-11-11 P2: give a lathed ceramic an unglazed foot. Faces from profile segments that lie
    entirely at z <= zmax (foot ring, recessed underside and a ~6 mm heel band) get raw bisque.
    Relies on lathe() emitting `seg` faces per profile segment, in order (no pole-pole segments)."""
    from interior_engine.materials.pbr import create
    pairs = [(a, b) for a, b in zip(prof, prof[1:]) if not (a[0] < 1e-4 and b[0] < 1e-4)]
    polys = ob.data.polygons
    if not pairs or len(polys) % len(pairs):
        return ob
    seg = len(polys) // len(pairs)
    slot = len(ob.data.materials); ob.data.materials.append(create(material))
    for k, (a, b) in enumerate(pairs):
        if max(a[1], b[1]) <= zmax:
            for f in range(k * seg, (k + 1) * seg):
                polys[f].material_index = slot
    return ob


GLAZED = ("ceramic", "ceramic_sage", "ceramic_charcoal")


def decor_meta(o, category, shape, host, groups=1, base_part=None):
    """metadata.decor from the measured instance (call last in the generator).
    footprint = what physically occupies the host surface (the pot / vessel base when base_part is
    given, else the whole item); canopy_cm = full plan extent incl. leaves / stems (visual cover)."""
    b = bounds(o)
    cw, cd = b["size"][0], b["size"][1]
    w, d = cw, cd
    if base_part:
        # match "<root>__<part>" even when Blender suffixed duplicates (".001") in multi-item scenes
        # root may itself be suffixed ("tableware_glass.001__glass"): compare the part after "__"
        ch = next(c for c in o.children if c.name.rsplit("__", 1)[-1].split(".")[0] == base_part)
        bb = bounds(ch); w, d = bb["size"][0], bb["size"][1]
    area = math.pi * (max(w, d) / 2) ** 2 if shape == "round" else w * d
    return {"category": category, "footprint_cm": [round(w, 2), round(d, 2)],
            "footprint_area_cm2": round(area, 1), "footprint_shape": shape, "groups": groups,
            "host_surface": host, "canopy_cm": [round(cw, 2), round(cd, 2)]}
