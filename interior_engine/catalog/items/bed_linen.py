"""S1 slot 61: filled duvet cover, shown turned down: a plump, softly billowed filled envelope with
rounded sewn edges whose head end is folded back over itself in one soft roll (repair r12)."""
import math
from interior_engine.catalog.modeling import root,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

def _outline(a, b, rc, step=4.0):
    """Rounded-rectangle core outline (half sizes a, b; corner radius rc), CCW seen from +Z,
    sampled by arc length. Returns [(x, y, nx, ny)] with outward unit normals."""
    rc = max(.5, min(rc, a - .5, b - .5))
    out = []
    def side(x0, y0, x1, y1, nx, ny):
        L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(math.ceil(L / step)))
        for i in range(n):
            t = i / n; out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny))
    def corner(cx, cy, a0):
        for i in range(6):
            ang = a0 + math.pi / 2 * i / 6
            out.append((cx + rc * math.cos(ang), cy + rc * math.sin(ang), math.cos(ang), math.sin(ang)))
    side(a, -(b - rc), a, b - rc, 1, 0); corner(a - rc, b - rc, 0)
    side(a - rc, b, -(a - rc), b, 0, 1); corner(-(a - rc), b - rc, math.pi / 2)
    side(-a, b - rc, -a, -(b - rc), -1, 0); corner(-(a - rc), -(b - rc), math.pi)
    side(-(a - rc), -b, a - rc, -b, 0, -1); corner(a - rc, -(b - rc), 1.5 * math.pi)
    return out


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _relief(x, y):
    """Deterministic duvet relief (cm inputs) -> (billow, crease).
    2026-11-17 review r7 (still a flat slab / mattress pad: one plateau with faint 1 cm wrinkles):
    - billow in about [-1, 1]: broad pillowy lumps 35-60 cm across (the filling settles unevenly);
    - crease in about [-.25, .9]: two families of soft pinched folds (34 / 23 cm apart, each ~9 cm
      wide, living in patches) on a warped domain, so no fold is straight.
    Nothing is narrower than ~9 cm: finer relief aliases on the 2.5 cm mesh into a wood-grain."""
    u = x + 10.0 * math.sin(y * .031 + 1.1) + 4.0 * math.sin(y * .083 + x * .02 + .5)
    v = y + 9.0 * math.sin(x * .027 + 2.0) + 4.0 * math.sin(x * .071 - y * .015 + 1.7)

    def ridge(t, wd):
        s = math.sin(t) / wd
        return math.exp(-s * s)

    def patch(t):
        return .5 + .5 * math.sin(t)

    billow = (.5 * math.sin(u * .101 + 1.3) * math.sin(v * .131 + .4) + .32 * math.sin((u * .6 + v * .8) * .17 + 2.1)
              + .18 * math.sin((u * .9 - v * .45) * .23 + .7))
    f1 = ridge((u * .74 + v * .67) * math.pi / 34.0, .6) * (.25 + .75 * patch(x * .017 - y * .012 + .6))
    f2 = ridge((-u * .42 + v * .91) * math.pi / 23.0 + 1.0, .7) * (.15 + .85 * patch(x * .013 + y * .019 + 2.9))
    crease = .55 * f1 + .45 * f2 - .25
    return billow, crease


PIPING = {"linen": "fabric_ink", "cotton": "fabric_ink", "velvet": "linen"}


def _band(V, F, x0, x1, y0, y1, nx, ny, ztop, zbot):
    """Closed thin slab whose top and bottom follow height functions ztop(x, y) / zbot(x, y)."""
    def grid(fz):
        base = len(V)
        for j in range(ny + 1):
            y = y0 + (y1 - y0) * j / ny
            for i in range(nx + 1):
                x = x0 + (x1 - x0) * i / nx
                V.append((x, y, fz(x, y)))
        return base
    T, B = grid(ztop), grid(zbot)
    w = nx + 1
    for j in range(ny):
        for i in range(nx):
            a = j * w + i
            F.append((T + a, T + a + 1, T + a + w + 1, T + a + w))          # up
            F.append((B + a, B + a + w, B + a + w + 1, B + a + 1))          # down
    ring = [j * w for j in range(ny, -1, -1)] + [i for i in range(1, nx + 1)] +            [j * w + nx for j in range(1, ny + 1)] + [ny * w + i for i in range(nx - 1, 0, -1)]
    # ring: perimeter CCW seen from +Z (x0,y1 -> x0,y0 -> x1,y0 -> x1,y1 -> back)
    n = len(ring)
    for k in range(n):
        p, q = ring[k], ring[(k + 1) % n]
        F.append((T + q, T + p, B + p, B + q))


def _tube_loop(V, F, pts, rad, sides=8):
    """Closed round cord along a CCW (seen from +Z) loop of points lying roughly in a Z plane."""
    n = len(pts); base = len(V)
    for i in range(n):
        p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        tl = math.hypot(tx, ty) or 1.0
        sx, sy = ty / tl, -tx / tl                      # outward side of a CCW loop
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            c, s = rad * math.cos(ang), rad * math.sin(ang)
            V.append((p[0] + sx * c, p[1] + sy * c, p[2] + s))
    for i in range(n):
        A = base + i * sides; B = base + ((i + 1) % n) * sides
        for k in range(sides):
            k2 = (k + 1) % sides
            F.append((A + k, B + k, B + k2, A + k2))


def _duvet_fabric(fabric):
    """duvet_cover-only named variant "Interior/duvet_weave_linen" of the linen weave (same warp /
    weft graph and bake path; pbr.py and every other linen user are untouched). 2026-11-17 r9
    (review: flat beige with no visible weave or sheen = placeholder plane): washed slub linen -
    threads 4x coarser (about 6 mm, so the weave survives at bed distance), a deeper natural
    flax two-tone and a stronger thread bump. cotton / velvet are used as they are."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    if fabric != "linen":
        return create(fabric)
    name = "Interior/duvet_weave_linen"
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create(fabric).copy(); m.name = name
    nodes = list(m.node_tree.nodes)
    for nd in nodes:
        if nd.type == "TEX_WAVE":
            nd.inputs["Scale"].default_value = nd.inputs["Scale"].default_value * .25
    dark, light = "#8F7B5E", "#D3C2A4"
    cr = next((nd for nd in nodes if nd.type == "VALTORGB"), None)
    if cr is not None:
        cr.color_ramp.elements[0].color = rgba(dark)
        cr.color_ramp.elements[-1].color = rgba(light)
        m.diffuse_color = tuple((x + y) / 2 for x, y in zip(rgba(dark)[:3], rgba(light)[:3])) + (1.0,)
    bump = next((nd for nd in nodes if nd.type == "BUMP"), None)
    if bump is not None:
        bump.inputs["Strength"].default_value = .8
        bump.inputs["Distance"].default_value = .0008
    return m


def _edge_axis(lo, hi, step, ramp, ne=10):
    """Samples from lo to hi: about `step` apart in the middle, refined over the last `ramp` cm
    at both ends (ne steps, finest at the seam where the filled section turns vertical)."""
    L = hi - lo
    ramp = min(ramp, L / 3)
    mid = [lo + ramp + (L - 2 * ramp) * k / max(1, int(round((L - 2 * ramp) / step))) for k in range(max(1, int(round((L - 2 * ramp) / step))) + 1)]
    head = [lo + ramp * (k / ne) ** 1.6 for k in range(ne)]
    tail = [hi - ramp * (k / ne) ** 1.6 for k in range(ne - 1, -1, -1)]
    return head + mid + tail


def _loft(e, E):
    """Thickness factor of a filled cover at e cm in from its sewn seam (0 at the seam)."""
    t = max(0.0, min(1.0, e / E))
    return (1 - (1 - t) ** 3) ** (1 / 3)


def generate(p):
    """2026-11-18 repair r12. Seven rounds of a flat lofted slab with quilting, a buttoned flap
    and contrast piping were rejected (a 10 cm board with faint puffs, no weave, pasted-on
    buttons, a hard outline). This is the conventional catalogue view of a filled duvet cover
    instead: the cover lies on its bed with the head end TURNED DOWN - folded back over itself
    in one soft roll - so the photograph shows the duvet's real loft and the fabric bending.
    - one closed, smooth-shaded filled envelope swept along a side-view path (flat layer ->
      half-round fold of radius h/2 + .3 -> the turned-back layer lying on top, 40 cm long);
    - the filling is plump in the middle and runs out to a soft knife-edge seam over the last
      12 cm on every side (no piping, no flap, no buttons - the closure sits underneath);
    - broad, low billows of the filling (thickness 90-100 %), never quilted pockets;
    - the two layers never touch (>= 0.6 cm gap), the bottom rests on z = 0;
    - linen = the duvet-only coarse slub weave variant (_duvet_fabric).
    width / depth = the cover itself (the unfolded length is exactly `depth`); height = the
    filled thickness of one layer."""
    w, d, h = p["width"], p["depth"], p["height"]
    o = root("bed_linen_duvet_cover")
    fabric = p["fabric"]
    a = w / 2
    g = .6                                           # gap under the turned-back layer
    rc = (h + g) / 2                                 # fold radius of the mid-surface
    Lf = min(40.0, d * .22)                          # turned-back length
    L1 = d - math.pi * rc - Lf                       # flat lower layer
    E = min(12.0, a * .3, L1 * .3)                   # seam run-out
    S = d
    ss = _edge_axis(0.0, S, 1.6, E)
    a0, a1 = L1, L1 + math.pi * rc
    nfold = max(16, int(round(math.pi * rc / .6)))
    ss = sorted(set([round(x, 6) for x in ss if not (a0 - .4 < x < a1 + .4)] + [a0 + (a1 - a0) * k / nfold for k in range(nfold + 1)]))
    y0 = -L1 / 2 - rc / 2                            # roughly centres the folded footprint

    # Per column x the lower layer lies on z = 0 (its top bulges by the local thickness t), the
    # turned-back layer lies on z = h + g, and the mid-surface turns through a half-round of
    # radius rc between them; the fold thickness is h * loft(x). Toward the sewn seam both faces
    # roll in (the underside lifts by up to .3 h), so the seam is a soft rounded edge with no
    # flat face running into it.
    def station(sv, x, tf, t, base):
        if sv <= a0:
            return y0 + sv, base + t / 2, 0.0, 1.0
        if sv >= a1:
            return y0 + L1 - (sv - a1), h + g + base + t / 2, 0.0, -1.0
        ang = (sv - a0) / rc
        return y0 + L1 + rc * math.sin(ang), base + tf / 2 + rc - rc * math.cos(ang), -math.sin(ang), math.cos(ang)

    xs = _edge_axis(-a, a, 1.6, E)
    nu, nv = len(xs), len(ss)
    top, bot, V = {}, {}, []
    for j, sv in enumerate(ss):
        fs = _loft(min(sv, S - sv), E)
        upper = sv > a0
        near = _smooth(min(abs(sv - a0), abs(sv - a1)) / 10.0) if not (a0 < sv < a1) else 0.0
        for i, x in enumerate(xs):
            fx = _loft(a - abs(x), E)
            tf = h * fx
            base = .3 * h * (1 - fx * fs)
            rim = i in (0, nu - 1) or j in (0, nv - 1)
            if rim:
                py, pz, ny, nz = station(sv, x, 0.0, 0.0, .3 * h)
                top[i, j] = bot[i, j] = len(V); V.append((x, py, pz)); continue
            if a0 < sv < a1:
                t = tf
            else:
                bl, cr = _relief(x + (37.0 if upper else 0.0), y0 + (sv if not upper else L1 - (sv - a1)))
                t = h * fx * fs * (1 - near * (.05 - .05 * bl + .03 * max(0.0, cr)))
            t = min(h, max(.05, t))
            py, pz, ny, nz = station(sv, x, tf, t, base)
            top[i, j] = len(V); V.append((x, py + ny * t / 2, pz + nz * t / 2))
            bot[i, j] = len(V); V.append((x, py - ny * t / 2, pz - nz * t / 2))
    # rest on z = 0 and centre the folded footprint on y = 0
    ymin = min(v[1] for v in V); ymax = max(v[1] for v in V)
    cyy = (ymin + ymax) / 2
    V = [(x, y - cyy, z) for x, y, z in V]
    F = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            qt = (top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1])
            qb = (bot[i, j], bot[i, j + 1], bot[i + 1, j + 1], bot[i + 1, j])
            if i in (0, nu - 2) and j in (0, nv - 2):
                # corner cells: three seam vertices shared by both faces -> split through the
                # interior vertex (as cushion._body_pillow), never along the seam-to-seam diagonal
                for q in (qt, qb):
                    if (i == 0) == (j == 0):
                        F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
                    else:
                        F += [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
                continue
            F.append(qt); F.append(qb)
    cloth = _duvet_fabric(fabric)
    mesh_object(o, "filled_envelope", V, F, [fabric], smooth=True).data.materials[0] = cloth
    set_dynamic(o, component_rules={"topology": "filled_sewn_envelope_turned_down_fold",
        "material_slots": {"shell": fabric},
        "stretch_zone": ["width", "depth"], "not_physical_simulation": True})
    return o

def install(register):
    # 2026-11-17 review r3: 10 cm default loft (6 cm read as a board)
    w,d,h=200,220,10
    ps={"width":number("width",w,140,260,"Duvet cover outer width cm"),
        "depth":number("depth",d,180,260,"Duvet cover length cm"),
        "height":number("height",h,4,12,"Filled envelope thickness cm"),
        "fabric":choice("linen",["linen","cotton","velvet"],"Shell fabric PBR material")}
    # bbox = computed default build (r12): the cover (220 cm long unfolded) lies with its head end
    # turned back 40 cm over itself, so the folded footprint is 173.65 cm and the two layers
    # stand 2 h + 0.6 cm tall.
    md={"bbox_cm":{"min":[-100.0,-86.83,0],"max":[100.0,86.83,20.6],"size":[200.0,173.65,20.6]},
        "mount":"surface","role":"bedding","clearance_cm":{"front":0,"side":0,"behind":0},
        "support_surfaces":[],"description":"Filled duvet cover lying on the bed with the head end turned down: a plump, softly billowed envelope with rounded sewn edges, folded back over itself in one soft roll."}
    register("bed_linen","duvet_cover",generate,ps,md,
        [{"relation":"surface","description":"Place on mattress, not a load-bearing support."}],
        catalog_label_params=["width","depth","height","fabric"])
