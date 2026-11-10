请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task20：合并、打通 MCP 出图导出、修测试和求解器（完成路线图 A5–A7）。task18（MCP 服务层）和 task19（视觉修复）已经提交到分支 `catalog-baseline`（提交 f5787c4）。**这一步只有你一个任务在跑，可以修改共享文件**，但不切换分支、不做 git commit（由 Claude 审核后提交）。

## 先阅读

- README.md、docs\ARCHITECTURE.md、docs\ROADMAP.md（A5–A7 验收标准）、docs\STRUCTURE.md、docs\LESSONS.md
- prompts\wrapup-common.md（防 OWL 超时：先写报告草稿、Blender 后台运行写日志、超时先看磁盘）
- output\task18\report.md（第 6、7、8 节：阻塞原因和需要合并的改动）
- output\task19\report.md（第 5、8、10、11 节：求解器偏差、卡座容客数、首帧耗时）
- 代码：`mcp\interior_mcp\core.py`、`mcp\interior_mcp\server.py`、`mcp\run_server.py`、`tools\scene_cli.py`、`interior_engine\scene\source.py`、`interior_engine\solver\relations.py`、`interior_engine\validate\scene_checks.py`、`tests\verify_scene.py`、`tests\verify_mcp.py`

## Claude 复核时发现的问题（必须修）

1. **`tests\verify_scene.py` 现在是坏的**：用系统 Python 直接跑，8 个场景只过 5 个，然后在打印失败时崩溃（第 58 行 `KeyError: 'codes'`）。原因：
   - 它通过 `interior_engine\scene\source.py` 的 `cached_models()` 去 `output\task16\items`、`output\task15\items` 找物件尺寸；新的 banquette 和改过参数的物件不在这些缓存里，就判失败。
   - 失败分支返回的字典没有 `codes` 字段，打印时崩溃。
   - task19 报告里的“8/8 通过”是用它自己的包装脚本（加了 `output\task19\items` 缓存目录）跑出来的。
2. **`tests\verify_mcp.py` 不能重复运行**：它复用 `output\mcp\test_runs\run_0N\`，不清空，第二次运行时 `create_space` 返回 `SPACE_EXISTS`，三轮全部断言失败；**而且失败时退出码仍然是 0**。（Claude 已把旧目录改名为 `output\mcp\test_runs_task18\` 保留。）
3. **`01_l_living_tea` 用 `distance_cm=0` 凑距离**：求解器对旋转 270° 的 L 型沙发计算 “front” 方向的包围盒前沿时有偏差，task19 只好把 45 改成 0 才得到实际 50 cm 间距。

## 要做的事

### 一、测试不再依赖 output\ 里的临时缓存

- 设计一个稳定的物件元数据来源，供纯 Python 求解、校验和测试使用。建议：
  - 一个确定性的元数据缓存目录，位置可配置（默认 `output\cache\items\`），`scene_cli.py`、MCP 服务器、测试都用同一个；
  - 再加一份**提交进仓库**的测试固定数据 `tests\fixtures\item_metadata\`（8 个场景和 7 个错误场景用到的所有物件的 item.json 元数据，只要尺寸、mount、support_surfaces 等，不要 glb），由一个脚本 `tools\build_test_fixtures.py` 在 Blender 里生成，生成过程确定性。
  - `cached_models()` 按顺序查：调用者给的目录 → 默认缓存目录 → 测试固定数据；缺失时返回结构化的 `MEASUREMENT_REQUIRED`，包含缺哪些物件。
- 修 `verify_scene.py` 的崩溃，失败时退出码非 0。
- 用系统 Python 直接跑 `python tests\verify_scene.py`（不要包装脚本），8/8 合法、7/7 非法、稳定性 3/3。

### 二、修求解器的旋转前沿偏差

- 在 `interior_engine\solver\relations.py` 里修正 `relative_to + side` 对旋转物件（90°、180°、270°）的前/后/左/右包围盒计算。
- 加测试：一个沙发在 4 个朝向下，`front` + `distance_cm=45` 的茶几，实际前沿间距都是 45 cm（误差 < 1 cm）。
- 把 `01_l_living_tea` 的 `distance_cm` 改回合理值（45），确认实际间距约 45 cm。
- 改了求解器，8 个场景的坐标可能会变：逐个说明哪些物件变了、为什么，重新做 3 次确定性。

### 三、卡座计入餐位

- `interior_engine\validate\scene_checks.py`：banquette 按座面长度计算座位数（例如每 55–60 cm 一个座位，参数化），和 chair / armchair 一起计入餐位。`04_narrow_dining_dinner4` 不应再报 `DINING_CAPACITY_SHORTFALL`（如果真的不够就保留）。
- `02_bay_bedroom_dinner4`：卧室四人餐本身不合理。改成合理的场景描述（例如“两人在凸窗边用餐”），或者保留并在场景里写明 `intent` 只是部分满足；二选一，写清楚理由。

### 四、打通 MCP 的 preview 和 export

- 去掉 `core.py` 里的 `SCENE_CLI_OUTPUT_CONFLICT` 保护，调用 `scene_cli.py` 时传 `--dest` 和 `--cache-dir`，都在 MCP 数据目录下。
- **查清 `preview_item` 卡 180 秒的原因**。线索：`_run_blender` 用 `subprocess.Popen` 启动 Blender 时没有设置 `stdin`，子进程会继承 MCP 服务器的 stdin——而 stdio 模式下那正是 MCP 的 JSON-RPC 管道，Blender 可能在读它或者被它卡住。先试 `stdin=subprocess.DEVNULL`（Windows 上再加 `creationflags=subprocess.CREATE_NO_WINDOW`），再检查 `blender_lock()` 是否会被残留的锁卡住。用日志和计时证明修好了。
- `preview` 支持 `quality=preview|eevee`；记录两种的耗时（Blender 冷启动、首帧 shader 编译要分开记）。
- 如果单次调用超过 10 秒做不到，考虑并实现一个办法，例如：常驻一个 Blender 工作进程复用（避免每次冷启动和 shader 编译），或者先返回 Workbench 快速预览、EEVEE 图异步生成。写清楚选择和实测结果。

### 五、修 verify_mcp.py 并完成 A5–A7 验收

- 每轮用全新的临时工作目录（跑完可保留在 `output\task20\mcp_runs\` 便于检查），失败时退出码非 0。
- 完整流程：`get_catalog` → `create_space` → `create_scene` → `preview` → `add_item` → `edit_item` → `remove_item` → `validate` → `preview` → `export`。
- **A5**：连续改 3 次，每次只有被改的那件变化。
- **A6**：导出的 glb 用 Blender 重新导入，每件物品是独立对象，名字等于场景 id。
- **A7**：完整流程跑 3 次，每一步规范化后的 json 和最终 glb 的 sha256 一致；记录 preview 耗时。
- `preview_item` 也要在测试里实际出图一次。

### 六、回归和文档

- 全部测试用系统 Python 或 Blender 直接跑一遍：`verify_space.py`、`verify_scene.py`、`verify_mcp.py`、`verify_mcp_persistence.py`、`verify_lighting.py`，以及 `tests\` 下其他 verify 脚本；结果列表。
- 31 个品类（含 banquette）默认形态生成回归 + 确定性抽查 5 个。
- 8 个场景各 3 次确定性。
- 更新 `docs\STRUCTURE.md`（mcp\、缓存目录、测试固定数据）、`docs\ROADMAP.md`（A5–A7 状态）、`docs\LESSONS.md`（stdin 继承、测试依赖 output\ 的教训）、`mcp\README.md`（最终启动方式和 Claude Code / Claude Desktop 配置示例）。

## 规则

- Blender：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b`，`-t 1`，同一时间只开一个 Blender 进程；只用 Workbench / EEVEE，不用 Cycles。
- 不下载外部资源；不改 `reference\` 和原型文件夹；不 commit、不切分支、不 checkout / reset / stash。
- 不追求视觉提升（视觉留给之后的 B4 装饰层）。

## 汇报 `output\task20\report.md`

- 每项改了哪些文件、为什么；
- 元数据缓存和测试固定数据的设计；
- 求解器修复前后对比（4 个朝向的测试结果、8 个场景坐标变化说明）；
- `preview_item` 卡住的真正原因和修法；preview 耗时表；
- A5、A6、A7 验收结果（日志路径、关键返回值）；
- 全部测试的结果列表；回归和确定性；
- 没做到的事；下一步建议。

完成后告诉我 report.md 的路径和启动 MCP 服务器的命令。如实汇报，做不到就写做不到。
