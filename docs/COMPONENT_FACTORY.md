# Interior 统一模型生产规范（Codex / Claude / ChatGPT）

**适用范围**：任何 Agent 使用已授权 Windows Blender 5.2.3 LTS 创建、优化、复核并登记 Interior 家具模型。根目录的 `AGENTS.md` 是跨 Agent 的强制入口；`CLAUDE.md` 指向相同规范。这个文件说明实际可执行命令及“什么时候才算入库”。

## 1. 一套代码，不是三个 Agent 各做一套

- **真正的参数化模型源码**：`interior_engine/catalog/items/<family>.py`；共享 Registry `interior_engine/catalog/registry.py`，Schema 在 `schema/item.v1.json`。
- **唯一生产引擎**：Windows Blender 5.2.3 LTS，后台 `-b -t 1`；生成使用既有 `tools/item_cli.py`。
- **统一调度和留痕**：`tools/component_factory/workflow.py`，同时负责产物目录、日志、文件锁、GLB 结构检查和 Blender 再导入。
- **三类 Agent**：Codex 可通过其允许的 Windows shell/OWL LAB 工具调用该命令；Claude 同理；ChatGPT 通过已授权的 OWL LAB Windows 工具调用。**AGENTS.md 本身不会自动授予电脑访问权限**，未连接/未授权时不可假装执行了 Blender。
- **离线资产不是 MCP 对外下载**：生产阶段可以使用 GLB；线上 Agent 不提供 GLB export/download，场景最后调用 `get_scene`。

## 2. 工作目录、并发、版本控制

| 位置 | 用途 | Git |
| --- | --- | --- |
| `interior_engine/catalog/items/` | 手写或优化的各品类参数生成器 | PR 提交 |
| `tools/component_factory/` | 唯一通用调度、Blender 再导入、结构 QA | PR 提交 |
| `output/component_factory/runs/<run_id>/` | 一次生成的参数、日志、GLB、预览、复验 | **Windows 本地共享，不入 Git** |
| `C:\Users\i95i\mcp-workspace\interior-asset-library\<family>\<id>\<version>\` | 已完成审核的本地不可变 GLB + metadata | **仅 Windows 本地** |
| `assets/manifests/` | 云端对象存储中已验证资产的 Git 索引 | 需 PR 审核 |
| 对象存储（待连接） | 线上 Studio 实际加载的批准 GLB | 不在 Git |
| `output/task22/assets/` | task22 的既有 90 件候选模型 | 保留，不自动批准/迁移 |

**Windows 原项目目录正在承载 task22 未提交工作**：不要切换该目录分支，也不要把新的优化任务放在它里面。另开干净工作树，例如：

```powershell
cd C:\Users\i95i\mcp-workspace\interior
git fetch origin
git worktree add -b win/component-table C:\Users\i95i\mcp-workspace\interior-component-table origin/main
cd C:\Users\i95i\mcp-workspace\interior-component-table
& C:\Python314\python.exe tools\sync.py status
```

同一台 Windows 的 OWL/Blender 任务**一次只有一个 Blender 实例**。来自不同组件工作树的构建调度统一使用原 `interior\output\.interior_blender.lock`（与现有 MCP 共锁），如果被占用立即失败，Agent 不许偷偷并发另起 Blender。长时间任务由 OWL 的托管后台进程执行并轮询日志；断开后先核对 `build.json`、`build.log` 和磁盘再决定是否重新运行。修改生成器必须走组件 PR，禁止向 `main` 直推。

## 3. 标准新建或优化步骤

**A. 明确来源。** 改源码前记录 `git rev-parse HEAD`、目标 family/form、当前参数、优化目标、旧版模型 SHA、视觉证据。先读 `reference/benchmark/visual_standard.md`，尤其材质、轮廓、比例、接缝、纹理。不要为了评分只修改渲染构图或只改 GLB 二进制。

**B. 代码修改。** 对模型的改进应写回独立的 `catalog/items/<family>.py`；保持无外部素材依赖、参数表有效、尺寸厘米、固定随机种子、确定性 Geometry/Metadata 以及已有 Space/Scene 兼容。新 family/form 必须在 Registry 中发现、Schema/测试通过。不能直接把 AI 生成的外部模型冒充原创。

**C. Windows Blender 构建（单件）**：

```powershell
cd C:\Users\i95i\mcp-workspace\interior-component-table
& C:\Python314\python.exe tools\component_factory\workflow.py build --run table-round-20261111-01 --family table --form round --params '{}'
```

仅在 Windows 上运行；可通过 `--blender <absolute-path>` 或 `INTERIOR_BLENDER` 指定已安装的其他授权 Blender 路径。run_id 要唯一、纯小写，已存在不覆盖。脚本先用既有 `item_cli.py` 创建单独 GLB、item.json、preview.png，再用 Blender 重新导入 GLB，对模型有效性进行验证，写入 JSON 证据。超时/失败保留日志并返回错误，而不是写假通过。

```text
output/component_factory/runs/table-round-20261111-01/
├── request.json
├── build.json
├── build.log
├── items/
│   └── table_round_<params_hash>/
│       ├── item.glb
│       ├── item.json
│       └── preview.png
├── import_check.json
└── inspection.json
```

**D. 检验**：

```powershell
& C:\Python314\python.exe tools\component_factory\workflow.py verify --run table-round-20261111-01
& C:\Python314\python.exe -m unittest discover -s tests -p 'test_*.py'
& C:\Python314\python.exe -B tests\verify_scene.py
```

机器通过仅说明 GLB Header/Scene/Mesh 存在、Blender 能重新导入、尺寸为正、metadata 与身份一致。仍须针对材质、视觉、尺寸、反光、碰撞和 Studio 进行人眼/实际浏览器审核。每次优化保留旧版和新版对比图及原本优化目标证据。**自动检查不自动批准主观视觉**。

**E. 人工审核与本地入库**：在本次 `runs/<run_id>/` 下保存真实 `studio.png`（Studio 场景截图）和任何材质近景证据文件，然后填 `review.json`。其中 source_glb_sha256 必须来自 `inspection.json`，不能手填猜测，审核人必须能追溯。

```json
{
  "reviewer": "human:reviewer-id",
  "approved": true,
  "source_glb_sha256": "<from inspection.json>",
  "qa": {
    "geometry": true,
    "dimensions": true,
    "materials": true,
    "visual": true,
    "studio": true,
    "rights": true
  },
  "rights": {
    "approved": true,
    "source": "self_generated",
    "license": "original"
  },
  "material_slots": ["wood"],
  "evidence": {
    "visual": "items/table_round_<hash>/preview.png",
    "studio": "studio.png",
    "materials": "material_closeup.png"
  }
}
```

示例仅展示**格式**，不要复制 example 作为真实审核结果；证据路径要存在，六项必须真实通过。然后：

```powershell
& C:\Python314\python.exe tools\component_factory\workflow.py stage --run table-round-20261111-01 --version 1.0.0 --review output\component_factory\runs\table-round-20261111-01\review.json
```

`stage` 会重新校验当前 GLB 的 hash 和 Blender 导入证据，核对审核人的 SHA、QA、权属、证据文件后，把 GLB 与 metadata 复制到Windows 所有组件工作区共享的**不可变版本库**（索引 `C:\Users\i95i\mcp-workspace\interior-asset-library\catalog.v1.json`），状态是 `local_approved_not_cloud_published`。不允许覆盖旧版本或把同版本同名模型悄悄替换。

**F. 云端正式发布（尚未自动化）**：由有权限的资产发布流程将已审核 GLB 上传到指定对象存储，读取远端实际字节校验 SHA，浏览器 Studio 加载并截图通过之后，才能编写 `assets/manifests/families/<family>.v1.json`、同步 `index.v1.json` 的分片 SHA，运行 `tools/component_factory/validate_manifest.py` 并通过 PR。未完成云端上传+Studio 复核时 **绝不**把它登记成正式 published，也不可填写虚构的 public_url。此阶段的自动上传/发布器尚未实现。

## 4. 不合格与回滚规则

- 缺少 GLB、preview、bbox、Blender reimport、审核人、素材授权或 Studio 证据 → **不能入本地批准库**。
- 从旧版优化得到新形态，必须增加 semantic version；不改旧版 GLB 和 hash，不能仅因为「代码变好了」就替换线上模型。
- 生成失败先查 `build.log`，不要重复运行同一 run_id 覆盖产物；换 run_id，并把失败保留为证据。
- 无法访问 Windows/Blender 时可以在 Mac/Codex/Claude 做**源码改动、测试、PR**，但完成状态只能是 `awaiting_windows_blender`。
- 云端测试失败必须保留原批准资产/旧 manifest，禁止把测试失败资产发布给 Studio。
- 任何时候不得编辑 Bloomroom、旧原型、DNS 或 task22 的在制云端文件。

## 5. Agent 统一的交付报告格式

每个建模任务按以下顺序报告：

```text
Agent: Codex | Claude | ChatGPT
Windows worktree / Git branch / commit:
Family / Form / Input parameters:
Optimization target / Before vs After:
Run ID / Blender version / Blender log path:
GLB path / SHA-256 / size / bbox_cm:
GLB reimport: PASS/FAIL
Visual/material/Studio evidence and reviewer:
Library state: candidate_verified | local_approved_not_cloud_published | cloud_published
GitHub PR:
Unfinished gates / external blockers:
```

真实是否 `cloud_published` 必须以对象存储远端 SHA、已合并 Git manifest、Studio 线上加载验证共同证明。不得仅因输出了 JSON 或版本号就声称已经发布。