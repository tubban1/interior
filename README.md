# Interior

**当前执行路线：** [OpenAI MCP 9 个工具先行验收](docs/OPENAI_MCP_TOOLS_FREEZE_AND_ASSET_WINDOW_20261112.md) + [来自 2,973 Family 的首批 500 个新模型、10 晚排产](docs/MODEL_FIRST_500_10_NIGHTS_V1.md)。本轮为规划与提审准备，未实际提交 OpenAI、未派发夜间生产。

一个给 AI agent 调用的室内空间 MCP。参照 Bloomroom 的做法：**空间是一个带参数的 item，每件家具和陈设也是一个带参数的 item**。agent 只负责选模型、给参数、描述摆放关系；引擎负责生成、算坐标、校验和渲染。

## 核心原则

1. **单个模型是基本单位**：沙发、桌子、椅子、灯、花瓶……每个都单独建模、单独有参数、能单独导出和预览。
2. **空间也是参数 item**：外壳形状（矩形、L 型、凸窗、斜顶……）、开口、固定物、表面、房间功能，都由参数生成，不需要坐标。
3. **场景就是物件清单**：场景只记录"一个空间 + 用了哪些模型、各自的参数、和谁是什么关系"。导出时每件物品是独立的、有名字的对象。
4. **可以单独修改**：增、删、改一件物品，只影响这一件，然后重新校验；其他物品保持不变。
5. **agent 不碰坐标**：用锚点关系描述摆放（靠哪面墙、在什么旁边、放在哪个台面上），引擎求解并返回结构化错误和修复建议。
6. **视觉有标准**：所有模型和渲染都按 `reference/benchmark/visual_standard.md` 打分。

## 双机协作与当前架构（2026-11）

本项目已以 **GitHub Private 仓库 `tubban1/interior`** 统一代码主线。Mac 主要维护 Scene/Space Schema、MCP/API、浏览器 Studio 与部署；Windows 专注离线 Blender 家具组件、材质、测量和 QA；二者通过独立分支与 PR 协作，不直接互相覆盖工作目录。

- 正式目录与现实迁移状态：`docs/STRUCTURE.md`
- 强制同步前置条件和 Windows task22 工作区隔离：`docs/SYNC_POLICY.md`
- 大组件库的按需发现与参数化 Schema：`docs/SCHEMA_DISCOVERY.md`
- Mac/Windows 接口分工与环境：`docs/MAC_WINDOWS_WORKFLOW.md`
- 同步检查：`python tools/sync.py status`、`python tools/sync.py fetch`、`python tools/sync.py pull`（最后一个仅用于干净的 `main`）
- 已审核资产清单元数据：`assets/manifests/`。初始清单为空，不代表 task22 的资产已审核上线。

**迁移注意**：Windows 的 task22 云端代码尚在开发且未提交，此时 `cloud/`、`web/` 仅先确立职责边界；Studio 真实源码仍在 Windows task22 的 `cloud/public/`，不能重复开发或提前挪动。原来的单件 GLB 导出用于 Blender 离线内部制作；新云端 MCP 不提供 Agent-facing GLB export/download，最终为 `get_scene`。

## 双机夜间模型工厂

夜间定时生产、Mac/Windows 独立 Blender Worker、SQLite 恢复、资源保护、日志与早晨报告的运行手册在 `docs/NIGHT_FACTORY.md`。夜间只批量生成既有家具的参数化候选变体，不自动上线，也不把它们称为全新家具品类。

## 统一模型生产规范

Codex、Claude、ChatGPT 一律先读根目录 `AGENTS.md` 和 `docs/COMPONENT_FACTORY.md`，在获授权的 Windows 上用 `tools/component_factory/workflow.py` 调用 Blender 5.2.3 离线生成/优化模型，机器复验后凭人工 QA 证据将批准版本放入共享本地资产库 `C:\Users\i95i\mcp-workspace\interior-asset-library\`；云端对象存储发布暂未自动化。未经授权不能声称已通过 Blender 或 Studio 测试。

## 文件夹

- `docs/`：架构、路线图、测试结论
- `reference/benchmark/`：8 张视觉标杆参考图（AI 生成的风格参考，不是真实商品照片）和视觉标准
- `reference/schema-v0/`：原型阶段的 schema 草案和组件规范，只作参考，正式 schema 在新代码里重新定义
- `reference/prototype-notes/`：四轮原型测试和引擎 v1 的报告

原型代码在 `C:\Users\i95i\mcp-workspace\space-mcp-prototype\`，保留不动，只作参考。

## 运行环境

- Windows，Blender 5.2.3 LTS：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`（后台 `-b` 模式）
- CPU 渲染（i7-7700，无独显）：Workbench 预览不到 1 秒，Cycles 高清图每张 1–7 分钟
- 只用 Blender 自带功能和自写代码，不下载外部模型、贴图或付费资源