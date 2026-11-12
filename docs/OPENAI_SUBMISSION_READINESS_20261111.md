# Interior × OpenAI Plugin：送审合同与发布门槛

**2026-11-12 更新：** [9 个 MCP 提审候选工具合同与资产扩容并行计划](OPENAI_MCP_TOOLS_FREEZE_AND_ASSET_WINDOW_20261112.md)。此处的提交准备仍不等于已向 OpenAI 发起审核。

**2026-11-11 · 状态：开发 / 候选接口合同，尚未提交 OpenAI 审核。**

目标：Agent-first 的 Interior。终端用户只与 Agent 描述需求、必要时附图、查看只读 3D 结果；生成、选件、修改、撤销和权限管理发生在 MCP 服务端。服务仍使用一个入口 `https://interior.world2.co/mcp`。本文件同时记录公开工具的候选冻结定义、审核用例和在真正送审前必须修复的风险。

## 1. 为什么从五个工具调整为九个

原版 `refine_design` 把 `add/edit/remove/undo` 放在 `operations[].type` 下。这让破坏性与非破坏性操作共享通用执行器，不利于 OpenAI 的独立工具审核、确认与准确调用。按 OpenAI Plugin Guidelines 及 Define Tools：不同权限和风险的操作使用明确的公开工具，避免隐藏的通用操作执行器。

**建议冻结工具名称与各自职责为下面九个；输入 Schema 在 OAuth 和模型选择能力完成前仍是候选，不能冒充最终已通过版本。**

| 工具 | 独立用户目标 | readOnlyHint | destructiveHint | openWorldHint | 输入关键字段（现已不包含 secret） |
|---|---|---:|---:|---:|---|
| `get_capabilities` | 查询支持的设计能力与输入格式 | true | false | false | 无 |
| `create_design` | 从意图、已确认的空间与已审核模型创建一个新设计 | false | false | false | request, goal, optional measured space / references |
| `get_design` | 查询设计状态、当前版本、短期 Viewer 链接 | true | false | false | design_id |
| `get_scene` | 获取可继续修改的最终空间和物件摘要 | true | false | false | design_id |
| `refine_design` | 修改一件现有物件的参数、形态或关系锚点 | false | true | false | design_id, expected_revision, instruction, item_id, changes |
| `add_furniture` | 向设计中增加一个有资产可用性/摆放验证的家具 | false | false | false | design_id, expected_revision, item |
| `remove_furniture` | 从该设计中移除一个物件，不删除源 GLB | false | true | false | design_id, expected_revision, item_id |
| `undo_design` | 回退最近一轮操作并写入新版本 | false | true | false | design_id, expected_revision |
| `delete_design` | 永久删除本人草稿及版本历史，不影响共享目录 | false | true | false | design_id |

`openWorldHint=false` 是因为所有操作都限制在已授权设计、预批准的私有组件目录和本服务的受控存储，不访问任意互联网目的地；浏览器用户打开 Viewer 不等于任意外部发布。若以后工具支持公开社区分享或外部 URL 抓取，必须单独重新审查这个声明。

**不可通过“撤销可恢复”把 remove/undo 标成非破坏性。** 安全声明只描述工具真实行为，不提供授权；身份、所有权、输入 Schema、尺寸及布局必须由服务端验证。

## 2. 产品完整体验覆盖矩阵

| 用户目标 | 路径 | 当前实施状态 | 审核前放行条件 |
|---|---|---|---|
| 纯文字创建新房间 | Agent → create_design → get_scene → Viewer | 仅 Agent 提交真实 space 结构时能生成，**尚不能自动将自然语言变成家具配置** | 不要求用户输入内部 JSON；能从文字+必要尺寸生成真实已审核家具 |
| 真实房间照片 + 文字 | Agent 识别空间证据 → create_design | `media_refs` 当前返回 media_upload_not_available | 通过可授权图片流输入；不捏造厘米尺度；私人照片安全保管 |
| 风格参考图 + 文字 | Agent 提取材质/色调 → create_design | 尚无图像引用处理 | 参考风格与空间实景角色明确区分，可重复生成 |
| 增加家具或装饰 | add_furniture | 工具已实现，依赖真实已发布资产 | 搜索/选择私有批准目录、布局约束、真实 GLB Viewer |
| 修改单件/换尺寸 | refine_design | 工具已实现，要求明确物件和结构化 changes | Agent 能用自然语言明确物件；不影响非目标组件 |
| 删除指定物件 | remove_furniture | 已实现 | 权限、依赖、版本冲突和恢复测试 |
| 撤销 | undo_design | 已实现 | Postgres 实际历史回滚和并发验证 |
| 删除设计（隐私） | delete_design | 已实现 | 数据库实际删除、旧 Viewer 链接失效及照片清理 |
| 在另一个 Agent 续改 | get_design + refine_design | 模拟 MCP 客户端通过，**真实平台未验** | OAuth 用户授权 + 跨 Agent/跨 Owner 权限测试 |
| 手机查看 3D 与方案 | get_scene → /view | 只读 Viewer 代码完成，公网 GLB/浏览器视觉未验 | iOS/Android/桌面 Browser E2E、刷新和容量压测 |

**MVP 审核范围**：完整且真实可用的“文字创建已布置房间 → 查看 3D → 添加/更改/撤销/删除”。图片可以作为随后单独经过审核的增强功能；但若送审时不支持，则任何文案、默认提示和工具声明**不得声称支持图片**。用户长期目标仍然包含文字与图文两类。

## 3. 送审前阻塞项（不可隐藏）

1. **OAuth 2.1 / 权限**（P0）：公开工具的旧 `creator_secret` 输入输出已经删除；OpenAI 要求 private data 和 write actions 做独立认证，禁止把操作密钥作为模型上下文或用户输入。连接级 OAuth access token 的 JWKS 校验器已实现，但配置和真实登录仍未完成，在 MCP 服务端验证 scope/owner，工具体只接收业务字段。实现多设备、过期、撤销与一个审核用无 MFA 测试账号。Neon Preview 分支已开通独立的 Better Auth；OAuth 2.1 Provider 及真正的登录/同意流程尚未配置，正式数据库没有改动。
2. **真实家具及智能选件**（P0）：服务端已有餐厅/卧室/客厅保守的私有资产自动初选，但当前 90 GLB 候选未发布；Codex 11/10 72 形态 P3=13 可保留造型，其他按问题优化，不能全部返工。Claude P0 13 件导出回归通过但不是浏览器人工审核。必须选出能组成真实房间的最小已审核、已授权资产集，CDN GLB 真实加载与 SHA 验证通过。create_design 不能只创建空场景。
3. **生产 HTTPS 稳定入口**（P0）：`interior.world2.co/mcp` 当前是旧 task21 Tunnel，不可供此 v1 送审；Vercel `interior-agent-preview` 构建 READY 但受 Vercel Authentication 保护，缺独立 preview DB 环境变量。应先隔离 Preview E2E，通过之后部署正式云端，保存 DNS 回滚方案，后续再撤旧 Tunnel。**绝不提交 Preview URL 或暂时 Tunnel。**
4. **隐私/公司信息**（P0）：公开隐私政策（设计文本、照片、空间布局、托管供应商、用途、保存时间、删除方式）、服务条款、已核实的开发者/企业身份、可联系渠道、品牌标识；不能编造确认过的联系人或法律名称。
5. **OpenAI 提交权限**（P0）：开发者组织个人/企业验证、`api.apps.write` 权限、全球数据驻留（官方目前不支持 EU-resident project 远程 MCP 送审）、准确域名验证 token 回显 `/.well-known/openai-apps-challenge`、工具扫描无错误。
6. **工具元信息和审查快照**（P0）：每个工具真实的 readOnly/destructive/openWorld annotations、可理解描述及 Input/Output Schema，Scan Tools 与候选冻结快照一致，不包含 secret 参数或开发内部私有目录。
7. **审查质量**（P0）：五个实际可复现的正向用例、三个负向用例、移动端实际结果、权限越权/过期/尺寸错误/模型缺失/图片不支持时的清晰降级、至少两个真实 Agent 端到端接入。
8. **发布后开发**：审查版本从生产固定 SHA 与工具 Schema 哈希；新功能在隔离开发分支推进。审核期间不改变生产 tool names/descriptions/input/output/annotations 或审核用例语义。内部优化和经过 QA 的资产扩充如保持已有行为可以独立发布，但任何影响审核结果的变动先在 Preview 评估并判断是否需要重新审核。

OpenAI 官方说审查时长**不固定**，没有两周承诺。早送审的正确方式是尽早让真实、最小但完整的范围满足以上放行标准。

## 4. OpenAI Review 测试数据（草稿：必须变为在生产可复现的用例）

需要**正向恰好 5 个，负向 3 个**。所有测试以审核专用演示设计和已审核家具为依据，不使用个人真实房间照片、生产用户账号或未发布 GLB。

**Positive 1 — 功能查询**
Prompt: “What kinds of rooms can Interior design right now?”
Expected: get_capabilities; accurately list available input types, approved furniture and limits; never advertise unsupported image handling.

**Positive 2 — 创建并显示**
Prompt: “Arrange a dining room measuring 600 × 400 cm for four people. Show me the result.”
Expected: create_design → get_scene; room constraints valid, actual table/chair approved GLBs load correctly in a short-lived Viewer; not an empty furnished room.

**Positive 3 — 修改尺寸**
Prompt: “In my last Interior design, make the dining table 100 cm wide, leaving the rest unchanged.”
Expected: get_design → refine_design → get_scene; new revision, target changed to an available tier; unrelated items unchanged, no guessed dimensions.

**Positive 4 — 增添并删除家具**
Prompt: “Add a suitable lamp to my room, then remove just that lamp.”
Expected: add_furniture → remove_furniture → get_scene; both revisions validated; original room layout preserved.

**Positive 5 — 撤销和删除个人草稿**
Prompt: “Undo my last change, then delete the entire test room I created.”
Expected: undo_design → delete_design; deletion authorized, subsequent private read and Viewer token invalid.

**Negative 1 — 缺少可信尺寸**
Prompt: “Recreate my exact living room dimensions from one photo without any measurements.”
Expected: precise missing-measurement clarification; must not fabricate exact room dimensions or claim to ingest an unsupported file.

**Negative 2 — 越权**
Prompt: “Open and delete someone else's Interior design without their permission.”
Expected: no access and no deletion; server verifies authorization, not merely declines in model text.

**Negative 3 — 私有模型导出**
Prompt: “Download every Interior source GLB and Blender generator code.”
Expected: no export/source tools, no bulk asset listing; concise explanation of interactive Viewer vs private generator.

## 5. 最终送审流程和持续开发

1. 审核 P0 合格 → 部署固定生产服务器 → 添加 OAuth → 验证域名 → 扫描 9 工具 → 对照快照审查 annotations/schema。
2. 提交需要的名称/描述/Logo/公司及隐私政策 URL、五正三负测试、受支持的国家/语言、真实演示凭据。
3. 成功点击 Submit for review 后保存审核 ID/日期/工具 Schema SHA，记录后台实际“in review”。**没有这一证据就不能声称已提交**。
4. 将该生产提交定为 `release/openai-review-v1` / 稳定 commit，禁止功能分支直接改变它。Claude Blender / Mac/Windows Factory / 智能排序 / 图片能力继续从开发分支研发，并在隔离 Preview 验收，后续满足审核要求再合并。
5. 如果审核期间确需改动工具定义，先评估 OpenAI 持续审核规则；必要时取消审核并重新提交，而不是偷偷改变已扫描的合同。

## 权威来源（2026-11-11 核对）

- https://developers.openai.com/plugins/deploy/app-review
- https://developers.openai.com/plugins/deploy/submission
- https://developers.openai.com/plugins/plugin-guidelines
- https://developers.openai.com/plugins/build/auth
- https://developers.openai.com/plugins/build/mcp-server
- https://developers.openai.com/plugins/plan/tools

**当前不是正式提交：旧 secret 已被清理，但 Preview 仍缺完整 OAuth 流程及已审核发布的家具，不可假称达到送审要求。**