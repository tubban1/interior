# task19 收尾

先读 `prompts\wrapup-common.md` 和 `prompts\parallel-rules-3.md`。上一轮对话在“启动质量验证与审计流程”之后连接中断了。

## 当前状态（Claude 核对过磁盘）

- `output\task19\quality_v3_progress.log`：`eevee_v3`、`audit_v3`、`collage_v3` 都已在 17:29 以 code=0 结束。
- `output\task19\overview.png` 已生成（8 行，平面图 + EEVEE 室内图）。
- **`report.md` 还是 16:53 的草稿**，没有包含 v3 的结果。
- task18（MCP）已经结束。它的报告第 7 节指出：`tools\scene_cli.py` 第 47 行在 `--dest` 不在 `output\task19\` 下时，会把模型缓存写进写死的 `output\task16\items`，导致 MCP 的 `preview` / `export` 被阻塞。

## Claude 看 overview.png 的结论

- ✔ 窗户的大白块没有了，卡座出现了，阁楼四人餐放下了 4 把椅子，整体比 task17 好很多。
- ✘ **凸窗卧室两个场景的机位**：相机在床头板后面，画面前景被一大块床头板挡住。机位要避开离相机太近的大件，主体（床、凸窗）要完整可见。
- ✘ **`01_l_living_tea` 的茶几**：平面图上茶几仍在沙发左侧远处，不在沙发正前方 40–50 cm。
- ✘ **`02_bay_bedroom_dinner4`** 仍然只有床和 2 把椅子，没有 4 个餐位；放不下就在报告里写清楚原因和建议（例如这个组合本身不合理）。

## 要做的事（按顺序）

1. **先按磁盘上已有的 v3 结果重写 `report.md`**（各项产物路径、`qa_audit.json`、`glb_compare.json`、`render_times.jsonl`、确定性结果）。
2. **`scene_cli.py` 加 `--cache-dir` 可选参数**：模型缓存写到这个目录；不传时默认写到 `<dest>` 的上一级下的 `items\`（例如 `--dest output\mcp\scenes\x` → `output\mcp\scenes\items`），**去掉写死的 `output\task16\items`**。保持 `--input/--dest` 契约和输出文件不变；验证同一场景改前改后 scene.glb、scene.json、dimensions.json 的 sha256 不变。
3. 修上面的卧室机位和客厅茶几；卧室四人餐尽力而为。
4. 改过的场景重新出 EEVEE 图，重新拼 `overview.png`，再做 4 组参考图对比评分（满分 100），和 task17 的 65/54/65/55 对比。
5. 完成 `report.md`：按 `prompts\19-visual-fix.md` 的汇报要求逐项写，另加一节写 `--cache-dir` 的改法和验证结果。

规则不变：只改 task19 名下的文件，只写 `output\task19\`，Blender 后台运行、`-t 1`、单进程，不做 git commit，不切换分支。完成后告诉我 report.md 和 overview.png 的路径，如实汇报。
