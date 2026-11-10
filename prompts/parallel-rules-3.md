# 并行任务规则（第三批：task18 MCP 工具层、task19 视觉修复）

两个任务在同一台电脑、同一个项目文件夹、同一个分支 `catalog-baseline` 上**同时**进行，分别在两个 ChatGPT 对话里通过 OWL LAB 执行。

## 文件归属：只改自己名下的文件

| 任务 | 可以修改 / 新建 | 输出目录 |
|---|---|---|
| task18 MCP | `mcp\` 下的所有文件；新建 `tools\build_catalog_index.py`；新建 `tests\verify_mcp*.py`；新建 `tests\fixtures\mcp\` | `output\task18\` |
| task19 视觉 | `interior_engine\render\` 下的所有文件（`studio.py` 限制同前）；`interior_engine\presets\`；`interior_engine\materials\pbr.py`；`interior_engine\scene\preview.py`；`tools\scene_cli.py`；`tools\lighting_lab.py`；新建品类文件 `interior_engine\catalog\items\banquette.py`；`cases\scenes\` 下的 8 个场景文件；`tests\verify_lighting*.py` | `output\task19\` |

- **两个任务都只读、不许改**：`interior_engine\catalog\registry.py`、`modeling.py` 和已有的 items 品类文件；`interior_engine\space\`；`interior_engine\solver\`、`interior_engine\validate\`、`interior_engine\export\`、`interior_engine\scene\source.py`；`tools\item_cli.py`、`tools\space_cli.py`、`tools\catalog_sheet.py`；所有 `schema\*.json`；`docs\`、`README.md`；对方名下的文件。确实需要改的，写进报告“需要合并的改动”一节，附具体改法。
- 不改 `reference\`，不改原型文件夹 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`。
- 不做 git commit，不切换分支，不执行 checkout / reset / stash。

## 两个任务之间的约定

task18 的 MCP 服务器会调用 `tools\scene_cli.py` 出图和导出；task19 正在改它。为了不互相卡住：

- **`scene_cli.py` 的命令行契约保持兼容**（task19 负责）：
  - 现有用法 `blender -b -t 1 --python tools\scene_cli.py -- --input <scene.json> --dest <dir>` 必须继续可用，输出 `<dest>\<id>\scene.glb、scene.json、dimensions.json、plan.png、interior.png`，文件名和 json 结构不变。
  - 只允许**新增可选参数**，例如 `--quality preview|eevee`（默认 `preview`，即现在的 Workbench 快速预览）、`--preset morning|daylight|evening|night`（默认取场景 `intent` 里的光线）、`--views plan,interior`。
- **task18** 只通过上面的命令行契约调用 `scene_cli.py`、`space_cli.py`、`item_cli.py`（子进程），不 import 它们的内部函数。纯 Python 的部分（`interior_engine.space.layout`、`interior_engine.solver`、`interior_engine.validate`、`interior_engine.scene.source`）可以直接 import。
- task18 的测试**不要依赖 `cases\scenes\` 的内容**（task19 会修改其中几个），需要固定样例就复制到 `tests\fixtures\mcp\`，或者通过 MCP 工具从零搭场景。

## Blender

- `C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b`，渲染加 `-t 1`；每个任务自己同一时间只开一个 Blender 进程；只用 Workbench / EEVEE，不用 Cycles。
- 驱动崩溃（`ig9icd64.dll`）先看磁盘产物再判断，等几秒重试，最多 3 次。
- 只用 Blender 自带功能和自己写的代码，不下载外部模型、贴图、HDRI 或付费资源。

## 防 OWL 超时（照 `prompts\wrapup-common.md` 做）

先写 `output\<任务>\report.md` 草稿并随进度更新；Blender 命令写成脚本后台运行、写进度日志；超时后先看磁盘判断实际状态，不要重复启动。

## 确定性

同样的输入在独立进程里跑 3 次，glb / json 的 sha256 必须一致；渲染图不要求逐字节一致，但相机、灯光、对象位置必须由输入决定。

## 汇报

`output\<任务>\report.md`：改了哪些文件、为什么；图或日志的路径；确定性结果；没做到的事；需要合并的改动；下一步建议。如实写，做不到就写做不到。
