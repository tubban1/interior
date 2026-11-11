# Interior GLB 评估分级与发布规则（2026-11-11）

**三个不同概念：模型造型质量 / 导出 GLB 质量 / 已审核云端发布状态。** 不允许因为云端发布数量为零，就推断模型全部不合格或必须重做。

## Codex 两天的原始证据

- **11 月 10 日**：31 个 family 的 **72 个 form**，分为 **P1 30**（优先重点优化）、**P2 29**（按问题局部优化）、**P3 13**（保留主要造型）。这些标签是优化优先级，不是 PASS/FAIL，也不是正式资产授权。
- **11 月 11 日**：独立评估 **11 件夜间 GLB 变体**，结果 **PASS 0、NEEDS_FIX 0、FAIL 11（2/5）**。主要共性问题是 Blender 预览与 GLB 重新导入之间颜色/纹理丢失。它们不是 11 个全新模型品类，也不能替代 11 月 10 日的分级。
- **task22**：Windows 本地已有 **90 个 GLB**，云端 manifest 也有 90 条记录，但 **0 条 reviewed=true，0 条 public_url 非空**。所以 **0 是已发布且审核标记齐备的资产数，不是候选模型可用数**。
- **Claude** 在 Windows 独立工作区已提交材质 glTF bake、banner/balloon/bed 几何修复、armchair 改进；须在新 GLB 中验收后再入库，不自动算完成发布。

## 优先保留的 P3 共 13 个 form

- balloon/cluster、balloon/single
- banner/bunting
- books/row、books/stack
- candle/pillar、candle/taper、candle/tealight
- gift_box/cube、gift_box/flat
- string_lights/wall_drape
- tray/rect、tray/round

**P3 = 不要整体重做造型**，不表示对应导出文件不必检验。11 月 11 日 balloon、banner、books/stack 的特定 GLB 变体有 FAIL；一些 banner/balloon 具体几何问题也已记录，Claude 针对性修复后仍需重新验证。

## 正确、低返工成本的上线流

1. 保留 P3 原始生成器，只针对独立证据确定的问题修理。
2. P2 29 个按具体差异做局部优化，P1 30 个集中高价值造型精修。
3. 修复一次共有的 GLB 导出材质管线，从保留/改进过的参数化生成器重新**导出**候选 GLB。**重新导出不等于重新建模。**
4. 每件候选必须核对尺寸、法线、GLB SHA、材质、Blender 重新导入和真实 Browser Viewer 画面。
5. 人工审核每件资产版本后入库，批准具体 SHA/版本，而非一次批量给 72 个品类标记 PASS。
6. 将批准资产上传对象存储、读取验证远端 SHA、创建带审核标记及公开 URL 的不可变发布 manifest。只有到这一步，MCP 可发布数量才会增加。
7. 一批质量足够、能组成真实房间的模型通过验收即可增量上线，不必等 72 个 form 或 90 个旧 GLB 全部精修完毕。

## Windows 原始证据路径

- Codex 11/10：C:\Users\i95i\mcp-workspace\interior\output\visual_audit_20261110\audit.json 与 report.md
- Codex 11/11：C:\Users\i95i\mcp-workspace\interior-night-worker\output\qa\codex-2026-11-11-windows\report.json 与 QA_REPORT.md
- Claude：C:\Users\i95i\mcp-workspace\interior-claude-optimize\output\claude_p0\REPORT_P0.md
- Task22 资产：C:\Users\i95i\mcp-workspace\interior\output\task22\assets\
- 云端原型：cloud/manifest.json

**禁止推论**：0 已发布 ≠ 0 可用候选 ≠ 72/90 件全部需重做。P3 造型可保留 ≠ 当前版本 GLB 已通过完整 QA。
