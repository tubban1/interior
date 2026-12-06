"""浴室地垫：吸水绒面 + 包边 + 下防滑层，三层各为一个封闭网格，互不共面。

- 防滑底层：圆角矩形薄片（约 2 mm 乳胶），四周比外廓内收 1.5 mm，外缘倒圆，平贴地面 (z = 0)。
- 吸水面：一整块高度场。条纹沿 Y 向延伸，横向节距严格等于 pattern_pitch_cm，以 x = 0 为一条
  条纹中线左右对称排布，所以两端余量相同；条纹截面是余弦形的软绒条（宽而圆的沟，没有窄沟，约 3.3 mm），
  绒条顶略高于包边，沟底略低于包边，整体与包边基本齐平，读作软垫而不是浅托盘。靠近包边约 2 cm 内
  条纹逐渐压平，在包边内缘处已完全平整，所以包边内缘是一条直的干净缝线（没有条纹端头露出的波浪边）。
- 包边：沿圆角矩形外廓扫掠的一圈布带，截面外缘为饱满的半椭圆（软圆边），顶面略拱，有一道缝线浅槽，
  内缘以圆弧向下卷进绒面。布带纹理坐标沿周长展开（authored_m），周长取整数个贴图长度。
- 浏览器 WebGL 远景下一个条纹不到一个像素，窄而陡的沟的明暗被逐像素欠采样成一串串深色点（“脏点”；
  在 three.js 里关掉贴图与法线贴图仍然出现，换成不受光的材质就消失，所以是几何明暗的混叠）。余弦截面把
  明暗变化摊到整个节距上，最大坡度约 0.4，远景下不再出现深点。
- 材质：绒面与包边都是 numpy 生成的周期贴图（绒面：约 3-4 mm 的柔和绒圈簇 + 极轻的行纹与色斑，
  低对比、无深色斑点，法线很温和；包边：经线 + 斜纹），底色与切线法线各一张；图案每半张贴图重复一次，
  导出时 gltf_materials 的半张交叉淡化不会把它糊掉。哑光并带少量 sheen。

尺寸全部按厘米写（圆角、包边宽、倒圆为实际尺度，不随外廓缩放）；最外点正好落在合同外廓
[-W/2, W/2] x [-D/2, D/2] x [0, H] 上，所以默认与改参（合同校准缩放约为 1）两条路径都贴合外廓。
地垫无前后之分；局部 -Y 为前方，外廓以原点为中心。
"""
import math

AUTHORED_UV = 'authored_m'

CORNER_R = 2.5        # 平面圆角半径 cm
BIND_W = 1.8          # 外缘到包边内侧（藏在绒面里的竖面）cm
FIELD_IN = 0.9        # 吸水面外缘（藏在包边内部）离外缘 cm
BACK_IN = 0.15        # 防滑底层外缘内收 cm
ARC_SEG = 12          # 每个圆角的分段
RIB_SAMPLES = 6       # 每个条纹节距的采样列数（圆滑截面，6 列已足够）
EASE_CM = 2.0         # 包边内侧绒面由压平恢复到满条纹的宽度
ROW_STEP = 3.0        # 绒面中部（条纹沿 Y 不变）的行距 cm
NOSE_W = .55          # 包边外缘半椭圆的水平半轴 cm（软圆边）
ROLL_S = 1.35         # 包边顶面开始向内卷下的位置（离外缘）cm

# 高度按 H 的比例（H 允许 1.32–1.68 cm）
BACK_TOP = .12        # 防滑底层顶面（约 1.8 mm 乳胶）
FIELD_BOTTOM = .11    # 绒面底面（略压入底层，层压在一起，不共面）
BIND_BOTTOM = .08     # 包边下表面（包住底层上缘）
BIND_TOP = .94        # 包边顶面：与绒面基本齐平
FIELD_EDGE = .88      # 包边内缘处被压平的绒面高度（接近绒面平均高度，包边只高出约 0.9 mm）
RIB_AMP = .22         # 条纹起伏上限（按 H），条纹顶 = H
RIB_SLOPE = .132      # 条纹起伏不超过节距的这一比例：最大坡度 = pi * 比例 ≈ 0.41（WebGL 远景明暗混叠）

TONES = {             # 包边布带颜色（sRGB），随绒面饰材取同色系、明显深一档，读作独立的布带
    'sand_weave': '7a654c',   # 浅驼色棉带（9b8a70 在 AgX 下与绒面几乎同色，包边分辨不出）
    'graphite_weave': '2a2e2d',
}


# ----------------------------------------------------------------------------- geometry (pure python)
def smoothstep(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def rib(x, pitch):
    """条纹截面 0..1：x = 0 为条纹中线，沟在 ±pitch/2。圆顶、沟底圆滑。"""
    t = (x / pitch + .5) % 1.0
    u = abs(2 * t - 1)
    return .5 + .5 * math.cos(math.pi * u)   # 余弦截面：明暗变化均匀摊开，没有窄沟


def rib_amp(H, pitch):
    """条纹起伏 cm。"""
    return min(RIB_AMP * H, RIB_SLOPE * pitch)


def rounded_path(W, D, R, seg=ARC_SEG):
    """外廓圆角矩形的扫掠路径：每点 (圆心x, 圆心y, cos a, sin a)，逆时针。"""
    pts = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        cx, cy = sx * (W / 2 - R), sy * (D / 2 - R)
        for j in range(seg + 1):
            a = math.pi / 2 * (k + j / seg)
            c, s = math.cos(a), math.sin(a)
            # exact axis directions so the outermost points sit exactly on the contract box
            c = 0.0 if abs(c) < 1e-12 else c
            s = 0.0 if abs(s) < 1e-12 else s
            pts.append((cx, cy, c, s))
    return pts


def at(p, R, inset, z):
    cx, cy, c, s = p
    return (cx + (R - inset) * c, cy + (R - inset) * s, z)


def path_lengths(path, R, inset):
    """沿路径（取 inset 处的平行线）累计长度，长度 len(path)+1，最后一项为闭合周长。"""
    out = [0.0]
    pts = [at(p, R, inset, 0) for p in path]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        out.append(out[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return out


def binding_profile(H):
    """包边截面 (离外缘距离 s, z)，闭合环；从藏在绒面里的内侧竖面底部开始。

    外缘：饱满的半椭圆软圆边；顶面略拱并有一道缝线浅槽；内缘以四分之一椭圆向下卷进绒面，
    卷到绒面压平高度以下，所以包边与绒面交成一条直的缝线。"""
    zb, zt = BIND_BOTTOM * H, BIND_TOP * H

    def crown(s):
        return zt - .03 * H * ((s - .85) / .5) ** 2
    a = NOSE_W
    top_a = crown(a)
    zm = (zb + top_a) / 2
    lower, upper = zm - zb, top_a - zm
    prof = [(BIND_W, zb + .05 * H), (BIND_W - .08, zb)]
    for k in range(13):
        th = math.radians(-90 + 15 * k)
        sn = math.sin(th)
        sn = 0.0 if abs(sn) < 1e-12 else sn
        z = zm + (lower if sn < 0 else upper) * sn
        s = a - a * math.cos(th)
        prof.append((0.0 if k == 6 else s, z))
    for s in (.7, .85, 1.0, 1.1):
        prof.append((s, crown(s)))
    prof.append((1.17, crown(1.17) - .015 * H))     # 缝线浅槽（仍比压平绒面高约 0.5 mm）
    for s in (1.24, ROLL_S):
        prof.append((s, crown(s)))
    z0 = crown(ROLL_S)
    rv = z0 - (FIELD_EDGE - .20) * H                # 卷到压平绒面之下 .20 H：以约 25° 斜穿绒面，缝线干净
    rh = BIND_W - ROLL_S
    for k in range(1, 7):
        t = math.radians(15 * k)
        prof.append((ROLL_S + rh * math.sin(t), z0 - rv + rv * math.cos(t)))
    return prof


def backing_profile(H):
    tb = BACK_TOP * H
    B = BACK_IN
    return [(B + .10, 0.0), (B + .03, .025), (B, .08), (B, tb - .06), (B + .02, tb - .015), (B + .07, tb)]


def sweep(path, profile, R, closed_profile):
    n, m = len(path), len(profile)
    verts = [at(p, R, s, z) for p in path for (s, z) in profile]
    faces, corners = [], []
    for i in range(n):
        for j in range(m if closed_profile else m - 1):
            i2, j2 = (i + 1) % n, (j + 1) % m
            faces.append((i * m + j, i2 * m + j, i2 * m + j2, i * m + j2))
            # corner (path index, profile index) without wrap-around, for seam-free UVs
            corners.append(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
    return verts, faces, corners


def field_columns(W, pitch):
    xe = W / 2 - FIELD_IN
    k0, k1 = math.floor(-xe / pitch) - 1, math.ceil(xe / pitch) + 1
    xs = set()
    for k in range(k0, k1 + 1):
        for m in range(RIB_SAMPLES):
            x = round((k + m / RIB_SAMPLES) * pitch, 9)
            if abs(x) < xe - .03:
                xs.add(x)
    xs.add(-xe)
    xs.add(xe)
    return sorted(xs)


def field_ymax(x, W, D):
    R = CORNER_R
    straight = W / 2 - R
    if abs(x) <= straight:
        return D / 2 - FIELD_IN
    dx = abs(x) - straight
    return (D / 2 - R) + math.sqrt(max(0.0, (R - FIELD_IN) ** 2 - dx * dx))


def field_depth(x, y, W, D):
    """点到吸水面外缘（圆角矩形）的内侧距离 cm。"""
    rf = CORNER_R - FIELD_IN
    hx, hy = W / 2 - FIELD_IN, D / 2 - FIELD_IN
    qx, qy = abs(x) - (hx - rf), abs(y) - (hy - rf)
    outside = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - rf
    return -outside


EDGE_ROWS = (0, .4, .7, .82, .9, 1.0, 1.15, 1.35, 1.6, 1.9, 2.2, 2.5, 2.9, 3.3)


def field_rows(ymax, interior):
    inner = ymax - EDGE_ROWS[-1]
    ys = [-ymax + o for o in EDGE_ROWS]
    ys += [-inner + 2 * inner * t / interior for t in range(1, interior)]
    ys += [ymax - o for o in reversed(EDGE_ROWS)]
    return ys


def field_height(x, y, W, D, H, pitch):
    seam = BIND_W - FIELD_IN
    f = smoothstep((field_depth(x, y, W, D) - seam) / EASE_CM)
    amp = rib_amp(H, pitch)
    ze, zg = FIELD_EDGE * H, H - amp
    return ze + (zg - ze) * f + amp * rib(x, pitch) * f


def field_mesh(W, D, H, pitch):
    xs = field_columns(W, pitch)
    interior = max(2, math.ceil(2 * (D / 2 - FIELD_IN - EDGE_ROWS[-1]) / ROW_STEP))
    nc = len(xs)
    nr = 2 * len(EDGE_ROWS) + interior - 1
    verts = []
    for x in xs:
        for y in field_rows(field_ymax(x, W, D), interior):
            verts.append((x, y, field_height(x, y, W, D, H, pitch)))
    faces, kinds = [], []
    for c in range(nc - 1):
        for r in range(nr - 1):
            a = c * nr + r
            faces.append((a, a + nr, a + nr + 1, a + 1))
            kinds.append('top')
    # Closed underside, hidden inside the latex backing: one flat strip per column (no long n-gon with
    # collinear rim points), vertical walls at the two Y ends, and fan-triangulated vertical walls at the
    # two X ends (planar, x = const). Every edge is shared by exactly two faces.
    zf = FIELD_BOTTOM * H
    b0, b1 = [], []
    for c in range(nc):
        x, y0, _ = verts[c * nr]
        b0.append(len(verts))
        verts.append((x, y0, zf))
        x, y1, _ = verts[c * nr + nr - 1]
        b1.append(len(verts))
        verts.append((x, y1, zf))
    for c in range(nc - 1):
        faces.append((b0[c], b1[c], b1[c + 1], b0[c + 1]))
        kinds.append('bottom')
        faces.append((c * nr, b0[c], b0[c + 1], (c + 1) * nr))
        kinds.append('wall')
        faces.append((c * nr + nr - 1, (c + 1) * nr + nr - 1, b1[c + 1], b1[c]))
        kinds.append('wall')
    m = nr // 2
    for c, flip in ((0, True), (nc - 1, False)):
        tris = [(c * nr + r + 1, c * nr + r, b0[c]) for r in range(m)]
        tris += [(c * nr + r + 1, c * nr + r, b1[c]) for r in range(m, nr - 1)]
        tris.append((c * nr + m, b0[c], b1[c]))
        for t in tris:
            faces.append(tuple(reversed(t)) if flip else t)
            kinds.append('wall')
    return verts, faces, kinds


def binding_mesh(W, D, H):
    path = rounded_path(W, D, CORNER_R)
    return path, binding_profile(H), sweep(path, binding_profile(H), CORNER_R, True)


def backing_mesh(W, D, H):
    path = rounded_path(W, D, CORNER_R)
    prof = backing_profile(H)
    verts, faces, _ = sweep(path, prof, CORNER_R, False)
    m = len(prof)
    n = len(path)
    faces.append(tuple(i * m for i in reversed(range(n))))          # 贴地底面
    faces.append(tuple(i * m + m - 1 for i in range(n)))            # 顶面（藏在绒面下）
    return verts, faces


# ----------------------------------------------------------------------------- Blender side
def _rgb(hexcode):
    from .geometry import rgb
    return rgb(hexcode)


def _graph(name):
    import bpy
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    return mat, nt, p


TEX_PX = 1024          # one export tile (no noise node -> gltf_materials tile 0.25 m)
HALF = TEX_PX // 2     # the pattern repeats every half tile, so the exporter's half-tile cross-fade
                       # (make_seamless) blends identical copies and leaves it sharp
HALF_M = .125          # metres covered by one pattern period


def _band_noise(rng, n, lo, hi):
    """Periodic band-limited noise (cycles per image lo..hi), zero mean, unit std."""
    import numpy as np
    f = np.fft.fftfreq(n) * n
    r = np.hypot(f[None, :], f[:, None])
    mask = np.clip((r - lo * .8) / (lo * .4), 0, 1) * np.clip((hi * 1.2 - r) / (hi * .4), 0, 1)
    out = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * mask)).astype(np.float32)
    return (out - out.mean()) / max(float(out.std()), 1e-9)


def _normal_rgb(height, rms_slope):
    """Tangent-space normal map (0..1 RGB) of a periodic height field, scaled to an rms slope."""
    import numpy as np
    su = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .5
    sv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .5
    k = rms_slope / max(float(np.sqrt((su * su + sv * sv).mean())), 1e-9)
    nrm = np.stack([-su * k, -sv * k, np.ones_like(su)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return nrm * .5 + .5


def _image(name, rgb, data):
    import bpy
    import numpy as np
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    tex = np.ones((TEX_PX, TEX_PX, 4), np.float32)
    tex[:, :, :3] = np.tile(np.clip(rgb, 0, 1), (2, 2, 1))
    img = bpy.data.images.new(name, width=TEX_PX, height=TEX_PX, alpha=False, is_data=data)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex.ravel())
    img.pack()
    return img


def _textile(name, swatch, shade, height, rms_slope, rough, sheen):
    """Matte fabric: sRGB colour image, tangent normal image, low sheen."""
    import numpy as np
    base = np.array([int(swatch[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    mat, nt, p = _graph(name)
    col = nt.nodes.new('ShaderNodeTexImage')
    col.image = _image('Texture_' + name, base[None, None, :] * shade[:, :, None], False)
    nt.links.new(col.outputs['Color'], p.inputs['Base Color'])
    rel = nt.nodes.new('ShaderNodeTexImage')
    rel.image = _image('Relief_' + name, _normal_rgb(height, rms_slope), True)
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(rel.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
    tint = _rgb(swatch)
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Tint'].default_value = tuple(min(1.0, c * 1.15) for c in tint) + (1.0,)
    p.inputs['Sheen Roughness'].default_value = .6
    p.inputs['Specular IOR Level'].default_value = .3
    mat.diffuse_color = (*tint, 1.0)
    return mat


def _loop_pile(rng, n, period=16, jitter=3, sigma=3.6):
    """Periodic height field of soft round terry loops: a staggered lattice (one loop every
    `period` px, alternate rows offset by half) with random jitter and loop height, each loop a
    gaussian bump. Zero mean, unit std."""
    import numpy as np
    imp = np.zeros((n, n), np.float32)
    rows = n // period
    for j in range(rows):
        xs = (np.arange(n // period) * period + (period // 2 if j % 2 else 0)
              + rng.integers(-jitter, jitter + 1, n // period)) % n
        ys = (j * period + rng.integers(-jitter, jitter + 1, n // period)) % n
        imp[ys, xs] += rng.uniform(.55, 1.0, n // period).astype(np.float32)
    f = np.fft.fftfreq(n)
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (f[None, :] ** 2 + f[:, None] ** 2))   # gaussian, periodic
    out = np.real(np.fft.ifft2(np.fft.fft2(imp) * k)).astype(np.float32)
    return (out - out.mean()) / max(float(out.std()), 1e-9)


RIB_PX = 128           # texture columns per rib (4 ribs per half tile); the field UVs are scaled per pitch
RIB_UV_M = HALF_M * RIB_PX / HALF   # UV metres per rib (0.03125 m)


def terry_material(key):
    """吸水绒面：沿条纹方向成行、交错排列的约 3 mm 柔和圆绒圈（高度与位置随机），再叠一层与条纹对齐的
    柔和明暗（绒条顶略亮、沟里略暗，周期 = 一个条纹，绒面 UV 按节距缩放使贴图条纹与几何条纹重合），
    加数厘米的极轻色斑。

    明暗都是平滑的低对比起伏（底色 0.91-1.07 之间，没有深色斑点或孤立暗像素），法线温和；没有亚毫米级
    的高频噪声，浏览器远景 mip 缩小时不会闪烁成脏点。"""
    import bpy
    import numpy as np
    from .geometry import PALETTE
    name = f'bath_terry_{key}'
    if bpy.data.materials.get(name):
        return name
    rng = np.random.default_rng(366)
    n = HALF
    loops = _loop_pile(rng, n, period=16, jitter=2, sigma=3.0)
    clumps = _band_noise(rng, n, 10, 18)                          # loose tufting variation (~8 mm)
    mottle = _band_noise(rng, n, 1, 3)                            # very soft tonal drift, 3-10 cm
    x = np.arange(n, dtype=np.float32)
    crest = (.5 + .5 * np.cos(2 * np.pi * x / RIB_PX))[None, :] * np.ones((n, 1), np.float32)
    height = loops + .25 * clumps
    shade = (1 + .055 * np.tanh(loops) + .012 * clumps + .008 * mottle
             + .055 * (crest - .5) * 2)
    shade = np.clip(shade, .91, 1.07)
    mat = _textile(name, PALETTE.get(key, 'c6b08a'), shade, height, .34, .94, .30)
    mat['bath_mat_part'] = 'terry'
    return name


def tape_material(key):
    """包边布带：沿带长的经线 (约 1 mm) + 斜纹棱 + 极轻的经线色差，颜色随绒面饰材取同色系。"""
    import bpy
    import numpy as np
    name = f'bath_binding_{key}'
    if bpy.data.materials.get(name):
        return name
    rng = np.random.default_rng(3660)
    n = HALF
    y, x = np.mgrid[:n, :n].astype(np.float32)
    # U (image x) runs along the tape, V (image y) across it. Pitches divide the half tile.
    warp = np.cos(2 * np.pi * y / 4)                              # 4 px = 0.98 mm warp threads
    twill = np.cos(2 * np.pi * (x + 2 * y) / 16)                  # 2/2 twill wale
    threads = np.repeat(rng.standard_normal(n // 4), 4)[:, None] * np.ones((1, n), np.float32)
    mottle = _band_noise(rng, n, 2, 6)
    height = .55 * warp + .45 * twill
    shade = 1 + .03 * warp + .025 * twill + .012 * threads + .006 * mottle
    mat = _textile(name, TONES.get(key, '9f8466'), shade, height, .30, .82, .15)
    mat['bath_mat_part'] = 'binding'
    return name


def _tile(b, name):
    try:
        from interior_engine.export.gltf_materials import tile_size_m
        return tile_size_m(b.material(name))
    except Exception:
        return .20


def _authored(ob, corner_uv):
    """corner_uv(face_index, corner_index, vertex_index) -> (u, v) in metres."""
    m = ob.data
    layer = m.uv_layers.get(AUTHORED_UV) or m.uv_layers.new(name=AUTHORED_UV)
    data = layer.data
    for poly in m.polygons:
        for k, li in enumerate(poly.loop_indices):
            data[li].uv = corner_uv(poly.index, k, m.loops[li].vertex_index)


def _norm(b, verts):
    W, D, H = b.dims
    return [(x / W, y / D, z / H) for x, y, z in verts]


def build(n, b):
    W, D, H = b.dims
    pitch = b.params['pattern_pitch_cm']
    key = b.params.get('fabric_ref', 'sand_weave')
    pile = terry_material(key)
    tape = tape_material(key)

    # 防滑底层
    verts, faces = backing_mesh(W, D, H)
    b.mesh('anti.slip.latex.backing', _norm(b, verts), faces, 'rubber')

    # 吸水绒面（条纹高度场）
    verts, faces, kinds = field_mesh(W, D, H, pitch)
    ob = b.mesh('absorbent.terry.field', _norm(b, verts), faces, pile)
    for poly in ob.data.polygons:
        poly.use_smooth = kinds[poly.index] == 'top'
    co = verts

    rib_uv = RIB_UV_M / pitch          # UV metres per cm: one texture rib per geometric rib

    def field_uv(fi, k, vi):
        x, y, z = co[vi]
        if kinds[fi] == 'wall':
            return ((x + y) * rib_uv, z * rib_uv)
        return (x * rib_uv, y * rib_uv)
    _authored(ob, field_uv)

    # 包边布带
    path, prof, (verts, faces, corners) = binding_mesh(W, D, H)
    ob = b.mesh('cotton.edge.binding', _norm(b, verts), faces, tape)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    along = path_lengths(path, CORNER_R, BIND_W / 2)
    tile = _tile(b, tape)
    perimeter = along[-1] / 100
    stretch = max(1, round(perimeter / tile)) * tile / perimeter
    across = [0.0]
    for j in range(len(prof)):
        (s0, z0), (s1, z1) = prof[j], prof[(j + 1) % len(prof)]
        across.append(across[-1] + math.hypot(s1 - s0, z1 - z0))

    def tape_uv(fi, k, vi):
        i, j = corners[fi][k]
        return (along[i] / 100 * stretch, across[j] / 100)
    _authored(ob, tape_uv)
