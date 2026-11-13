# Interior 双机单主线同步规则（v2，2026-11-12）

> **唯一代码权威：GitHub `tubban1/interior` 的 `main`。** 其他分支仅是短期 PR 交付分支，不能作为第二条产品主线。禁止旧接口兼容层、旧任务的影子源码树和直接共享文件夹覆盖源码。新交接机制见 [流程图](INTERIOR_FIVE_STAGE_PIPELINE_V1.md) 和 [逐环节执行手册](INTERIOR_FIVE_STAGE_PIPELINE_V1.md)。

## 1. 两台机器只有一个代码主线

| 角色 | 真实路径 | 工作方式 |
|---|---|---|
| Windows 主仓库 | `C:\Users\i95i\mcp-workspace\interior` | 保持干净的 `main`；Windows Blender 参数生成器与构建/QA |
| Mac 主仓库 | `/Users/wahaha/Documents/Me/Project/cursor/interior` | 保持干净的 `main`；Studio / MCP / 浏览器 QA |
| Windows Night Worker | `C:\Users\i95i\mcp-workspace\interior-night-worker` | **运行时 checkout**，始终锁到已审核的 main commit；独立本地 SQLite、output、锁；不创建长期业务分支 |
| Mac Night Worker | `/Users/wahaha/interior-night-worker` | **运行时 checkout**，始终锁到已审核的 main commit；独立 output/SQLite/LaunchAgent；不生成独立产品主线 |
| ChatGPT / Claude / Codex 开发任务 | 临时 `win/<task>` / `mac/<task>` worktree | 仅在开发期间存在；验证→PR→merge 到 main→证据归档→删除 worktree/branch |

**双机同步时序**：开发分支通过 PR 审核、CI 与本机实测 → GitHub 合并 main → 两边主仓库分别 `fetch` + `merge --ff-only origin/main` → 校验完全相同的 Git SHA 和主要测试 → 在夜间窗外、无 Blender/Worker 活跃时切换两个运行时 checkout 至该**相同** main SHA → 校验各自的 SQLite、候选 GLB、调度器日志完好 → 夜间 Worker 恢复下一次正常领取。

禁止用强制 `reset --hard` 或 `clean -fd` 对齐脏工作区。存在未提交文件时先归档并记录 hash，然后重新同步。Git 主线不能直接覆盖用户的输出资产目录。

## 2. 源码归属，不拆出第二套实现

| 目录 | 主导执行 | 审核者 / 交接 |
|---|---|---|
| `catalog/`、`schema/`、`production/` | ChatGPT 规划与参数合同 | Mac/Windows 双向 PR 审核 |
| `interior_engine/catalog/items/`、`materials/`、`tools/component_factory/` | Windows 模型和 Blender 开发 | Claude 只按 QA 证据优化，独立 QA 回验 |
| `mcp/`、`cloud/`、`web/` | Mac 的云端 MCP / Studio 代码 | Windows 负责组件契约实测 |
| `tools/production/` | 统一计划、批次回执、QA/优化/发布门禁 | 双机共同运行同一版本，不在 Mac/Win 各复制一套手写脚本 |
| `assets/manifests/` | 已审批版本的正式索引 | Windows 产出数据，Mac 真机 Preview，发布者经 PR 准入 |
| `docs/`、`tests/` | 双机共享 | PR 审核与 Mac/Win 回归 |
| `output/` | 每台执行主机本地 | **不入 Git**；记录 host + 绝对本地路径 + SHA，不假设跨机可访问 |

## 3. 生产文件与源码分开同步

- 开发源码/合同/Manifest：仅 GitHub PR；不把 Windows 源码目录直接拷贝到 Mac。
- 候选 GLB：保留 `output/component_factory/runs/<run_id>/` 及其真实 SHA/QA 证据。独立 Browser QA 在 Mac 时，必须使用明确授权的私有中转，核对候选 GLB SHA 后才加载。**Mac Chrome QA、SHA 接收器以及 Windows→Mac 的临时 TLS+令牌+SHA 私有传输均已用真实 GLB 实测。** 生产级证书/授权、批量调度与跨机回执持久化仍须接入；不得用 Git 复制 GLB 伪造同步。
- QA 数据合同：`04_visual_browser_queue.json` → 同 SHA 的 `<run_id>-browser.v1.json` + 正侧顶 PNG → `tools/production/s6_attach.py` 生成 `07_browser_technical.json` → 独立视觉评审 → 相关 Claude issue 或 S8 审批。
- 已批准资产：`workflow.py stage` 写不可变库 `C:\Users\i95i\mcp-workspace\interior-asset-library`；再由尚待完成的安全发布器上传远端并校验字节 SHA、Manifest 和 Preview。此时才可成为 `published`。
- 当前生产 MCP 的终点为 `get_scene`，**没有**旧 GLB export/download 兼容工具。版本变更通过同一 Git 合同与代码迁移，不长期保留废弃别名和旧 schema 旁路。

## 4. 操作门禁（主仓库与夜间 Worker）

Mac：
`cd /Users/wahaha/Documents/Me/Project/cursor/interior && git fetch origin --prune && git status --short && git merge --ff-only origin/main && git rev-parse HEAD`

Windows：
`cd C:\Users\i95i\mcp-workspace\interior; git fetch origin --prune; git status --short; git merge --ff-only origin/main; git rev-parse HEAD`

运行时 checkout 更新必须在无活动 Blender、无 Worker 正在处理任务、无未提交源码时进行；使用 `git switch --detach <verified_main_SHA>`，不要创建新分支。更新之后读取现有 SQLite 状态核对已完成任务和计划任务数量，避免不同源码 SHA 下重复领取/生产。

检查时总要记录：Mac main SHA、Windows main SHA、Mac/Win worker SHA、当前 GLB 进程、两地 queue counts、正式 Manifest 状态。差异意味着尚未同步完成，不能报“已打通”。

## 5. 质量与发布不会被同步绕过

1. 编译和 Git 同步成功 ≠ GLB 技术 QA 成功。
2. 技术 QA 成功 ≠ 视觉 Browser QA 成功。
3. Browser 打开 GLB ≠ 人类审核/权属通过。
4. 候选复制至 Mac QA ≠ 上传正式对象库。
5. 任何 release 必须有准确 GLB SHA、rights、human review、Studio 截图、Manifest PR 和回滚记录。

## 6. 分支/工作树清理规则

- 合并到 main 后，先登记并验证所有新增源码/测试/文档的最终 hash 和 main 提交。
- 确定原工作树无运行任务，且旧 `output/`、日志、GLB、QA 图、SQLite 不会被删除/覆盖。将候选证据迁到明确的非 Git 归档库；必要时重新生成回执以更新 run_dir。
- 删除已合并的临时 **Git** worktree 和本地分支，删除已合并的远端 PR 分支。不因清理 PR 删除运行时 Worker checkout。
- 原分支若有未合并源码或脏文件，先核对差异、完成 PR 或单独证据归档，禁止强删。
- 不保留同一功能的两份新旧实现，也不因历史作业格式增加向后兼容层；历史证据仍保留只读以供质量追溯。
