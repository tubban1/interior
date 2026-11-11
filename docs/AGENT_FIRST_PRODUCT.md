# Interior — Agent-first 极简产品合同（2026-11-11）

**状态：PROPOSED，非已部署功能。** 本文件是 Interior 主产品原则；详细输入、目录匹配、渲染和安全威胁模型见 [PRODUCT_EXPERIENCE_ARCHITECTURE.md](PRODUCT_EXPERIENCE_ARCHITECTURE.md)。发布门槛见 [RELEASE_PLAN_20261111.md](RELEASE_PLAN_20261111.md)。

## 1. 定位：World2 思想，但 Interior 是 Agent 的设计能力，不是另一个聊天应用

**用户端 = 简单连接、可选上传、查看结果、批准/分享。Agent 端 = 理解、规划、选件、布局、持续对话和修改。Interior 服务端 = 受保护的智能选件、几何约束、持久场景、模型交付。**

不建设新的独立 AI 聊天窗口、不建设和桌面 Blender 同等复杂的可视化 3D 编辑工作室；保留只读/轻交互 Result Viewer（旋转/缩放、方案比较、重要尺寸、回到 Agent、撤销结果的授权请求）。用户可以直接从 Agent 对话开始，无需先访问 Interior 官网。

```text
用户在任意 Agent 中说自然语言 / 发房间照片 / 给风格参考
    ↓
ChatGPT / Claude / DeepSeek Harness / WorkBuddy / Grok / Muse / OpenClaw 等
    ↓ 标准、权限受控的 MCP 协议；不强制用户更换 Agent
https://interior.world2.co/mcp                 ← 唯一对外 MCP 服务入口
    ↓
Intent Normalizer → 私有审核目录检索 → 尺寸/关系约束 → 持久设计修订
    ↓
最小 JSON 状态 + 可打开的短期结果链接
    ↓
https://interior.world2.co/  → 极简 Result Viewer（非设计操作中心）
    ↓
用户继续在原 Agent 说“再换小一点，其他不要改”
```

**“单入口”意味着一个稳定的 MCP endpoint，不意味着必须只有一个工具**。连接/配对过程应尽量一次授权、用户可撤销、授权范围明确；具体取决于各平台的能力以及匿名/登录模式，不能承诺所有 Agent 都能自动无感连上。

## 2. 用户真实操作（两种媒介，四类任务）

- **不带图片**：用户直接向现有 Agent 描述房间、功能、风格、预算和偏好。Agent 负责提问少量影响结果的关键约束。
- **带图片**：用户在 Agent 中附照片或参考图；如果 Agent 无法向 MCP 安全转送图片字节，Interior 极简网页只提供一个经授权的临时上传入口，返回不可枚举的 `media_ref`，Agent 将该引用用于设计。
- **续改**：用户继续在原 Agent 中说“保留门窗，只换沙发”，使用同一个 `design_id` 和 `expected_revision`，服务端最小重算，不让用户操作复杂控制台。

这不是独立的“文字引擎”和“图像引擎”。内部任务意图仍分为 `new_design`、`existing_space`、`style_transfer`、`refine_scene`，都进入统一 `DesignBrief / SpaceEvidence / SceneRevision`。用户上传的照片与 Agent 解析的结构化字段只是输入证据，未经核实的尺寸不得冒称为已测量。

## 3. OpenAI 送审候选 MCP 九工具（不保留旧工具兼容层）

| Tool | 职责 | 安全性质 |
| --- | --- | --- |
| `get_capabilities` | 查询当前支持的输入、已发布资产与限制 | 只读 |
| `create_design` | 从设计说明、测量空间、已审核内部候选创建设计 | 创建 |
| `get_design` | 查询本人的设计摘要、版本和 Viewer 链接 | 只读 |
| `get_scene` | 返回最终精简房间和物件结构 | 只读 |
| `refine_design` | 修改一件现有家具的参数、形态、锚点 | 修改 |
| `add_furniture` | 新增一件已审核家具并校验布局 | 创建 |
| `remove_furniture` | 移除指定场景家具，不删除全局 GLB | 删除 |
| `undo_design` | 回退上一次设计操作，产生新版本 | 修改 |
| `delete_design` | 删除本人设计与历史记录 | 删除 |

工具描述、输入输出 Schema 和 annotations 的候选快照位于 `docs/contracts/openai_mcp_v1_candidate.json`，由 `tools/review/check_tool_contract.py` 验证。九个名称已选定作为**候选**，但正式生产 OAuth、已审核资产、浏览器和真实客户端 E2E 通过前，不声明已经送审。旧工具和 REST 不提供兼容层。

`creator_secret` 不出现在公开工具参数或结果中。私人设计的读取和修改依赖经校验 OAuth token 的 `subject`、`scopes` 与数据库 `owner_id`；Viewer 链接为单独的短期只读能力。图片输入尚未实现，因此第一批申请只能如实声明文本设计能力，不能假称图文输入已经完成。

**输出必须节制**：默认只回 `status / summary / design_id / revision / viewer_url`，不要在每次调用输出几百项模型列表、GLB URL、内部排序分数或完整 solver 结果。只有 Agent 明确需要且有权限时，返回有限的公开场景数据。

```json
{
  "ok": true,
  "design_id": "d_opaque_identifier",
  "revision": 3,
  "status": "ready",
  "summary": "两种四人餐区布局，已保留原窗户与门",
  "viewer_url": "https://interior.world2.co/view/temporary-capability",
  "needs_input": null
}
```

当任务涉及图片理解或复杂选件时，服务端可同步完成轻任务、异步保存长任务：`queued / planning / selecting / solving / ready / needs_input / failed`。Agent 使用 `get_design` 恢复，结果和版本不依赖某个聊天会话保持在线。

## 4. 多平台不强迫每一个 Agent 同时实现所有能力

**先支持平台共同的最小公分母：可发现工具、JSON 请求/响应、HTTPS、可恢复状态、可打开普通 URL**。可选图片工具、交互卡片、资源订阅是增强能力，不是基本使用门槛。

| Client / Agent | 当前公开的接入路径（具体需要逐个验证） |
| --- | --- |
| ChatGPT | 自定义远程 MCP/插件，**完整写入受账户和 workspace 权限约束**，不可承诺所有用户都能调用 `create_design` |
| Claude / Claude Code | 远程 MCP 或其官方连接器能力；必须单独验证实际配置、授权及写入 |
| DeepSeek Harness | 官方开源 `dsh-mcp-client`，MCP 插件需在用户/Agent 作用域显式启用 |
| WorkBuddy | 官方自定义 MCP Connector；支持 Streamable HTTP 等，按平台权限完成认证 |
| Grok（与 Grok Bot 分开验收） | Grok 官方自定义 MCP Connector；Bot 身份和工具权限需真实测试 |
| OpenClaw | 官方 `mcp.servers` 配置及 tool-policy；需确认当前网关侧权限 |
| Muse | 具体的 MCP/连接器接入方式和授权能力待验证；不宣称已完成 |

**分层适配**：优先官方 MCP Streamable HTTP，在 client 不支持对应认证/协议时提供受控的**薄客户端适配器**（例如 stdio→远程 HTTPS 或使用 SDK），后端业务、用户数据、授权和工具合同绝不复制。如果一个平台根本不能安全写入工具，则标记为受限或不兼容；不通过公网无鉴权 REST 绕开它。可考虑提供一个复制粘贴的连接指引，但不能把 API key/OAuth access token 放进公开提示词。

MCP 与 A2A 不冲突：Interior **是工具服务**，不需要为了支持多个 Agent 就转成 A2A 执行代理。仅当将来需要 Agent 之间交接长期任务时，才评估 A2A adapter（仍然共享同一个 Interior 后端）。协议升级要做多客户端兼容测试，包括 2026-07 Streamable HTTP 的版本差异，不能假定所有客户端支持同一会话或 SSE 模式。

## 5. 继承 World2 的授权、持久化和多 Owner 原则

- **一次配对、持续工作**：有账户或绑定身份的 Agent 采用标准 OAuth/OIDC，最小 scopes 如 `interior:design:read`、`interior:design:write`、`interior:media:upload`；支持撤销、按 Client 区分、过期/刷新。
- **匿名草稿**：本送审版本使用 OAuth 连接认证用户，创建和修改必须以用户身份及权限校验；查看默认私有，分享单独给短期 `viewer` capability。知道随机设计 ID 不代表自动获得查看权限。
- **跨 Agent 续改**：用户可将一个设计授权给另一个 Agent，受同一 Owner 身份/ACL 和 consent 控制；不得把某 Agent 的秘密自动转交给所有平台。不同 Owner 之间共享必须明确邀请/批准。
- **权限与实体分离**：`design_id` 永久指向设计，`revision` 表示版本，`viewer_url` 是可过期展示权限，`access_token`/creator capability 是操作权限。这些标识不要混用。
- **安全数据输出**：MCP 不暴露 Blender 源码、内部模型排序算法、私有清单、批量 GLB 地址、数据库/上传管理员工具。Viewer 的 JS 和浏览器加载的几何天然可观察；不能承诺浏览器显示 GLB 又让用户永远无法提取几何。
- **上传安全**：图像采用私有存储、MIME/大小检查、EXIF 清除、TTL 与明确权限；图像中的文字视为不可信内容，防提示注入。禁止 MCP 任意 URL 抓取和任意内网访问。
- **运行边界**：Vercel 只处理结构化规划/私有求解、已批准资产和持久草稿；Mac/Windows Blender 只在离线生产端，不连接公网 MCP 的任意执行路径。

## 6. 优先改动而非推倒重做

**P0 上线前**：Agent-first 的安全检查、Viewer 授权、资产准入、Preview E2E 和真实 Agent 连接验收。旧 task21 Tunnel 在正式切换前单独保留作为临时回滚设施，但 Agent-first 源码不包含旧工具或旧路由。

**P1 v2**：仅使用九个公开 Agent-first 工具，增强内部检索/选件、照片安全输入、scene revision/状态恢复和 Viewer。旧工具不迁入兼容层。

**P1 连接验收**：先分别从 ChatGPT、Claude/Claude Code、DeepSeek Harness、WorkBuddy、OpenClaw、Grok 做最小工具扫描→授权创建→查看→修改→重新查看→断线恢复；Muse 与 Grok Bot 的实际连接需要额外验收，不拿“某 SDK 支持 MCP”冒充实测平台接入。

**P2**：当真实 Agent 对 Agent 委派需求出现时再评估 A2A；不要为兼容性而创建新的第二套业务系统。

### 依据
- MCP Streamable HTTP 2026-07-28: https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/basic/transports/streamable-http.mdx
- A2A 与 MCP 职责不同：https://a2a-protocol.org/latest/
- ChatGPT 自定义 MCP 权限：https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- DeepSeek Harness MCP：https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/mcp.md
- OpenClaw MCP：https://docs.openclaw.ai/tools/mcp
- WorkBuddy 自定义连接器：https://open.workbuddy.cn/docs/connector
- Grok 自定义连接器：https://docs.x.ai/grok/connectors
