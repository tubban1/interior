> **2026-11-13 architecture update:** The canonical production lifecycle is [the five-stage pipeline](INTERIOR_FIVE_STAGE_PIPELINE_V1.md): 0 Catalog, 1 Worklist, 2 Execute, 3 AI Vision QA/Optimize/Ready, 4 Publish. Earlier S0-S10 tasks in this document remain internal implementation details or historical evidence, not separate external production stages. Human visual approval is by exception, not default.

# Interior 模型生产主线规范 v1

**S1 ????????** [S1_PRIORITY_ROADMAP_V1.md](S1_PRIORITY_ROADMAP_V1.md)?? S0 1,208 Form ???? 88 ???? QA + 1,120 ??????????? 37 ? IR ????????????? S2 SQLite ???????????????????????


**S0 ???????** [S0_FINAL_ACCEPTANCE_V3.md](S0_FINAL_ACCEPTANCE_V3.md)???????? **500 Family / 1,208 Form**????? 1,206 Form ??????????????S0 ????????????? Form ?????????????????S3 ???????? S1/S2 ?????????? S0 ??????????????????????


**`` S0`S2 `````** [S0_S2_ACCEPTANCE_V1.md](S0_S2_ACCEPTANCE_V1.md)`[24 Category / 44 Group ``](S0_CATEGORY_HIERARCHY.md)```` Blender Registry ` Windows `` S2 SQLite ``````````````` `handoff.py plan` `````

**查看完整流程图：** [PRODUCTION_PIPELINE_DIAGRAM_V1.md](PRODUCTION_PIPELINE_DIAGRAM_V1.md)。执行细节见 [PRODUCTION_HANDOFF_RUNBOOK_V1.md](PRODUCTION_HANDOFF_RUNBOOK_V1.md)。

- 状态：总体架构基线；已在独立分支 win/production-handoff-v1 中实现 S0/S1/S2 只读规划快照、S4/S5 技术证据整合、S6/S7 本地交接文件、S8 发布前门禁初检。尚未实现中央租约、Claude AI 自动接单、Browser 全量 QA、资产正式上线及线上反馈闭环。详见 docs/PRODUCTION_HANDOFF_RUNBOOK_V1.md。
- 日期：2026-11-12（Europe/Zurich）
- 目标：将规划 → 拆单 → 参数化源码 → Blender 候选 → 技术 QA → 视觉/Viewer QA → 根因修复 → 审批入库 → 云端发布 → 线上反馈，连接成一条可追踪主线。
- 范围：家居/室外组件 Family/Form、参数变体、GLB、Blender/Three.js 与云端已审核资产；不修改已运行的 task22、Night Factory、Claude task23、域名或生产模型。
- 原则：一个代码主线（GitHub main）、一个任务身份、一个状态账本、一个候选资产协议、一套门禁；实现可由 Mac/Windows 多个执行者分工。
- 注意：下文明确区分【现有】和【新增】。标记为新增的路径、CLI、服务和 Schema 是本次实施目标，**目前不是已上线或可调用能力**。

## 0. 总图与数据权威

主路径：
S0 规划源校验 → S1 生产计划与缺口 → S2 任务拆解/调度 → S3 参数化源码开发（新 Form 才需要） → S4 Blender 候选构建 → S5 技术 QA → S6 视觉/Browser QA → S7 根因修复并返回 S4/S5 → S8 人工审批/本地不可变入库 → S9 云端批量发布 → S10 监控反馈至 S1/S2。

S5/S6 失败必经 S7；通过才允许进入 S8。S3 的新源码必须先在独立分支开发、测试；用于发布的代码经 PR 进入 main，并用最终锁定的源码版本完成资产追溯，不得把未合并的试验分支当发布基线。

四层权威，不混用：
1. 产品范围/参数语义：Git 版本化的 catalog/、schema/、docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md。
2. 真正可执行的生成能力：Git 对应 commit 下的 interior_engine/catalog/registry.py、interior_engine/catalog/items/、interior_engine/materials/；注册器与词典冲突时，标记为待实现/blocked，不假装可以生产。
3. 运行状态：唯一控制账本【新增】（任务、租约、尝试、工序、错误、证据 URI）；当前已有两个独立的 SQLite/任务调度，尚未统一。不得把 Mac 和 Windows 各自的 SQLite 都称作全局真相。
4. 资产状态：Windows 本地候选 → 经审签名的本地不可变库 → 远端对象 SHA 已验证 + Git 发布 Manifest + Viewer 实测。只有最后一个状态叫 published。

代码仓库：tubban1/interior（Private），最终 Git 主线为 main。独立 worktree 是隔离执行环境，不是产品分支。Mac 云端/场景、Windows Blender 生成器通过 PR 汇合。output/ 只存本机证据，不进入 Git。

现有主要目录：
- Windows 主仓库：C:\Users\i95i\mcp-workspace\interior\
- Windows 夜间执行工作树：C:\Users\i95i\mcp-workspace\interior-night-worker\
- Windows Claude 优化工作树：C:\Users\i95i\mcp-workspace\interior-claude-optimize\
- Mac 主仓库：/Users/wahaha/Documents/Me/Project/cursor/interior/
- Mac 夜间 Worker：/Users/wahaha/interior-night-worker/
- Windows 已批准资产库【stage 已实现，但库未必有资产】：C:\Users\i95i\mcp-workspace\interior-asset-library\
- Git 资产发布索引：assets/manifests/index.v1.json、assets/manifests/families/<family>.v1.json
- 线上目标：interior.world2.co；给 Agent 的正式业务以 MCP + get_scene 为终点，不添加公开 GLB export/download 工具。

## 1. 环节交接表（所有路径相对对应 Git 根目录，除明确给出的绝对路径）

| 环节 | 固定输入及读取位置 | 执行动作/负责人 | 固定输出及保存位置 | 谁读取输出/放行条件 | 当前 |
|---|---|---|---|---|---|
| S0 规划源校验 | catalog/home_object_inventory.v1.json、home_categories.v1.json、home_parameter_profiles.v1.json、home_parameter_ontology.v1.json、parametric_rules.v1.json、parametric_extensions.v1.json；docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md；schema/parametric_template.v1.json | 规划器校验版本、单位、类型、继承、可实现状态与来源 SHA；Mac/ChatGPT | 【新增】output/production/<batch_id>/00_s0_verified.json；仅引用 Git SHA，不复制源词典当另一权威 | S1；源文件或 Schema 不可解析则停在 source_invalid | 文件和验证工具现有；快照交接未实现 |
| S1 缺口与生产计划 | S0 快照；catalog/model_roadmap.v1.json、catalog/form_parameters_windows.v1.json、parametric_adapters.v1.json、home_family_coverage.v1.json；真实 Blender registry；assets/manifests/index.v1.json；控制账本 | 对比“词典计划/已实现/已验收/已发布”，过滤只是尺寸颜色变化、去重、优先级、依赖分析 | 【新增，Git 跟踪，经 PR】production/plans/<batch_id>/plan.v1.json；【新增，本机】output/production/<batch_id>/01_s1_runtime_gap.json | S2；每个 item 均有 family/form、kind、目标质量、来源 SHA 和发布目标 | 多份路线图已存在；统一缺口规划器未实现 |
| S2 拆单与领取 | 上述 plan.v1.json；Night Factory 的 tools/night_factory/jobs.v1.json；已知失败 QA 结构化报告 | 转换成统一生产任务、区分 new_form/parameter_variation/repair/rebuild、设置依赖/资源/分配/幂等键；控制器 | 【新增 Git 审核快照】production/plans/<batch_id>/tasks.v1.json；【新增中央控制账本】task/event/lease 记录；已有 Windows/Mac Worker SQLite 暂作执行缓存 | S3 或 S4；任务已验证、无重复且拿到 lease；按 source_sha 锁定 | 夜间变体分片/本地领取已有；新 Form 与修复队列未统一 |
| S3 新 Form 源码开发 | task(kind=new_form/repair)；schema/parametric_template.v1.json；S0 的参数/材质/几何规则；reference/benchmark/visual_standard.md；相关 QA issues | Claude/Codex/ChatGPT 在独立工作树编写/修复 family.py、Registry、材质/组件代码，跑静态 tests；创建 PR | Git 主题分支 commit + PR；【新增】output/production/<batch_id>/authoring/<task_id>.json（commit、变更路径、测试、问题） | S4；固定 source_commit，静态测试/合同通过；上线前 PR 合并到 main | 手动 Agent+PR 已有；自动领取/标准回执未实现 |
| S4 Blender 批量构建 | 已领取 task、family/form/params、source_commit、S3 源码（或 main 上已注册源码）、锁与资源；Windows Blender 5.2.3 | tools/component_factory/workflow.py build --run <run_id> --family <family> --form <form> --params <json>；后台 -b -t 1 | 【现有，本工作树本地】output/component_factory/runs/<run_id>/{request.json,build.json,build.log,inspection.json,import_check.json,items/<id>/{item.glb,item.json,preview.png}}；SHA256 | S5；build、import 均实际成功、GLB 原文件/哈希一致；失败留下完整日志 | 已有、正在使用；还需把回执送入统一状态账本 |
| S5 批量技术 QA | S4 的 run_dir + item.glb SHA + 源码/参数 Schema；tools/component_factory/param_sweep.py；tests/ | verify、Blender 再导入、顶点/拓扑/尺寸、法线、UV、PBR/baseColor/贴图解码、参数默认/边界/enum/非法输入、确定性、rights 元数据存在性 | 【现有】run_dir/inspection.json、import_check.json；qa-render 可输出 run_dir/qa/；【新增】run_dir/qa/technical.v1.json 与按 GLB SHA 的测试明细 | S6 或 S7；逐检查 gate PASS/FAIL，禁止把 GLB 可解析当材质正确 | 部分已有；今天 Codex 38 件独立 QA 是特别批次，尚未纳入固定批处理 |
| S6 视觉、实际 Browser QA | S5 PASS 的同一 SHA GLB、Cycles/预览/材质近景、reference/benchmark/visual_standard.md、场景约束 | 视觉 reviewer 对比例、接缝、悬空、织物/木纹、真实渲染打分；Mac 在独立 QA Viewer 真机加载并检查缩放、材质、内存、移动端。Mac 不可直接假设能访问 Windows 本地文件；需【新增】私有 QA 资产传输/验 SHA | 【新增】run_dir/qa/visual.v1.json、run_dir/qa/browser.v1.json、review_images/；浏览器截图和 URL 证据；失败 issue 列表 | S7 或 S8；质量至少 4/5、无 P0/P1、无未核实必要项，真实证据可回溯；不是“AI 自己说过”就算通过 | Blender QA 图有；统一独立视觉评审与私有跨机交接未打通 |
| S7 根因修复与再验证 | S5/S6 的结构化 issues、source_commit、GLB SHA、证据图、受影响任务反向索引 | 聚合共享根因（材质导出、Registry、Tube helper 等），Agent 修复源码，新增测试、commit、影响集重建；控制器限制重试/防循环 | 【新增】production/issues/<issue_id>.json（可 Git 跟踪需要审核的缺陷事实）；output/production/<batch_id>/repairs/<repair_id>.json；新的 source_commit/run_id、关联前版 | 返回 S3/S4/S5；必须重新验证**新** GLB SHA，旧版 QA 不可继承 | Claude task23 是实例；自动 QA→归因→修复→复验闭环未实现 |
| S8 审批与本地不可变入库 | 完整 S5/S6 PASS 证据，Reviewer 和权属检查，Git main 源码来源，GLB SHA；run_dir/review.json | reviewer 对同一 GLB SHA 签批准（geometry/dimensions/materials/visual/studio/rights），执行 workflow.py stage --run <run_id> --version <semver> --review <review.json> | 【现有】C:\Users\i95i\mcp-workspace\interior-asset-library\<family>\<id>\<version>\ 和 catalog.v1.json，状态 local_approved_not_cloud_published | S9；批准、证据文件、权属齐备，GLB SHA 与 review 相同且不能覆盖旧版本 | stage 机制已有；截至核查该本地库索引未建立 |
| S9 批量云端发布 | S8 已批准库及 catalog.v1.json、来源 SHA、QA、权属、版本；assets/manifests/ | 【新增 publisher】先上传私有暂存前缀 → 远端读取 SHA → Browser Preview 实测 → 生成 family shard 和 index SHA → PR CI 审批 → 灰度激活生产 Manifest → smoke/回滚 | 对象存储不可变 components/<family>/<asset_id>/<version>/<glb_sha>.glb；Git assets/manifests/families/<family>.v1.json、assets/manifests/index.v1.json；【新增】output/production/releases/<release_id>/release_receipt.json | S10/线上 Viewer；远端字节/Manifest hash/浏览器加载/发布回执全部 PASS 才标记 published | validate_manifest.py 已有；上传器/批量发布器未实现；目前索引为 bootstrap_no_published_assets |
| S10 运行监控与反馈 | 线上 Manifest release_id、Viewer/MCP telemetry、下载错误、加载时长、用户反馈、回滚日志 | 运行时监控；对坏模型/退化自动创建 issue；出现 P0 立即冻结该资产引用或回滚至已批准版本 | 【新增】output/production/monitoring/<date>.json、生产控制账本 incident/issue；下一批 S1 的输入 | S1/S2；可证据化问题闭环，不会重复生成相同 defect | 现有部分服务监控；未接通生产闭环 |

## 2. 任务类型：必须先分清“新模型”和“变体”

- new_form：新的 family/form 或真正改变支撑/拓扑的结构。需要 S3 Agent 编写/修改生成器、Schema、注册、测试；不得仅靠已有 Blender Worker 盲造。
- parameter_variation：已有 family/form 的尺寸、模块数、材质配置测试。直接 S4；只记配置，不计为新的独立形态。
- rebuild：同一 Form 因源码版本变化重新导出；任务引用此前的配置和旧 SHA，不能覆盖旧版本。
- repair：来自 S5/S6/S10 的错误，先归因后修改源，生产新版本；同一根因可覆盖 N 件候选。
- release_validation：S8 后的对象存储/Viewer 验证，不允许触发源几何修改。

现有三份输入要**去重归并**，不能简单相加：
- catalog/model_roadmap.v1.json：37 个新 Form 路线图工作项（规划，不代表已有源码）。
- catalog/night_sprint_20261112.v1.json：特定夜间冲刺清单（80 任务，需核对已执行和重复项）。
- tools/night_factory/jobs.v1.json：144 个现有注册 Form 的参数变体（Mac 73 / Windows 71）。它是旧源码快照的具体执行计划，不是 144 个新家具。
新增规划器将它们解析成统一任务后保留原始 origin ID，不再让各自的系统抢占主线定义权。

## 3. 唯一的机器可读交接协议【新增，尚不存在】

新增 Schema（将经独立 PR 实现）：
- production/schemas/plan.v1.schema.json
- production/schemas/task.v1.schema.json
- production/schemas/qa.v1.schema.json
- production/schemas/issue.v1.schema.json
- production/schemas/release.v1.schema.json
- production/schemas/event.v1.schema.json

标准 task.v1.json 示例（字段名为拟议合同，不冒充现有 worker 格式）：

    {
      "schema_version": 1,
      "task_id": "interior-20261112-new-ottoman-round-01",
      "batch_id": "20261112-catalog-a",
      "kind": "new_form",
      "origin": {"path": "catalog/model_roadmap.v1.json", "job_id": "example"},
      "family": "ottoman",
      "form": "round",
      "params": {},
      "priority": "P1",
      "base_commit": "<git_sha>",
      "contract_sha256": "<sha256>",
      "dependencies": [],
      "assignment": {"capability": "blender-windows", "owner": null},
      "acceptance": {"technical_gate": true, "visual_min_score": 4, "browser_gate": true},
      "state": "planned"
    }

真实 task_id 必须取实际 plan 项，示例不能直接入正式队列。每条 task 至少绑定 base_commit、contract_sha256、family/form/kind、唯一幂等 key。每次执行增加 attempt_id/run_id 和生成时实际 commit，变更源文件必开新版本，不重用旧 run ID。

标准阶段回执（planned → build 等全部相同外壳）：

    {
      "schema_version": 1,
      "batch_id": "<batch>",
      "task_id": "<task>",
      "stage": "build",
      "attempt_id": "<attempt>",
      "input": {"source_commit": "<sha>", "contract_sha256": "<sha>", "params_hash": "<sha>"},
      "output": {"run_id": "<run>", "host": "windows", "run_dir": "<absolute_local_path>", "glb_sha256": "<sha>"},
      "status": "passed",
      "evidence": ["<run_dir>/build.json", "<run_dir>/import_check.json"],
      "finished_at": "<RFC3339_timestamp>"
    }

要求：
1. 所有 stage 只能引用可读取的真实 evidence；路径在不同机器上必须标注 host，跨主机不能假设 Windows C: 路径在 Mac 可用。
2. 同一 stage 使用不可变 input_hash；重试新 attempt，不覆盖产物；同一 task 的完成回执幂等。
3. 完成事件不等于验收通过；stage、status、gate_result 分开。
4. 必须记录执行程序版本、执行主机、实际源 SHA、GLB SHA、时长、失败码、日志位置。
5. 输出一律 schema 校验后，控制器才可自动把任务交给下游。
6. 原始日志、GLB、渲染图留在 output/component_factory/runs；控制账本只存索引/摘要，不把大二进制放数据库。

## 4. 中央编排与双机执行的边界

**目标架构：一个控制平面，两个执行平面。** 不能长期保持 Windows SQLite、Mac SQLite、Claude 私人 jobs 文件、Codex QA progress.json 四份互不联通的权威任务状态。

- GitHub main：词典、合同、生成器源码、审核过的计划、正式资产 Manifest 的权威版本；只通过 PR 更新。
- 【新增】生产控制服务：单一 tasks/attempts/events/leases/asset_versions/issues/release_runs 账本。建议使用与产品用户草稿隔离的 Postgres schema/独立库；不要未经确认直接写现有正式 Neon 数据库。所有状态变更带幂等键、版本号、授权和租约过期恢复。
- Windows Worker：唯一 Blender 几何构建与本机生成/技术测试执行者。保持 Blender -b -t 1、进程资源门槛和文件锁；不允许一个任务长期占据前台。已有 Night Factory SQLite 在迁移期仅作本机执行恢复。
- Mac Worker：目录契约、Three.js/Browser QA、云端 Preview/集成。需要 GLB 时从安全的私有 QA 传输位置按 SHA 获取；不会从 Windows 磁盘路径直接读取。
- Agent（Claude/Codex/ChatGPT）：根据 task 类型和风险处理新增源码、缺陷归因、评审；**不**用持续对话 token 驱动每一件已有模板的生成。
- 【新增】私有 QA 中转存储：仅临时存候选及必要截图，带短期受控访问/TTL、SHA 校验；与正式 immutable CDN 资产分开，不能因为上传 QA 文件就自动发布。
- 发布器：只从 S8 已批准库拿资产，禁止从任意夜间 output、旧 task22 90 件或用户提供的本地路径直接上线。

迁移期允许现有 Windows/Mac Night Factory 继续独立运行，但 **不得宣称已实现中央队列**。先做单机统一回执和只读汇总，再迁移中央租约和跨主机回执；迁移期间旧队列不可重复接收相同 task_id。

## 5. 状态机、自动门禁与失败恢复

建议任务生命周期：
planned → ready → leased → authoring（仅新源码）→ build_running → candidate_verified → technical_qa → visual_qa → awaiting_approval → local_approved → publish_staging → published。

分支状态：
- blocked_dependency / blocked_resources / failed_build / failed_qa / needs_repair / repair_running / rejected / rolled_back / cancelled。
- 修复环使用 original_task_id、issue_id、new_source_sha、supersedes_asset_sha；永远生成新 attempt/run，旧版不变。
- 自动重试仅限瞬时错误（Blender 进程超时、临时 I/O 等），有次数上限和退避；源码/几何缺陷直接生成 repair 单，不盲重跑。
- Worker 崩溃：根据租约到期+本地真实工件/锁/进程判定恢复，不因一次 OWL/ChatGPT 连接超时就重复启动 Blender。
- 每个 QA 必须检查 GLB 与证据 hash 相符；几何、参数、材质、视觉、Browser 缺一项就不可写 review.approved。
- 对同一根因最多自动尝试固定轮次（建议 2 次），超过则 blocked_needs_human，不无限循环浪费 Blender/AI 额度。
- 使用明确人工审批：reviewer、rights、原 SHA、六项 QA 及真实证据；AI 可做审查建议，不能伪造 human: 审核身份。
- 不能自动合并未通过 PR，不能自动把候选写到正式 Manifest，也不能自动修改正式 DNS/Tunnel。
- 线上 roll back 使用**旧的已批准 release manifest 指针**；不破坏历史不可变 GLB。

## 6. 每批固定目录及“下一阶段到底去哪里读取”

Git 版本化（已有源 + 新交接合同）：

    catalog/*.v1.json                      规划事实与路线图【已有】
    schema/parametric_template.v1.json     新 Form 合同【已有】
    interior_engine/catalog/items/        实际 Form 源码【已有】
    interior_engine/materials/            PBR 生成器【已有】
    production/schemas/                   统一协议【新增】
    production/plans/<batch_id>/          plan.v1.json + tasks.v1.json【新增】
    production/issues/                    可审计的跨批次问题记录【新增】
    assets/manifests/                     正式发布元数据【已有空索引】

Windows 按单个 worker/worktree 真实路径输出（当前 build/qa 已实现的部分保持不变）：

    output/component_factory/runs/<run_id>/
      request.json                          【已有】
      build.json, build.log                  【已有】
      import_check.json, inspection.json    【已有】
      items/<item_id>/
        item.glb, item.json, preview.png     【已有】
      qa/                                    【部分已有】
        reimport_report.json
        reimport_cycles.png
        technical.v1.json                   【新增】
        visual.v1.json                      【新增】
        browser.v1.json                     【新增】
        review_images/                      【新增】
      review.json                            【stage 已支持，必须真实填写】

统一批次报告（【新增】路径和工具）：

    output/production/<batch_id>/
      00_s0_verified.json
      01_s1_runtime_gap.json
      02_s2_task_plan.json
      batch_status.json
      batch_report.md
      repairs/<repair_id>.json

stage 成功后，**不是**复制回 Git，也不是直接发布。它复制到 Windows 工作树外的不可变共享资产库，引用 catalog.v1.json。下一环节 publisher 按 id/version/sha 读取该库，上传远端，校验 SHA 后才生成 Git 家族清单。正式 MCP/Viewer 按 release manifest 读取已发布资产，不读取本机 output。

## 7. 分批发布和版本治理

一个 batch 可以包含 1~N 个 task，但批次通过不代表全部 task 都必须放行：逐模型 gate，失败隔离、通过项可进入独立审批。上线以 release_id 和精确 asset_id/version/sha 为单位，允许先小批灰度。

发布前必须通过：
1. 来源 Git main SHA 与发布源码可追溯；Schema/注册器合同一致。
2. 实际 GLB/材质/尺寸/参数/视觉/Browser 复验，Reviewer 对精确 SHA 签名。
3. 版权/素材来源和授权记录具备；涉及真实工程安全的部分不得把软件 QA 冒充物理合规。
4. publisher 上传后读取远端字节，比对 SHA；检查 HTTP、CORS、缓存、GLB Three.js 加载和移动端。
5. Git Manifest 家族分片与 index SHA 校验、PR CI/审批通过。
6. 在独立 Preview 验证后灰度激活，保留旧 release 指针和回滚证明。
7. 最终 MCP get_scene 引用的是已发布可加载的 asset_ref，不依赖 Windows Blender 在线。

现有 assets/manifests/index.v1.json = bootstrap_no_published_assets、families=[]；这表示新批准资产索引尚无正式发布记录，不能拿 cloud/manifest.json 的旧 90 件候选直接填充。

## 8. 实施顺序（只做一个平台，不引入第二套 Factory）

Phase A｜统一报告与契约（最先）：确定 task/attempt/qa/issue/release schema、batch_id、run_id、状态转换和目录；给现有 workflow.py / night_factory/worker.py / catalog_roadmap.py 增加统一回执适配器；只读接入目前活跃任务，不停机、不重跑；完成一次真实 Windows 批次报告。

Phase B｜QA→修复循环：把单次 Codex QA 方法和 Claude task23 重建整理为稳定 QA runner 与缺陷队列；按 GLB SHA 关联、聚类根因、由 Agent 接单、PR、重建、复验；Mac Browser QA 单独门禁。避免将 38 件独立 QA 或 37 件脚本写成特例固定在生产系统中。

Phase C｜审核资产库与发布：使用已有 stage；完成安全的批准证据录入、对象上传器、远端 SHA 复验、正式 Manifest PR、Preview Browser QA、灰度发布/回滚。先验证 3~5 个高质量代表性模型，再扩充到一房间的完整资产集合。不得以既有 90 件候选数作为发布目标。

Phase D｜中央控制和两机领取：在 A/B/C 状态合同稳定后迁移唯一中央任务账本、lease/idempotency、跨机事件、私有 QA 资产中转；旧本地 SQLite 降级为执行缓存，不再作为跨机共享真相。

Phase E｜完整规划扩展：将 24 类/44 组、500 family/1206 计划 form 的覆盖差距及实际 Registry/QA/发布状态自动对比，生成新 Form 设计任务。新 Form 仍需要 Agent 设计规则和代码，不得将参数变体冒充新设计。

每期交付门禁：
- A：拿一件真实资产，能从源规划追踪 task→run→证据→最终状态（不靠聊天）。
- B：已知材质/几何 P1 缺陷能自动触发 issue→修复 run→QA 回归；旧 SHA 不被覆盖。
- C：一件批准资产能在 Viewer 真实读取远端 GLB，Manifest 和存储 SHA 一致；失败可回滚。
- D：Mac/Windows 同一 task 永远只领取一次，同一 Blender 锁不会并发；任务断线可恢复。
- E：缺少真实实现的 Form 被正确标记为新开发而不是自动生产成功。

## 9. 统一日报/看板必须提供的查询

任何时刻应能一次回答：
- 规划覆盖：总 family/form、已建源码、可运行、已 QA、已批准、已发布、受阻。
- 任务：batch/task/kind/priority/owner/host/lease/当前 stage、最后更新时间。
- 产量：新增**独立结构**数 vs 参数变体数；不能把 37 次构建说成 37 个新家具。
- 质量：technical pass、visual pass、browser pass、rejected、needs_repair，以及主要共性根因。
- 证据：source_commit、contract_sha、run_id、GLB SHA、QA 图、日志、reviewer、发布 release_id。
- 资源：Windows/Mac Blender 是否忙、锁占用、RAM/磁盘、平均单件耗时、失败和重试成本。
- 上线：版本库已批准数、对象存储已核验数、Manifest 已合并数、Viewer 可加载数。
- 异常：死锁、lease 过期、重复任务、漂移的注册器、失效链接、SHA 不匹配。

汇总是**读真实账本和工件的派生视图**；不靠 Agent 口头宣布 done，不能将候选验证数等同上线数。

## 10. 不可破坏的现有工作

1. 不停止正在运行的 Claude task23 重建、已有 QA、Windows/Mac 夜间 Worker；首次上线新控制系统只读采集它们的数据。
2. 不直接编辑 Night Factory Worker 所在的正在运行版本，也不修改在制 task22/cloud、Bloomroom、World2 其他服务或 Cloudflare DNS。
3. 不因归并目录而覆盖任何 .glb、preview、报告、QA evidence；新作业必须新 run ID。
4. 不强推、不 reset/clean 他人的工作树，不直接向 main 推送；新管线功能走独立 PR，合并后才成为权威。
5. 不做旧版 MCP/资产 ABI 的无需求兼容，不新增面向用户的 GLB export 工具；下游以 get_scene 与内部资产引用为准。
6. 在阶段尚未实现时必须标记 PLANNED，而非用一条文档假装自动化已上线。

## 11. 第一份实施任务应如何发给开发 Agent

目标：仅实施 Phase A，不进入 B~E。
- 首先读取 AGENTS.md、本文件、docs/{COMPONENT_FACTORY,NIGHT_FACTORY,SYNC_POLICY,WHOLE_HOME_PARAMETER_CONTRACT_V1}.md。
- 只读盘点现有 catalog 规划和 tools/catalog_roadmap.py、tools/night_factory/worker.py、tools/component_factory/workflow.py 及当前活跃工作树。
- 在**新独立工作树**建立统一 Schema、转换/校验器、只读状态聚合和批次报告；不在当前 main 或正在运行 Worker 直接改代码。
- 用真实现有候选记录展示“从规划到 S4/S5 的可追溯链”；没有 reviewer/remote object 的不得伪造 S8/S9。
- 给出新旧字段映射、幂等/崩溃恢复测试、输出目录、验收结果以及后续 Phase B/C/D 依赖。
- 通过测试后交 PR；不自动合并、不修改生产资产、不部署。
