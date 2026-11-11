# Interior 研发与发布工作流（唯一日常工作目录）

**日期：2026-11-11 · 生效**

- Mac 日常工作目录只有 `/Users/wahaha/Documents/Me/Project/cursor/interior/`。以前的 `interior-agent-first` 和 `interior-openai-review` 都是 **同一 Git 仓库的临时 worktree，不是新项目**，现已移除，忽略的调试日志归档到 `output/worktree-history/`，Git 提交与远程分支保留。
- 同一时间只使用一个 Mac 工作树。临时分支是代码审查记录，不再为每个 ChatGPT 任务复制项目目录，也不为旧版 MCP/REST 开发兼容路径。
- 当前日常工作位置 `interior/` 检出 `mac/openai-review-contract`（包含连续的 Agent-first 与 OpenAI 九工具实现）；`main` 是远程稳定基线。**在 GitHub PR 审核通过之前，不绕过本地 main 直推保护**。正式域名和旧 Tunnel 不受代码分支切换影响。
- 下一步先完成 Native MCP Apps、OAuth 和 Viewer/GLB 真实验收，然后通过经审核的 PR 顺序合并单一主线；不要为了目录数量而提前推动尚未可上线的生产部署。
- 若 OpenAI 审核开始：只用不可变 commit SHA / Git tag 标识送审基线；新的工具/schema/_meta/UI Resource 变更先在 Preview 验收，不在送审版本上无审查修改。
- Windows Claude 的 Blender 模型优化目录与 Windows/Mac Night Factory 是独立生产工作区，不是额外的 Interior 产品分支；继续让它们按既定任务运行。合格 GLB 通过 QA 后按版本加入统一云端资产库。

## 核心产品边界

用户在 ChatGPT / Claude 等 Agent 里对话；业务 MCP 单入口 `https://interior.world2.co/mcp`；支持 MCP Apps 的宿主在调用 `get_scene` 时读取 `ui://interior/scene-card-v1.html` 并显示交互式设计卡片；不支持 UI 的 Agent 仍收到结构化内容。独立 Browser Viewer 只为复杂完整 GLB 浏览服务。

实际对外工具数量固定为九个送审候选。设计生成、修改和 GLB 审核均在受保护的服务端完成，UI 不携带 OAuth 令牌、不拉取完整私有资产目录。
