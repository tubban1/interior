# Interior 0–4 五阶段生产与发布手册（2026-11-13）

## 唯一事实源

Family 是家具类别，Form 是独立几何生成器，Parameters 是同一 Form 的配置实例。2973 Family 属于分类全集；先前选出的 500 Family 属于计划目标，而不是已经制作或发布的资产数量。旧的 1208 条 taxonomy 不是执行队列，不做旧 S2 兼容恢复。

| 阶段 | 输入 | 内部执行 | 可核查输出 |
| --- | --- | --- | --- |
| 0 合同 | catalog/home_inventory_open_world.v4.json、schema/item.v1.json、home_parameter_domains_open_world.v4.json、源码 | 确定 Family 和所有优先 Form、参数约束、材质、布局和版权要求 | Family/Form 合同、版本 SHA、源码声明与缺口 |
| 1 任务 | 0 的版本合同、catalog/model_500_priority_plan.v1.json、源码注册声明 | 识别所有重点 Family 的 Form，以及 500 Family 计划；依赖、排期、去重、缺失分类与优先级；不把静态声明写成已生产 | live_worklist.py 输出每一个 Family/Form 的固定任务 ID、源码、GLB、视觉和发布独立状态 |
| 2 生产 | 1 的 Form 任务、Mac/Windows 实时资源 probe、授权 Agent | 根据 RAM、Blender 是否忙碌及实际设备能力路由 ChatGPT、Claude、Codex；每个设备一个 Blender 锁，执行 build、reimport、Cycles QA | output/component_factory/runs/<run>/ 的 GLB、build.json、import_check.json、qa/ 及 hash |
| 3 复审 | 阶段 2 的完整 GLB、SHA、实际多视角 PNG、机器 QA | 与生产者不同的视觉模型独立评分；提交优化缺陷，下一次修复必须重新构建不同 SHA；两轮修复仍不合格则 blocked | visual_review.json / optimizer_handoff.json；符合五阶段 packet 验证的 Ready 交接包 |
| 4 发布 | Stage-3 Ready、真实版权证据、正式七门禁、暂存 GLB | 以 SHA256 不可变路径上传 Vercel Blob，GET 校验；线上 Studio、桌面/手机及回滚实测；七项收据；manifest PR、CI、Vercel 生产部署、MCP smoke | 正式远程 URL、GLB SHA、准入收据、Git merge、线上发布回执 |

全部报表遵守：没有事实就写 unknown / null，不能用零或 successful 代替未知。

## Stage 0/1：Form 工作清单

python tools/production/live_worklist.py --out output/production/live_form_worklist.json

python tools/production/five_stage_dashboard.py --out output/production/five_stage.json --html output/production/five_stage.html

当前采集范围既包括前 500 Family 的计划，也包括 15 个常见既有 Family 的全部候选 Form。只计实际来源（静态注册声明）的 Form 源码，不因有 thumbnail 或示意图便说 GLB 已完成。此工具不导入 bpy，Mac 和 Windows 都能跑；Blender 注册和真实构建才算运行时验证。

## Stage 2：Mac / Windows 动态主机选择

在每台允许执行的主机调用：
python tools/production/host_probe.py --out host.json

合并主机 JSON 数组后，按 2.5 GiB 剩余内存下限调度：
python tools/production/dispatch_plan.py --hosts hosts.json --min-ram-gib 2.5 --limit 15

默认只规划，不启动任务。正在运行 Blender、未知占用、内存不足及无源码的 Form 不得派发。Mac 与 Windows 可以各处理不同 Form；每台主机内部遵守既有互斥锁及 -b -t 1。确认目标主机与工作树授权后，可在其本机执行：

python tools/production/dispatch_plan.py --hosts hosts.json --execute-local --task-id family:table/form:square

不能伪称 ChatGPT 能直接派发并调用未连接的远程 Agent；另一台设备须在 OWL/其 Agent 会话真正接收对应工作包后才算已开始。

## Stage 3：独立视觉模型 + 正式 Ready

先用 tools/component_factory/workflow.py 的 build / verify / qa-render 得到 GLB hash、reimport_cycles.png 与 reimport_closeup.png。然后调用：

python tools/production/vision_review.py --glb-sha <64位GLB_SHA> --producer anthropic/claude --image <Cycles图片> --image <近景图片> --out <新的审核目录> --attempt-id <唯一ID> --previous-repairs 0

Codex CLI 用真实 PNG、多维评分与置信度返回 JSON。输出只能是 visual_approved_pending_other_gates / needs_optimization / blocked，绝不能直接把图片审核当版权或正式发布。模型失败会得到可执行 optimizer_handoff.json：交给另一个 Agent 修改材质或几何、生成新的 GLB 再审核。单纯对同一 GLB 重复渲染不算优化。最多两轮修复后若仍有缺陷，必须终止并标记 blocked。正式 Stage-3 Ready 还需要 machine_qa、candidate_glb、visual_review、viewer_capture 同版本的可校验五阶段 packet。

## Stage 4：暂存 → 实测 → 正式提案 → PR 与线上验收

第一段：在 tools/production/blob-upload 下运行 npm ci --ignore-scripts，安装锁定的官方 @vercel/blob SDK。授权主机只通过安全环境变量读取 BLOB_READ_WRITE_TOKEN，不能拷入仓库或日志。实际 Stage-3 Ready 以及与该来源提交和 GLB SHA 一致的真实版权凭据存在后：

python tools/production/stage_blob.py --packet <Ready包> --glb <item.glb> --family <Family> --form <Form> --version 1.0.0 --rights <版权文件> --out <唯一暂存收据路径> --upload

此命令只写 Vercel Blob 暂存：固定 Interior Blob 域、SHA256 对象名、关闭 overwrite 和随机后缀、回读整文件 hash。暂存对象不是正式公开目录中的可选资产。

第二段：在实际 Studio Viewer 检查 GLB，使用 tools/production/s6_browser_qa.cjs、电脑和手机视口与必要的回滚演练生成真实证据。七项门禁（geometry / visual / rights / studio / devices / staging / rollback）均需各自的来源、审核者与 SHA 证明。视觉 Agent 不能给其他环节签字。

第三段：门禁全部通过后，运行：

python tools/production/publish_ready.py --packet <Ready包> --glb <GLB> --admission <七项准入收据> --staged-receipt <远程暂存回执> --out <唯一提案目录> --publish

该程序重读 HTTPS GLB 的 SHA，执行独立生产 release guard，并生成包含全部原有未发布资产的 proposed_cloud_manifest.json 和证明文件。再以独立 Git PR 合入 cloud/manifest.json、docs/asset-admissions；CI 成功、Vercel 正式部署、真实 Viewer/MCP smoke 才产生 Stage-4 published 回执。不允许把本地 mock、Git commit、暂存文件或仅有 HTTP 200 说成线上发布成功。

## 设备故障与并发约束

每个构建有唯一 attempt_id / 参数 / source_commit / GLB SHA / image SHA。OWL 超时先查磁盘日志，别重复启动已完成的 Blender。不要抢别的会话的锁、清理他人的工作树、重启 OWL Runtime 或绕过远端安全授权。上传对象不可变，二进制不进入 Git。用户不必逐个肉眼审核：可由独立视觉 Agent 审核，但不通过必须保留客观阻塞。

## 2026-11-13 接口收尾与真实五阶段数据

- 当前正式调度输入为 interior.live_form_worklist.v2。旧版 v1 的 form_registered 等字段不再使用。dispatch_plan.py 会消费 source_declared、build_status 和 published，并跳过已经技术验收或正式发布的 Form。
- Mac/Windows 分别运行 host_probe.py --out host.json，读取当前 RAM、CPU 负载、Blender 占用与可选 GPU。可将多个快照合并到 JSON 数组，通过 dispatch_plan.py --hosts hosts.json --limit 10 排期。两台机器可处理不同任务；每台 Blender 保持独立互斥锁。--execute-local 执行前重新探测本机资源，失效的旧快照不能启动构建。默认只规划，不隐式调用远程 Agent。
- 外部工作树的真实构建证据可通过 live_worklist.py --runs MOUNTED_RUNS_DIR 导入，也可按完整 SHA 核验后复制到主项目 output/component_factory/runs。必须校验真实 GLB 2.0 / PBR / SHA、build.json、import_check.json、源码 commit；只有 Python 文件声明或预览图片不能算已构建。
- 阶段 3 的否决保留原始视觉模型 JSON、多视角 PNG、GLB SHA 与优化问题。通过 five_stage_dashboard.py --review-ledger REVIEW_LEDGER 重新核对原始 JSON、GLB、图片哈希后计入看板。未知数据不能当作零或通过。

Windows 主项目已归档 2026-11-13 第三轮技术及视觉证据：
output/component_factory/runs/stage02-table-square-r3-20261113、
stage02-table-oval-r3-20261113、stage02-table-extendable-r3-20261113、
stage02-chair-folding-r3-20261113、stage02-chair-rocking-r3-20261113。
视觉账本路径：output/production/vision_reports/stage3_r3_review_ledger_20261113.json。
对应 raw 目录存储五份实际 Codex 模型响应。此次五个新 Form 的 Blender
构建及重新导入全部技术通过，五件均未通过独立视觉审核，全部不得进入 Ready 或 Published。

Windows 可生成实际进度报表：

    python tools/production/five_stage_dashboard.py --root . --review-ledger output/production/vision_reports/stage3_r3_review_ledger_20261113.json --out output/production/five_stage_real.json --html output/production/five_stage_real.html

Stage 4 仍保持严格门禁：只有真实的 Stage-3 Ready、版权来源、
不可变 Blob 远端 SHA、Viewer desktop/mobile、实际回滚和七项审核证据
齐全，stage_blob.py --upload 暂存后再调用 publish_ready.py --publish
生成 Git PR 提案；生产合并、线上真实 Viewer 和 MCP smoke 验证后才能
产生正式 Published 回执。离线 mock、源码合并和 Blob 暂存都不是发布。
