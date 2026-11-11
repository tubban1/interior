# Interior 统一多模态设计与 MCP/API 安全架构（设计提案，2026-11-11）

**状态：PROPOSED / NOT IMPLEMENTED**。基于已检查的 Windows task22 未跟踪 cloud 代码、当前 GitHub `main` 的 Schema/Discovery、`docs/RELEASE_PLAN_20261111.md` 和官方 MCP / OWASP / three.js 文档。此文规定发布前的架构方向，不声称已上线，也不覆盖 task22、Claude 或夜间 Worker。

**优先产品原则：`docs/AGENT_FIRST_PRODUCT.md`。Interior 沿用 World2 式 Agent-first：用户在已有 Agent 中对话，网站只负责简单连接/必要上传/结果查看；设计、选择、修改由 Agent 驱动，私有选择算法与校验保留服务端。本文的业务意图、选件、渲染、安全说明是该原则的细化；“Studio”在用户端应理解为极简 Result Viewer，而非新的复杂设计操作台。**

## 1. 输入：界面两入口、业务四种意图，不按媒体类型拆引擎

用户首先在自己已经使用的 Agent 中输入文字、照片或平面图，不需要先进入 Interior 网站。对于不支持图片传递的 Agent，网站只提供极简的安全上传入口，并返回 `media_ref` 交由 Agent 使用。媒体与业务目标是正交的两维，而不是两套设计系统。

| 业务目标（系统必须分类） | 可接收的证据 | 主约束 |
| --- | --- | --- |
| 从零设计空间 `new_design` | 文字、尺寸、可选草图 | 在不完整尺寸时明确假设，不制造“实测”尺寸 |
| 重新布置既有空间 `existing_space` | 单/多张空间照片、平面图、测量、文字 | 锁定门窗、墙、柱、固定装置；量尺不确定时优先确认 |
| 按参考风格设计 `style_transfer` | 风格参考照片、材质/色盘、文字 | 提取风格不把参考照片当真实房间几何 |
| 继续修改已有场景 `refine_scene` | 已存在的 `scene_handle` + 文字/局部标注/新照片 | 保留非目标组件 ID/位置/版本；可撤销；增量重算 |

**额外证据格式**：尺寸标注图、平面图/PDF、手绘草图、全景/视频可作为未来扩展，均先转为统一 `SpaceEvidence`，不立即开新的引擎。图像只能推断可能的几何/物品，不能凭单张任意照片推断可信的厘米尺寸。室内实景与风格参考的角色必须显式不同。用户仅附图不写字时，给出一个针对性追问：“想保留房间布局改家具，还是参考图片风格重新设计？”

**统一内部语义（示意）**：

```json
{
  "goal": "existing_space",
  "request": "保留窗户，换成浅橡木双人餐桌",
  "evidence": [{"id":"opaque-media-id","role":"room_photo","confidence":"estimated"}],
  "room": {
    "verified_measurements_cm": {"wall_a": 420},
    "estimated": {"ceiling_cm": 270},
    "fixed_elements": ["door_1","window_1"]
  },
  "constraints": {"must_keep": ["window_1"], "capacity": 2},
  "continuation": {"scene_handle": null, "expected_revision": null}
}
```

`DesignBrief → SpaceEvidence → Space → Scene → SceneRevision` 同一套标准合同。每个尺寸、门窗位置和识别物体携带来源及 `verified / estimated / unknown`，只有影响布局安全的未知量才提问。AI 可以提出假设，但不将猜测悄悄标为测量。云端保持 `bpy`-free。

## 2. 高效选件：筛选大目录，不把目录全量发给 Agent

**Agent 输入是一份意图与约束，不是完整模型目录。** 服务端持有已发布、通过 QA 的私有组件索引。索引包含 family/form、风格标签、颜色/材质、尺寸区间、类别、空间/支持面、需留通道/墙装规则、预烘焙档位、LOD、质量等级、版本和实际资产可用性。夜间工厂的 `candidate_verified` 只在私有候选索引，绝不自动进入可公开选件集。

处理过程：

```text
文字 / 实景照片 / 风格参考 / 现有设计
  → InputAdapter + 意图判断
  → DesignBrief + verified/estimated SpaceEvidence
  → ConstraintPlanner（用途、预算、风格、功能、动线）
  → PrivateCatalog：先 QA+资产存在性+尺寸硬过滤
  → 关键词/标签 + 可选向量语义检索 → 每个家具职责 top-K 候选
  → 内部多目标排序（风格、尺寸、材料、与其他物品协调）
  → SceneSolver（约束、空间/碰撞、门窗、关系锚点）
  → 2–3 个差异清楚的场景候选 + 可解释取舍
  → SceneRevision + RenderProjection（只给必要实体与引用）
  → Browser Studio 渐进 3D
  → 局部指令 → delta patch → 仅重选受影响模型/关系 → 增量渲染
```

**分阶段选件**：先决定需要哪些功能（沙发/餐桌/灯），再按通过的尺寸档位和可用空间筛掉不合适资产，再给 3–8 个候选打分，最终场景仅引用被选中的 5–20 件。对于 90 个资产先用内存倒排标签索引/规则即可，扩容到数千件再实测 PostgreSQL 全文或向量索引，不要过早为所有查询调用外部 LLM/Embedding API。相同 `(brief_hash, catalog_revision)` 结果缓存，但必须在版本变更时失效。

**现有可复用能力**：`mcp/interior_mcp/discovery.py` 已有分页、过滤、版本化 cursor；`interior_engine/space/layout.py`、`solver/relations.py` 能做结构化布局/关系锚点；`cloud/engine.py` 已按预烘焙档位准确匹配 GLB。尚缺“意图→受约束选件→场景候选”编排层；目前严格参数档位匹配，不能凭空支持任意连续尺寸。无可用档位时应提供最近可行选项和尺寸差异，而非静默使用不匹配家具。

**可持续修改**：一切编辑都带 `scene_id / expected_revision / operation_id / target_ids / preserve_ids`。服务端在事务中做幂等、权限、版本冲突和受影响的增量求解，`undo` 保留前一版本。固定未受影响的模型身份、位置与纹理；无须重新拉取整个资产库。可以生成“方案 A/B/C”作为独立 revision 分叉，明确拒绝删除/移动固定门窗的操作。

## 3. 渲染：三层反馈，渐进加载 + 缓存

- **瞬时反馈（设计可用性）**：先返回结构化状态、问题/假设、SVG/2D 平面示意；不要等待所有 GLB 加载才显示设计。
- **交互 3D（产品主体验）**：浏览器生成墙/地/门窗的简洁几何，然后仅加载选中资产；优先可见区域，使用低细节/代理盒占位、固定视角、按需替换为 QA 通过的 GLB，缓存同版本 asset+SHA；多实例复用 mesh/纹理并适时释放 GPU 内存。
- **高质量预览（可选）**：通过已审核 PBR+灯光预设增强 Studio 画面；真正照片级离线图可用独立异步渲染任务提供，不影响 `get_scene` 完成。Browser 3D 不依赖实时 Blender。

Three.js `GLTFLoader` 可按实际资产支持 Draco、Meshopt、KTX2 等压缩；只有模型通过材质/颜色回归，才引入压缩与不同设备分级。注意 PNG/贴图的 GPU 生命周期。目标（待实测，不是已达成指标）：初次可操作示意 p95 ≤2s、首屏可转动场景 p95 ≤8s，已缓存局部改动 p95 ≤2s；按移动端中低档设备和真实 4G 网络测试，不以高配桌面单次运行冒充验收。

## 4. MCP/API 机密性与数据权限：分别保护源码、用户草稿和 GLB

**三种资产的泄漏风险不同，不能只凭“禁用 export”解决。**

| 保护对象 | 必须保障 | 无法声称 |
| --- | --- | --- |
| 引擎算法、Blender 参数生成器、内部匹配权重、候选质量、管理员审核 | 仅部署服务器端代码与私有 DB；HTTP/MCP 输出经过固定 DTO/allowlist；不返回内部诊断、栈、模型源码、完整 manifest；服务账号最小权限；CI 检查 source map、静态目录及 secrets | 隐藏公开工具的名称/所有输入输出；保证零逆向推断 |
| 用户房间照片、门窗、设计及 creator secret | 私有上传、移除 EXIF、大小/MIME/数量限制、不接受任意远程 URL；默认短 TTL 和删除；预览/编辑权限与独立一次性 secret 分离；`Cache-Control: no-store`、`Referrer-Policy: no-referrer`；真实来源 IP 限流；如转发第三方 AI 需明确说明并征得用户授权 | 使用随机 handle 就等于完全私密 |
| 用户浏览器实际加载的几何、贴图、GLB | 只发已批准版本、最小资产集、短时授权引用、内容哈希、按会话/用户限流与抓取监测；去除 GLB 中内部 node 名/制作元数据；高价值资产可仅提供代理模型或服务端渲染图 | **绝不可能下载**：浏览器 3D 所需的顶点/纹理字节总能被用户端观察或还原 |

### 当前 task22 特定风险（2026-11-11 read-only 确认；还未部署）

- `cloud/main.py` 的 `/api/assets` 设计可列出全部已发布组件及 URL；`preview_item`、`/api/assets/{id}` 直接返回 `glb_url`。应默认分页、受控搜索、单场景资产准入；不发公开完整目录 URL，预览尽量使用专用 Studio。
- `cloud/engine.py:get_item_schema` 返回全部参数描述、全部档位参数、BBox、GLB URL。公网 DTO 改为常用参数及当前允许的选项；完整版仅供内部验收与构建管道，不可把候选/未批准资源泄漏。
- `/api/scene/{handle}` 返回整个 row，`get_scene` 返回完整原始数据与 solved layout，超出浏览器实际需要。公用 `SceneRenderDTO` 只含 room surface、选中的 `asset_id`、必要 transform、设计 revision，以及刷新资产引用的受控接口；私有算法得分、未发布资产记录、上传对象信息不返回。
- `allow_origins=["*"]` 不是授权策略；匿名/创作者/公开预览/管理员操作需要分别强制检查。当前请求头来源 IP 用于限流前应先验证部署的可信代理链；不能信任任意用户提供的转发头。
- `/studio/<handle>` 和 `/api/scene/<handle>` 是当前的“知道 handle 即可读”设计。如果图片和家庭布局视为私有信息，须额外采用临时 viewer capability 或私密默认、显式分享流程。**Creator secret 只能用于修改，绝不能放在浏览器 URL 或日志**。
- 图片中可能有恶意 OCR 文本/网页嵌入内容，应当被视为不可信用户材料，不可以让它覆盖 Agent 工具规则；所有结构化生成参数仍由服务器 Schema/关系求解器验证。
- 云端必须使用与 MCP 实际版本匹配的 Streamable HTTP/OAuth（若后续需要账号），并采用专用于该服务的 audience/scope；匿名草稿可保持不登录，但要按能力 token/限额约束操作。MCP 只应暴露必要动作，不可暴露内部 filesystem、DB 查询、Blob 上传、Blender execute 等工具。

### 建议公开 MCP 工具（以 Agent-first 的高层合同为主，不要求立刻破坏 task22）

新 Agent-first 公共工具建议收敛为 `get_capabilities`、`create_design`、`get_design`、`refine_design`、`get_scene`；业务实际实现继续复用现有 `create_space / create_scene / add_item / edit_item / validate / undo` 等低级操作，并在版本化过渡期间保持兼容，不能直接替换尚未验收的 task22 公开合同。完整高层输入输出见 `docs/AGENT_FIRST_PRODUCT.md`。不要一次暴露私人检索内部过程、参数化算法/权重或整个资产 manifest。MCP 工作流终点仍为 `get_scene`；不提供 Agent `export` / 下载 GLB 工具。

## 5. 发布前强制门槛（交接给 task22 和 Claude）

1. **P0 权限与输出**：实现严格 public DTO、创作者编辑 secret、视图访问控制与枚举防护；攻击测试覆盖越权读/写、字段注入、批量枚举、URL/Secret 泄漏、CORS/可信代理 IP、无效 ID 与超大输入。
2. **P0 资产安全与质量**：先修白模与材质 GLB 导出问题，真实预览 QA ≥4/5，首发 12–20 件；不要直接对外上线全 90 个未批准候选；实际上传/远端 SHA 及客户端渲染验证完成后才写公开 manifest。
3. **P1 输入协议与真实照片**：统一 `DesignBrief/SpaceEvidence` DTO，单图片上传安全校验与本地/获授权 AI 理解，标注尺寸置信度并实现一问确认；保留现有纯文字路径。
4. **P1 智能选件/增量修改**：仅已发布目录、内部分层检索、硬尺寸过滤、候选排序与 2–3 个可行方案；稳定 scene/asset IDs、`expected_revision`、幂等操作与局部更新；缓存固定 manifest 版本。
5. **P1 真实浏览器 E2E**：文本首创、实景重设计、参考风格、连续三轮修改与撤销、移动端性能、隐私过期、跨场景权限，特别测试 Studio 没有以整库扫描替代选择。
6. **P2 高级模式**：多照片/平面图/草图的尺寸融合、公开图像授权与隐私操作、复杂材质 LOD/压缩、异步高画质导出渲染（不是 GLB 导出 API）。

## 6. 研发所有权与不应误解的边界

- **Mac/GitHub**：共享 Schema、MCP/API、安全投影、智能选择、Studio；**Windows/Mac Blender**：离线模型和 QA；**Claude**：在独立分支修复 GLB/材质；**ChatGPT**：发布集成和安全验收。
- `docs/RELEASE_PLAN_20261111.md` 的部署顺序保持不变：先 Preview E2E，后 `interior.world2.co` 切换，最后关闭旧 Tunnel。
- 2026-11-11 检查时 task22 的 `cloud/` 仍在 Windows 原工作树且未提交，以上说明是**设计与上线门槛，不是已部署功能**；这份文档不能取代真实端到端测试。

**设计依据**：MCP official authorization / security considerations (https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization), OWASP API Top 10 (https://owasp.org/API-Security/), Three.js GLTFLoader (https://threejs.org/docs/pages/GLTFLoader.html).
