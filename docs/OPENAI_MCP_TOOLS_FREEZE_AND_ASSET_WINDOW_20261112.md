# Interior MCP 先行提交、模型并行扩展：合同与验收门槛

**最新公网核对：** 2026-11-12 的实际 9 工具只读扫描成功，但 `furniture_ready=false`、匿名工具输出 Schema 缺失，ChatGPT 当前连接器会话终止；详见 [MCP 在线工具实测报告](OPENAI_MCP_LIVE_PROBE_20261112.md)。**不得将这份候选合同声明为已通过 OpenAI Scan Tools/已正式提交。**

**制定：2026-11-12。当前阶段是候选合同确认与提审准备，未向 OpenAI 正式 Submit for review。** 这不是仅凭 9 个工具名字就能直接发布的声明。

## 产品目标

- 用户向已有 ChatGPT/Codex Agent 说出设计需求，Agent 调用 Interior，不需要第二个 AI 聊天 UI。
- 单一规范 MCP 入口：`https://interior.world2.co/mcp`；房间尺寸厘米；图片理解留在 Agent，模型服务端只消费可信结构参数。
- 每个设计只通过 Viewer 查看授权 3D，不提供 GLB 源文件下载或 `export` 工具。
- Agent 由一个工具创建设计，之后逐项修改、增删家具、查看场景、撤销和删除；可用家具由后台已验收私有 Catalog 挑选，**新增家具不改变 MCP Tool Schema**。

## 推荐保持 9 个目的明确的 MCP 工具（当前已有候选合同）

| 工具 | 用户意图 | readOnlyHint | destructiveHint |
|---|---|---:|---:|
| `get_capabilities` | 查目前支持的空间与模型能力 | true | false |
| `create_design` | 创建一个用户私有设计 | false | false |
| `get_design` | 获取设计列表/某个设计的版本摘要 | true | false |
| `get_scene` | 查看已保存的场景结果及 Viewer 入口 | true | false |
| `refine_design` | 改尺寸、形态或部件及场景关系 | false | true |
| `add_furniture` | 新增已授权/可用家具 | false | false |
| `remove_furniture` | 移除指定家具 | false | true |
| `undo_design` | 撤销前次变更且保存新版本 | false | true |
| `delete_design` | 删除用户设计和历史 | false | true |

所有工具 `openWorldHint=false`：只操作授权私有设计和受控资产，不访问任意开放互联网。用户照片由外层 Agent 理解，不能在服务端谎称自动处理图片；实际工具根据实时能力返回 `needs_input`，不可猜测尺寸。

**合同证据：** `docs/contracts/openai_mcp_v3_noauth_candidate.json`，`cloud/main.py` 及 `cloud/anonymous_mcp.py`。旧 Windows `mcp/interior_mcp/server.py` 还声明 15 个本地工具，包含 `export`，不能误把这个遗留版本送审。

**身份策略选择：** 优先采用已定义的 OAuth 2.1 用户授权路径，按 read/write/delete scope 验证所有私有设计操作。匿名设计虽已实现独立 `design_key`，但 secret 出现在创建工具结果与后续输入，未通过正式审查前不应将匿名路径直接等同于符合 OpenAI 公共提审的私有写入授权合同。必须实际扫描最终服务器返回的 9 个工具 Schema/annotations/auth metadata 再决定提交版本，不能将源码候选 JSON 视为线上扫描结果。

## 当前实际状态与前置事项

| 检查 | 目前证据 | Gate |
|---|---|---|
| 工具候选合同 | 已定义 9 个工具，源码内有注释与本地合同测试 | 需最终服务器 Scan Tools、正/负场景、行为一致性 |
| 公网 HTTPS / 域名 | Vercel `interior-agent-preview` 最近一次部署 READY，`interior.world2.co` 已与该项目域名关联 | READY 只证明部署，不证明公开生产域名的 MCP、数据库、OAuth、Viewer 全通 |
| 真实 GLB 首发资产 | `cloud/manifest.json` 包含 **90 条本地候选资产记录、0 条 public_url**；S0 Blender Registry 另有 **88 条 Form 源码**，统计口径不同 | 独立技术 QA、视觉 QA、asset stage、云端 GLB、可视化 E2E 通过后才能宣称首发模型可用 |
| 持久状态/OAuth | 仓库已有 JWT/OAuth verifier 与 owner scope 逻辑；既有 readiness 文档指出真实 OAuth/DB 客户端 E2E 尚未验收 | 真正的独立数据库、签名配置、登录流程及 owner 权限越界负例 |
| Viewer | 已有内嵌卡与只读 Viewer 代码 | 真实客户端渲染、刷新、手机查看及过期访问测试 |
| OpenAI 提交前置 | 需组织/企业身份验证、`api.apps.write`、合规 Logo、隐私政策、服务及支持 URL | 在 Dashboard 中逐项核验，不能从 GitHub 代码推定完成 |

**因此不建议现在就按“88个已可用模型”对外提交。** 可先在固定合同的基础上补齐一组真实已经过技术/视觉审查并上云的 GLB，确认两个 Agent 客户端完整调用，再上传插件包和扫描工具。无需等到生产满 500 个后才送审。

## 提交流程（不臆造两周官方 SLA）

1. 选定一套公开工具合同及授权策略；正式云端服务端通过 `tools/list`、请求 Schema、MCP UI resource 验收。
2. 检查固定公开域名的真实 HTTPS MCP 与 OAuth/匿名选择；真实数据操作必须由服务器鉴权。
3. QA 审批首发家居模型、云端私有资产访问与 Viewer，验证真实可装修场景不是空房间。
4. 准备带 Logo、Description、Privacy Policy、Terms/Support、联系方式及 5 个正向、3 个负向实际可复现案例的 Plugin ZIP；通过 Dashboard 的插件提交流程连接 MCP、域名验证、Scan Tools、处理自动检查问题后提交。
5. 保存最终 Submit for review 回执及版本 ID。**只有 Dashboard 明确显示 In review 才能声称已经交给 OpenAI。**
6. 正式审查期间发布新 QA 通过的 GLB 到私有 Catalog，不改变已扫描公开工具名称、输入输出 Schema、注解或鉴权语义；有必要改工具则按官方版本审核规则处理。

官方审核时长**不固定**；“约两周”是我们安排夜间生产的预算假设，不是官方保证。

### 5 正向、3 负向验证范围

采用已有 `docs/OPENAI_SUBMISSION_READINESS_20261111.md` 中的逐项示例：能力查询、真实家居设计、单件尺寸修改、添加并移除家具、撤销与删除；负例是缺尺寸不得猜、他人设计越权不得访问或删除、禁止下载所有私有 GLB 和生成器源码。每个都须在真实客户端及服务器上有通过凭据，不以单元测试 mock 代替。

## 与模型生产的并行关系

生产计划在 `docs/MODEL_FIRST_500_10_NIGHTS_V1.md`，机器清单为 `catalog/model_500_priority_plan.v1.json`。每晚目标 50 个**新增独立首个参考模型**，10 晚目标 500 个；原有 88 个先验收、无需重复生产。当前 500 中仍有几何/Form 依赖，必须在相应夜晚前解阻。审核期间可以动态增加已批准资产，但工具 Schema 保持不变。

**本次没有实际执行 OpenAI 提交、改 DNS、配置新 OAuth 生产秘钥、修改 Neon 正式库、迁移旧 S2 队列、启动 Blender，也没有把候选模型伪装为已发布。**

## 官方准则

- https://developers.openai.com/plugins/deploy/submission
- https://developers.openai.com/plugins/deploy/app-review
- https://developers.openai.com/plugins/build/auth
- https://developers.openai.com/plugins/plan/tools
- https://developers.openai.com/plugins/plugin-guidelines