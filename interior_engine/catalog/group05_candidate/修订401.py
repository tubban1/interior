"""玻璃楼梯栏板（立柱式夹具）：三块顺坡斜切钢化玻璃、浅色橡木压顶扶手（开槽嵌玻璃）、缎面不锈钢玻璃夹座与斜垫底板、黑色 EPDM 胶条。

A frameless glass stair balustrade, width W (X) x depth D (Y) x height H (Z), front = local -Y.
It is host-mounted: the base plates bolt to the stair's edge beam (stringer top), which rises
along X; the lowest base-plate corner is z = 0 and the top of the handrail at the high (+X) end is
z = H. Built the way such balustrades are built:

* Three raked (parallelogram) toughened glass panels, panel_thickness_cm thick, with plumb
  vertical edges, 1.2 cm open joints between panels, a bottom edge parallel to the stair line
  (8 cm clear above it) and a top edge parallel to the handrail, so the glass-to-rail line is
  constant along the whole run.  Glass: clear low-iron body with a clear coat and soft diagonal
  reflection streaks that run on across the coplanar panels (mapped once across the run,
  AUTHORED_UV, so the studio render and the web viewer both show a glazed sheet), and polished
  0.8 mm arrises / edges in the green of float-glass edges (a second material on the edge faces).
* Two round glass spigots per panel (5 cm satin stainless): a turned body welded to a raked
  (tapered) base plate that sits on the sloping stair line, and two D-shaped clamp jaws that grip
  BOTH faces of the glass through black EPDM gasket strips; the glass rests on a rubber setting
  block in the slot.  Each 9 x D cm base plate carries four domed fixing screws.
* A light-oak cap handrail (5.6 x 4.4 cm, flat sides under a half-oval grip, chamfered underside)
  routed with a slot that takes the glass top in a U-shaped EPDM glazing gasket, so the rail is
  carried by the glass along its whole length (no sparse standoffs).  The rail is cut plumb at
  both ends and closed with satin-stainless end caps that follow its profile.  Grain runs along the
  rail and folds round the profile (AUTHORED_UV), from an original procedural rift-oak image (one
  20 cm period per 512 px, 2 x 2 in the 1024 px export tile = about 26 px/cm) and a faint pore
  normal map.

Parts never share a face: every resting contact keeps a 0.04 mm air joint, and nothing passes
through anything else.  Hard arrises carry real-scale bevels (glass 0.8 mm, plates 1.5 mm, rail
end and slot 1 mm, caps 0.6 mm, jaw tops 2 mm chamfer).

Parameters: width_cm sets the run (panel widths, spigot spacing and the stair slope); depth_cm sets
the base-plate depth (the plates are the full depth envelope); height_cm sets the guard height
(73.5 % of H, measured from the stair line to the rail top) and, with it, the rise; the glass
thickness follows panel_thickness_cm, and the spigot slot and the rail slot follow it.

All lengths are centimetres in the finished frame and are mapped back through the contract
calibration; a last per-axis fit (a few hundredths of a millimetre, for bevel trimming of the
extreme corners) makes both the default fit and the calibrated fit used for edited parameters land
exactly on the contract box [-W/2, -D/2, 0] .. [W/2, D/2, H].
"""
import hashlib
import json
import math
from pathlib import Path

AUTHORED_UV = 'authored_m'
AIR = 0.004            # resting contacts: 0.04 mm air joint, never a shared plane

# ------------------------------------------------------------------ real-scale sizes (cm)
END_GAP = 3.0          # glass run stops this far inside each end of the box
PANEL_GAP = 1.2        # open joint between panels
SPIGOT_IN = 0.2        # spigot centre from each panel end, fraction of the panel width
CLEAR = 8.0            # glass bottom above the stair line
GUARD_FRAC = 96.3 / 131.0   # rail top above the stair line, fraction of H
SPIGOT_R = 2.5         # 50 mm spigot
JAW_H = 8.5            # clamp jaws above the slot floor
JAW_CH = 0.2           # chamfer on the jaw tops
BLOCK_T = 0.6          # setting block under the glass
BLOCK_X = 1.5          # half length of the setting block
GASKET = 0.2           # EPDM gasket thickness
PLATE_X = 9.0          # base plate length along the run
PLATE_T = 1.0          # base plate thickness at its high end (tapered to the slope)
PLATE_BEVEL = 0.15
SCREW_R = 0.62
SCREW_H = 0.32
SCREW_IN = 1.5         # screw centre from the plate edges
RAIL_W = 5.6
RAIL_H = 4.4
RAIL_SIDE = 2.0        # flat side height under the half-oval grip
RAIL_CH = 0.2          # underside chamfer
SLOT_D = 2.2           # routed slot depth
CAP_T = 0.4            # stainless end cap

OAK = 'stair_rail_light_oak'
OAK_SRGB = 'c9a574'
OAK_ROUGH = .46
OAK_TILE_CM = 40.0     # one 1024 px export tile (2 x 2 periods of 512 px)
STEEL = 'stair_rail_satin_stainless'
STEEL_SRGB = 'bdbbb4'
STEEL_ROUGH = .27
EPDM = 'stair_rail_black_epdm'
EPDM_SRGB = '222527'
GLASS = 'clear_glass'             # contract material slot 栏板 (proposed default)
GLASS_EDGE = 'clear_glass_edge'   # polished edges of the same panes
GLASS_BODY = (.050, .068, .066)
GLASS_SHEEN = (.80, .84, .83)
GLASS_ALPHA = .27
EDGE_TINT = (.10, .27, .20)
EDGE_ALPHA = .72
TEX_PX = 1024
TILE_DEFAULT = .25


# ------------------------------------------------------------------ helpers
def calibration(n, dims):
    scale, shift = [1., 1., 1.], [0., 0., 0.]
    try:
        ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
        scale = list(ref['fit_scale'])
        shift = [o * v / 100 for o, v in zip(ref['fit_offset_relative'], dims)]
    except (OSError, KeyError, ValueError):
        pass
    return scale, shift


def _lin(hexcode):
    out = []
    for i in (0, 2, 4):
        c = int(hexcode[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def _to_srgb(a):
    import numpy as np
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def prism_xz(profile, y0, y1):
    """Closed prism: (x, z) profile extruded along Y from y0 to y1."""
    n = len(profile)
    verts = [(x, y, z) for y in (y0, y1) for x, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def sheared_rail(profile, xa, xb, zline):
    """(y, z') profile extruded along X between plumb end cuts; z' is added to zline(x)."""
    n = len(profile)
    verts = [(x, y, zline(x) + zp) for x in (xa, xb) for y, zp in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return verts, faces


def lathe(profile, cx, cy, seg):
    """Turned solid from an (r, z) profile, bottom to top. A flat end with r = 0 becomes one n-gon,
    a curved end closes on a single pole vertex."""
    verts, faces, rings = [], [], []
    pts = list(profile)
    flat_bottom = pts[0][0] == 0 and abs(pts[1][1] - pts[0][1]) < 1e-9
    flat_top = pts[-1][0] == 0 and abs(pts[-2][1] - pts[-1][1]) < 1e-9
    body = pts[1 if flat_bottom else 0:len(pts) - (1 if flat_top else 0)]
    for r, z in body:
        if r == 0:
            rings.append([len(verts)])
            verts.append((cx, cy, z))
            continue
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring.append(len(verts))
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = [a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]
            f = list(dict.fromkeys(f))
            if len(f) >= 3:
                faces.append(tuple(f))
    if flat_bottom:
        faces.append(tuple(reversed(rings[0])))
    if flat_top:
        faces.append(tuple(rings[-1]))
    return verts, faces


def d_ring(R, g, sgn, n):
    """D-shaped section of one clamp jaw: arc of radius R beyond the chord |y| = g, side sgn."""
    a0 = math.asin(min(.999, g / R))
    return [(R * math.cos(a0 + (math.pi - 2 * a0) * i / n), sgn * R * math.sin(a0 + (math.pi - 2 * a0) * i / n))
            for i in range(n + 1)]


def stack(rings_xy, zs, cx):
    """Closed solid from equal-count planar rings (x, y) at heights zs, capped by n-gons."""
    m = len(rings_xy[0])
    verts = [(cx + x, y, z) for ring, z in zip(rings_xy, zs) for x, y in ring]
    faces = []
    for r in range(len(zs) - 1):
        for i in range(m):
            k = (i + 1) % m
            faces.append((r * m + i, r * m + k, (r + 1) * m + k, (r + 1) * m + i))
    faces.append(tuple(reversed(range(m))))
    faces.append(tuple(range((len(zs) - 1) * m, len(zs) * m)))
    return verts, faces


def rail_profile(t):
    """Cap-rail section (y, z' above the rail underside), with the routed glazing slot."""
    a = RAIL_W / 2
    g = t / 2 + GASKET + 2 * AIR
    ry = RAIL_H - RAIL_SIDE
    top = [(a * math.cos(math.pi * i / 16), RAIL_SIDE + ry * math.sin(math.pi * i / 16)) for i in range(17)]
    p = [(-a + RAIL_CH, 0.0), (-g, 0.0), (-g, SLOT_D), (g, SLOT_D), (g, 0.0), (a - RAIL_CH, 0.0), (a, RAIL_CH)]
    p += top                                   # (a, RAIL_SIDE) .. over the crown .. (-a, RAIL_SIDE)
    p.append((-a, RAIL_CH))
    return p


def cap_profile():
    a = RAIL_W / 2
    ry = RAIL_H - RAIL_SIDE
    p = [(-a + RAIL_CH, 0.0), (a - RAIL_CH, 0.0), (a, RAIL_CH)]
    p += [(a * math.cos(math.pi * i / 16), RAIL_SIDE + ry * math.sin(math.pi * i / 16)) for i in range(17)]
    p.append((-a, RAIL_CH))
    return p


# ------------------------------------------------------------------ layout (cm)
def layout(w, d, h, t):
    G = h * GUARD_FRAC
    x0g, x1g = -w / 2 + END_GAP, w / 2 - END_GAP
    pw = (x1g - x0g - 2 * PANEL_GAP) / 3
    panels = [(x0g + i * (pw + PANEL_GAP), x0g + i * (pw + PANEL_GAP) + pw) for i in range(3)]
    spigots = []
    for a, b in panels:
        spigots += [a + SPIGOT_IN * pw, b - SPIGOT_IN * pw]
    xL = spigots[0] - PLATE_X / 2
    s = (h - G) / (w / 2 - xL)
    L = dict(w=w, d=d, h=h, t=t, G=G, s=s, xL=xL, x0g=x0g, x1g=x1g, pw=pw, panels=panels, spigots=spigots)
    L['zs'] = lambda x: s * (x - xL)                         # stair line (base plate seat)
    L['zrt'] = lambda x: s * (x - xL) + G                    # rail top
    L['zb'] = lambda x: s * (x - xL) + G - RAIL_H            # rail underside
    L['zgt'] = lambda x: s * (x - xL) + G - RAIL_H + SLOT_D - GASKET - 2 * AIR   # glass top
    L['zgb'] = lambda x: s * (x - xL) + CLEAR                # glass bottom
    return L


def parts(w, d, h, t):
    """Every part: dict(name, verts (cm), faces, mats, kind, bevel spec ...)."""
    L = layout(w, d, h, t)
    zs, zb, zgt, zgb = L['zs'], L['zb'], L['zgt'], L['zgb']
    out = []

    # glass panels
    for i, (a, b) in enumerate(L['panels']):
        prof = [(a, zgb(a)), (b, zgb(b)), (b, zgt(b)), (a, zgt(a))]
        v, f = prism_xz(prof, -t / 2, t / 2)
        out.append(dict(name=f'toughened_glass_panel.{i}', verts=v, faces=f, mats=[GLASS, GLASS_EDGE],
                        kind='glass', bevel=(0.08, 1, 30, 1)))

    # oak cap rail, its glazing gasket and the stainless end caps
    xa, xb = -w / 2 + CAP_T + AIR, w / 2 - CAP_T - AIR
    v, f = sheared_rail(rail_profile(t), xa, xb, zb)
    out.append(dict(name='oak_cap_handrail', verts=v, faces=f, mats=[OAK], kind='rail', bevel=(0.10, 2, 60, -1),
                    profile=rail_profile(t), xa=xa))
    ao, ai = t / 2 + GASKET + AIR, t / 2 + AIR
    ztop, zin, zbot = SLOT_D - AIR, SLOT_D - AIR - GASKET, SLOT_D - 1.8
    # outer top corners chamfered, clear of the 1 mm rounding in the slot's inner corners
    u = [(-ao, zbot), (-ai, zbot), (-ai, zin), (ai, zin), (ai, zbot), (ao, zbot), (ao, ztop - .15), (ao - .15, ztop),
         (-ao + .15, ztop), (-ao, ztop - .15)]
    v, f = sheared_rail(u, xa + .5, xb - .5, zb)
    out.append(dict(name='rail_glazing_gasket', verts=v, faces=f, mats=[EPDM], kind='plain', bevel=None))
    for side, (c0, c1) in (('low', (-w / 2, -w / 2 + CAP_T)), ('high', (w / 2 - CAP_T, w / 2))):
        v, f = sheared_rail(cap_profile(), c0, c1, zb)
        out.append(dict(name=f'handrail_end_cap.{side}', verts=v, faces=f, mats=[STEEL], kind='plain',
                        bevel=(0.06, 2, 60, -1)))

    # spigots: tapered base plate, screws, turned body, two jaws, gaskets, setting block
    g = t / 2 + GASKET + 2 * AIR
    R = SPIGOT_R
    for k, xc in enumerate(L['spigots']):
        lo_x, hi_x = xc - PLATE_X / 2, xc + PLATE_X / 2
        ptop = zs(hi_x) + PLATE_T
        v, f = prism_xz([(lo_x, zs(lo_x)), (hi_x, zs(hi_x)), (hi_x, ptop), (lo_x, ptop)], -d / 2, d / 2)
        out.append(dict(name=f'raked_base_plate.{k}', verts=v, faces=f, mats=[STEEL], kind='plain',
                        bevel=(PLATE_BEVEL, 2, 30, -1)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = xc + sx * (PLATE_X / 2 - SCREW_IN), sy * (d / 2 - SCREW_IN)
                z0 = ptop + AIR
                prof = [(0.0, z0), (SCREW_R, z0), (SCREW_R, z0 + .08)]
                prof += [(SCREW_R * math.cos(math.pi / 2 * j / 4), z0 + .08 + (SCREW_H - .08) * math.sin(math.pi / 2 * j / 4))
                         for j in range(1, 4)]
                prof.append((0.0, z0 + SCREW_H))
                v, f = lathe(prof, cx, cy, 16)
                out.append(dict(name=f'domed_fixing_screw.{k}.{sx:+d}{sy:+d}', verts=v, faces=f, mats=[STEEL],
                                kind='plain', bevel=None))
        zf = zgb(xc - BLOCK_X) - BLOCK_T                   # slot floor
        z0 = ptop + AIR
        prof = [(0.0, z0), (R - .15, z0), (R, z0 + .15), (R, zf), (0.0, zf)]
        v, f = lathe(prof, xc, 0.0, 32)
        out.append(dict(name=f'spigot_body.{k}', verts=v, faces=f, mats=[STEEL], kind='plain', bevel=None))
        zj = zf + JAW_H
        for sgn, tag in ((-1, 'front'), (1, 'rear')):
            outer = d_ring(R, g, sgn, 12)
            inner = d_ring(R - JAW_CH, g + JAW_CH, sgn, 12)
            v, f = stack([outer, outer, inner], [zf + AIR, zj - JAW_CH, zj], xc)
            out.append(dict(name=f'spigot_clamp_jaw.{k}.{tag}', verts=v, faces=f, mats=[STEEL], kind='plain', bevel=None))
            half = math.sqrt(R * R - g * g) - .03
            y0, y1 = sorted((sgn * (t / 2 + AIR), sgn * (t / 2 + AIR + GASKET)))
            v, f = prism_xz([(xc - half, zf + 2 * AIR), (xc + half, zf + 2 * AIR), (xc + half, zj - .25),
                             (xc - half, zj - .25)], y0, y1)
            out.append(dict(name=f'spigot_gasket.{k}.{tag}', verts=v, faces=f, mats=[EPDM], kind='plain', bevel=None))
        a, b = xc - BLOCK_X, xc + BLOCK_X
        v, f = prism_xz([(a, zf + 2 * AIR), (b, zf + 2 * AIR), (b, zgb(b) - AIR), (a, zgb(a) - AIR)],
                        -(t / 2 - .1), t / 2 - .1)
        out.append(dict(name=f'setting_block.{k}', verts=v, faces=f, mats=[EPDM], kind='plain', bevel=None))
    return out, L


# ------------------------------------------------------------------ textures
def oak_block(seed=401, n=TEX_PX // 2, rings=46):
    """One periodic n x n period of rift-sawn light oak: linear colour and relief (m).
    Columns run along the grain (U), rows across it (V)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tau = 2 * math.pi
    c = (np.arange(n, dtype=np.float64) + .5) / n
    U, V = np.meshgrid(c, c)
    ph = rng.uniform(0, tau, 12)
    wander = (.0080 * np.sin(tau * (U + .25 * np.sin(tau * V + ph[0])) + ph[1])
              + .0030 * np.sin(tau * (2 * U + V) + ph[2]) + .0012 * np.sin(tau * (5 * U - 3 * V) + ph[3]))
    width = rng.lognormal(0, .38, rings)
    width /= width.sum()
    start = np.concatenate([[0], np.cumsum(width)[:-1]])
    late_dark = rng.uniform(.6, 1.1, rings)
    q = np.mod(V + wander, 1.0)
    idx = np.clip(np.searchsorted(start, q.ravel(), side='right') - 1, 0, rings - 1).reshape(q.shape)
    into = (q - start[idx]) / width[idx]
    early = np.exp(-into / .22) * late_dark[idx]
    late = np.exp(-(1 - into) / .12) * .45

    def streaks(prob, length):
        hit = (rng.random((n, n)) < prob).astype(np.float64)
        run = np.zeros_like(hit)
        for k in range(length):
            run += np.roll(hit, k, axis=1)
        return np.minimum(run, 1.0)
    pores = np.minimum(streaks(.0012 + .020 * np.minimum(early, 1), 10)
                       + .6 * streaks(.0003 + .005 * np.minimum(early, 1), 26), 1.3)
    m = 16
    coarse = rng.standard_normal((n, n // m))
    tt = np.arange(m) / m
    tt = tt * tt * (3 - 2 * tt)
    fibre = np.repeat(coarse, m, axis=1)
    fibre = fibre + (np.repeat(np.roll(coarse, -1, axis=1), m, axis=1) - fibre) * np.tile(tt, n // m)[None, :]
    fibre = (fibre + np.roll(fibre, 1, axis=0)) * .5
    # medullary rays of rift oak: short, slightly lighter flecks across the grain
    rays = streaks(.00035, 5) * (rng.random((n, n)) < .5)
    tone = .050 * np.sin(tau * V + ph[4]) + .018 * np.sin(tau * 2 * V + ph[5]) + .010 * np.sin(tau * U + ph[6])
    shade = 1 - .38 * early - .10 * late - .30 * pores + .020 * fibre + .05 * rays + tone
    shade = shade / shade.mean()
    tint = np.array(_lin(OAK_SRGB))
    dark = np.clip(1 - shade, -.3, 1)[:, :, None]
    col = tint[None, None, :] * shade[:, :, None] * (1 + dark * np.array([.04, -.02, -.36])[None, None, :])
    relief = -(12e-6 * np.minimum(early, 1) + 26e-6 * pores)
    return np.clip(col, 0, 1), relief


def sheen_image(px=TEX_PX):
    """Glass colour (linear): low-iron body plus a soft reflection band. The whole glass run is
    mapped onto the central half of the tile (0.25..0.75), which the export's seamless cross-fade
    leaves untouched; outside it the pattern is edge-extended. s runs along the run, t up the pane."""
    import numpy as np
    c = (np.arange(px, dtype=np.float32) + .5) / px
    s = np.clip((c - .25) / .5, 0, 1)[None, :]
    t = np.clip((c - .25) / .5, 0, 1)[:, None]
    X, Z = s * 204.0, t * 85.0
    q = .62 * X + .78 * Z
    # Three crisp window-glint pairs over a faint broad wash: sharp, sparse glints read as clear
    # polished glass (a broad milky band reads as frosted acrylic). The mid pair crosses the middle
    # pane at about two-thirds height, so a close look at the pane still shows a glint.
    g = lambda c, wd: np.exp(-((q - c) / wd) ** 2)
    sheen = (.14 * g(96, 22) + .10 * g(40, 14) + .05 * t
             + .80 * g(113, 2.4) + .45 * g(104.5, 1.2)
             + .60 * g(46, 2.0) + .32 * g(52.5, 1.0)
             + .55 * g(160, 2.2) + .28 * g(166, 1.0))
    sheen = np.clip(sheen, 0, 1)
    body = np.array(GLASS_BODY, np.float32)[None, None, :]
    lift = np.array(GLASS_SHEEN, np.float32)[None, None, :]
    return body + lift * sheen[:, :, None]


def _principled(mat):
    return next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')


def _put(p, key, value):
    if key in p.inputs:
        p.inputs[key].default_value = value


def _image(name, rgb, data=False):
    import bpy
    import numpy as np
    img = bpy.data.images.get(name)
    if img is not None:
        bpy.data.images.remove(img)
    h, w = rgb.shape[:2]
    tex = np.ones((h, w, 4), np.float32)
    tex[:, :, :3] = rgb
    img = bpy.data.images.new(name, width=w, height=h, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def _plain(name, srgb, rough, metallic):
    import bpy
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    p = _principled(mat)
    tint = _lin(srgb)
    _put(p, 'Base Color', (*tint, 1)); _put(p, 'Metallic', metallic); _put(p, 'Roughness', rough)
    for key in ('Coat Weight', 'Sheen Weight', 'Transmission Weight', 'Emission Strength'):
        _put(p, key, 0.0)
    mat.diffuse_color = (*tint, 1)
    return mat


def make_materials():
    import bpy
    import numpy as np
    if bpy.data.materials.get(STEEL) is None:
        steel = _plain(STEEL, STEEL_SRGB, STEEL_ROUGH, 1.0)
        _put(_principled(steel), 'Specular IOR Level', .5)
    if bpy.data.materials.get(EPDM) is None:
        _plain(EPDM, EPDM_SRGB, .72, 0.0)
    if bpy.data.materials.get(OAK) is None:
        mat = _plain(OAK, OAK_SRGB, OAK_ROUGH, 0.0)
        col, relief = oak_block()
        n = col.shape[0]
        nt = mat.node_tree
        p = _principled(mat)
        node = nt.nodes.new('ShaderNodeTexImage')
        node.image = _image('Texture_' + OAK, np.tile(_to_srgb(col), (2, 2, 1)))
        node.extension = 'REPEAT'
        nt.links.new(node.outputs['Color'], p.inputs['Base Color'])
        dx = OAK_TILE_CM / 2 / 100 / n
        su = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) / (2 * dx)
        sv = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) / (2 * dx)
        nrm = np.stack([-su, -sv, np.ones_like(su)], axis=2)
        nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
        nnode = nt.nodes.new('ShaderNodeTexImage')
        nnode.image = _image('Relief_' + OAK, np.tile(nrm * .5 + .5, (2, 2, 1)), data=True)
        nnode.extension = 'REPEAT'
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(nnode.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
        mean = [float(v) for v in col.reshape(-1, 3).mean(0)]
        mat.diffuse_color = (*mean, 1)
    # Glass without a transmission lobe (the web viewer drops transmissive panes seen through
    # another one): a dark low-iron body at low alpha, a clear coat, and green polished edges.
    for key, tint, alpha, rough in ((GLASS, GLASS_BODY, GLASS_ALPHA, .015), (GLASS_EDGE, EDGE_TINT, EDGE_ALPHA, .08)):
        if bpy.data.materials.get(key) is not None:
            continue
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        p = _principled(mat)
        _put(p, 'Base Color', (*tint, 1)); _put(p, 'Metallic', 0.0); _put(p, 'Roughness', rough)
        _put(p, 'Transmission Weight', 0.0); _put(p, 'IOR', 1.52); _put(p, 'Specular IOR Level', 1.0)
        _put(p, 'Alpha', alpha)
        if key == GLASS:
            _put(p, 'Coat Weight', 1.0); _put(p, 'Coat Roughness', .02); _put(p, 'Coat IOR', 1.52)
            node = mat.node_tree.nodes.new('ShaderNodeTexImage')
            node.image = _image('Texture_' + GLASS, _to_srgb(sheen_image()))
            node.extension = 'EXTEND'
            mat.node_tree.links.new(node.outputs['Color'], p.inputs['Base Color'])
        mat.diffuse_color = (*tint, alpha)
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'BLENDED'
        mat.use_backface_culling = False


def export_tile(mat):
    try:
        from interior_engine.export import gltf_materials
        return float(gltf_materials.tile_size_m(mat))
    except Exception:
        return TILE_DEFAULT


def export_offset(obname):
    h = hashlib.sha256(f'{obname}:0'.encode('utf-8')).digest()
    return h[0] / 255 * 2, h[1] / 255 * 2


# ------------------------------------------------------------------ texture coordinates
def glass_uv(me, to_cm, L, tile, shift):
    """Whole glass run mapped once onto the central half of the export tile."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    run = L['x1g'] - L['x0g']
    for poly in me.polygons:
        for li in poly.loop_indices:
            x, y, z = to_cm(me.vertices[me.loops[li].vertex_index].co)
            lo, hi = L['zgb'](x), L['zgt'](x)
            s = min(1., max(0., (x - L['x0g']) / run))
            t = min(1., max(0., (z - lo) / (hi - lo)))
            U, V = .25 + .5 * s, .25 + .5 * t
            layer.data[li].uv = ((U - shift[0]) * tile, (V - shift[1]) * tile)


def rail_uv(me, part, L, tile):
    """Grain along the rail (true length on the slope), folded round the section perimeter.
    Authored before any bevel, on the extruded prism (two stations x profile)."""
    layer = me.uv_layers.get(AUTHORED_UV) or me.uv_layers.new(name=AUTHORED_UV)
    prof = part['profile']
    n = len(prof)
    per = [0.0]
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]
        per.append(per[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    k = tile / (OAK_TILE_CM / 100)
    cosine = 1 / math.sqrt(1 + L['s'] ** 2)
    xa = part['xa']
    verts = part['verts']
    for fi, poly in enumerate(me.polygons):
        f = part['faces'][fi]
        if len(f) == 4 and not (f[0] < n) == (f[2] < n) and max(f) < 2 * n and poly.loop_total == 4:
            i = min(v % n for v in f)
            j = max(v % n for v in f)
            wrap = (i == 0 and j == n - 1)
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                x = verts[vi][0]
                pi = vi % n
                pv = per[n] if (wrap and pi == 0) else per[pi]
                layer.data[li].uv = ((x - xa) / cosine / 100 * k, pv / 100 * k)
        else:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                _, y, z = verts[vi]
                layer.data[li].uv = (y / 100 * k, z / 100 * k)


# ------------------------------------------------------------------ build
def _bevel_and_shade(ob, bevel, scale, limit_deg=35.0):
    import bpy
    import bmesh
    if bevel:
        width, segments, angle, material = bevel
        mod = ob.modifiers.new('eased_arris', 'BEVEL')
        mod.width = width / 100 / max(scale)
        mod.segments = segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(angle)
        mod.use_clamp_overlap = True
        mod.material = material
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph, preserve_all_data_layers=True)
        ob.modifiers.clear()
        old = ob.data
        ob.data = mesh
        mesh.name = old.name
        bpy.data.meshes.remove(old)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    lim = math.radians(limit_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) != 2 or e.calc_face_angle(math.pi) > lim)
    bm.to_mesh(me)
    bm.free()
    me.update()


def build(n, b):
    import bpy
    w, d, h = [float(v) for v in b.dims]
    t = float(b.params.get('panel_thickness_cm', 1.3))
    scale, shift = calibration(n, (w, d, h))
    to_m = lambda q: tuple((q[k] / 100 - shift[k]) / scale[k] for k in range(3))
    to_cm = lambda co: tuple((co[k] * scale[k] + shift[k]) * 100 for k in range(3))
    make_materials()
    plist, L = parts(w, d, h, t)
    for part in plist:
        ob = b.create(part['name'], [to_m(v) for v in part['verts']], part['faces'], part['mats'][0], recalc=True)
        me = ob.data
        for extra in part['mats'][1:]:
            me.materials.append(bpy.data.materials[extra])
        if part['kind'] == 'glass':
            idx = [0 if abs(p.normal[1]) > .9 else 1 for p in me.polygons]
            me.polygons.foreach_set('material_index', idx)
            me.update()
            glass_uv(me, to_cm, L, export_tile(bpy.data.materials[GLASS]), export_offset(ob.name))
        elif part['kind'] == 'rail':
            rail_uv(me, part, L, export_tile(bpy.data.materials[OAK]))
        _bevel_and_shade(ob, part['bevel'], scale)
    # Final per-axis fit onto the contract box (bevels trim the extreme corners by < 0.1 mm).
    box_lo, box_hi = (-w / 2, -d / 2, 0.0), (w / 2, d / 2, h)
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for ob in b.objects:
        for v in ob.data.vertices:
            c = to_cm(v.co)
            for k in range(3):
                lo[k] = min(lo[k], c[k]); hi[k] = max(hi[k], c[k])
    fac = [(box_hi[k] - box_lo[k]) / (hi[k] - lo[k]) for k in range(3)]
    for ob in b.objects:
        me = ob.data
        for v in me.vertices:
            c = to_cm(v.co)
            v.co = to_m(tuple(box_lo[k] + (c[k] - lo[k]) * fac[k] for k in range(3)))
        me.update()
