# task13 收尾

先读 `prompts\wrapup-common.md` 和 `prompts\parallel-rules.md`。

## 当前状态（Claude 核对过磁盘）

- `interior_engine\space\generator.py`、`tools\space_cli.py`、`schema\space.v1.json`、`cases\spaces\` 4 个参数文件已写好。
- 4 个空间生成成功，各 3 次 sha256 一致（`output\task13\determinism.json`）。
- 每个空间有 plan.png 和 interior.png。
- **还没做**：`report.md`。上一轮最后卡在“优化预览效果 / 阁楼预览”这一步，磁盘上 11:54 以后没有新文件。

## Claude 看图发现的问题

1. **阁楼没有可见斜顶**（`spaces\03_sloped_attic\interior.png`）：只看到两面墙、地板和一扇窗，没有天花板。visual_standard A 节要求阁楼有可见斜顶、矮侧和高侧分区清楚。生成器里要有斜顶对象，室内视角图要能看到斜顶。其他三个空间的顶也检查一下：室内视角图可以把顶做成半透明或从侧面剖开看，但斜顶的形状必须看得出来。
2. **平面图被裁切**（`spaces\01_l_living\plan.png`）：L 型下半部分出了画面。平面图机位要按空间包围盒自动取景，留边距。
3. **分区只标出一个**：你报告每个空间 2 个分区，但客厅平面图上只看到 `zone_01 living`。每个分区都要在平面图上用不同颜色画出范围并标编号和功能。
4. 室内视角图很暗、背景是深灰：加一盏主光和环境光，背景用浅色，让墙、窗、柱子看得清。

## 顺序

1. 先按磁盘上已有结果写 report.md 草稿。
2. 修上面 1–4（只改 task13 名下的文件）。
3. 后台重跑 4 个空间 ×3 次，确认 sha256 一致，重新出图。
4. 完成 report.md：schema 改了什么；4 个空间的图路径；和原型 round3 的对比（忠实度 1–5 分）；墙段和分区示例；确定性结果；需要合并的改动；给 A4 的接口建议。
