# QA34 模型检查与优化报告（Claude 接管 Codex）

- **Worktree / 分支：** `C:\Users\i95i\.codex\worktrees\qa34-codex-model-fixes\interior`，`win/qa34-codex-model-fixes`
- **基线：** `0bd551b`（PR #28 合并）。
- **Blender：** 5.2.3 LTS，`-b -t 1`。全程持有 `~/.interior-night-blender.lock`，并通过 `INTERIOR_BLENDER_LOCK_PATH` 使用共享锁 `C:\Users\i95i\mcp-workspace\interior\output\.interior_blender.lock`；只在没有其他 Blender 进程时运行。
- **状态：** 所有新 GLB 都只是机器验证的候选，**没有批准、暂存、上传或发布**。Mac Chrome Studio QA 和具名人工视觉审核都没有做。

## 0. 接管时的现场

- Codex 修改了 `bench.py`（未提交），新增了 `tests/blender_qa34_probe.py`，并在 `output\qa34_codex_20261113\` 留下证据。最后一次写入是 00:25。
- 接管时没有运行中的 Blender；Codex 应用仍在运行，但没有写入本目录。两个锁文件都处于空闲状态。
- Night Factory 00:30 的任务在 00:30:47 结束。本轮 Blender 只在锁空闲时运行（01:01–01:29，01:28 再运行一次探针）。
- 发现一个问题：本 Codex worktree 中，`workflow.py` 默认把 Blender 锁放在 worktree 自己的 `output\` 下。只有设置 `INTERIOR_BLENDER_LOCK_PATH` 后才与 Night Factory 共用同一把锁。本轮已设置。

## 1. 结论

| Form | 最终状态 | 源码修改 | 原始 SHA | 新 GLB（Run ID / SHA-256） |
|---|---|---|---|---|
| bench/entry | **FIXED** | `bench.py`（Codex 编写，Claude 复核） | `bf9f261a…f850396` | `qa34-codex-20261113-bench-wood-01` `f603a0fae129bbe47ec95214fc807ab37267e914344ea6c06cf6796de736d8f3`；`qa34-claude-20261113-bench-fabric-01` `f93f58df82ab59eb3b55038c33fb4e3ee2ea88c3336da553d101e4ce974f9612` |
| candle/tealight | **FIXED** | `_decor.py`（共享 `vessel_profile`） | `19658634…a4274af` | `qa34-claude-20261113-candle-tealight-01` `79e6719c480b51c0a72d740832bd1600d9674cc3f80251410887df88dc3f4fde` |
| curtain/straight | **FIXED** | `curtain.py`、`gltf_materials.py` | `7e440914…6b7cc4789bfa55` | `qa34-claude-20261113-curtain-straight-01` `acbb4a025dd2cdcb832a7b6721f68bd2305b0034eb7283dfe0fd3547d7459998`；min `fa01e39d8458738f3d5ba491ac924c8cb960d1b08655b717f71fe68638c68803`；max `107331bc2e0a6445d69b9cdf59cff378de8758c28296329ff47a0702fb6e7f01` |
| floor_mat/door | **BLOCKED**（等待 ChatGPT 决定产品语义和包边材质） | 无（几何刻意不改） | `f6a1f22f…dc63100` | 仅共享材质修复后的复验候选：`qa34-claude-20261113-floor-mat-door-01` `39062611b5ae2c3734d6a7e61bcb9718a3de11fc7820938fb3a2002fc39ec421` |

完整原始 SHA 见 `baseline.json`。

Codex 的 `qa34-codex-20261113-bench-fabric-01`（`46100031…`）组件修复有效，但带有白色满强度 sheen（见 §3），因此由 Claude 的软包版本取代。原文件保留，没有覆盖。

## 2. 各模型详情

### 2.1 bench/entry — FIXED

- **问题：** `component_rules.stretch_zone` 同时列出 `seat_panel` 和 `seat_cushion`，但每次构建只会生成其中一个（木面 → `seat_panel`，软包 → `seat_cushion`），所以每个 GLB 都引用了一个不存在的部件。
- **复核方式：** 没有重新生成 Codex 的 GLB，而是独立复核：
  - 重新计算两个 GLB 的 SHA，与 `progress.json` 一致；
  - 解析 GLB 节点，所有组件引用都存在；
  - 宽 160 cm 时 `center_support_*` 存在；
  - 复导、材质保真均通过；
  - `bench.py` 的 sha256 `2f09bbb1…` 与 Codex 在 `source_provenance.json` 中记录的一致，`source.patch` 与提交 `6274a87` 的 diff 逐行一致。
- **参数测试：** Codex 在 Blender 中测试了宽度 90 / 129.9 / 130 / 160 与全部 5 种坐面材质（20 例）。腿截面保持不变，宽度达到 130 cm 时出现中间支撑，非法输入全部拒绝，越界值按设计夹取。
- **材质：** 软包版本重建后，sheen 从 (1,1,1) 变为 (0.2,0.2,0.2)。对比图：`before_after/bench_before_after.jpg`。

### 2.2 candle/tealight — FIXED

- **问题确认：** 不能只凭警告数量判断，所以先定位了位置。
  - 192 处警告全部在 votive 上，位于同一圈（64 段 × 3 个角）：r=2.666 cm，z=0.971 cm。
  - 按基线参数计算 `vessel_profile` 的截面：内壁降到 z=0.971 后，又回升到圆角起点 z=1.000（`floor_t + .3`）。这形成一个 0.29 mm 的反折薄片。
  - votive 本身是闭合、朝向一致的实体（体积为正，没有开放边），所以这不是整体法线翻转，而是这一圈局部折叠。
- **视觉影响（实际存在）：** 修复前，玻璃内底有一圈明显的深色带；修复后消失（`before_after/candle_before_after.jpg`）。
- **修改：** 内壁点在 `floor_t + .3` 及以下时停止。没有点落在 (floor_t+.2, floor_t+.3] 区间的截面不受影响。
- **结果：** 新 GLB 反向角法线 192 → 0，开放边、非流形、退化三角均为 0，复导和材质保真通过。
- **参数：** 15/15 合法用例。votive 的直径 5.5–10、高度 4–11 的最小/中/最大值，以及玻璃、陶瓷、无 votive，反向法线都是 0；非法输入 17/17 被拒绝。

### 2.3 curtain/straight — FIXED

逐项检查结果：

| 项目 | 结论 |
|---|---|
| 褶皱 | 物理上一致（展开布长守恒；fullness 2、拉开 40% 时褶深、侧壁陡）。**不是缺陷，未修改。** |
| 4 处法线警告 | 位于 3 mm 布厚边缘的下摆（dot −0.003…−0.034，略超过 90°），不可见。**不修改。** |
| 布厚与光照 | 3 mm Solidify 加卷边下摆，光照正常。 |
| **接缝（确认的缺陷）** | 盒投影 UV 在每个褶的侧壁切换投影轴，每道褶都有一条贴图接缝（`before/reimport_detail_1.png`）。 |

- **修改：**
  - `curtain.py` 为布面生成展开 UV `authored_m`（u = 沿幅宽的弧长，v = 高度，单位 m）；
  - `box_uv()` 如果发现生成器提供的这一 UV 层就使用它，否则行为不变。
- **结果：** 默认参数、最小尺寸（80×120，单幅，velvet_rust）和最大尺寸（400×300，linen_sheer）三个构建都通过。纹理跨褶连续。
- **参数：** 33/33 合法用例（宽、高、fullness、open、projection、seed 的最小/中/最大值，以及全部枚举），每个用例的布面都带有 `authored_m`；非法输入 37/37 被拒绝。
- **未解决：** 布料织纹在近距离看起来像规则点阵。这是所有布料共用的烘焙纹素密度问题，不是窗帘几何问题。

### 2.4 floor_mat/door — BLOCKED（语义需要 ChatGPT 决定）

- **产品判定：纺织型门垫，带一体织造的刮泥肋条。** 依据：
  - `pile` 枚举只有纺织材料；
  - 肋条 `scraper_ridge_*` 使用 pile 材质；
  - 有凹陷的 `fiber_field`、`non_slip_backing`；
  - 总厚度 1.655 cm；
  - 元数据描述为 "thin entrance mat … inset fiber surface … scraper ribs"。

  它不是硬质刮泥格栅，因此不建议拆成两种形态由同一个 Form 承担。
- **“看起来像格栅”的原因：**
  1. **导出缺陷（已修复）：** 白色满强度 sheen 把 `fabric_ink` 深色绒面漂白。同一相机和光照下，绒面的平均 RGB 从 (182,188,193) 变为 (149,161,173)。
  2. **合同问题：** 包边枚举 `edge` 只有 `dark_wood`、`metal_dark`、`walnut`，读起来像木或金属框。
- **几何：** 未修改。参数 20/20 合法用例，包围盒等于宽 × 深；非法输入 25/25 被拒绝。
- **待 ChatGPT 决定：** 包边改为橡胶、PVC 或织带语义，或者另建硬质格栅 Form。详见 `handoff_to_chatgpt.md`。

## 3. 共享根因修复：glTF sheen

Blender 的 glTF 导出器用 Sheen Tint（白色）写 `sheenColorFactor`，并丢弃了 Sheen Weight（布料设为 0.12–0.2）。因此此前**所有布料 GLB 都带白色满强度 sheen**，深色布料在掠射角下会被漂白。

修复：导出前把权重乘入色调（`_fold_sheen_weight`）。新 GLB 的 linen_oat、fabric_ink、linen_sheer 的 sheen 都是 (0.2,0.2,0.2)。旧 GLB 只有在重建后才会变化，SHA 不会被覆盖。

## 4. 测试

| 测试 | 结果 |
|---|---|
| 新增 `tests/test_vessel_profile.py`（无需 Blender） | 3/3 通过；撤掉修复后有 2 项失败 |
| 新增 `tests/blender_qa34_claude_probe.py`（Blender） | 68/68 合法用例，79/79 非法输入被拒绝 → `claude_parameter_tests.json`。第一次运行时探针自身的过滤条件漏掉了单幅窗帘的部件名 `panel`，保留为 `claude_parameter_tests.v1_probe_filter_bug.json`，修正后重跑通过 |
| `python -m unittest discover -s tests` | 171 项，15 个错误，均不是模型问题（见下） |

全量测试 15 个错误的分类：

| 数量 | 测试 | 原因 | 性质 |
|---|---|---|---|
| 8 | `test_s0_s2_contract`（7）、`test_s1_prioritize`（1） | 签收快照固定了 `0bd551b` 的 items tree OID `2551616…`；任何生成器修改（包括 Codex 的 bench 修复）都会触发。本分支为 `b864319…` | 需要 ChatGPT 重新生成并签收快照（已交接） |
| 6 | 无法导入的测试模块 | 本机 Python 缺少 `fastapi` / `psycopg` | 环境问题 |
| 1 | `test_design_learning` | 同上，缺少 `psycopg` | 环境问题 |

Codex 之前的 Windows 回归失败原因：它把 `TMP` 指向 `output\…\tmp`，沙箱中临时目录无法写入或删除（WinError 5 / 3）。使用正常的用户临时目录后不再出现。

## 5. 未完成 / 后续

- **Studio QA：** 新 SHA 的 Mac Chrome Studio QA 尚未执行；具名人工视觉审核尚未执行。
- **floor_mat：** 等待 ChatGPT 的语义决定。
- **布料织纹：** 近距离呈规则点阵（共享材质烘焙密度问题）。
- **其他 vessel 模型：** vase、plant、tableware、flowers 中受 `vessel_profile` 修复影响的参数组合需要重建并复验，旧 SHA 不受影响。
- **S0 快照：** S0 运行时快照与签收回执需要由 ChatGPT 对齐。

## 6. 文件

| 文件 | 内容 |
|---|---|
| `qa_results.json` | 每个模型的状态、SHA、参数、组件、拓扑、sheen |
| `parameter_tests.json` | Codex 的 bench 用例 + `claude_probe` 摘要；完整结果见 `claude_parameter_tests.json` |
| `component_audit.json` | Codex 原有记录 + `claude_after` |
| `material_audit.json` | 材质审计 |
| `handoff_to_chatgpt.md` | 交给 ChatGPT 的事项 |
| `before_after/*_before_after.jpg` 及各 `after_*` 目录 | 修改前后对比图与原始渲染 |
| `claude_run.py`、`claude_collect.py`、`claude_run.log`、`claude_probe*.log` | 可复现的运行脚本与日志 |
