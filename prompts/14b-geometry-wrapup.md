# task14 收尾

先读 `prompts\wrapup-common.md` 和 `prompts\parallel-rules.md`。

## 当前状态（Claude 核对过磁盘）

- `output\task14\artifact_manifest.json`：14 个形态、默认 ×3、非默认 28 组、确定性 14、EEVEE 14、目录图 6，errors 为空。
- armchair/wood_frame 在 13:18 重新验证过扶手连接。
- 上一轮最后在修：**扶手椅大倾角参数下后腿伸进地面约 1.74 mm**，修到一半断了。
- **还没做**：`report.md`。

## Claude 看对比图的结论

- armchair/wood_frame：后腿和扶手交接基本修好，坐垫鼓起来了。✔
- **tablecloth/runner：两端仍是直板**，只多了一点小褶皱，改善很小。需要两端真正有下垂的弧度和几道自然的竖向褶皱，末端边缘不是一条直线。

## 顺序

1. 先按磁盘上已有结果写 report.md 草稿。
2. 修完扶手椅后腿入地：所有参数范围内，后腿最低点都要正好落地（误差 < 0.5 mm），不悬空也不穿地。至少检查倾角最小、默认、最大三组。
3. 改 tablecloth/runner 两端的下垂和褶皱，出新的前后对比图。
4. 后台重跑改过的形态：默认 ×3 确定性 + 2 组非默认参数；更新 armchair 和 tablecloth 的目录图。
5. 完成 report.md：每个问题修了什么和对比图路径；按 visual_standard 重新打分（1–5），和 task11 独立评分对比；确定性结果；没修好的；需要合并的改动；下一步建议。
