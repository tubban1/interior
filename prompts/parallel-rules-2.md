# 并行任务规则（第二批：task16 A4 场景组合、task17 B2 灯光与机位）

这两个任务会在同一台电脑、同一个项目文件夹、同一个分支 `catalog-baseline` 上**同时**进行，分别在两个 ChatGPT 对话里通过 OWL LAB 执行。规则和第一批（`prompts\parallel-rules.md`）一样严格。

## 文件归属：只改自己名下的文件

| 任务 | 可以修改 / 新建 | 输出目录 |
|---|---|---|
| task16 A4 场景 | `interior_engine\scene\`、`interior_engine\solver\`、`interior_engine\validate\`、`interior_engine\export\` 下的所有文件；`schema\scene.v1.json`；新建 `tools\scene_cli.py`；新建 `cases\scenes\`；新建 `tests\verify_scene*.py` | `output\task16\` |
| task17 B2 灯光 | `interior_engine\render\` 下的所有文件（`studio.py` 见下方限制）；`interior_engine\presets\` 下的所有文件；`interior_engine\materials\pbr.py`；新建 `tools\lighting_lab.py`；新建 `tests\verify_lighting*.py` | `output\task17\` |

- **两个任务都只读、不许改**：`interior_engine\catalog\`（registry、modeling、items 全部）、`interior_engine\space\`（layout.py、generator.py）、`tools\item_cli.py`、`tools\catalog_sheet.py`、`tools\space_cli.py`、`tools\material_lab.py`、`schema\item.v1.json`、`schema\space.v1.json`、`docs\`、`README.md`、对方名下的文件。确实需要改的，写进报告的“需要合并的改动”一节，附具体改法，由之后的合并任务处理。
- **studio.py 的限制**：`item_cli.py` 和 `catalog_sheet.py` 用它出单品预览。task17 可以在 `render\` 里新增模块，但**不能改变 studio.py 现有函数的行为**（单品预览和目录图必须和现在一样）。
- **pbr.py 的限制**：task17 可以调整材质节点，但不改材质名字、不删材质，不能让任何品类生成失败。改了 pbr.py 就要跑一遍 30 个品类默认形态的生成回归（`item_cli.py --dest output\task17\items`）。
- 不改 `reference\`，不改原型文件夹 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`（只读参考）。
- 不做 git commit，不切换分支，不执行 `git checkout` / `git reset` / `git stash`。

## 两个任务之间的接口（提前约定，各自按这个写）

task16 渲染场景时需要灯光，task17 负责做灯光。为了两边能直接接上，约定：

```python
# interior_engine/render/lighting.py  （task17 写）
def apply_preset(preset: str, ctx: dict) -> dict:
    """在当前 bpy 场景里布置灯光、世界环境和渲染设置。
    preset: "morning" | "daylight" | "evening" | "night"
    ctx: {
      "bounds_cm": [[xmin,ymin,zmin],[xmax,ymax,zmax]],   # 空间包围盒
      "windows": [{"center_cm":[x,y,z], "normal":[nx,ny,0], "width_cm":w, "height_cm":h}],
      "ceiling_height_cm": float,         # 最高点
      "orientation_deg": float,           # 空间朝向（北=0）
      "lamps": [{"id":"lamp_1","position_cm":[x,y,z],"kind":"floor|table|pendant"}]  # 场景里的灯具
    }
    返回实际创建的灯光对象名和渲染设置摘要，便于写进报告。
    """

def apply_camera(view: str, ctx: dict) -> str:
    """view: "plan" | "corner_wide" | "eye_level"；返回相机对象名。"""
```

- **task16**：渲染时 `try: from interior_engine.render.lighting import apply_preset, apply_camera`；导入失败时用自己 `interior_engine\scene\` 里的简单临时灯光和机位兜底，保证 task16 单独也能出图。从空间结果（`layout.derive()`）和场景里的灯具整理出 `ctx`。
- **task17**：用 `tools\space_cli.py --dest output\task17\spaces` 生成 4 个空间，再在自己的测试脚本里手动摆几件家具和灯具（用 `item_cli` 生成的 glb 导入），测试 4 个预设和 3 个机位。不依赖 task16 的代码。

## 输出

- 只写自己的输出目录。`item_cli.py` / `space_cli.py` 一律加 `--dest output\<任务>\...`。
- 不要重新生成 `output\catalog\`。

## Blender

- `C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b`，渲染加 `-t 1`。
- 每个任务自己同一时间只开一个 Blender 进程。只用 Workbench 或 EEVEE，不用 Cycles。
- 驱动崩溃（`ig9icd64.dll`）等几秒重试，最多 3 次；先检查磁盘产物再判断是否真的失败。
- 只用 Blender 自带功能和自己写的代码，不下载外部模型、贴图、HDRI 或付费资源。

## 防 OWL 超时（照 `prompts\wrapup-common.md` 做）

- 开工后先写 `output\<任务>\report.md` 草稿，每完成一项就更新。
- 调用 Blender 的命令一律写成脚本、后台运行、写进度日志，再用短命令读日志。
- 超时后先看磁盘上的日志和产物判断实际状态，不要重复启动。

## 确定性

- 同样的输入在独立 Blender 进程里跑 3 次，输出（glb、json）的 sha256 必须一致。
- 渲染图（png）不要求逐字节一致，但相机、灯光、对象位置必须由输入决定，不能有无种子的随机。

## 汇报

`output\<任务>\report.md`：改了哪些文件、为什么；图的路径；确定性结果；没做到的事；需要合并的改动；下一步建议。如实写，做不到就写做不到。
