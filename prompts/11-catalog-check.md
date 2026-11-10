请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task11：对夜里做好的全部模型做一次全目录检查，并写总报告。**不新建品类。**

## 背景

task01（你做的 table / chair / sofa）之后，夜里又分 9 个任务（task02–task10）加了 27 个品类。现在一共 30 个品类、70 个形态，都在 `interior_engine\catalog\items\`。每个任务的报告在 `output\task02\report.md` 到 `output\task10\report.md`，目录图在 `output\catalog\<family>.png`。

报告里的分数（1–5 分，满分 5 分）是做模型的人自己打的，而且只看了 Workbench 预览，可能偏高。这次请你**独立重新打分**。

## 先阅读

- README.md
- docs\ARCHITECTURE.md、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（视觉标准）
- prompts\01-schema-and-single-items.md（task01，你做的那一步）
- prompts\night-common.md 和 prompts\02-11-night-batch.md（夜间任务的规则和每个任务的内容）。night-common.md 里的“并发锁”和“50 分钟时间限制”这次不用管。
- output\task02 到 output\task10 下的所有 report.md
- 代码：interior_engine\catalog\registry.py、modeling.py、materials\pbr.py、items\ 下的文件、tools\item_cli.py、tools\catalog_sheet.py

## 要做的事

一、全量检查（对所有已注册的品类和形态）
- 重新生成全部目录图 `output\catalog\<family>.png`。
- 全量确定性测试：每个形态用默认参数，在独立的 Blender 进程里跑 3 次，比较 glb 和 item.json 的 sha256。
- 检查每个形态的 glb：能独立打开，列出节点名。
- 结果写成一个表：品类 / 形态 / 是否生成成功 / 确定性是否通过 / glb 节点数。

二、独立打分
- 按 visual_standard.md 给每个形态打 1–5 分，写出不够好的地方。
- 和原报告的自评分对比，相差 1 分以上的单独列出来，说明原因。
- 至少挑 5 个代表性的形态（比如 sofa、bed、lamp、plant、tableware），用 EEVEE 出一张材质预览，检查材质在 Workbench 以外的效果。

三、修复
- 修复检查中发现的、以及各任务报告里列出的问题，优先级：生成失败 > 确定性失败 > 明显穿插或悬空 > 比例错误。
- 每处修改都写进报告：改了哪个文件、为什么、修改前后的结果。修改共享文件（registry、modeling、pbr、studio、tools）后，要把所有品类再跑一遍回归测试。

四、总览图
- `output\task11\catalog_overview.png`：每个品类取默认形态的预览，拼成网格，标出品类名。

五、汇报 `output\task11\report.md`
- 所有品类和形态的清单：品类 / 形态 / 参数数量 / 安装方式 / 原自评分 / 你的独立评分。
- 全量确定性、glb 检查和回归测试的结果。
- 修复了哪些问题，还剩哪些没修。
- task02–task10 每个任务做到和没做到的汇总。
- 按 ROADMAP 的线 A、线 B、线 C，现在进行到哪一步；下一步建议，按优先级排列。

## 要求

- Blender：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b` 模式。渲染只用 Workbench 或 EEVEE，不用 Cycles。
- 只用 Blender 自带功能和自己写的代码，不下载外部模型、贴图或付费资源。
- 不改 `reference\`，不改原型文件夹 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`。
- 不做 git commit。
- 如实汇报，做不到就写做不到。完成后告诉我 report.md 和 catalog_overview.png 的路径。
