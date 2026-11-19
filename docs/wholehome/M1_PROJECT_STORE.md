# Interior V2 — M1 Project 数据模型与独立存储（实施记录，待独立审核）

- 基线：M0.5 GO head `5a20d67`（PR #162，仍为 Draft，未合并）。本分支 `mac/wholehome-m1-project-store` 叠在它之上。
- 实施者：Claude。没有部署，没有动 Neon 或生产数据库，没有启动 Blender，V1 文件零修改。
- 需要未参与实现的独立审核者给出 GO / NO-GO。

## 1. 先做隔离（M0.5 GO 的前置条件）

| 机制 | 内容 | 证据 |
|---|---|---|
| 部署排除 | 新增 `cloud/.vercelignore`，内容为 `/wholehome`。V1 Vercel 项目的根目录是 `cloud/`，所以 V2 包不会上传。 | `test_every_v2_file_is_excluded_from_v1_upload`，另有测试保证 V1 运行文件**没有**被误排除 |
| 单一前缀 | 所有 V2 代码、迁移和示例都放在 `cloud/wholehome/` 下，存储也在其中（`project_store.py`），而不是 `cloud/project_store.py` | `test_no_v2_python_outside_package` |
| 引用隔离 | `cloud/`、`mcp/`、`web/` 下的 V1 文件不得引用 `wholehome` 或 `project_store` | `test_no_v1_file_references_v2` |
| 分支冻结 | 分支名含 `wholehome` 时，相对 `origin/main` 的 diff 只能落在 V2 白名单内；重命名要同时检查新旧两个路径；冻结的 V1 路径（MCP、engine、store、viewer、UI、migrations、`vercel.json`、contracts）必须逐字节不变 | `tests/test_v2_isolation.py`（8 项，其中 2 项直接验证规则本身会拒绝 V1 改动） |
| 合同快照 | 沿用 CI 里的 `check_tool_contract.py` | 9 tools match snapshot |

**尚未验证：** `.vercelignore` 在真实 Vercel 构建中是否生效，需要一次 V1 项目的预览部署，再用 `list_deployment_files` 检查文件清单。这一步需要你授权 Vercel（当前会话里 Vercel MCP 未认证），本轮没有做。

## 2. 数据模型（`cloud/wholehome/migrations/v2_001_projects.sql`）

- `projects`：主键 `handle`（`imp_` + 32 hex，有 CHECK 约束），以及 `owner_id`、`idempotency_key`、`request_fingerprint`、`title`、`head_revision`、30 天 TTL。(owner, idempotency_key) 上有唯一部分索引。
- `project_revisions`：主键 (project, revision)，并有：
  - `parent_revision`（CHECK 要求小于 revision）；
  - `op`，记录本次操作和实际受影响的空间；
  - `plan`（floor.v0 输入）、`result`（M0.5 validator 的完整输出）、`space_digests`（每个空间的哈希）、`fingerprint`；
  - 每次修订一个幂等键。
- **只追加**：触发器拒绝任何 UPDATE。旧修订只会按保留上限（30 个）删除，不会被改写。删除项目时级联删除全部修订。
- 不读也不改 V1 的 `drafts` 和 `design_events`。迁移可以重复执行（测试里就执行了两次）。

## 3. 存储语义（`cloud/wholehome/project_store.py`、`ops.py`）

- **身份**：复用 V1 的 `store.db_connection` 和匿名凭证派生函数，只调用、不修改 V1 文件。
  - OAuth 用户：`owner_id` 就是 OAuth subject。以 `anonymous:` 开头的 subject 会被拒绝，防止冒充匿名项目。
  - 匿名用户：使用一次性的 `idk1_` key，数据库里只存它的摘要。
- **不泄露项目是否存在**：不存在、已过期、格式错误、属于别人、或拿 V1 的 `imd_` handle 来查，全部统一返回 `PROJECT_ACCESS_DENIED`。
- **写入流程**：
  1. 必须带 `expected_revision`。
  2. 先在不加锁的情况下用 M0.5 validator 求解，约 0.3 s。
  3. 再加行锁，重新确认 head 没变，然后追加修订。
  4. 求解失败时不写任何东西，按情况返回 `PLAN_INVALID`、`PLAN_UNSUPPORTED` 或 `PLAN_NEEDS_INPUT`。
- **操作和范围守卫**（把 V1 的 `UNEXPECTED_ITEM_MOVE` 推广到整屋）：
  - 支持的操作：`furnish_space`、`set_opening`、`remove_opening`、`set_space_boundary`、`replace_plan`。
  - 每个操作声明会影响哪些空间。新结果里，声明范围**之外**的每个空间哈希必须和原来一致，否则返回 `SCOPE_VIOLATION`，不保存。
- **Undo**：追加一个新修订，恢复当前 head 的父修订。连续 undo 会继续往前回退；父修订已被清理或不存在时返回 `UNDO_UNAVAILABLE`。
- **幂等**：
  - 创建：(owner, key) 加请求指纹，同一个键重试返回同一个项目，内容不同则返回 `IDEMPOTENCY_CONFLICT`。
  - 修改和 undo：(project, key)，重试返回同一个修订。
- **容量**：预览环境上限 1000 个项目，用独立的 advisory lock。

## 4. 测试

`tests/test_wholehome_m1_store.py` 用 `initdb` 在临时目录里起一个**真实 PostgreSQL**（只开 unix socket、不开 TCP、测试结束即销毁），先执行 V1 `001` 迁移，再执行两次 V2 迁移，然后跑 18 项测试：

- 创建、读取、按 revision 读取；
- 跨 owner、伪造 handle、V1 handle、格式错误的 handle 都被拒绝；
- 匿名 key 的正向和反向用例；
- 过期项目被拒绝；
- 非法方案（门太窄、斜墙）不入库；
- **V1/V2 互不可见**：同一 owner 下，V1 `list_for_owner` 只看到 draft，V2 只看到 project；V1 `get_for_owner(imp_…)` 返回 `INVALID_HANDLE`；project 经过修改、undo、删除后，`drafts` 表逐行不变；
- 修改只影响声明的空间；
- stale revision 和缺少 revision 被拒绝；
- 非法修改后 head 不变；
- 范围守卫能拦下"谎报范围"的操作；
- undo 连续回退到底后返回 `UNDO_UNAVAILABLE`，UPDATE 修订被触发器拒绝；
- 保留上限清理后无法 undo 到已清理的修订；
- 创建、修改、undo 的幂等重试，以及冲突用例；
- **两个线程并发修改同一 revision，只有一个成功**；
- 删除时级联删除修订；
- 容量上限。

**变异检查**：临时去掉 owner 校验，有 2 项测试失败；去掉加锁后的 revision 复核，并发测试失败。两处都已还原。

Windows CI 上没有 unix socket，这组数据库测试会明确 skip；Ubuntu CI 自带 PostgreSQL，会实际执行。

**全量结果：** 509/509 OK，分为 V1 442 项、M0.5 41 项、隔离 8 项、M1 存储 18 项。CI 的 sharded 子集 OK，9 工具合同快照一致，`verify_scene` 通过，ownership 检查通过。V1 的 14 个单房间用例输出与 `main` 完全相同（`ad634de5…56aa`）。

## 5. 独立 Preview 资源与费用评估（决策 A，尚未创建任何资源）

| 资源 | 用途 | 增量费用估算 |
|---|---|---|
| Vercel：同一团队下新建项目 `interior-v2-preview`，根目录为 `cloud/`，不排除 `wholehome` | 内部 `/mcp-v2` 和 V2 预览 | Pro 按开发者席位收费（每席每月 $20），项目数量不限，所以新项目本身**不增加席位费**。低流量预览的用量通常在每月 $20 的包含额度内。如果团队用的是 Hobby，有 200 个项目的上限，且不能购买额外用量。 |
| 预览域名：例如 `interior-v2.world2.co` | 与生产 `interior.world2.co` 分开 | 用已有域名的子域，$0 |
| Neon：现有项目下新建分支 `v2-preview`，执行 `v2_001` | 存放 V2 数据，与生产数据库物理隔离 | Free 和 Launch 每个项目都包含 10 个分支，超出部分每个分支每月 $1.50。Launch 的计算按 $0.106/CU-hour 计费，可缩容到零；存储 $0.35/GB-month。按预览用量（每月不到 20 CU-hour、不到 1 GB）估算，**大约每月 $0–3**。 |
| 环境变量：`DATABASE_URL`（指向分支）、签名密钥 | 不能复用生产的签名密钥 | $0 |

费用数字取自 Neon 和 Vercel 官方页面（2026 年 11 月检索）。你当前所在的套餐要到各自的控制台确认。创建这些资源需要你授权，本轮没有创建。

## 6. 已知限制与后续

1. M0.5 遗留的"墙面对齐"和"洞口距内角的净距"会改动已审核的 WallGraph 几何。为避免和存储审核混在一起，单独开一个 PR（M1b）。
2. 还没有对外入口：`/mcp-v2` 和 Viewer 属于后续里程碑，计划部署到独立的 Preview 项目上。
3. 每个修订都存完整 `result`（三空间户型约 40 KB）。150 件家具的规模下需要实测大小，必要时再引入压缩或按空间去重。
4. `.vercelignore` 还没有在真实 Vercel 构建中验证（见 §1）。
