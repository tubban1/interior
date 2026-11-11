# Interior 用户业务闭环 / 九工具验收（2026-11-11）

**进度：文字设计链路已通过本地真实 MCP HTTP 协议测试；正式 OAuth、远端数据库到 Viewer 的真实闭环、已审核公开 GLB、真实 ChatGPT 宿主均未验收；不可标记产品已上线。**

## 用户能做什么（无需接触内部模型目录）

| 用户自然语言 | MCP 工具 | 服务端处理 | 当前验证 |
|---|---|---|---|
| “设计一间 620×480 厘米的客厅” | `create_design` | 从文字抽取**明确带单位**的尺寸，构造基础矩形、推断房间用途、从已批准目录挑选沙发及茶几、布局求解 | 完成，使用模拟已批准资产 |
| “设计一间北欧风客厅” | `create_design` | 面积未提供则要求补尺寸；已有尺寸时用北欧色板建议地面/墙面，家具型号受真正资产库限制 | 基础色板完成，不宣称任意风格可用 |
| “看我上次的设计” | `get_design`（省略 ID） | 使用 OAuth owner_id 查询当前用户最近最多 8 个有效设计，返回摘要及版本，再用 ID 获取详情 | 已覆盖跨用户数据隔离的 Mock/HTTP 测试 |
| “加一盏落地灯” | `add_furniture` | 限定 QA-approved/published 模型，尝试关系锚点与真实空间约束，不移动无关物件；不可用则返回 `needs_input` | 模拟 CDN 项目下通过 |
| “沙发换小一点” | `refine_design` | 唯一匹配时自动选择更小的真实已审核参数档位，不猜颜色或未审核尺寸 | 自动尺寸回归通过 |
| “删掉那盏灯” | `remove_furniture` | Owner / revision / 布局有效性检查 | 通过 |
| “撤销” | `undo_design` | 恢复有历史的上一次版本，生成新版本 | 通过 |
| “再给我展示 3D” | `get_scene` | 返回已验证布局和只读 Viewer 链接，并触发 `ui://interior/scene-card-v1.html` | MCP wire + 浏览器卡片本地模拟通过 |
| “把我房间彻底删掉” | `delete_design` | OAuth delete scope + Owner 检查、删除全部场景历史；之后读取拒绝 | Mock 通过，真库待验 |

第九个工具 `get_capabilities` 负责按当前事实告知支持的房间、输入方式、动作和已发布资产数量，**不得将测试模拟资产的通过情况写成真实发布成果**。

## 状态可证据化

- 文字中存在“5×4米”、“620×480厘米”、“5m x 4m”等**明确单位**的尺寸时，服务端可以解析；“5x4”无单位一律请求补充；绝不从图片猜测厘米。
- 简化房间的门窗、地面材质及未知层高属于**假设**，明确返回在 `assumptions` 并在 native `ui://` 卡片和浏览器 Viewer 上展示。专业安装前须复核测量。
- 依赖已修改沙发的灯具/茶几可以合理地跟随关系锚点变化，且 `affected_item_ids` 显示被联动的物件；无关物件不能静默移动。
- 所有新设计持久化到用户 `owner_id`，默认保留 30 天（被修改后续期）。Viewer link 独立 15 分钟只读凭证，过期需从 Agent 刷新。
- `create_design` 接受可选 `idempotency_key`，网络超时后使用相同 key 和相同业务内容会得到同一 `design_id`；不同内容复用 key 拒绝。按 Owner 单独唯一，数据库唯一索引约束。
- 已发布资产的批准分界是具体 GLB SHA / 视觉 QA / 实际远端地址，**绝非仅 Blender reimport PASS 或已有 90 个离线文件**。

## 9 工具是否足够？

**对于第一版“文字→真实家具设计→展示→自然语言修改→恢复→删除”业务：名称与职责足够，不需要第十个。** 靠内部语义选件、严格尺寸段、可恢复查询和幂等完成。

**不能把九工具数量当作产品完成标志。** 图片+文字输入尚未实现，需要安全图片授权输入或单独媒体接入通道；目前 `create_design(media_refs)` 明确返回 `needs_input`。同样，实际 GLB/照片处理、OAuth Provider、正式 Vercel 和手机 Viewer 尚未闭环。

如果后来有真实异步批量设计或用户上传照片而宿主无法直接向 MCP 传递附件，再考虑新的媒体/任务管理工具；不能为工具数量好看而新增，也不能靠后台偷偷调用原始 REST/Blender。

## 实测与残留

- 用模拟资产与模拟已验证 OAuth token，在真实 MCP HTTP `tools/call` 下完成：`get_capabilities→create_design→get_design→get_scene→add_furniture→refine_design→remove_furniture→undo_design→delete_design`。
- 校验取消权限、Owner 越权拒绝、版本冲突、无单位、无批准资产、不支持的修改、Idempotency 冲突；无真实外部 GLB 下载，也没有执行 Blender。
- Vercel 隔离 Preview 的 `DATABASE_URL`、`INTERIOR_VIEW_SIGNING_KEY`、`INTERIOR_PUBLIC_BASE_URL` 已加密配置到 `mac/openai-review-contract` 分支并只读回查；最新代码部署后须重新做真实访问测试。
- Neon `interior-mcp` **仅 Preview 分支**数据库有 `owner_id`、30 天保留期和 `(owner_id,idempotency_key)` 唯一索引，0 条正式用户设计；原始 Neon main 未改。
- **依然缺**：Neon OAuth Provider login/consent、真实 JWT scopes、真实场景写/读取、至少一组人工批准并公开可加载的家具 GLB、真 ChatGPT MCP Apps、隐私政策和域名验证。

## 送审原则

只送审已经完成真实端到端检验的功能，文本版不声称支持照片或任意审美风格。提交时固定九个 Tool Schema、descriptions、annotations、`ui://` URI 与测试用例。审核中继续开发内部模型和选件，不暗改审核版契约。
