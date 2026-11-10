# Interior：Mac / Windows 双机开发交接

## 已确立的协作边界

- GitHub 私有仓库：`https://github.com/tubban1/interior`，统一代码真相源；初始 `main` 来自 Windows 既有 `8331a8c`（task21 基线），**不是 task22 交付结果**。
- Mac：`/Users/wahaha/Documents/Me/Project/cursor/interior`；负责 MCP 公共契约、Scene/Space Schema、solver、Web 3D Studio、自动测试、云端部署。
- Windows：`C:\Users\i95i\mcp-workspace\interior`；负责 Blender 5.2.3 离线家具组件、模型材质、尺寸测量、离线资产批处理和审核。
- 云端请求期间不能调用 Windows Blender；浏览器 Studio 加载内部预生成 GLB，Agent 对外以 `get_scene` 收尾，不提供 GLB 下载/export 工具。
- 不改 Bloomroom、world2.co 的其他记录，不在未完成 task22 的 Windows 工作树中切换分支或重置。

## Mac 首次环境

已建 Python 3.14.7 虚拟环境：`.venv/`；已安装 MCP SDK 1.30.0、jsonschema。Node.js 22.23.3、npm 10.9.9、Git 2.50.1 可用。

```bash
cd /Users/wahaha/Documents/Me/Project/cursor/interior
source .venv/bin/activate
python -m unittest discover -s tests -p 'test_catalog_discovery.py' -v
git fetch origin
git status --short --branch
```

当前没有在 Mac 上配置 Blender；无需伪造 Blender 生成/渲染的绿灯。旧版 `verify_mcp`、`verify_scene` 若显式调用 Windows Blender，不应作为 Mac-only 验收。实际 SDK/云端完整流程应在 task22 合并后单独验收。

## 分支与文件归属

| 范围 | 主负责人 | 接口 |
|---|---|---|
| `mcp/`、`cloud/`、`docs/SCHEMA_DISCOVERY.md` | Mac | 通用 MCP/云端契约 |
| `interior_engine/space`、`solver`、`validate`、`schema/` | Mac | Room/Scene 规则 |
| `interior_engine/catalog/items/`、材质生产与 Blender 工具 | Windows | Component 原始数据和几何 |
| `assets/manifests`（计划）、完整资产验收报告 | Windows 创建、Mac 合并 | Immutable ID/SHA |
| `tests/` | 双方 | 各自新增前缀，避免同时修改同一测试 |

- Mac 用 `mac/<topic>` 分支；Windows 用 `win/component-<batch>`；稳定集成只入 `main`。
- 每个 PR 写明范围、测试证据、生成资产 SHA、影响的 Schema/manifest 版本。
- **不要**让 GitHub 分支与独立的 Windows 本地任务工作树强行共享未提交内容；task22 完成/保存后，Windows 另开 worktree 做新组件批次。
- 审核资产和源 `.blend` 体积大时存独立对象存储，GitHub 保存 manifest、代码、小型证据，避免不断向 Git 历史加入巨型二进制。
- `output/`、`.venv/`、`.env*` 秘钥、缓存、渲染日志不进 Git；引擎回归证据只提交非敏感、可重现摘要。
- 合并前跑 Mac Python 纯计算测试、Windows Blender 离线 QA、云端 MCP/Studio 集成测试；只有 Mac 的稳定 `main` 驱动部署。
- 初次从 Windows task22 转交时，先确保 task22 相关文件已提交并确认状态，再将其作为单独 PR 与此 Mac 分支集成。禁止覆盖另一个 Agent 的未提交文件。

## Component 的异步交付流程

Windows 生成单个 family/form 的候选形态与参数映射，运行离线预览和尺寸/材质检查 → 暂存资产 → 产生不含绝对路径的 `component_id, form, version, sha256, bbox_cm, material_slots, qa_status` → PR → Mac 复核 Schema 与浏览器渲染 → 合并 manifest → 新 Vercel 版本读取已审核资产。

候选失败不应自动污染线上目录。无需新增每品类 MCP 工具，按需目录见 `docs/SCHEMA_DISCOVERY.md`。

## 当前边界与下一步

`mac/schema-foundation` 目前只实现**尚未公开的**目录发现 Python 模块和测试；现有运行中 MCP 的工具列表不变，防止影响 task22。下一次集成应先核对 task22 最终 `report.md`、外网验收和当前 `main` SHA，再将发现接口加入正式服务并测量 tools/list 与实际响应长度。
