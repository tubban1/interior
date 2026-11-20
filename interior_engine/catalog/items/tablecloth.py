"""Table linen: fitted_drop (a cloth sized to a table top that falls over the edge) and runner.

Both are HOST items (mount: host, metadata.attach targets "table"): origin = centre of the table
top SURFACE (z=0 is the wood); the cloth lies on it (top face at z = thickness) and hangs to -Z
over the edge. Place the item at the table's support-surface centre; the layout engine sizes the
cloth from the table footprint (table_width / table_depth / shape) - see metadata.attach.

fitted_drop: one closed cloth shell (real ~3 mm thickness, underside follows a 1 cm rounded table
edge), a skirt with gravity folds whose amplitude grows toward the hem (seeded, continuous around
the table), deeper cascades at the corners of a rectangular cloth (the corners hang lower), a
rolled hem with a stitched ridge, optional gathered ruffle at the bottom.
runner: soft rib-woven band (storage creases, relaxed ripples, plain raised hems) lying along X over
the centre of the table, rolling over both short ends into softly folded hangs; optional dense yarn
fringe. Approximate shapes (not a cloth simulation). Deterministic.
"""
import math
from mathutils import Vector
from interior_engine.catalog.modeling import root
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng, mesh_object, add_sweep, decor_meta
from interior_engine.catalog.items._festive import strip, lathe_into, sphere_profile
from interior_engine.catalog.items._tabletop import contour, contour_lathe, flat_planar

FABRICS = ["linen", "linen_oat", "cotton_white", "sofa_fabric", "fabric_clay"]
T = .3          # cloth thickness (double-hemmed linen, cm)
R = .6          # cloth roll radius over the table edge (cm)
EASE = .4       # cloth outline sits this far outside the table edge (covers square corners)


def fitted_drop(p):
    o = root("tablecloth_fitted_drop")
    r = rng(p["seed"], 211)
    rnd = p["shape"] == "round"
    W = p["table_width"]; D = W if rnd else p["table_depth"]
    drop = p["drop"]; ruffle = p["edge"] == "ruffle"
    out, total = contour(W + 2 * EASE, D + 2 * EASE, (W / 2 + EASE) if rnd else 1.2, .8 if ruffle else 1.2)
    # skirt depth samples (z below the table top, both layers use the same list)
    m = max(8, int(drop / 2.2))
    zs = [-(R + (drop - R) * (j / m) ** 1.0) for j in range(1, m + 1)]
    sec = []
    sec.append((-R, 0))
    for k in range(1, 6):
        a = math.pi / 2 * k / 6
        sec.append((-R + R * math.sin(a), -R + R * math.cos(a)))
    sec.append((0, -R))
    sec += [(0, z) for z in zs]                                   # inner face going down
    sec += [(T * .5, -drop - T * .45)]                            # rolled hem
    outer = [(T, z) for z in reversed(zs)]
    # stitched hem ridge 2.5 cm above the hem (or at the ruffle seam)
    seam_z = -drop + (8.0 if ruffle else 2.5)
    outer = [(d + (.07 if abs(z - seam_z) < (drop - R) / m * .55 else 0), z) for d, z in outer]
    sec += outer + [(T, -R)]
    for k in range(1, 6):
        a = math.pi / 2 * (6 - k) / 6
        sec.append((-R + (R + T) * math.sin(a), -R + (R + T) * math.cos(a)))
    sec.append((-R, T))
    # folds: integer numbers of waves around the closed outline, seeded phases
    waves = []
    for wl, amp in ((26, .6), (14, .32), (41, .3)):
        n = max(3, round(total / wl)); waves.append((n, amp, r.uniform(0, 2 * math.pi)))
    if ruffle:
        nrf = max(12, round(total / 4.6))
    fold = p["fold"]
    # corner centres (arc length) of a rectangle: the cloth corners hang lower and fold deeper
    corners = []
    if not rnd:
        rc = 1.2; hx, hy = W / 2 + EASE - rc, D / 2 + EASE - rc; q = math.pi / 2 * rc
        s0 = hy
        corners = [s0 + q / 2, s0 + q + 2 * hx + q / 2, s0 + 2 * q + 2 * hx + 2 * hy + q / 2, s0 + 3 * q + 4 * hx + 2 * hy + q / 2]

    def cfac(sk):
        best = 0.0
        for c in corners:
            dd = min(abs(sk - c), total - abs(sk - c))
            best = max(best, math.exp(-(dd / max(6.0, drop * .9)) ** 2))
        return best

    cf = [cfac(sk) for _, _, sk in out]
    fval = [sum(a * math.sin(2 * math.pi * n * sk / total + ph) for n, a, ph in waves) for _, _, sk in out]

    def warp(k, i, q):
        z = q.z
        if z >= -R + 1e-6:
            return q
        u = min(1.0, (-z - R) / max(1.0, drop - R))
        nrm = out[k][1]
        disp = fold * u ** 1.4 * fval[k] * (1 + 1.1 * cf[k]) + fold * .9 * cf[k] * u ** 1.2
        zz = -R + (z + R) * (1 + .28 * cf[k])
        if ruffle:
            ur = max(0.0, (u * (drop - R) - (drop - R - 8.0)) / 8.0)
            if ur > 0:
                disp += ur ** .8 * (1.1 * math.sin(2 * math.pi * nrf * out[k][2] / total) + 1.6)
        return Vector((q.x + nrm.x * disp, q.y + nrm.y * disp, zz))

    V, F, FM = [], [], []
    contour_lathe(V, F, FM, 0, out, sec, warp=warp, ngon=True)
    flat_planar(mesh_object(o, "cloth", V, F, [p["fabric"]], FM))
    top = T
    set_dynamic(o, support_surfaces=[{"name": "cloth_top", "max_load_kg": 40, "surface_height_cm": top, "kind": "top",
                                      "size_cm": [round(W - 2 * R, 1), round(D - 2 * R, 1)], "center_cm": [0, 0, top]}],
                decor=decor_meta(o, "table_linen", "round" if rnd else "rect", "surface", 0))
    return o


RUN_T = .5       # runner cloth thickness: a heavy woven table runner (cm)
RUN_BEND = 1.2   # inner radius of the soft roll over the table end (cm); the drop hangs this far off the end
RUN_HEM = 1.6    # width of the double-folded hem band along every edge (cm)
RUN_HEM_UP = .32 # the hem band stands this much proud of the cloth (cm)
RUN_STRIPE = (2.7, 3.3)                     # r16: woven border stripe along the long edges (cm from the edge)
RUN_END_STRIPES = ((3.0, 4.8), (6.0, 6.8))  # r16: woven end bands (cm from the end hem, along the cloth)
# r14: runner-only cloth tones (dark thread, light thread): a little more contrast than r12 so the
# weave reads, plus low-frequency slub streaks (see _runner_fabric); stock thread pitch kept.
RUN_TONES = {"sofa_fabric": ("#55694C", "#9AAB8C"), "linen": ("#9A8463", "#D2C2A6"), "linen_oat": ("#9D886A", "#D4C5AB"),
             "fabric_clay": ("#8A4E3D", "#C38570")}   # r26: deeper dark thread so the weave reads


def _runner_fabric(fabric, fringe=False):
    """Runner-only named variant "Interior/runner_cloth_<fabric>" (or "runner_fringe_<fabric>")
    of a weave fabric (same warp / weft graph and stock thread pitch; pbr.py, the fitted cloth and
    every other user of the fabric are untouched). r14 (review: flat, paper-like, no weave):
    medium-contrast two-tone threads, irregular slub streaks along the length and a stronger
    thread bump so the cloth reads as woven linen at catalogue distance. The fringe variant is the
    same yarn a shade deeper with no sheen (thin yarn under grazing sheen rendered grey-white);
    it also dresses the hem band so the border reads as a folded hem.
    Fabrics without a thread graph (cotton_white) are used as they are."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    if fabric not in RUN_TONES:
        return create(fabric)
    name = ("Interior/runner_fringe_" if fringe else "Interior/runner_cloth_") + fabric
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = create(fabric).copy(); m.name = name
    nt = m.node_tree; nodes = list(nt.nodes)
    cr = next((nd for nd in nodes if nd.type == "VALTORGB"), None)
    dark, light = RUN_TONES[fabric]
    k = .87 if fringe else 1.0                     # r28: border yarn only a shade deeper (review: dark ends vs lit top)
    cd = tuple(c * k for c in rgba(dark)[:3]) + (1.0,)
    cl = tuple(c * k for c in rgba(light)[:3]) + (1.0,)
    bsdf = next((nd for nd in nodes if nd.type == "BSDF_PRINCIPLED"), None)
    if cr is not None:
        cr.color_ramp.elements[0].color = cd
        cr.color_ramp.elements[-1].color = cl
        m.diffuse_color = tuple((a + b) / 2 for a, b in zip(cd[:3], cl[:3])) + (1.0,)
        noise0 = next((nd for nd in nodes if nd.type == "TEX_NOISE"), None)
        if bsdf is not None and noise0 is not None and noise0.inputs["Vector"].links:
            # r26 (review: faint streaky texture): heathered yarn mottling (~5 mm, isotropic)
            # instead of long slub streaks
            vec = noise0.inputs["Vector"].links[0].from_socket
            mp = nt.nodes.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY"
            mp.inputs[1].default_value = (1.0, 1.0, 1.0)
            nt.links.new(vec, mp.inputs[0])
            sl = nt.nodes.new("ShaderNodeTexNoise")
            sl.inputs["Scale"].default_value = 190.0
            sl.inputs["Detail"].default_value = 3.0
            nt.links.new(mp.outputs["Vector"], sl.inputs["Vector"])
            rp = nt.nodes.new("ShaderNodeMapRange")
            rp.inputs["From Min"].default_value = .3; rp.inputs["From Max"].default_value = .7
            rp.inputs["To Min"].default_value = .91; rp.inputs["To Max"].default_value = 1.06   # r28: calmer, not blotchy
            nt.links.new(sl.outputs["Fac"], rp.inputs["Value"])
            mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"
            mul.inputs["Fac"].default_value = 1.0
            nt.links.new(cr.outputs["Color"], mul.inputs["Color1"])
            nt.links.new(rp.outputs["Result"], mul.inputs["Color2"])
            # r28 (review: top reads as a flat painted sheet, no visible weave at catalogue
            # distance): a woven herringbone twill at a scale that survives the review distance:
            # 3.75 cm chevron columns across the width, 1.5 cm diagonal ribs along the cloth, -20..+12 %
            # value and a real rib relief in the bump. Pure maths in metres (X+Z along the cloth,
            # Y across), periods divide the 0.6 m bake tile exactly, so the baked tile wraps.
            HB_W, HB_P = .0375, .015
            sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(vec, sep.inputs[0])
            def _m(op, a, b=None, c=None):
                nd = nt.nodes.new("ShaderNodeMath"); nd.operation = op
                for ii, x_ in enumerate((a, b, c)):
                    if x_ is None:
                        continue
                    if isinstance(x_, (int, float)):
                        nd.inputs[ii].default_value = x_
                    else:
                        nt.links.new(x_, nd.inputs[ii])
                return nd.outputs[0]
            along = _m("ADD", sep.outputs["X"], sep.outputs["Z"])
            col = _m("ABSOLUTE", _m("SUBTRACT", _m("FRACT", _m("DIVIDE", sep.outputs["Y"], HB_W)), .5))
            sft = _m("MULTIPLY_ADD", col, 1.2 * HB_W, along)
            rib = _m("MULTIPLY_ADD", _m("SINE", _m("MULTIPLY", sft, 2 * math.pi / HB_P)), .5, .5)
            seam = _m("POWER", _m("MULTIPLY", col, 2.0), 6.0)          # thin darker line at each column turn
            hb = _m("MULTIPLY_ADD", seam, -.35, rib)
            hr = nt.nodes.new("ShaderNodeMapRange")
            hr.inputs["From Min"].default_value = -.35; hr.inputs["From Max"].default_value = 1.0
            hr.inputs["To Min"].default_value = .80; hr.inputs["To Max"].default_value = 1.12
            nt.links.new(hb, hr.inputs["Value"])
            mul2 = nt.nodes.new("ShaderNodeMixRGB"); mul2.blend_type = "MULTIPLY"
            mul2.inputs["Fac"].default_value = 1.0
            nt.links.new(mul.outputs["Color"], mul2.inputs["Color1"])
            nt.links.new(hr.outputs["Result"], mul2.inputs["Color2"])
            nt.links.new(mul2.outputs["Color"], bsdf.inputs["Base Color"])
            bump0 = next((nd for nd in nodes if nd.type == "BUMP"), None)
            if bump0 is not None and bump0.inputs["Height"].links:
                hsrc = bump0.inputs["Height"].links[0].from_socket
                nt.links.new(_m("MULTIPLY_ADD", hb, 1.0, hsrc), bump0.inputs["Height"])
    if bsdf is not None:
        if fringe:
            bsdf.inputs["Sheen Weight"].default_value = 0.0
        else:
            bsdf.inputs["Sheen Tint"].default_value = cl
            bsdf.inputs["Sheen Weight"].default_value = .28       # r26: soft woven sheen
            bsdf.inputs["Sheen Roughness"].default_value = .45
    bump = next((nd for nd in nodes if nd.type == "BUMP"), None)
    if bump is not None:
        bump.inputs["Strength"].default_value = 1.0               # r26: thread relief reads at catalogue distance
        bump.inputs["Distance"].default_value = .0009
    return m


def _runner_yarn(fabric):
    """r27: textured cotton yarn for the fringe (Interior/runner_yarn_<fabric>). Review r26: the
    plain dark-olive colour read as dark wire. Now the cloth's own colour family (between its mid
    and light thread tones), procedural in metres so it bakes to a tile like every other fabric:
    ~1 mm fibre noise, ~4 mm heathered mottling (+-8 % value) and diagonal ~3 mm ply-twist bands,
    with a matching soft bump. The fringe mesh carries authored UVs (u = along the strand,
    v = round it), so the twist bands wrap the cords at real scale. Fully rough, faint sheen."""
    import bpy
    from interior_engine.materials.pbr import create, rgba
    if fabric not in RUN_TONES:
        return create(fabric)
    name = "Interior/runner_yarn_" + fabric
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    dark, light = (rgba(c)[:3] for c in RUN_TONES[fabric])
    lerp = lambda f: tuple(a + (b - a) * f for a, b in zip(dark, light)) + (1.0,)
    c_lo, c_hi = lerp(.72), tuple(min(1.0, c * 1.1) for c in lerp(1.0)[:3]) + (1.0,)   # v2: as light as the cloth
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; lk = nt.links
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    fib = nt.nodes.new("ShaderNodeTexNoise")              # first noise: sets the bake tile (0.2 m)
    fib.inputs["Scale"].default_value = 1500.0
    fib.inputs["Detail"].default_value = 4.0
    fib.inputs["Roughness"].default_value = .6
    lk.new(geo.outputs["Position"], fib.inputs["Vector"])
    mot = nt.nodes.new("ShaderNodeTexNoise")              # heathered mottling
    mot.inputs["Scale"].default_value = 240.0
    mot.inputs["Detail"].default_value = 2.0
    lk.new(geo.outputs["Position"], mot.inputs["Vector"])
    wav = nt.nodes.new("ShaderNodeTexWave")               # ply twist
    wav.wave_type = "BANDS"; wav.bands_direction = "DIAGONAL"
    wav.inputs["Scale"].default_value = 105.0
    wav.inputs["Distortion"].default_value = 3.0
    wav.inputs["Detail"].default_value = 2.0
    lk.new(geo.outputs["Position"], wav.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .25; ramp.color_ramp.elements[0].color = c_lo
    ramp.color_ramp.elements[1].position = .75; ramp.color_ramp.elements[1].color = c_hi
    fw = nt.nodes.new("ShaderNodeMath"); fw.operation = "MULTIPLY_ADD"   # fibre + twist shade
    fw.inputs[1].default_value = .45
    lk.new(wav.outputs["Fac"], fw.inputs[0]); lk.new(fib.outputs["Fac"], fw.inputs[2])
    fw.inputs[2].default_value = 0.0
    fw2 = nt.nodes.new("ShaderNodeMath"); fw2.operation = "MULTIPLY"; fw2.inputs[1].default_value = .7
    lk.new(fw.outputs[0], fw2.inputs[0])
    lk.new(fw2.outputs[0], ramp.inputs["Fac"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7
    mr.inputs["To Min"].default_value = .92; mr.inputs["To Max"].default_value = 1.08
    lk.new(mot.outputs["Fac"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    lk.new(ramp.outputs["Color"], mul.inputs[6]); lk.new(mr.outputs["Result"], mul.inputs[7])
    lk.new(mul.outputs[2], bsdf.inputs["Base Color"])
    bh = nt.nodes.new("ShaderNodeMath"); bh.operation = "MULTIPLY_ADD"; bh.inputs[1].default_value = .6
    lk.new(wav.outputs["Fac"], bh.inputs[0]); lk.new(fib.outputs["Fac"], bh.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .35
    bump.inputs["Distance"].default_value = .0004
    lk.new(bh.outputs[0], bump.inputs["Height"]); lk.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = .92
    bsdf.inputs["Specular IOR Level"].default_value = .25
    bsdf.inputs["Sheen Weight"].default_value = .15
    bsdf.inputs["Sheen Tint"].default_value = c_hi
    bsdf.inputs["Sheen Roughness"].default_value = .5
    col = tuple((a + b) / 2 for a, b in zip(c_lo[:3], c_hi[:3])) + (1.0,)
    m.diffuse_color = col
    m.roughness = .92
    return m


def _run_hash(i, salt):
    v = math.sin(i * 12.9898 + salt * 78.233) * 43758.5453
    return v - math.floor(v)


def _run_smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _run_strand(V, F, pts, radii, sides=6, UVF=None):
    """Round tapering yarn bundle along pts (lying roughly in an XZ plane), closed at both ends.
    r27: with UVF, one per-corner UV tuple per face (metres: u along the strand, v round it)."""
    n = len(pts); base = len(V)
    if UVF is not None:
        S = [0.0]
        for i in range(1, n):
            S.append(S[-1] + math.dist(pts[i], pts[i - 1]))
        circ = 2 * math.pi * max(radii)
        for i in range(n - 1):
            for k in range(sides):
                v0, v1 = circ * k / sides / 100, circ * (k + 1) / sides / 100
                UVF.append(((S[i] / 100, v0), (S[i] / 100, v1), (S[i + 1] / 100, v1), (S[i + 1] / 100, v0)))
        for k in range(sides):
            v0, v1 = circ * k / sides / 100, circ * (k + 1) / sides / 100
            UVF.append(((S[0] / 100, v1), (S[0] / 100, v0), (S[0] / 100 - .001, (v0 + v1) / 2)))
            UVF.append(((S[-1] / 100, v0), (S[-1] / 100, v1), (S[-1] / 100 + .001, (v0 + v1) / 2)))
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        t = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        tl = math.sqrt(t[0] ** 2 + t[1] ** 2 + t[2] ** 2) or 1.0
        t = (t[0] / tl, t[1] / tl, t[2] / tl)
        s1 = (t[2], 0.0, -t[0])                                   # (0,1,0) x t
        sl = math.hypot(s1[0], s1[2]) or 1.0
        s1 = (s1[0] / sl, 0.0, s1[2] / sl)
        s2 = (t[1] * s1[2] - t[2] * s1[1], t[2] * s1[0] - t[0] * s1[2], t[0] * s1[1] - t[1] * s1[0])
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            c, sn = radii[i] * math.cos(ang), radii[i] * math.sin(ang)
            V.append((pts[i][0] + s1[0] * c + s2[0] * sn, pts[i][1] + s1[1] * c + s2[1] * sn, pts[i][2] + s1[2] * c + s2[2] * sn))
    for i in range(n - 1):
        A = base + i * sides; B = A + sides
        for k in range(sides):
            k2 = (k + 1) % sides
            F.append((A + k, A + k2, B + k2, B + k))
    c0 = len(V); V.append(tuple(pts[0])); c1 = len(V); V.append(tuple(pts[-1]))
    last = base + (n - 1) * sides
    for k in range(sides):
        k2 = (k + 1) % sides
        F.append((base + k2, base + k, c0)); F.append((last + k, last + k2, c1))


def _runner_columns(wd):
    """Across-width sample positions (cm): an even ~0.7 cm grid plus extra columns that shape the
    rounded selvedge, the hem band and its stitch groove."""
    h = wd / 2
    special = [0.0, .1, .3, RUN_HEM - .45, RUN_HEM - .3, RUN_HEM - .15, RUN_HEM, RUN_HEM + .35,
               RUN_STRIPE[0], RUN_STRIPE[1]]
    ys = set()
    for d in special:
        ys.add(round(-h + d, 4)); ys.add(round(h - d, 4))
    nc = max(20, int(round(wd / 1.1)))             # r28: lighter mesh
    for j in range(nc + 1):
        y = -h + wd * j / nc
        if all(abs(y - s) > .12 for s in ys):
            ys.add(round(y, 4))
    return sorted(ys)


def _runner_hem(d):
    """(extra top thickness, edge rounding factor) at distance d (cm) from a cloth edge."""
    band = 1.0 - _run_smooth((d - RUN_HEM) / .35)
    groove = math.exp(-((d - (RUN_HEM - .3)) / .1) ** 2)
    up = RUN_HEM_UP * band - .09 * groove
    f = 1.0 if d >= .3 else .4 + .6 * math.sqrt(max(0.0, 1 - ((.3 - d) / .3) ** 2))
    return up, f


def _runner_shell(L, wd, drop, T):
    """tablecloth/runner cloth (2026-11-19 repair r14), pure maths (cm).
    Review r13: razor-sharp edge folds, flat paper-like top without thickness or hem, stiff
    planar drops. Now:
    - the cloth lies on the top, rolls over each table end in a soft quarter round (inner radius
      RUN_BEND, 12 segments: tangent to the top AT the edge, so the table corner never pierces
      it) and hangs RUN_BEND off the end;
    - the top carries subtle relaxation ripples, two faint storage creases and fan wrinkles
      pulled toward the ends (all lift the cloth, none cut into the table);
    - each drop flares out toward the hem and breaks into three-harmonic soft gravity folds
      (in and out, ~2.5 cm at the hem, growing from nothing at the roll), the width gathers a
      little, the hem line undulates and the corners hang lower; the two ends differ;
    - one closed shell: real thickness T measured along the true surface normal, a raised
      double-folded hem band (RUN_HEM wide, stitch groove) round all four edges and a rounded
      selvedge.
    Returns V, F, face material indices (1 = hem band and cut edges), the hem centre lines of
    both ends [[(x, y, z)]] and hanging."""
    zt = T / 2
    hanging = drop >= 1.5
    half = []                                      # (x, z, kind, t): kind 0 top, 1 roll, 2 hang
    xe = L / 2 if hanging else L / 2 - 3.0
    n = max(2, int(round(xe / 1.6)))               # r28: lighter mesh (top ripples are >= 17 cm long)
    for k in range(n + 1):
        half.append((xe * k / n, zt, 0, 0.0))
    if hanging:
        # r27 (review: sharp near-90 degree box fold): a soft elliptical roll centred under the
        # table corner (tangent to the top AT the edge, so the corner never pierces it): it
        # bulges ~2.4 cm out from the table end and takes ~3.4 cm of height to turn down (smaller
        # for very short drops so the hang keeps a length); 14 segments
        rz = min(3.4, max(.8, .55 * drop))
        rx = min(2.4, max(.8, .4 * drop))
        for k in range(1, 15):
            a_ = math.pi / 2 * k / 14
            half.append((L / 2 + (rx + zt) * math.sin(a_), -rz + (rz + zt) * math.cos(a_), 1, 0.0))
        hl = drop - rz
        nh = max(6, int(round(hl / .6)))
        for k in range(1, nh + 1):
            half.append((L / 2 + rx + zt, -rz - hl * k / nh, 2, k / nh))
    # arc length from the hem along the half path (for the end hem band)
    s = [0.0]
    for k in range(1, len(half)):
        s.append(s[-1] + math.hypot(half[k][0] - half[k - 1][0], half[k][1] - half[k - 1][1]))
    send = [s[-1] - q for q in s]
    rows = [(-x, z, kd, t, -1, se) for (x, z, kd, t), se in zip(reversed(half[1:]), reversed(send[1:]))] + \
           [(x, z, kd, t, 1, se) for (x, z, kd, t), se in zip(half, send)]
    nrow = len(rows)
    ys = _runner_columns(wd)
    w1 = len(ys)
    af = min(3.4, 1.4 + .12 * drop)                # fold depth at the hem (r28: regular soft folds)
    flare = min(1.6, .08 * drop)                   # outward swing of the hem
    C = []
    for (qx, qz, kd, t, sgn, se) in rows:
        row = []
        for y0 in ys:
            v = y0 / wd
            x, y, z = qx, y0, qz
            if kd == 0:
                ax = abs(qx)
                win = _run_smooth((xe - ax) / 6.0)
                # r16: relaxed fabric, not a plank: soft air pockets lift the middle of the width
                # (the hem weighs the long edges down), two storage creases, fan wrinkles to the ends
                cross = math.sin(math.pi * (y0 / wd + .5)) ** .8
                bub = .5 + .5 * math.sin(qx * .19 + 1.1 * math.sin(qx * .043 + .4) + .7 + .25 * math.sin(y0 * .17))
                bub2 = .5 + .5 * math.sin(qx * .083 - .5 * math.sin(y0 * .15) + 2.0)
                # r27: the two transverse storage creases at +-L/6 were removed (review: read as
                # mesh seams across the top at thirds of the length)
                fan = max(0.0, math.sin(.33 * (ax * .85 + y * .55 * sgn) + 1.3)) ** 2 * math.exp(-((xe - ax - 9.0) / 6.0) ** 2)
                # r26 (review: ruler-flat): stronger relaxed billows, creases and pull wrinkles
                wr = max(0.0, math.sin(.45 * (ax * .8 + y * .6 * sgn) + .4)) ** 3 * math.exp(-((xe - ax - 4.0) / 5.0) ** 2)
                z += (.9 * bub * bub * cross + .45 * bub2 * cross + .55 * fan + .5 * wr * cross) * win
                y += .55 * math.sin(qx * .047 + .8) * win
            elif kd == 2:
                ph = .9 if sgn > 0 else 2.3        # the two ends fold differently
                u = v + .5
                # r26 (review: stiff flat drop panels): soft gravity folds that start just below the
                # roll, fan out toward the hem, a gentle outward belly, selvedge corners that turn in,
                # the width gathers into the folds and the hem line rises and falls with them
                # r28 (review: near-straight stiff panels with few folds; wavy hem looked like a
                # simulation artefact): two to three regular, rounded gravity folds per end that
                # begin right under the roll, plus one small secondary harmonic
                uf = (u - .5) * (1 + .25 * t) + .5
                fold = .8 * math.sin(2 * math.pi * 2.4 * uf + ph) + .2 * math.sin(2 * math.pi * 4.1 * uf + 1.7 * ph)
                fold *= _run_smooth((.46 - abs(v)) / .12)   # the stiff side hem band stays flat (no crease)
                amp = af * _run_smooth(.15 + t * 2.0) * (.45 + .55 * t)
                belly = .8 * math.sin(math.pi * t) * (1 - .4 * t)
                dx = flare * t * t + amp * (fold + .55) + belly - .6 * t * (2 * abs(v)) ** 4
                if dx < 0:                         # r27: soft limit, the drop never reaches the table end
                    dx = -1.2 * (1 - math.exp(dx / 1.2))
                x += sgn * dx
                y = y0 * (1 - .07 * t)
                z -= (.5 * t * (2 * abs(v)) ** 3 + .12 * t * t * (1 + math.sin(2 * math.pi * 1.2 * u + ph))
                      - .3 * t * amp * fold)
            row.append((x, y, z))
        C.append(row)
    TOP, BOT, DH = [], [], []
    for i in range(nrow):
        i0, i1 = max(0, i - 1), min(nrow - 1, i + 1)
        se = rows[i][5]
        trow, brow, drow = [], [], []
        for j in range(w1):
            j0, j1 = max(0, j - 1), min(w1 - 1, j + 1)
            dr = [C[i1][j][m] - C[i0][j][m] for m in range(3)]
            dc = [C[i][j1][m] - C[i][j0][m] for m in range(3)]
            nv = (dr[1] * dc[2] - dr[2] * dc[1], dr[2] * dc[0] - dr[0] * dc[2], dr[0] * dc[1] - dr[1] * dc[0])
            nl = math.sqrt(sum(c * c for c in nv)) or 1.0
            nv = [c / nl for c in nv]
            d = min(wd / 2 - abs(ys[j]), se)       # distance to the nearest cloth edge
            up, f = _runner_hem(d)
            drow.append(d)
            c = C[i][j]
            to, bo = (zt + up) * f, zt * (.75 + .25 * f)   # r26: selvedge rounds over the top, underside stays flat
            trow.append(tuple(c[m] + nv[m] * to for m in range(3)))
            brow.append(tuple(c[m] - nv[m] * bo for m in range(3)))
        TOP.append(trow); BOT.append(brow); DH.append(drow)
    V, F, FM = [], [], []
    for grid in (TOP, BOT):
        for row in grid:
            V.extend(row)
    B0 = nrow * w1
    nc = w1 - 1
    for i in range(nrow - 1):
        for j in range(nc):
            a_ = i * w1 + j; b_ = a_ + w1
            F.append((a_, b_, b_ + 1, a_ + 1))
            F.append((B0 + a_, B0 + a_ + 1, B0 + b_ + 1, B0 + b_))
            hem = max(DH[i][j], DH[i][j + 1], DH[i + 1][j], DH[i + 1][j + 1]) <= RUN_HEM + .01
            dl = wd / 2 - abs((ys[j] + ys[j + 1]) / 2)               # r16: woven border stripes
            sm = (rows[i][5] + rows[i + 1][5]) / 2
            stripe = RUN_STRIPE[0] < dl < RUN_STRIPE[1] or any(a < sm < b for a, b in RUN_END_STRIPES)
            mk = 1 if (hem or stripe) else 0
            FM += [mk, mk]
    ring = [i * w1 for i in range(nrow)] + [(nrow - 1) * w1 + j for j in range(1, w1)] + \
           [i * w1 + nc for i in range(nrow - 2, -1, -1)] + [j for j in range(nc - 1, 0, -1)]
    for k in range(len(ring)):
        a_, b_ = ring[k], ring[(k + 1) % len(ring)]
        F.append((b_, a_, B0 + a_, B0 + b_)); FM.append(1)
    # r16: flat-fabric UV (metres): u = arc length along the cloth centre line, v = across the width,
    # so the weave runs continuously over the roll and down the drops (no box-projection stretch)
    jc = min(range(w1), key=lambda j: abs(ys[j]))
    S = [0.0]
    for i in range(1, nrow):
        S.append(S[-1] + math.dist(C[i][jc], C[i - 1][jc]))
    UV = [(S[i] / 100, ys[j] / 100) for i in range(nrow) for j in range(w1)] * 2
    hems = []
    for irow in (0, nrow - 1):
        hems.append([((p[0] + q[0]) / 2, p[1], (p[2] + q[2]) / 2) for p, q in zip(TOP[irow], BOT[irow])])
    return V, F, FM, hems, hanging, UV


def _hem_at(hem, y):
    """Interpolated hem centre point at width position y (hem sorted by y)."""
    for k in range(len(hem) - 1):
        a, b = hem[k], hem[k + 1]
        if a[1] <= y <= b[1] or k == len(hem) - 2:
            t = 0.0 if b[1] == a[1] else max(0.0, min(1.0, (y - a[1]) / (b[1] - a[1])))
            return tuple(a[m] + (b[m] - a[m]) * t for m in range(3))
    return hem[0]


def _runner_fringe(hems, wd, hanging, T, fl=6.0):
    """Soft cotton yarn fringe (r27; review r26: stiff, perfectly straight, uniform dark wire
    strands). Across the full width of each end hem a two-ply yarn cord every ~0.36 cm with
    per-cord variation: ply radius 1.1-1.5 mm, 1.4-2.4 loose twists, length 5.2-7.0 cm, a gentle
    curved belly out from (or back toward) the drop, a sideways drift and a small tip curl, so
    neighbouring cords cross and part like real yarn; tips taper and splay. Rooted inside the
    hem and hanging from the (folded) hem line. Flat-lying runners (drop < 1.5) get the same cords
    lying on the table past the hem with soft S-curves. Returns verts, faces, per-face UVs (m)."""
    FV, FF, UVF = [], [], []
    for e, hem in enumerate(hems):
        sgn = -1 if e == 0 else 1
        lo, hi = hem[0][1] + .4, hem[-1][1] - .4
        # r28 (review: very thin, sparse, lost at normal scale): fuller ~7 mm two-ply cords at a
        # 5 mm pitch, so the fringe reads as a dense yarn edge; fewer segments keep the mesh light
        n = max(8, int(round((hi - lo) / .5)))
        for q in range(n + 1):
            kq = q + 1009 * e
            hs = lambda salt: _run_hash(kq, salt)
            y = lo + (hi - lo) * q / n + .12 * (hs(1.7) - .5)
            c = _hem_at(hem, y)
            cx, cz = c[0], c[2]
            tw = 2 * math.pi * hs(2.9)
            pr = .16 + .04 * hs(8.3)                         # ply radius (r28: fuller yarn)
            turns = 1.2 + .8 * hs(9.1)
            ph = 2 * math.pi * hs(3.3)
            axis = []
            if hanging:
                ln = fl * (.82 + .2 * hs(4.1))
                belly = sgn * (.45 * hs(5.3) - .12)          # curved hang, mostly away from the drop
                curl = sgn * .5 * (hs(7.7) - .5)
                wy = .6 * (hs(6.7) - .5)
                for m in range(11):
                    u = m / 10
                    axis.append((cx + belly * math.sin(math.pi * u) + curl * u ** 3,
                                 y + wy * u * u + .12 * math.sin(math.pi * 1.4 * u + ph) * u,
                                 cz + .4 - (ln + .4) * u + .25 * abs(belly) * u * u, u))
            else:
                ln = 3.6 + 1.0 * hs(4.1)
                wy = .5 * (hs(6.7) - .5)
                for m in range(10):
                    u = m / 9
                    axis.append((cx + sgn * (-.3 + (ln + .3) * u),
                                 y + wy * u * u + .25 * math.sin(math.pi * 1.2 * u + ph) * u,
                                 .1 + pr * 1.6, u))
            for ply in (0, 1):
                pts, rad = [], []
                for (px, py, pz, u) in axis:
                    a_ = tw + ply * math.pi + u * 2 * math.pi * turns
                    off = pr * .75 + (.16 * ((u - .82) / .18) if u > .82 else 0.0)   # tips splay
                    if hanging:
                        pts.append((px + off * math.cos(a_), py + off * math.sin(a_), pz))
                    else:
                        pts.append((px, py + off * math.cos(a_), pz + pr * .5 * math.sin(a_)))
                    rad.append(pr if u < .86 else pr * (1 - .6 * (u - .86) / .14))
                _run_strand(FV, FF, pts, rad, 6, UVF)
    return FV, FF, UVF


def runner(p):
    """Heavy woven table runner (2026-11-19 repair r14; see _runner_shell / _runner_fringe and
    _runner_fabric): a soft cloth with a raised hem that rolls round the table ends and hangs in
    soft gravity folds, a slubbed woven fabric, and knotted tassels of the same yarn."""
    T = RUN_T
    o = root("tablecloth_runner")
    L, wd, drop = p["table_length"], p["width"], p["drop"]
    # r28 (review: long drops float in the air without a table): with a fringe, `drop` is the
    # whole overhang below the table top INCLUDING the fringe, so the cloth itself turns down only
    # ~14 cm at the default (a short end drop) and the ~6 cm yarn fringe finishes it. Plain hem:
    # the cloth hangs the full drop.
    fl = min(6.0, .3 * drop)
    cdrop = max(1.5, drop - fl - .1 * fl) if (p["end"] == "fringe" and drop >= 1.5) else drop
    V, F, FM, hems, hanging, UV = _runner_shell(L, wd, cdrop, T)
    cloth, band = _runner_fabric(p["fabric"]), _runner_fabric(p["fabric"], True)
    ob = mesh_object(o, "runner", V, F, [p["fabric"], p["fabric"]], FM)
    mats = ob.data.materials
    mats[0] = cloth; mats[1] = band                # hem band and woven border stripes in the deeper yarn shade
    uvl = ob.data.uv_layers.new(name="authored_m")  # exporter AUTHORED_UV: flat-fabric coordinates
    for lp in ob.data.loops:
        uvl.data[lp.index].uv = UV[lp.vertex_index]
    if p["end"] == "fringe":
        FV, FF, UVF = _runner_fringe(hems, wd, hanging, T, fl)
        fob = mesh_object(o, "fringe", FV, FF, [p["fabric"]])
        fob.data.materials[0] = _runner_yarn(p["fabric"])
        fuv = fob.data.uv_layers.new(name="authored_m")   # r27: along / round each yarn cord
        for poly, cuv in zip(fob.data.polygons, UVF):
            for li, uv in zip(poly.loop_indices, cuv):
                fuv.data[li].uv = uv
    set_dynamic(o, support_surfaces=[{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": T, "kind": "top",
                                      "size_cm": [round(L - 2 * R, 1), round(wd, 1)], "center_cm": [0, 0, T]}],
                decor=decor_meta(o, "table_linen", "rect", "surface", 0))
    return o


def install(register):
    seed = {"type": "integer", "default": 4, "minimum": 0, "maximum": 9999, "unit": "unitless",
            "description": "Variation seed (fold phases)"}
    attach_rule = {"relation": "attach_to", "description": "Depends on a table: placed at the table's table_top support-surface centre, same yaw; size it from the table (table_width / table_depth / shape = the table's top). Never placed on its own or on the floor",
                   "room_functions": ["dining", "living", "multi_use", "kitchen"]}
    register("tablecloth", "fitted_drop", fitted_drop, {
        "shape": choice("rect", ["rect", "round"], "Shape of the table top it is cut for"),
        "table_width": number("table_width", 160, 60, 240, "Table top width X (diameter when round)"),
        "table_depth": number("table_depth", 84, 50, 120, "Table top depth Y (ignored when round)"),
        "drop": number("drop", 25, 8, 60, "Overhang hanging below the table top edge (corners of a rect cloth hang ~28% lower)"),
        "fabric": choice("linen", FABRICS, "Cloth: linen, oat linen, white cotton, sage, clay"),
        "fold": number("fold", 1.8, .4, 4, "Gravity-fold amplitude at the hem"),
        "edge": choice("hem", ["hem", "ruffle"], "Plain rolled hem or a gathered 8 cm ruffle at the bottom"),
        "seed": seed},
        {"bbox_cm": {"min": [-84, -46, -32], "max": [84, 46, .3], "size": [168, 92, 32]}, "mount": "host",
         "clearance_cm": {"floor_min": 15}, "role": "decor",
         "support_surfaces": [{"name": "cloth_top", "max_load_kg": 40, "surface_height_cm": .3, "kind": "top", "size_cm": [158, 82], "center_cm": [0, 0, .3]}],
         "attach": {"targets": ["table"], "extend_cm": {"left": 25, "right": 25, "front": 25, "back": 25},
                    "size_rule": "table_width/table_depth = the table top; drop = overhang on every side; keep >= 15 cm above the floor and above chair seats"},
         "description": "Tablecloth cut to a table top (rect or round) falling over the edge with gravity folds, lower cascading corners, rolled hem; optional ruffle. Origin = table-top surface centre; items standing on the table move up by 0.3 cm.",
         "decor": {"category": "table_linen", "footprint_cm": [168, 92], "footprint_area_cm2": 15456, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [168, 92]}},
        [attach_rule, {"relation": "on_top", "description": "Everything on the table (place settings, cake, candles, trays) stands on cloth_top; the cloth does not count as a decor group and does not reduce the free table area"}],
        catalog_label_params=["shape", "drop", "edge"])
    register("tablecloth", "runner", runner, {
        "table_length": number("table_length", 160, 60, 240, "Length of the table along the runner (X)"),
        "width": number("width", 35, 25, 50, "Runner width"),
        "drop": number("drop", 20, 0, 40, "Overhang below the table top at each end (0 = lies flat, ends 3 cm inside the edge)"),
        "fabric": choice("sofa_fabric", FABRICS, "Fabric: linen, oat linen, white cotton, sage, clay"),
        "end": choice("fringe", ["fringe", "hem"], "Knotted fringe or plain hem at both ends")},
        {"bbox_cm": {"min": [-88.7, -18.09, -20.37], "max": [88.75, 18.06, 2.25], "size": [177.45, 36.15, 22.62]}, "mount": "host",  # r28: computed default build
         "clearance_cm": {"floor_min": 20}, "role": "decor",
         "support_surfaces": [{"name": "runner_top", "max_load_kg": 20, "surface_height_cm": RUN_T, "kind": "top", "size_cm": [158, 35], "center_cm": [0, 0, RUN_T]}],
         "attach": {"targets": ["table", "sideboard", "coffee_table"], "extend_cm": {"left": 20, "right": 20},
                    "size_rule": "runs along the long axis of the table, centred; table_length = table length; drop = overhang at each end"},
         "description": "Heavy woven table runner along the centre of a table: an even low-contrast weave, relaxed ripples on the top, wraps both short ends and hangs in soft gravity folds, with a fine full-width thread fringe. Origin = table-top surface centre, long axis = X.",
         "decor": {"category": "table_linen", "footprint_cm": [177.45, 36.15], "footprint_area_cm2": 6400.0, "footprint_shape": "rect",
                   "groups": 0, "host_surface": "surface", "canopy_cm": [177.45, 36.15]}},
        [dict(attach_rule, description="Depends on a table (or sideboard / coffee table): centred on the top along its long axis, same yaw; can lie on top of a tablecloth (raise by the cloth thickness)"),
         {"relation": "on_top", "description": "Centrepiece (flowers, candles, tray) stands on the runner; place settings stay beside it"}],
        catalog_label_params=["table_length", "width", "end"])
