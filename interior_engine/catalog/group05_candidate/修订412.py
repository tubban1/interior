"""水槽柜下拉出式双桶分类垃圾架：整体注塑内桶、托盘、底装滑轨与前拉手。

Two drafted, one-piece moulded tubs stand in a shallow pull-out tray. Each tub carries moulded
hand-hold pockets under its rolled rim (two in the front wall, one in each end wall) and a slightly
lighter inner skin of the same polymer. The tray is screwed to two T-section runners: their mounting
plates sit flat against the tray underside and turn up into front brackets screwed to the tray face;
the runner webs ride in floor-fixed channel rails whose welded angle feet are screwed to the floor.
All polymer parts share a generated, tileable moulded stipple (tangent-space normal map) produced
procedurally here. The factory export rebakes normal maps but keeps roughness scalar, so no
roughness texture is authored.

All lengths below are centimetres in the finished (fitted) frame: they are mapped back through the
stored contract calibration, so the default fit and the calibrated fit that is used for edited
parameters both land exactly on the contract box. Every new part stays inside the old extremes.
"""
import json
import math
from pathlib import Path
from .geometry import FORM_PBR, PALETTE

SEG = 8        # facets per plan corner of a moulded shell
HOLD = .22     # support-loop distance that keeps flat faces flat under smooth shading
WALLS = ('+x', '+y', '-x', '-y')   # straight wall that precedes plan corner q of a loop

FINISHES = {
    'rim_warm_white_polymer': ('e6e0d1', .55),
    'rim_sage_polymer': ('728a6b', .55),
    'tray_warm_white_coating': ('ded8ca', .58),
    'base_rail_satin_zinc': ('8f8e88', .40),
    'runner_satin_nickel': ('b4b2ab', .33),
    'pull_bar_satin_nickel': ('b9b7b0', .30),
    'fixing_screw_zinc': ('74736d', .42),
}


def smooth(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)


def inner_skin(hexcode):
    """Slightly lighter, slightly less saturated skin of the same polymer for the moulded inside."""
    lin = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in lin]
    lin = [min(1., c * 1.35) for c in lin]
    mean = sum(lin) / 3
    lin = [c + .4 * (mean - c) for c in lin]
    srgb = [c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055 for c in lin]
    return ''.join('%02x' % round(255 * min(1., max(0., c))) for c in srgb)


def moulded_finish(materials):
    """Fine moulded stipple as a tangent-space normal map, generated here (no image is downloaded)."""
    import bpy
    import numpy as np
    rng = np.random.default_rng(412)

    def field(s, sigma):
        fy = np.fft.fftfreq(s)[:, None]
        fx = np.fft.fftfreq(s)[None, :]
        a = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((s, s))) * np.exp(-2 * (math.pi * sigma) ** 2 * (fx * fx + fy * fy))))
        return (a - a.mean()) / a.std()

    def image(name, rgb):
        img = bpy.data.images.get(name)
        if img:
            return img
        s = rgb.shape[0]
        img = bpy.data.images.new(name, width=s, height=s, alpha=False)
        img.colorspace_settings.name = 'Non-Color'
        px = np.ones((s, s, 4), np.float32)
        px[:, :, :3] = np.clip(rgb, 0, 1)
        img.pixels.foreach_set(px.ravel())
        img.pack()
        return img

    # One texture tile covers 25 cm (Builder UVs and the export bake tile alike): about 0.5 mm per texel.
    s = 512
    h = field(s, .9) + .45 * field(s, 3.2)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    k = .03 / math.sqrt(float((gx * gx + gy * gy).mean()))
    n = np.stack((-k * gx, -k * gy, np.ones_like(gx)), -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    stipple = image('Texture_moulded_polymer_stipple', n * .5 + .5)
    for mat in materials:
        tree = mat.node_tree
        if tree.nodes.get('moulded_stipple'):
            continue
        p = next(node for node in tree.nodes if node.type == 'BSDF_PRINCIPLED')
        tn = tree.nodes.new('ShaderNodeTexImage')
        tn.name = 'moulded_stipple'
        tn.image = stipple
        nm = tree.nodes.new('ShaderNodeNormalMap')
        nm.uv_map = 'UVMap'
        nm.inputs['Strength'].default_value = 1.
        tree.links.new(tn.outputs['Color'], nm.inputs['Color'])
        tree.links.new(nm.outputs['Normal'], p.inputs['Normal'])


def build(n, b):
    W, D, H = dims = b.dims
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    fs, fo = ref['fit_scale'], ref['fit_offset_relative']
    body = str(b.params.get('primary_material_ref') or b.layout.get('material', {}).get('proposed_default', 'warm_gray_molded_polymer'))
    for key, (colour, rough) in FINISHES.items():
        FORM_PBR[key] = {'sRGB': colour, 'roughness': rough}
    FORM_PBR.setdefault(body, {'sRGB': '', 'roughness': .56})
    swatch = (FORM_PBR[body].get('sRGB') or '').lstrip('#') or PALETTE.get(body.lower()) or 'a9a59d'
    skin = body + '_inner_skin'
    FORM_PBR[skin] = {'sRGB': inner_skin(swatch), 'roughness': .52}

    def N(p):
        return tuple((p[i] / dims[i] - fo[i]) / fs[i] for i in range(3))

    def M(x, y, z):
        return b.pos(N((x, y, z)))

    def box(name, x0, x1, y0, y1, z0, z1, mat, bevel):
        size = (abs(x1 - x0) / W / fs[0], abs(y1 - y0) / D / fs[1], abs(z1 - z0) / H / fs[2])
        return b.box(name, N(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), size, mat, bevel)

    def disc(name, x, y, z, dx, dy, dz, mat, axis, seg):
        return b.cyl(name, N((x, y, z)), (dx / W / fs[0], dy / D / fs[1], dz / H / fs[2]), mat, axis, seg)

    def pan_head(name, x, y, z, dia, h, axis):
        """Domed pan-head screw; for 'Z' it rises from z, for 'Y' it faces -Y from the plane y."""
        prof = [(0, 0), (1, 0), (1, .3), (.92, .6), (.72, .85), (.4, .98), (0, 1)]
        if axis == 'Z':
            return b.surface(name, N((x, y, z + h / 2)), (dia / W / fs[0], dia / D / fs[1], h / H / fs[2]),
                             prof, 'fixing_screw_zinc', 24, 'Z', True)
        return b.surface(name, N((x, y - h / 2, z)), (dia / W / fs[0], h / D / fs[1], dia / H / fs[2]),
                         [(r, 1 - t) for r, t in prof], 'fixing_screw_zinc', 24, 'Y', True)

    def extrude(name, section, y0, y1, mat):
        """Closed prism from an (x, z) outline swept along Y."""
        count = len(section)
        verts = [M(px, py, pz) for py in (y0, y1) for px, pz in section]
        faces = [tuple(range(count)), tuple(range(2 * count - 1, count - 1, -1))]
        faces.extend((j, j + count, (j + 1) % count + count, (j + 1) % count) for j in range(count))
        return b.create(name, verts, faces, mat, False, recalc=True)

    def loop(cx, cy, hx, hy, r, z, cuts=None, push=None):
        """Rounded rectangle, counter-clockwise from above, with a support vertex beside every arc end.

        cuts[side] lists (fraction, design offset) points along that straight wall; push(side, offset)
        moves such a point inward, which is how the hand-hold pockets are moulded into the wall."""
        r = max(.05, min(r, hx - 1.5 * HOLD, hy - 1.5 * HOLD))
        out = []
        for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            side = WALLS[q]
            for f, sd in (cuts or {}).get(side, ()):
                d = push(side, sd) if push else 0.
                if side == '+x':
                    out.append((cx + hx - d, cy + f * (hy - r - HOLD), z))
                elif side == '+y':
                    out.append((cx + f * (hx - r - HOLD), cy + hy - d, z))
                elif side == '-x':
                    out.append((cx - hx + d, cy + f * (hy - r - HOLD), z))
                else:
                    out.append((cx + f * (hx - r - HOLD), cy - hy + d, z))
            ox, oy = cx + sx * (hx - r), cy + sy * (hy - r)
            a0 = q * math.pi / 2
            a1 = a0 + math.pi / 2
            out.append((ox + r * math.cos(a0) + HOLD * math.sin(a0), oy + r * math.sin(a0) - HOLD * math.cos(a0), z))
            for k in range(SEG + 1):
                a = a0 + math.pi / 2 * k / SEG
                out.append((ox + r * math.cos(a), oy + r * math.sin(a), z))
            out.append((ox + r * math.cos(a1) - HOLD * math.sin(a1), oy + r * math.sin(a1) + HOLD * math.cos(a1), z))
        return out

    def shell(name, cx, cy, section, profile, mat, accents=(), cuts=None, pocket=None):
        """One closed solid: rings run from the outer base centre, up the outside, over the rim and down to the inner floor.

        Profile rows are (offset, z, material slot[, pocket weight])."""
        verts = [M(cx, cy, profile[0][1])]
        for row in profile:
            off, z = row[0], row[1]
            w = row[3] if len(row) > 3 else 0.
            hx, hy, rc = section(z)
            push = (lambda side, sd, w=w: w * pocket(side, sd)) if pocket and w else None
            verts.extend(M(*p) for p in loop(cx, cy, hx + off, hy + off, rc + off, z, cuts, push))
        m = (len(verts) - 1) // len(profile)
        verts.append(M(cx, cy, profile[-1][1]))
        last = len(verts) - 1
        faces = []
        slots = []
        for k in range(m):
            faces.append((0, 1 + (k + 1) % m, 1 + k))
            slots.append(profile[0][2])
        for i in range(len(profile) - 1):
            a = 1 + i * m
            c = a + m
            for k in range(m):
                j = (k + 1) % m
                faces.append((a + k, a + j, c + j, c + k))
                slots.append(profile[i + 1][2])
        a = 1 + (len(profile) - 1) * m
        for k in range(m):
            faces.append((last, a + k, a + (k + 1) % m))
            slots.append(profile[-1][2])
        ob = b.create(name, verts, faces, mat, True, recalc=True)
        if accents:
            for accent in accents:
                ob.data.materials.append(b.material(accent))
            for poly, slot in zip(ob.data.polygons, slots):
                poly.material_index = slot
        return ob

    def arc(count):
        return [math.pi / 2 * i / count for i in range(count + 1)]

    # ---- layout -------------------------------------------------------------------------
    rail_w, rail_t = 3.0, .25                   # floor-fixed channel rail
    tab = 1.7                                   # floor strip left clear beside the tray for the screw feet
    inset, lead, tail = .5, 1.2, .8             # the rails sit under the tray, clear of its rounded corners
    run_top = 3.6                               # underside of the tray = top of the runner mounting plate
    plate_t, plate_sink = .3, .05               # runner mounting plate, its top let .05 into the tray floor
    plate_z = run_top + plate_sink - plate_t    # underside of the mounting plate
    rail_h = plate_z - .12                      # channel lips run just clear of the moving plate
    tray_h, tray_t, tray_r = 3.4, .35, .5
    front = 3.8                                 # handle projection in front of the tray
    over = 1.45                                 # rim overhang beyond the tray, front and rear
    gap = .6                                    # between the two rims
    flange, wall, floor = .9, .30, .35
    draft_x, draft_y = 1.5, 1.3                 # the rim spans the full width; the foot clears the tray wall
    base_r, corner = 1.0, 3.0

    y_front = -D / 2 + front
    y_rear = D / 2 - over
    tray_x = W / 2 - tab
    rail_x = tray_x - inset - rail_w / 2
    rail_y0 = y_front + lead
    rail_y1 = y_rear - tail
    tray_z = run_top + tray_h
    tub_z = run_top + tray_t
    rim_z = H - 3.0

    # ---- fixed base frame: channel rails with welded angle feet, cross ties ---------------------
    c = .06
    hw = rail_w / 2
    out_x = rail_x + hw                          # outer face of a channel
    foot_t, leg_h, leg_t = .25, 1.8, .25
    for s, side in ((-1, 'left'), (1, 'right')):
        channel = [(rail_x - hw + c, 0), (rail_x + hw - c, 0), (rail_x + hw, c), (rail_x + hw, rail_h - c), (rail_x + hw - c, rail_h),
                   (rail_x + hw - rail_t + c, rail_h), (rail_x + hw - rail_t, rail_h - c), (rail_x + hw - rail_t, rail_t),
                   (rail_x - hw + rail_t, rail_t), (rail_x - hw + rail_t, rail_h - c), (rail_x - hw + rail_t - c, rail_h),
                   (rail_x - hw + c, rail_h), (rail_x - hw, rail_h - c), (rail_x - hw, c)]
        extrude(f'fixed_channel_rail_{side}', [(s * u, z) for u, z in channel], rail_y0, rail_y1, 'base_rail_satin_zinc')
        # Moving runner: a web riding in the channel, screwed to a full-length plate under the tray.
        web = [(rail_x - 1.0, rail_t + .1), (rail_x + 1.0, rail_t + .1), (rail_x + 1.0, plate_z + .1), (rail_x - 1.0, plate_z + .1)]
        extrude(f'sliding_runner_web_{side}', [(s * u, z) for u, z in web], rail_y0 + .1, rail_y1 - .1, 'runner_satin_nickel')
        p0, p1 = rail_x - 1.8, rail_x + 1.2       # plate stays on the flat of the tray underside
        box(f'runner_mounting_plate_{side}', s * p0, s * p1, y_front - .15, rail_y1 - .1, plate_z, run_top + plate_sink,
            'runner_satin_nickel', .08)
        # Front bracket: the plate turns up and is screwed to the tray face.
        b0, b1 = rail_x - 1.4, rail_x + .6
        box(f'runner_front_bracket_{side}', s * b0, s * b1, y_front - .25, y_front + .03, plate_z + .05, run_top + 2.0,
            'runner_satin_nickel', .1)
        pan_head(f'runner_bracket_screw_{side}', s * (b0 + b1) / 2, y_front - .25, run_top + 1.15, .78, .3, 'Y')
        for frac, place in ((.2, 'front'), (.8, 'rear')):
            y = rail_y0 + frac * (rail_y1 - rail_y0)
            # Angle foot welded to the channel side: an upright leg against the channel and a floor flange.
            foot = [(out_x, 0), (W / 2 - .05, 0), (W / 2, .05), (W / 2, foot_t - .05), (W / 2 - .05, foot_t),
                    (out_x + leg_t, foot_t), (out_x + leg_t, leg_h - .05), (out_x + leg_t - .05, leg_h), (out_x, leg_h)]
            extrude(f'floor_fixing_foot_{side}_{place}', [(s * u, z) for u, z in foot], y - 1.6, y + 1.6, 'base_rail_satin_zinc')
            sx = s * (out_x + leg_t + W / 2) / 2
            disc(f'floor_fixing_washer_{side}_{place}', sx, y, foot_t + .04, 1.3, 1.3, .08, 'fixing_screw_zinc', 'Z', 24)
            pan_head(f'floor_fixing_screw_{side}_{place}', sx, y, foot_t + .08, .95, .34, 'Z')
    inner = rail_x - hw
    box('base_frame_cross_tie_front', -inner, inner, rail_y0 + 1.0, rail_y0 + 4.0, 0, .3, 'base_rail_satin_zinc', .17)
    box('base_frame_cross_tie_rear', -inner, inner, rail_y1 - 4.0, rail_y1 - 1.0, 0, .3, 'base_rail_satin_zinc', .17)

    # ---- pull-out tray: one pressed pan with rolled lip ---------------------------------------
    lip = .12
    in_r = tray_r - tray_t
    tray_floor = run_top + tray_t
    pan = [(-(tray_r + HOLD), run_top, 0)]
    pan += [(-tray_r * (1 - math.sin(a)), run_top + tray_r * (1 - math.cos(a)), 0) for a in arc(3)]
    pan += [(0, run_top + tray_r + HOLD, 0), (0, tray_z - lip - HOLD, 0)]
    pan += [(-lip * (1 - math.cos(a)), tray_z - lip * (1 - math.sin(a)), 0) for a in arc(2)]
    pan += [(-tray_t + lip - lip * math.sin(a), tray_z - lip + lip * math.cos(a), 0) for a in arc(2)]
    pan += [(-tray_t, tray_z - lip - HOLD, 0), (-tray_t, tray_floor + in_r + HOLD, 0)]
    pan += [(-tray_t - in_r * (1 - math.cos(a)), tray_floor + in_r * (1 - math.sin(a)), 0) for a in arc(2)]
    pan += [(-tray_t - in_r - HOLD, tray_floor, 0)]
    half_len = (y_rear - y_front) / 2
    shell('pullout_tray', 0, (y_front + y_rear) / 2, lambda z: (tray_x, half_len, 1.6), pan, 'tray_warm_white_coating')

    # ---- two one-piece drafted tubs with a rolled rim and moulded hand-hold pockets ----------------
    rim_d = (D - front + over - gap) / 2
    top_x = W / 2 - flange
    top_y = rim_d / 2 - flange
    rt, ri = .30, .20
    in_base = base_r - wall
    tub_floor = tub_z + floor
    foot = rim_z + flange + .05

    def section(z):
        u = min(1., max(0., (z - tub_z) / (rim_z - tub_z)))
        return top_x - draft_x * (1 - u), top_y - draft_y * (1 - u), corner

    # Pockets: (wall, centre along the wall, half length at full depth, side ramp). The pocket is a
    # vertical finger recess under the rim lip whose floor slopes back out to the wall below it.
    depth, half, ramp = 1.5, 3.6, 1.0
    z_full, z_lo = rim_z - 3.0, rim_z - 6.5
    pockets = [('-y', -9.5), ('-y', 9.5), ('+x', 0.), ('-x', 0.)]

    def pocket(side, sd):
        return depth * max((smooth((half + ramp - abs(sd - s0)) / ramp) for wall_side, s0 in pockets if wall_side == side), default=0.)

    straight = {'x': top_y - corner - HOLD, 'y': top_x - corner - HOLD}   # straight half-lengths at the rim
    cuts = {}
    for wall_side, s0 in pockets:
        for k in (half + ramp + HOLD, half + ramp, half + ramp * 2 / 3, half + ramp / 3, half, half / 2):
            for sd in (s0 - k, s0 + k):
                cuts.setdefault(wall_side, set()).add(round(sd, 6))
        cuts[wall_side].add(round(s0, 6))
    order = {'+x': 1, '+y': -1, '-x': -1, '-y': 1}   # traversal direction of each wall in a CCW loop
    cuts = {side: [(sd / straight[side[1]], sd) for sd in sorted(v, key=lambda t: order[side] * t)] for side, v in cuts.items()}

    def wz(z):
        return smooth((z - z_lo) / (z_full - z_lo))

    grip_rows = [z_lo - .2, z_lo, z_lo + .875, z_lo + 1.75, z_lo + 2.625, z_full, z_full + HOLD, rim_z - 1.5]
    tub = [(-(base_r + HOLD), tub_z, 0)]
    tub += [(-base_r * (1 - math.sin(a)), tub_z + base_r * (1 - math.cos(a)), 0) for a in arc(4)]
    tub += [(0, tub_z + base_r + HOLD, 0)]
    tub += [(0, z, 0, wz(z)) for z in grip_rows]
    tub += [(0, rim_z - HOLD, 0, 1.), (0, rim_z, 0, 1.)]
    tub += [(flange - .16, rim_z + flange - .16, 0), (flange - .05, rim_z + flange - .09, 0), (flange, foot, 0)]
    tub += [(flange, foot + HOLD, 1), (flange, H - rt - HOLD, 1)]
    tub += [(flange - rt * (1 - math.cos(a)), H - rt * (1 - math.sin(a)), 1) for a in arc(3)]
    tub += [(flange - rt - .13, H, 1), (-wall + ri + .13, H, 1)]
    tub += [(-wall + ri - ri * math.sin(a), H - ri + ri * math.cos(a), 1) for a in arc(3)]
    # Inner skin: the pocket shows inside as a matching bulge that blends out just under the rim top.
    tub += [(-wall, H - ri - HOLD, 2), (-wall, rim_z + 1.5, 2, 0.), (-wall, rim_z + .75, 2, .5), (-wall, rim_z, 2, 1.), (-wall, rim_z - HOLD, 2, 1.)]
    tub += [(-wall, z, 2, wz(z)) for z in reversed(grip_rows)]
    tub += [(-wall, tub_floor + in_base + HOLD, 2)]
    tub += [(-wall - in_base * (1 - math.cos(a)), tub_floor + in_base * (1 - math.sin(a)), 2) for a in arc(4)]
    tub += [(-wall - in_base - HOLD, tub_floor, 2)]
    shell('sorting_tub_front', 0, y_front - over + rim_d / 2, section, tub, body, ('rim_warm_white_polymer', skin), cuts, pocket)
    shell('sorting_tub_rear', 0, D / 2 - rim_d / 2, section, tub, body, ('rim_sage_polymer', skin), cuts, pocket)

    # ---- front pull: one bent bar on two collars ---------------------------------------------
    bar_r, bend, sides = .6, 1.5, 16
    grip_x = .26 * W
    grip_z = run_top + tray_h / 2 + .05
    y_bar = -D / 2 + bar_r
    path = [(-grip_x, y_front + .15), (-grip_x, y_bar + bend + .3)]
    path += [(-grip_x + bend + bend * math.cos(math.pi + a), y_bar + bend + bend * math.sin(math.pi + a)) for a in arc(6)]
    path += [(-grip_x + bend + .3, y_bar), (0, y_bar), (grip_x - bend - .3, y_bar)]
    path += [(grip_x - bend + bend * math.cos(1.5 * math.pi + a), y_bar + bend + bend * math.sin(1.5 * math.pi + a)) for a in arc(6)]
    path += [(grip_x, y_bar + bend + .3), (grip_x, y_front + .15)]
    verts = []
    faces = []
    for i, p in enumerate(path):
        before = path[max(i - 1, 0)]
        after = path[min(i + 1, len(path) - 1)]
        tx, ty = after[0] - before[0], after[1] - before[1]
        length = math.hypot(tx, ty)
        nx, ny = ty / length, -tx / length
        for j in range(sides):
            a = 2 * math.pi * j / sides
            verts.append(M(p[0] + bar_r * math.cos(a) * nx, p[1] + bar_r * math.cos(a) * ny, grip_z + bar_r * math.sin(a)))
        if i:
            for j in range(sides):
                k = (j + 1) % sides
                faces.append(((i - 1) * sides + j, i * sides + j, i * sides + k, (i - 1) * sides + k))
    faces += [tuple(range(sides)), tuple(reversed(range((len(path) - 1) * sides, len(path) * sides)))]
    b.create('front_pull_bar', verts, faces, 'pull_bar_satin_nickel', True, recalc=True)
    for s, side in ((-1, 'left'), (1, 'right')):
        disc(f'front_pull_collar_{side}', s * grip_x, y_front - .14, grip_z, 1.9, .28, 1.9, 'pull_bar_satin_nickel', 'Y', 24)

    moulded_finish([b.material(k) for k in (body, skin, 'rim_warm_white_polymer', 'rim_sage_polymer')])
