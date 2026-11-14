# Interior 综合审计整改 F01–F11（2026-11-14）

基线：INTERIOR_P012_HOLISTIC_AUDIT_20261114.md、Issues #84、#85、#86。以下是实际实现、门禁及范围说明。既有 115 件 GLB、审核收据及匿名草稿不得更改。公开 MCP 的九个工具名称、顺序、输入 JSON Schema 均保留，工具标题和描述更新并重新生成候选审核快照（不是 OpenAI 已批准的版本）。

## F01 / P0 — 新 Form 首次发布 SHA 证据

tools/production/publish_ready.py 在 remote GET 和发布提案前强制核对 item.json 的 Stage-3 item_metadata evidence SHA、machine QA 的 item_metadata_sha256 及独立 admission.gates.geometry.item_metadata_sha256；同时要求与 GLB 同目录、无符号链接、完整有限 bbox min/max/size、正数和相符的物理外延、有效参数 tuple、机器 QA 对同一个 GLB SHA 的真实 Blender reimport bbox_cm 三维测量及 geometry gate 独立确认的 measured_bbox_cm；实际重导入与发布 meta 尺寸偏差超过 max(2cm,2%) 将被拒绝。审核后修改 JSON 会 fail closed，不接纳未签名的尺寸。负面测试使用完全合成的七门禁夹具；不是实际用户资产篡改。

以前未发布的旧 Stage-3 数据没有这些字段时必须回到真实 Blender 重导入、机器 QA 和独立几何审核重建证据，严禁在发布器中补造证明。已经发布的 115 件资产保持原哈希与门禁。

## F02–F04 / P1 — 完整多语言发现、分页和 tool-only fallback

Family 索引重新保存来源 2,973 Family 的中英文名称。family 查询合并已注册和候选 Form，去重并给每个 Form 单独的 published、native_source、design_only 状态，修复隐藏的 170 Family / 250 Form。搜索增加更可靠的中英文精确权重、可审查中文别名和分页 offset/next_offset；30 个定向中文样本均可在 Top8 找到一个真实本体内匹配 Family（不是所有语言的泛化保证）。支持 MCP read-only search-page URI 和 HTTP q+offset。

没有资源 API 的 tool-only Host 可调用现有 create_design 工具的 goal=catalog_search：
- request=中文搜索词，返回最多8项；
- request=family:armchair，brief.offset=0，分页候选与注册 Form；
- request=form:sofa/three_seat，获取一个真实参数合同。
其返回 saved=false，不写数据库，没有私有设计密钥。仍由创建设计工具的原有 write Hint 决定 Agent 是否提示用户确认，不伪装成独立 readOnly 工具。九工具输入 schema 未改变。

## F05 / P1 — MCP Title、isError

九个工具标题与说明经过审核快照更新；返回结构化 ok=false 时外层 isError=true，并保留 JSON 原有 error.code/message；needs_input、needs_generation 不视为实际工具错误。维护全量旧协议回归和现代协议回归。docs/contracts/openai_mcp_v3_noauth_candidate.json 是候选合同，未替代官方 Portal 审核。

## F06 / P1 — Agent 与 Editor 的 Token 成本分离

get_design 现在提供精简 objects：实际家具 ID、family、form、当前参数、位置、旋转、尺寸和 zone，不重复所有对象的完整参数 Schema。get_scene 的返回与 MCP App 完整参数控件继续兼容，用于需要真正编辑时按需调用。原 Viewer 只读、不可导出 GLB。

## F07 / 长期 — Global Semantic ID 的跨 Family 语义隔离

原 223 Form 的 1,237 参数定义继续完全等价。相同 name/type/unit 但跨 Family 的枚举选择集不一致时，不再误合并成单一 Global ID，而由 family 命名空间隔离，并保留逐 Form delta。新编译结果包含 494 实际语义规格、247 Family-scope、10 Trait、176 Family、223 Form Recipe 和 283 Form delta 字段。此变化不自动创建未审批的几何模型。

## F08 / 可用性 — 匿名安全重试、readiness、配额

可选 32–128 位 URL 安全随机 retry_token 随 brief.retry_token 提交到原有 create_design 输入中；服务端用已经配置的私有 HMAC signer 派生可恢复的 design_key，而不在数据库储存明文 key。Postgres owner+幂等键事务检查 semantic fingerprint。调用者必须保存同一 token、同一请求；签名密钥轮换必须预先保证旧 token 恢复路径。新 /ready 请求以 SELECT 1 测 DB、检查目录并返回 200/503；原 /health 保持不依赖 DB 的 liveness。

**外部权限阻塞**：已尝试读取 Vercel Firewall，当前 Vercel Connector 返回 404 Forbidden/No Access，提示重新授权 Firewall scope 或请项目 Owner 授权。当前 request_limit 仅 Vercel 实例级，不能宣称已经启用全球 WAF；上线后仍须由授权用户或运营人员补齐。DB 总容量暂时为 5000 活跃草稿，真实 DB 高压测试未执行。

## F09 / 依赖与模型元数据更新事务

锁定当前测过的直接 Python 依赖版本，CI pip check，并将 Family 索引、参数 compiler、全部 Family shards 的 --verify 和正式 sharded 核心集成回归纳入 Ubuntu/Windows 必选门禁。元数据同步的 --apply 采用全套 staging、新旧文件持久备份、fail-closed journal 标记、逐文件原子替换与读回；中途中断后在人工恢复前拒绝加载。python tools/onboard_model.py recover-source 可以恢复旧工件。跨文件发布整体原子性仍由 Git Commit+PR 完成，不夸大文件系统的事务保证。

## F10–F11 / Agent 与 2026-07-28 MCP

2025-era MCP 保持原 FastMCP 1.30.0 兼容。新增有限无会话 2026-07-28 adapter：server/discover、九工具、resources 和 prompts，强制每请求 protocolVersion/clientCapabilities + Mcp-Method/Mcp-Name，Base64 encoded URI 支持、HeaderMismatch -32020、resultType 和服务端 identity。未实现/未广告 subscriptions/listen、MRTR、代码执行。Mac 的包源无法安装官方 mcp 2.x；待可获得后需要用官方 SDK 和独立客户端做完整一致性验收。

ChatGPT 实际工具调用、权限隔离与 Chrome MCP App 已验证。Codex/Claude/Cursor/Gemini 尚未在各自真实账号的 Agent Host 端执行完整权限+编辑工作流，不能将协议兼容声称为各厂商审核通过。

## 发布验收规则

必须全量 Mac、Ubuntu、Windows CI 通过，人工确认新候选合同标题/描述与不变的输入 schema；发布后实测 /health、/ready、中文搜索、250 隐藏候选、九工具标题与错误语义、有限现代 MCP 入口、匿名创建重试及收尾删除，验收既有 115 GLB 不变。未经新元数据审核的未来 Form 必须被发布门禁阻止。

独立剩余权限工作：Vercel global Firewall 配置和外部 Claude/Cursor/Gemini 真机账号测试。在没有权限/账号的情况下不得宣称这两项通过。
