# Interior 公共域名接通与旧 Tunnel 清理（2026-11-11）

## 现场变更（真实已执行）

- Cloudflare DNS：只修改 `interior.world2.co` 的原 CNAME 记录 `c736b095a82b2395a2d63bef9b4a72d8`，从 `655b9642-a7a3-4bdb-93b8-706951ee71b4.cfargotunnel.com` 改为 Vercel 指定 `fbc8240a3b106e26.vercel-dns-016.com`，DNS only，TTL 60。Bloomroom 和 World2 的其他记录未动。
- Vercel：只在独立 `interior-agent-preview` 项目关联 `interior.world2.co`（Git 分支 `mac/openai-review-contract`）。Vercel 域名验证成功，DNS misconfigured=false；为了给用户直接测试，关闭该独立预览项目的 Vercel SSO 页面拦截，**不涉及 OAuth/Owner 的业务访问控制**。
- Windows：停止唯一旧 `interior_remote/bin/cloudflared.exe`（PID 28752），确认没有 Tunnel 相关服务/计划任务，删除 `_ops/interior_remote/` 的原二进制、Token 及探针。Windows Blender/Claude/Night Factory 未动。
- Cloudflare：检查 `interior-windows` Tunnel `655b9642-a7a3-4bdb-93b8-706951ee71b4` 的唯一 ingress 是 `interior.world2.co` → `127.0.0.1:18765`，清理残留连接器 `b66bb9ee-ceff-470c-9f41-238e597f2fd5` 后删除该旧 Tunnel，API 返回 success。
- 运行时：生产域名 `https://interior.world2.co/` 返回实际 Interior HTML 200，`/health` 返回状态 JSON 200，`/viewer.js` 200。
- 服务：发现 `/mcp` POST 在原部署返回 503，原因是通用 HTTP 限流中间件同步依赖 Postgres 的 `rate_limits`，数据库出错会阻断握手及公开工具。代码改为独立的进程内有界请求限流，不再调用数据库；设计读取、写入和删除依旧需要经过 OAuth/Owner 认证及实际 Postgres 数据层。额外增加了“数据库不可用时 HTTP MCP 握手/工具发现/只读 capabilities 继续工作、无 OAuth 不可写”的真实 Streamable HTTP 回归。全局分布式限流仍需要在后续公共规模化前由 Vercel Firewall/边缘策略提供。
- 隔离 Neon Preview 分支确认 `rate_limits` 表为 0 行后删除此过时表；正式 Neon 分支未动。加密 Vercel `INTERIOR_PUBLIC_BASE_URL` 更新为 `https://interior.world2.co`，仅对 Preview 集成分支生效。

## 本次上线与业务验收的边界

- **公开网页 + MCP 协议入口**：可通过正式域名在线检查，ChatGPT MCP 连线要以真正的 `POST /mcp` 结果为准，不能只看 Vercel READY 或 GET /health。
- **设计操作**：在 Neon OAuth Provider 的登录/授权同意及真实 JWT 尚未接通之前，公开写入应主动拒绝，这是安全预期，绝不恢复 creator secret 或匿名写入。
- **3D 家具**：0 个已发布并 QA 审核的 GLB，不能声称已经能生成包含真实家具的房间。
- **ChatGPT 原生 `ui://`**：已存在 MCP 资源及本地浏览器测试，仍需用户端真实连接与远程资源验收。
- 单一 Mac 项目 `interior/` + 单一 Draft PR #8，独立 Vercel 项目暂用于正式域名用户测试；尚未合并主线，也未提交 OpenAI 审核。

本次记录不是对正式业务闭环的“通过”认证，只记录已核实的操作、HTTP 响应、待办和限制。
