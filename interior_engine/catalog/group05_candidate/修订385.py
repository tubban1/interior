"""贴墙温室（lean-to）：浅色木基座、暖白粉末喷涂铝框、透明园艺玻璃、靠墙一侧高处开门。

A lean-to greenhouse that stands on the floor against a house wall (front = local -Y, the low
eave side; the high side with the wall plate and its flashing cap is at +Y, the contract bbox
back plane y = +depth/2). It sits on a light oiled-ash timber base. The frame is warm-white
powder-coated aluminium (not bare metal): corner posts, front mullions at the post-spacing
rhythm, sill rails, a mid-height transom on every wall, an eave beam with a glazing ledge, a
half-round gutter with stop ends, sloping roof glazing bars and a wall plate with a flashing cap.
Panes are separate sheets of clear horticultural glass seated in the bars (edges run into the
glazing channels). The roof glass is lapped half way up each bay, and one bay carries a
top-hung roof vent. The door is in the +X end wall, hung on the back corner post where the
roof is highest, so it gives about 1.8 m clear height at a 72 cm clear width; the -X end wall
is fixed glazing. Inside, a slatted ash staging bench stands along the back wall, clear of
the door.

All sizes are centimetres in the finished (fitted) frame and are mapped back through the
contract calibration, so the default fit and the calibrated fit used for edited parameters both
land exactly on the contract box. Profiles and pane thicknesses are real-scale and do not
stretch with the envelope; only lengths follow width/depth/height. post_spacing_cm sets the
number of front/back/roof bays exactly as the shared recipe did (round(width / spacing), at
least 3) and panel_thickness_cm is the glass thickness.

Joints: members never share a face. A rail that meets a post stops 0.5 mm inside it and is
0.2 mm shallower on each face, members resting on another are let in by 0.2-0.5 mm, glass
edges run 1 cm into the bars that hold them. Lapped roof panes keep a 0.2 mm air gap.
"""
import json
import math
from pathlib import Path

# ---------------------------------------------------------------- real-scale profiles (cm)
TIMBER_H = 12.0      # oiled ash base boards
TIMBER_W = 7.0
POST = 5.0           # corner posts and mullions are POST deep
POST_W = 5.0         # corner post width
BAR_W = 4.5          # mullions, end-wall bars, door jambs
SILL_H = 4.0
TRANSOM_H = 4.0
EAVE_H = 7.0
RAFTER_D = 5.0       # roof glazing bar depth, normal to the roof
RAFTER_W = 4.5
END_RAFTER_W = 5.5
PLATE_D = 6.0        # wall plate depth (y) at the back
PLATE_DROP = 14.0    # wall plate bottom below the top
CAP_D = 11.0         # flashing cap reach over the roof
GUTTER_DROP = 3.0    # gutter top below the eave
GLASS_SET = 1.0      # roof glass top below the bar top
EMB = 0.05           # let-in of butt joints
SEAT = 0.02          # let-in of members resting on the timber base
GE = 1.0             # glass edge depth inside its glazing channel
INSET = 0.2          # rails are this much shallower on each face than the posts they meet
FRAME_IN = 0.5       # end-wall framing stands this far inside the end of the timber/eave/roof
DOOR_CLEAR_W = 72.0
DOOR_CLEAR_H = 182.0
THRESHOLD_H = 1.5
EAVE_SHARE = 0.70    # eave height as share of the overall height (as the shared recipe)
TRANSOM_SHARE = 0.45

GLASS = 'clear_glass'                    # contract material slot 透明围护板
GLASS_EDGE = 'clear_glass_edge'          # the sawn edges of the same panes (green, as float glass edges are)
FRAME = 'warm_white_powder_coat'
TIMBER = 'oiled_ash'
HARDWARE = 'graphite_powder_coat'

FINISH = {   # sRGB, roughness
    FRAME: ('ebe6da', .40),
    HARDWARE: ('4e5354', .45),
}

CONTRACT = Path(__file__).resolve().parent / 'contracts' / 'INT-B-385.json'


# ---------------------------------------------------------------- mesh primitives (cm)
def cuboid(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    assert x1 > x0 and y1 > y0 and z1 > z0, (lo, hi)
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return vs, fs


def prism(poly, lo, hi, axis):
    """Closed prism of a simple polygon given in the two other axes, from lo to hi along axis."""
    assert hi > lo and len(poly) >= 3
    others = [a for a in range(3) if a != axis]
    vs = []
    for at in (lo, hi):
        for u, v in poly:
            q = [0.0, 0.0, 0.0]
            q[axis] = at; q[others[0]] = u; q[others[1]] = v
            vs.append(tuple(q))
    n = len(poly)
    fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    fs += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return vs, fs


def zcyl(cx, cy, r, z0, z1, seg=16):
    poly = [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    return prism(poly, z0, z1, 2)


# ---------------------------------------------------------------- layout
def layout(w, d, h, glass, spacing):
    """Every part as (name, vertices cm, faces, material, bevel cm, smooth)."""
    parts = []

    def add(name, mesh, mat, bevel, smooth=False):
        parts.append((name, mesh[0], mesh[1], mat, bevel, smooth))

    hw = w / 2
    ymin, ymax = -d / 2, d / 2
    cols = max(3, round(w / spacing))
    gutter = 8.5
    yf = ymin + gutter                 # outer face of the front wall framing
    yb = ymax                          # house-wall side
    ze = round(EAVE_SHARE * h, 4)      # top of the eave beam
    fx = hw - FRAME_IN                 # outer face of the end-wall framing
    zs = TIMBER_H + SILL_H             # top of the sill rails
    zm = zs + TRANSOM_SHARE * (ze - EAVE_H - zs)   # transom centre

    # Roof: bar underside passes over the inner edge of the eave beam and into the wall plate.
    ya, za = yf + POST, ze
    yz, zz = yb - PLATE_D, h - 12.0
    slope = (zz - za) / (yz - ya)
    cos_t = 1 / math.sqrt(1 + slope * slope)
    hv = RAFTER_D / cos_t                          # vertical depth of a roof bar

    def rb(y):                                     # roof bar underside
        return za + slope * (y - ya)

    def rt(y):                                     # roof bar top
        return rb(y) + hv

    def gb(y):                                     # roof glass underside (lower pane)
        return rt(y) - GLASS_SET - glass

    def roof_prism(y0, y1, bottom, depth, x0, x1):
        """Sloped member whose underside follows bottom(y) (+ offset) between y0 and y1."""
        poly = [(y0, bottom(y0)), (y1, bottom(y1)), (y1, bottom(y1) + depth), (y0, bottom(y0) + depth)]
        return prism(poly, x0, x1, 0)

    def wall_top(y0, y1, z0, extra):
        """End-wall member from z0 up to the roof bar underside (+extra), between y0 and y1."""
        return [(y0, z0), (y1, z0), (y1, rb(y1) + extra), (y0, rb(y0) + extra)]

    # ---------------- timber base (light oiled ash), stands on the floor
    add('timber.base.front', cuboid((-hw, yf - 0.5, 0), (hw, yf + TIMBER_W, TIMBER_H)), TIMBER, .3)
    add('timber.base.back', cuboid((-hw, yb - TIMBER_W, 0), (hw, yb, TIMBER_H)), TIMBER, .3)
    for s in (-1, 1):
        x0, x1 = sorted((s * (hw - .3), s * (hw - TIMBER_W)))
        add('timber.base.end', cuboid((x0, yf + TIMBER_W - SEAT, .01), (x1, yb - TIMBER_W + SEAT, TIMBER_H - .01)), TIMBER, .3)

    # ---------------- front and back walls
    xs = [-hw + w * i / cols for i in range(1, cols)]          # mullion centres = roof bar centres
    bars = [(-fx, -fx + POST_W)] + [(x - BAR_W / 2, x + BAR_W / 2) for x in xs] + [(fx - POST_W, fx)]
    walls = (('front', yf, yf + POST, ze - EAVE_H), ('back', yb - POST - .3, yb - .3, h - PLATE_DROP))
    for side, y0, y1, ztop in walls:
        for k, (x0, x1) in enumerate(bars):
            corner = k in (0, len(bars) - 1)
            add(f'{side}.{"corner.post" if corner else "mullion"}',
                cuboid((x0, y0, TIMBER_H - SEAT if corner else zs - EMB), (x1, y1, ztop + EMB)), FRAME, .2)
        add(f'{side}.sill.rail', cuboid((bars[0][1] - EMB, y0 + INSET, TIMBER_H - SEAT / 2), (bars[-1][0] + EMB, y1 - INSET, zs)), FRAME, .2)
        gy = y0 + 2.0
        for (a0, a1), (b0, b1) in zip(bars, bars[1:]):
            add(f'{side}.transom', cuboid((a1 - EMB, y0 + INSET, zm - TRANSOM_H / 2), (b0 + EMB, y1 - INSET, zm + TRANSOM_H / 2)), FRAME, .2)
            for z0, z1 in ((zs, zm - TRANSOM_H / 2), (zm + TRANSOM_H / 2, ztop)):
                add(f'{side}.glass.pane', cuboid((a1 - GE, gy - glass / 2, z0 - GE), (b0 + GE, gy + glass / 2, z1 + GE)), GLASS, .08)
    # Eave beam (3-4 mm proud of the posts) with its glazing ledge between the roof bars.
    ye = yf - .4
    add('eave.beam', cuboid((-hw + .1, ye, ze - EAVE_H), (hw - .1, yf + POST + .2, ze)), FRAME, .2)

    # Roof bars: two end bars flush with the ends, intermediate bars over the mullions.
    rafters = [(-hw + .25, -hw + .25 + END_RAFTER_W)] + [(x - RAFTER_W / 2, x + RAFTER_W / 2) for x in xs] + [(hw - .25 - END_RAFTER_W, hw - .25)]
    yr0 = ye - .8
    for x0, x1 in rafters:
        add('roof.glazing.bar', roof_prism(yr0, yz + EMB, rb, hv, x0, x1), FRAME, .2)
    ylap = (yf + yz) / 2
    vent_bay = 1
    ys1 = yb - CAP_D - .6                     # top of the vent sash, under the cap lip
    ys0 = ys1 - 52.0
    for k, ((a0, a1), (b0, b1)) in enumerate(zip(rafters, rafters[1:])):
        add('eave.glazing.ledge', prism([(ye + .3, ze - EMB), (yf + POST, ze - EMB), (yf + POST, gb(yf + POST) + EMB), (ye + .3, gb(ye + .3) + EMB)],
                                        a1 - EMB, b0 + EMB, 0), FRAME, .1)
        gx0, gx1 = a1 - GE, b0 + GE
        lower = lambda y: gb(y)
        upper = lambda y: gb(y) + glass + .02          # lapped over the lower pane
        add('roof.glass.lower', roof_prism(yf - 3.0, ylap + 1.5, lower, glass, gx0, gx1), GLASS, .08)
        if k != vent_bay:
            add('roof.glass.upper', roof_prism(ylap - 1.5, yz + .15, upper, glass, gx0 + .05, gx1 - .05), GLASS, .08)
            continue
        # Top-hung roof vent: the fixed pane stops under the sash, a short strip runs on under the cap.
        add('roof.glass.upper', roof_prism(ylap - 1.5, ys0 + 2.5, upper, glass, gx0 + .05, gx1 - .05), GLASS, .08)
        add('roof.glass.vent.head', roof_prism(ys1 - 2.5, yz + .15, upper, glass, gx0 + .05, gx1 - .05), GLASS, .08)
        sx0, sx1 = a1 - 1.5, b0 + 1.5
        sash = lambda y: rt(y) - .1
        sd = 2.5 / cos_t
        sw = 3.5
        add('roof.vent.stile', roof_prism(ys0, ys1, sash, sd, sx0, sx0 + sw), FRAME, .15)
        add('roof.vent.stile', roof_prism(ys0, ys1, sash, sd, sx1 - sw, sx1), FRAME, .15)
        # Rails are let into the stiles and stand 0.2 mm inside their top and bottom faces.
        rail = lambda y: sash(y) + .02
        add('roof.vent.rail', roof_prism(ys0 + .1, ys0 + sw, rail, sd - .04, sx0 + sw - EMB, sx1 - sw + EMB), FRAME, .15)
        add('roof.vent.rail', roof_prism(ys1 - sw, ys1 - .1, rail, sd - .04, sx0 + sw - EMB, sx1 - sw + EMB), FRAME, .15)
        mid = lambda y: sash(y) + sd / 2 - glass / 2
        add('roof.vent.glass', roof_prism(ys0 + sw - GE, ys1 - sw + GE, mid, glass, sx0 + sw - GE, sx1 - sw + GE), GLASS, .08)
        # Hinge strip: its lower edge is let into the head rail, its underside sits 0.4 mm above the rail's.
        add('roof.vent.hinge', roof_prism(ys1 - .8, yb - CAP_D + .3, lambda y: sash(y) + .06, 1.6, sx0 + 2.0, sx1 - 2.0), FRAME, .1)
    # Wall plate against the house wall and the flashing cap over the roof head.
    add('wall.plate', cuboid((-hw + .1, yb - PLATE_D, h - PLATE_DROP), (hw - .1, yb - .2, h - 4.5)), FRAME, .2)
    add('flashing.cap', prism([(yb, h), (yb - CAP_D, h), (yb - CAP_D, rt(yb - CAP_D) - .2), (yb, rt(yb) - .2)], -hw, hw, 0), FRAME, .15)

    # Half-round gutter with stop ends, let into the eave beam face.
    gy0, gy1 = ymin, ye + .2
    zt = ze - GUTTER_DROP
    r = (gy1 - gy0) / 2
    yc, zc = (gy0 + gy1) / 2, zt - 2.0
    th = .3
    seg = 14
    def contour(front, back=gy1):
        rr = (back - front) / 2
        cy = (back + front) / 2
        return [(back, zt), (back, zc)] + [(cy + rr * math.cos(math.pi * k / seg), zc - rr * math.sin(math.pi * k / seg)) for k in range(1, seg)] + [(front, zc), (front, zt - .8)]
    end_outline = contour(gy0, gy1 + .1)          # stop ends: 1 mm fuller than the gutter they close
    gy0 += .1
    r = (gy1 - gy0) / 2
    yc = (gy0 + gy1) / 2
    outer = contour(gy0)
    inner = [(gy0 + th, zt - .8), (gy0 + th, zc)] + [(yc + (r - th) * math.cos(math.pi * k / seg), zc - (r - th) * math.sin(math.pi * k / seg)) for k in range(seg - 1, 0, -1)] + [(gy1 - th, zc), (gy1 - th, zt)]
    add('gutter', prism(outer + inner, -hw + .3, hw - .3, 0), FRAME, .03, True)
    for s in (-1, 1):
        x0, x1 = sorted((s * hw, s * (hw - .35)))
        add('gutter.stop.end', prism(end_outline, x0, x1, 0), FRAME, .05, True)

    # ---------------- end walls (door in +X, fixed glazing in -X)
    yo1 = yb - .3 - POST                              # back corner post inner face
    yo0 = yo1 - DOOR_CLEAR_W                          # front jamb inner face
    yj = yo0 - BAR_W                                  # front jamb outer face
    ym = (yf + POST + yj) / 2                         # mid bar centre
    zthr = TIMBER_H + THRESHOLD_H
    zhb = min(zthr + DOOR_CLEAR_H, rb(yj) - 4.5 - 6.0)   # door head underside
    zht = zhb + 4.5
    for s in (-1, 1):
        x0, x1 = sorted((s * fx, s * (fx - POST)))
        gx = s * (fx - 2.0)
        ex = lambda a, b: (a, b)
        vbars = [(ym - BAR_W / 2, ym + BAR_W / 2), (yj, yo0)]
        for y0, y1 in vbars:
            add('end.wall.bar' if s < 0 or y1 != yo0 else 'door.jamb',
                prism(wall_top(y0, y1, zs - EMB if (s < 0 or y1 != yo0) else TIMBER_H - SEAT, EMB), x0, x1, 0), FRAME, .2)
        door = s > 0
        sill_end = yj + EMB if door else yo1 + EMB
        add('end.sill.rail', cuboid((x0 + INSET, yf + POST - EMB, TIMBER_H - .03), (x1 - INSET, sill_end, zs)), FRAME, .2)
        sections = [(yf + POST, vbars[0][0]), (vbars[0][1], yj)] + ([] if door else [(yo0, yo1)])
        for y0, y1 in sections:
            add('end.transom', cuboid((x0 + INSET, y0 - EMB, zm - TRANSOM_H / 2), (x1 - INSET, y1 + EMB, zm + TRANSOM_H / 2)), FRAME, .2)
            add('end.glass.pane', cuboid((gx - glass / 2, y0 - GE, zs - GE), (gx + glass / 2, y1 + GE, zm - TRANSOM_H / 2 + GE)), GLASS, .08)
            add('end.glass.pane', prism(wall_top(y0 - GE, y1 + GE, zm + TRANSOM_H / 2 - GE, GE), gx - glass / 2, gx + glass / 2, 0), GLASS, .08)
        if not door:
            continue
        add('door.threshold', cuboid((x0 + INSET, yo0 - EMB, TIMBER_H - .03), (x1 - INSET, yo1 + EMB, zthr)), FRAME, .1)
        add('door.head', cuboid((x0 + INSET, yo0 - EMB, zhb), (x1 - INSET, yo1 + EMB, zht)), FRAME, .2)
        add('door.head.glass', prism(wall_top(yo0 - GE, yo1 + GE, zht - GE, GE), gx - glass / 2, gx + glass / 2, 0), GLASS, .08)
        # Hinged leaf, recessed in the opening, hung on the back corner post.
        lx0, lx1 = fx - 4.6, fx - 2.1
        ly0, ly1 = yo0 + .4, yo1 - .4
        lz0, lz1 = zthr + .6, zhb - .4
        st = 4.5
        add('door.leaf.stile', cuboid((lx0, ly0, lz0), (lx1, ly0 + st, lz1)), FRAME, .15)
        add('door.leaf.stile', cuboid((lx0, ly1 - st, lz0), (lx1, ly1, lz1)), FRAME, .15)
        rails = [(lz0 + .1, lz0 + 10.0), (zm - 2.25, zm + 2.25), (lz1 - st, lz1 - .1)]
        for z0, z1 in rails:
            add('door.leaf.rail', cuboid((lx0 + INSET, ly0 + st - EMB, z0), (lx1 - INSET, ly1 - st + EMB, z1)), FRAME, .15)
        lg = (lx0 + lx1) / 2
        for (_, z0), (z1, _) in zip(rails, rails[1:]):
            add('door.leaf.glass', cuboid((lg - glass / 2, ly0 + st - GE, z0 - GE), (lg + glass / 2, ly1 - st + GE, z1 + GE)), GLASS, .08)
        for zc_ in (lz0 + 22, (lz0 + lz1) / 2, lz1 - 22):
            add('door.hinge.knuckle', zcyl(fx - 1.3, yo1 - .2, .9, zc_ - 4, zc_ + 4), HARDWARE, .05, True)
        hz = min(105.0, (lz0 + lz1) / 2)
        hy = ly0 + st / 2
        add('door.handle.rose', cuboid((lx1 - .05, hy - 1.4, hz - 5), (lx1 + .6, hy + 1.4, hz + 5)), HARDWARE, .1)
        add('door.handle.spindle', cuboid((lx1 + .55, hy - .6, hz + 1.4), (lx1 + 1.5, hy + .6, hz + 2.6)), HARDWARE, .05)
        add('door.handle.lever', cuboid((lx1 + 1.45, hy - .9, hz + 1.2), (lx1 + 2.25, hy + 11.0, hz + 2.8)), HARDWARE, .12)
        add('door.handle.rose.inner', cuboid((lx0 - .6, hy - 1.4, hz - 5), (lx0 + .05, hy + 1.4, hz + 5)), HARDWARE, .1)
        add('door.handle.spindle.inner', cuboid((lx0 - 1.5, hy - .6, hz + 1.4), (lx0 - .55, hy + .6, hz + 2.6)), HARDWARE, .05)
        add('door.handle.lever.inner', cuboid((lx0 - 2.25, hy - .9, hz + 1.2), (lx0 - 1.45, hy + 11.0, hz + 2.8)), HARDWARE, .12)
    # Corner posts of the end walls are the front/back corner posts above.

    # ---------------- staging bench along the back wall, clear of the door
    bx0, bx1 = -hw + TIMBER_W + 2.0, hw - TIMBER_W - 90.0
    by1 = yb - TIMBER_W - 1.5
    by0 = by1 - 46.0
    leg = 3.5
    ztop = 70.0
    nlegs = max(2, math.ceil((bx1 - bx0) / 80.0) + 1)
    lxs = [bx0 + (bx1 - bx0 - leg) * i / (nlegs - 1) for i in range(nlegs)]
    for y0 in (by0, by1 - leg):
        add('bench.rail', cuboid((bx0 - .2, y0 - .2, ztop - 3.5), (bx1 + .2, y0 + leg + .2, ztop)), FRAME, .15)
        for lx in lxs:
            add('bench.leg', cuboid((lx, y0, 0), (lx + leg, y0 + leg, ztop - 3.5 + EMB)), FRAME, .15)
    for lx in lxs:
        add('bench.bearer', cuboid((lx + .2, by0 + leg - EMB, ztop - 3.0), (lx + leg - .2, by1 - leg + EMB, ztop - .5)), FRAME, .1)
    gap = 1.2
    n = 4
    sw_ = (by1 - by0 - (n - 1) * gap) / n
    for k in range(n):
        y0 = by0 + k * (sw_ + gap)
        add('bench.slat', cuboid((bx0 - 1.5, y0, ztop - SEAT), (bx1 + 1.5, y0 + sw_, ztop + 2.2)), TIMBER, .25)
    return parts, dict(cols=cols, eave=ze, transom=zm, door_clear_height=zhb - zthr, door_clear_width=yo1 - yo0,
                       door_y=(yo0, yo1), slope_deg=math.degrees(math.atan(slope)), gutter_top=zt,
                       roof_glass_front_underside=gb(yf - 3.0))


def fit_of(dims):
    """Scale and shift (metres) that the runtime applies to this item when a parameter is edited."""
    ref = json.loads(CONTRACT.read_bytes())['calibration']
    return list(ref['fit_scale']), [r * v / 100 for r, v in zip(ref['fit_offset_relative'], dims)]


def tune_materials(b):
    """Clear glass that reads the same in Cycles and in the browser viewer; warm, non-metal frame."""
    import bpy

    def lin(c):
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4

    def principled(mat):
        return next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')

    def put(p, name, value):
        if name in p.inputs:
            p.inputs[name].default_value = value

    for key, (hexcode, rough) in FINISH.items():
        mat = b.material(key)
        p = principled(mat)
        rgb = tuple(lin(int(hexcode[i:i + 2], 16) / 255) for i in (0, 2, 4))
        put(p, 'Base Color', (*rgb, 1)); put(p, 'Metallic', 0.0); put(p, 'Roughness', rough)
        put(p, 'Coat Weight', .15); put(p, 'Coat Roughness', .25)
        mat.diffuse_color = (*rgb, 1)
    timber = b.material(TIMBER)
    put(principled(timber), 'Roughness', .58)
    ash_grain(timber)
    # Glass: no transmission lobe (the web viewer drops other transmissive panes from its
    # transmission pass), a faint grey-green body and a full-strength specular layer, blended.
    glass = b.material(GLASS)
    p = principled(glass)
    for key, tint, alpha, rough in ((GLASS, (.19, .26, .25), .22, .04), (GLASS_EDGE, (.12, .30, .22), .62, .10)):
        mat = b.material(key)
        p = principled(mat)
        put(p, 'Base Color', (*tint, 1)); put(p, 'Metallic', 0.0); put(p, 'Roughness', rough)
        put(p, 'Transmission Weight', 0.0); put(p, 'IOR', 1.52); put(p, 'Specular IOR Level', 1.0)
        put(p, 'Alpha', alpha)
        mat.diffuse_color = (*tint, alpha)
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'BLENDED'
        mat.use_backface_culling = False


def ash_grain(mat):
    """Replace the coarse generated wood image with a tileable flat-sawn ash grain and its relief.

    Columns run along the grain (the export step lays U along each board's length): growth rings
    with a dark latewood line, slow ring wander, and short open-pore streaks. Integer frequencies
    keep the tile periodic for the export's seamless bake.
    """
    import bpy
    import numpy as np
    tree = mat.node_tree
    node = next((n for n in tree.nodes if n.type == 'TEX_IMAGE'), None)
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if node is None:
        return
    # One 256 px period tiled 2 x 2: the export's seamless pass cross-fades each tile with a copy
    # rolled by half a tile, which must therefore be identical (no doubled grain lines).
    half = 256
    v, u = np.mgrid[:half, :half].astype(np.float32) / half
    tau = 2 * math.pi
    rng = np.random.default_rng(385)
    # About 1.5-2.5 cm between growth rings once baked (one period = 12.5 cm), uneven widths.
    ring = 7 * v + .22 * np.sin(tau * v + .7) + .12 * np.sin(tau * 3 * v + 2.1) \
        + .07 * np.sin(tau * (u + .15 * np.sin(tau * v))) + .025 * np.sin(tau * (2 * u + v))
    frac = ring - np.floor(ring)
    late = np.exp(-((frac - .80) / .05) ** 2) + .30 * np.exp(-((frac - .62) / .18) ** 2)
    early = np.exp(-frac / .18)
    pores = np.repeat(rng.standard_normal((half, half // 16)).astype(np.float32), 16, axis=1)
    pores = (pores + np.roll(pores, 1, axis=0)) * .5
    pores = np.clip(pores - .9, 0, None) * (.4 + early)
    streak = .035 * np.sin(tau * (3 * v + .2)) + .02 * np.sin(tau * (5 * v + .1 * np.sin(tau * u)))
    shade = 1.04 - .20 * late - .04 * early - .09 * pores + streak
    base = np.array([int('d6bd93'[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    warm = (1 - shade)[:, :, None] * np.array([-.10, 0, .25], np.float32)
    s = 2 * half
    tex = np.ones((s, s, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(base[None, None, :] * shade[:, :, None] - warm, 0, 1), (2, 2, 1))
    img = bpy.data.images.new('Texture_' + mat.name + '_ash_grain', width=s, height=s, alpha=False)
    img.pixels.foreach_set(tex.ravel()); img.pack()
    node.image = img
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .25
    if 'Distance' in bump.inputs:
        bump.inputs['Distance'].default_value = .0004
    tree.links.new(node.outputs['Color'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])


def build(n, b):
    w, d, h = b.dims
    p = b.params
    parts, _ = layout(w, d, h, p['panel_thickness_cm'], p['post_spacing_cm'])
    scale, shift = fit_of(b.dims)
    m = lambda q: tuple((c / 100 - shift[k]) / scale[k] for k, c in enumerate(q))
    tune_materials(b)
    for name, verts, faces, mat, bevel, smooth in parts:
        ob = b.create(name, [m(v) for v in verts], faces, mat, smooth, recalc=True)
        if mat == GLASS:
            # Sawn edges of each pane get the green edge finish; they show at the roof laps and the eave.
            mesh = ob.data
            mesh.materials.append(b.material(GLASS_EDGE))
            face = max(mesh.polygons, key=lambda f: f.area).normal.copy()
            for poly in mesh.polygons:
                poly.material_index = 1 if abs(poly.normal.dot(face)) < .5 else 0
        if bevel:
            mod = ob.modifiers.new('eased_edge', 'BEVEL')
            mod.width = bevel / 100 / max(scale)
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(30)
            mod.harden_normals = True
