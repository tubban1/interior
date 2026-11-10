请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task14：模型几何精修（路线图 B3 的返工）。**这个任务和 task12、task13 同时进行，先读 `prompts\parallel-rules.md`，严格遵守里面的文件归属和输出规则。**

## 先阅读

- README.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（C 节最后一段：倒角、软质品褶皱和缝线；D 节：禁止悬浮和穿模）
- prompts\parallel-rules.md
- output\task11\report.md（第 2 节独立评分、第 5 节第 3 条几何问题）和 output\task11\catalog_overview.png、output\catalog\ 下对应品类的目录图
- 对应品类的报告：output\task02（bed）、task05（rug）、task09（tablecloth）、task10（armchair、curtain）的 report.md
- 代码：interior_engine\catalog\modeling.py（只读）和下面列出的品类文件

## 只改这些品类文件

`interior_engine\catalog\items\` 下的：`armchair.py`、`bed.py`、`rug.py`、`tablecloth.py`、`curtain.py`、`sofa.py`。需要共用的辅助函数，可以新建以 `_` 开头的模块（例如 `_soft.py`）。不要改 `modeling.py`、`pbr.py`（task12 在改）和其他品类文件。

## 要修的问题（按优先级）

1. **armchair/wood_frame：后腿穿过扶手。** 修好交接关系，不能有任何穿插。
2. **bed：被角僵硬。** 被子在四个角的垂落要像布料自然堆叠，不要两个方向的褶皱简单叠加成尖角。
3. **rug（rect / round / runner）：太平。** 加一点确定性的轻微起伏、边缘厚度和收口；runner 的流苏要有自然的弯曲和长短变化，不要像整齐的硬条。
4. **tablecloth/runner：垂下的两端是直板。** 要有自然的下垂和褶皱。
5. **sofa：坐垫和靠垫太规整，像盒子。** 加软包的鼓起、接缝和轻微的压痕。L_corner 在 task11 刚修过支脚和滚边的位置，不要改坏。
6. **curtain：褶皱太规律。** 褶皱的深浅和间距要有确定性的变化。

所有的“变化”都必须是确定性的：用固定种子或由参数推导，不能用无种子的随机数。

## 验证

- 每个修过的形态：修改前后的 Workbench 预览并排对比，再加一张 EEVEE 图，输出到 `output\task14\`。
- 每个修过的形态，用默认参数和 2 组非默认参数，`item_cli.py --dest output\task14\items` 生成，确认没有穿插、悬空，包围盒合理。
- 每个修过的形态默认参数跑 3 次，glb 和 item.json 的 sha256 一致。
- 改了的品类，用 catalog_sheet 的思路出一张“形态 × 3 组参数”的对比图，输出到 `output\task14\catalog\`（不要覆盖 `output\catalog\`）。

## 汇报 `output\task14\report.md`

- 每个问题修了什么，修改前后的对比图路径；
- 按 visual_standard 重新打分（1–5 分，满分 5 分），和 task11 的独立评分对比；
- 确定性结果；没修好的问题；需要合并的改动；下一步建议。

完成后告诉我 report.md 和对比图的路径。如实汇报，做不到就写做不到。
