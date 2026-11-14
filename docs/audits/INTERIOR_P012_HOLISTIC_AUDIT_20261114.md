# Interior P0–P2 综合独立审计

审计日期：2026-11-14，瑞士时间。基线：main 1b2a35e9f922c662e14acd0931f6e3d0b69642db。范围：源码、Mac/Windows 门禁、真实生产 MCP、只读 Vercel 错误记录、离线故障注入、固定 2,973 Family 的 100,000 Form 容量模拟、临时设计并发/隔离。审计期间没有改动任何已发布 GLB、用户正式设计或密钥。详细本机日志位于 output/audit/p012_holistic_20261114（不提交原始日志）。

## 一、结论与边界

**已发布 115 个 GLB 的哈希/材质审计记录一致，原生 223 个 Form 的参数编译完全等价；九个工具签名未改变，当前设计创建、修改、撤销和跨设计权限隔离均正常。**

**尚不能将新 Form 自动接入宣称为规模化完全无阻塞：**下一次首次发布新 Form 应先修复元数据证据绑定问题（P0）。Family/Form 发现、多语言检索和跨 Agent 错误处理也需要修正（P1）。本轮是独立审计，未擅自修改生产功能。

## 二、实际测试验收

| 测试 | 证据/规模 | 状态 |
|---|---|---|
| 全量 Python 回归 | 371 项 | PASS |
| 生产分片专用 MCP/编辑兼容 | 30 项 | PASS |
| 旧参数编译 | 223 Form / 1,237 字段 | 223/223 PASS |
| 已发布资产与材质审计 SHA | 115 GLB / 115 资产 | 115/115 PASS |
| Chrome MCP App / Viewer | 桌面、移动、图标交互、无横向溢出 | PASS |
| 生产健康与 MCP 协议 | HTTP 200、版本 1b2a35e；九个工具、三个资源模板 | PASS |
| MCP 旧版协议 | 2025-03-26、2025-06-18、2025-11-25 | PASS |
| 2026-07-28 现代 MCP Era | 请求协商回退 2025-11-25；未实现原生无握手 | NOT SUPPORTED YET |
| 真实设计权限隔离 | 两个临时设计交叉读取/删除；错误 Key；无签名 Viewer | DENIED AS REQUIRED |
| 线上并发编辑 | 同版本同时提交两次材质修改 | ONE SUCCESS + ONE VERSION_CONFLICT |
| 清理 | 两个线上临时设计均删除 | PASS |
| HTTP 输入限制 | 不合法目录 ID/查询、体积超过 100KB、无效 Origin、Bearer | REJECTED AS REQUIRED |
| 分片破坏故障注入 | SHA 不匹配的 Family 分片 | FAIL CLOSED |
| 候选 Form 可见性 | 170 Family 的 250 个候选 Form 被隐藏 | FAIL |
| 中文检索烟雾集 | 30 项实际中文家庭需求词，其中 18 项无结果 | FAIL |
| MCP 工具错误语义 | 四个拒绝的操作内部 ok=false，但 MCP isError=false | ISSUE |
| 首次发布新 Form 元数据完整性 | 离线合成七门禁夹具，仅改旁边的 item.json 尺寸 | FAIL |
| Claude/Cursor/Gemini 真机运行 | 未连接真实第三方客户端 | NOT TESTED，不能宣称通过 |
| Vercel+Postgres 混沌/流量测试 | 为保护生产未注入数据库故障或高并发流量 | NOT TESTED |

Vercel 最近 24 小时错误聚合有旧部署的 2 次 300 秒 Runtime Timeout；最近 2 小时生产 error/fatal 日志查询无记录。不以此推断整个生产系统零错误。

## 三、实测问题与等级

### F01 — P0：新 Form 发布提案接受未审核的尺寸元数据

位置：tools/production/publish_ready.py。完全离线的合成 Stage-3 Ready/七门禁夹具，在 GLB、已签证明与原始 SHA 完全不变的情况下，修改 item.json 中 bbox：90×90×74 cm → 1000×1000×1000 cm。发布仍返回 remote_verified_manifest_proposal_not_live，manifest release guard 也通过，采纳了未经证明的尺寸。**这不是现有 115 件正式资产遭篡改的证据**，但会破坏未来新 Form 的尺寸、碰撞、布局可信性。

验收要求：将 item.json SHA、真实 Blender reimport bbox 和完整参数元数据绑定到独立准入；验收后篡改任何数值必须拒绝发布。跟踪 [#84](https://github.com/tubban1/interior/issues/84)。在修复前阻止下一件首次发布的 Form。

### F02 — P1：候选 Form 被隐藏

位置：cloud/catalog_discovery.py 的 family。当前逻辑只要 Family 有注册 Form 就丢弃候选清单。实测 **170 Family / 250 Form** 不可发现，例如 air_fryer/oven_style、armchair/recliner。解决方式为 native + candidate 合并、去重、逐项状态、统一 12 条分页。跟踪 [#85](https://github.com/tubban1/interior/issues/85)。

### F03 — P1：多语言检索和搜索分页不能满足 Agent

现有 substring 检索和约十个中文别名不够。30 个定向中文样本中，18 个为空，例如床头柜、洗衣机、儿童床、空气净化器；餐桌有无关的 mug、wok、tray 排在 table 前；茶几的 coffee_table 未入前八。该样本只是定向烟雾集，**不代表总体召回率**。搜索 has_more=true 时仍没有 offset/cursor。需增加多语言标签、别名、功能语义、稳定排序与分页，设置可量化的 hit@8/P95/Token 验收。跟踪 [#85](https://github.com/tubban1/interior/issues/85)。

### F04 — P1：tool-only Agent 无法直接使用新增资源模板

MCP resources/templates/list 的三个 URI 已在标准协议层通过，但 ChatGPT 当前实际提供给 Agent 的 Interior 工具只有九个 Tools，没有单独的 resources/read 操作。get_capabilities 仅告知资源 URI，不能保证无 HTTP/浏览能力的 Agent 真的能检索。外部 /api/catalog GET 是回退，不是模型直连 MCP 工具。需要在冻结工具的受审核兼容演进与专用 search 工具之间作一次明确产品选择，不能宣称所有 Agent 都支持完整 Form 检索。跟踪 [#85](https://github.com/tubban1/interior/issues/85)。

### F05 — P1：CI 缺失生产分片验证

.github/workflows/verify.yml 没有将三个生成器 verify（Family index、compiled parameter registry、Family shards）纳入必选门禁，也没有强制执行正式 sharded 模式集成测试。开发源模式下测试全部通过，但强行用 sharded 模式运行整个开发 compiler test 得到 7 ERROR + 1 FAIL（由于测试依赖仅开发模式存在的完整 source forms）；适用生产模式的 30 项实际 MCP/编辑集成测试全部 PASS。应拆分两套测试、在 Ubuntu+Windows 强制运行，并阻止失配分片发布。跟踪 [#86](https://github.com/tubban1/interior/issues/86)。

### F06 — P1：跨 Agent 元数据与错误标志

线上九个 MCP 工具的 title 均缺失。Anthropic Software Directory 政策要求适用 title 注解（这不等于 Claude 自定义连接器无法连接）。真实四个失败工具调用返回 JSON 内 ok=false / DESIGN_ACCESS_DENIED，但 MCP 结果 isError=false，可能导致依赖协议错误标志的 Agent 误判。应保持已发布 OpenAI 工具兼容，增加实际客户端兼容测试后再调整元数据和错误标志。跟踪 [#86](https://github.com/tubban1/interior/issues/86)。

### F07 — P1：get_scene 仍会重复大量参数合同

P0 只解决入口 Token。115 个已发布 Form 的单个 parameter_contract 实测最少 1.29 KB、中位 2.45 KB、最大 4.53 KB；系统允许 40 件家具，按中位数复制约 96 KB、按最大合同约 177 KB，还没算房间数据。**这是逐对象数据估算，并非已成功摆放 40 件物品的端到端观测**。建议普通 Agent 返回摘要、按需为选中对象返回编辑 Schema，MCP App 保留完整交互数据但不强迫模型消费。

### F08 — P2：全局参数语义治理未完成

当前编译器按 (name,type,unit) 合并：在 223 个 Form 内能精确通过 delta 恢复，但发现 **31 种字段**跨 Family 使用不同的 enum 集合，如 finish、frame、fabric、base。同名不代表相同结构/材质能力，未来需稳定语义 namespace、Trait 人工审查、跨参数约束与生成器操作证据，否则新 Form 虽能通过字段校验仍可能几何语义错误。

### F09 — P2：匿名任务可靠性、容量和限速

源码显示全局草稿 CAPACITY=5000、30 天 TTL、每次 psycopg 新建连接、创建时 PostgreSQL advisory lock，匿名设计生成一次性 design_key 且 create_anonymous 无调用方幂等键。Agent 传输超时可能创建孤儿草稿或重复任务，且密钥丢失后不能找回。request_limit 仅每实例窗口计数，不是全球 WAF；健康 /health 不会验证数据库可读写。需设计安全重试/幂等、分布式限流、readiness 指标、连接池/容量压测，未对真实数据库施加高压。

### F10 — P2：依赖与发布流程可重复性

生产 mcp==1.30.0 固定，但 FastAPI、psycopg、httpx 等为范围约束而非 lock；CI Python 3.14 与生产安装不保证完全一致。tools/onboard_model.py --apply 逐文件替换分片、源与编译文件，若中断可能产生局部不一致。需要锁定依赖/SBOM、整体候选目录/原子提交、失败回滚和重跑幂等。

### F11 — 长期：现代 MCP 双时代与宿主 UI

2026-07-28 协议无握手时代尚未原生实现，测试初始化请求回退到 2025-11-25。保留当前 2025-era 客户端的兼容路径，待新协议成熟后做双时代验收。嵌入式 MCP App 的工具调用/工具确认与 Cursor、Claude、Gemini 的实际行为并未跨宿主验收；独立只读 Viewer URL 仍是通用退化方案。

## 四、按 Agent 的合规自查

| Agent / 运行环境 | 官方声明支持与当前证据 | 本轮状态 |
|---|---|---|
| ChatGPT Plugin / Apps | 已上线 9 Tool，实际 create/add/refine/get_scene/undo/delete 测试、UI 及 CSP、私有 Key/签名 URL 均验证；新资源模板不等于工具 | **基础流程 PASS；目录发现与错误语义需要补强** |
| Codex CLI | 本机有 codex-cli 0.166.0，HTTP MCP 公开协议已通过；没有运行 Codex 模型任务 | **协议候选兼容；真实 Agent 执行未验收** |
| Claude / Claude Code | 官方支持公网 443 Streamable HTTP 和 No sign-in 自定义连接器；Anthropic Directory 要求标题和 Token 节约 | **静态合规部分通过；title / isError / 真机待处理** |
| Cursor | 官方支持 HTTP MCP、Tools、Prompts、Resources、MCP Apps 与工具审批 | **协议兼容预测；Cursor 产品端没做真机验收** |
| Gemini CLI | 官方支持 Streamable HTTP、工具、资源和提示；会清理部分 JSON Schema 特性，审批规则不同 | **协议兼容预测；Gemini CLI 产品端没做真机验收** |
| 通用 MCP | 2025-03-26、2025-06-18、2025-11-25 握手与列工具/资源/提示通过 | **PASS；现代 2026 版本尚未完成** |

官方核对依据：
- [OpenAI 审核要求](https://developers.openai.com/plugins/deploy/app-review)
- [OpenAI 安全与隐私](https://developers.openai.com/plugins/guides/security-privacy)
- [Anthropic 软件目录政策](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy)
- [Claude 远程 MCP 连接器](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)
- [Cursor MCP](https://cursor.com/docs/mcp)
- [Gemini CLI MCP](https://geminicli.com/docs/tools/mcp-server/)
- [MCP 规范草案](https://modelcontextprotocol.io/specification/draft/changelog)

## 五、容量规划与长中短期验收

本地仅对 100,000 个**合成 Form 标识、固定现有 2,973 个 Family**做规模测量，而非假装真 Blender 模型已生成：instrumented Python 索引构建约 20 ms，目录搜索约 98–107 ms，Family 分页约 1.9 ms，compact capabilities 约 3.1 ms、响应约 1.2 KB。tracemalloc 会增加开销；这不是 Vercel 端到端或高并发 SLA，必须补数据库/真实生产负载测量。

- **短期 / 下一件新 Form 首次发布前**：F01 必须阻塞并完成哈希绑定+负面回归；F02 恢复 250 被隐藏候选；F05 CI 强制三种 verify 和正式分片测试。
- **中期 / 更多 Agent 大规模连接前**：F03 多语言 hit@8、cursor 搜索，F04 tool-only fallback，F06 清晰 MCP 错误与标题，F07 Agent/View 分离，F09 幂等与分布式限流/readiness。真实接入至少 ChatGPT、Codex、Claude、Cursor、Gemini 各一组场景。
- **长期 / 30k–100k Form 前**：F08 语义 namespace 与约束 DSL；F10 元数据事务、SBOM 和依赖锁；F11 现代 MCP 双时代；真实 30k/60k/100k Form 编译/迁移/索引/成本测试。P3 Code Mode 本轮不实现，不当作已完成。

**继续可用**：现有 115 已审核资产、9 Tool 和现有设计流程。**暂不放行**：首个新 Form 发布及“所有 Family/Form 均已被所有 Agent 完整发现”的外部承诺。

跟踪问题：[P0 #84](https://github.com/tubban1/interior/issues/84)、[P1 #85](https://github.com/tubban1/interior/issues/85)、[P1 #86](https://github.com/tubban1/interior/issues/86)。本报告不声称已经修复这些问题。
