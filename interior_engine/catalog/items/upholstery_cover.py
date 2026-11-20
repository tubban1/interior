"""A fitted, freestanding slipcover on a conventional armchair.

2026-11-18 repair r11 (review: skirt was four loose slabs with gaps and an open slot at the back,
the back panel stopped short of seat and arms, seam piping stuck out as floating sticks, cushions
floated with mismatched sizes, flat colour, no legs). Rebuilt as one tailored body:
- one continuous covered base (all four sides closed) with a box skirt band at the hem and a
  welt round its top, standing on four short walnut bun feet that peek below the hem;
- two rolled arms and a full-width back that all sit ON the base deck and overlap each other at
  the rear corners (no gaps), each arm front framed by a welt panel seam;
- a seat cushion that fills the space between the arms and runs back to the backrest, and a
  loose back cushion resting on the seat cushion against the backrest;
- all piping is a closed welt loop lying on a flat cover face (half embedded), never a free rod;
- the textile is a Form-local variant of the chosen fabric with stronger weave contrast / bump.
2026-11-19 r15: arms and outside back run down into a dressmaker skirt (no exposed base box),
rolled arms with welted scroll fronts, rounded-shoulder back, welts on real boxing seams,
heathered hopsack-scale weave (see armchair()).
2026-11-19 r19: scroll fronts are one piece with the arms (no proud plates); back front welt
starts where it leaves the arm roll; full-size back cushion; loose flared dressmaker skirt with
soft folds and a free hem; seat tucked short of the arms; slubbed matte linen.
2026-11-20 r22: straight clean hems tucked inside a flush skirt, stock woven fabric, rounder
shoulders + bigger back cushion, turned walnut feet (see armchair()).
Front = -Y, x centred, floor z = 0.
"""
import math
from interior_engine.catalog.modeling import root, cube, soft, line, tapered_leg, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items.tableware import material_variant, use_material

WELT = 4.5          # piping radius, mm
WELT_TONE = {"fabric_clay": ("#7C6553", "#9A8470"), "linen_oat": ("#BBA684", "#D2C2A3")}


def _rrect(c, hu, hv, r, axes, fixed, n=6):
    """Closed rounded rectangle (centre c=(u, v), half sizes hu, hv, corner radius r) in the plane
    spanned by world axes `axes` (e.g. (0, 1) = XY) at world coordinate `fixed` on the third axis.
    Last point repeats the first, so modeling.line() builds a welded cyclic welt."""
    r = min(r, hu * .9, hv * .9)
    pts = []
    for cu, cv, a0 in ((hu - r, hv - r, 0), (-(hu - r), hv - r, 90), (-(hu - r), -(hv - r), 180), (hu - r, -(hv - r), 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((c[0] + cu + r * math.cos(a), c[1] + cv + r * math.sin(a)))
    pts.append(pts[0])
    third = 3 - axes[0] - axes[1]
    out = []
    for u, v in pts:
        q = [0.0, 0.0, 0.0]; q[axes[0]] = u; q[axes[1]] = v; q[third] = fixed
        out.append(tuple(q))
    return out


def _fabric_r22(textile):
    """r22 clean woven cloth: the stock fabric graph (as on the published armchair / sofas) with
    no slub or heather noise; only the thread pitch is opened up (x0.5, ~1 cm hopsack) and the
    bump deepened a little so the even weave still reads at catalog viewing distance."""
    import bpy
    key = "slipcover_r22_" + textile
    fresh = bpy.data.materials.get("Interior/" + key) is None
    m = material_variant(textile, key, rough=.86, bump_strength=.6, bump_distance=.0004)
    if fresh:
        for n in m.node_tree.nodes:
            if n.type == "TEX_WAVE":
                n.inputs["Scale"].default_value *= .5
    return m


def _fabric_r26(textile):
    """r26 heathered linen (review: the r22 opened-up weave read as a fine mechanical grid / moire
    on every large panel). The stock thread weave stays at its real sub-mm pitch and is only
    lightly weighted into the colour; most of the colour variation comes from fine heather flecks
    (~3 mm, mixed light/dark yarn) and faint short weft slubs, so the cloth reads as an even
    heathered linen with no regular grid at catalog distance."""
    import bpy
    key = "slipcover_r26_" + textile
    fresh = bpy.data.materials.get("Interior/" + key) is None
    m = material_variant(textile, key, rough=.88, bump_strength=.22)
    if fresh:
        ns, lk = m.node_tree.nodes, m.node_tree.links
        cr = next((n for n in ns if n.type == "VALTORGB"), None)
        geo = next((n for n in ns if n.type == "NEW_GEOMETRY"), None)
        if cr is not None and geo is not None and cr.inputs["Fac"].links:
            src = cr.inputs["Fac"].links[0].from_socket

            def fine(stretch, scale, lo, hi, detail):
                v = ns.new("ShaderNodeVectorMath")
                v.operation = "MULTIPLY"
                v.inputs[1].default_value = stretch
                lk.new(geo.outputs["Position"], v.inputs[0])
                nz = ns.new("ShaderNodeTexNoise")
                nz.inputs["Scale"].default_value = scale
                nz.inputs["Detail"].default_value = detail
                nz.inputs["Roughness"].default_value = .5
                lk.new(v.outputs["Vector"], nz.inputs["Vector"])
                mr = ns.new("ShaderNodeMapRange")
                mr.inputs["From Min"].default_value = lo
                mr.inputs["From Max"].default_value = hi
                mr.clamp = True
                lk.new(nz.outputs["Fac"], mr.inputs["Value"])
                return mr.outputs["Result"]

            fleck = fine((1.0, 1.0, 1.0), 320.0, .34, .66, 2.0)    # heather flecks ~3 mm
            slub = fine((1.0, 6.0, 6.0), 60.0, .52, .70, 2.0)      # faint weft slubs ~1.7 cm
            a = ns.new("ShaderNodeMath")
            a.operation = "MULTIPLY_ADD"
            lk.new(src, a.inputs[0])
            a.inputs[1].default_value = .16
            a.inputs[2].default_value = .22
            b = ns.new("ShaderNodeMath")
            b.operation = "MULTIPLY_ADD"
            lk.new(fleck, b.inputs[0])
            b.inputs[1].default_value = .30
            lk.new(a.outputs[0], b.inputs[2])
            e = ns.new("ShaderNodeMath")
            e.operation = "MULTIPLY_ADD"
            lk.new(slub, e.inputs[0])
            e.inputs[1].default_value = .10
            lk.new(b.outputs[0], e.inputs[2])
            lk.new(e.outputs[0], cr.inputs["Fac"])
    return m


def _welt_material(piping):
    """Tonal welt cord (r17): the piping choice stays visible but is muted toward a tailored tone
    (clay -> deep cocoa-taupe, oat -> self-tone oat) instead of a bright salmon outline."""
    return material_variant(piping, "slipcover_welt_r20_" + piping, ramp=WELT_TONE.get(piping), bump_strength=.25)


def _prism(o, part, prof, y0, y1, mat, round_cm, axis="y"):
    """Convex profile (cm, closed, no repeated point) extruded from y0 to y1; every cap edge and
    90-degree long edge is rounded by round_cm (arc facets stay below the 30 deg bevel limit).
    axis "y": prof is (x, z); axis "x": prof is (y, z) and y0/y1 are the x limits."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    n = len(prof)
    if axis == "x":
        verts = [(y0 / 100, u / 100, z / 100) for u, z in prof] + [(y1 / 100, u / 100, z / 100) for u, z in prof]
    else:
        verts = [(x / 100, y0 / 100, z / 100) for x, z in prof] + [(x / 100, y1 / 100, z / 100) for x, z in prof]
    faces = [list(range(n)), [n + i for i in range(n)]]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    me = bpy.data.meshes.new(part)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(part, me)
    bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    b = ob.modifiers.new("soft_corner_seams", "BEVEL")
    b.width = round_cm / 100
    b.segments = 6
    b.limit_method = "ANGLE"
    ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    return ob


def _arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _arm_profile(xi, xo, zb, ztop, grow=0.0, taper=0.0):
    """Right-arm front-view outline: straight inner side, outer side tapering in by `taper` toward
    the hem, under a full rolled top."""
    r = (xo - xi) / 2
    cx, cz = (xi + xo) / 2, ztop - r
    return [(xi - grow, zb), (xo - taper + grow, zb)] + _arc(cx, cz, r + grow, 0, 180, 18)


def _back_profile(xb, zb, h, rs, inset=0.0, taper=0.0):
    """Front-view outline of the outside back with rounded shoulders of radius rs; the sides taper
    in by `taper` toward the hem."""
    return ([(-xb + taper + inset, zb), (xb - taper - inset, zb)] + _arc(xb - rs, h - rs, rs - inset, 0, 90, 10)
            + _arc(-xb + rs, h - rs, rs - inset, 90, 180, 10))


def _skirt(o, part, along, fixed, out, a0, a1, z0, z1, flare, amp, folds, mat, t_cm=.6):
    """Loose dressmaker skirt panel (r19): a cloth sheet t_cm thick hanging from z1 (tucked into
    the body) to a free hem at z0. Its top lies in the plane `fixed` on the axis across `along`;
    toward the hem it flares out by `flare` (direction `out` = +1/-1) and falls into `folds` soft
    outward folds of depth up to `amp` that die out at the panel ends (corner kick pleats)."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    nu, nv = folds * 8, 8
    verts = []
    for j in range(nv + 1):
        s = j / nv
        for i in range(nu + 1):
            t = i / nu
            u = a0 + (a1 - a0) * t
            fold = .5 - .5 * math.cos(2 * math.pi * folds * t)
            z = z1 - (z1 - z0) * s + .5 * s * s * fold          # fold crowns lift the hem a little
            q = fixed + out * (flare * s + amp * s ** 1.4 * fold)
            verts.append((u / 100, q / 100, z / 100) if along == "x" else (q / 100, u / 100, z / 100))
    row = nu + 1
    faces = [[j * row + i, j * row + i + 1, (j + 1) * row + i + 1, (j + 1) * row + i]
             for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(part)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(part, me)
    bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    so = ob.modifiers.new("cloth_thickness", "SOLIDIFY")
    so.thickness = t_cm / 100
    so.offset = 0.0
    so.use_even_offset = True
    ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    return ob


def _smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _densify(prof, step, keep):
    """Subdivide long straight profile edges (points kept >= `keep` from each corner so the
    angle-limited bevel never runs into a neighbouring vertex)."""
    out = []
    n = len(prof)
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]
        out.append(a)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 2 * keep + step:
            continue
        m = max(1, int(math.ceil((L - 2 * keep) / step)))
        for k in range(m + 1):
            t = (keep + (L - 2 * keep) * k / m) / L
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _slack_mesh(prof, y0, y1, round_cm, side_disp=None, rear_disp=None):
    """Pure-python vertices (cm) and faces of _slack_body (r21, testable without Blender).
    r21 fixes of the r20 mesh that failed the gate (1923 opposed / 4148 degenerate faces):
    - the first/last side rows sat 1.4*round_cm in from each cap, so a body shallower than
      2.8*round_cm (the 15 cm outside back with round 5.5) got its rows in reverse order and the
      side wall folded back through itself; rows are now clamped to stay strictly increasing;
    - the cap's first inset ring used the same distance as the densify corner keep, so at every
      90-degree profile corner the mitred corner point and the next straight-edge point landed on
      the SAME spot (zero-area quads/fan triangles through all cap rings). The cap inset (1.2 r)
      is now smaller than the corner keep (1.75 r), so ring points stay distinct and ordered."""
    keep = 1.75 * round_cm               # straight-edge points stay this far from a corner
    di = 1.2 * round_cm                  # first cap ring inset (> bevel width round_cm)
    P = _densify(prof, 3.0, keep)
    N = len(P)
    area = sum(P[i][0] * P[(i + 1) % N][1] - P[(i + 1) % N][0] * P[i][1] for i in range(N))
    sg = 1.0 if area > 0 else -1.0
    en = []
    for i in range(N):
        a, b = P[i], P[(i + 1) % N]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        en.append((sg * (b[1] - a[1]) / L, -sg * (b[0] - a[0]) / L))
    vn, mit = [], []
    for i in range(N):
        e0, e1 = en[i - 1], en[i]
        nx, nz = e0[0] + e1[0], e0[1] + e1[1]
        L = math.hypot(nx, nz)
        nx, nz = nx / L, nz / L
        vn.append((nx, nz))
        mit.append(1.0 / max(.45, nx * e0[0] + nz * e0[1]))
    # rim row inset; the bevel (width bevel_width(), <= .85 dy) must fit inside the first row, or
    # it is clamped flat into zero-area slivers (r21 v1: 368 degenerate faces on the 15 cm back)
    dy = min(1.2 * round_cm, .42 * (y1 - y0))
    m = max(2, int(round((y1 - y0 - 2 * dy) / 2.6)))
    ys = [y0] + [y0 + dy + (y1 - y0 - 2 * dy) * k / m for k in range(m + 1)] + [y1]
    assert all(b - a > .05 for a, b in zip(ys, ys[1:])), ys
    verts, faces = [], []
    for y in ys:
        for (x, z), (nx, nz) in zip(P, vn):
            dd = side_disp(x, z, y, nx, nz) if side_disp else 0.0
            verts.append((x + nx * dd, y, z + nz * dd))
    R = len(ys)
    for k in range(R - 1):
        for i in range(N):
            j = (i + 1) % N
            faces.append([k * N + i, k * N + j, (k + 1) * N + j, (k + 1) * N + i])
    Q = [(x - nx * mi * di, z - nz * mi * di) for (x, z), (nx, nz), mi in zip(P, vn, mit)]
    cx = sum(q[0] for q in Q) / N
    cz = sum(q[1] for q in Q) / N
    for y, rim0, out, disp in ((y0, 0, -1.0, None), (y1, (R - 1) * N, 1.0, rear_disp)):
        rings = [list(range(rim0, rim0 + N))]
        for f, wgt in ((1.0, 0.0), (.66, .65), (.33, 1.0)):
            base = len(verts)
            for qx, qz in Q:
                x, z = cx + (qx - cx) * f, cz + (qz - cz) * f
                verts.append((x, y + out * (disp(x, z) * wgt if disp else 0.0), z))
            rings.append(list(range(base, base + N)))
        c = len(verts)
        verts.append((cx, y + out * (disp(cx, cz) if disp else 0.0), cz))
        for ra, rb in zip(rings, rings[1:]):
            for i in range(N):
                j = (i + 1) % N
                faces.append([ra[i], ra[j], rb[j], rb[i]])
        for i in range(N):
            faces.append([rings[-1][i], rings[-1][(i + 1) % N], c])
    return verts, faces, min(round_cm, .85 * dy)


def _slack_body(o, part, prof, y0, y1, mat, round_cm, side_disp=None, rear_disp=None):
    """r20 loose-cover body: convex (x, z) profile extruded y0..y1 like _prism, but as a dense
    closed mesh so the cover can carry slack. side_disp(x, z, y, nx, nz) pushes the long faces
    along their outward normal (cm); rear_disp(x, z) pushes the y1 cap along +y (cm), weighted to
    zero at its rim. Caps are concentric rings + centre fan (no long collinear n-gons)."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    verts, faces, bw = _slack_mesh(prof, y0, y1, round_cm, side_disp, rear_disp)
    verts = [(a / 100, b / 100, cc / 100) for a, b, cc in verts]
    me = bpy.data.meshes.new(part)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(part, me)
    bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    b = ob.modifiers.new("soft_corner_seams", "BEVEL")
    b.width = bw / 100
    b.segments = 6
    b.limit_method = "ANGLE"
    ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    return ob


def _skirt_loop(o, part, hx, hy, rc, z0, z1, mat, flare=.25, amp=.32, t_cm=.6, cy=0.0, pleat_depth=.45):
    """r20 tailored skirt: ONE closed band round a rounded rectangle (no corner slits), hanging
    straight from z1 (tucked under the body) to a free hem at z0; it relaxes outward by `flare`
    toward the hem with a low, irregular drape (two incommensurate long waves, not a scallop) and
    a soft inverted kick-pleat crease at each corner. Stays inside the body outline."""
    import bpy, bmesh
    from interior_engine.catalog.modeling import attach
    a, b = hx - rc, hy - rc
    segs = [((hx, -b), (hx, b), (1, 0)), ("arc", (a, b), 0), ((a, hy), (-a, hy), (0, 1)), ("arc", (-a, b), 90),
            ((-hx, b), (-hx, -b), (-1, 0)), ("arc", (-a, -b), 180), ((-a, -hy), (a, -hy), (0, -1)), ("arc", (a, -b), 270)]
    pts, s, corners = [], 0.0, []
    for sg in segs:
        if sg[0] == "arc":
            (ccx, ccy), a0 = sg[1], sg[2]
            corners.append(s + rc * math.pi / 4)
            for k in range(8):
                an = math.radians(a0 + 90 * k / 8)
                pts.append((ccx + rc * math.cos(an), ccy + rc * math.sin(an), math.cos(an), math.sin(an), s))
                s += rc * math.pi / 2 / 8
        else:
            (x0, y0), (x1, y1), (nx, ny) = sg
            L = math.hypot(x1 - x0, y1 - y0)
            m = max(1, int(round(L / 1.5)))
            for k in range(m):
                t = k / m
                pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny, s))
                s += L / m
    per = s

    def drape(u):
        return amp * (.55 * math.sin(2 * math.pi * u / 21.0 + .4) + .45 * math.sin(2 * math.pi * u / 8.9 + 1.9))

    def pleat(u):
        dmin = min(min(abs(u - c), per - abs(u - c)) for c in corners)
        return -pleat_depth * math.exp(-(dmin / 1.1) ** 2)

    nv = 8
    N = len(pts)
    verts = []
    for j in range(nv + 1):
        f = j / nv
        for x, y, nx, ny, u in pts:
            off = f ** 1.3 * (flare + drape(u)) + f ** .8 * pleat(u)
            z = z1 - (z1 - z0) * f + .3 * f * f * drape(u)
            verts.append(((x + nx * off) / 100, (cy + y + ny * off) / 100, z / 100))
    faces = [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i]
             for j in range(nv) for i in range(N)]
    me = bpy.data.meshes.new(part)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(part, me)
    bpy.context.collection.objects.link(ob)
    attach(ob, o, part)
    so = ob.modifiers.new("cloth_thickness", "SOLIDIFY")
    so.thickness = t_cm / 100
    so.offset = 0.0
    so.use_even_offset = True
    ob.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    return ob


def armchair(p):
    # 2026-11-19 repair r20 (review: scalloped sine skirt sticking out past arms/back like a ruffle
    # and split at the front corner; rigid box arms with sharp hems; loose diagonal back-welt flap;
    # seat 49 cm high under a small back cushion; welted flat back slab read dated/toy-like):
    # - one closed tailored skirt band (no corner slit), straight hem with low irregular drape and
    #   corner kick pleats, kept inside the arm/back outline;
    # - arms and outside back are dense slack bodies: soft vertical drape folds that gather toward
    #   the hem, a bloused roll at the arm hem, a tuck crease where the inside arm meets the seat,
    #   slack channels on the outside back;
    # - piping only on the arm scroll fronts and back cushion (back-panel welts and their flap
    #   removed), in a quieter tonal cord;
    # - seat top 44.3 cm (deck .355 h + 12 cm cushion), taller/plumper back cushion reaching ~6 cm
    #   under the crest.  Bbox unchanged (84 x 86 x 91).
    # 2026-11-20 repair r22 (review: crumpled/wavy arm and back hems sitting proud of the skirt;
    # blotchy slub fabric; small back cushion on a big boxy back; feet read as thin pegs):
    # - outside arms / outside back hang straight (no blouse or drape folds); the skirt is tucked
    #   inside the body at its top and flares out to sit flush with / just outside the cover hem;
    # - the stock woven fabric (same graph as the published armchair/sofas) instead of the slub
    #   variant;
    # - larger shoulder radius, slimmer arms, taller and plumper back cushion;
    # - turned walnut feet (tapered spindle, collar under the skirt, toe bead), skirt hem raised.
    # 2026-11-20 repair r26 (review: ragged bottom edge of a recessed front apron against the
    # skirt, wavy skirt hem, a step where the arm fronts meet the base, linen reading as a fine
    # grid, stiff boxy dated look):
    # - the front apron is now nearly flush with the arm fronts (0.25 cm behind) and wider, so
    #   its rounded ends hide inside the arms: the arm-to-base junction is one clean crease, and
    #   apron, arms and back all end at the same rounded hem line;
    # - the skirt is a straight pressed band tucked up under that hem (inside the body outline),
    #   with a dead-straight hem and no drape or corner dents, above slim tapered walnut legs;
    # - plump crowned seat cushion; soft belly on the outside arms; pillowed outside back;
    # - heathered linen (_fabric_r26): weave lightly weighted, fine flecks, no grid.
    # Bbox unchanged (84 x 86 x 91).
    o = root("upholstery_cover_armchair")
    w, d, h = p["width"], p["depth"], p["height"]
    textile, piping = p["textile"], p["piping"]
    fab = _fabric_r26(textile)
    welt_mat = _welt_material(piping)
    parts, welts = [], []
    W = 3.5                          # welt radius, mm
    hem = 19.0                       # body hem; the skirt hangs below it, legs show under the skirt
    zb = hem
    deck = h * .355                  # seat deck under the cushion
    seat_t = 12.0
    arm_top = h * .68
    xb = w / 2                       # side face of the outside back = overall half width
    xo = xb - .4                     # outer face of the arms
    xi = min(28.0, xo - 13.6)        # inner face of the arms
    tp = .3                          # arm side taper toward the hem
    tpb = 1.0                        # outside back side taper toward the hem
    back_puff = 1.0                  # pillowed outside back (rear face crown, cm)
    yr = d / 2 - back_puff           # rear rim of the outside back
    bt = 14.0
    yb = yr - bt                     # front face of the back body
    # ---- slim tapered walnut legs (4.4 -> 2.8 cm), tops hidden inside the body
    sk_hem = 12.0
    lh = hem + 1.5
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            fx, fy = sx * (w / 2 - 6.0), sy * (d / 2 - 6.0)
            tapered_leg(o, "slim_leg_%d_%d" % (i, j), 4.4, 2.8, lh, (fx, fy, lh / 2), "walnut", 24)
    # ---- front apron / seat deck between the arms; front face 0.25 cm behind the arm fronts and
    # 4 cm into each arm so its own rounded ends are buried (no notch at the arm corners)
    ya0 = -d / 2                     # arm front face
    by0, by1 = ya0 + .25, yb + 5.0
    ra = 3.0
    parts.append(soft(o, "fitted_base_cover", (2 * (xi + 4.0), by1 - by0, deck + .5 - zb),
                      (0, (by0 + by1) / 2, (zb + deck + .5) / 2), textile, ra))
    # ---- soft rounded track arms: inside-arm slack and a tuck at the seat, a gentle belly on the
    # outside arm; scroll front stays crisp for its welt
    ka = .29 * ra
    ya1 = yb + 7.0
    zt = arm_top - (xo - xi) / 2
    mid = (xi + xo) / 2
    seat_top = deck + seat_t
    for sign, side in ((-1, "left"), (1, "right")):
        ph = 0.0 if sign < 0 else 1.7

        def arm_disp(x, z, y, nx, nz, ph=ph):
            if abs(nx) < .6 or z > zt:
                return 0.0
            fe = _smooth(ya0 + 1.0, ya0 + 8.0, y) * (1 - _smooth(ya1 - 9.0, ya1 - 2.0, y))
            if abs(x) > mid:         # outside arm: soft belly, zero at hem, roll and ends
                return .33 * fe * _smooth(zb + 1.0, zb + 9.0, z) * (1 - _smooth(zt - 7.0, zt - 1.0, z))
            if z < seat_top - 3.0:   # inside arm below the seat: hidden
                return 0.0
            fold = .6 * math.sin(2 * math.pi * y / 16.5 + ph) + .4 * math.sin(2 * math.pi * y / 7.1 + 2.3 * ph)
            g = min(1.0, max(0.0, (z - seat_top) / (zt - seat_top)))
            tuck = -.55 * math.exp(-((z - (seat_top + .5)) / 2.2) ** 2)
            return (.3 * (1 - g) * fold + tuck) * fe

        prof = [(sign * x, z) for x, z in _arm_profile(xi, xo, zb, arm_top, 0.0, tp)]
        parts.append(_slack_body(o, side + "_fitted_arm_cover", prof, ya0, ya1, fab, ra, arm_disp))
        ring = _arm_profile(xi, xo, zb, arm_top, -ka, tp)
        zs = zb + 2.0
        x_in = xi + ka
        x_out = xo - ka - tp * (1 - (zs - zb) / (arm_top - (xo - xi) / 2 - zb))
        path = [(x_out, zs)] + ring[2:] + [(x_in, zs)]   # up the outer side, over the roll, down
        welts.append(line(o, side + "_arm_front_welt", [(sign * x, ya0 + ka, z) for x, z in path], W, piping))
    # ---- outside back with soft rounded shoulders; its rear face is gently pillowed
    rs, rb = 26.0, 5.5
    parts.append(_slack_body(o, "back_upper_fitted_panel", _back_profile(xb, zb, h, rs, 0.0, tpb), yb, yr, fab, rb,
                             rear_disp=lambda x, z: back_puff))
    # ---- straight pressed skirt band all round, top tucked up inside the body, outer face kept
    # ~0.6 cm inside the cover hem outline, dead-straight hem at sk_hem
    sk_out_x = xb - tpb - .6                         # 0.6 inside the back side at the hem
    sk_front, sk_rear = ya0 + .25 + .65, yr - .6     # inside the apron front / back rear rim
    sk_cy = (sk_front + sk_rear) / 2
    parts.append(_skirt_loop(o, "tailored_skirt", sk_out_x - .3, (sk_rear - sk_front) / 2 - .3, 5.2,
                             sk_hem, zb + 3.0, fab, 0.0, 0.0, cy=sk_cy, pleat_depth=0.0))
    # ---- plump crowned box seat cushion between the arms (0.7 cm short of each arm)
    hxs = xi - .7
    f, bk = ya0 + .6, yb + .5

    def crown(x, z, y, nx, nz):
        if nz < .9:
            return 0.0
        ux = max(0.0, 1 - (x / hxs) ** 2)
        return 2.2 * ux * _smooth(f, f + 12.0, y) * (1 - _smooth(bk - 10.0, bk, y))

    seat = [(-hxs, deck), (hxs, deck), (hxs, deck + seat_t), (-hxs, deck + seat_t)]
    parts.append(_slack_body(o, "seat_fitted_cushion", seat, f, bk, fab, 3.0, crown))
    # ---- loose back cushion, raked 10 deg, resting on the seat cushion against the back
    # (51 x 18 x 41 cm, top ~6 cm under the back crest)
    th = math.radians(10)
    c, s = math.cos(th), math.sin(th)
    hx, ht, hh = xi - .4, 9.0, 20.5
    cy = yb + 1.5 - ht * c - hh * s
    cz = deck + seat_t - .8 + ht * s + hh * c
    cush = soft(o, "back_loose_cushion", (2 * hx, 2 * ht, 2 * hh), (0, cy, cz), textile, 4.8)
    cush.rotation_euler[0] = -th
    parts.append(cush)
    kb = .29 * 4.8
    ring = _rrect((0, 0), hx - kb, hh - kb, .71 * 4.8, (0, 2), 0.0)
    ly = -ht + kb
    welts.append(line(o, "back_cushion_welt", [(x, cy + ly * c + z * s, cz - ly * s + z * c) for x, _, z in ring], W, piping))
    for ob in parts:
        use_material(ob, fab)
    for ob in welts:
        use_material(ob, welt_mat)
    return o


def install(register):
    params = {
        "width": number("width", 84, 72, 105, "Overall fitted armchair width in cm"),
        "depth": number("depth", 86, 70, 102, "Overall fitted cover depth in cm"),
        "height": number("height", 91, 76, 108, "Overall fitted cover height in cm"),
        "textile": choice("linen_oat", ("linen_oat", "fabric_clay", "sofa_fabric"), "Fitted woven fabric"),
        "piping": choice("fabric_clay", ("fabric_clay", "linen_oat"), "Visible sewn-edge piping"),
    }
    metadata = {
        "bbox_cm": {"min": [-42, -43, 0], "max": [42, 43, 91], "size": [84, 86, 91]},
        "mount": "floor", "role": "decor",
        "clearance_cm": {"front": 58, "behind": 8}, "support_surfaces": [],
        "description": "Self-generated upholstered armchair slipcover with fitted back, seat, separate draped arms, side/front/back skirts and seams; not load bearing."
    }
    register("upholstery_cover", "armchair", armchair, params, metadata,
             [{"relation": "floor", "description": "Represent textile wrapped on a pre-existing freestanding armchair. Not structurally load-bearing."}],
             catalog_label_params=["width", "depth", "height", "textile"])
