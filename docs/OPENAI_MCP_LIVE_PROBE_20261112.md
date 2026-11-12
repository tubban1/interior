# Interior MCP 在线工具只读核查（2026-11-12）

**读操作结果：协议已打通，但离 OpenAI 公共提审仍存在功能门槛。**

- 地址：`https://interior.world2.co/mcp`。
- 按 MCP Streamable HTTP `2025-06-18` 实际发起 `initialize`：HTTP 200，server `Interior`。
- 按 MCP `tools/list`：HTTP 200，**恰好 9 个工具**：`get_capabilities`、`create_design`、`get_design`、`refine_design`、`add_furniture`、`remove_furniture`、`undo_design`、`delete_design`、`get_scene`。
- `readOnlyHint` / `destructiveHint` / `openWorldHint`：**9/9 符合已选择的提交候选定义**。
- 9 个工具都有 `inputSchema`；**0/9 在当前匿名服务的实际 MCP `tools/list` 中暴露 `outputSchema`**。这是需核对/提升的合同质量项；不能因为本地 `docs/contracts/openai_mcp_v3_noauth_candidate.json` 有 Output Schema，就说实际在线暴露了。
- 无需私有数据，调用 `get_capabilities`：HTTP 200，`ok=true`；返回 **`furniture_ready=false`，`photo_upload_available=false`**，房间类型为 living、dining、bedroom、multi_use。
- 本次在 ChatGPT 内的已连接 Interior 插件上直接调用 `get_capabilities`，遭遇 `Session terminated`。这与公网原始 MCP 200 并不矛盾；可能是会话或客户端集成问题，尚未作出根因结论。
- Vercel 项目 `interior-agent-preview` 的部署曾显示 READY，但不能将 READY 等同于 OAuth/DB/Viewer 完整 E2E。

**依据：** 工具 `tools/production/probe_public_mcp.py`；脱敏的实际核查输出 `docs/evidence/openai_mcp_public_probe_20261112.json`。只发了 `initialize`、`tools/list`、`get_capabilities`，**没有创建用户数据、修改服务器或提交 OpenAI**。

## OpenAI 提交准入核对

| 前置门槛 | 当前结果 | 优先修复 |
|---|---|---|
| 9 工具名称、输入结构与安全注释 | 公网只读扫描 9/9 正确；实际匿名工具无 `outputSchema` | 选定唯一公开匿名/OAuth 授权路径，完善并核对工具元信息 |
| 实际可装修场景 | **未通过**：`furniture_ready=false` | 将已 QA 通过的首发 GLB 发布到受控资产托管，实测创建、编辑、Viewer |
| ChatGPT 真正可调用 | **未通过**：当前连接器会话终止 | 新会话+客户端 MCP 完整 E2E，核对真实授权流、错误与日志 |
| 用户数据权限 | 本次未测试写操作、跨用户访问、持久化 | 检查真实 OAuth 或匿名 `design_key` 权限边界与 reviewer 账号 |
| 5 正向/3 负向测试+演示 | 本次未执行 | 完整重放、视频及测试凭证 |
| OpenAI Submission Portal | **尚未提交** | 完成验证、企业或个人身份、资料和域名验证、正式 Scan Tools 再提审 |

**结论：** 不应再因为“已经有 88 个 Blender 源码 Form”就宣布具备提交资格。模型规模与 MCP 工具 API 可以解耦，但首发必须确实可使用；提交后可以继续上架 QA 通过的家具资产而不更改 MCP 工具合同。

官方提交要求：<https://developers.openai.com/plugins/deploy/submission> 和 <https://developers.openai.com/plugins/deploy/app-review>。官方未承诺固定两周审核时长。
