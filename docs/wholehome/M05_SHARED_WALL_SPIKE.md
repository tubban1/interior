# Interior V2 — M0.5 共享墙技术验证（实施记录，待独立审核）

- 状态：**实现与机器测试完成，等待独立审核者 GO / NO-GO**（实现者不自审通过）
- 基线：GitHub `main` 6b32c8a；分支 `mac/wholehome-m05-wallgraph`
- 实施者：Claude（Mac，独立工作树）。未启动 Blender，未迁移数据库，未创建 Vercel 项目，未部署。

## 1. 交付物

| 内容 | 路径 |
|---|---|
| 直角几何（精确网格面积、内偏移、简单多边形） | `cloud/wholehome/geometry.py` |
| WallGraph 数据模型与房间投影 | `cloud/wholehome/wallgraph.py` |
| 调用未修改的 V1 planner + `engine.compile_scene` | `cloud/wholehome/furnish.py` |
| 9 项门禁中的 7 项几何/家具门禁 | `cloud/wholehome/validator.py` |
| 俯视 SVG（只用计算结果绘制） | `cloud/wholehome/svg.py` |
| 命令行 | `cloud/wholehome/run_m05.py` |
| 三空间测试户型 / L 形副例 | `cloud/wholehome/examples/*.v0.json` |
| 编译后的房间与家具数据 | `docs/wholehome/m05/m05_three_space.result.json` |
| 全屋俯视图 | `docs/wholehome/m05/m05_three_space.plan.svg` |
| 自动化测试（41 项） | `tests/test_wholehome_m05.py` |

复现：

```bash
python cloud/wholehome/run_m05.py cloud/wholehome/examples/three_space.v0.json --out docs/wholehome/m05
python -m unittest tests.test_wholehome_m05 -v
```

## 2. WallGraph 数据模型（`interior.wholehome.wallgraph.v0`）

- **输入** `interior.wholehome.floor.v0`：每个空间给出墙**中心线**多边形（cm，+x 东，+y 北），以及外墙、内墙厚度和洞口。洞口用 `between:[空间, 空间|exterior]` 加可选 `side`，或用 `wall` 指定；`offset_cm` 从墙的起点（西端或南端）沿中心线量。
- **墙 = 极大直线段，且左右两侧的空间对不变。** 相邻空间的共用边只生成**一个** interior 墙实体，无共用的边生成 exterior 墙。墙记录 `start_node/end_node`、`thickness_cm`、`left/right`、`spaces`、`solid_rect_cm`（端部延伸到交汇处最厚墙的墙面）和 `openings`。
- **房间净轮廓**：中心线多边形的每条边向内偏移该边墙厚的一半。`side_walls[i]` 记录净边 i 对应 V1 的 `wall_<i>`，以及它来自哪些图墙。
- **投影到 V1**：矩形房间用 `rect` 外壳，原点取中心；其他直角多边形用 V1 的 `polygon` 外壳（边长加 ±90° 转角）。洞口按每个相邻房间分别投影成本地的 `wall_X + offset_cm`。V1 的 `derive()` 输出会被反向平移回楼层坐标，与图数据逐项核对。

## 3. 核心验收门禁（三空间户型实测）

户型：客厅 10.0×4.2 m，主卧 5.6×3.8 m，书房 4.4×3.8 m（中心线）。外墙 24 cm，内墙 12 cm，层高 280 cm。

| 门禁 | 结果 | 实测证据 |
|---|---|---|
| 共享墙 | **通过** | 10 个墙实体，其中 3 个 interior（W02 客厅|主卧，W03 客厅|书房，W08 主卧|书房）。按房间各画各的会有 12 段。每对相邻空间的共用长度 = 对应墙长，重叠或重复的墙实体 0 个。 |
| 墙厚 | **通过** | 墙体与净面积重叠 0 cm²。6 个洞口都由 V1 `derive()` 反推回楼层坐标：区间与中心线一致，离墙中心线正好半个墙厚。共享门两侧墙面相距正好一个墙厚（12 cm）。 |
| 房间几何 | **通过** | 净面积之间重叠 0，未覆盖缝隙 0。构建阶段会拒绝重叠、封闭空洞、小于 60 cm 的近距缝隙和脱离的空间。 |
| 面积 | **通过** | 建筑总面积 84.3776 m² = 净面积 74.1320 + 墙体 10.2456，闭合误差 **0.0**（门槛 0.5%）。客厅 39.24、主卧 19.62、书房 15.28 m²。 |
| 门洞 | **通过** | 两扇共享门（door_bedroom、door_study）在两侧 V1 房间里都识别为 door，本地墙和偏移量都对得上。 |
| 通道 | **通过** | 从 door_entry 出发，3 个空间都能到达。5 个门侧 75 cm 净空区：V1 没有报 `DOOR_BLOCKED`，楼层坐标下的独立相交检查也是 0。 |
| 家具 | **通过** | 3 个房间共 13 件，全部来自已发布资产（`asset_id` 加 https `glb_url`），V1 `compile_scene` 校验 ok。家具占地在楼层坐标下复核，都在净轮廓内。 |
| 确定性 | **通过** | 同一进程重复运行结果逐字节相同。三个独立进程（`PYTHONHASHSEED` 0/1/4242）的结果 sha256 都是 `5b486fe6…22ac`（r2；r1 为 `0874302a…779c`）。 |
| V1 隔离 | **通过** | 见 §5。 |

**9/9 通过。** 共 13 件家具（含 asset_id）：
- 主卧：bed/platform、chest_of_drawers/tall、cabinet/nightstand、wardrobe/sliding
- 客厅：sofa/three_seat、armchair/wood_frame、coffee_table/round、cabinet/tv_console、plant/floor_pot
- 书房：desk/with_drawers、chair/upholstered、shelf/bookcase、storage_organizer/compartments

副例 L 形户型：客厅投影成 V1 `polygon` 外壳，同一对房间之间有两段独立的墙。全部门禁通过，指纹 `dfc2fde6…cb7b`（r2）。

## 4. 失败用例（均有自动化测试，返回结构化错误码）

| 场景 | 返回 |
|---|---|
| 门宽 60 cm | `DOOR_TOO_NARROW`（下限 75 cm），status=invalid |
| 删掉书房门 | G6 失败：`UNREACHABLE_SPACE: study` |
| 房间脱离户型 | `DETACHED_SPACE` |
| 门开在两个不相邻的空间之间 | `NO_SHARED_WALL` |
| 入口不是外墙上的门 | `NO_ENTRANCE` |
| 零长墙段 | `INVALID_WALL_SEGMENT` |
| 斜墙 | status=**unsupported**，`NON_RECTILINEAR_UNSUPPORTED`，不输出图，也不做静默近似 |
| 自交边界 | `SELF_INTERSECTING_BOUNDARY` |
| 空间重叠 | `SPACE_OVERLAP` |
| 近距缝隙（20 cm） | `ABNORMAL_GAP` |
| 封闭空洞 | `ENCLOSED_GAP` |
| 同一条房间边上墙厚不一 | `MIXED_THICKNESS_ON_ROOM_SIDE` |
| 不存在的墙 / 洞口超出墙长 | `UNKNOWN_WALL` / `OPENING_OUTSIDE_WALL` |
| 门伸进转角墙体 | `OPENING_INTO_WALL_JUNCTION` |
| 窗开在内墙上 | `WINDOW_ON_INTERIOR_WALL` |
| 洞口互相重叠 | `OPENINGS_OVERLAP` |
| 面积约束 | `AREA_CONSTRAINT_UNMET`（status=needs_input）/ `_CONFLICT`（min > max）/ `_INFEASIBLE`（下限总和超过可用净面积） |
| 家具挡门（合成数据） | `DOOR_CLEARANCE_BLOCKED`（独立检查，不依赖 planner） |

## 5. V1 未受影响的证据

- `git diff --name-status origin/main`：**只有新增文件**，见 §1，没有修改或删除任何文件。
- 受保护路径的 diff 为空：`cloud/anonymous_mcp.py`、`agent_service.py`、`store.py`、`engine.py`、`layout_planner.py`、`cloud/interior_engine/`、`cloud/public/`、`cloud/ui/`、`docs/contracts/`。
- `tools/review/check_tool_contract.py`：MCP candidate contract matches snapshot, **9 tools**（基线和分支相同）。
- 全量单测：基线 442/442 OK；分支 **483/483 OK**（r2，M0.5 测试 41 项）。
- CI 的 sharded 步骤（`test_anonymous_mcp_protocol`、`test_agent_first`、`test_upholstery_appearance`）OK。`tests/verify_scene.py` 退出码 0。
- **V1 行为快照**：7 种房间各在有门和无门两种条件下运行（共 14 个用例），每个用例跑 V1 planner 再跑 `compile_scene`。基线和分支的输出完全相同，汇总 sha `ad634de5…56aa`。
- 测试断言 `cloud/`、`mcp/`、`web/` 下没有任何 V1 文件引用 `wholehome`。
- `tools/sync.py layout` 和 `ownership` 都通过。

## 6. 性能（Mac 本机，Python 3.14，不代表 Vercel 的数字）

- 几何加 7 个门禁（不含家具）：中位数 **4.6 ms**
- 含 3 个房间的 V1 planner 和 compile：中位数 **330 ms**

## 7. 已发现的技术限制

1. **墙厚只能按边统一。** 同一条直线房间边上不能同时有内墙和外墙（例如客厅北边一半贴主卧、一半是外墙），否则净轮廓会出现 6 cm 的台阶，而 V1 polygon 要求边长 ≥ 20 cm。目前返回 `MIXED_THICKNESS_ON_ROOM_SIDE`。M1 需要加"墙面对齐"规则（内墙与外墙内皮齐平），或者让 V1 吸收小台阶。
2. **大客厅的布局质量一般。** V1 `living` 配方在 9.8 m 进深的客厅里能编译通过，但电视柜和沙发离得较远，不符合常识。这不是几何门禁的问题，但说明 M2 需要按功能分区（`living_dining` 分区或 V2 分区配方）。
3. **洞口定位依赖派生的墙 ID 或 side。** 目前用 `between` + `side` + 沿中心线的偏移量，Agent 还不能用"离内角多少 cm"直接下单。M1 应补上面向用户的尺寸语义（墙面净距）。
4. 一个空间最多 26 条 V1 墙，V1 polygon 最多 20 条边，单房间最多 40 件家具，这些都沿用 V1 上限。厨房、卫生间、玄关、走廊没有配方，落到 multi_use 且不放家具（按 C 决策在 M3 前核查资产）。
5. 门只做 75 cm 净空和图连通检查，没有做门扇开启方向与家具的碰撞。俯视图里的开启弧线只是示意。
6. 新代码位于 `cloud/` 下，会随 Vercel 部署包一起上传。它没有被任何代码 import，不改变运行行为，但 M1 建议加 `.vercelignore` 或改成独立包，并在 CI 里设置路径白名单。

## 8. 对 M1 / M2 的结论

- **M1 可以按原计划进入，前提是独立审核给出 GO**，另加两项小任务：墙面对齐规则（约 0.5–1 天）和洞口净距语义（约 0.5 天）。数据表与存储方案（`projects` / `project_revisions`）不受本次结果影响。
- **M2 需要小幅修订**：把"大空间分区配方"列为 M2 的必做项，不要等到 M3。
- **工期**：M0.5 实际用了约 0.5 个工程日（含测试和证据），低于 2–3 天的预算，原因是 V1 引擎可以原样复用，无需改动。总工期估算 31–45 个工程日不变；M1 预算加 1–1.5 天以覆盖上面两项。

## 9. 复审修订 r2（回应 ChatGPT 独立审核，REVISE @ e4c931e）

不改动 WallGraph 架构，只修两处通行验证的漏洞。

**BLOCKER 1：比 75 cm 窄的可通行洞口能通过检查。**
- 新增 `wallgraph.PASSABLE_TYPES = (door, arch, french_window)`，validator 直接引用它，不再各写一份列表。
- 以下检查现在对所有可通行类型统一生效：最小净宽 75 cm（非门类型报 `PASSAGE_TOO_NARROW`）、门槛高度为 0（`PASSAGE_SILL`）、G5 两侧识别、G6 连通性和净空区检查。

**r2 实测发现的 V1 盲区。** V1 的 `scene_checks` 只给 `door` 保留 75 cm 净空，`french_window` 只保留 55 cm，`arch` 完全不保留。所以把门改成 arch 后，V1 planner 会把五斗柜放进 arch 的净空区，新的独立检查当场拦下了这种情况。V1 不能改，所以修在投影层：可通行洞口一律以 `door` 类型投影进 V1（`local[room].v1_type`），WallGraph 里仍保留真实类型。M1 的 Viewer 需要按图里的真实类型画 arch 和落地窗，不能按 V1 类型画。

**BLOCKER 2：家具只要把关系写成 `attach_to` 就能绕过门侧净空检查。**
- G6 改为只看**物理占用**：家具在楼层坐标里的占地与净空区相交，且竖向范围 `z_range_cm` 落在 0 到洞口高度之间，就算阻挡。不再参考挂载方式或关系名。
- 缺少高度数据的对象按全高处理（保守）。
- `furnish` 会从 V1 的 `bbox_cm` 记录每件家具的 `z_range_cm`。

**新增的逆向回归测试（12 项）：**
- 50 cm 宽的 arch、60 cm 宽的落地窗入口、门槛 30 cm 的 arch：都被拒绝。
- 90 cm 宽的 arch：全部通过，两侧都能识别，也都有净空区。
- 关闭投影修复时，G6 能独立拦下 V1 的盲区。
- `attach_to` 和 `wall` 关系的落地家具、低位壁挂物、没有高度数据的对象：都算阻挡。
- 净空区上方超过门高的壁挂物：不阻挡。
- arch 的净空区同样受检查。
- 真实家具都带有竖向范围。

**r2 验证结果：**
- M0.5 测试 41/41 通过，全量测试 483/483 OK。
- CI 的 sharded 子集 OK，9 工具合同快照一致，`verify_scene` 通过，ownership 检查通过。
- V1 行为快照与 main 完全相同（`ad634de5…56aa`）。
- 指纹在 PYTHONHASHSEED 0/1/4242 下都是 `5b486fe6…22ac`。
