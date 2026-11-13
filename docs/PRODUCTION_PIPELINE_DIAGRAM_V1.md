> **2026-11-13 architecture update:** The canonical production lifecycle is [the five-stage pipeline](INTERIOR_FIVE_STAGE_PIPELINE_V1.md): 0 Catalog, 1 Worklist, 2 Execute, 3 AI Vision QA/Optimize/Ready, 4 Publish. Earlier S0-S10 tasks in this document remain internal implementation details or historical evidence, not separate external production stages. Human visual approval is by exception, not default.

# Interior 模型生产总流程图与交接入口 v1

**范围校正：** 新 [全家居覆盖盘点 v4](HOME_INVENTORY_COVERAGE_REPORT_V4.md) 大于旧 S0 制作范围。旧 S1/S2 是 1,208 个历史 Form 的局部计划，在新 Form 枚举与全量 S1 重排完成前不可自动启动新模型任务。

**S1 ????????** [S1_PRIORITY_ROADMAP_V1.md](S1_PRIORITY_ROADMAP_V1.md)?? S0 1,208 Form ???? 88 ???? QA + 1,120 ??????????? 37 ? IR ????????????? S2 SQLite ???????????????????????


**S0 ???????** [S0_FINAL_ACCEPTANCE_V3.md](S0_FINAL_ACCEPTANCE_V3.md)???????? **500 Family / 1,208 Form**????? 1,206 Form ??????????????S0 ????????????? Form ?????????????????S3 ???????? S1/S2 ?????????? S0 ??????????????????????


**S0 ??????? v2?** [S0_CANONICAL_PARAMETER_SYSTEM_V2.md](S0_CANONICAL_PARAMETER_SYSTEM_V2.md)?S0 ????? Form ??????????????? S1/S2 ?????????


**S0`S2 ```````** [S0_S2_ACCEPTANCE_V1.md](S0_S2_ACCEPTANCE_V1.md)`[`` 24`44 ``](S0_CATEGORY_HIERARCHY.md)`S0 ````` `audit_s0_s2.py` ```S1 ```` Blender Registry`S2 `````` Windows `task_queue_s2.py` ` SQLite`````````````````````````````


> 最后核对：2026-11-12。**本文件是唯一的流程图入口**；完整职责/文件读写见 [执行手册](PRODUCTION_HANDOFF_RUNBOOK_V1.md)，设计背景/版本与治理见 [主线规范](MODEL_PRODUCTION_MAINLINE_V1.md)。不要把图中标记「待接通」的步骤当作已经自动运行。

## 1. 一张图：谁输入 → 谁做 → 产物在哪里 → 谁接

```mermaid
flowchart TD
  S0["S0 规划源验证 / ChatGPT<br/>输入: catalog/*.v1.json + 参数合同<br/>输出: 00_s0_verified.json<br/>已实现: 快照"]
  S1["S1 缺口规划 / ChatGPT<br/>读取: S0 + model_roadmap + 源码注册<br/>输出: 01_s1_runtime_gap.json<br/>已实现: 静态缺口"]
  S2["S2 拆单与领取 / 调度器<br/>读取: 01 + Night Factory jobs + QA issue<br/>输出: 02_s2_task_plan.json<br/>现状: 任务草案; 自动领取待接通"]
  D{"任务类型"}
  S3["S3 新 family/form / ChatGPT<br/>读取: task + schema + visual_standard<br/>输出: Git branch/commit + 源码 + PR<br/>已实测: IR-020"]
  S4["S4 批量构建 / Windows Blender Worker<br/>读取: source_commit + family/form/params<br/>输出: run_id/{build.json,item.glb,preview.png}<br/>已运行"]
  S5["S5 技术 QA / Component Factory + 独立 QA<br/>读取: run_dir + GLB + import/inspection/qa<br/>输出: 03_build_technical.json<br/>已实测"]
  PASS{"S5 技术门禁通过?"}
  S6["S6 视觉/真实 Studio / 独立 QA<br/>读取: 04_visual_browser_queue.json + 本地同 SHA GLB<br/>输出: browser.v1.json + PNG + 07_browser_technical.json<br/>现状: Mac Chrome 已实测; 人工视觉和跨机传输未接通"]
  V{"S6 审查通过?"}
  S7["S7 缺陷优化 / Claude<br/>读取: 05_optimization_handoff.json<br/>输出: 新源码 commit + 新 run_id + 新 GLB<br/>现状: 有历史实例; 自动接单待接通"]
  S8["S8 审批及 Stage / 授权 Reviewer<br/>读取: S5/S6 真实证据 + rights + 精确 GLB SHA<br/>输出: 不可变本地 asset library + catalog.v1.json<br/>现状: Stage 工具有; 本批未批准"]
  S9["S9 云端发布 / Publisher<br/>读取: 已批准 asset library<br/>输出: 远端 SHA 校验 + Manifest PR + release receipt<br/>待接通"]
  S10["S10 线上监控 / 运维+规划器<br/>读取: Viewer/MCP release-id+错误<br/>输出: 监控与 issue → 下一批计划<br/>待接通"]
  S0 --> S1 --> S2 --> D
  D -->|"new_form"| S3 --> S4
  D -->|"parameter_variation 或 rebuild"| S4
  D -->|"repair"| S7
  S4 --> S5 --> PASS
  PASS -->|"否"| S7
  PASS -->|"是"| S6 --> V
  V -->|"否"| S7
  V -->|"是 + 实际授权审批"| S8 --> S9 --> S10 --> S1
  S7 -->|"新版本；旧 GLB 不覆盖"| S4

  classDef ready fill:#dff7e6,stroke:#228B52,color:#16492f
  classDef partial fill:#fff2d6,stroke:#ae7817,color:#684306
  classDef blocked fill:#fbe5e5,stroke:#ae4444,color:#6b2020
  class S0,S1,S3,S4,S5 ready
  class S2,S6,S7,S8 partial
  class S9,S10 blocked
```

**颜色只是实现进度，并非模型验收状态。** “已有”指已经通过真实任务或代码测试；“部分”指文件接口存在但自动执行未连通；“待接通”指当前没有可运行的完整发布/监控环。

## 2. 最关键的三个目录，绝不混淆

**A. 项目规则和源码（Git 审核）**：`catalog/`、`docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md`、`interior_engine/catalog/items/`、`assets/manifests/`。正式版本以 `main` 的 commit 为准，**工作树分支只是开发候选**。

**B. 工厂产物（具体执行工作树，本地）：**`output/component_factory/runs/<run_id>/`。含 `request.json`、`build.json`、`import_check.json`、`inspection.json`、`items/<id>/item.glb`、`qa/reimport_report.json`、`qa/reimport_cycles.png`。此处的 GLB 是**候选**，不是在线发布资产。

**C. 标准交接快照（本 PR 的独立工作树）：**
`C:\Users\i95i\mcp-workspace\interior-production-handoff\output\production\<batch_id>\`。

| 文件 | 谁写/从哪里获取 | 谁接收、做什么 |
|---|---|---|
| `00_s0_verified.json` | `audit_s0_s2.py` 读 Git 规划并计算 SHA | S1 规划器确认源版本 |
| `01_s1_runtime_gap.json` | `plan` 对比 roadmap 和实际源码注册声明 | S2 判定哪些是缺失 Form、哪些已在源码里 |
| `02_s2_task_plan.json` | `plan/ingest` 输出待开发或已生产任务身份 | S3 ChatGPT、S4 Blender 或 S7 Claude；**当前不是自动接单** |
| `03_build_technical.json` | `handoff.py ingest` 只读 GLB 原件和技术 QA | S6 读取 PASS；S7 读取 FAIL，必须核对 GLB SHA |
| `04_visual_browser_queue.json` | `ingest` 自动整理 S5 PASS 候选 | **下一道环节 S6**：独立 QA/Browser 读取并逐件验收 |
| `05_optimization_handoff.json` | `ingest` 归档失败和待调查项 | **S7 Claude** 经实际任务授权才领取；文件生成 ≠ Claude 已启动 |
| `06_release_gate.json` | `ingest` 对人工审核/权属/证据预检 | S8 不满足门禁禁止 Stage；S9 只能接正式 Stage 的库 |
| `batch_status.json` | `ingest` 写当前汇总 | 用户和调度器先看此文件判断真正的下一步 |

## 3. 执行机制：哪个程序真的在干什么

- **规划/交接代码（已实测）**：`tools/production/audit_s0_s2.py / task_queue_s2.py (S0?S2); handoff.py ingest (S4?S8)`。它只扫描 Git、磁盘及真实 GLB SHA，不启动 Blender/Claude，也不 Stage/发布。
- **新模型设计（已实测）**：ChatGPT 在独立 worktree 按 `IR-xxx` 提交参数化几何源码；IR-020 示例已单独建分支，但正式 main 是否合并必须另查。
- **夜间生产（已有 OS 计划）**：Windows Task Scheduler `InteriorNightFactory-Windows` → `tools/night_factory/worker.py tick` → `workflow.py build`。Mac LaunchAgent 同源 jobs 分片；它是**参数变体生产**，不是 Claude AI 代码创作。
- **技术 QA（已实测）**：`workflow.py verify` / `qa-render` 加上独立只读 `handoff.py ingest`。旧 Codex 38 件是 `qa_worker.py` + `qa_blender.py`，由本地 Python+Blender 执行。
- **Claude 任务能力（已有，但与本入口未连接）**：Windows `C:\Users\i95i\.claude\scheduled-tasks\interior-task02...` 中有过去的 Claude 任务指令，Task11 生成过 `output/task11/report.md`。它**证明存在独立任务机制**，但不等于今天自动领取 `05_optimization_handoff.json`。Claude Task23 先编写优化代码，然后 `run_t23.ps1` 本地后台重建。
- **本地资产 Stage（已有）**：`workflow.py stage --run ... --version ... --review ...`；必须审核人批准**同一个 SHA**，视觉/Studio/rights 有真实证据。输出 `C:\Users\i95i\mcp-workspace\interior-asset-library\catalog.v1.json` 和不可变 GLB。
- **云端正式发布（待接通）**：Uploader、远端 SHA 验证、真实 Browser Preview、`assets/manifests/` PR、灰度与回滚回执。业务 MCP 终点为 `get_scene`，不提供公开 GLB 下载。

## 4. 当前真实测试与下一步：先接 S6，随后 S7 与 S8/S9

最新已核对的真实文件快照（非实时自动刷新）：

- `output/production/20261112-task23-regression/batch_status.json`：Claude 的 **37/37 技术 QA PASS**，当前下一环节 **S6 独立视觉/Viewer QA**，人工审批 **0**，`AI_optimization_dispatched=false`。
- `output/production/20261112-ir020-probe/batch_status.json`：ChatGPT 的新 `bench/dining_straight` 1/1 技术 QA PASS，等待 S6。
- `assets/manifests/index.v1.json`：`bootstrap_no_published_assets`，说明未有本版正式发布资产记录。
- 全流程自动闭环 **尚未完成**，尤其缺少 S4 完成事件→S5 自动汇总、S6 Windows→Mac 私有传输和视觉签核、S7 Claude 真实自动领取、S9 Publisher。

### 下一步推荐按顺序落地

**P1｜扩展已经实测的 S6（最靠近当前堵点）**：Mac Chrome/Playwright 已对本地夜间候选成功加载并产生三视角 PNG；现在要建立 Windows→Mac 授权私有 QA 资产传输，按 `04_visual_browser_queue.json` 对 37 件真实 GLB 逐件校验同 SHA，接 `s6_attach.py` 后执行独立视觉/Studio 评审；未通过的生成 issue。

**P2｜复用 Claude 的既有定时任务能力**：新增一个明确指令只读拉取 `05_optimization_handoff.json` 中真正失败且未领取的 issue，带 lease/幂等/处理回执；保留旧任务 02–11，避免重复启动修复或把旧任务误当新 issue。

**P3｜正式发布链**：把 S6 PASS 的精确 SHA 交人工审批；通过 `stage` 写本地不可变库，再接 uploader + 远端 SHA + Preview Studio + Manifest PR + 灰度/回滚。没有审查不自动上线。

**P4｜真正无人值守**：将现有 Blender Worker 完成事件接到 `ingest`，将 S6/S7 的回执接中央任务状态，形成“规划→生产→QA→优化→复验→批准→发布→反馈”的可恢复闭环。任何阶段不得把“文件任务存在”假称“已由 Agent 领取”。

## 5. 文件从哪里看

- 全流程图：**本文件** `docs/PRODUCTION_PIPELINE_DIAGRAM_V1.md`
- 操作手册：`docs/PRODUCTION_HANDOFF_RUNBOOK_V1.md`
- 架构规范：`docs/MODEL_PRODUCTION_MAINLINE_V1.md`
- 可运行适配器：`tools/production/handoff.py`
- 批次汇总：`output/production/<batch_id>/batch_status.json`