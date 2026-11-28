"""落地宠物清洗台：贴地盆体、低门槛步入口、整圈卷边、墙装恒温龙头、波纹软管与挂座花洒。

全部几何以成品厘米书写，再按合同校准的贴合比例反算回建模坐标：贴合之后圆截面仍是圆，
外廓参数变化时五金保持真实尺寸。每个网格都是封闭实体，硬边处顶点分开、圆弧处共用。
"""
import math
from .geometry import make_material, PALETTE, FORM_PBR

TAU = 2 * math.pi
AUTHORED_UV = 'authored_m'   # 导出步骤只保留这一层自定 UV（单位米）；拉丝方向沿 U

RIM_R = 1.8        # 卷边圆管半径
WALL_T = 3.2       # 双层壁板厚（外白内钢），略小于卷边直径
CORNER_R = 6.0     # 壁板中线的平面圆角
BASE_Z = 7.0       # 壁板下沿，其下为内缩木踢脚
FOOT_Z = 1.8       # 调平脚高度
FLOOR_Z = 10.0     # 盆底四周标高
DRAIN_Z = 9.4      # 盆底排水口标高（四周向排水口找坡）
SILL_Z = 14.2      # 入口门槛卷边中线标高，卷边顶 16 cm


def _unit(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / l, a[1] / l, a[2] / l)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _comb(o, *terms):
    x, y, z = o
    for k, v in terms:
        x += k * v[0]
        y += k * v[1]
        z += k * v[2]
    return (x, y, z)


def _dist(a, b):
    return math.sqrt(sum((a[j] - b[j]) ** 2 for j in range(3)))


class _Shell:
    """顶点、面、逐角 UV（厘米）和逐面材质槽。"""
    def __init__(self):
        self.v = []
        self.f = []
        self.uv = []
        self.m = []

    def vert(self, p):
        self.v.append(p)
        return len(self.v) - 1

    def face(self, idx, uv=None, m=0):
        idx = tuple(idx)
        self.f.append(idx)
        self.uv.append(tuple(uv) if uv else ((0.0, 0.0),) * len(idx))
        self.m.append(m)


def _lathe(sh, origin, axis, profile, segs=28, m=0, flat=False):
    """回转体。profile 为 (半径, 轴向高度[, 平滑]) ，在 (半径, 高度) 平面内逆时针排列。
    两端落在轴上为实心体；两端都不在轴上则首尾相接成环。"""
    A = _unit(axis)
    ref = (0, 0, 1) if abs(A[2]) < .9 else (1, 0, 0)
    E1 = _unit(_cross(ref, A))
    E2 = _cross(A, E1)
    n = len(profile)
    ring_loop = profile[0][0] > 1e-9 and profile[-1][0] > 1e-9
    rmax = max(p[0] for p in profile)
    du = TAU * rmax / segs

    def pos(k, j):
        r, h = profile[k][0], profile[k][1]
        a = TAU * j / segs
        return _comb(origin, (h, A), (r * math.cos(a), E1), (r * math.sin(a), E2))

    def ring(k):
        if profile[k][0] <= 1e-9:
            return [sh.vert(pos(k, 0))]
        return [sh.vert(pos(k, j)) for j in range(segs)]

    cache = {}

    def get(k):
        if len(profile[k]) > 2 and profile[k][2]:
            if k not in cache:
                cache[k] = ring(k)
            return cache[k]
        return ring(k)

    v0 = 0.0
    for k in range(n if ring_loop else n - 1):
        k1 = (k + 1) % n
        v1 = v0 + math.hypot(profile[k1][0] - profile[k][0], profile[k1][1] - profile[k][1])
        pole0, pole1 = profile[k][0] <= 1e-9, profile[k1][0] <= 1e-9
        if pole0 and pole1:
            v0 = v1
            continue
        if flat:
            for j in range(segs):
                if pole0:
                    pts, uv = [pos(k, 0), pos(k1, j + 1), pos(k1, j)], [((j + .5) * du, v0), ((j + 1) * du, v1), (j * du, v1)]
                elif pole1:
                    pts, uv = [pos(k, j), pos(k, j + 1), pos(k1, 0)], [(j * du, v0), ((j + 1) * du, v0), ((j + .5) * du, v1)]
                else:
                    pts = [pos(k, j), pos(k, j + 1), pos(k1, j + 1), pos(k1, j)]
                    uv = [(j * du, v0), ((j + 1) * du, v0), ((j + 1) * du, v1), (j * du, v1)]
                sh.face([sh.vert(p) for p in pts], uv, m)
        else:
            a, c = get(k), get(k1)
            for j in range(segs):
                l = (j + 1) % segs
                if pole0:
                    sh.face((a[0], c[l], c[j]), (((j + .5) * du, v0), ((j + 1) * du, v1), (j * du, v1)), m)
                elif pole1:
                    sh.face((a[j], a[l], c[0]), ((j * du, v0), ((j + 1) * du, v0), ((j + .5) * du, v1)), m)
                else:
                    sh.face((a[j], a[l], c[l], c[j]), ((j * du, v0), ((j + 1) * du, v0), ((j + 1) * du, v1), (j * du, v1)), m)
        v0 = v1
    return sh


def _tangents(pts, closed):
    """折线各顶点处相邻两段方向的角平分线：每段管壁截面保持不变。"""
    n = len(pts)

    def chord(i, j):
        return _unit(_comb(pts[j], (-1, pts[i])))
    out = []
    for i in range(n):
        if closed:
            a, c = chord((i - 1) % n, i), chord(i, (i + 1) % n)
        else:
            a = chord(i - 1, i) if i else chord(0, 1)
            c = chord(i, i + 1) if i < n - 1 else chord(n - 2, n - 1)
        out.append(_unit(_comb(a, (1, c))))
    return out


def _tube(sh, pts, frames, radii, sides, closed, m=0):
    """沿路径扫掠圆截面。frames 为各点 (U, V)，且 V = T x U，面法线朝外。"""
    n = len(pts)
    ss = [0.0]
    for i in range(1, n):
        ss.append(ss[-1] + _dist(pts[i - 1], pts[i]))

    def ring_pts(i, order):
        c, (U, V), r = pts[i], frames[i], radii[i]
        return [_comb(c, (r * math.cos(TAU * j / sides), U), (r * math.sin(TAU * j / sides), V)) for j in order]
    rings = [[sh.vert(p) for p in ring_pts(i, range(sides))] for i in range(n)]
    step = TAU * max(radii) / sides
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        s0 = ss[i]
        s1 = ss[k] if k else ss[-1] + _dist(pts[-1], pts[0])
        for j in range(sides):
            l = (j + 1) % sides
            sh.face((rings[i][j], rings[i][l], rings[k][l], rings[k][j]),
                    ((s0, j * step), (s0, (j + 1) * step), (s1, (j + 1) * step), (s1, j * step)), m)
    if not closed:
        for end, order in ((0, range(sides - 1, -1, -1)), (n - 1, range(sides))):
            r = radii[end]
            sh.face([sh.vert(p) for p in ring_pts(end, order)],
                    [(r * math.cos(TAU * j / sides), r * math.sin(TAU * j / sides)) for j in order], m)
    return sh


def _fillet(poly, radii, step=math.radians(9)):
    """二维折线倒圆角，返回加密后的点列。"""
    out = [poly[0]]
    for k in range(1, len(poly) - 1):
        p0, p1, p2 = poly[k - 1], poly[k], poly[k + 1]
        R = radii[k]
        l0 = math.hypot(p0[0] - p1[0], p0[1] - p1[1])
        l1 = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        d0 = ((p0[0] - p1[0]) / l0, (p0[1] - p1[1]) / l0)
        d1 = ((p2[0] - p1[0]) / l1, (p2[1] - p1[1]) / l1)
        ang = math.acos(max(-1.0, min(1.0, d0[0] * d1[0] + d0[1] * d1[1])))
        if R <= 0 or math.pi - ang < 1e-6:
            out.append(p1)
            continue
        tl = R / math.tan(ang / 2)
        bl = math.hypot(d0[0] + d1[0], d0[1] + d1[1])
        cc = (p1[0] + (d0[0] + d1[0]) / bl * R / math.sin(ang / 2), p1[1] + (d0[1] + d1[1]) / bl * R / math.sin(ang / 2))
        t0 = (p1[0] + d0[0] * tl, p1[1] + d0[1] * tl)
        t1 = (p1[0] + d1[0] * tl, p1[1] + d1[1] * tl)
        a0 = math.atan2(t0[1] - cc[1], t0[0] - cc[0])
        a1 = math.atan2(t1[1] - cc[1], t1[0] - cc[0])
        sweep = (a1 - a0 + math.pi) % TAU - math.pi
        cnt = max(2, math.ceil(abs(sweep) / step))
        for i in range(cnt + 1):
            a = a0 + sweep * i / cnt
            out.append((cc[0] + R * math.cos(a), cc[1] + R * math.sin(a)))
    out.append(poly[-1])
    return out


class _Plan:
    """壁板中线：圆角矩形，自正前方中点起逆时针（俯视）按弧长取点。"""
    def __init__(self, a, c, R):
        q = math.pi * R / 2
        self.R = R
        self.parts = [
            ('L', (0.0, -c), (1.0, 0.0), a - R), ('A', (a - R, -c + R), -math.pi / 2, q),
            ('L', (a, -c + R), (0.0, 1.0), 2 * (c - R)), ('A', (a - R, c - R), 0.0, q),
            ('L', (a - R, c), (-1.0, 0.0), 2 * (a - R)), ('A', (-(a - R), c - R), math.pi / 2, q),
            ('L', (-a, c - R), (0.0, -1.0), 2 * (c - R)), ('A', (-(a - R), -(c - R)), math.pi, q),
            ('L', (-(a - R), -c), (1.0, 0.0), a - R)]
        self.starts = []
        s = 0.0
        for part in self.parts:
            self.starts.append(s)
            s += part[3]
        self.length = s

    def at(self, s):
        """返回 (x, y, 外法线x, 外法线y)。"""
        s = min(max(s, 0.0), self.length)
        for start, (kind, p, d, length) in zip(self.starts, self.parts):
            if s <= start + length + 1e-9:
                t = s - start
                if kind == 'L':
                    return (p[0] + d[0] * t, p[1] + d[1] * t, d[1], -d[0])
                a = d + t / self.R
                return (p[0] + self.R * math.cos(a), p[1] + self.R * math.sin(a), math.cos(a), math.sin(a))
        raise ValueError(s)

    def breaks(self, arc_steps=8, straight=None):
        out = []
        for start, (kind, p, d, length) in zip(self.starts, self.parts):
            cnt = arc_steps if kind == 'A' else (max(1, math.ceil(length / straight)) if straight else 1)
            out.extend(start + length * i / cnt for i in range(cnt))
        return out


def _interp(profile, s):
    for (s0, z0), (s1, z1) in zip(profile, profile[1:]):
        if s <= s1:
            return z0 if s1 - s0 < 1e-12 else z0 + (z1 - z0) * (s - s0) / (s1 - s0)
    return profile[-1][1]


def _merge(values, tol=.03):
    out = []
    for v in sorted(values):
        if not out or v - out[-1] > tol:
            out.append(v)
    return out


def _sheet_material(key):
    """主材的拉丝板面版本：全金属、带方向纹理和各向异性高光。另起名字，不改动共用材质。"""
    import bpy
    import hashlib
    import numpy as np
    name = key + '_grained_sheet'
    if bpy.data.materials.get(name):
        return name
    mat = make_material(name)
    proposal = FORM_PBR.get(key, {})
    swatch = proposal.get('sRGB', '').lstrip('#') or PALETTE.get(key) or PALETTE['stainless']
    tint = np.array([int(swatch[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    tint = np.clip(tint * 1.08 + .04, 0, 1)
    brushed = 'brushed' in key
    half = 512
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big'))
    fu = np.fft.rfftfreq(half)[None, :]
    fv = np.fft.fftfreq(half)[:, None]

    def streaks(along, across):
        spec = np.fft.rfft2(rng.standard_normal((half, half)))
        spec = spec * np.exp(-(fu * along * 2.2) ** 2) * np.exp(-(fv * across * 2.2) ** 2)
        field = np.fft.irfft2(spec, s=(half, half))
        return field / field.std()
    # 细密长划痕叠加较宽的柔和条带；半幅周期，导出时的无缝处理不会改动它。
    grain = (.56 * streaks(150, 0) + .40 * streaks(60, 1.3) + .22 * streaks(26, 0)
             + .30 * streaks(420, 4) + .13 * streaks(512, 11))
    grain = np.clip(grain / grain.std(), -2.6, 2.6)
    shade = 1 + (.062 if brushed else .045) * grain
    tex = np.ones((half * 2, half * 2, 4), np.float32)
    tex[:, :, :3] = np.clip(tint[None, None, :] * np.tile(shade, (2, 2))[:, :, None], 0, 1)
    img = bpy.data.images.get('Texture_' + name) or bpy.data.images.new('Texture_' + name, width=half * 2, height=half * 2, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    node = tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    shader.inputs['Metallic'].default_value = 1.0
    shader.inputs['Roughness'].default_value = proposal.get('roughness', .36 if brushed else .30)
    if 'Anisotropic' in shader.inputs:
        shader.inputs['Anisotropic'].default_value = .68 if brushed else .5
        shader.inputs['Anisotropic Rotation'].default_value = 0.0
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in tint.tolist()]
    mat.diffuse_color = (lin[0], lin[1], lin[2], 1)
    return name


def _timber_material(name):
    """浅色橡木踢脚：细密直纹沿板长（U 向）连续，年轮线约 6 mm 一道并缓慢游走，另有导管短纹和宽缓色带。
    纹理以半幅为周期，导出时的无缝处理不会改动它。另起名字，不改动共用材质。"""
    import bpy
    import hashlib
    import numpy as np
    if bpy.data.materials.get(name):
        return name
    mat = make_material(name)
    a, c = PALETTE['oak'], PALETTE['maple']
    tint = np.array([(int(a[i:i + 2], 16) + int(c[i:i + 2], 16)) / 510 for i in (0, 2, 4)], np.float32)
    half = 256
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big'))
    fu = np.fft.rfftfreq(half)[None, :]
    fv = np.fft.fftfreq(half)[:, None]

    def streaks(along, across):
        spec = np.fft.rfft2(rng.standard_normal((half, half)))
        spec = spec * np.exp(-(fu * along * 2.2) ** 2) * np.exp(-(fv * across * 2.2) ** 2)
        field = np.fft.irfft2(spec, s=(half, half))
        return field / field.std()
    y, x = np.mgrid[:half, :half]
    u = x * (TAU / half)
    v = y * (TAU / half)
    # 年轮线近乎平直：只随一张沿板长相关 10 cm 以上的噪声缓慢游走，不出现规则波浪
    ring = 22 * v + 1.9 * streaks(210, 16) + .55 * np.sin(u + 1.3 * np.sin(v)) + 1.1 * np.sin(v + .8)
    line = np.sin(ring)
    shade = (1 + .042 * line - .040 * np.clip(-line, 0, 1) ** 3 + .014 * np.sin(3 * ring + 1.3)
             + .024 * np.clip(streaks(26, .7), -2.5, 2.5) + .034 * np.clip(streaks(170, 10), -2.5, 2.5))
    tex = np.ones((half * 2, half * 2, 4), np.float32)
    tex[:, :, :3] = np.clip(tint[None, None, :] * np.tile(shade, (2, 2))[:, :, None], 0, 1)
    img = bpy.data.images.new('Texture_' + name + '_grain', width=half * 2, height=half * 2, alpha=False)
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    node = next((nd for nd in tree.nodes if nd.type == 'TEX_IMAGE'), None) or tree.nodes.new('ShaderNodeTexImage')
    stale = node.image
    node.image = img
    tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
    if stale is not None and stale != img and stale.users == 0:
        bpy.data.images.remove(stale)
    shader.inputs['Metallic'].default_value = 0.0
    shader.inputs['Roughness'].default_value = .58
    lin = [k / 12.92 if k <= .04045 else ((k + .055) / 1.055) ** 2.4 for k in tint.tolist()]
    mat.diffuse_color = (lin[0], lin[1], lin[2], 1)
    return name


def _fitting_material(name, roughness):
    """五金镀层：全金属，另起名字。"""
    mat = make_material(name)
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Metallic'].default_value = 1.0
    shader.inputs['Roughness'].default_value = roughness
    return name


def build(n, b):
    W, D, H = b.dims
    hw, hd = W / 2, D / 2
    key = b.params.get('primary_material_ref') or b.layout.get('material', {}).get('proposed_default', 'satin_stainless')
    try:
        from .runtime import definition
        ref = definition(n)['calibration']
        fit, shift = ref['fit_scale'], ref['fit_offset_relative']
    except Exception:
        fit, shift = (1.0, 1.0, 1.0), (0.0, 0.0, 0.0)
    dims = (W, D, H)

    def to_m(p):
        return tuple((p[j] / 100 - shift[j] * dims[j] / 100) / fit[j] for j in range(3))

    sheet = _sheet_material(key)
    chrome = _fitting_material('polished_chrome_fitting', .2)
    braid = _fitting_material('stainless_flex_hose', .4)
    wood = _timber_material('pale_oak_plinth')
    white, grip, dark = 'warm_white_powder_coat', 'ivory_abs', 'graphite_abs'

    def emit(name, sh, mats, authored=False):
        ob = b.create(name, [to_m(p) for p in sh.v], sh.f, mats[0], True)
        me = ob.data
        for extra in mats[1:]:
            me.materials.append(b.material(extra))
        if len(mats) > 1:
            for poly, slot in zip(me.polygons, sh.m):
                poly.material_index = slot
        if authored:
            layer = me.uv_layers.new(name=AUTHORED_UV)
            k = 0
            for corners in sh.uv:
                for u, v in corners:
                    layer.data[k].uv = (u / 100, v / 100)
                    k += 1
        return ob

    def turned(name, origin, axis, profile, mat, segs=28, flat=False):
        return emit(name, _lathe(_Shell(), origin, axis, profile, segs, 0, flat), [mat])

    def block(name, lo, hi, mat, ease):
        vs = [to_m((x, y, z)) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
        fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        ob = b.create(name, vs, fs, mat)
        mod = ob.modifiers.new('edge_softening', 'BEVEL')
        mod.width = ease / 100
        mod.segments = 2
        mod.harden_normals = True
        return ob

    # ---- 壁板中线与卷边高度曲线 -------------------------------------------------
    a, c = hw - RIM_R, hd - RIM_R
    plan = _Plan(a, c, CORNER_R)
    L = plan.length
    quarter = math.pi * CORNER_R / 2
    s2 = (a - CORNER_R) + quarter                 # 右侧壁直段起点
    s3 = s2 + 2 * (c - CORNER_R)                  # 右侧壁直段终点
    s6 = s3 + quarter + 2 * (a - CORNER_R) + quarter
    s7 = s6 + 2 * (c - CORNER_R)
    back_z = H - RIM_R                            # 后挡板卷边中线
    front_z = round(.49 * H, 3)                   # 前壁与侧壁前段卷边中线
    sill_half = .21 * W                           # 门槛平段半宽
    jamb = 5.0                                    # 入口侧边的水平收分
    outline = [(0.0, SILL_Z), (sill_half, SILL_Z), (sill_half + jamb, front_z), (s2 + 8.0, front_z),
               (s3 - 5.2, back_z), (s6 + 5.2, back_z), (s7 - 8.0, front_z),
               (L - sill_half - jamb, front_z), (L - sill_half, SILL_Z), (L, SILL_Z)]
    heights = _fillet(outline, [0, 4, 4, 9, 9, 9, 9, 4, 4, 0])
    # 直段两端紧贴圆角各加一个截面：平滑法线的过渡被限制在 0.5 cm 内，平板保持真正的平
    crisp = []
    for start, (kind, _p, _d, length) in zip(plan.starts, plan.parts):
        if kind == 'L' and length > 3.0:
            crisp += [start + .5, start + length - .5]
    stations = [s for s in _merge(plan.breaks(8, 30.0) + [p[0] for p in heights] + crisp) if .01 < s < L - .03 or s < 1e-9]
    path = []
    for s in stations:
        x, y, nx, ny = plan.at(s)
        path.append((s, x, y, nx, ny, _interp(heights, s)))

    # ---- 盆壁：外白内钢的双层板，下沿外侧带小倒角 ---------------------------------
    half_t, ease = WALL_T / 2, .3
    wall = _Shell()
    section = lambda z: [(-half_t, BASE_Z), (half_t - ease, BASE_Z), (half_t, BASE_Z + ease), (half_t, z), (-half_t, z)]
    slots = [0, 1, 1, 0, 0]                        # 底、倒角、外面、顶、内面
    count = len(path)
    for e in range(5):
        rows = []
        for s, x, y, nx, ny, z in path:
            q0, q1 = section(z)[e], section(z)[(e + 1) % 5]
            rows.append((wall.vert((x + nx * q0[0], y + ny * q0[0], q0[1])), wall.vert((x + nx * q1[0], y + ny * q1[0], q1[1])), q0, q1))
        for i in range(count):
            k = (i + 1) % count
            sa = path[i][0]
            sb = path[k][0] if k else L
            flat_uv = e in (0, 3)
            va0, va1 = (rows[i][2][0], rows[i][3][0]) if flat_uv else (rows[i][2][1], rows[i][3][1])
            vb0, vb1 = (rows[k][2][0], rows[k][3][0]) if flat_uv else (rows[k][2][1], rows[k][3][1])
            wall.face((rows[i][0], rows[k][0], rows[k][1], rows[i][1]), ((sa, va0), (sb, vb0), (sb, vb1), (sa, va1)), slots[e])
    emit('double_skin_tub_wall', wall, [sheet, white], True)

    # ---- 整圈卷边：沿壁板上沿、入口侧边和门槛连续的圆管 ---------------------------
    centre = [(x, y, z) for s, x, y, nx, ny, z in path]
    frames = []
    for t in _tangents(centre, True):
        u = _unit(_cross(t, (0, 0, 1)))
        frames.append((u, _cross(t, u)))
    emit('continuous_rolled_rim', _tube(_Shell(), centre, frames, [RIM_R] * count, 16, True), [sheet], True)

    # ---- 盆底：四周向排水口找坡，排水口处下沉一个法兰座 ----------------------------
    xd, yd = .09 * W, .06 * D
    inset = half_t - .5
    edge = []
    for s in _merge(plan.breaks(8, 12.0)):
        if s < L - .03:
            x, y, nx, ny = plan.at(s)
            edge.append((x - nx * inset, y - ny * inset))
    seat_r, seat_z, under = 5.25, DRAIN_Z - .5, BASE_Z + .3
    spokes = [math.atan2(y - yd, x - xd) for x, y in edge]
    throat = [(xd + seat_r * math.cos(t), yd + seat_r * math.sin(t)) for t in spokes]
    floor = _Shell()
    top = [floor.vert((x, y, FLOOR_Z)) for x, y in edge]
    lip = [floor.vert((x, y, DRAIN_Z)) for x, y in throat]
    lip2 = [floor.vert((x, y, DRAIN_Z)) for x, y in throat]
    pit = [floor.vert((x, y, seat_z)) for x, y in throat]
    pit2 = [floor.vert((x, y, seat_z)) for x, y in throat]
    pit_c = floor.vert((xd, yd, seat_z))
    side_t = [floor.vert((x, y, FLOOR_Z)) for x, y in edge]
    side_b = [floor.vert((x, y, under)) for x, y in edge]
    bot = [floor.vert((x, y, under)) for x, y in edge]
    bot_c = floor.vert((0.0, 0.0, under))
    plane = lambda idx: [(floor.v[i][0], floor.v[i][1]) for i in idx]
    wrap = lambda idx: [(floor.v[i][0] + floor.v[i][1], floor.v[i][2]) for i in idx]
    for i in range(len(edge)):
        k = (i + 1) % len(edge)
        for tri in ((top[i], top[k], lip[k]), (top[i], lip[k], lip[i]), (pit2[i], pit2[k], pit_c), (bot[k], bot[i], bot_c)):
            floor.face(tri, plane(tri))
        for quad in ((lip2[i], lip2[k], pit[k], pit[i]), (side_b[i], side_b[k], side_t[k], side_t[i])):
            floor.face(quad, wrap(quad))
    emit('sloped_basin_floor', floor, [sheet], True)

    # ---- 排水口：法兰、滤网盖、滤孔和中心螺钉 -------------------------------------
    drain = (xd, yd, 0.0)
    up = (0, 0, 1)
    turned('drain_flange', drain, up, [(0, seat_z - .05), (5.1, seat_z - .05), (5.1, DRAIN_Z - .1), (4.95, DRAIN_Z - .02),
                                       (4.0, DRAIN_Z - .02), (3.85, DRAIN_Z - .18), (0, DRAIN_Z - .18)], chrome, 40)
    turned('drain_strainer_cover', drain, up, [(0, DRAIN_Z - .25), (3.8, DRAIN_Z - .25), (3.8, DRAIN_Z - .13),
                                               (3.68, DRAIN_Z - .06), (0, DRAIN_Z - .06)], chrome, 40)
    holes = _Shell()
    for j in range(8):
        t = TAU * j / 8
        er, et = (math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0)
        mid = (xd + 2.15 * er[0], yd + 2.15 * er[1], 0)
        vs = [holes.vert(_comb(mid, (sa * .85, er), (sb * .19, et), (z, up)))
              for z in (DRAIN_Z - .16, DRAIN_Z - .035) for sb in (-1, 1) for sa in (-1, 1)]
        for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            holes.face([vs[i] for i in f])
    emit('drain_strainer_slots', holes, [dark])
    turned('drain_centre_screw', drain, up, [(0, DRAIN_Z - .1), (.55, DRAIN_Z - .1), (.55, DRAIN_Z - .02),
                                             (.4, DRAIN_Z + .06, True), (0, DRAIN_Z + .1, True)], chrome, 16)

    # ---- 浅色木踢脚、调平脚和侧面排水接口 -----------------------------------------
    block('recessed_oak_plinth', (-(hw - 4.4), -(hd - 4.4), FOOT_Z), (hw - 4.4, hd - 3.0, BASE_Z), wood, .25)
    for tag, sx, sy in (('front_left', -1, -1), ('front_right', 1, -1), ('rear_left', -1, 1), ('rear_right', 1, 1)):
        base = (sx * (hw - 11.0), sy * (hd - 10.5), 0.0)
        turned('levelling_foot_pad.' + tag, base, up, [(0, 0), (2.3, 0), (2.5, .2), (2.5, .8), (2.2, 1.0), (0, 1.0)], 'rubber', 24)
        turned('levelling_foot_stem.' + tag, base, up, [(0, .9), (.9, .9), (.9, FOOT_Z + .1), (0, FOOT_Z + .1)], chrome, 16)
    outlet = (hw - 4.4, .2 * D, FOOT_Z + 2.6)
    turned('drain_outlet_pipe_stub', outlet, (1, 0, 0), [(0, -.3), (2.0, -.3), (2.0, 3.5), (1.65, 3.5), (1.65, 2.9), (0, 2.9)],
           'warm_gray_molded_polymer', 28)
    turned('drain_outlet_collar', outlet, (1, 0, 0), [(1.9, -.1), (2.45, -.1), (2.45, .35), (2.3, .5), (1.9, .5)], chrome, 28)

    # ---- 墙装恒温龙头 ---------------------------------------------------------------
    wall_y = c - half_t                            # 后挡板内表面
    xm, zm = hw - 39.5, H - 28.0
    bar_y = wall_y - 5.4
    out = (0, -1, 0)
    for tag, dx in (('hot', -6.0), ('cold', 6.0)):
        turned('mixer_wall_union.' + tag, (xm + dx, wall_y, zm), out,
               [(0, -.15), (3.0, -.15), (3.0, .45), (2.65, .85), (1.5, .85), (1.5, 4.4), (0, 4.4)], chrome, 32)
        # 冷热进水口在背面踢脚内缩处，立管走后挡板夹层
        inlet = (xm + dx, hd - 3.0, FOOT_Z + 2.6)
        turned('supply_inlet_stub.' + tag, inlet, (0, 1, 0), [(0, -.3), (1.05, -.3), (1.05, 2.15), (.9, 2.3), (0, 2.3)], chrome, 20)
        turned('supply_inlet_nut.' + tag, inlet, (0, 1, 0), [(0, -.1), (1.6, -.1), (1.6, .9), (0, .9)], chrome, 6, True)
    bar = (xm, bar_y, zm)
    turned('thermostatic_mixer_body', bar, (1, 0, 0), [(0, -8.7), (1.85, -8.7), (1.85, -8.1), (2.2, -7.8), (2.2, 7.8),
                                                       (1.85, 8.1), (1.85, 8.7), (0, 8.7)], chrome, 32)
    knob = [(0, 8.3), (2.3, 8.3), (2.55, 8.55), (2.55, 11.9), (2.25, 12.3), (0, 12.3)]
    turned('mixer_temperature_knob', bar, (-1, 0, 0), knob, grip, 32)
    turned('mixer_flow_knob', bar, (1, 0, 0), knob, grip, 32)
    turned('mixer_flow_lever', (xm + 10.2, bar_y, zm), (0, -.26, .966),
           [(0, 1.8), (.6, 1.8), (.5, 6.0, True), (.36, 6.5, True), (0, 6.65, True)], chrome, 14)
    down = (0, 0, -1)
    turned('mixer_hose_outlet', bar, down, [(0, 1.6), (1.0, 1.6), (1.0, 4.0), (0, 4.0)], chrome, 20)
    turned('mixer_hose_nut', bar, down, [(0, 3.7), (1.3, 3.7), (1.3, 5.6), (0, 5.6)], chrome, 6, True)

    # ---- 花洒挂座与手持花洒 ---------------------------------------------------------
    xh, zh = hw - 15.5, H - 29.0
    yh = wall_y - 4.6
    seat = (xh, yh, zh)
    turned('shower_holder_wall_arm', (xh, wall_y, zh), out,
           [(0, -.15), (2.4, -.15), (2.4, .4), (2.1, .75), (.95, .75), (.95, 3.05), (0, 3.05)], chrome, 28)
    turned('shower_holder_cradle', seat, up, [(1.12, -1.2), (1.62, -1.2), (1.86, 1.2), (1.36, 1.2)], chrome, 28)
    turned('hose_cone_nut', seat, up, [(0, -2.3), (.94, -2.3), (1.39, 1.6), (0, 1.6)], chrome, 24)
    turned('handshower_handle', seat, up, [(0, 1.4), (1.28, 1.4), (1.5, 12.6, True), (1.38, 13.6, True),
                                           (.9, 14.25, True), (0, 14.45, True)], grip, 24)
    tilt = math.radians(20)
    spray = (0, -math.cos(tilt), -math.sin(tilt))
    head = (xh, yh - 2.0, zh + 16.0)
    turned('handshower_head', head, spray, [(0, -1.75, True), (1.9, -1.6, True), (3.5, -1.0, True), (4.2, -.25, True),
                                            (4.3, .35, True), (4.15, .85, True), (3.9, 1.0), (0, 1.0)], grip, 36)
    turned('handshower_spray_face', head, spray, [(0, .9), (3.45, .9), (3.45, 1.1), (3.3, 1.18), (0, 1.18)], dark, 36)

    # ---- 软管：自龙头出水口垂下成 U 形，再向上接入挂座里的锥形接头 -----------------
    p0, p3 = (xm, bar_y, zm - 5.3), (xh, yh, zh - 2.1)
    sag = 36.0
    p1, p2 = (p0[0], p0[1], p0[2] - sag), (p3[0], p3[1], p3[2] - sag)
    fine = []
    for i in range(401):
        t = i / 400
        w = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
        fine.append(tuple(w[0] * p0[j] + w[1] * p1[j] + w[2] * p2[j] + w[3] * p3[j] for j in range(3)))
    run = [0.0]
    for i in range(1, len(fine)):
        run.append(run[-1] + _dist(fine[i - 1], fine[i]))
    rings = max(40, round(run[-1] / .36))
    course, j = [], 0
    for i in range(rings + 1):
        target = run[-1] * i / rings
        while j < len(run) - 2 and run[j + 1] < target:
            j += 1
        f = (target - run[j]) / (run[j + 1] - run[j])
        course.append(_comb(fine[j], (f, _comb(fine[j + 1], (-1, fine[j])))))
    hose_frames, u = [], (1.0, 0.0, 0.0)
    for t in _tangents(course, False):
        u = _unit(_comb(u, (-_dot(u, t), t)))
        hose_frames.append((u, _cross(t, u)))
    radii = [.78 if i % 2 == 0 or i < 3 or i > rings - 3 else .61 for i in range(rings + 1)]
    emit('handshower_hose', _tube(_Shell(), course, hose_frames, radii, 12, False), [braid])
