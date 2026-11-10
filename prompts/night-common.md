# 夜间批量任务：通用规则（task02–task11）

这批任务在 2026-11-10 凌晨 01:00–10:00 每小时自动启动一次，每次一个任务。执行方式沿用 `prompts/01-schema-and-single-items.md`（task01）。

## 开始前

1. 先阅读：`README.md`、`docs/ARCHITECTURE.md`、`docs/ROADMAP.md`、`docs/STRUCTURE.md`、`docs/LESSONS.md`、`reference/benchmark/visual_standard.md`、`prompts/01-schema-and-single-items.md`、`schema/item.v1.json`。
2. 看已有代码的写法再动手：`interior_engine/catalog/registry.py`、`interior_engine/catalog/modeling.py`、`interior_engine/materials/pbr.py`、`interior_engine/catalog/items/*.py`、`tools/item_cli.py`、`tools/catalog_sheet.py`。新品类沿用同样的 `install(register)` 写法、参数描述方式（`number` / `choice`）和 metadata 字段。
3. 读上一个任务的 `output/<上一个任务>/report.md`（如果有），了解它做到哪里、留下了什么问题。

## 并发保护

- 开始时检查 `output/.night_lock`。如果它存在，并且文件里的时间离现在不到 70 分钟，说明上一个任务还在跑：这次**只新建自己品类的文件**（`catalog/items/<family>.py`、`cases/`、`output/<task>/`），不改任何共享文件（registry、modeling、pbr、studio、tools），需要改共享文件的地方写进报告的“待办”。
- 如果没有锁，或者锁已经超过 70 分钟，就写入 `output/.night_lock`，内容为当前时间和任务编号；结束时删除这个锁。

## 工作方式

- 每个品类一个文件：`interior_engine/catalog/items/<family>.py`，用 `install(register)` 注册所有形态。每个形态都能单独 `generate(params)`，不依赖空间和场景。
- 参数一律厘米；每个参数要有范围、默认值、说明；枚举给出可选值。metadata 要写清楚：包围盒、安装方式（floor / wall / ceiling / surface）、净空、可承载台面（`support_surfaces`）、`role`；`layout_rules` 至少一条。
- 质量按 `visual_standard.md` 来：比例真实，硬边有 1–4 mm 倒角，软质品有体积、接缝和褶皱，用共享材质库。不要有方块拼凑的感觉。需要新材质时加到 `materials/pbr.py`，只用 Blender 节点程序化生成。
- 每个新形态至少用 `tools/item_cli.py` 生成一次（默认参数），得到 `item.glb`、`preview.png`、`item.json`。
- 每个新品类用 `tools/catalog_sheet.py --family <family>` 生成目录图 `output/catalog/<family>.png`。如果目录图的标注只认识旧品类，就把标注改成通用写法，不要为每个品类写特例。
- 确定性：每个新形态用同样参数生成 3 次，glb 和 item.json 内容一致（比较哈希）。
- 渲染只用 Workbench 或 EEVEE；不要用 Cycles（这台 CPU 每张 1–7 分钟）。
- Blender：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b` 模式。
- 只用 Blender 自带功能和自己写的代码，不下载外部模型、贴图或付费资源。
- 不改 `reference/`，不改原型文件夹 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`。
- 不要破坏已有品类：结束前用 `item_cli.py` 跑一遍已有每个品类的一个形态，确认还能生成。
- 不做 git commit，不 push；改动留在工作区，由用户早上检查。

## 时间限制

- 每个任务必须在启动后 **50 分钟内**结束，给下一个任务留出时间。
- 到 40 分钟时还没做完：停下新的建模，补齐已完成部分的预览、目录图和确定性测试，写报告。做不完的形态写进报告，不要硬凑。
- 品类列表里标了“可选”的形态，时间不够就跳过。

## 汇报：`output/<task>/report.md`

如实写做到和没做到的：

1. 新增的品类和形态，每个形态的参数表（名称、范围、默认值）。
2. 目录图路径；按 `visual_standard.md` 给每个形态打分（1–5），写出不够好的地方。
3. 确定性测试结果；glb 里的节点名。
4. 改动了哪些共享文件，为什么。
5. 已有品类回归测试结果。
6. 遇到的问题、没做完的部分、给下一个任务的建议。
