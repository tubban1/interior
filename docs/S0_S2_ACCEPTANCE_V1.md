# Interior S0–S2 正式验收与任务交接 v1

**S1 ????????** [S1_PRIORITY_ROADMAP_V1.md](S1_PRIORITY_ROADMAP_V1.md)?? S0 1,208 Form ???? 88 ???? QA + 1,120 ??????????? 37 ? IR ????????????? S2 SQLite ???????????????????????


**S0 ???????** [S0_FINAL_ACCEPTANCE_V3.md](S0_FINAL_ACCEPTANCE_V3.md)???????? **500 Family / 1,208 Form**????? 1,206 Form ??????????????S0 ????????????? Form ?????????????????S3 ???????? S1/S2 ?????????? S0 ??????????????????????


**S0 ??????????? 44 ??? Group ???????????** [S0_CANONICAL_PARAMETER_SYSTEM_V2.md](S0_CANONICAL_PARAMETER_SYSTEM_V2.md)?????? Category ? [?? Subcategory] ? Family ? Form ? Parameter?**24 ? Category?20 ??????? Subcategory**?????? 44 ? Cluster ?????????S0 ????????? 1,206 Form ?????????????????


**权威代码**：GitHub `main`，Windows `C:\Users\i95i\mcp-workspace\interior\`；Mac `/Users/wahaha/Documents/Me/Project/cursor/interior/`。所有验收 JSON 存放在执行主机的 `output/production/s0s2-acceptance/`；**输出文件不入 Git**，代码和规范通过 PR 进入唯一 main。

**完整品类表及案例**：[S0_CATEGORY_HIERARCHY.md](S0_CATEGORY_HIERARCHY.md)。

| 步骤 | 输入及输入位置 | 执行者 / 实际动作 | 输出精确文件 | 接收者 / 门禁 |
|---|---|---|---|---|
| **S0：全家居合同** | `catalog/home_object_inventory.v1.json`、`home_categories.v1.json`、`home_parameter_profiles.v1.json`、`home_parameter_ontology.v1.json`、其他规则/Schema/视觉标准（共12文件） | ChatGPT 规划器运行 `audit_s0_s2.py`，逐文件 SHA、24↔44↔500↔1206 层级一致性、173 参数引用、操作规范与重复 ID 检查 | `00_s0_verified.json`（12 个输入 SHA、全部 24→44 映射与约束检查） | **S1** 只有 `passed=true` 才继续。500/1206 是规划，不是生产模型。 |
| **S1：实际模型与缺口** | S0 已通过文件；`catalog/model_roadmap.v1.json`；真实 Blender Registry（源文件 Git Tree OID 与 Blender 版本核对） | Windows Blender Worker 运行 `probe_registry_blender.py`；ChatGPT 规划器读取实际 46 Family/88 Form 和 37 项新形态路线图，逐项分类 | `registry_runtime.json`、`01_s1_runtime_gap.json`，分别包含真实 runtime 与 37 项状态 | **S2** 按状态领取：3 已注册不重复制作；10 P1 可开发；18 等待 Mac Space Shell 规则；6 future。29 项未进入初始 1206 的计划扩展单独标记。 |
| **S2：任务派发与领取** | `01_s1_runtime_gap.json`、`02_s2_task_plan.json`；执行权来自 OWL LAB 授权代理，唯一 Windows 任务账本 | ChatGPT/Windows 调度器运行 `task_queue_s2.py seed/claim/renew/release/handoff`，SQLite 原子事务、单任务租约令牌、TTL、幂等/事件；阻断项不得领取 | `02_s2_task_plan.json`、**正式状态库** `output/production/s2_queue.sqlite3`（含 `tasks`、`events`） | **S3 ChatGPT 新模型 Agent** 通过授权工具领取 `IR-xxx`；取得 lease 才开始新形态源码，交接回执必须带分支和任务文档；不伪称代理自动启动。 |

## 数字口径（实测）

- S0：12/12 必需文件存在、SHA 记录；24 Category、44 Group、500 Family、1,206 **候选** Form、173 参数语义；来源三份分类文件的 family/form 一一对应；无重复。
- S1：真实 Blender 5.2.3 Registry **46 Family / 88 Form**。37 个新 Form 任务 = 3 已存在 + 10 可开发 + 18 等 Mac 空间语义 + 6 未来阶段。
- S1 额外的合同边界：这 37 个任务中 **29 个 family/form 配对不属于原始 1,206 Form 基线**。属于显式扩展提案，不会混入“已有模型”，在 S3 实现前需要进行 Canonical Family/Form 入库审核。
- S2：37 个持久任务状态，10 个可领取、27 个不能直接领取。领取、续租、过期重新领取、错误 token 拒绝、幂等 seed 均有单元测试。**无人值守 ChatGPT/Claude Agent 自动唤醒属于 S3 执行能力，不是 SQLite 文件存在就能保证的事实。**
- `tools/night_factory/jobs.v1.json` 的 144 项（Windows 71、Mac 73）是现有 Form 的参数变体；不混入这 37 个新的 Form 工作单，也不受新队列初始化影响。
- 这些环节仅准备和派发任务，**不会启动 Blender 建模、发布 GLB、修改云端 Manifest 或进行 S8 资产审批**。

## 唯一真实执行入口（Windows）

以下在 GitHub main 同步完毕后，从 `C:\Users\i95i\mcp-workspace\interior\` 运行：

1. 用 Blender **单进程**获取运行时真实注册信息：

    "C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe" -b -t 1 --python tools\production\probe_registry_blender.py -- output\production\s0s2-acceptance\registry_runtime.json

2. 生成严格分类和 roadmap 缺口：

    C:\Python314\python.exe -B tools\production\audit_s0_s2.py --runtime output\production\s0s2-acceptance\registry_runtime.json --out output\production\s0s2-acceptance

3. 初始化 **一个** Windows 任务库（重复运行不重复创建单）：

    C:\Python314\python.exe -B tools\production\task_queue_s2.py seed --plan output\production\s0s2-acceptance\02_s2_task_plan.json

4. 查看可领取任务（不会启动 AI）：

    C:\Python314\python.exe -B tools\production\task_queue_s2.py status

5. S3 的**授权执行者**才可领取（不要用 QA 测试进程直接领取生产任务）：

    C:\Python314\python.exe -B tools\production\task_queue_s2.py claim --owner ChatGPT:IR --task IR-021 --ttl 1800

Mac 不能维护第二份有写权限的 S2 SQLite；如需检查/领取，统一通过授权的 OWL LAB Windows 调用执行上述命令，由 Windows SQLite 一处控制任务占用。该命令本身不是“启动 ChatGPT 会话”。

**不兼容清理**：旧 `handoff.py plan` 的静态重复规划入口已移除；`handoff.py ingest` 继续负责独立的 S4–S8 模型技术证据交接。原本按夜晚只领取一个新形态的 `tools/catalog_roadmap.py` 属于独立的夜间策略，不作为 S2 的统一状态源；后续自动化消费者必须从本 S2 库领取，不能同时从两个 DB 分派同一 `IR-xxx`。
