"""顶角石膏线（空心背）：冠顶直角挂边 + 凹槽压珠 + 反曲线主面 + 直角腰线 + 馒头线/凹弧床线 + 方脚；背面墙、顶两处贴合面成直角。

A sprung, hollow-backed crown cornice as cast in plaster / PU, 220 x 8 x 10 cm by default: a 220 cm
run along the wall-ceiling junction, projecting 8 cm from the wall at the ceiling and dropping 10 cm
down the wall.  Contract frame: X along the run, front = local -Y (the room), the wall plane is
y = +D/2 and the ceiling plane z = 0, the cornice hangs down to z = -H.

Cross-section (u = distance from the wall, v = distance below the ceiling), top to bottom, a full
classical crown order so the face reads as a sequence of lit bands and shadow lines rather than one
soft cove:
  * ceiling land   a flat strip lying in the ceiling plane (v = 0) at the front;
  * crown fillet   a square vertical fillet 1 cm deep against the ceiling, with a soffit under it
                   (first shadow line);
  * quirked bead   a 1.2 cm half-round bead set 3 mm back from the fillet face under a 3 mm quirk,
                   then a 4.5 mm soffit (second shadow line) and a 3 mm square neck;
  * cyma recta     the main face, an S-curve at about 55 deg: a cove (concave, in shadow) turning
                   into an ovolo (convex, catching the light), 20 % of its chord off the chord;
  * waist fillet   a 1.3 cm square, front-facing fillet (corona) under the cyma and a 7 mm deep soffit
                   (third, strongest shadow line);
  * bed mould      a 1.3 cm quarter-round ovolo, a 2 mm soffit and a 0.9 cm cove running into a
                   4.5 mm square foot, ending in a flat underside of 0.16 D (1.28 cm);
  * wall land      a flat strip lying in the wall plane (u = 0);
  * hollow back    a flat back face at the spring angle joining the two lands, so the cornice is a
                   cast shell: its thinnest point is exactly finish_thickness_cm (1.4 cm), and the
                   wall-ceiling corner behind it is an open triangular void, as on a real
                   hollow-backed plaster or PU crown.
The wall land and the ceiling land are the two back contact faces.  They are exact planes on
y = +D/2 and z = 0, so they meet the host at a true right angle (their normals are +Y and +Z).
Every exposed arris of the profile is rounded with a real 1 mm radius (inside corners 0.6 mm) and
both saw-cut ends carry a 0.6 mm chamfer, so no edge renders knife-sharp.  The long faces are
smooth-shaded; only true corners are marked sharp.

Construction: two closed manifold solids.  The cornice shell is one extrusion of the outline above
with flat, ear-clipped end caps (the ends are clean square cuts that show the full profile and the
hollow back; a corner mitre is cut from the length on site).  The bead is run separately and glued
on, as an applied bead on a built-up cornice: its back is bedded 0.3 mm into the flat seat left for
it in the shell (a glue bed, with the back corners chamfered so no bead face is coplanar with a shell
face), and the quirk above it stays open.  Apart from that glue bed nothing interpenetrates.

Material: the contract slot 装饰线条 (proposed default ivory_plaster), a warm-ivory matte-eggshell
paint over plaster: a faint cloudy tone and stipple in the colour image and a shallow orange-peel
relief as a normal image (see paint_finish), on authored UVs that run along the length and round the
profile, so the finish has no seams along the mouldings.

Geometry is authored in final centimetres and mapped back through the contract calibration, so both
the default fit and the calibrated fit used for edited parameters land exactly on the contract box
[-W/2, -D/2, -H] .. [W/2, D/2, 0].  width_cm / surface_length_cm set the run length (the cornice and
the outline share both ends), depth_cm the projection, height_cm the drop (the cyma takes up the
change), finish_thickness_cm the shell thickness (it moves the hollow back and so the land widths);
fillets, beads and bevels keep their real size.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------------------- profile constants (cm)
TOP_FILLET = 1.00        # square crown fillet against the ceiling
BEAD_SET = 0.30          # bead face set back behind the fillet face
BEAD_R = 0.60            # applied half-round bead
QUIRK = 0.30             # open quirk between the fillet soffit and the bead
BEAD_SOFFIT = 0.45       # soffit under the bead (second shadow line)
NECK = 0.30              # square neck above the cyma
OGEE_SHARE = 0.20        # cyma amplitude as a share of its chord
OGEE_STEPS = 48
OGEE_LEAD = 0.035         # first cyma sample, as a share of the chord
MID_FILLET = 1.30        # square fillet under the cyma (front-facing band)
MID_SOFFIT = 0.70        # deep soffit under that fillet (third shadow line)
OVOLO_R = 1.30           # quarter-round ovolo of the bed mould
LOW_SOFFIT = 0.20        # short soffit between ovolo and cove
COVE_R = 0.90            # cove of the bed mould
FOOT = 0.45              # square foot down to the underside
UNDERSIDE = 0.16         # flat underside, as a share of the projection D
BEAD_BED = 0.03          # applied bead bedded 0.3 mm into its seat (no coincident faces)
BEAD_BACK_CUT = 0.15     # bevelled back corners of the bead (buried in the seat)
ROUND_CONVEX = 0.10      # arris radius
ROUND_CONCAVE = 0.06     # inside-corner radius
END_CHAMFER = 0.06       # saw-cut ends
SHARP_DEG = 30.0         # longitudinal edges sharper than this stay sharp
MIN_LAND = 0.7           # lands never narrower than this


# ---------------------------------------------------------------------------- 2D helpers
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _norm(a):
    n = math.hypot(a[0], a[1])
    return (a[0] / n, a[1] / n)


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _area(poly):
    return .5 * sum(_cross(p, q) for p, q in zip(poly, poly[1:] + poly[:1]))


def arc(center, radius, a0, a1, steps):
    return [(center[0] + radius * math.cos(a0 + (a1 - a0) * k / steps),
             center[1] + radius * math.sin(a0 + (a1 - a0) * k / steps)) for k in range(steps + 1)]


def rounded(points, radii):
    """Replace each corner i with radius radii[i] > 0 by a tangent arc (closed polygon)."""
    n = len(points)
    out = []
    for i, p in enumerate(points):
        r = radii[i]
        if r <= 0:
            out.append(p)
            continue
        a, c = points[i - 1], points[(i + 1) % n]
        d1, d2 = _norm(_sub(p, a)), _norm(_sub(c, p))
        turn = math.atan2(_cross(d1, d2), d1[0] * d2[0] + d1[1] * d2[1])
        if abs(turn) < math.radians(2):
            out.append(p)
            continue
        tl = r * math.tan(abs(turn) / 2)
        lim = .45 * min(math.dist(a, p), math.dist(p, c))
        if tl > lim:
            tl = lim
            r = tl / math.tan(abs(turn) / 2)
        t1 = (p[0] - d1[0] * tl, p[1] - d1[1] * tl)
        side = 1 if turn > 0 else -1
        centre = (t1[0] - side * d1[1] * r, t1[1] + side * d1[0] * r)
        a0 = math.atan2(t1[1] - centre[1], t1[0] - centre[0])
        steps = max(2, math.ceil(math.degrees(abs(turn)) / 22.5))
        out.extend(arc(centre, r, a0, a0 + turn, steps))
    return out


def inset(poly, e):
    """Offset a CCW polygon inward by e (miter, limited)."""
    n = len(poly)
    out = []
    for i, p in enumerate(poly):
        a, c = poly[i - 1], poly[(i + 1) % n]
        d1, d2 = _norm(_sub(p, a)), _norm(_sub(c, p))
        n1, n2 = (-d1[1], d1[0]), (-d2[1], d2[0])          # left (inward) normals
        m = (n1[0] + n2[0], n1[1] + n2[1])
        ml = math.hypot(*m)
        if ml < 1e-9:
            m, ml = n1, 1.0
        m = (m[0] / ml, m[1] / ml)
        k = e / max(.35, m[0] * n1[0] + m[1] * n1[1])
        out.append((p[0] + m[0] * k, p[1] + m[1] * k))
    return out


def ear_clip(poly):
    """Triangulate a simple CCW polygon; returns CCW index triples."""
    idx = list(range(len(poly)))
    tris = []

    def inside(p, a, b, c):
        return (_cross(_sub(b, a), _sub(p, a)) > 1e-12 and _cross(_sub(c, b), _sub(p, b)) > 1e-12
                and _cross(_sub(a, c), _sub(p, c)) > 1e-12)

    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        best = None
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            cr = _cross(_sub(b, a), _sub(c, b))
            if cr <= 1e-12:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            # prefer the fattest ear (keeps caps free of slivers)
            la, lb, lc = math.dist(a, b), math.dist(b, c), math.dist(c, a)
            q = cr / max(1e-12, la * la + lb * lb + lc * lc)
            if best is None or q > best[0]:
                best = (q, k)
        if best is None:
            # numerically flat leftovers: take the most convex vertex
            k = max(range(m), key=lambda k: _cross(_sub(poly[idx[k]], poly[idx[k - 1]]),
                                                    _sub(poly[idx[(k + 1) % m]], poly[idx[k]])))
        else:
            k = best[1]
        tris.append((idx[k - 1], idx[k], idx[(k + 1) % m]))
        idx.pop(k)
    tris.append(tuple(idx))
    return tris


# ---------------------------------------------------------------------------- the section
def section(D, H, t):
    """Shell outline (u from wall, v below ceiling), the bead outline, and the back geometry."""
    cb = D - BEAD_SET - BEAD_R             # seat plane = flat back of the bead
    vt = TOP_FILLET + QUIRK                # bead top
    vb = vt + 2 * BEAD_R                   # bead bottom
    A0 = (D, 0.0)
    A1 = (D, TOP_FILLET)
    Q = (cb, TOP_FILLET)                   # fillet soffit ends at the seat plane
    T = (cb, vt)                           # seat (covered by the bead) from here ...
    Bb = (cb, vb)                          # ... to here
    S0 = (cb - BEAD_SOFFIT, vb)
    S = (S0[0], vb + NECK)                 # cyma starts under the neck
    # Bed mould, worked up from the underside: foot, cove, soffit, ovolo, soffit, fillet.
    C1 = (UNDERSIDE * D, H - FOOT)         # cove meets the foot (tangent)
    cc = (C1[0] + COVE_R, C1[1])           # cove centre
    C0 = (cc[0], C1[1] - COVE_R)           # cove meets the low soffit (tangent)
    O1 = (C0[0] + LOW_SOFFIT, C0[1])       # ovolo meets the low soffit (tangent)
    oc = (O1[0], O1[1] - OVOLO_R)          # ovolo centre
    O0 = (oc[0] + OVOLO_R, oc[1])          # ovolo meets the mid soffit (tangent, vertical)
    F1 = (O0[0] + MID_SOFFIT, O0[1])       # mid fillet foot
    E = (F1[0], F1[1] - MID_FILLET)        # cyma ends on top of the mid fillet
    chord = _sub(E, S)
    L = math.hypot(*chord)
    n_out = (chord[1] / L, -chord[0] / L)  # normal toward the room (+u, +v)
    if n_out[0] < 0:
        n_out = (-n_out[0], -n_out[1])
    A = OGEE_SHARE * L
    ogee = []
    # The first sample sits OGEE_LEAD along the chord, so the 1 mm arris round at S has room (an
    # ogee sample closer than that would shrink the round below the 0.6 mm end chamfer).
    for k in range(OGEE_STEPS - 1):
        s = OGEE_LEAD + (1 - OGEE_LEAD) * k / (OGEE_STEPS - 1)
        off = -A * math.sin(2 * math.pi * s)          # cove (into the shell) above, ovolo below
        ogee.append((S[0] + chord[0] * s + n_out[0] * off, S[1] + chord[1] * s + n_out[1] * off))
    ovolo = arc(oc, OVOLO_R, 0.0, math.pi / 2, 10)[1:-1]          # convex, front -> down
    cove = arc(cc, COVE_R, -math.pi / 2, -math.pi, 8)[1:-1]        # concave, down -> front
    B4 = (C1[0], H)
    B5 = (0.0, H)
    # Hollow back: a flat at the spring angle (parallel to the cyma chord), placed so the thinnest
    # point of the shell is exactly t.
    front = [A0, A1, Q, T, Bb, S0, S] + ogee + [E, F1, O0] + ovolo + [O1, C0] + cove + [C1, B4]
    reach = min(p[0] * n_out[0] + p[1] * n_out[1] for p in front)
    back = reach - t
    uc = min(back / n_out[0], D - MIN_LAND)          # back flat meets the ceiling plane
    vw = min(back / n_out[1], H - MIN_LAND)          # back flat meets the wall plane
    BW = (0.0, vw)
    BC = (uc, 0.0)
    pts, rad = [], []

    def put(p, rr):
        pts.append(p)
        rad.append(rr)

    put(A0, ROUND_CONVEX); put(A1, ROUND_CONVEX); put(Q, ROUND_CONCAVE); put(T, 0.0); put(Bb, 0.0)
    put(S0, ROUND_CONCAVE); put(S, ROUND_CONVEX)
    for p in ogee:
        put(p, 0.0)
    put(E, ROUND_CONCAVE); put(F1, ROUND_CONVEX); put(O0, ROUND_CONCAVE)
    for p in ovolo:
        put(p, 0.0)
    put(O1, 0.0); put(C0, 0.0)
    for p in cove:
        put(p, 0.0)
    put(C1, 0.0); put(B4, ROUND_CONVEX); put(B5, ROUND_CONVEX)
    put(BW, ROUND_CONVEX); put(BC, ROUND_CONVEX)
    shell = rounded(pts, rad)
    # The bead's back is bedded BEAD_BED into the shell (glued into its seat), with its two back
    # corners chamfered away, so no bead face is coplanar with a shell face: the bead surface leaves
    # the shell exactly along the seat edges T and Bb.
    bead = arc((cb, vt + BEAD_R), BEAD_R, -math.pi / 2, math.pi / 2, 16)
    bead += [(cb - BEAD_BED, vb - BEAD_BACK_CUT), (cb - BEAD_BED, vt + BEAD_BACK_CUT)]
    # distance of every front point from the back flat (the thinnest is the shell thickness)
    bx, by = BC[0] - BW[0], BC[1] - BW[1]
    bl = math.hypot(bx, by)
    gap = min(abs(_cross((bx / bl, by / bl), _sub(p, BW))) for p in front)
    info = dict(uc=uc, vw=vw, ceiling_land=D - uc, wall_land=H - vw, amplitude=A, chord=L,
                chord_deg=math.degrees(math.atan2(chord[1], -chord[0])), min_thickness=gap,
                underside=C1[0], cyma=(S, E))
    return shell, bead, info


# ---------------------------------------------------------------------------- 3D extrusion
def extrude(outline, x0, x1, e):
    """Closed prism along X with chamfered ends.  outline: CCW list of (y, z).  Returns verts, faces,
    flat face indices and sharp edges (as vertex pairs)."""
    n = len(outline)
    cap = inset(outline, e)
    rings = [(cap, x0), (outline, x0 + e), (outline, x1 - e), (cap, x1)]
    verts = []
    for poly, x in rings:
        verts.extend((x, y, z) for y, z in poly)
    faces, flat = [], set()
    for ring in range(3):
        a, b = ring * n, (ring + 1) * n
        for i in range(n):
            j = (i + 1) % n
            if ring != 1:
                flat.add(len(faces))
            faces.append((a + i, a + j, b + j, b + i))
    tris = ear_clip(cap)
    for tri in tris:                                       # -X end: reversed
        flat.add(len(faces))
        faces.append((tri[2], tri[1], tri[0]))
    for tri in tris:                                       # +X end
        flat.add(len(faces))
        faces.append(tuple(3 * n + k for k in tri))
    sharp = set()
    for ring in range(4):
        base = ring * n
        for i in range(n):
            sharp.add(frozenset((base + i, base + (i + 1) % n)))
    for i in range(n):
        d1 = _norm(_sub(outline[i], outline[i - 1]))
        d2 = _norm(_sub(outline[(i + 1) % n], outline[i]))
        ang = math.degrees(abs(math.atan2(_cross(d1, d2), d1[0] * d2[0] + d1[1] * d2[1])))
        if ang > SHARP_DEG:
            sharp.add(frozenset((n + i, 2 * n + i)))
    return verts, faces, flat, sharp


def thickness_of(params, layout):
    t = params.get('finish_thickness_cm')
    if t is None:
        try:
            t = float(layout['detail']['default'])
        except Exception:
            t = 1.4
    return float(t)


def profile_uv(outline, faces, verts):
    """Per-corner UVs in metres for an extrude() prism: U runs along the length (X), V is the
    arc length round the profile, so paint texture flows unbroken over every moulding (no
    box-projection seams along the curves).  The V seam sits on outline vertex 0, which parts()
    puts on a hidden back face.  End caps take their own (Y, Z)."""
    n = len(outline)
    acc = [0.0]
    for i in range(1, n + 1):
        acc.append(acc[-1] + math.dist(outline[i - 1], outline[i % n]))
    out = []
    for f in faces:
        if len(f) == 3:
            out.append([(verts[k][1] / 100, verts[k][2] / 100) for k in f])
            continue
        ks = [k % n for k in f]
        lo = min(ks)
        wrap = max(ks) - lo > 1                         # the quad that closes the loop
        out.append([(verts[k][0] / 100, (acc[n] if wrap and k % n == lo else acc[k % n]) / 100)
                    for k in f])
    return out


def parts(w, d, h, t):
    """[(name, verts cm in the contract frame, faces, flat faces, sharp edges, corner UVs m)],
    section info."""
    t = max(.6, min(t, .3 * min(d, h)))
    shell, bead, info = section(d, h, t)
    out = []
    for name, outline in (('crown.ogee.cornice', shell), ('ceiling.bead', bead)):
        yz = [(d / 2 - u, -v) for u, v in outline]       # 180 deg turn of (u, v): stays CCW
        if _area(yz) < 0:
            yz.reverse()
        # Start the loop on the hidden back (wall land top / bead back), where the UV seam is.
        k0 = max(range(len(yz)), key=lambda i: (round(yz[i][0], 6), yz[i][1]))
        yz = yz[k0:] + yz[:k0]
        verts, faces, flat, sharp = extrude(yz, -w / 2, w / 2, END_CHAMFER)
        out.append((name, verts, faces, flat, sharp, profile_uv(yz, faces, verts)))
    return out, info


# ---------------------------------------------------------------------------- paint finish
PAINT_SRGB = 'eae6d6'    # warm ivory (PALETTE ivory)
PAINT_ROUGH = .60        # matte-eggshell paint over plaster
HALF = 512               # texels per half export tile (the image is 2 x 2 periods, 1024 px)


def _noise(rng, cu, cv, n=HALF):
    """Periodic smooth noise (n x n, unit std); cu / cv = correlation lengths in texels along
    U (the run) and V (round the profile)."""
    import numpy as np
    k = np.fft.fftfreq(n)
    filt = np.exp(-.5 * ((2 * math.pi * k[None, :] * cu) ** 2 + (2 * math.pi * k[:, None] * cv) ** 2))
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filt).real
    return (f - f.mean()) / (f.std() + 1e-9)


def _image(name, rgb, data):
    import bpy
    import numpy as np
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    s = 2 * rgb.shape[0]
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(rgb, 0, 1), (2, 2, 1))
    img = bpy.data.images.new(name, width=s, height=s, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def paint_finish(mat):
    """Painted plaster instead of a flat colour: a faint cloudy tone (+-1 %), a fine stipple in the
    colour and a shallow orange-peel relief with a few soft lengthwise drag marks from the running
    template, as a tangent normal image.  At the exporter's 0.25 m tile the 1024 px image gives
    about 41 texels per cm, so the stipple is still crisp in the 45 cm shot."""
    import numpy as np
    if mat is None:
        return
    mat.use_nodes = True
    if any(nd.type == 'TEX_IMAGE' for nd in mat.node_tree.nodes):
        return                                    # already finished (second part, same paint)
    nt = mat.node_tree
    p = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
    rng = np.random.default_rng(390)
    tone = _noise(rng, 70, 70)                    # ~17 mm clouds
    stipple = _noise(rng, 1.2, 1.2)
    shade = 1 + .010 * tone + .006 * _noise(rng, 6, 6) + .005 * stipple
    tint = np.array([int(PAINT_SRGB[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    col = nt.nodes.new('ShaderNodeTexImage')
    col.image = _image('Texture_int_b_390_plaster', tint[None, None, :] * shade[:, :, None], False)
    col.extension = 'REPEAT'
    nt.links.new(col.outputs['Color'], p.inputs['Base Color'])
    height = _noise(rng, 2.2, 2.2) + .35 * _noise(rng, 9, 9) + .45 * _noise(rng, 60, 1.4)
    su = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .5
    sv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .5
    k = .045 / max(float(np.sqrt((su * su + sv * sv).mean())), 1e-9)   # rms slope 0.045
    nrm = np.stack([-su * k, -sv * k, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    rel = nt.nodes.new('ShaderNodeTexImage')
    rel.image = _image('Relief_int_b_390_plaster', nrm * .5 + .5, True)
    rel.extension = 'REPEAT'
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(rel.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = PAINT_ROUGH
    p.inputs['Metallic'].default_value = 0.0


# ---------------------------------------------------------------------------- build
def fit_of(n, dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def build(n, b):
    w, d, h = [float(v) for v in b.dims]
    t = thickness_of(b.params, b.layout)
    scale, shift = fit_of(n, b.dims)
    to_m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    paint = b.layout['material']['proposed_default']
    built, _ = parts(w, d, h, t)
    for name, verts, faces, flat, sharp, uvs in built:
        ob = b.create(name, [to_m(v) for v in verts], faces, paint, True, recalc=False)
        me = ob.data
        for poly in me.polygons:
            poly.use_smooth = poly.index not in flat
        attr = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
        attr.data.foreach_set('value', [frozenset((ed.vertices[0], ed.vertices[1])) in sharp for ed in me.edges])
        # Authored metre UVs (the exporter scales them by its material tile and adds the per-part
        # offset), so the paint relief runs along the length and round the profile.
        layer = me.uv_layers.new(name='authored_m')
        layer.data.foreach_set('uv', [c for corners in uvs for uv in corners for c in uv])
        me.update()
        paint_finish(me.materials[0] if me.materials else None)
