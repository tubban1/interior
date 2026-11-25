"""Open metal wall sculpture: four nested hand-formed rings welded into one rigid piece by three
radial tie bars, a brass chevron welded inside the innermost ring, and three wall standoffs with
rosettes on the outer ring (wall on +Y).

2026-11-18 repair r11 (review: the three outer rings floated unconnected, rings were staggered
1 cm in depth with no joins, the brass V touched nothing, two small spacers sat far inside a
94 cm piece, the lowest ring dipped below z=0 and the wire read as a flat line drawing):
- all rings lie in one plane and are sized to the declared 80 x 75 cm (lowest point above 0);
- three tie bars at 90 / 210 / 330 degrees run radially from the inner to the outer ring, so
  every ring is welded to its neighbours (ring points at the same angle are collinear);
- the brass chevron's ends sit exactly on the innermost ring;
- standoffs carry the outer ring at the three tie bars (a stable three-point fixing);
- the metal is a Form-local satin variant of the trim finish so the rings catch highlights.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant, use_material
from interior_engine.catalog.items._decor import mesh_object

# 2026-11-19 r13 (review: the brass chevron floated inside the inner ring; the rings were round
# wire joined only by three spokes, reading as a trivet / grill): four hand-formed flat metal
# ribbon hoops nested eccentrically, the innermost brass, three standoffs on the outer hoop.
#
# 2026-11-19 r15 (review: brass hoop and inner hoops touched nothing but by crossing; only three
# standoffs, all on the outer hoop; ribbons read as thin flat machined rings in dark chrome):
# - every neighbouring pair of hoops is joined at its tangency by a welded clamp collar that
#   physically wraps both ribbons (sized from the real ribbon sections at that point);
# - every hoop now has its own wall standoff + rosette (6 in all), so the piece hangs rigidly;
# - the ribbons are hand-formed: the section twists between near face-on and near edge-on round
#   each hoop (a band that reads 1.5-4 cm wide from the front), the width swells, and the hoop
#   line wobbles slightly out of round;
# - the metal is a softer satin graphite (rougher, lighter ramp) instead of dark chrome.
#
# 2026-11-19 r17 (review: bands crossed each other at the lower left and read as tangled; the
# twist made the hoops look tilted at random angles; standoff pegs ended in bare discs in the air;
# the brass hoop hung on one small block):
# - the hoops are now one coplanar family of forged flat bars with a constant rounded-rectangle
#   section (no twist, no wobble), each internally tangent to the next, so no band ever crosses
#   another -- a clean eccentric "orbit" composition;
# - every tangency is wrapped by a long welded saddle collar enclosing both bars (brass for the
#   brass hoop), so each joint is visibly a forged weld;
# - each standoff is a tube hidden behind its bar, welded to it with a flange, ending on a square
#   wall plate fixed with two screws (a readable wall bracket instead of a floating disc).
#
# 2026-11-19 r19 (review: the coplanar round-section hoops ran tangent and fused over long arcs;
# every element was a uniform tube bent into a perfect ellipse; the clamps were placeholder cubes):
# - the hoops are now four OPEN hand-forged flat ribbons (broad face to the viewer, 0.8 cm thick)
#   whose width swells from tapered 1 cm tips to ~3.5 cm, whose line wobbles slightly out of round
#   and whose depth undulates gently; the arc openings are staggered round the piece;
# - neighbouring ribbons are nested eccentrically with a clear air gap everywhere, so no two
#   ribbons ever touch, run tangent or cross;
# - neighbours are joined by short forged back straps (rounded flat bar laid along the true
#   ribbon normal, welded behind both ribbons) instead of axis-aligned clamp boxes;
# - every ribbon keeps its own wall bracket (flange, standoff tube, wall plate, two screws).
HOOPS = (
    # radius, centre offset from the next-outer hoop (len, deg), arc gap (from, to deg), max width
    (.97, (0.0, 0), (28, 62), 3.6),
    (.72, (.075, 235), (150, 195), 3.4),
    (.50, (.065, 20), (300, 340), 3.0),
    (.30, (.055, 200), (62, 108), 3.2),
)
# r20: straps moved off the free tips (two landed at u~0.03 on the inner ribbon of their pair).
STRAPS = ((0, 232), (0, 268), (1, 15), (1, 52), (2, 168), (2, 238))    # (outer hoop k, angle)
# r20: standoffs are placed by ribbon parameter u (0 = one free tip, 1 = the other) well inside
# each ribbon body and clear of the back straps, never at a free tip.
STANDOFFS = ((0, .15), (0, .32), (0, .84), (1, .37), (2, .42), (3, .66))
T = .8        # ribbon thickness (cm)
TIP = 1.0     # ribbon width at the tapered tips (cm)
SW = 1.7      # strap width (cm)
SX, SZ = 40.0, 37.5


def _centres():
    c, out = (0.0, 0.0), []
    for r, (ln, deg), _, _ in HOOPS:
        a = math.radians(deg)
        c = (c[0] + ln * math.cos(a), c[1] + ln * math.sin(a))
        out.append(c)
    return out


CENTRES = _centres()


def _raw(k, f):
    """Raw (un-normalised, cm) centreline point of hoop k at angle f (radians)."""
    r = HOOPS[k][0] * (1 + .016 * math.sin(3 * f + 1.3 * k + .4) + .009 * math.sin(5 * f + 2.1 * k))
    cx, cz = CENTRES[k]
    return (cx + r * math.cos(f)) * SX, (cz + r * math.sin(f)) * SZ


def _yc(k, f):
    return .2 * math.sin(2 * f + 1.7 * k)


def _span(k):
    g0, g1 = HOOPS[k][2]
    return math.radians(g1), math.radians(g0 + 360)


def _width(k, u):
    s = math.sin(math.pi * u) ** .5
    return TIP + (HOOPS[k][3] - TIP) * s * (.86 + .14 * math.sin(3 * math.pi * u + k))


def _thick(u):
    return T * (.75 + .25 * min(1, 6 * min(u, 1 - u)))


def _sec(a, b, ch=.16):
    return [(a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b),
            (-a, b - ch), (-a, -b + ch), (-a + ch, -b), (a - ch, -b)]


RS = 3       # r20: arc segments per rounded ribbon corner


def _sec_round(a, b):
    """r20: rounded-rectangle ribbon section (quarter-arc corners of nearly the full half
    thickness), so the forged edges roll over and catch a highlight instead of a flat chamfer."""
    rr = .85 * min(a, b)
    out = []
    for cx, cz, a0 in ((a - rr, b - rr, 0), (-a + rr, b - rr, 90), (-a + rr, -b + rr, 180), (a - rr, -b + rr, 270)):
        for i in range(RS + 1):
            t = math.radians(a0 + 90 * i / RS)
            out.append((cx + rr * math.cos(t), cz + rr * math.sin(t)))
    return out


class _Map:
    """Affine map raw -> final cm so the ribbons fill exactly [-w/2,w/2] x [-d/2,..] x [0,h]."""
    def __init__(self, w, d, h, xs, ys, zs):
        self.ax = w / (max(xs) - min(xs)); self.bx = -w / 2 - self.ax * min(xs)
        self.az = h / (max(zs) - min(zs)); self.bz = -self.az * min(zs)
        self.by = -d / 2 - min(ys)

    def __call__(self, x, y, z):
        return (self.ax * x + self.bx, y + self.by, self.az * z + self.bz)


def _frame(k, f, M=None):
    """Point, outward in-plane unit normal and centre depth of hoop k at angle f."""
    e = 1e-4
    x0, z0 = _raw(k, f - e); x1, z1 = _raw(k, f + e); px, pz = _raw(k, f)
    yb = 0.0
    if M is not None:
        x0, _, z0 = M(x0, 0, z0); x1, _, z1 = M(x1, 0, z1); px, yb, pz = M(px, 0, pz)
    tx, tz = x1 - x0, z1 - z0
    ln = math.hypot(tx, tz)
    return px, pz, tz / ln, -tx / ln, _yc(k, f) + yb


def _ribbon_mesh(k, M=None, per_deg=1.6):
    f0, f1 = _span(k)
    n = int(math.degrees(f1 - f0) * per_deg)
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        f = f0 + (f1 - f0) * u
        px, pz, nx, nz, yc = _frame(k, f, M)
        for q, yy in _sec_round(_width(k, u) / 2, _thick(u) / 2):
            V.append((px + nx * q, yc + yy, pz + nz * q))
    m = 4 * (RS + 1)
    for i in range(n):
        for s in range(m):
            t = (s + 1) % m
            F.append((i * m + s, i * m + t, (i + 1) * m + t, (i + 1) * m + s))
    F.append(tuple(range(m - 1, -1, -1)))
    F.append(tuple(n * m + s for s in range(m)))
    return V, F


def _back(k, f, M):
    """Back-face depth (toward the wall, +y) of hoop k at angle f."""
    f0, f1 = _span(k)
    g = f % (2 * math.pi)
    while g < f0:
        g += 2 * math.pi
    u = (g - f0) / (f1 - f0)
    return _frame(k, g, M)[4] + _thick(u) / 2


def layout(w, d, h):
    """Pure geometry (no bpy): ribbon meshes, strap meshes and standoff points (final cm)."""
    raw = [_ribbon_mesh(k) for k in range(len(HOOPS))]
    allv = [v for V, _ in raw for v in V]
    M = _Map(w, d, h, [v[0] for v in allv], [v[1] for v in allv], [v[2] for v in allv])
    for _ in range(3):      # the ribbon width is offset after mapping: refine so the bbox is exact
        ribbons = [_ribbon_mesh(k, M) for k in range(len(HOOPS))]
        xs = [v[0] for V, _ in ribbons for v in V]; zs = [v[2] for V, _ in ribbons for v in V]
        sx, sz = w / (max(xs) - min(xs)), h / (max(zs) - min(zs))
        M.ax *= sx; M.bx = M.bx * sx + (-w / 2 - min(xs) * sx)
        M.az *= sz; M.bz = M.bz * sz + (-min(zs) * sz)
    ribbons = [_ribbon_mesh(k, M) for k in range(len(HOOPS))]
    straps = []
    for k, deg in STRAPS:
        f = math.radians(deg)
        ax, az = _frame(k, f, M)[:2]
        bx, bz = _frame(k + 1, f, M)[:2]
        b0, b1 = _back(k, f, M), _back(k + 1, f, M)
        ys, ye = min(b0, b1) - .2, max(b0, b1) + .5
        dx, dz = ax - bx, az - bz
        ln = math.hypot(dx, dz)
        px, pz = -dz / ln, dx / ln                         # in-plane, across the strap
        ym, hb = (ys + ye) / 2, (ye - ys) / 2
        V = []
        for cx, cz in ((bx, bz), (ax, az)):
            for q, yy in _sec(SW / 2, hb, .2):
                V.append((cx + px * q, ym + yy, cz + pz * q))
        F = [(s, (s + 1) % 8, 8 + (s + 1) % 8, 8 + s) for s in range(8)]
        F += [tuple(range(7, -1, -1)), tuple(range(8, 16))]
        straps.append((k, V, F))
    stands = []
    for k, u in STANDOFFS:
        f0, f1 = _span(k)
        f = f0 + (f1 - f0) * u
        x, z = _frame(k, f, M)[:2]
        stands.append((k, x, z, _back(k, f, M), _width(k, u)))
    return ribbons, straps, stands


def _mesh(o, part, V, F, mat):
    ob = mesh_object(o, part, V, F, [mat], smooth=True)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return ob


def _forged_graphite():
    """r20 Form-local hand-forged blackened steel (review: the graphite was one flat colour with
    only a fine normal map). Copy of metal_dark with (1) a multi-scale heat-patina mottle driving
    Base Color, so the bars show forged tonal variation from near-black scale to worn pewter,
    and (2) a hammer-peen Voronoi relief chained onto the stock brushed grain bump. All nodes
    are procedural on world-metre Position, so gltf_materials bakes them into the GLB tiles."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    name = "Interior/sculpture_forged_graphite_r20"
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create("metal_dark").copy()
    m.name = name
    ns, lk = m.node_tree.nodes, m.node_tree.links
    p = next(n for n in ns if n.type == "BSDF_PRINCIPLED")
    geo = next(n for n in ns if n.type == "NEW_GEOMETRY")
    old_grain = next(n for n in ns if n.type == "TEX_NOISE")
    brush = old_grain.inputs["Vector"].links[0].from_node
    old_bump = next(n for n in ns if n.type == "BUMP")
    ns.remove(old_grain)
    # mottle first: gltf_materials sizes the bake tile from the first noise node (-> 0.6 m tile)
    mottle = ns.new("ShaderNodeTexNoise")
    mottle.inputs["Scale"].default_value = 55
    mottle.inputs["Detail"].default_value = 6
    mottle.inputs["Roughness"].default_value = .55
    lk.new(geo.outputs["Position"], mottle.inputs["Vector"])
    grain = ns.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 820
    grain.inputs["Detail"].default_value = 1
    lk.new(brush.outputs["Vector"], grain.inputs["Vector"])
    lk.new(grain.outputs["Fac"], old_bump.inputs["Height"])
    ramp = ns.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = .30, rgba("#33312C")
    els[1].position, els[1].color = .72, rgba("#69645A")
    mid = els.new(.52); mid.color = rgba("#4A4740")
    lk.new(mottle.outputs["Fac"], ramp.inputs["Fac"])
    lk.new(ramp.outputs["Color"], p.inputs["Base Color"])
    peen = ns.new("ShaderNodeTexVoronoi")
    peen.inputs["Scale"].default_value = 85
    lk.new(geo.outputs["Position"], peen.inputs["Vector"])
    hb = ns.new("ShaderNodeBump")
    hb.inputs["Strength"].default_value = .32
    hb.inputs["Distance"].default_value = .0005
    lk.new(peen.outputs["Distance"], hb.inputs["Height"])
    lk.new(old_bump.outputs["Normal"], hb.inputs["Normal"])
    lk.new(hb.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = .82
    p.inputs["Roughness"].default_value = .46
    m.metallic, m.roughness = .82, .46
    m.diffuse_color = rgba("#555147")[:3] + (1.0,)
    return m


def metal(p):
    o = root("wall_sculpture_metal"); w, d, h = p["width"], p["depth"], p["height"]; t = p["trim"]
    if t == "metal_dark":
        sheen = _forged_graphite()
    else:
        sheen = material_variant(t, "sculpture_satin_r15_" + t, rough=.45)
    ribbons, straps, stands = layout(w, d, h)
    for k, (V, F) in enumerate(ribbons):
        if k == 3:
            _mesh(o, "brass_ribbon_hoop", V, F, "brass")
        else:
            use_material(_mesh(o, "hand_formed_metal_ribbon_%d" % k, V, F, t), sheen)
    for j, (k, V, F) in enumerate(straps):
        use_material(_mesh(o, "forged_back_strap_%d" % j, V, F, t), sheen)
    # concealed wall brackets (r20 review: 3.8 cm square plates peeked out beside the ribbons):
    # every part is centred on the ribbon centreline and narrower than the local ribbon width --
    # weld flange, standoff tube, round wall plate (half the ribbon width) and two small screws.
    yw = d / 2
    pt = .6                                          # wall plate thickness
    for j, (k, x, z, yb, wd) in enumerate(stands):
        rf = min(1.0, .36 * wd)
        rt = min(.45, .7 * rf)
        rp = max(rt + .25, .26 * wd)
        fl = cylinder(o, "standoff_weld_flange_%d" % j, rf, .5, (x, yb + .2, z), "brass" if k == 3 else t, 32, .8)
        fl.rotation_euler[0] = math.pi / 2
        if k != 3:                                   # the brass hoop keeps a brass weld flange
            use_material(fl, sheen)
        L = (yw - pt) - (yb + .4) + .1
        s = cylinder(o, "mounting_standoff_%d" % j, rt, L, (x, yb + .4 + L / 2 - .05, z), t, 32, .6)
        s.rotation_euler[0] = math.pi / 2; use_material(s, sheen)
        pl = cylinder(o, "wall_mount_plate_%d" % j, rp, pt, (x, yw - pt / 2, z), t, 32, 1.0)
        pl.rotation_euler[0] = math.pi / 2; use_material(pl, sheen)
        for sgn in (-1, 1):
            sc = cylinder(o, "wall_plate_screw_%d_%d" % (j, (sgn + 1) // 2), .13, .3,
                          (x + sgn * (rp - .2), yw - pt - .1, z), t, 16, .4)
            sc.rotation_euler[0] = math.pi / 2; use_material(sc, sheen)
    return o


def install(register): install_form(register, "wall_sculpture", "metal", metal, (80, 10, 75), "Open-work sculptural metal ribbons with asymmetrical nested arcs and physical wall standoffs", mount="wall", role="decor")
