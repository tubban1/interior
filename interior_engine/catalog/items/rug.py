"""Rugs: rect, round and runner. Real pile thickness, soft rounded pile edge and an edge finish
(flat bound tape, round whipped cord, or bound sides + knotted fringe on the short ends).
Optional carved border: the field is raised 1 mm above a contrasting border band.
Procedural wool / jute materials (Interior/wool_rug*, Interior/jute_rug).

Attachment: a rug is not placed on its own. metadata.attach (per instance) says which main
furniture it follows (targets) and how far it extends past that group's footprint on each side
(extend_cm), plus how deep the main furniture's front legs sit on the rug (under_cm). The layout
engine sizes / positions the rug from the target footprint; width/depth here are the stand-alone size.
Rugs are centred on x=y=0, lying on z=0, long axis along X. Inputs in cm. No random numbers.
"""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root, attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import boxes, set_dynamic
from interior_engine.catalog.items._occasional import outline_rrect, slab, sweep_closed
from interior_engine.catalog.items._decor import add_sweep, mesh_object

COLORWAYS = {  # field, border / binding
    "oat": ("wool_rug", "wool_rug_clay"),
    "clay": ("wool_rug_clay", "wool_rug"),
    "sage": ("wool_rug_sage", "wool_rug"),
    "charcoal": ("wool_rug_charcoal", "wool_rug"),
    "jute": ("jute_rug", "wool_rug_charcoal"),
}
CORNER = 1.5  # plan corner radius of rect rugs (cm)


def _edge_radius(th, edge):
    # 2026-11-14 form QA r1b ("razor-sharp" bound edge): the bound tape is a fuller rolled edge.
    return th * .62 if edge == "whipped" else th * .55 + .25


def _hash(i, j):
    """Deterministic 0..1 value per grid cell (no random module, platform-stable)."""
    v = math.sin(i * 127.1 + j * 311.7) * 43758.5453
    return v - math.floor(v)


def _pile_surface(o, part, w, d, height, material, circular=False, border=0, weave=False, relief_gain=1.0):
    """2026-11-14 form QA r1b (wool read as flat felt / paper; jute as mottled noise): replaces the
    smooth tuft_wave sheet with a real pile / weave relief. Wool: per-tuft height jitter (~0.7 mm)
    on a ~0.8 cm tuft grid plus the old gentle undulation. Jute / flatweave:
    a basket-weave of raised strands (~1.6 cm strand pitch, cells alternate direction) that reads
    as woven jute. Relief fades to the base height at the edge (no exposed step under the binding).
    Vertex budget capped (~45-60 k) by coarsening the grid on very large rugs."""
    a = max(4.0, w / 2 - border - 1.2); b = max(4.0, d / 2 - border - 1.2)
    if weave:
        step = max(.53, math.sqrt(4 * a * b / 60000.0)); period = max(1.6, 3 * step); cell = 2 * period
    else:
        step = max(.8, math.sqrt(4 * a * b / 45000.0))

    def relief(x, y, i, j, edge, jit=1.0):
        if weave:
            cx, cy = math.floor((x + a) / cell), math.floor((y + b) / cell)
            if (cx + cy) % 2:
                r = math.sin(math.pi * x / period) ** 2
            else:
                r = math.sin(math.pi * y / period) ** 2
            z = .05 + edge * (.14 * r + .02 * jit * _hash(i, j))
        else:
            und = .10 * math.sin(x * .077 + y * .041) ** 2 + .08 * math.sin(y * .083 - x * .031) ** 2
            z = .06 + edge * relief_gain * (und + .07 * jit * _hash(i, j))
        return height + z

    V = []; F = []
    if circular:
        R = min(a, b); nr = max(4, int(R / step)); ns = max(48, min(720, int(2 * math.pi * R / (step * 1.4))))
        V.append((0, 0, relief(0, 0, 0, 0, 1.0) / 100))
        for j in range(1, nr + 1):
            rr = R * j / nr; edge = min(1.0, (R - rr) / 3.0 + .15) if j < nr else 0.0
            # 2026-11-16 batch1 QA (54 opposed corner normals at the centre fan): rings near the pole
            # have hundreds of sliver triangles, and per-tuft jitter tilted them past their smooth
            # neighbours. Fade the jitter in over the first few rings (undulation stays).
            jit = min(1.0, max(0.0, (rr - 2 * step) / (4 * step)))
            for i in range(ns):
                t = 2 * math.pi * i / ns
                x, y = rr * math.cos(t), rr * math.sin(t)
                V.append((x / 100, y / 100, relief(x, y, i, j, edge, jit) / 100))
        for i in range(ns):
            F.append((0, 1 + i, 1 + (i + 1) % ns))
        for j in range(1, nr):
            r0 = 1 + (j - 1) * ns; r1 = 1 + j * ns
            for i in range(ns):
                i2 = (i + 1) % ns
                F.append((r0 + i, r1 + i, r1 + i2, r0 + i2))
    else:
        nx = max(4, int(2 * a / step)); ny = max(4, int(2 * b / step))
        for j in range(ny + 1):
            y = -b + 2 * b * j / ny
            for i in range(nx + 1):
                x = -a + 2 * a * i / nx
                edge = 0.0 if i in (0, nx) or j in (0, ny) else min(1.0, (a - abs(x)) / 3.0 + .15, (b - abs(y)) / 3.0 + .15)
                V.append((x / 100, y / 100, relief(x, y, i, j, edge) / 100))
        for j in range(ny):
            for i in range(nx):
                k = j * (nx + 1) + i
                F.append((k, k + 1, k + nx + 2, k + nx + 1))
    me = bpy.data.meshes.new(part); me.from_pydata(V, [], F); me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob); attach(ob, o, part)
    for f in me.polygons:
        f.use_smooth = True
    me.materials.append(create(material))
    return ob


def _noise(x, y, cell):
    """Smooth value noise 0..1 on a `cell` cm lattice (smoothstep-blended _hash): bounded slope,
    so neighbouring tufts never tilt a triangle against its smooth vertex normals."""
    gx, gy = x / cell, y / cell
    i, j = math.floor(gx), math.floor(gy)
    fx, fy = gx - i, gy - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(i, j), _hash(i + 1, j)
    c, d = _hash(i, j + 1), _hash(i + 1, j + 1)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def _pile_round(o, part, R, base, material, gain=1.8, dr=.4, dt=1.4, rib=2.4, band=6.0, carve=.5):
    """2026-11-17 review r3 (round rug: opposed normals, pile read flat): round-rug pile sheet on
    rings whose point count grows with the radius (near-equilateral triangles everywhere; the old
    constant-count fan made hundreds of 0.07 x 0.9 cm slivers that per-vertex jitter tilted past
    their smooth normals). Relief = concentric loop-pile ribs (2.4 cm pitch, reads as a hand-
    loomed wool pile in grazing light) + smooth tuft noise (0.9 cm) + the gentle undulation; it
    fades to `base` at the rim, under the whipped edge. Ring k=0 is the centre vertex.
    2026-11-17 review r5 (pile still read as a flat disc from every catalogue view: 1-2 mm relief
    is below one pixel on a 2 m rug): the pile is now hand-carved high / low. Concentric bands
    `band` cm wide stand `carve` cm proud of narrow carved channels (1.6 cm wide, cosine walls,
    4 mesh rings across each), the loop ribs sit on the bands, and the tuft noise is coarser and
    deeper (1.3 cm clumps). The pile also dips before the rim, so the whipped cord stands clear."""
    half = .8                                    # half width of a carved channel
    def z_at(x, y, rr, edge):
        u = abs((rr / band) % 1.0 - .5) * band   # distance to the nearest channel centre line
        cut = (.5 + .5 * math.cos(math.pi * u / half)) if u < half else 0.0
        ribs = .5 + .5 * math.cos(2 * math.pi * rr / rib)
        und = .10 * math.sin(x * .077 + y * .041) ** 2 + .08 * math.sin(y * .083 - x * .031) ** 2
        return base + .05 + edge * (carve * (1 - cut) + gain * (.05 * ribs * (1 - cut) + .12 * _noise(x, y, 1.3) + .2 * und))
    k = max(1.0, R / 100.0)          # vertex budget (~55 k) on very large rugs
    dr, dt = dr * k, dt * k
    nr = max(4, int(round(R / dr)))
    V = [(0.0, 0.0, z_at(0, 0, 0, 1.0) / 100)]
    rings = [[0]]
    for j in range(1, nr + 1):
        rr = R * j / nr
        edge = min(1.0, (R - rr) / 3.0 + .15) if j < nr else 0.0
        ns = max(8, int(round(2 * math.pi * rr / dt)))
        ring = []
        for i in range(ns):
            t = 2 * math.pi * i / ns
            x, y = rr * math.cos(t), rr * math.sin(t)
            ring.append(len(V)); V.append((x / 100, y / 100, z_at(x, y, rr, edge) / 100))
        rings.append(ring)
    F = []
    first = rings[1]
    for i in range(len(first)):
        F.append((0, first[i], first[(i + 1) % len(first)]))
    for A, B in zip(rings[1:], rings[2:]):
        # zipper two rings of different counts by angle; every triangle keeps +Z orientation
        na, nb = len(A), len(B)
        ia = ib = 0
        while ia < na or ib < nb:
            ta = (ia + 1) / na if ia < na else 9.0
            tb = (ib + 1) / nb if ib < nb else 9.0
            if tb <= ta:
                F.append((A[ia % na], B[ib % nb], B[(ib + 1) % nb])); ib += 1
            else:
                F.append((A[ia % na], B[ib % nb], A[(ia + 1) % na])); ia += 1
    me = bpy.data.meshes.new(part); me.from_pydata(V, [], F); me.update()
    ob = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(ob); attach(ob, o, part)
    for f in me.polygons:
        f.use_smooth = True
    me.materials.append(create(material))
    return ob


def _resample_closed(outline, pitch):
    """Points every ~`pitch` cm along a closed (x, y) outline, with the outward normal at each
    (outline is counter-clockwise, as outline_rrect / the round-rug circle are)."""
    n = len(outline); segs = []; total = 0.0
    for i in range(n):
        (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0); segs.append((x0, y0, x1, y1, L)); total += L
    count = max(8, int(total / pitch)); out = []; si = 0; acc = 0.0
    for k in range(count):
        s = total * k / count
        while si < n - 1 and acc + segs[si][4] < s:
            acc += segs[si][4]; si += 1
        x0, y0, x1, y1, L = segs[si]; t = (s - acc) / L if L else 0.0
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (y1 - y0) / (L or 1), -(x1 - x0) / (L or 1)))
    return out


def _whip_stitch(o, outline, zc, rb, squash, mat, yarn=.12):
    """2026-11-14 form QA r1b (whipped edge was a plain thin rim): real whip-stitch yarn wrapped
    helically around the round edge cord, ~0.9 cm stitch pitch, slightly sunk into the cord."""
    pitch = .9; per = 5
    # 2026-11-16 batch1 QA (one folded face where the helix closed): the stitch count must be a
    # whole number of turns, or the phase jumps at the seam and the closing segment kinks.
    total = sum(math.hypot(outline[(i + 1) % len(outline)][0] - outline[i][0],
                           outline[(i + 1) % len(outline)][1] - outline[i][1]) for i in range(len(outline)))
    turns = max(2, round(total / pitch))
    pts = _resample_closed(outline, total / (turns * per) * (1 - 1e-9))
    V, F, FM = [], [], []
    run = []
    for k, (x, y, ex, ey) in enumerate(pts):
        phi = 2 * math.pi * k / per
        rr = rb * .93
        c, s_ = math.cos(phi) * rr, math.sin(phi) * rr * squash
        # 2026-11-17 r3: keep the whole yarn above the floor (the 2 mm round-rug yarn dipped
        # 0.8 mm below z=0); identical for the 1.2 mm yarn of rect / runner.
        run.append((x + ex * c, y + ey * c, max(.12, yarn, zc + s_)))
    run.append(run[0])
    add_sweep(V, F, FM, 0, run, [yarn] * len(run), sides=6 if yarn > .12 else 4)
    mesh_object(o, "whip_stitch", V, F, [mat], FM, smooth=True)


def _build(o, outline_fn, w, d, p, round_shape=False):
    th, edge = p["thickness"], p["edge"]
    field, border = COLORWAYS[p["colorway"]]
    rb = _edge_radius(th, edge)
    binding_mat = border if p["pattern"] == "border" or edge == "whipped" else field
    if round_shape and p["pattern"] != "border":
        # 2026-11-17 review r5 (thin contrast cord read as a mismatched pinkish line): the plain
        # round rug has a self-coloured whipped edge, as hand-tufted wool rounds are finished.
        binding_mat = field
    inset = rb * .85
    base_mat = border if p["pattern"] == "border" else field
    # 2026-11-17 review r3: the round rug's relief pile is deeper, so its backing slab stops
    # 0.45 cm lower and the pile tips end at about `thickness` (rect / runner unchanged).
    # r5: carved channels are up to 0.5 cm deep (less on thin flatweaves), so the round rug's
    # backing stops a further `carve` below the pile tips.
    carve = min(.5, th * .36)
    top = max(.15, th - .45 - carve) if round_shape else th
    # 2026-11-17 r7 (machine gate: 192 degenerate + 192 opposed faces on the round rug): the r5
    # backing slab is only 0.45 cm tall, but its top and bottom rims were each bevelled 4 mm. The
    # bevel clamped both to half the height, so the two bevels met and the 96 side-wall quads
    # collapsed to zero height (192 zero-area triangles at z = top / 2). The round rug's bevel is
    # now at most 40 % of the slab height, which leaves a real wall (rect / runner unchanged).
    slab(o, "pile", outline_fn(w - 2 * inset, d - 2 * inset), 0, top, base_mat,
         min(4.0, top * 4.0) if round_shape else 4.0)
    if p["pattern"] == "border":
        bw = min(p["border_width"], min(w, d) * .25)
        slab(o, "field", outline_fn(w - 2 * (inset + bw), d - 2 * (inset + bw)), top * .4, top + .1, field,
             min(3.0, (top * .6 + .1) * 4.0) if round_shape else 3.0)
    squash = 1.0 if edge == "whipped" else .78
    zc = max(th * .5, rb * squash)
    sweep_closed(o, "edge_binding", outline_fn(w - 2 * rb, d - 2 * rb), zc, rb, binding_mat, 12, squash)
    if edge == "whipped":
        # 2026-11-16 batch1 QA r2 (round rug edge invisible, pile read as flat felt): the round rug
        # uses a fuller 2 mm whip yarn and 1.8x pile relief; rect/runner keep their published look.
        stitch_mat = field if binding_mat != field or round_shape else border
        _whip_stitch(o, outline_fn(w - 2 * rb, d - 2 * rb), zc, rb, squash, stitch_mat,
                     yarn=.2 if round_shape else .12)
    field_inset = min(p["border_width"], min(w, d) * .25) if p["pattern"] == "border" else 0
    if round_shape:
        R = max(4.0, (w - 2 * inset) / 2 - field_inset - 1.2)
        _pile_round(o, "surface_relief", R, top + (.1 if p["pattern"] == "border" else 0), field,
                    gain=1.8 * min(1.0, th / 1.4), carve=carve)
        return
    _pile_surface(o, "surface_relief", w - 2 * inset, d - 2 * inset,
                  th + (.1 if p["pattern"] == "border" else 0), field,
                  circular=round_shape, border=field_inset, weave=(field == "jute_rug"),
                  relief_gain=1.8 if round_shape else 1.0)
    if edge == "fringe" and not round_shape:
        # 2026-11-14 form QA r1b (fringe invisible: 1.2 mm single threads lying flat): knotted
        # bundles every 1.6 cm, each a knot at the rug end plus three 2-2.4 mm cotton strands
        # splaying out ~6 cm (same projection as before), resting on the floor.
        L = 6.0; pitch = 1.6; n = int((d - 2 * rb) / pitch)
        y0 = -(n - 1) * pitch / 2
        V, F, FM = [], [], []
        for s in (-1, 1):
            for i in range(n):
                k = i + (0 if s < 0 else n)
                y = y0 + i * pitch
                kx = s * (w / 2 + .15)   # knot just outside the bound edge (visible)
                add_sweep(V, F, FM, 0, [(kx - s * .45, y, .42), (kx + s * .35, y, .40)], [.40, .36], sides=8)
                for q, dy in enumerate((-.32, 0.0, .32)):
                    length = L * (.80 + .20 * (1 + math.sin(k * 2.399 + q * 1.7)) / 2) - 1.4
                    wig = .25 * math.sin(k * 1.67 + q * 2.1)
                    sx = kx + s * .3
                    pts = [(sx, y + dy * .4, .36),
                           (sx + s * length * .35, y + dy + wig * .3, .24),
                           (sx + s * length * .7, y + dy * 1.3 + wig, .19),
                           (sx + s * length, y + dy * 1.5 + wig * .7, .14)]
                    add_sweep(V, F, FM, 0, pts, [.24, .21, .17, .12], sides=6)
        mesh_object(o, "fringe", V, F, ["cotton_white"], FM, smooth=True)


# ------------------------------------------------------------------ round rug (repair r9)
# rug/round only. field ramp (None = the palette colours as they are), edge ramp (dark, light).
ROUND_TONES = {
    "oat": (None, ("#7C5E44", "#A08062")),
    "clay": (("#8E5238", "#BD8262"), ("#5A3324", "#7C4E3A")),
    "sage": (("#56634A", "#8E9C7A"), ("#2F3A2B", "#4C5942")),
    "charcoal": (("#3B3A37", "#6A6862"), ("#CDBFA6", "#EBE1CF")),
    "jute": (None, ("#43392E", "#66584A")),
}


# rug/round only (r12): self-coloured edge = the field's own stock wool, one shade deeper.
ROUND_EDGE_SELF = {
    "oat": ("#B5A68B", "#DDD2BF"),
    "clay": ("#8E573E", "#B78166"),
    "sage": ("#78816A", "#A4AC95"),
    "charcoal": ("#3D3B38", "#63615C"),
    "jute": ("#806748", "#BCA27D"),
}


def _round_wool(base, key, ramp, tuft_scale=70.0, bump_m=.004, sheen=.08):
    """Form-local named variant "Interior/<key>" of a wool_rug* / jute_rug material (same graph, so
    it bakes on the same path; pbr.py and the rect / runner rugs are untouched). 2026-11-17 r9
    (review: waxy, washed-out disc with no pile): deeper heathered colour pair, chunky ~1.4 cm
    boucle tufts instead of 3 mm cells (those vanish at catalogue distance), a stronger pile bump
    and almost no white sheen (the sheen bleached the colour at grazing angles)."""
    name = "Interior/" + key
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    from interior_engine.materials.pbr import rgba
    m = create(base).copy(); m.name = name
    nodes = list(m.node_tree.nodes)
    cr = next((n for n in nodes if n.type == "VALTORGB"), None)
    if cr is not None:
        e = cr.color_ramp.elements
        e[0].position = .30; e[-1].position = .70
        if ramp:
            e[0].color = rgba(ramp[0]); e[-1].color = rgba(ramp[1])
            m.diffuse_color = tuple((a + b) / 2 for a, b in zip(rgba(ramp[0])[:3], rgba(ramp[1])[:3])) + (1.0,)
    vor = next((n for n in nodes if n.type == "TEX_VORONOI"), None)
    bump = next((n for n in nodes if n.type == "BUMP"), None)
    if vor is not None:                                # wool graph (jute keeps its braid rows)
        vor.inputs["Scale"].default_value = tuft_scale
        pb = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        pb.inputs["Sheen Weight"].default_value = sheen
        pb.inputs["Roughness"].default_value = .96
        if bump is not None:
            bump.inputs["Distance"].default_value = bump_m
    if bump is not None:
        bump.inputs["Strength"].default_value = .9
    return m


def _ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _tuft_disc(o, part, Rs, zfun, matfun, mats, dr=.6, dt=.9, facefun=None):
    """Open pile sheet of radius Rs (cm): rings whose point count grows with the radius, zippered
    by angle (every triangle +Z). zfun(x, y, rr) -> z; matfun(rr) -> material slot at radius rr.
    facefun(slot, x, y) (optional, r27) may re-map a triangle's slot from its centroid."""
    k = max(1.0, Rs / 100.0)          # vertex budget (~55 k) on very large rugs
    dr, dt = dr * k, dt * k
    nr = max(4, int(round(Rs / dr)))
    V = [(0.0, 0.0, zfun(0.0, 0.0, 0.0))]
    rings = [[0]]; radii = [0.0]
    for j in range(1, nr + 1):
        rr = Rs * j / nr
        ns = max(8, int(round(2 * math.pi * rr / dt)))
        ring = []
        for i in range(ns):
            t = 2 * math.pi * i / ns
            x, y = rr * math.cos(t), rr * math.sin(t)
            ring.append(len(V)); V.append((x, y, zfun(x, y, rr)))
        rings.append(ring); radii.append(rr)
    F = []; FM = []
    first = rings[1]
    for i in range(len(first)):
        F.append((0, first[i], first[(i + 1) % len(first)])); FM.append(matfun(0.0))
    for A, B, ra, rb_ in zip(rings[1:], rings[2:], radii[1:], radii[2:]):
        na, nb = len(A), len(B)
        ia = ib = 0
        mi = matfun((ra + rb_) / 2)
        while ia < na or ib < nb:
            ta = (ia + 1) / na if ia < na else 9.0
            tb = (ib + 1) / nb if ib < nb else 9.0
            if tb <= ta:
                F.append((A[ia % na], B[ib % nb], B[(ib + 1) % nb])); ib += 1
            else:
                F.append((A[ia % na], B[ib % nb], A[(ia + 1) % na])); ia += 1
            if facefun is None:
                FM.append(mi)
            else:
                f = F[-1]
                FM.append(facefun(mi, sum(V[k][0] for k in f) / 3, sum(V[k][1] for k in f) / 3))
    return mesh_object(o, part, V, F, mats, FM, smooth=True)


def _edge_ring(o, part, section, mat, seg, wraps=0, amp=0.0):
    """Closed ring solid: `section` = closed (r, z) loop, counter-clockwise in the (r, z) plane
    (bottom -> outside -> top -> inside), revolved around Z. wraps > 0 models the yarn wraps of a
    whipped edge: between wraps the upper part of the section is drawn in by up to `amp` cm
    (nothing moves at the floor, and nothing grows past the section)."""
    m = len(section)
    zmax = max(z for _, z in section)
    V = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        sw = amp * (.5 + .5 * math.cos(2 * math.pi * wraps * i / seg)) if wraps else 0.0
        for r, z in section:
            g = sw * (z / zmax) ** 2
            V.append(((r - g) * c, (r - g) * s, z - .6 * g))
    F = []
    for i in range(seg):
        j = (i + 1) % seg
        for q in range(m):
            q2 = (q + 1) % m
            F.append((i * m + q, j * m + q, j * m + q2, i * m + q2))
    return mesh_object(o, part, V, F, [mat], smooth=True)


# rug/round only (r14): saturated field ramp, clearly darker edge ramp, contrasting accent ring ramp.
ROUND_R14 = {
    "oat": (("#A8824F", "#CDAA74"), ("#4E3524", "#6E4F37"), ("#7A4430", "#A0634A")),
    "clay": (("#8A4129", "#B5633F"), ("#3A2117", "#563324"), ("#C9B994", "#E2D5B8")),
    "sage": (("#284A3D", "#446D58"), ("#18231D", "#2C3A31"), ("#C9B994", "#E2D5B8")),
    "charcoal": (("#2D2C29", "#4F4D48"), ("#B98F52", "#D6AF72"), ("#B98F52", "#D6AF72")),
    "jute": (None, ("#352B21", "#544536"), ("#352B21", "#544536")),
}


def _shade(hexval, f):
    h = hexval.lstrip("#")
    return "#" + "".join("%02X" % int(int(h[k:k + 2], 16) * f) for k in (0, 2, 4))


def _clumps(x, y, cell):
    """Jittered-grid cellular field: (F2 - F1 in cm, per-tuft hash). F2 - F1 is 0 on the line
    between two tufts and grows toward each tuft centre, so it shapes cushion-like clumps."""
    gx, gy = math.floor(x / cell), math.floor(y / cell)
    f1 = f2 = 1e9; h = 0.0
    for ci in range(gx - 2, gx + 3):
        for cj in range(gy - 2, gy + 3):
            px = (ci + .15 + .7 * _hash(ci, cj + 71)) * cell
            py = (cj + .15 + .7 * _hash(ci + 53, cj)) * cell
            d = math.hypot(x - px, y - py)
            if d < f1:
                f2 = f1; f1 = d; h = _hash(ci + 17, cj - 29)
            elif d < f2:
                f2 = d
    return f2 - f1, h


def _whip_cord(o, part, R0, wc, th, amp, wrap_pitch, mat, parting=None):
    """rug/round only (r16): whipped edge cord = a rounded core of yarn wrapped helically.
    The core is a flattened superellipse section revolved around Z; every section point is pushed
    out along its direction by a yarn-ridge profile whose phase advances one wrap per full turn
    around the section (slanted wraps, as a whip stitch lies). Ridges fade to zero at the floor.
    Outer radius is exactly R0, top exactly th (ridge crests are sampled on the axes)."""
    m, per = 16, 8                                     # section points, samples per wrap
    wraps = max(24, int(round(2 * math.pi * R0 / wrap_pitch)))
    seg = wraps * per
    # r28: flatter-shouldered core (e .8 -> .6) so the cord meets the pile high, not in a moat
    rc, a, hc, e = R0 - wc / 2, wc / 2 - amp, (th - amp) / 2, .6
    sec = []
    for q in range(m):
        t = -math.pi / 2 + 2 * math.pi * q / m
        c, s = math.cos(t), math.sin(t)
        r = rc + a * math.copysign(abs(c) ** e, c)
        z = hc * (1 + math.copysign(abs(s) ** e, s))
        w = _ss((z / (2 * hc) - .06) / .3)
        sec.append((r, z, c, s, w, q / m))
    V = []
    for i in range(seg):
        ang = 2 * math.pi * i / seg
        ca, sa = math.cos(ang), math.sin(ang)
        for r, z, c, s, w, u in sec:
            ph = wraps * i / seg + u
            if parting is None:
                ridge = abs(math.cos(math.pi * ph)) ** .6   # rounded yarn crest, narrow parting
            else:
                # r29 (review f31: serrated / scalloped rim silhouette): smooth sinusoidal wrap crest
                # (no cusped partings); the wraps read through tone (darker parting faces) instead.
                ridge = .5 + .5 * math.cos(2 * math.pi * ph)
            d = amp * w * ridge
            rr, zz = r + d * c, z + d * s
            V.append((rr * ca, rr * sa, max(0.0, zz)))
    F = []; FM = []
    for i in range(seg):
        j = (i + 1) % seg
        for q in range(m):
            q2 = (q + 1) % m
            F.append((i * m + q, j * m + q, j * m + q2, i * m + q2))
            if parting is not None:
                ph = wraps * (i + .5) / seg + (q + .5) / m
                FM.append(1 if math.cos(2 * math.pi * ph) < -.62 else 0)
    if parting is None:
        return mesh_object(o, part, V, F, [mat], smooth=True)
    ob = mesh_object(o, part, V, F, [mat, mat], FM, smooth=True)
    ob.data.materials[1] = parting
    return ob


def _cut_pile(m, tuft_scale=230.0, bump_d=.0028, r29=False, fleck=None):
    """rug/round only (r27; review r26: the loop lattice read as a dimpled rubber bath mat, and the
    field was one flat sage). Re-drives the wool graph of the Form-local copy `m` as a low hand-tufted
    cut pile: two overlapping, domain-warped Voronoi tuft fields (~4-5 mm and ~3 mm, fully random
    seeds, no lattice) give rounded tuft tips with darker partings, each tuft its own yarn shade;
    fine fibre-end grain (~0.7 mm) for close-ups; heathered yarn mottling at ~5 cm and ~25 cm
    (+-6-8 % value). Nothing is periodic, so the bake's seamless crossfade hides the tile wrap."""
    if m.get("cut_pile"):
        return m
    m["cut_pile"] = 1
    nt = m.node_tree; ns, lk = nt.nodes, nt.links
    pb = next(n for n in ns if n.type == "BSDF_PRINCIPLED")
    geo = next(n for n in ns if n.type == "NEW_GEOMETRY")
    ramp = next(n for n in ns if n.type == "VALTORGB")
    bump = next(n for n in ns if n.type == "BUMP")
    mottle = next(n for n in ns if n.type == "TEX_NOISE")         # stock ~5 cm heather (kept first)
    P = geo.outputs["Position"]

    def math_(op, a, b=None):
        n = ns.new("ShaderNodeMath"); n.operation = op
        for k, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                lk.new(v, n.inputs[k])
        return n.outputs[0]

    def noise(scale, detail, rough=.5, vec=P):
        n = ns.new("ShaderNodeTexNoise"); n.noise_dimensions = "3D"
        n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        lk.new(vec, n.inputs["Vector"])
        return n

    def wsum(*pairs):
        acc = None
        for w, s in pairs:
            t = math_("MULTIPLY", s, w)
            acc = t if acc is None else math_("ADD", acc, t)
        return acc

    warp = noise(55.0, 2.0)                                       # hand-tufted irregularity (+-2 mm)
    off = ns.new("ShaderNodeVectorMath"); off.operation = "MULTIPLY_ADD"
    lk.new(warp.outputs["Color"], off.inputs[0]); off.inputs[1].default_value = (.004, .004, 0.0)
    lk.new(P, off.inputs[2])
    Pw = off.outputs[0]

    def tufts(scale, shift):
        sh = ns.new("ShaderNodeVectorMath"); sh.operation = "ADD"
        lk.new(Pw, sh.inputs[0]); sh.inputs[1].default_value = shift
        v = ns.new("ShaderNodeTexVoronoi"); v.feature = "F1"
        v.inputs["Scale"].default_value = scale; v.inputs["Randomness"].default_value = 1.0
        lk.new(sh.outputs[0], v.inputs["Vector"])
        dome = math_("POWER", math_("MAXIMUM", math_("SUBTRACT", 1.0, math_("MULTIPLY", v.outputs["Distance"], 1.45)), 0.0), .7)
        sc = ns.new("ShaderNodeSeparateColor"); lk.new(v.outputs["Color"], sc.inputs[0])
        return dome, sc.outputs[0]

    d1, r1 = tufts(tuft_scale, (0.0, 0.0, 0.0))
    d2, r2 = tufts(tuft_scale * 1.55, (.137, .291, 0.0))
    tuft = math_("MAXIMUM", d1, math_("MULTIPLY", d2, .85))       # tuft tips, dark partings
    tone = wsum((.6, r1), (.4, r2))                               # per-tuft yarn shade
    d3, r3 = tufts(tuft_scale * .37, (.511, .073, 0.0))           # ~1.2 cm tuft clusters (catalogue distance)
    if r29:
        # r29 (review f31: pile read as flat felt / painted noise at catalogue distance): chunky
        # ~7 mm tuft heads with deep partings, each tuft and each ~1.6 cm tuft cluster its own yarn
        # shade, so the nubby tufted structure survives at ~3 mm per pixel.
        mottle.inputs["Scale"].default_value = 15.0
        fibre = noise(1100.0, 3.0, .6).outputs["Fac"]
        # v2: the clusters read as painted mottle, so they are weaker; a heathered fleck yarn (a few
        # whole tufts in a pale contrast yarn, as in berber / heather wool) gives the pile its
        # visible yarn structure at catalogue distance.
        fac = wsum((.02, mottle.outputs["Fac"]), (.26, tone), (.10, r3), (.06, d3), (.42, tuft), (.14, fibre))
        if fleck:
            pick = math_("GREATER_THAN", r1, .9)
            fac = math_("ADD", fac, math_("MULTIPLY", math_("MULTIPLY", pick, d1), .75))
        for s in list(ramp.inputs["Fac"].links):
            lk.remove(s)
        lk.new(fac, ramp.inputs["Fac"])
        e = ramp.color_ramp.elements
        e[0].position = .34; e[-1].position = .70
        if fleck:
            from interior_engine.materials.pbr import rgba
            lt = tuple(e[-1].color)
            e.new(.80).color = lt
            e.new(.97).color = rgba(fleck)
        h = wsum((.52, tuft), (.12, fibre), (.10, tone), (.26, d3))
        for s in list(bump.inputs["Height"].links):
            lk.remove(s)
        lk.new(h, bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 1.0; bump.inputs["Distance"].default_value = bump_d
        for _ in range(5):
            for n in list(ns):
                if n.type in ("TEX_VORONOI", "MIX_RGB", "MIX", "MATH") and not any(o.is_linked for o in n.outputs):
                    ns.remove(n)
            for n in list(ns):
                if n.type == "TEX_NOISE" and n is not mottle and not any(o.is_linked for o in n.outputs):
                    ns.remove(n)
        pb.inputs["Roughness"].default_value = .95
        return m
    fibre = noise(1400.0, 3.0, .6).outputs["Fac"]                 # fibre ends
    # r28 (review f30: blotchy abrash noise, repeating star-like marks): the ~25 cm heather was
    # larger than the baked tile (~20 cm, set by this first noise's scale), so the crossfade drew
    # blotches that repeated every tile. Only an even, fine yarn texture remains: tufts, per-tuft
    # shade and fibre ends (all <= 1.2 cm), with a faint ~4 cm heather well inside the tile.
    mottle.inputs["Scale"].default_value = 15.0
    fac = wsum((.03, mottle.outputs["Fac"]), (.24, tone), (.14, r3), (.10, d3), (.31, tuft), (.18, fibre))
    for s in list(ramp.inputs["Fac"].links):
        lk.remove(s)
    lk.new(fac, ramp.inputs["Fac"])
    e = ramp.color_ramp.elements
    e[0].position = .26; e[-1].position = .74   # r28: crisper tuft / parting contrast (fine grain only)
    h = wsum((.50, tuft), (.20, fibre), (.12, tone), (.18, d3))
    for s in list(bump.inputs["Height"].links):
        lk.remove(s)
    lk.new(h, bump.inputs["Height"])
    bump.inputs["Strength"].default_value = .95; bump.inputs["Distance"].default_value = bump_d
    for _ in range(5):                                            # stock 3 mm cells / old mix: unused
        for n in list(ns):
            if n.type in ("TEX_VORONOI", "MIX_RGB", "MIX", "MATH") and not any(o.is_linked for o in n.outputs):
                ns.remove(n)
    pb.inputs["Roughness"].default_value = .95
    return m


def _build_round(o, D, p):
    """rug/round (2026-11-19 repair r16). Review r15: pile read as cracked mosaic / pebble tiles
    (the cellular tuft clumps + dark groove faces drew a polygon network), the edge read as a flat
    dark plastic rim, and the cream accent ring as a hard jagged stripe. Now:
    - a velvety cut pile: smooth, low, irregular relief (no cell borders, no groove faces); the
      tuft grain comes from the wool material itself;
    - the whipped edge is a 3 cm rounded cord of slanted yarn wraps (1.9 cm pitch, real relief),
      in a deeper shade of the field wool (charcoal: contrasting tan), not a near-black band;
    - pattern=plain: no contrast stripe; two soft carved (high-low) channels inside the edge;
      pattern=border keeps the lower contrasting border band.
    Outer diameter is exactly D and the edge cord top is exactly `thickness` (tallest point)."""
    from interior_engine.catalog.items.tableware import material_variant
    from interior_engine.materials.pbr import rgba
    th, edge = p["thickness"], p["edge"]
    cw = p["colorway"]
    field, border = COLORWAYS[cw]
    framp, eramp, _ = ROUND_R14[cw]

    def wool(base, key, ramp, bump=.0025, sheen=.22):
        m = material_variant(base, key, ramp=ramp, bump_strength=1.0, bump_distance=bump)
        pb = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
        # r28 (review f30: no fibre shading at grazing angles): a real wool sheen, tinted with the
        # yarn's own light shade (so it lifts the colour instead of bleaching it).
        # r29: less sheen (it washed the tuft contrast out into a pale felt).
        pb.inputs["Sheen Weight"].default_value = sheen
        pb.inputs["Sheen Tint"].default_value = rgba(ramp[1])
        return m

    # r26 (review: cloudy felt field, hard dark outline edge): loop-pile field material, and the
    # whipped edge is self-coloured, only a shade deeper than the field (was 0.66 = near-black).
    # r27 (review r26: loop lattice = rubber bath mat; one flat sage): irregular low cut pile with
    # heathered yarn, plus a second, ~5 % deeper dye lot laid in as soft large-scale abrash patches
    # (stochastic per-triangle dither across ~15 cm transitions, so no hard outline).
    # r28 (review f30: blotchy abrash patches): one even dye lot, no per-triangle abrash dither.
    fleck = ROUND_R14[cw][2][0] if cw != "charcoal" else "#8A8780"
    fmat = _cut_pile(wool(field, "rug_round29_field_" + cw, framp, .0045, .1), 130.0, .0045, r29=True,
                     fleck=fleck) if framp else create(field)
    if cw in ("charcoal", "jute"):
        er = eramp
    else:
        # r29 (review f31: binding had no tonal separation from the field): a clearly deeper
        # self-coloured binding yarn, with darker partings between the wraps.
        er = tuple(_shade(c, .7) for c in framp)
    ebase = field if field != "jute_rug" else "wool_rug_charcoal"
    emat = wool(ebase, "rug_round29_edge_" + cw, er, .004, .12)
    pmat = wool(ebase, "rug_round29_edgepart_" + cw, tuple(_shade(c, .62) for c in er), .004, .05)
    bmat = create(border)
    R0 = D / 2
    whipped = edge == "whipped"
    # r29 (review f31: binding ~1.3 cm, nearly invisible): a 4 cm whipped binding
    bw = min(4.0, R0 * .08) if whipped else min(3.6, R0 * .12)   # edge width
    # r28 (review f30: the 1.4 cm cord stood far above a ~0.3 cm pile = a tray with a raised lip):
    # the pile is now the full thickness (tips at `thickness`, ~1.2 cm of pile over the backing),
    # and the edge binding stops 1.2 mm BELOW the pile tips. The pile rolls down into the binding
    # only over its last ~2 cm (a stitched seam, not a moat), ending inside the cord.
    et = th - .12                                      # edge binding top, just below the pile top
    bh = et
    ri = R0 - bw
    pk = th                                            # tallest tuft = thickness (bbox top)
    # r29 (review f31: flat felt): real tuft-clump relief (~2.5 mm over ~1.4 cm clumps) that
    # raking light picks out; still smooth noise (no cell borders).
    amp = min(.32, th * .23)
    zr = max(.3, et - .38)                             # pile height where it ends inside the edge
    re = ri + (.7 if whipped else .4)                  # pile sheet end radius (inside the edge)
    band = min(p["border_width"], D * .25) if p["pattern"] == "border" else 0.0
    rf = ri - band                                     # field radius
    top = max(.08, zr - .12)                           # hidden backing, below the pile everywhere
    n = 96
    back = slab(o, "pile", [((ri - .05) * math.cos(2 * math.pi * k / n), (ri - .05) * math.sin(2 * math.pi * k / n)) for k in range(n)],
                0, top, border if band else field, min(4.0, top * 4.0))
    back.data.materials[0] = bmat if band else fmat

    def zfun(x, y, rr):
        s = _ss((re - rr) / 1.6)                       # roll down into the binding at the rim
        v = .7 * _noise(x, y, 1.25) + .3 * _noise(x + 39.5, y - 301.1, 3.6)
        z = pk - amp + amp * v
        if band:
            z -= .22 * th * _ss((rr - rf + .5) / 1.0)  # the border band sits lower
        return zr + s * (z - zr)

    def matfun(rr):
        return 1 if band and rr > rf else 0

    sheet = _tuft_disc(o, "surface_relief", re, zfun, matfun, [field, border], dr=.42, dt=.5)
    # r29: the deeper tuft noise never quite reaches 1, so lift the sheet until its tallest tuft is
    # exactly `thickness` (bbox top), as before.
    vs = sheet.data.vertices
    dz = pk / 100 - max(v.co.z for v in vs)
    for v in vs:
        v.co.z += dz
    sheet.data.materials[0] = fmat
    sheet.data.materials[1] = bmat if band else fmat
    if whipped:
        ring = _whip_cord(o, "edge_binding", R0, bw, et, min(.07, th * .05), 1.9, field, parting=pmat)
    else:
        g = R0 - bw * .68                              # stitch groove
        sec = [(ri, 0.0), (R0 - .3, 0.0), (R0 - .06, .2 * bh), (R0, .5 * bh), (R0 - .1, .8 * bh), (R0 - .4, .97 * bh),
               (R0 - .8, bh), (g + .22, bh), (g + .1, bh - .09), (g - .1, bh - .09), (g - .22, bh),
               (ri + .7, bh), (ri + .3, .94 * bh), (ri + .08, .78 * bh), (ri, .45 * bh)]
        ring = _edge_ring(o, "edge_binding", sec, field, 256)
    ring.data.materials[0] = emat


def _attach(targets, ext, under, rule):
    return {"targets": targets, "extend_cm": {k: round(v, 2) for k, v in ext.items()}, "under_cm": round(under, 2), "size_rule": rule}


RECT_RULE = "rug = footprint of the target group + extend_cm per side; the main sofa's / chairs' front legs sit under_cm onto the rug"


def rect_rug(p):
    o = root("rug_rect")
    _build(o, lambda w, d: outline_rrect(w, d, CORNER), p["width"], p["depth"], p)
    set_dynamic(o, attach=_attach(["sofa", "coffee_table", "chair"],
                                  {"left": p["extend_side"], "right": p["extend_side"], "front": p["extend_front"], "back": 0},
                                  p["under_depth"], RECT_RULE))
    return o


def round_rug(p):
    o = root("rug_round")
    D = p["diameter"]
    _build_round(o, D, p)
    e = p["extend"]
    set_dynamic(o, attach=_attach(["table", "coffee_table"], {"left": e, "right": e, "front": e, "back": e}, 0,
                                  "rug diameter = target table diameter (or diagonal) + 2 * extend; dining: extend >= 60 so pulled-out chairs stay on the rug"))
    return o


def runner(p):
    o = root("rug_runner")
    _build(o, lambda w, d: outline_rrect(w, d, CORNER), p["length"], p["width"], p, False)
    e = p["extend_end"]
    set_dynamic(o, attach=_attach(["bed", "kitchen_counter", "corridor"], {"left": e, "right": e, "front": 0, "back": 0}, 0,
                                  "runner along the long side of the target (bed side / counter / corridor), long axis parallel to it, extend_cm past each end of the target length"))
    return o


def install(register):
    def common(colorway, pattern, edge, edges):
        return {"thickness": number("thickness", 1.4, 0.6, 3.0, "Pile thickness (flatweave ~0.6, wool tufted 1.2-2, shag 3)"),
                "colorway": choice(colorway, list(COLORWAYS), "Field colour (border / binding take a matching contrast)"),
                "pattern": choice(pattern, ["plain", "border"], "Plain field, or a raised (carved) field inside a contrasting border band"),
                "border_width": number("border_width", 12, 4, 30, "Border band width (pattern=border)"),
                "edge": choice(edge, edges, "Edge finish: flat bound tape, round whipped cord, or bound + fringe on the short ends")}

    def meta(w, d, th, desc):
        return {"bbox_cm": {"min": [-w / 2, -d / 2, 0], "max": [w / 2, d / 2, th], "size": [w, d, th]},
                "mount": "floor", "clearance_cm": {"door_sweep": 1.5}, "support_surfaces": [], "role": "rug", "description": desc}

    def attach_rule(desc, funcs):
        return [{"relation": "attach_to", "description": desc, "room_functions": funcs},
                {"relation": "floor", "description": "Lies flat on the floor; furniture legs may stand on it; keep door sweeps clear (rug thickness + 0.5 cm)"}]

    rp = {"width": number("width", 240, 140, 400, "Stand-alone length (x, long side)"),
          "depth": number("depth", 170, 90, 300, "Stand-alone width (y)"),
          **common("oat", "border", "bound", ["bound", "whipped", "fringe"]),
          "extend_side": number("extend_side", 25, 0, 80, "Attach: extension past the target group on the left and right"),
          "extend_front": number("extend_front", 30, 0, 100, "Attach: extension past the front of the coffee table / seating group"),
          "under_depth": number("under_depth", 20, 0, 60, "Attach: how far the sofa / chair front legs sit on the rug")}
    register("rug", "rect", rect_rug, rp, meta(240, 170, 1.4, "Rectangular wool rug: pile, soft edge, bound / whipped / fringed finish, optional carved border."),
             attach_rule("Follows the living seating group (sofa + coffee table + chairs): centred under the coffee table on the sofa axis, size = group footprint + extend_side / extend_front; sofa front legs on the rug by under_depth", ["living", "multi_use", "bedroom"]),
             catalog_label_params=["width", "depth", "thickness", "edge"])

    op = {"diameter": number("diameter", 200, 90, 300, "Stand-alone diameter"),
          **common("sage", "plain", "whipped", ["bound", "whipped"]),
          "extend": number("extend", 60, 0, 100, "Attach: extension past the target table edge on every side")}
    # r9: the outer diameter is exactly `diameter`, the tallest tuft exactly `thickness`
    register("rug", "round", round_rug, op, meta(200, 200, 1.4, "Round hand-tufted wool rug: plain field of soft irregular tuft clumps, wide darker whipped (or bound) edge, optional contrasting border band."),
             attach_rule("Follows a round table (dining: extend >= 60 cm for chair pull-back) or a round coffee table / reading chair; concentric with the target", ["dining", "living", "multi_use", "bedroom"]),
             catalog_label_params=["diameter", "thickness", "edge"])

    np_ = {"length": number("length", 240, 150, 450, "Stand-alone length (x)"),
           "width": number("width", 75, 55, 100, "Width (y)"),
           **common("jute", "plain", "fringe", ["bound", "whipped", "fringe"]),
           "extend_end": number("extend_end", 10, 0, 60, "Attach: extension past each end of the target length")}
    register("rug", "runner", runner, np_, meta(240, 75, 1.4, "Runner (flatweave jute or wool) for bed sides, kitchen and corridors."),
             attach_rule("Follows the long side of a bed (one per side, foot end flush with or past the bed foot), a kitchen counter or a corridor; long axis parallel to the target", ["bedroom", "kitchen", "corridor", "multi_use"]),
             catalog_label_params=["length", "width", "colorway", "edge"])

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_irregular(params):
    return _group05_create(367, params)
