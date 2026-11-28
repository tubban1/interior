"""水槽柜下拉出式双桶分类垃圾架：整体注塑内桶、托盘、底装滑轨与前拉手。

Two drafted, one-piece moulded tubs stand in a shallow pull-out tray. The tray rides on two
runners that are nested in floor-fixed channel rails; the channels are tied into one base frame
and carry screw tabs. All lengths below are centimetres in the finished (fitted) frame: they are
mapped back through the stored contract calibration, so the default fit and the calibrated fit
that is used for edited parameters both land exactly on the contract box.
"""
import json
import math
from pathlib import Path
from .geometry import FORM_PBR

SEG = 8        # facets per plan corner of a moulded shell
HOLD = .22     # support-loop distance that keeps flat faces flat under smooth shading

FINISHES = {
    'rim_warm_white_polymer': ('e6e0d1', .55),
    'rim_sage_polymer': ('728a6b', .55),
    'tray_warm_white_coating': ('ded8ca', .58),
    'base_rail_satin_zinc': ('8f8e88', .40),
    'runner_satin_nickel': ('b4b2ab', .33),
    'pull_bar_satin_nickel': ('b9b7b0', .30),
    'fixing_screw_zinc': ('74736d', .42),
}


def build(n, b):
    W, D, H = dims = b.dims
    ref = json.loads((Path(__file__).resolve().parent / 'contracts' / f'INT-B-{n}.json').read_bytes())['calibration']
    fs, fo = ref['fit_scale'], ref['fit_offset_relative']
    body = str(b.params.get('primary_material_ref') or b.layout.get('material', {}).get('proposed_default', 'warm_gray_molded_polymer'))
    for key, (colour, rough) in FINISHES.items():
        FORM_PBR[key] = {'sRGB': colour, 'roughness': rough}
    FORM_PBR.setdefault(body, {'sRGB': '', 'roughness': .56})

    def N(p):
        return tuple((p[i] / dims[i] - fo[i]) / fs[i] for i in range(3))

    def M(x, y, z):
        return b.pos(N((x, y, z)))

    def box(name, x0, x1, y0, y1, z0, z1, mat, bevel):
        size = (abs(x1 - x0) / W / fs[0], abs(y1 - y0) / D / fs[1], abs(z1 - z0) / H / fs[2])
        return b.box(name, N(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), size, mat, bevel)

    def disc(name, x, y, z, dx, dy, dz, mat, axis, seg):
        return b.cyl(name, N((x, y, z)), (dx / W / fs[0], dy / D / fs[1], dz / H / fs[2]), mat, axis, seg)

    def loop(cx, cy, hx, hy, r, z):
        """Rounded rectangle, counter-clockwise from above, with a support vertex beside every arc end."""
        r = max(.05, min(r, hx - 1.5 * HOLD, hy - 1.5 * HOLD))
        out = []
        for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            ox, oy = cx + sx * (hx - r), cy + sy * (hy - r)
            a0 = q * math.pi / 2
            a1 = a0 + math.pi / 2
            out.append((ox + r * math.cos(a0) + HOLD * math.sin(a0), oy + r * math.sin(a0) - HOLD * math.cos(a0), z))
            for k in range(SEG + 1):
                a = a0 + math.pi / 2 * k / SEG
                out.append((ox + r * math.cos(a), oy + r * math.sin(a), z))
            out.append((ox + r * math.cos(a1) - HOLD * math.sin(a1), oy + r * math.sin(a1) + HOLD * math.cos(a1), z))
        return out

    def shell(name, cx, cy, section, profile, mat, accent=None):
        """One closed solid: rings run from the outer base centre, up the outside, over the rim and down to the inner floor."""
        verts = [M(cx, cy, profile[0][1])]
        for off, z, _ in profile:
            hx, hy, rc = section(z)
            verts.extend(M(*p) for p in loop(cx, cy, hx + off, hy + off, rc + off, z))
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
        if accent:
            ob.data.materials.append(b.material(accent))
            for poly, slot in zip(ob.data.polygons, slots):
                poly.material_index = slot
        return ob

    def arc(count):
        return [math.pi / 2 * i / count for i in range(count + 1)]

    # ---- layout -------------------------------------------------------------------------
    rail_w, rail_h, rail_t = 3.0, 2.4, .25      # floor-fixed channel rail
    tab = 1.7                                   # floor strip left clear beside the tray for the screw tabs
    inset, lead, tail = .5, 1.2, .8             # the rails sit under the tray, clear of its rounded corners
    run_top = 3.6                               # top of the moving runner = underside of the tray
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

    # ---- fixed base frame: channel rails, cross ties, screw tabs ----------------------------
    c = .06
    hw = rail_w / 2
    for s, side in ((-1, 'left'), (1, 'right')):
        x = s * rail_x
        channel = [(x - hw + c, 0), (x + hw - c, 0), (x + hw, c), (x + hw, rail_h - c), (x + hw - c, rail_h),
                   (x + hw - rail_t + c, rail_h), (x + hw - rail_t, rail_h - c), (x + hw - rail_t, rail_t),
                   (x - hw + rail_t, rail_t), (x - hw + rail_t, rail_h - c), (x - hw + rail_t - c, rail_h),
                   (x - hw + c, rail_h), (x - hw, rail_h - c), (x - hw, c)]
        count = len(channel)
        verts = [M(px, py, pz) for py in (rail_y0, rail_y1) for px, pz in channel]
        faces = [tuple(range(count)), tuple(range(2 * count - 1, count - 1, -1))]
        faces.extend((j, j + count, (j + 1) % count + count, (j + 1) % count) for j in range(count))
        b.create(f'fixed_channel_rail_{side}', verts, faces, 'base_rail_satin_zinc', False, recalc=True)
        box(f'sliding_runner_{side}', x - 1.0, x + 1.0, rail_y0 + .1, rail_y1 - .1, rail_t, run_top, 'runner_satin_nickel', .05)
        for frac, place in ((.2, 'front'), (.8, 'rear')):
            y = rail_y0 + frac * (rail_y1 - rail_y0)
            box(f'floor_fixing_tab_{side}_{place}', s * (tray_x - inset), s * W / 2, y - 1.6, y + 1.6, 0, .3, 'base_rail_satin_zinc', .17)
            disc(f'floor_fixing_screw_{side}_{place}', s * (tray_x + (tab - inset) / 2), y, .43, .95, .95, .26, 'fixing_screw_zinc', 'Z', 16)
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

    # ---- two one-piece drafted tubs with a rolled rim ------------------------------------------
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

    tub = [(-(base_r + HOLD), tub_z, 0)]
    tub += [(-base_r * (1 - math.sin(a)), tub_z + base_r * (1 - math.cos(a)), 0) for a in arc(4)]
    tub += [(0, tub_z + base_r + HOLD, 0), (0, rim_z - HOLD, 0), (0, rim_z, 0)]
    tub += [(flange - .16, rim_z + flange - .16, 0), (flange - .05, rim_z + flange - .09, 0), (flange, foot, 0)]
    tub += [(flange, foot + HOLD, 1), (flange, H - rt - HOLD, 1)]
    tub += [(flange - rt * (1 - math.cos(a)), H - rt * (1 - math.sin(a)), 1) for a in arc(3)]
    tub += [(flange - rt - .13, H, 1), (-wall + ri + .13, H, 1)]
    tub += [(-wall + ri - ri * math.sin(a), H - ri + ri * math.cos(a), 1) for a in arc(3)]
    tub += [(-wall, H - ri - HOLD, 0), (-wall, rim_z, 0), (-wall, tub_floor + in_base + HOLD, 0)]
    tub += [(-wall - in_base * (1 - math.cos(a)), tub_floor + in_base * (1 - math.sin(a)), 0) for a in arc(4)]
    tub += [(-wall - in_base - HOLD, tub_floor, 0)]
    shell('sorting_tub_front', 0, y_front - over + rim_d / 2, section, tub, body, 'rim_warm_white_polymer')
    shell('sorting_tub_rear', 0, D / 2 - rim_d / 2, section, tub, body, 'rim_sage_polymer')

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
