# Interior CI/CD 预算、单主线开发与 P0 送审门禁

日期：2026-11-11（Europe/Zurich）。只记录真实可验证的统计；账号共用额度不凭一个仓库推断。

## 计费基线

- `tubban1/interior` GitHub 仓库是 **Private**。2026-11-01 到 2026-11-11 已列出 **13 次** GitHub Actions Workflow Run，每次 Windows 与 Ubuntu 两个 Job，按每 Job 向上取整的账单粒度，13 Windows + 13 Linux = **26 Job 分钟**。按官方 2026 费率 Linux $0.006/分钟、Windows $0.010/分钟，相当于约 **$0.208** 的已观察作业计算成本（不是 GitHub Billing 发票）。
- GitHub 现行 Free 方案的月度共享计算额度通常为 **$12**，Pro 为 **$18**；以一个仓库的 26 分钟不能得出账号的真实剩余额度，其他私有仓库和云沙箱可能共享额度。若假设仅本仓库有使用量、属于 Free 方案，按此样本计算的理论余额约 **$11.792**，这**不是当前真实余额**。
- Vercel Hobby 参考上限为 **6,000 Build Execution Minutes/月**、最多每次构建 45 分钟、每天 100 次部署；实际团队的计划、账户内其他项目累计使用量和 Billing 剩余分钟目前**不可从现有返回数据准确核实**。不可宣称还剩几千分钟。
- `interior-agent-preview` 共读取到 **7 次部署**（5 READY、2 ERROR）。两次 ERROR 均是 Windows Claude 模型分支触发的非目标预览构建。

## 已实施节约措施

1. **只用一个 Mac 工作树**：`interior/`；九工具 MCP、`ui://`、Viewer 和后端属于同一个仓库与同一条集成链。
2. **本地预检优先**：在一次 Git push 前跑完整 64+ Python tests、schema、ownership、manifest、solver、JS Syntax；不要每修一个文件就触发 GitHub Actions 和 Vercel 构建。
3. **GitHub Actions 保留 Windows/Ubuntu matrix**，但对仅改 Markdown 或 `docs/**` 的 PR 不运行；`cancel-in-progress: true` 已存在，重复推送同一 PR 会取消较旧 CI。
4. **仅隔离的 Vercel `interior-agent-preview` 项目设置 Ignored Build Step**：仅 `main` 与 `mac/openai-review-contract` 继续构建；Claude 模型生产分支及其他研究分支跳过构建。命令：`case "$VERCEL_GIT_COMMIT_REF" in main|mac/openai-review-contract) exit 1;; *) exit 0;; esac`。Vercel 文档指出跳过的构建仍会占用一次部署配额，不能把它当作零资源。
5. **正式域名和原始 `interior-mcp` 项目未被调整**，隔离 Preview 构建不会直接发布至生产，OpenAI 审核尚未提交。

## 已完成的 P0 安全开发

- 独立 Neon 项目 `interior-mcp` 的 **Preview 分支**已启用 Better Auth，生成独立 OAuth 资源基础（`neon_auth` schema、JWKS URL）；验证 `drafts` 零记录、存在 `owner_id`、没有旧 `secret_hash` 字段。
- **OAuth Provider 仍未启用**，登录/同意 UI 尚未落地，也未把完整 token 验证与生产数据库环境变量联到 Vercel。不创建无授权绕过的匿名 secret 兼容方式。
- 运行时九工具说明已纠正，`create_design` 在处理设计需求之前先执行 OAuth 授权校验。
- 清理旧的匿名迁移名称和过时的薄客户端桥接建议。新的授权设计只有一套 schema 和 MCP 工具面。

## 下面的不可跳过门禁

1. 完成 Neon OAuth Provider 的 login/consent、真实用户授权、scopes、issuer 和 audience 的真实登录测试；Preview 数据库、Viewer signer 由加密环境变量配置。
2. Claude 交付的 GLB 技术 QA → 有独立人工视觉/Browser 检查 → 选取可组成实景房间的一组版本化 GLB → 发布可验证远端文件。不可把 `candidate_verified` 冒称为已发布。
3. 真实 ChatGPT 内原生 `ui://` 卡片和 Viewer 真机、权限、恢复测试。工具契约冻结后才能提交 OpenAI，不得中途暗改送审声明。

官方依据：
- https://docs.github.com/en/billing/concepts/product-billing/github-actions
- https://docs.github.com/en/billing/reference/actions-runner-pricing
- https://vercel.com/docs/plans/hobby
- https://vercel.com/docs/project-configuration/project-settings
- https://neon.com/blog/managed-better-auth-oauth-provider-mcp
