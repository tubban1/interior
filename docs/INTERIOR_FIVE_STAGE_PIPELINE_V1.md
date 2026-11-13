# Interior 五阶段生产体系 v1
2026-11-13。状态：目标生产协议，主线现存的旧队列/工厂尚未全量迁移，不能当作已经自动完成。

## 唯一主流程

0. **完整模型全集与参数合同**：维护 Family/Form/Parameters/Geometry 规范、合法范围和所有数量口径。产物：版本化 Contract SHA。
1. **提取执行列表**：真实差距识别、去重、优先级、依赖、每天/设备容量排期，确定任务类型（新增源码、旧源码复验、重新构建、缺陷修复）。产物：有唯一 Task ID 的可执行任务列表。
2. **灵活执行**：ChatGPT / Claude / Codex + Mac/Windows Blender 按需写代码、构建、重新导入与基础检查，跨设备/Agent 都允许。产物：Attempt ID、source SHA、GLB SHA、build.json、reimport.json、渲染图和日志。
3. **QA → 优化 → QA → Ready List**：机器确定性 QA + 独立视觉模型审核；失败归因，返回 2 重新生成新 Attempt，复验通过才 Ready。默认不要求用户逐件审核。
4. **发布**：接收 Ready，上传不可变 GLB，远端 GET 验 SHA，真实 Browser/Viewer/MCP 烟测与回滚。发布事实以线上验证为准。

**五个阶段是生命周期，不是五段固定脚本。阶段之间初期可人工交接；阶段内部应完整、灵活。未来自动化只换运输和调度器，不改变数据合同。**

## 阶段数据定义

| 阶段 | 输入 | 完整输出 | 看板指标 |
|---|---|---|---|
| 0 | 本体、参数、Family/Form、源码 Registry | pinned contract SHA | Family/Form 规划总数、已登记、参数覆盖、合同变更/冲突 |
| 1 | S0 SHA、已有源码与真实 QA 状态 | worklist/task_id、优先级、依赖、执行方式 | 总需求、ready/blocked/planned/复验、每天容量、任务类型 |
| 2 | Task、参数与合同 SHA，授权 Agent/机器 | immutable attempt + GLB + 源码 SHA、构建/重导入日志 | 主机、Agent、时长、尝试次数、成功/失败和失败原因 |
| 3 | 候选 GLB SHA + 机器 QA + 单件多视角 Viewer/Blender 图片 | 独立视觉审核证明、优化问题清单或 Ready 收据 | 机器通过率、视觉四维评分、修复次数、Ready/blocked |
| 4 | Ready 收据 + GLB SHA | remote URL/GET SHA + Browser/MCP 实测 + rollback 回执 | Ready 待发布、发布成功/失败、回滚、线上可用数 |

每个事实都有 task_id、attempt_id、stage、result、executor.agent、executor.host、source_commit、contract_sha256、previous_packet_sha256、evidence SHA 和 timestamp。一次模型重做生成**新 attempt 和新哈希**，不覆盖旧文件。

看板必须标注来源与时间：模型规划数量、构建批次数、已审核 GLB 数与已发布数分别统计。缺失数据显示 null / 未测量，绝不能用 0 或“通过”填补。

## 人工交接、灵活内部执行

- 初期执行者由用户或授权 Agent 选择阶段、机器和 Agent：Windows ChatGPT/Blender、Mac Claude/Blender、Mac Codex、Windows Claude 等均合法；技术能力和资源锁由宿主独立确认。
- Windows 当前 S2 SQLite 是旧任务的唯一持久任务账本，**Mac 不再单独写第二份同集合 SQLite**。跨主机用可携带的 SHA 回执手工交接，而不是同时写两个未协调的 DB。
- tools/production/five_stage_packet.py make 创建包含阶段、责任 Agent、host、来源 SHA、产物 SHA 的回执；verify 由接受方校验全部本地证据后再执行下一阶段。
- 五阶段执行者只消费自己授权的任务；Blender 每个物理主机统一共享单进程锁，遇锁忙应排队/换空闲主机，不绕过锁。
- 失败时记录问题代码与证据；建议默认最多 2 次自动修复，超过后让第二个视觉模型复核；仍无法判断或有权属风险才升级用户。

## 视觉审核默认 AI，不是用户逐个审批

- 由与生产者不同的视觉模型审核同一 GLB SHA 的真实渲染图。示例：Claude 生成 → ChatGPT 视觉审核；ChatGPT/Codex 生成 → Claude 视觉审核。
- 审核 JSON 包含 reviewer=vision:provider/model、producer_agent、GLB SHA、原始图片 SHA、模型身份、四项评分、confidence、issues、decision。
- 四项评分：proportions、material_fidelity、style_fit、visible_geometry。v1 内部默认每项至少 4/5，confidence 至少 0.85，issues 为空才批准；**此阈值是我们的策略，不是 OpenAI 的审核规定。**
- 视觉模型不能通过观察图片证明版权、权属、UV/法线、完整重导入、远端 SHA、移动端运行或回滚。geometry/rights/staging/rollback 等门禁由程序与可验证证据完成。
- 独立视觉模型批准需要真实模型调用结果与实际图片 SHA；不能手工写假高分或复用旧候选的审核收据。production_release_guard.py 允许独立 vision: 模型签视觉门禁，但不会允许它代签 rights 或 staging。
- 出现材料瑕疵、比例争议、低置信、缺证据时回到 2 修复，新 GLB 必须重新审核。human: 审核仍作为异常升级通道，不再作为每件模型必须签署的条件。
- Prompt 规范：prompts/VISION_MODEL_REVIEW_V1.md；结构化验证：tools/component_factory/visual_review_contract.py。

## 当前真实指标

S0 合同规划 1208 个 Form、已有源码形态 88；S1 已排优先级 P0=88/P1=112/P2=221/P3=312/P4=475。旧 S2 队列 37 条（未迁移、已领取次数 0），本次基线+工厂审核 115 次候选（机器通过 3，失败 112），正式视觉批准数 0，云端 Manifest 90 条但正式发布 0 条。

使用 tools/production/five_stage_dashboard.py 从各源只读生成 JSON 与 HTML；报告不改数据库、不启动 Blender、不自动声称发布成功。当前交接 Packet 和视觉 QA 门禁是已写好的基本组件，真实视觉 Agent 的持续调用与自动任务迁移仍是下一阶段工程任务，不应伪称已完成。



## ???????????

?? 50 ??????????? QA Ready ?????????? 2 ???????????????????????? task_id?attempt_id?GLB SHA ??????

?? 3 ??????????????? 8?12 ???????????????????????GLB SHA??????????????????????????????????????????????????

???????????
- ? Form?ChatGPT/Codex ?????Blender ???Claude ? ChatGPT Vision ?????
- ?? Form ??????? Blender + ??? QA + ?????
- ??????? PBR ?????????????????????????? 50 ??????
- ??????????????? Attempt????????????

?????????????????/Agent ????????????????????????????????
