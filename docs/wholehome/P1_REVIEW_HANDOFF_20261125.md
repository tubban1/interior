# Interior Whole-home V2 — P1 修复复审包（未获 GO）

**开发分支：** `dev/wholehome`（基于 Claude 先前审查的 `a09896e`）。
**禁止动作：** 本轮未合并 main、未更改生产 Neon/数据库、未部署 Vercel、未调整正式 ChatGPT 插件，也未清理历史 PR 或 worktree。Claude 仍需对本轮最新 HEAD 重新独立验收。

## Git 备份确认
GitHub `dev/wholehome` 已由 `aae335f` 推至 `a09896e`，远端读回 SHA 一致；`win/component-b05` 已建立并备份 `b176244`，远端读回 SHA 一致；`main` 未变，仍是 `d5ca1d4`。

## P1-1 全仓回归
更新 `tests/test_wholehome_m2_isolation.py`、`test_wholehome_m05.py` 的旧隔离测试：不再错误要求 M1 项目存储或受控 MCP 桥接不存在，而是只允许 V2 专属文件和受明确批准的桥接文件；仍验证 V1 核心未修改。调整 `tests/test_wholehome_v2_http.py` 在功能开关下重新加载 app，并在测试结束恢复。Windows 的 27 项定向测试全部通过。**全仓 discover 仍未取得 0 failures / 0 errors，禁止合并 main。**

## P1-2 ChatGPT Schema
新增 `cloud/wholehome/input_contract.py`，包含 Pydantic 的面积、Schema 常量、房间类型计数和 5 类按 `kind` 区分的操作；`mcp_tools.py` 改为使用上述契约。实际 MCP `tools/list` 返回 16 项（9 V1 + 7 V2），`$defs.WholeHomeBrief`、`$defs.RoomCounts`、`edit_home.operation.discriminator` 和 5 个 `oneOf` 均能发现。新 Schema 回归测试单项通过。**真实 ChatGPT 首轮自然语言调用尚未测试。**

## P1-3 资源占用
`project_store.py` 对未编辑匿名草稿设置 1 天 TTL，容量满时只回收最旧的未编辑匿名草稿；修改过的项目不参与自动回收，无法回收时仍返回 `PROJECT_CAPACITY`。PostgreSQL 单测覆盖该情况。**这是缓解措施，不是全局来源配额；Claude 必须评估自动回收草稿的用户风险。Vercel 边缘限流仍未配置。**

## P1-4 迁移与回滚
V2 表统一改名为 `wholehome_projects`、`wholehome_project_revisions`、`wholehome_project_receipts`，添加 `cloud/wholehome/migrations/v2_001_projects_down.sql`；未迁移时给出 `WHOLEHOME_SCHEMA_NOT_MIGRATED`。Mac 使用一次性 PostgreSQL 的 44 项套件中无断言失败，1 项因测试加载路径缺失 `tests` 导致导入错误；纠正 `PYTHONPATH=.:cloud:tests` 后，该数据库端到端测试单项通过（1/1，125 秒）。**Neon staging 分支迁移→回滚→重迁移尚未执行。**

## Claude 独立复审及上线门禁
1. 在真实工作树以 CI 相同 discover 命令获取全仓 0 failures / 0 errors；
2. 验证 Schema 的真实首轮成功创建和 V1 合同无变化；
3. 复审资源占用、容量和草稿回收的安全性；
4. 在独立 Neon 分支演练迁移/回滚；
5. 仅在 Claude GO 后提交统一 PR，测试环境→正式环境→OpenAI 自动检查→ChatGPT 全屋 E2E；
6. 最后再清理旧 PR/分支/worktree。**此文件不代表已通过复审。**
