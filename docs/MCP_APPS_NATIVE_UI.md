# Interior MCP Apps 原生对话卡片

**送审候选 UI Resource：** `ui://interior/scene-card-v1.html`
**MIME：** `text/html;profile=mcp-app`
**绑定工具：** 只绑定只读 `get_scene`；新增/删除/移动等数据工具不自动重新挂载 UI，避免频繁闪烁。

## 协议

`tools/list` 中 `get_scene._meta.ui.resourceUri` 指向资源。宿主经 `resources/list`、`resources/read` 获取自包含 HTML；Host 与 iframe 通过 `ui/initialize` / `ui/notifications/initialized` / `ui/notifications/tool-result` 通信。结果来自 `structuredContent`；读不到结构化结果时，能够解析文本内容作为退化方案。

卡片可切换平面与轴测示意、选择家具并阅读场景版本和数量。需要真实带材质 GLB、更多视角时，通过受信的 `ui/open-link` 打开短期只读 Viewer。修改请求继续在 Agent 对话中完成。

**示意 ≠ 实景渲染。** 平面图和轴测模型只是基于服务器已验证的房间与家具摆放信息生成的几何示意，不声称是已加载真实 GLB。卡片不直接发起网络请求、不下载 GLB、不访问数据库，也没有任意远程执行接口。

## 安全和更新

- HTML/JS/CSS 完全自包含，不依赖外部 CDN。资源声明 `connectDomains: []`、`resourceDomains: []`、`frameDomains: []`，不请求摄像头、麦克风和地理定位。
- 只使用由工具结果提供、属于 Interior 的 Viewer HTTPS URL；不让用户输入任意外部 URL。
- 所有动态文本使用 DOM `textContent`，不执行用户提供的 HTML。
- `viewer_url` 使用短期只读能力；OAuth 和所有业务修改仍留在服务端。
- 需要不兼容的 UI 更新时提高 `ui://` URI 版本并重新检查 MCP 工具元数据、资源 MIME/CSP 和审查流程。
- 非 MCP Apps Agent 保留九工具的完整文本/JSON 功能；UI 不成为业务执行前提。

## 已验证 / 尚未验证

- **已验证：** 本地 MCP `tools/list` 返回正确元数据；`resources/list` 和 `resources/read` 返回 200、正确的 MIME/CSP 和完整 HTML；真实 Streamable HTTP 处理未改变九工具；结构化结果与权限测试。
- **尚未验证：** ChatGPT UI 宿主真实展示、移动设备真实内嵌交互、远端 URL 和具备已审核材质的 GLB。只有在真实 MCP 部署、OAuth 和批准资产就绪后才可宣称上线验收。

## 用户可见的假设与变更

- `scene.assumptions` 显示“需核实门窗与未测量尺寸”，不把默认层高冒充真实测量
- `scene.affected_item_ids` 披露跟随修改物件的关系锚点家具
- `scene.room.floor_color` 与 `wall_color` 只支持安全的 #RRGGBB 概念色，不代替真实 GLB 材质验收
