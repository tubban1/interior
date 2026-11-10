请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task15：合并与全量回归。task12（材质）、task13（空间 A3）、task14（几何精修）三个并行任务已经完成，代码已提交到分支 `catalog-baseline`（提交 a69ed97）。这一步**只有你一个任务在跑**，可以修改共享文件，但仍然要守规矩：不切换分支，不做 git commit（由 Claude 审核后提交）。

## 先阅读

- README.md、docs\ARCHITECTURE.md、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- prompts\wrapup-common.md（防 OWL 超时的做法：先写报告草稿、Blender 命令一律后台运行写日志、超时后先看磁盘）
- output\task12\report.md、output\task13\report.md、output\task14\report.md（重点：各自的“需要合并的改动”“没做到的事”）
- output\task11\report.md 第 1 节（导出参数 `export_apply=True`、`export_texcoords=False` 的由来）

## 要做的事

### 一、处理三份报告里需要合并的改动

1. **`tools/space_cli.py` 加 `--dest` 参数**：现在输出目录写死为 `output\task13\spaces\<id>\`。改成默认 `output\spaces\<id>\`，可以用 `--dest` 指定，用法和 `item_cli.py --dest` 保持一致。
2. **空间生成拆出纯 Python 层**：`interior_engine\space\generator.py` 顶部 `import bpy`，A4 的求解器没法在普通 Python 里用。拆成两层：
   - `interior_engine\space\layout.py`（或类似名字）：纯 Python，不依赖 bpy/mathutils。包含 `outline`、`roof_height`、`zones_for`、`validate`、`derive(params)` 等，输入参数、输出墙段/分区/面积/校验结果/净高查询。
   - `generator.py`：只负责在 Blender 里建对象，调用纯 Python 层的结果。
   - 用系统 Python（不是 Blender）跑 `derive()` 验证 4 个 case，结果要和 space.json 里对应字段一致。
   - 拆完后 4 个空间各跑 3 次，space.glb 和 space.json 的 sha256 必须与 task13 报告第 4 节的哈希**完全相同**（只是重构，不应该改变输出）。如果确实变了，说明原因。
3. **镜子镜框太深**：`interior_engine\catalog\items\mirror.py`，task12 发现圆镜（round_wall）镜框内侧太深，看起来像圆筒、镜片缩在后面。把镜片移到接近镜框前沿（凹进不超过 5–8 mm），镜框边缘保持倒角。所有 mirror 形态都检查一遍。
4. **空间 schema 运行时校验**：在纯 Python 层加一个轻量校验（不引入新的第三方依赖；如果项目已经有 jsonschema 可以用，没有就自己写必要字段和范围检查），对 4 个 case 和至少 6 个故意写错的参数（开口超出墙段、两个开口重叠、开口高于屋高、负尺寸、未知 shell 类型、缺必填字段）给出结构化错误 `code/message/suggestion`。把这些错误用例存成 `cases\spaces\invalid\*.json`，写一个测试脚本 `tests\verify_space.py` 用系统 Python 跑。

### 二、全量回归（所有改动合在一起之后）

1. **70 个形态全部生成**：每个品类的每个形态，默认参数，`item_cli.py --dest output\task15\items`。列出失败的。
2. **70 个形态全量确定性**：每个形态默认参数在独立 Blender 进程跑 3 次，glb 和 item.json 的 sha256 一致。这一步很长（约 210 次 Blender），**必须写成后台脚本 + 进度日志**，分批读日志确认。
3. **glb 重新导入检查**：用现有 `tests\glb_import_check.py` 的思路，70 个 glb 都能在 Blender 里重新导入，对象数和包围盒合理。
4. **重新生成全部 30 张目录图**：`tools\catalog_sheet.py`，覆盖 `output\catalog\`（这次允许了）。再拼一张总览图 `output\task15\catalog_overview.png`（每个品类取默认形态，和 task11 的 catalog_overview 同样版式，方便对比）。
5. **4 个空间**：用新的 `space_cli.py --dest output\task15\spaces` 重跑，确定性同上。
6. 跑一遍 `tests\` 下现有的 verify 脚本，失败的列出来并说明是脚本过时还是真的有问题。

### 三、清理

- `tools\` 下 `task11_*.py` 共 18 个一次性脚本：确认没有被其他代码引用后，移到 `tools\archive\task11\`（不要删除）。`material_sheet.py` 如果已经被 `material_lab.py` 取代，也一起说明。
- `docs\STRUCTURE.md`：补上 `interior_engine\space\`、`tools\space_cli.py`、`tools\material_lab.py`、`cases\spaces\`、`items\_soft.py` 的说明。
- `docs\LESSONS.md`：加上这几轮的教训——OWL 超时要先写报告、后台跑 Blender；EEVEE 镜面/玻璃需要可见的反射物；`export_texcoords=False` 的原因；并行任务的文件归属规则有效。
- `docs\ROADMAP.md`：更新状态——A3 完成（附报告路径）；B1 材质、B3 几何精修标为“进行中，约 3/5，未达 4/5”。

## 规则

- Blender：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b`，渲染加 `-t 1`，同一时间只开一个 Blender 进程。只用 Workbench 或 EEVEE，不用 Cycles。
- 只用 Blender 自带功能和自己写的代码，不下载外部资源。
- 不改 `reference\`，不改原型文件夹 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`。
- 不做 git commit，不切换分支，不执行 checkout / reset / stash。
- 这一步**不追求视觉提升**：不改 pbr.py 的材质效果，不改 task14 的几何（镜子除外）。目标是合并干净、全量回归通过、文档同步。

## 汇报 `output\task15\report.md`

- 每项合并改了哪些文件、为什么；
- 70 形态生成、确定性、glb 导入的结果表（品类 / 形态 / 生成 / 确定性 / 导入），失败项单独列出；
- 4 个空间重构前后哈希对比；`derive()` 纯 Python 验证结果；错误用例的结构化输出示例；
- 目录图和总览图路径；
- tests\ 脚本运行结果；
- 归档了哪些脚本；文档改了什么；
- 遗留问题和给 A4 的建议。

完成后告诉我 report.md 和 catalog_overview.png 的路径。如实汇报，做不到就写做不到。
