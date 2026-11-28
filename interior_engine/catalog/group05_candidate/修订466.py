"""抽屉玄关桌：四根角柱与望板齐平，薄台面前后等距外挑，嵌入式抽屉四周留缝一致。

全部木件使用同一主材，木纹沿各板件长向；尺寸以厘米书写后再归一。"""
import hashlib
import math

TOP_THICK = 2.2      # 台面厚
OVERHANG = 2.4       # 台面四周外挑
LEG = 4.2            # 角柱上段方截面
FOOT = 3.0           # 落地端截面（仅内侧两面收分）
APRON = 10.8         # 望板高
RAIL = 1.8           # 抽屉下横档高
BOARD = 2.0          # 望板厚
FACE = 1.9           # 抽屉面板厚
REVEAL = 0.25        # 抽屉面板四周缝
# 一张木纹贴图覆盖的实际长度：沿纹 / 横纹。贴图由 2×2 张相同的周期小图拼成，
# 所以花纹每 1.2 m（沿纹）和 0.2 m（横纹）才重复一次，比任何一块板都长。
ALONG_M, ACROSS_M = 2.40, .40
GRAIN_PX = 1024
# 导出步骤会重做盒式投影；只有名为 authored_m 的 UV 层（单位米）会被原样采用
# （interior_engine.export.gltf_materials.AUTHORED_UV），所以木纹方向写在这一层。
AUTHORED_UV = 'authored_m'


def _grain_tile(h, seed):
    """(h,h) 明暗系数，行为横纹方向、列为顺纹方向，两个方向都首尾相接。

    环孔材的直纹板：年轮宽窄不一，早材孔带颜色深、起笔利落，向晚材渐淡；
    年轮线沿板长缓慢游走，另有短导管线、纤维条纹和横向的缓慢色差。"""
    import numpy as np
    rng = np.random.default_rng(seed)
    v, u = (a / h for a in np.mgrid[:h, :h])
    tau = 2 * math.pi
    rings = 21
    width = rng.lognormal(0, .5, rings)
    width /= width.sum()
    edge = np.concatenate([[0], np.cumsum(width)[:-1]])
    depth = rng.uniform(.55, 1.2, rings)
    across = (v + .025 * np.sin(tau * u + 1.3 + 1.6 * np.sin(tau * v)) + .009 * np.sin(tau * (2 * u + 3 * v) + .5)
              + .004 * np.sin(tau * (3 * u - 5 * v) + 2.2))
    across = across - np.floor(across)
    idx = np.clip(np.searchsorted(edge, across.ravel(), side='right') - 1, 0, rings - 1).reshape(h, h)
    into = across - edge[idx]
    left = width[idx] - into
    early = np.exp(-into / .010) * depth[idx]
    late = np.exp(-left / .020) * depth[idx]

    def streaks(prob, length):
        hit = (rng.random((h, h)) < prob).astype(float)
        acc = np.zeros((h, h))
        for k in range(length):
            acc += np.roll(hit, k, axis=1)
        return np.minimum(acc, 1.0)
    pores = streaks(.004 + .085 * np.minimum(early, 1), 2) + .6 * streaks(.002 + .03 * np.minimum(early, 1), 5)
    cells = 8
    coarse = rng.standard_normal((h, cells))
    k = np.arange(h) * cells / h
    i0 = np.floor(k).astype(int) % cells
    f = k - np.floor(k)
    f = f * f * (3 - 2 * f)
    fibre = coarse[:, i0] * (1 - f) + coarse[:, (i0 + 1) % cells] * f
    fibre = (fibre + np.roll(fibre, 1, axis=0) + np.roll(fibre, -1, axis=0)) / 3
    drift = .6 * np.sin(tau * (v + .08 * np.sin(tau * u)) + 1.9) + .4 * np.sin(tau * (2 * v + u) + .3)
    shade = 1 - .135 * early - .036 * late - .055 * pores + .012 * fibre + .024 * drift
    return shade / shade.mean()


def _refine_grain(b, key):
    """主材仍取自 make_material；只把它偏粗偏淡的木纹图换成清晰的直纹图，平均色不变。

    小图在两个方向各重复两次，导出时的半幅错位融合因此不会改动花纹。"""
    import bpy
    import numpy as np
    mat = b.material(key)
    if not mat.use_nodes:
        return mat
    node = next((n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None)
    if node is None:
        return mat          # 非木质饰面：没有木纹图可换
    name = f'Grain_{key}_straight'
    img = bpy.data.images.get(name)
    if img is None:
        tint = [c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055 for c in mat.diffuse_color[:3]]
        seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big')
        dark = 1 - np.tile(_grain_tile(GRAIN_PX // 2, seed), (2, 2))
        # 深色细胞同时略偏暖：绿、蓝通道比红通道降得多一点。
        tex = np.ones((GRAIN_PX, GRAIN_PX, 4), np.float32)
        tex[:, :, :3] = np.clip(np.array(tint)[None, None, :] * (1 - dark[:, :, None] * np.array([1.0, 1.10, 1.28])[None, None, :]), 0, 1)
        img = bpy.data.images.new(name, width=GRAIN_PX, height=GRAIN_PX, alpha=False)
        img.pixels.foreach_set(tex.ravel())
        img.pack()
    node.image = img
    return mat


def _scales(b, mat):
    """authored_m 坐标到贴图重复的换算：导出时会再除以该材质的贴图边长。"""
    try:
        from interior_engine.export.gltf_materials import tile_size_m
        tile = tile_size_m(b.material(mat))
    except Exception:
        tile = .25
    return tile / ALONG_M, tile / ACROSS_M, tile


def _front_limit():
    """把手前缘的归一位置；与合同校准的贴合比例一致，改参数后外廓仍然贴合。"""
    try:
        from .runtime import definition
        ref = definition(466)['calibration']
        return -(.5 + ref['fit_offset_relative'][1]) / ref['fit_scale'][1]
    except Exception:
        return -.5074


def _grain(b, ob, axis, k):
    """木纹沿 axis 方向；k 让各板件取纹理的不同位置。"""
    m = ob.data
    su, sv, tile = _scales(b, m.materials[0].name)
    uv = (m.uv_layers.get(AUTHORED_UV) or m.uv_layers.new(name=AUTHORED_UV)).data
    ou, ov = tile * ((.19 + k * .377) % 1), tile * ((.07 + k * .618) % 1)
    for poly in m.polygons:
        nrm = poly.normal
        na = max(range(3), key=lambda j: abs(nrm[j]))
        if na == axis:
            a, c = [j for j in range(3) if j != axis]
            sa = sv
        else:
            a, c, sa = axis, 3 - axis - na, su
        for i in poly.loop_indices:
            co = m.vertices[m.loops[i].vertex_index].co
            uv[i].uv = (co[a] * sa + ou, co[c] * sv + ov)


def _ease(ob, width_cm, segments=2):
    mod = ob.modifiers.new('edge_softening', 'BEVEL')
    mod.width = width_cm / 100
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(30)
    mod.harden_normals = True


def _board(b, name, lo, hi, mat, ease_cm, axis, k):
    size = [hi[j] - lo[j] for j in range(3)]
    centre = [(lo[j] + hi[j]) / 2 / b.dims[j] for j in range(3)]
    ob = b.box(name, centre, [size[j] / b.dims[j] for j in range(3)], mat, ease_cm / min(size))
    _grain(b, ob, axis, k)
    return ob


def _leg(b, name, sx, sy, xf, yf, za, zt, mat, k):
    W, D, H = b.dims
    vs = []
    for z, s in ((0, FOOT), (za, LEG), (zt, LEG)):
        for dx, dy in ((0, 0), (s, 0), (s, s), (0, s)):
            vs.append((sx * (xf - dx) / W, sy * (yf - dy) / D, z / H))
    fs = [(0, 1, 2, 3), (8, 9, 10, 11)]
    fs += [(l * 4 + j, l * 4 + (j + 1) % 4, l * 4 + (j + 1) % 4 + 4, l * 4 + j + 4) for l in (0, 1) for j in range(4)]
    ob = b.mesh(name, vs, fs, mat)
    _grain(b, ob, 2, k)
    _ease(ob, .2)
    return ob


def _top(b, name, z0, mat, staves=3):
    """拼板台面：一个封闭实体，表面按拼板分条，每条取不同纹理位置。"""
    W, D, H = b.dims
    n = staves + 1
    vs = [(x, -.5 + j / staves, z) for z in (z0 / H, 1.0) for j in range(n) for x in (-.5, .5)]
    idx = lambda i, j, k: k * 2 * n + j * 2 + i
    fs = [(idx(0, 0, 0), idx(1, 0, 0), idx(1, 0, 1), idx(0, 0, 1)),
          (idx(0, staves, 0), idx(1, staves, 0), idx(1, staves, 1), idx(0, staves, 1))]
    for j in range(staves):
        fs.append((idx(0, j, 1), idx(1, j, 1), idx(1, j + 1, 1), idx(0, j + 1, 1)))
        fs.append((idx(0, j, 0), idx(0, j + 1, 0), idx(1, j + 1, 0), idx(1, j, 0)))
        for i in (0, 1):
            fs.append((idx(i, j, 0), idx(i, j + 1, 0), idx(i, j + 1, 1), idx(i, j, 1)))
    ob = b.mesh(name, vs, fs, mat)
    m = ob.data
    su, sv, tile = _scales(b, mat)
    uv = (m.uv_layers.get(AUTHORED_UV) or m.uv_layers.new(name=AUTHORED_UV)).data
    depth = D / 100
    for poly in m.polygons:
        j = min(staves - 1, max(0, int((poly.center.y / depth + .5) * staves)))
        ou, ov = tile * ((.31 + j * .377) % 1), tile * ((.13 + j * .618) % 1)
        flip = -1 if j % 2 else 1
        nrm = poly.normal
        na = max(range(3), key=lambda q: abs(nrm[q]))
        for i in poly.loop_indices:
            co = m.vertices[m.loops[i].vertex_index].co
            if na == 0:
                uv[i].uv = (co.y * sv + ou, co.z * sv + ov)
            else:
                uv[i].uv = (flip * co.x * su + ou, (co.y if na == 2 else co.z) * sv + ov)
    _ease(ob, .25, 3)
    return ob


def build(n, b):
    W, D, H = b.dims
    wood = b.params['primary_material_ref']
    _refine_grain(b, wood)
    zt = H - TOP_THICK                 # 台面底
    za = zt - APRON                    # 望板底
    xf, yf = W / 2 - OVERHANG, D / 2 - OVERHANG   # 框架外缘
    xl, yl = xf - LEG, yf - LEG        # 角柱内侧面

    _top(b, 'console top', zt, wood)
    k = 3
    for sy, row in ((-1, 'front'), (1, 'rear')):
        for sx, side in ((-1, 'left'), (1, 'right')):
            _leg(b, f'console leg {row} {side}', sx, sy, xf, yf, za, zt, wood, k)
            k += 1
    # 望板外表面与角柱外表面齐平，端头顶在角柱内侧面上。
    for sx, side in ((-1, 'left'), (1, 'right')):
        x0, x1 = sorted((sx * xf, sx * (xf - BOARD)))
        _board(b, f'side apron {side}', (x0, -yl, za), (x1, yl, zt), wood, .18, 1, k)
        k += 1
    _board(b, 'rear apron', (-xl, yf - BOARD, za), (xl, yf, zt), wood, .18, 0, k)
    _board(b, 'drawer rail', (-xl, -yf, za), (xl, -yf + BOARD, za + RAIL), wood, .18, 0, k + 1)
    # 嵌入式抽屉面板：与角柱正面齐平，四周等缝。
    f0, f1 = za + RAIL + REVEAL, zt - REVEAL
    _board(b, 'drawer face', (-xl + REVEAL, -yf, f0), (xl - REVEAL, -yf + FACE, f1), wood, .15, 0, k + 2)
    # 抽屉盒搁在两条木滑轨上，滑轨两端接下横档与后望板。
    side_t, clear = 1.2, .3
    box_back = yf - BOARD - .8
    box_top = zt - 1.0
    xi = xl - clear - side_t           # 抽屉侧板内表面
    for sx, side in ((-1, 'left'), (1, 'right')):
        x0, x1 = sorted((sx * xl, sx * (xl - 1.8)))
        _board(b, f'drawer runner {side}', (x0, -yf + BOARD, za), (x1, yf - BOARD, za + RAIL), wood, .08, 1, k + 3)
        x0, x1 = sorted((sx * (xl - clear), sx * xi))
        _board(b, f'drawer box side {side}', (x0, -yf + FACE, za + RAIL), (x1, box_back, box_top), wood, .08, 1, k + 4)
        k += 2
    _board(b, 'drawer box back', (-xi, box_back - side_t, za + RAIL), (xi, box_back, box_top), wood, .08, 0, k + 3)
    _board(b, 'drawer box bottom', (-xi, -yf + FACE, za + RAIL + .6), (xi, box_back - side_t, za + RAIL + 1.2), wood, .05, 0, k + 4)
    # 黄铜横杆拉手，两根立柱固定在面板中线上。
    bar_d, post_d = 1.0, .8
    front = _front_limit() * D
    yb = front + bar_d / 2
    zp = (f0 + f1) / 2
    length = .19 * W
    b.cyl('drawer pull bar', (0, yb / D, zp / H), (length / W, bar_d / D, bar_d / H), 'brass', 'X', 32)
    for sx, side in ((-1, 'left'), (1, 'right')):
        b.cyl(f'pull standoff {side}', (sx * (length / 2 - 2.2) / W, (yb - yf) / 2 / D, zp / H),
              (post_d / W, (-yf - yb) / D, post_d / H), 'brass', 'Y', 20)
