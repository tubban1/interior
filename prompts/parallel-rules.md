# 并行任务规则（task12、task13、task14 同时进行）

这三个任务会在同一台电脑、同一个项目文件夹里**同时**进行，分别在三个 ChatGPT 对话里通过 OWL LAB 执行。为了互不干扰，严格遵守下面的规则。

## 文件归属：只改自己名下的文件

| 任务 | 可以修改 | 输出目录 |
|---|---|---|
| task12 材质 | `interior_engine/materials/pbr.py`、`interior_engine/render/studio.py`、新建 `tools/material_lab.py` | `output/task12/` |
| task13 空间 | `interior_engine/space/` 下的所有文件、`schema/space.v1.json`、新建 `tools/space_cli.py`、`cases/spaces/` | `output/task13/` |
| task14 几何精修 | `interior_engine/catalog/items/` 下 task14 列出的品类文件，以及新建的 `_` 开头辅助模块 | `output/task14/` |

- **三个任务都不许改**：`interior_engine/catalog/registry.py`、`interior_engine/catalog/modeling.py`、`tools/item_cli.py`、`tools/catalog_sheet.py`、`schema/item.v1.json`、`schema/scene.v1.json`、其他任务名下的文件。确实需要改的，写进报告的“需要合并的改动”一节，附上具体改法，由之后的合并任务统一处理。
- 不改 `reference/`，不改原型文件夹 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`。
- 不做 git commit，不切换分支，不执行 `git checkout` / `git reset` / `git stash` 之类会影响别人改动的命令。

## 输出：只写自己的目录

- 用 `tools/item_cli.py` 生成单模型时，一律加 `--dest output/<任务>/items`，**不要写进共享的 `output/items/`**。
- **不要重新生成 `output/catalog/` 下的目录图**。需要目录图对比时，把 `catalog_sheet.py` 的结果复制到自己的输出目录，或者另写脚本输出到自己的目录。
- 临时文件也放在自己的输出目录里。

## Blender

- `C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b` 模式。
- 三个任务同时跑 Blender，CPU 只有 4 核（i7-7700）：**每个任务自己同一时间只开一个 Blender 进程**，跑完再开下一个，不要自己并行开多个。渲染一律加 `-t 1`（task11 发现 Intel 核显驱动 `ig9icd64.dll` 在并行渲染时会崩溃）。
- 如果渲染时仍然遇到驱动崩溃，等几秒后重试同一个命令，最多 3 次；还是失败就写进报告，不要为此改共享文件。
- 渲染只用 Workbench 或 EEVEE，不用 Cycles。
- 只用 Blender 自带功能和自己写的代码，不下载外部模型、贴图或付费资源。

## 确定性

- 改过的东西，用默认参数在独立的 Blender 进程里跑 3 次，glb 和 item.json 的 sha256 必须一致。
- 导出参数保持现状：`export_apply=True`、`export_texcoords=False`（见 `output/task11/report.md` 第 1 节）。

## 汇报

报告写到 `output/<任务>/report.md`，如实写做到和没做到的，包括：改了哪些文件、为什么；修改前后的对比图；确定性测试结果；“需要合并的改动”；下一步建议。
