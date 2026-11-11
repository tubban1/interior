# 双机架构总览（当前 + 过渡状态）

`main` 当前仍以 task21 代码为基线，下面标注的 **边界已建立** 不等于所有模块已经完成搬迁。部署与资产重构等到 task22 完成验收后单独进行。

| 路径 | 主要责任 | 当前事实 |
| --- | --- | --- |
| `web/` | Mac | 已建立目录和迁移约定；浏览器 Studio 仍位于 Windows 未提交的 `cloud/public/` |
| `cloud/` | Mac（task22 交接期 Windows） | 已建立目录；Windows task22 另有未提交 Vercel backend、manifest、Studio 静态文件 |
| `mcp/` | Mac | 已存在，历史 stdio/HTTP 服务与按需目录模块 |
| `interior_engine/` | Mac + Windows | 已存在 Space、Scene、Solver、Catalog、Material、Render 等 |
| `interior_engine/catalog/items/` | Windows | 已有实际各品类参数化物件代码 |
| `tools/component_factory/` | Windows | 已建立专用目录、审核资产清单验证程序；历史 Blender CLI 暂留 `tools/` |
| `assets/manifests/` | Windows 生产、Mac 准入 | 已建立分片 manifest 索引及 Hash/QA 验证；无实际批准资产，不能替换 task22 的候选 manifest |
| `schema/` | Mac | 已有 v1 Item / Space / Scene JSON Schemas |
| `docs/`, `tests/`, `cases/`, `reference/` | 双方 | 已存在，继续保留历史基线、协作规范与测试 |
| `output/` | 本地 | 被 Git 忽略，不用于同步源代码 |

统一 Agent 模型制作规范见根目录 `AGENTS.md`、`CLAUDE.md`、`docs/COMPONENT_FACTORY.md`；Windows 共用本地批准资产库为 `C:\Users\i95i\mcp-workspace\interior-asset-library\`（不属于 Git）。

跨平台规则见 `docs/SYNC_POLICY.md`；按需 Schema 和组件类别见 `docs/SCHEMA_DISCOVERY.md`。CI 验证在 `.github/workflows/verify.yml`，但不替代 Windows Blender 与实际云端安全验收。

---

## 历史 task21 目录说明（迁移参考）

# 目录结构和约定

```text
interior/
├─ schema/                  正式 JSON Schema：item.v1、space.v1、scene.v1
├─ interior_engine/         引擎（Python，在 Blender 后台运行）
│  ├─ catalog/              模型注册表
│  │  └─ items/             每个品类一个文件：table.py、chair.py、sofa.py……
│  ├─ materials/            共享材质库（按 visual_standard.md）
│  ├─ presets/              光线和机位预设
│  ├─ space/                空间生成、墙段、分区
│  ├─ scene/                场景（物件清单）加载、add / edit / remove
│  ├─ solver/               锚点关系 → 坐标
│  ├─ validate/             校验，返回结构化错误和修复建议
│  ├─ render/               预览（Workbench / EEVEE）、高清（Cycles）
│  └─ export/               单模型 glb、分对象场景 glb、尺寸清单
├─ mcp/                     15 工具 FastMCP stdio + 可选 Streamable HTTP 服务层
│  ├─ run_server.py          入口；默认 stdio，--transport http 绑定 127.0.0.1:18765
│  └─ interior_mcp/
│     ├─ server.py           统一工具 schema；HTTP 模式 async→线程卸载、限流与 FIFO 排队
│     ├─ core.py             持久化、纯 Python 求解、Blender 子进程与共享文件锁
│     └─ http_transport.py   Bearer / 401、隔离路径、15 分钟签名 /files 下载
├─ cases/                   测试输入：单模型参数、空间、场景 JSON
├─ tests/                   自动测试（fixtures/item_metadata 是版本控制内的纯 JSON 实测元数据）
│  ├─ verify_remote_mcp.py  Streamable HTTP：401、15 工具、PNG/GLB/sha256 完整流程
│  └─ verify_remote_concurrency.py 真实 EEVEE + 3 排队 + 第五 BUSY + 活跃进程采样
├─ tools/                   命令行工具、目录图生成等
│  ├─ run_remote_mcp.ps1     用户态启动/停止 HTTP 与现有 Cloudflare Tunnel（非服务）
│  └─ task21_regressions.py  顺序运行三项 stdio 回归并留盘结果
├─ output/                  生成物（不进 git）
│  ├─ cache/items/           可配置默认元数据缓存（非版本控制）
│  ├─ mcp/                   stdio MCP 持久场景、预览、导出与目录索引
│  ├─ mcp_remote/            隔离的远程 HTTP MCP 持久目录、render/GLB/目录索引
│  ├─ .interior_blender.lock  stdio/HTTP 共用 Blender 单实例文件锁
│  ├─ task20/                task20 三轮 MCP、全量回归、日志和报告
│  └─ task21/                远程 HTTP、并发测试、回归结果、日志和部署报告
├─ prompts/                 发给 agent 的任务提示词存档
├─ docs/                    架构、路线图、结论、本文件
└─ reference/               视觉标杆、原型资料（只读参考）
```

## task15 新增接口

- `interior_engine/space/layout.py`：系统 Python 可直接导入 `derive(params)`、`outline(shell)`、`roof_height(params,x_cm,y_cm)`、`zones_for` 和 `schema_errors`；不导入 bpy 或 mathutils。有效输入的结果与既有 Space JSON 兼容。
- `interior_engine/space/generator.py`：Blender 专属建模与导出，调用 layout 纯 Python 数据。
- `tools/space_cli.py --input cases/spaces/<id>.json [--dest output/task15/spaces]`；无 `--dest` 默认 `output/spaces/<id>/`。
- `tests/verify_space.py`：系统 Python 对照 4 套基准 Space JSON、验证 6 个 `cases/spaces/invalid/*.json` 错误案例。
- `tools/material_lab.py`：B1 材质近景与 EEVEE 复核；历史 `material_sheet.py` 暂保留作为旧工具。
- `interior_engine/catalog/items/_soft.py`：task14 共用的确定性柔软表面几何。

## 约定

- **单位**：对外参数一律厘米；Blender 内部用米，换算只在引擎内部做。
- **每个品类一个文件**：`catalog/items/<family>.py`，用 `register()` 注册所有形态。新增品类不改引擎其他代码。
- **单模型独立**：每个形态都能 `generate(params)` 单独生成，不依赖空间和场景。
- **确定性**：不能用无种子的随机数；同样的输入，输出逐字节或逐数值一致。
- **命名**：场景里每件物品的 Blender 对象名、glb 节点名都等于场景里的 `id`。
- **输出位置**：一律写到 `output/`，不写进源码目录。
- **不改参考资料**：`reference/` 只读；原型文件夹 `space-mcp-prototype` 不改不删。
- **Blender**：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b` 模式；只用自带功能和自写代码。
- **渲染**：日常验证用 Workbench / EEVEE；Cycles 只用于最终图（这台 CPU 每张 1–7 分钟）。
- **汇报**：每个任务结束写 `output/<task>/report.md`，如实写做到和没做到的。