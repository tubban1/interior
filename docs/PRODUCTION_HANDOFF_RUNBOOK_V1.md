> **2026-11-13 architecture update:** The canonical production lifecycle is [the five-stage pipeline](INTERIOR_FIVE_STAGE_PIPELINE_V1.md): 0 Catalog, 1 Worklist, 2 Execute, 3 AI Vision QA/Optimize/Ready, 4 Publish. Earlier S0-S10 tasks in this document remain internal implementation details or historical evidence, not separate external production stages. Human visual approval is by exception, not default.

# Interior 模型生产主线：逐环节执行与交接手册 v1

**S0`S2 ```````** [S0_S2_ACCEPTANCE_V1.md](S0_S2_ACCEPTANCE_V1.md)`[`` 24`44 ``](S0_CATEGORY_HIERARCHY.md)`S0 ````` `audit_s0_s2.py` ```S1 ```` Blender Registry`S2 `````` Windows `task_queue_s2.py` ` SQLite`````````````````````````````


**全流程图入口：** [PRODUCTION_PIPELINE_DIAGRAM_V1.md](PRODUCTION_PIPELINE_DIAGRAM_V1.md)；图上标注了 S0–S10 的负责人、输入、输出、交接与已接通状态。

日期：2026-11-12。地位：**已实现 S0/S1/S2 的只读计划快照、S4/S5 的真实证据整合、S6/S7 的文件任务交接、S8 的发布门禁初检；没有把后续尚未实现的 Agent 唤醒和云端发布宣称完成。**

本工程分支：`win/production-handoff-v1`，工作树：`C:\Users\i95i\mcp-workspace\interior-production-handoff\`。
执行器：`tools/production/handoff.py`。底层统一工厂：`tools/component_factory/workflow.py`。测试：`tests/test_production_handoff.py`。既有总体规划在主工作树 `docs/MODEL_PRODUCTION_MAINLINE_V1.md`（仍需纳入 PR）。Git 是计划/生成器/发布 Manifest 的版本权威；`output/` 是本地证据与交接快照，不是永久跨机状态数据库。

## A. 每一环节：读取什么、做什么、输出到哪、谁来接

| 环节 | 负责人 | 输入：来源路径与读取方式 | 具体执行 | 输出：精确路径/内容 | 谁怎么接 + 通过门禁 | 实际状态 |
|---|---|---|---|---|---|---|
| **S0 规划来源** | ChatGPT 规划器 | `catalog/home_object_inventory.v1.json`、`home_categories.v1.json`、`home_parameter_ontology.v1.json`、`home_parameter_profiles.v1.json`、`parametric_extensions.v1.json`、`model_roadmap.v1.json`、`docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md`、`schema/parametric_template.v1.json` | 读源文件、记录逐文件 SHA256 和 Git commit，不复制出新的第二份权威词典 | `output/production/<batch>/00_s0_verified.json`：源路径、hash、版本、存在性 | **S1** 读此快照；缺文件禁止继续，源变了要新批次；复杂语义一致性仍需加强 | 文件校验/快照已实装 |
| **S1 规划/缺口** | ChatGPT | S0 快照 + `catalog/model_roadmap.v1.json` + `interior_engine/catalog/items/*.py` | 解析 37 个路线图项，静态 AST 检测 `register(family,form)`，标记已有源码、缺失 Form、受依赖阻断；不把尺寸/颜色变体当新模型 | `output/production/<batch>/01_s1_runtime_gap.json`：每个 IR 编号的 family/form/状态/优先级/源码路径 | **S2** 从 gap report 读取待开发项；源码中的静态声明**不是** Blender 运行时成功证明；跨未合并 worktree 还须去重 | 已实装静态差距扫描 |
| **S2 拆单/派工** | ChatGPT / 统一调度器 | S1 gap report；`tools/night_factory/jobs.v1.json`（已注册 Form 的参数变体）以及缺陷队列 | 按 new_form/parameter_variation/repair 分流，禁止重复 task ID；目前产出只读草案，没有中央租约 | `output/production/<batch>/02_s2_task_plan.json`：任务、owner、next_actor、run_id | **S3** 领真正缺的 Form；**S4** 领已实现 Form；**S7** 领缺陷。Mac/Windows 的旧 SQLite 依然只是本地队列 | 草案适配已实装；中央调度与自动 Agent 领取仍未实现 |
| **S3 ChatGPT 新模型源码** | **ChatGPT** | S2 的 IR 编号、参数系统、`schema/parametric_template.v1.json`、视觉标准、已注册源码 | 在独立 worktree/branch 改 `interior_engine/catalog/items/<family>.py`，提交 PR；不接触 Claude/Night Worker 正在运行的代码 | 新 Git commit / PR、声明式参数、新的 family/form 生成器与测试；例如 IR-020 `bench/dining_straight` 在 `win/chatgpt-ir020-dining-bench`，提交 `8101feb` | **S4** 从**该 commit** 的独立 Windows worktree 运行 Blender。PR 未合并时不视为正式 main 生成能力 | ChatGPT 新建模型已实测 |
| **S4 Blender 批量生产** | Windows Blender 5.2.3 / Component Factory / Night Worker | S2 的 family/form/params；S3 的源码版本；`tools/component_factory/workflow.py` | `workflow.py build --run <run_id> --family <family> --form <form> --params <JSON>`，单进程 `-b -t 1` 和共享锁。失败/超时先核对进程和日志，不能重复生成 | **该执行工作树** `output/component_factory/runs/<run_id>/{request.json,build.json,build.log,items/*/item.glb,item.json,preview.png,import_check.json,inspection.json}` | **S5** 只读已完成的目录。跨 Mac/Windows 须有安全 QA 资产复制/远端 SHA 检查，不能直接引用对方本地盘 | 工厂已存在并实测 |
| **S5 技术 QA** | 独立 QA + Component Factory | S4 原始 GLB、build/import/inspection/`qa/reimport_report.json`、`qa/reimport_cycles.png` | 原工厂运行 `verify`/`qa-render`；本适配器 `ingest` 重新读取**真实文件并计算 GLB SHA**、比对 inspection/import/QA hash、材质、UV、bbox 和异常拓扑 | `output/production/<batch>/03_build_technical.json`：每件任务的原始 run、修复后 run、逐 gate、SHA、证据位置、机器技术状态 | PASS → **S6**；FAIL → **S7**。没有完整 QA PNG/重导入证据不能显示 PASS。法线计数异常标为复核，不默认判缺陷 | 已实装并对 Claude 37 件 + ChatGPT IR-020 实测 |
| **S6 视觉及 Viewer QA** | 独立 QA（ChatGPT 可审渲染，Mac Browser/Studio 验真） | `04_visual_browser_queue.json` 中的 GLB SHA、源 commit、QA 图片路径；`reference/benchmark/visual_standard.md` | 要看多角度、材质近景、接缝/悬空/功能语义、Browser Studio 加载和性能；Viewer 资产传输须比对同一个 GLB SHA | **已实装待办队列：** `output/production/<batch>/04_visual_browser_queue.json`；**待开发回执：** `<run_dir>/qa/visual.v1.json`、`browser.v1.json`、截图和验收人 | 有缺陷发 **S7**；没有缺陷且独立审查合格交 **S8**；不允许 AI 写 `human:xxx` 冒充人工签字 | 队列已实装；Browser 自动验收和远端 QA 中转未接通 |
| **S7 Claude 优化** | **Claude**（专项 Agent） | `05_optimization_handoff.json` 的 issue_id、错误、旧 SHA/source_commit、GLB、QA 图片、日志；原始源码 | Claude 获得真实授权/领取后，在独立分支聚合同类根因→代码修复→静态回归→新 commit→新 run_id 重建 | **已实装任务文件：** `output/production/<batch>/05_optimization_handoff.json`；**优化后**新源码 commit、新 GLB 和新 QA 证据，仍在对应执行 worktree | **S5** 用**新 GLB SHA**重复验证；旧 run 永不覆盖；通过后重入 S6。任务文件不等于“Claude AI 已接单” | Claude 真实 Task23 已有修复案例；本程序**未自动调用 Claude** |
| **S8 人工审批+不可变资产库** | 真实授权审核者 + Windows `stage` | S5 技术 pass、S6 实际 Browser/视觉证据、权属、GLB SHA、`review.json` | `workflow.py stage --run <run_id> --version <semver> --review <review.json>`，原工厂再次核对 SHA、六项 QA、审查者、证据 | **已实装门禁预检：** `output/production/<batch>/06_release_gate.json`；成功 stage 后资产应在 `C:\Users\i95i\mcp-workspace\interior-asset-library\<family>\<id>\<version>\`、`catalog.v1.json` | **S9** 只读本地 immutable approved library 的 metadata/SHA，不能从候选 output 直接上传 | Stage 底层已有；现无人工审核记录，本批 0 件入库 |
| **S9 云端批量发布** | Publisher / PR/CI 审核 | S8 经批准库的对象、SHA、metadata、rights、Git `assets/manifests/index.v1.json` | 待开发：暂存上传→远端逐字节 SHA 校验→真实 Preview Viewer 验证→Manifest family shard/index PR→CI/审批→灰度发布和回滚回执 | **目标**：远端 `components/<family>/<asset_id>/<version>/<SHA>.glb`；Git `assets/manifests/families/<family>.v1.json` 与 `index.v1.json`；`output/production/releases/<release_id>/release_receipt.json` | **S10** 只能按已发布 release_id/SHA 读取。Agent MCP 用 `get_scene`，不提供公开 GLB export | **未接通**，当前主线 Manifest 为 `bootstrap_no_published_assets`，不可谎称已上线 |
| **S10 线上反馈** | DevOps / ChatGPT / Claude | 线上 MCP、Viewer 加载/材质/性能/错误日志，用户对精确 asset/version/SHA 的反馈 | 待开发：产出带证据 incident；影响范围/严重程度分派 S1 增补或 S7 修复，重大问题切回已批准旧 release | **目标** `output/production/monitoring/<date>.json` 和中央事件账本 | **S1/S2** 读问题计划新 Form；**S7** 读缺陷发 Claude；不可破坏已发布历史 GLB | 目前缺模型生产反馈闭环 |

## B. 当前可执行命令（Windows）

从以下目录运行：

`C:\Users\i95i\mcp-workspace\interior-production-handoff\`

1. 从原始规划读任务和去重：

    & C:\Python314\python.exe -B tools\production\audit_s0_s2.py --batch 20261112-roadmap-probe

2. 读取 ChatGPT 新做的 `IR-020` 真实产物：

    & C:\Python314\python.exe -B tools\production\handoff.py ingest --batch 20261112-ir020-probe --runs-dir C:\Users\i95i\mcp-workspace\interior-chatgpt-ir020\output\component_factory\runs --run cgpt-ir020-dining-bench-v2 --task-id IR-020

3. 读取 Claude 的 37 件历史 QA + 两件失败后的新版本：

    & C:\Python314\python.exe -B tools\production\handoff.py ingest --batch 20261112-task23-regression --runs-dir C:\Users\i95i\mcp-workspace\interior-claude-optimize\output\component_factory\runs --jobs C:\Users\i95i\mcp-workspace\interior-claude-optimize\output\claude_optimization_20261112\jobs_t23.json --prefix claude-t23-a --repair-prefix claude-t23-b

## C. 所有交接文件固定位置

`output/production/<batch_id>/`：

- `00_s0_verified.json` — S0 源码/规划文件 SHA 和版本。
- `01_s1_runtime_gap.json` — S1 对每个计划 Form 的静态缺口分析（由 `plan` 命令生成）。
- `02_s2_task_plan.json` — S2 任务草案或已完成生产任务索引。字段 `type` 表明是否只是草案。
- `03_build_technical.json` — S4/S5 每个候选的详细输入、技术 gate、实际 SHA、原/修复 run。
- `04_visual_browser_queue.json` — S6 未审批独立视觉/Studio 任务；**文件存在不代表已分派给 QA 服务**。
- `05_optimization_handoff.json` — S7 Claude 缺陷队列，`handoff_status=queued_local_not_sent_to_agent` 表示仅生成文件。
- `06_release_gate.json` — S8 缺失人工审查、Studio、rights 时阻断；不代替真实 `stage` 或 S9 发布。
- `batch_status.json` — 当前状态总览，字段 `AI_optimization_dispatched=false`、`end_to_end=false` 不得假造为 true。
- `batch_report.md` — 给项目负责人看的可追溯摘要。

## D. QA 与优化的自动闭环还欠什么

已打通的是 **生产证据文件读取 → 技术核验 → 视觉待办/Claude 问题清单/审批门禁文件**。要做到“自动接力”还需要：

1. **事件接入**：Night Factory/Component Factory 结束一个 run 后发统一 `task_id + GLB_SHA + run_dir` 事件，自动调用 ingest（当前是主动运行一次，不是监听中）。
2. **Agent 领取**：实现中央 lease/幂等/权限的 Agent 调度；让授权 Claude 真正读取问题清单、返回源码 commit 和修复结果。脚本自行调用 Blender ≠ Claude 在线。
3. **视觉/Browser 证据**：上传候选到隔离私有 QA 中转，Mac Browser 用同一 SHA 验证，多角度、材质、Studio 截图回传，不能自动伪造 `human:reviewer`。
4. **审批/正式发布**：在 S8 已批准后发布器才能上传，远端 SHA+Preview+Manifest PR+回滚都必须具备；当前项目没有这一整段执行器。
5. **中央日报和事件账本**：不能长期把 Mac SQLite、Windows SQLite、Claude 临时日志当作四套互不相认的权威；先把协议合并，再迁移到共享事务账本，不能重复领取。

## E. 实际验收证据与分工

- 原路线图 37 项：已输出 S0/S1/S2 的只读缺口和待办。静态分析确认其中部分 Form 已声明在 main，但不能自动代表已 runtime 注册/已发布。
- Claude Task23 37 件：**37/37 技术 gate pass，4 条历史失败或法线调查事项，未解决的阻断失败 0；S6 仍 37 件等待。**
- ChatGPT IR-020：**1/1 技术 gate pass，S6 仍 1 件等待。**
- 所有批次：**0 件符合自动的 S8 审批预检，0 件获证正式发布。**
- AI 分工：**ChatGPT 负责新几何开发，Windows Blender 负责生成，独立 QA 负责验收，Claude 负责按证据优化，授权审批人/Publisher 负责最后发布。**
- 运行约束：不得重启已有 Worker、重复生成 GLB、修改活跃 Claude 分支、直接改主线或发布候选。异常时先查磁盘和进程，不因为远程调用超时猜测失败。


## F. S6 已实装的真实 Chrome 验收与证据交接（2026-11-12）

本节更新 A 表中的 S6：**Browser 技术门禁已经有独立执行器**；视觉审美/功能评分和人工签字仍需后续 Reviewer。两者不可混淆。

1. 任意执行主机（Mac 优先）从 S6 队列读取准确 `run_id` 和 `glb_sha256`。候选 GLB 必须已合法位于该主机上；如果来自 Windows，先通过授权的私有传输方式复制过来，再独立计算 SHA 核对。**浏览器绝不通过 Git 拉取大型 GLB**。
2. Mac 运行（下面仅示例，参数必须替换为实际已 SHA 校验的候选）：

    node tools/production/s6_browser_qa.cjs --glb /path/to/item.glb --expected-sha <sha256> --run-id <run_id> --out /private/local/qa-evidence/

3. 该执行器只在 `127.0.0.1` 的临时 HTTP 端口提供**指定** GLB，打开真实 Chrome/Playwright，使用与生产 Viewer 相同的 Three.js 0.180 GLTFLoader，并捕获 3 个真实视角 PNG、网格/三角形/材质/包围盒、WebGL 上下文与浏览器 Console 错误。运行完自动关闭浏览器和临时 HTTP 服务。**结果是 `<run_id>-browser.v1.json`，不是“已批准”。**
4. Mac 真实测试：夜间 Worker 候选 `night-candle-taper-2c6d991cd1-a1`，GLB SHA `52c7cef42e20f7f880a89839e4fcc48e03f8c7f08ffd8e997746033f0d550e87`，Chrome 渲染了 4 meshes / 9,268 triangles 并写 3 视角，`browser_pass=true`。证据保存在 `/Users/wahaha/interior-night-worker/output/production/s6_browser_20261112/`。**这不是自动批准模型材质质量**；截图里旧 GLB 色彩不足仍是 S6 视觉问题。
5. 将严格同一 SHA 的 Browser 产物与 `04_visual_browser_queue.json` 放到同一证据目录，运行：

    python tools/production/s6_attach.py --queue /path/04_visual_browser_queue.json --reports-dir /private/local/qa-evidence --out /private/local/batch/S6/

6. `s6_attach.py` 重新验证 run ID、GLB SHA、3 个 PNG 文件内容哈希和大小，输出 `07_browser_technical.json`。Windows/Mac 路径不同也不靠路径字符串假定共享文件：从指定证据目录按安全 basename 解析。即使 `browser_technical_pass`，`S6_visual_status=awaiting_independent_visual_reviewer`，`S8_approved=false`、`published=false`。
7. 只有独立 Reviewer 看图、与 `reference/benchmark/visual_standard.md` 对照并在真实 Studio 加载确认之后，才按问题清单发 Claude 或交人工批准。未经此步绝不改变 `review.json`、`assets/manifests/` 或本地不可变库。

验证：Mac 真机 1 件真实 GLB 的 Chrome/Playwright 测试通过、3 个 PNG hash 复核通过；Windows `tests/test_s6_attach.py` 有 5 项测试检查 SHA 不一致、文件丢失、截图篡改与禁用自动批准。**将 Windows 的 37 件候选安全复制到 Mac 以及全量 Browser/视觉验收仍未完成**。


### F.1 Windows → Mac 私有 QA 中转（已实测 1 件，正式批量还需编排）

**唯一源实现**：`tools/production/qa_relay.py`，使用 Python 标准库；`serve` 在 Mac 绑定指定 LAN IP 的**临时 TLS** 监听端口，只接受带一次性随机授权令牌的 `PUT /candidate/<run_id>`，不提供读取/下载接口，不公开 internet 端口。`send` 在 Windows 对原 GLB 计算 SHA 后用证书验证的 HTTPS 上传。Mac 接收时再次独立流式 SHA256 校验并原子保存为 `<run_id>/<sha>.glb`，产生 `relay_receipt.json`；最大单件 50 MiB，限制上传件数/存活时间，之后自动关闭。TLS 的私钥/令牌仅在临时 QA 环境使用，完成后删除。

2026-11-12 真实跨机验证：Windows `claude-t23-a-03-bench-entry` GLB，590,664 字节、SHA `bf9f261acf87b34151c7cfea33233c4a1e888b6370c15f1124a8fee57f850396`。Mac 接收后 Chrome/Three.js 成功重导入和渲染三视角，`s6_attach.py` 再验三个图片 SHA 和 GLB SHA，结果 `browser_technical_pass=1`、`visual_approved=false`，正式发布数仍为 0。Mac 证据：

`/Users/wahaha/interior-night-worker/output/production/qa_inbox_smoke/{assets, browser, attached}/`

传输仅测试过单件且只在内网，不代表 37 件 Windows 候选已全量传输。**生产上线前**还要从统一 `04_visual_browser_queue.json` 自动生成服务端允许清单、轮换证书与短期令牌、实现批量幂等上传及中央回执，再跑全量 Browser QA。临时测试服务已经正常退出，双方临时令牌及 Mac TLS 私钥已清理。
