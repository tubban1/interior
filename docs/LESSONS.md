# 原型测试结论（2026-11-09）

原型在 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`，由 ChatGPT 通过 OWL LAB 指挥 Blender 完成。各轮报告在 `reference/prototype-notes/`。

## 已验证可行

- **参数化模型 + 锚点关系 + 引擎校验**（第 1 轮）：agent 不给坐标，引擎能摆好并在冲突时自动调整、说明原因。
- **多组件 × 多空间组合**（第 2 轮）：18 个组合几何全部合理。
- **空间作为参数 item**（第 3 轮）：4 段文字描述 → Space 参数 → 空间，忠实度 4–5 分；形态族让同一意图在不同空间里结果不同。
- **房间功能 + 分区**（第 4 轮）：尊重房间功能 8/8，跨空间差异合理 8/8；意图和房间功能冲突时诚实标出"部分满足"。
- **引擎 v1**：同输入 3 次运行完全一致，Workbench 预览中位 0.14 秒。

## 发现的问题和教训

- 只有尺寸和颜色的变化是不够的，差异来自**形态**：空间形状和物品形态都要多样。
- 镜头只框家具会看不出空间大小；只框房间家具又太小。需要全景 + 近景两个机位。
- "傍晚"必须整体变暗，让灯成为光源，否则氛围出不来。
- 依附关系（地毯跟随主家具、摆件放在台面上）必须由引擎负责。
- 缺少房间功能时，卧室里会出现餐桌；缺少分区时，L 型的伸出区不会被利用。
- **画面好看度一直卡在 33–50%**：逻辑问题解决后，瓶颈是模型精细度、材质和装饰细节。
- **原型的输出是合并好的整个场景**，没有单独的模型文件，也不能单独修改一件物品。这和项目目标不符，新项目从一开始就要以单个模型为基本单位。
- 每轮都由 ChatGPT 现场写代码，代码风格不稳定。正式项目要固定代码结构，agent 只调用工具。
- Cycles 在这台 CPU 上每张 1–7 分钟；日常验证用 Workbench 或 EEVEE，Cycles 只用于最终图。

## Interior task11–15 工程教训（2026-11-10）

- OWL LAB/MCP 传输超时不代表 Blender 后台实际失败。**先写 `output/<task>/report.md` 草稿**，Blender 只用 `-b -t 1` 后台串行运行、写逐项进度日志和 stdout/stderr；连接超时先读磁盘及进程再决定是否重试，不可盲目重复启动。
- EEVEE 的镜面与玻璃必须布置**相机可见、可反射的实际参照物**；纯色影棚或屏外色块不足以证明反射、折射真实可用。技术生成通过不等于 B1 视觉 4/5 达标。
- GLB 导出保留 `export_apply=True`：要实际导出倒角与厚度修改器。当前无烘焙贴图时使用 `export_texcoords=False`，解决约 3e-8 至 6e-8 的 UV 漂移导致的 GLB SHA-256 非确定性；将来添加贴图时必须重新设计可复现 UV 与外部查看器验收。
- 并行 task12 材质、task13 空间、task14 几何的**文件归属 + 独立 output 目录 + 单 Blender 进程**边界有效；跨任务改动留给 task15 单独合并，避免相互覆盖。
- Space 的几何派生和参数校验应运行在纯 Python 层，Blender 仅用于建模/预览；A4 求解器不得依赖 `bpy`。

## Interior task20 MCP / 回归教训（2026-11-10）

- **stdio 子进程不得继承控制管道**：MCP 服务器的 stdin 是 JSON-RPC 通道，把 Blender 子进程交给默认 `Popen` 继承可能出现等待/阻塞；需要显式 `stdin=subprocess.DEVNULL`、Windows 用 `CREATE_NO_WINDOW`，且 stdout/stderr 记录到专用文件。旧版 `preview_item` 连续 3 次 180 s 超时，改后真实 MCP 单件预览 2.861 s；不过缺少隔离式阻塞诊断，不能百分之百证明 stdin 是唯一原因。配合进程锁、防重复启动及进度日志确认实际成功。
- **测试不得依赖 `output/task15`、`output/task16` 或某轮临时缓存**：纯 Python 校验缺失实测元数据会出现假失败甚至 KeyError。建立可配置默认 `output/cache/items` 和可提交的 `tests/fixtures/item_metadata`，优先顺序为调用者指定目录 → 默认缓存 → fixture，缺精确尺寸时结构化返回 `MEASUREMENT_REQUIRED`，而非生成猜测 bbox。此次 Blender 生成 21 组 JSON fixtures 后系统 Python 验证 8/8 合法、7/7 非法、3/3 稳定。
- **可重复回归要隔离文件系统状态和 Blender 数据块状态**：MCP 3 轮每轮独立新目录、失败非零退出，规范化 JSON 和 GLB 的三轮 SHA 一致。连续在同一个 Blender 进程里只删除物体、但不清理材质/mesh datablock 时 5 组 GLB 哈希全部漂移；每次回归导出前 `read_factory_settings(use_empty=True)` 后 5/5 确定性通过。
- **关系求解要投影到真正的世界方向**：旋转 90/180/270° 后不应继续用未旋转的局部 X/Y 半宽；修正后的 4 个朝向均实测 45.0 cm 前沿距离，8 个场景各 3 次确定性。依附物件坐标变化应一并列入差异清单，不要靠把用户请求距离改为 0 补偿计算错误。
- **“技术通过”和“目标性能完成”需分别报告**：Workbench MCP 预览实测 3.4–4.2 s，单件预览 2.861 s；EEVEE 一次约 49 s，未达到 10 s，也没有完成独立冷启动/shader 耗时分解或后台异步服务。A5/A6 与 A7 本地 stdio 通过不等于双正式客户端或远程 HTTP 集成已验证。OWL 传输超时后先核验磁盘的 12/12 完整回归日志，绝不盲目重启。

## 市场判断（摘要）

- 学术界 2026 年有多篇 LLM + 室内布局 DSL + 校验的论文（SpatialGrammar、InteriorAgent、RoomPlanner、HDSL），方向一致，但还停留在论文阶段。
- 商业产品（酷家乐 / Coohom、Planner 5D、Homestyler）面向人在界面里操作，没看到开放给 agent 的接口。
- RoomGPT、World Labs Marble 生成的场景不可按件组合，也没有真实尺寸。
- Blender MCP 开源项目让 agent 直接写 Blender 代码，没有品类、空间语法和校验。
- "面向 agent、参数化、可校验、可按件组合"的空间 MCP 目前没有成熟产品。
