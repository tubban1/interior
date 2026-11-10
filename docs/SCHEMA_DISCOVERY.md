# Interior：可扩展 MCP Schema / 渐进式披露设计（Mac 主开发）

状态：**架构设计 + 纯 Python 目录发现模块已落地**。本文件不代表 task22 Cloud MCP 已切换，也不改变其工具验收契约。

## 0. 决策

**不要**把每种空间、家具、材质、装饰物和每个参数组合写入 MCP `tools/list` 的巨型联合 Schema。统一采用：
- **稳定而少量的外部工具**：工具参数描述共通结构，而不是注册 1,000 个模型各一个工具。
- **按需发现**：先查类别 / 功能，再查形态 / 简略尺寸，只有决定使用时才查单个具体形态的完整参数规范。
- **服务器端真实源**：目录索引、参数默认值、生成脚本、GLB 内部资产、几何测量和规则在服务端维护；Agent 的请求只提交 ID、参数差异、语义关系。
- **场景引用 + 原子局部更新**：大型空间不是一次反复返回完整树。采用稳定 ID、版本、差量、分区和校验摘要。
- **独立几何层与用途层**：`room_function`（客厅/厨房/卫生间等）不是 `shell.type`（矩形/L 形/多边形等）。二者可自由组合但受到校验。

现状：task21 有 15 个工具；已有 `get_catalog(family)` 和 `get_item_schema(family,form)`。前三个旧文件 `schema/{space,item,scene}.v1.json` 合计约 39 KB，当前单份 Schema 不算巨大，但若工具携带所有形态参数、目录返回不分页或场景每次全量回传，成本将随资产数量和场景大小增长。MCP 客户端是否每次重发工具描述由宿主实现决定，不能假定所有场景都固定花费同样 tokens。

## 1. 领域拆分：空间不是大型家具

### 1.1 Space Shell（拓扑和边界）
- **形状**：现有 `rect | L | bay | sloped_attic | polygon`；后续新增走廊折线、开放式户外/花园、阳台和多房间组合，用各自判别式 Schema，不把无关字段塞进 `rect`。
- **几何维度**：宽、深、边长、拐点/线段、层高、梁和屋顶坡度、墙厚；对可变多边形使用边长与相邻转角，服务端负责闭合校验。
- **用途配置 profile**：客厅、卧室、厨房、卫生间、餐厅、书房、走廊、阳台、花园、衣帽间、影音室、健身房、洗衣房等。用途驱动建议组件、必要通道、湿区、采光、卫生和净空等规则，而不是控制形状枚举。
- **建筑元素**：`walls[]`（带稳定 ID 的墙段）、`openings[]`（门窗/洞口，墙上相对定位）、`features[]`（柱、梁、台阶、管井、固定橱柜等）、`surfaces[]`（墙/顶/地表面的涂层、纹理与色彩）。
- **多房间**：未来建立 `project -> spaces[] -> wallLinks/doorLinks`，避免将所有房间嵌在一个无限大的 Space Schema 中。

### 1.2 Component（独立参数化物品）
所有组件统一 `family + form + params + mount/anchor`，但按材质与安装行为划分规则：
- **建筑系统**：门、窗、窗套、踢脚线、柱、楼梯、扶手、隔断、护墙板、地面/吊顶系统；主数据挂靠 Space 元素。
- **内装与固定件**：厨房台面/橱柜、水槽、淋浴、马桶、浴缸、置物架、壁灯；需有安装面、给排水/净空等约束。
- **活动家具**：床、沙发、餐桌、椅子、书桌、衣柜、茶几、电视柜等。
- **软装与陈设**：地毯（自身长宽与地面 anchor）、窗帘（挂靠 `window/opening_id`，单独宽高、褶皱、颜色）、灯具、画、绿植。
- **户外组件**：花园家具、铺地、围栏、花池、阳台组件，允许与室内共享部分基础形态。

固定构造与移动家具可以共同出现于 scene，但修改规则和坐标求解不同：墙面颜色属于 surface override；地毯是独立 item；窗户是 wall opening；窗帘是挂在 opening 上的 item；立柱通常属于 structural feature。

### 1.3 共享参数层
**仅共享基础类型和约束，不做万能的大平铺参数表。**
- `dimensions_cm`：由 form 决定具体宽/深/高、圆角、厚度等参数；
- `finish/material_ref`：可引用材料库及调色板；颜色可为预设或规范化的 sRGB HEX（按材质通道区分）；
- `mount` / `placement`：靠墙、贴顶、落地、在物品上、附在开口上、相邻于物品，外部不传 XYZ/Euler；
- `variant_ref`：批准资产的 ID + version + SHA256；客户端不传任意本地路径。
- 可选功能扩展采用单独参数组 `geometry`、`material`、`fabric`、`lighting`、`hardware`、`clearance`；每种形态只披露实际支持的组。

所有外部长度统一 cm，颜色严格校验，默认值由服务端生成。不能用“没有输入”表示任意随机材质。

## 2. 面向 Agent 的五层按需获取

| 层 | Agent 看到什么 | 何时使用 |
|---|---|---|
| L0 工具 | 稳定小接口 + 共享基本类型 | 连接 MCP |
| L1 概览 | 版本、支持的 room profiles、families、场景模式 | 初次规划 |
| L2 浏览 | `browse_catalog(view=families/forms, query, family, limit, cursor)`，返回少量 ID、介绍、默认尺寸 | 选组件 |
| L3 细节 | `get_item_schema(family,form)`、未来 `get_space_schema(shell, room_function)`、`get_material_schema(material_id)` | 确定实际参数 |
| L4 场景 | `get_scene(scene_id, view=summary/items/validation, cursor)`；需要更细再分页读取 | 查看和编辑 |

`browse_catalog_index` 已在 `mcp/interior_mcp/discovery.py` 实现基础能力（L1/L2），**目前是可测试的 Python 模块，尚不是公网上线 MCP 工具**。其单页默认 12、最高 50；查询后总量与下一页 cursor 固定到目录内容 Hash，变更后旧 cursor 失效。此模块读取预生成 `catalog_index.json`，不需要 Blender，也不会读取生成器源码或加载几何资产。

后续新外部契约建议保持约 8–12 个核心工具，扩展能力使用同一命名空间内的小工具而不是每品类一个工具；具体名称必须对照 task22 的验收结果最终定稿，不能现在替换线上接口。

## 3. 场景不能频繁全量传输

建议客户端工作流：

1. `get_capabilities`：获得支持能力、目录 revision、room profiles；
2. `browse_catalog(view=families)`：找到所需类别；
3. `browse_catalog(view=forms, family=..., query=...)`：分页选形态；
4. `get_item_schema(family,form)`：只获取要使用的具体形态参数；
5. `create_space({room_function, shell, ...})`：返回 `space_id`、`walls[]`/zone 摘要；
6. `create_scene`：引用 `space_id`，`items[]` 只传与默认不同的参数 + 语义 anchor；
7. `add_item/edit_item/remove_item`（未来统一 `patch_scene` 可选）：只提交单件差分，使用 `expected_version` 做并发检查、`idempotency_key` 防重放；校验报错才显式调整其他组件；
8. `validate`、必要时 `preview`；**最终 `get_scene`**，符合 task22 修订后的完整流程；不提供面向 Agent 的 `export` 和 GLB 下载工具。

未来的 `get_scene` 应有 `summary`（默认）、`items`（分页）、`validation`（结构化问题）、`asset_refs`（内部资源引用）四个视图；不能无条件返回几百件的全量参数树或 GLB 数据。场景完整状态留在后端匿名草稿存储，不在 MCP Context 中长期展开。

## 4. 资产及版本控制

Windows 离线 Blender 负责生成、预览、测量与 QA；Mac 负责 Schema、求解、MCP/Studio 接口与部署。Windows 产生候选清单，只有审核通过的 `asset_id + sha256 + dimensions + material_slots + license + quality` 才进入发布清单。云端 Studio 通过内部静态 GLB 加载，不执行 Blender，也不给 Agent 提供 export。

- **Manifest 版本**：目录版本与资产版本分开；manifest 的 Hash 做 cursor/缓存失效。
- **Schema 版本**：显式版本号，分房型、形态、材质；外部变更先协调 task22 和所有客户端，不做无依据的静默兼容。
- **修改原子性**：提交 `expected_version` + 幂等键，返回 changed_item_ids、moved_item_ids、warnings、new_version。
- **审核与授权**：不允许 Agent 自由指定生成器 Python 文件、本地路径、外部 URL 或任意 GLB；引用只指向审核过的资产。

## 5. 分阶段落地和验收

**已做（Mac 分支 `mac/schema-foundation`）**
- 纯 Python 目录分页/检索、内容 Hash、游标绑定，5 个单元测试；
- 原有 3 个 JSON Schema 的结构校验；
- 不修改原先的 15 个 FastMCP 工具和 Windows 工作树。

**待 task22 交接后**
- 将目录模块接到正式云端 `browse_catalog`，保持首屏返回有界；
- 为 `room_function` 与 `shell.type` 加正交注册表，先支持已有房型，再扩展厨房/卫浴/花园等；
- 单组件 schema 细分为几何/材质/安装/约束，并支持客户端按需查询；
- 为 Scene 的 get/patch 增加分页、版本冲突和 idempotency 测试；
- 大规模验证：1,000+ forms、100+ scene items、不同参数组合、恶意路径/超长查询、安全与并发回归；完整 SDK tools/list diff 和浏览器端首屏测量。

**上线门槛**：不能因为新增浏览工具就误报 task22 已完成，也不能把 task21 已废弃的 `export` 工具重新带入正式新服务。
