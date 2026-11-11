# Interior Night Factory v1 — Mac + Windows 无人值守候选模型生产

**运行条件**：两台电脑在瑞士当地时间 00:30–08:30 保持开机，Mac 用户会话可以运行 LaunchAgent，Windows 当前用户保持登录以运行 Interactive Scheduled Task。Task Scheduler 可设置唤醒，但休眠唤醒还受系统电源策略限制。定时检查是操作系统本地任务，**不依赖 ChatGPT 网页对话持续在线**。

## 已实现范围（切勿把候选模型冒充新品类或上线资产）

- 同一版 Git 仓库中的 `tools/night_factory/jobs.v1.json` 包含 144 项现有 Registry 的参数化候选变体（Mac 73、Windows 71）。来自 Blender 的 `seed_catalog.py`，通过 SHA256 分配到不同机器，**不会重复领取同一 plan job**。
- 各机器独立 SQLite 状态库：`output/night_factory/mac.sqlite3` 或 `windows.sqlite3`；`queued → running → candidate_verified`，失败则在下一次用新的 run ID 重试（最多两次）。已生成的 GLB 不覆盖。单机重复进程由非阻塞文件锁排除。
- 每次调度最多领取一个任务；每台电脑每晚最多 12 次尝试；平均每 30 分钟调度一次，长任务运行期间不启动同机第二个任务。Blender 后台 `-b -t 1`，每个 Blender 子任务最长 7200 秒（可配置 60–14400 秒）。
- 资源门禁：Mac 可用磁盘不少于 12 GiB，Windows 不少于 10 GiB；可用内存均至少 2.5 GiB；检测到其它 Blender 进程即不启动。若检测不到内存数据也会停止领取（失败关闭）。
- 每件候选输出至 `output/component_factory/runs/<run_id>/`，保存源码提交、参数、log、GLB、preview、元数据、GLB 自检与 Blender 真实重新导入证据。
- 夜间**只生成机器验证的 candidate_verified**。视觉、材质、Studio 检查与真人审核前，禁止 `stage` 或写入正式 `assets/manifests/`。云端 R2 资产发布**未包含在 Night Factory v1**。
- 本版本是离线参数化变体批量生产，不负责自动编写全新 family/form 的复杂几何代码。Codex / Claude / ChatGPT 白天优化通过独立 `win/component-*`、`mac/*` PR 合并后，需再生成新 plan 和安全滚动 Worker Git 版本；夜间不在运行中自动拉取代码。

## 安装的独立工作树

Mac: `/Users/wahaha/interior-night-worker`（独立克隆，位于 `Documents` 之外，避免 macOS LaunchAgent 的 TCC 文件访问阻塞）。
Windows: `C:\Users\i95i\mcp-workspace\interior-night-worker`。

两个目录的 Git SHA 必须一致，且独立于原来的 Mac `interior/` 和 Windows task22 `interior/`。**不要在 Worker 的 detached HEAD 直接写模型源码**，也不要自动切换正在运行的 Worker Git 版本。模型源代码仍通过日间开发 PR 合并。

## 系统级夜间调度

**Mac**：当前登录用户的 LaunchAgent `co.world2.interior.nightfactory.mac`，注册文件：
`~/Library/LaunchAgents/co.world2.interior.nightfactory.mac.plist`。
触发 00:30、01:00……08:30 共 17 次，最后一次仅生成报告；重新登录时 `RunAtLoad` 会检查当前窗口、资源后决定是否领取任务。

```bash
cd /Users/wahaha/interior-night-worker
/opt/homebrew/bin/python3 tools/night_factory/install_mac.py status
/opt/homebrew/bin/python3 tools/night_factory/worker.py status --host mac
/opt/homebrew/bin/python3 tools/night_factory/worker.py report --host mac
# 暂停/卸载计划：python3 tools/night_factory/install_mac.py remove
```

**Windows**：当前登录用户的计划任务 `InteriorNightFactory-Windows`，Daily 00:30、每 30min 重复 8 小时，`MultipleInstances=IgnoreNew`、`StartWhenAvailable`、`WakeToRun`。由于无需 Windows 密码，本版使用 Interactive Logon（用户注销后不能保证执行），需要一直保持用户登录。

```powershell
cd C:\Users\i95i\mcp-workspace\interior-night-worker
powershell -NoProfile -ExecutionPolicy Bypass -File tools\night_factory\install_windows.ps1 -Command Status
& C:\Python314\python.exe tools\night_factory\worker.py status --host windows
& C:\Python314\python.exe tools\night_factory\worker.py report --host windows
# 暂停：Disable-ScheduledTask -TaskName "InteriorNightFactory-Windows"
# 卸载：powershell -NoProfile -ExecutionPolicy Bypass -File tools\night_factory\install_windows.ps1 -Command Remove
```

**手动触发，仅用于测试**：
`python tools/night_factory/worker.py tick --host mac --force` 或 `--host windows --force`。强制选项仅绕过时段，不绕过资源检查、任务互斥和夜间数量上限。

## 任务清单与产物审计

```text
tools/night_factory/
├── seed_catalog.py           # Blender Registry → 版本化参数变体计划
├── jobs.v1.json              # Git 共享/host 分片、内容哈希去重
├── worker.py                 # SQLite queue，资源/时段检查，执行/恢复/报告
├── install_mac.py            # launchd 安装、状态、卸载
└── install_windows.ps1       # Windows Scheduler 安装、状态、卸载

output/night_factory/
├── mac.sqlite3               # 单台机器各自本地状态，不纳 Git
├── windows.sqlite3
├── mac.worker.log            # 单台机器每次执行记录
├── windows.worker.log
├── reports/
│   ├── YYYY-MM-DD-mac.json
│   ├── YYYY-MM-DD-mac.md
│   ├── YYYY-MM-DD-windows.json
│   └── YYYY-MM-DD-windows.md
└── ...
output/component_factory/runs/<run_id>/
├── build.json, build.log, inspection.json, import_check.json
└── items/<id>/item.glb, item.json, preview.png
```

如果 OS 调度失败，先查询 LaunchAgent/Task Scheduler 状态；再检查资源门禁、SQLite 状态、worker.log、build.log 和实际 GLB。**不能因为 OWL/ChatGPT 连接超时就重新启动同一 run id**。失败会记录原文件并在下一轮尝试新的 `-a2` run id。

## ChatGPT / Codex / Claude 的职责边界

- ChatGPT 负责每天审阅产量、质量及队列异常；操作系统本地 Worker 执行高频生成。
- Codex 额度有限：重点用于高价值复杂模型优化、review；Claude 额度较多：复杂的参数化造型及材质；ChatGPT：夜间编排、数据分析和文档/常规 QA。
- **AI 服务调用额度和 OS Worker 计算资源是两件事**：本版夜间生成不需要在每次 Blender 运行时请求 Claude、Codex 或 OpenAI API，ChatGPT 订阅不等于无限 API 额度。
- 因为 SQLite 状态目前按 Mac/Windows 分片，而不是 Cloud D1 中央实时队列，第一版**不支持跨主机动态抢单或自动故障迁移**。一台离线时另一台不会擅自处理其任务；集中云队列与自动上云是后续独立升级。

## 版本兼容与上限

Mac Blender 5.2.1、Windows Blender 5.2.3，均可生成和导入 GLB，**但同参数 SHA256 不一致**。本方案仅保证同一候选文件的 SHA/结构校验及 Blender 复导入；不强求两台二进制相同。升级到相同 Blender 小版本并执行跨平台视觉/几何对比，才可调整要求。

原始 Windows task22 未提交的 `cloud/`、脚本、生成资产保持不动。没有上线部署、R2/DNS 或 GLB export API 变更。

**macOS TCC**：调度器需要使用独立克隆（自己的 `.git` 也不在 `Documents` 内）。通过 `git worktree` 从 `Documents` 主仓库建立的工作树仍会回指受保护的 Git 元数据，因此不推荐作为 LaunchAgent 的执行目录。Mac 使用 `~/.interior-night-blender.lock` 作为夜间 Blender 锁，实际进程检查防止与其他本机 Blender 重叠。
