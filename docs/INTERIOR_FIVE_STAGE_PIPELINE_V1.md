# Interior | Canonical Five-Stage Production Contract v2
Date: 2026-11-14. Old S0-S10 steps are internal implementation history, not the active production queue.

**唯一对外阶段编号：1–5。第四阶段 = 独立审核 → 优化 → 再审核 → Ready；第五阶段 = 上传 → 远端验证 → 生产目录/ChatGPT/Viewer 测试 → Published。** 曾用的内部 0–4 编号、`stage3.packet.json` 和 `Stage-3 Ready` 表示同一套步骤的零起始内部历史编号；其中旧 Stage 3 对应用户阶段四，旧 Stage 4 对应用户阶段五。不得再向用户把审核称为第三阶段；已签 SHA 的旧回执不重写。


## Source of truth

1. **Universe and parameter contract / 需求与优先级：** catalog/home_inventory_open_world.v4.json has 2,973 currently named Family entries in 30 categories, with source provenance and parameter-semantic links. It is extensible. The complete number of independent Form models is still unknown. Retain useful old Form geometry parameters as source facts only.
2. **Execution worklist / Form 与参数定义：** catalog/execution_worklist.v1.json generated deterministically by tools/production/build_execution_worklist.py from the current 2,973-Family inventory and catalog/model_500_priority_plan.v1.json. Contains exactly 500 unique first-form targets with stable task_id (family:<family_id>), optional real first-Form proposal, rank, blocker, planned batch and pinned source hash. No old 1,208 Form planner or IR-xxx queue is an active input.
3. **Execution / Blender 生产：** ChatGPT/Claude/Codex on Mac/Windows can author code, call host-local Blender under its single-process lock, re-import GLB, check materials and geometry and record source commit, attempt ID and SHA of each candidate.
4. **QA / optimization / QA / Ready（审核 → 优化 → 再审核）：** deterministic geometry/material checks plus an independent vision-capable Agent reviewing real multiple-angle images tied to the exact GLB SHA. If defective, create a new repair attempt; two retries by default, then another reviewer or exceptional human escalation. Vision approval requires all four scores >=4/5, confidence >=0.85, image proof SHA and no unresolved issues. Rights and remote hashes are NOT verifiable from an image.
5. **Publish / 正式上线：** SHA-addressed immutable GLB URL, pinned approval receipt, real remote GET hash, browser/mobile Viewer smoke, MCP check and rollback evidence. Git merge is not publication proof.

## Numbers with distinct meanings

| Object | Count | Interpretation |
| --- | ---: | --- |
| Family names | 2,973 | Open-world named coverage, not 3D assets |
| First-500 selection | 500 | Planned first-form targets, not completed jobs |
| Authoring candidates | 209 | Still require explicit Form and parameter preflight |
| Blocked on Form definition | 170 | No invented Form topology |
| Blocked on geometry foundation | 121 | Engine dependencies before building |
| Target rate | 50/night | Capacity plan, not guaranteed QA Ready |
| Planned nights | 10 | Schedule targets, not execution results |
| Published assets | **105** | 2026-11-14 signed seven-gate release: initial headboard/freestanding + bar_table/rect, plus 103 independent Claude Stage-3 Ready GLBs, all 103 tested in actual desktop/mobile Chrome and GET/SHA verified on Vercel Blob |

The historical 1,208 original Form enumerations and 37 old IR tasks are no longer the Stage-1 backlog. Original geometry/ontology data may still inform a Form definition, but cannot be used as dispatch authority. Deleted old queue/planner modules must not be reintroduced for compatibility.

## Input/output evidence

The stages may initially be connected manually by a user or authorized Agent. Internal procedures may be flexible and parallel across Mac, Windows, ChatGPT, Claude, Codex, Blender, but results must be verifiable. Future automation should move the same receipts rather than creating another queue.

Each stage carries task_id, attempt_id, stage result, executor.agent, executor.host, contract_sha256, source_commit, previous_packet_sha256, evidence paths, evidence SHA256 and time. **Signed review decisions and published hashes are immutable; pre-Ready working GLBs are mutable and replaced in a single slot.**

- Stage-1 generator: tools/production/build_execution_worklist.py.
- Mac/Windows portable receipt: tools/production/five_stage_packet.py make and verify.
- Real progress report: tools/production/five_stage_dashboard.py reads the Family universe, active 500 worklist, optional verified current handoff packets and cloud manifest ONLY.
- Vision default reviewer contract: tools/component_factory/visual_review_contract.py.
- Publication proof: tools/component_factory/production_release_guard.py.
- Structured visual-review instructions: prompts/VISION_MODEL_REVIEW_V1.md.

Unknown attempts, real model calls, Ready and live proof are null/unmeasured unless exact evidence exists. A source commit, local Blender build or image-only guess must not be counted as a published or QA-ready GLB.

## Stage-2 asset corpus consolidation and release inventory (2026-11-13)

All discovered historical GLB file versions must be indexed by actual bytes before
cleanup. The deduplicated index is assets/manifests/source_corpus.v1.json,
produced and verified by tools/production/asset_corpus.py from host-local SHA
receipts. Its initial audit had 752 unique SHA versions (1,735 historical file copies).
After deleting 976 verified redundant/reproducible outputs, it tracked 643
unique SHA versions / 759 local copies. A validated Mac-to-Windows handoff
transferred all 36 Mac-only versions; a subsequent 103-model independent
Stage-3 release batch expanded the verified source snapshot. The **latest**
release index is **1,001 host-local file copies / 715 unique SHA versions**
(Windows 824 copies; Mac 177; zero Mac-only), of which **105 exact versions**
are truly Published and seven-gate signed. Unapproved historical SHA variants
remain migration-only, never exposed as runtime model variants.
These are NOT counts of successful or approved Forms.
The Stage-2 dashboard reports these numbers separately from technical
candidates, Stage-3 independent Ready and Stage-4 Published.

Parameter source files remain canonical in Git main, not duplicate Neon rows.
The source corpus is a **one-time historical migration/cleanup ledger**;
it must NOT register every temporary working GLB iteration. The live Stage-2
work slot inspection records the current GLB SHA; only a signed Ready SHA and
then a verified Published Manifest become durable production assets. Reconcile
the historical corpus only when cleaning legacy binaries, then retire that
migration ledger once every surviving Form has a final disposition. No new job queue.
An index is not a cloud backup. The cleanup guard may immediately delete
verified SHA-identical copies and reproducible test binaries, but it protects
Ready/Manifest bytes and blocks removal of the last non-reproducible candidate
before its Form QA disposition. A terminally rejected binary may be deleted
once the generator source/parameters and rejection receipt are preserved.
Only a signed Ready candidate may be staged for publication; public rollout
requires real remote SHA GET plus the full seven-gate evidence and rollback.
See docs/ASSET_CORPUS_CLOSEOUT_20261113.md for verified counts and remaining
backups/connector/domain blockers.

## 单工作模型：每轮生产必须执行的清理闭环

**不按尝试次数保存 GLB。** 每个 `Family + Form + 显式命名的产品档位` 使用确定性
`work-<hash>` 运行槽；Mac/Windows 使用相同的槽位算法。一个槽位只有当前
`items/<item_id>/item.glb` 和当前 `qa/` 渲染文件。

| 时点 | 必须执行的行为 |
| --- | --- |
| Stage 0/1 | Git `main` 是唯一可编辑参数与 Blender 源码；派工只按 Family/Form/参数档位定位现有工作槽，绝不使用时间戳或 `-aN` 创建新 GLB |
| Stage 2 建模 | 先在 `incoming` 临时目录构建与 Blender 重导入，校验失败立即删除临时目录，保留原工作 GLB 与小型失败记录 |
| Stage 2 替换 | 新 GLB 机器验证通过才原子切换工作槽；旧工作目录、GLB、预览、临时结果立即清除，出错从暂时的 `previous` 恢复；不把每次尝试写进永久 GLB 版本库 |
| Stage 3 审核 | 同一工作槽只保留一组最新 `qa/` 图，失败的渲染不破坏当前图片；视觉不通过就修改参数/源码，在同一个槽再次生产 |
| Stage 3 Ready | 审核证据按 **GLB SHA** 签署；锁定该模型，不允许随后修改或覆盖已审查的 GLB。需要升级时开下一版本工作槽，不能伪改旧的 Ready |
| Stage 4 上线 | 只把 Ready 版本上传对象存储，通过远端 GET SHA、Viewer、MCP 与回滚验证才 Published；成功后删除所有额外本地工作产物，仅保留不可变已发布资产及少量签名审核记录 |
| 终止/拒绝 | 记录轻量的失败原因和原始参数/代码 Git 版本；可重建的失败 GLB 与测试图清除，不进入正式模型库 |

**默认命令**：`python tools/component_factory/workflow.py build --run work-<固定Form档位ID> --family table --form round --params '{}'`；
重复执行自动覆盖当前槽。仅严格隔离的临时回归测试可显式传 `--one-shot`。
`tools/night_factory/worker.py` 与 `tools/production/dispatch_plan.py` 已改为
相同的固定槽位标识且重试不留下新 GLB。

**重要边界**：GLB 是交付文件，不是适合持续编辑的参数化源码。优化应修改
`interior_engine/catalog/items/` 的生成器、参数及材质，然后重新导出同一
工作槽。只有 READY/Published 的 **SHA 地址**必须不可变，不能为“节省副本”
破坏已审核或正在为用户服务的模型。

**Production MCP connector compatibility:** The *installed* ChatGPT Interior app still
registers `https://interior.world2.co/anonymous/mcp`. The official reviewer package
uses `/mcp`; BOTH Streamable HTTP paths must stay served by the same nine-tool
no-auth server until the user actually updates the installed plugin registration
and a native ChatGPT call confirms the migration. Do not remove the legacy alias
merely because a package file shows `/mcp`. CI must exercise both paths, identical
auth rejection, request size and rate-limit guards.

## Resource and collaboration rules

Different Agents and physical hosts can execute stages 2 or 3. The Agent that built the model must NOT sign its own visual approval. A vision model cannot sign legal rights, GLB parsing, network byte identity or rollback. The host-local Blender lock is never bypassed.

The current 500 jobs remain planned_not_dispatched; this change does not trigger any automatic Blender or external Agent jobs. The previous local SQLite may be archived as historical evidence but must never be read as the active queue. All implementation changes merge by GitHub PR into the single main branch.
