# Interior V2 — M1b 墙面对齐与洞口内角净距（实施记录，待独立审核）

- 状态：**实现与机器测试完成，等待独立审核者 GO / NO-GO**（实现者不自审通过）
- 基线：M0.5 已获 GO 的 `5a20d67`（分支 `mac/wholehome-m05-wallgraph`，PR #162，仍为 DRAFT、不合并）
- 分支：`mac/wholehome-m1b-wall-align`，PR 目标分支为 `mac/wholehome-m05-wallgraph`，diff 只含 M1b
- 与 M1 存储（PR #163）无关，未基于、未触碰
- 实施者：Claude（Mac，独立工作树）。未启动 Blender，未迁移数据库，未创建 Vercel/Neon 资源，未部署。

对应 `M05_SHARED_WALL_SPIKE.md` §7 的限制 1（墙厚只能按边统一）和限制 3（洞口只能按中心线偏移定位）。

## 1. 改动内容

| 文件 | 改动 |
|---|---|
| `cloud/wholehome/wallgraph.py` | 新增 `wall_alignment`、`face_offsets_cm`、`from_corner` 及其校验 |
| `cloud/wholehome/validator.py` | G2 与 G6 改为按房间一侧取墙面距离；G2 增加 `from_corner` 独立复核 |
| `cloud/wholehome/svg.py` | 门洞开口和门轴画在真实墙面上；标题标出 flush 模式 |
| `cloud/wholehome/examples/flush_faces.v0.json` | 新示例：混合边 + `from_corner` |
| `docs/wholehome/m1b/m1b_flush_faces.{result.json,plan.svg}` | 示例的编译结果和俯视图 |
| `tests/test_wholehome_m1b.py` | 24 项新测试 |

### 1.1 墙面对齐 `wall_alignment: "flush_room_faces"`（可选，默认关闭）

- 楼层级字段。可选值：`"centered"`（默认，即 M0.5 行为）和 `"flush_room_faces"`。其他值返回 `INVALID_WALL_ALIGNMENT`。
- 开启后，如果一条直线房间边上的墙厚度不一（例如客厅北边一段是 12 cm 内墙、一段是 24 cm 外墙）：
  - 这条边的净边取**最大的半墙厚**，所以房间边保持一条直线，没有 6 cm 台阶。
  - 较薄的墙朝这个房间一侧**加厚**。墙的名义厚度 `thickness_cm` 不变；新增的 `face_offsets_cm: {left, right}` 记录中心线到两侧墙面的实际距离。另一侧的房间不受影响，仍是原来的半墙厚。
  - 墙体 `solid_rect_cm` 正好覆盖两侧墙面之间。端部只延伸到交汇处垂直墙的**远侧墙面**，不会伸进对面房间。
- 构建阶段在精确网格上证明两件事：墙体不进入任何房间净轮廓，交汇处也不留空洞。证明不成立时返回 `FLUSH_JUNCTION_UNRESOLVED`，不做静默近似（见 §4）。
- 门窗仍沿中心线定位，并分别投影到两侧房间各自的净边。门两侧的墙面距离可以不同（例如 12 / 6 cm），G2 按两侧的实际距离核对。
- 开启 flush 后多一项检查：洞口不能切过在本墙端点相交、但没有任何房间净边保护的垂直墙体（例如外墙段外侧的外墙）。违反时返回 `OPENING_INTO_WALL_JUNCTION`。

### 1.2 洞口内角净距 `from_corner`（与 `offset_cm` 二选一）

```json
{"id": "door_study", "type": "door", "between": ["living", "study"],
 "from_corner": {"space": "study", "corner": "west", "clear_cm": 40},
 "width_cm": 90, "height_cm": 210}
```

- `clear_cm` 是参考房间**内墙面转角**（净轮廓上这条边的端点）到洞口近侧边缘的净距。代码把它精确换算成原有的中心线 `offset_cm`，之后的流程和 M0.5 完全一样。
- `corner` 必须符合墙的走向：东西向的墙用 `west` / `east`，南北向的墙用 `south` / `north`。
- 墙只朝向一个房间时（外墙），可以省略 `space`；内墙必须写明，因为两侧房间的墙面不同。
- 结果洞口会附带 `from_corner` 回显：`space`、`corner`、`clear_cm`，以及 `inner_corner_cm`。
- G2 不读图数据，直接用 V1 `derive()` 推出的房间墙端点，独立反算净距（`from_corner_checked`）。不一致时报 `FROM_CORNER_MISMATCH`。

| 错误场景 | 返回码 |
|---|---|
| 同时给了 `offset_cm` 和 `from_corner` | `AMBIGUOUS_OPENING_POSITION` |
| `from_corner` 不是对象、有多余的键、`clear_cm` 为负数 / NaN / 布尔值 | `INVALID_FROM_CORNER` |
| `corner` 与墙的走向不符，或者不是方位名 | `INVALID_CORNER` |
| 内墙上没写 `space` | `AMBIGUOUS_CORNER_SPACE` |
| `space` 不在这面墙的任何一侧 | `CORNER_SPACE_NOT_ON_WALL` |
| 换算后超出墙的起点或终点 | `OPENING_OUTSIDE_WALL` |
| 洞口伸进转角墙体 | `OPENING_INTO_WALL_JUNCTION` |
| 与其他洞口重叠 | `OPENINGS_OVERLAP` |

## 2. 默认输出不变

- `wall_alignment` 缺省或等于 `"centered"` 时，代码走 M0.5 的原有分支。图里不会出现 `wall_alignment` 或 `face_offsets_cm`；墙面距离仍是 `thickness_cm / 2`，表达式和 M0.5 相同，浮点结果逐位一致。
- `run_m05.py --print-fingerprint` 在改动前（`5a20d67`）和改动后的输出相同：

| 示例 | 改动前 | 改动后 |
|---|---|---|
| `three_space.v0.json` | `5b486fe6…22ac` | `5b486fe6…22ac` |
| `l_shape.v0.json` | `dfc2fde6…cb7b` | `dfc2fde6…cb7b` |

- 两个示例的 `result.json` 和 `plan.svg`：改动前后重新生成的文件 `diff -r` 无差异，并与已提交的 `docs/wholehome/m05/` 逐字节相同。
- 测试 `DefaultOutputUnchanged` 固定了这两个指纹，并验证显式写 `"centered"` 与不写的结果相同。
- 旧的 `MIXED_THICKNESS_ON_ROOM_SIDE` 在默认模式下照旧返回，错误文本也没改。

## 3. 测试证据（Mac 本机，Python 3.14.4）

**新示例 `m1b_flush_faces`。** 客厅 10.0×4.2 m；北边由三段组成：主卧内墙 5.6 m、书房内墙 3.0 m、外墙 1.4 m。门和北窗都用 `from_corner` 定位。

- 7/7 门禁通过。
- 客厅净轮廓是矩形，北边整条在 y=408。W02、W03 朝客厅一侧加厚到 12 cm，有效厚度 18 cm；朝主卧、书房一侧仍是 6 cm。
- 面积：毛面积 79.0576 = 净面积 68.4784 + 墙 10.5792 m²，闭合误差 **0.0**（门槛 0.5%）。墙体与净轮廓重叠 0，未覆盖面积 0。
- 两扇共享门两侧的楼层区间完全相同，墙面距离为客厅 12 / 卧室或书房 6 cm，G5 两侧都识别到门。
- 4 个 `from_corner` 洞口经 V1 `derive()` 反算的净距等于请求值（128 / 64 / 40 / 8 cm）。
- 13 件已发布资产，V1 `compile_scene` ok。
- 指纹 `69d60e8a…53c6`，PYTHONHASHSEED 取 0、1、4242 时都相同。
- 俯视图：`docs/wholehome/m1b/m1b_flush_faces.plan.svg`

**旧失败用例**（three_space 去掉书房）：
- 默认模式：仍然返回 `MIXED_THICKNESS_ON_ROOM_SIDE`。
- 加上 `flush_room_faces`：7/7 门禁通过（含家具），闭合误差 0.0，共享门两侧对齐。

**`from_corner` 往返测试。** three_space 有 6 个洞口、8 个房间侧，每侧东西（或南北）两个内角，共 16 次。每次把 `offset_cm` 换成等价的 `from_corner`：洞口的中心线、`offset_cm` 和各房间本地投影与原来**完全相同**，V1 反算的净距等于请求值。flush 模式下也通过同样的往返测试。

**负向测试**：
- 无效对齐值
- 无法解决的偏心十字交汇：`FLUSH_JUNCTION_UNRESOLVED`；同一户型在默认模式下返回 `MIXED`
- flush 模式下窗切过外侧垂直外墙
- §1.2 表中所有 `from_corner` 错误

**仓库检查：**

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests -p "test_*.py"` | **507/507 OK**（M0.5 基线 483 + M1b 24） |
| `tests.test_wholehome_m05` | 41/41 OK |
| `tests.test_wholehome_m1b` | 24/24 OK |
| `INTERIOR_PARAMETER_REGISTRY_MODE=sharded`：`test_anonymous_mcp_protocol`、`test_agent_first`、`test_upholstery_appearance` | 33 项 OK |
| `tools/review/check_tool_contract.py` | MCP candidate contract matches snapshot：**9 tools** |
| `tests/verify_scene.py` | 退出码 0（`candidate_verified`） |
| `tools/sync.py ownership` | `ownership_violations: 0` |
| `git diff --name-status origin/main...HEAD` | 只有 `A`，且都在 `cloud/wholehome/`、`docs/wholehome/` 和 `tests/test_wholehome_*` 下 |
| 受保护的 V1 路径 diff | 空 |

性能（Mac 本机，仅供参考）：flush 示例几何 + 7 个门禁，中位数 6.7 ms（M0.5 为 4.6 ms，多出的部分主要是 flush 的网格证明）；含家具的 V1 planner + compile 中位数 352 ms。

## 4. 限制

1. **偏心十字交汇会被拒绝，不做近似。** 四个房间交于一点，且两条相交的房间边都是混合边时，一条墙的单个矩形墙体无法同时满足两侧不同的端部延伸，这时返回 `FLUSH_JUNCTION_UNRESOLVED`。要支持这种情况，墙体需要从一个矩形改为多个矩形（`solid_parts`），留给 M1 之后再做。
2. **flush 只往房间一侧加厚**，不移动中心线，也不改变外轮廓和毛面积。如果需要"内墙中心线偏移、墙厚不变"的偏心墙，必须由输入直接给出新的中心线。
3. **`from_corner` 的转角是房间净边的端点。** 混合边上，这个端点可能不在被开洞的那段墙上（例如从客厅东北内角量到 W02 上的门）。换算仍然精确，越界会被拒绝，但文档要求 Agent 明确写出参考房间。
4. M1b 只改变几何。V1 只读到净轮廓和本地洞口偏移，看不到墙的加厚，所以不需要也没有改动 V1。M1 的 Viewer 如果画墙，应读取 `solid_rect_cm` 和 `face_offsets_cm`，不要按 `thickness_cm / 2` 重新推算。
5. `wallgraph.py` 增加约 220 行，Vibe Monitor 给出 S3 结构压力提示。本次没有重构。建议 M1 继续扩展洞口语义之前，先把洞口解析和放置拆成单独的模块。
6. M0.5 的其余限制（大客厅的布局质量、厨卫没有配方、门扇碰撞、`.vercelignore`）不变。

## 5. 复现

```bash
python cloud/wholehome/run_m05.py cloud/wholehome/examples/flush_faces.v0.json --out docs/wholehome/m1b
python cloud/wholehome/run_m05.py cloud/wholehome/examples/three_space.v0.json --out unused --print-fingerprint   # 5b486fe6…22ac
python cloud/wholehome/run_m05.py cloud/wholehome/examples/l_shape.v0.json --out unused --print-fingerprint       # dfc2fde6…cb7b
python -m unittest tests.test_wholehome_m05 tests.test_wholehome_m1b -v
```
