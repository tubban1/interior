# Interior 产品上线计划与验收门槛（2026-11-11 实机/云端核查）

**目标**：将 Interior 从 Windows + Cloudflare Tunnel 的 task21 MCP，迁移到稳定的 Vercel 云端匿名 MCP + 持久草稿 + 浏览器 3D Studio；在正式域名 `https://interior.world2.co` 可正常使用，Agent 工作流以 `get_scene` 结束。Blender 只在 Mac/Windows 离线生成可审核组件，云端不依赖桌面开机。

> 这份文件是经过只读实机/云端检查后的**上线计划**，不是声称已经上线。2026-11-11 检查期间没有修改生产 DNS、Tunnel、Vercel 部署或 Windows task22 未提交文件。

## 一、现状与上线阻塞（2026-11-11）

| 检查点 | 当前可核实事实 | 状态 |
| --- | --- | --- |
| GitHub | Private 仓库 `tubban1/interior`，`main=0d4319f`；跨平台 Component Factory 和夜间队列代码已经合并 | 已有主线 |
| task22 云端后端 | Windows 原工作树 `C:\Users\i95i\mcp-workspace\interior` 的 `cloud/{main.py,engine.py,store.py,manifest.json,catalog_index.json,public/studio.*}` **未跟踪 Git**，`output/task22/report.md` 仍为未验收草稿。三个核心 Python 文件 `ast.parse` 正常，不代表运行通过 | **阻塞** |
| Vercel | 团队 `team_QN3H1ExnSFCPFiJPh0qLyUJ0`，项目 `interior-mcp`（`prj_5oeLYbJyEY0AHjZawlpDYpE1jh1l`，Framework FastAPI）；当前 **0 个部署**，未绑定正式自定义域名 | **阻塞** |
| 运行环境配置 | 已有两个加密变量名称 `DATABASE_URL` 和 `BLOB_READ_WRITE_TOKEN`，涵盖 preview / production / development；其值及可用性**未读取和验证** | 待验 |
| 旧线上入口 | Cloudflare `interior.world2.co` 仍为 proxied CNAME 指向原 `*.cfargotunnel.com`；Windows `cloudflared.exe` 与 task21 HTTP MCP 正在运行；公网 `/mcp` 返回 **401**，是旧版 Bearer 服务，不是 task22 匿名 MCP | 保留作回退 |
| 资产 | Windows `output/task22/assets/` 有 **90 件 GLB**，`cloud/manifest.json` 共 90 件，但 **0 件有非空 `public_url`**；Vercel Blob 实际上传未验证 | **阻塞** |
| 视觉质量 | Codex 11/10 检查 72 默认形态，全部缺 UV/贴图；11/11 夜间 11 件候选全部 FAIL（2/5），重新导入 GLB 材质与颜色明显丢失 | **阻塞** |
| Browser Studio | Windows `cloud/public/studio.html/js/css` 存在，真实手机浏览器、场景持续化及 GLB 渲染未验 | 待验 |
| Claude 优化 | Windows `interior-claude-optimize` 独立工作区存在；不能混入 task22 原工作区，也不要让 Codex/Claude 覆盖夜间 Worker 状态 | 并行进行 |

## 二、发布边界与首版上线范围

**上线不是“90 件 GLB 全部自动公开”。** 先建立可真正完成完整创作的高质量小目录（建议由现有资产中选 12–20 件经过 QA 的家具与装饰，覆盖客厅、卧室、餐桌），其余保留为未批准候选，逐批补入。

| 对用户可见 | 必须支持 |
| --- | --- |
| MCP 入口 `/mcp` | `get_catalog`, `get_item_schema`, `create_space`, `create_scene`, `add_item`, `edit_item`, `remove_item`, `validate`, `undo`, `preview`, `get_scene`；`preview_item` 可在资产批准后开放 |
| 匿名草稿 | 创建返回 handle + 仅一次展示的 creator secret；读取只需 handle；修改和 undo 需要 secret；24 小时失效；跨请求/跨实例持久化；不可暴露他人 secret |
| 3D Studio | `/studio/<handle>` 桌面与移动端可用；3D 房间墙/门/窗、已审核家具，旋转/缩放/平移，场景更新后刷新保持一致 |
| 资源与权限 | 只向浏览器提供渲染所需的静态 GLB 资源访问；**不提供面向 Agent 的 export 工具或用户下载按钮**，不提供可批量导出端点；需认识到浏览器 3D 加载本身必然会传输模型字节，无法等价于防止用户保存资源 |
| 体验 | 以已存在的离线烘焙资产加载，不在 Vercel 请求中运行 Blender；所有引用的 GLB 必须可获取、校验哈希、尺寸/材质通过验收；失败有清楚的错误提示 |

## 三、按严格依赖顺序推进

### Gate A：锁定可集成的 task22 云端源码（负责人：ChatGPT 集成 + task22 现有开发者）

- 不切换、不 reset、不改 Windows 原 `catalog-baseline` 脏工作区；从其实际文件形成一个**独立集成分支/工作区**的可审核变更，不要将 `output/`、`.env`、Token、签名 URL 提交 Git。
- 以最新 `main` 作为集成基线，核对 schema、`mcp/`、`cloud/`、`web/` 的责任边界；不为了目录美观提前挪动会破坏 Vercel 路由的 Studio 文件。
- 增加 task22 本身的配置/依赖测试，pin/复核 Python MCP SDK 和 FastAPI；数据库 schema migration 可复现、初始化可幂等；源代码通过静态检查与单测。
- 更新 `docs/ARCHITECTURE.md`、`docs/STRUCTURE.md`、`docs/ROADMAP.md`、`mcp/README.md`，明确云端无 Blender、不提供 `export`、最后一步为 `get_scene`。
- **验收**：PR 审核、Linux/Windows CI、独立临时环境 API 测试通过；原 task22 文件完整无损。

### Gate B：真正发布可用的组件资产（负责人：Claude 材质改进 + Windows/Mac Blender Factory + ChatGPT QA）

- **必须先解决共性问题**：GLB 颜色/贴图/UV/材质、缩略图路径；复现 Codex 的旧版绿色扶手椅 → 全白 GLB 的回归。明确修复代码而非仅修渲染图。
- 对首批 12–20 件代表性组件使用 `workflow.py build/verify`，检查 GLB 二进制 SHA、尺寸、法线、三角面、材质、独立 Blender 重新导入后的视觉，以及浏览器 Studio 实际加载。覆盖沙发、椅、桌、床、灯和一批装饰。
- 目视质量 ≥4/5 作为拟发布门槛，附审核人及证据；夜间生成的 `candidate_verified` 不自动批准。批准资产进入不可变版本库，经对象存储上传后**读取远端字节**校验 SHA，生成已审 `assets/manifests/` 分片。
- Vercel `BLOB_READ_WRITE_TOKEN` 已配置但**只证明变量存在**；需实际检查可用 store、访问权限、GLB CDN URL 的 CORS/CSP、缓存策略及错误回退。只开放通过 QA 的 manifest；未批准资产不得因 Vercel Blob 已上传而出现在正式目录。
- **验收**：首批真实资产的 `GET` 和浏览器加载 100% 通过、材质不再白模、无错误 CDN URL；每件可追溯 Git commit、参数、GLB SHA 和 QA 人员。

### Gate C：Vercel 非生产环境完整回归（负责人：ChatGPT 云端集成）

- 在现有 team/project 中使用与正式生产隔离的 Preview deployment；明确 `cloud/` 是正确 Vercel Root Directory，确认 `cloud/main.py` 被正确识别，`/mcp` 兼容 Streamable HTTP。
- 仅使用 preview 作用域的数据；即使现有变量同时覆盖三个环境，也要为 Preview 与 Production 隔离数据库数据和对象存储前缀，避免测试污染真实草稿或正式 GLB。
- 在真正的数据库运行 migration；连续创建、读取、修改、undo，切换两个请求/实例后数据不丢；错误 creator secret 返回拒绝；跨用户不能编辑；过期草稿不可使用；并发写不丢/不乱序；对无效参数与大型请求执行限制。
- MCP SDK 端到端最少跑 `get_catalog → get_item_schema → create_space → create_scene → add_item → edit_item → validate → preview → get_scene`，再测试 `remove_item` 与 `undo`；至少 3 次不同匿名草稿复现 JSON 内容一致性。
- 独立浏览器端桌面/手机测试 Studio：3D 家具、门窗位置、旋转、缩放、刷新、失败/空目录提示。核实 Claude Code 与 ChatGPT 的实际连接能力；**不能把本地 Python SDK 通过当成正式客户端通过**。
- 安全复核：CORS、请求大小、速率限制及真实 IP 来源、数据库连接数、异常栈、Secret 生命周期、公开路由不泄露私密参数。
- **验收**：可重复的 Preview URL、API/Studio 截图、浏览器网络记录和测试 JSON；没有重大 P0/P1 缺陷。

### Gate D：正式域名切换 + 回滚准备（负责人：ChatGPT + Cloudflare/Vercel）

- 首先在 Vercel `interior-mcp` 绑定并验证 `interior.world2.co`；不要触碰 `world2.co` 其他 DNS、Bloomroom `flower.fde.fan` 和其他项目。
- **先保存**当前唯一 `interior` DNS 的 CNAME/Record ID/代理状态供回滚；旧 task21 HTTP+Tunnel 保持工作。用 Vercel 的实际域名指导获取确切 DNS 目标，不能盲猜。
- 在验证过的正式部署上做发布前 smoke；生产域名切换后立刻核验 TLS、`/health`、`/mcp`、MCP SDK 完整工具流程、Studio 网页与移动端、已审 GLB、匿名草稿跨请求持久化、独立客户端。
- **验收**：正式域名连续正常、错误率与延迟可接受、回滚目标可用；一旦出错恢复旧 CNAME，**先回滚再诊断**。
- 在足够长的稳定观察期及证据齐全后，才通过指定脚本停止旧 task21 HTTP+Tunnel，再谨慎删除 `interior-windows` Tunnel；绝不删除其他 Tunnel。

### Gate E：连续运行保障（负责人：ChatGPT）

- Vercel 运行错误、MCP 成功/失败比、数据库可用率、存储失败、GLB 下载失败率、草稿数/TTL、响应耗时、成本与限额纳入健康检查。健康探针单独验证 DB 与 Blob 的就绪性，不能仅靠 `/health=200` 声称整体正常。
- 灰度扩容：首批批准资产通过后按品类逐步发布，不需要每增一件就切 DNS。低质量目录项不能混入正式目录。
- 夜间 Mac/Windows Factory 与云端发布解耦：Factory 产出候选后经 QA 及 PR 才入库；Claude/ Codex 的优化代码保持独立工作树。两台 Blender 离线不会使 MCP 掉线。

## 四、发布决策表（所有标明 FAIL/UNKNOWN 的门槛必须处理）

| 门槛 | 当前 | 放行标准 |
| --- | --- | --- |
| Vercel 部署成功 | **FAIL：0 deployments** | 稳定 Preview/Production 部署 |
| 云端源码受 Git 管理 | **FAIL：Windows task22 untracked** | 基于 main 的 reviewed PR |
| 资产可公开加载 | **FAIL：90/90 public_url 为空** | 首批已审资产浏览器加载全部通过 |
| 模型视觉质量 | **FAIL：11/11 Codex QA FAIL** | 发布集合每件真实视觉≥4/5 |
| 匿名数据库真实工作流 | UNKNOWN：有 env key 无 E2E | 跨函数实例读写/权限/24h TTL 通过 |
| 云端 MCP ChatGPT/Claude | UNKNOWN | 实际两个客户端测试，未通过者如实注明兼容限制 |
| Studio 3D + 手机 | UNKNOWN | 浏览器真机场景闭环通过 |
| 线上域名 | **旧版 Tunnel /mcp 401** | Vercel 线上 API + Studio 全流程 |
| 监控/回滚 | UNKNOWN | 回滚演练、错误监控和运行报表 |

## 五、协同与下一步执行约束

1. **ChatGPT 集成主责**：收束 task22，管理 Vercel Preview、验证、域名切换及上架后的健康检查；不自动把旧 task22 未跟踪源文件覆盖为 Git 主线。
2. **Claude 优化主责**：先修材质/导出 P0，保留每个 GLB 的验证日志与对比；严格按 Component Factory 的新版本和正式 QA 门槛交付。Codex 保留在疑难 Bug 与二次代码审核，避免消耗有限额度去重复生成候选。
3. **Windows/Mac Blender Worker**：仅负责离线建模和 QA 证据，不是 Vercel 的请求依赖；夜间队列独立运行。
4. **严禁提前操作**：删除 Tunnel、切换正式 DNS、让全部未审核 90 GLB 公开、引入 Blob 费用/服务前不核实已有资源、将 creator secret 加到链接或日志。

**下一项最小可执行工作**：在与 task22 现有开发过程不冲突的独立分支上形成可部署 cloud 代码快照与预览 E2E 测试，同时让 Claude 交付经过重新导入和 Studio 审核的首批合格资产。两个工作包都通过才开始生产切换。
