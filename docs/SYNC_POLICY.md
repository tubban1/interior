# Interior 双机同步及分支治理（生效规范）

仓库：`tubban1/interior`（Private）。GitHub 是**代码与审核资产元数据**的唯一版本来源。两台电脑的文件夹是工作副本，不使用 SMB/网盘互相覆盖源代码。**GitHub 同步不等于线上部署、也不等于 GLB 二进制资产同步。**

## 1. 仓库和平台的独立责任

| 区域 | Owner | 做什么 |
| --- | --- | --- |
| `web/` | Mac | 浏览器 3D Studio（task22 完结后从 `cloud/public` 移入，带部署适配） |
| `cloud/` | Mac（task22 交接期由 Windows 继续维护） | Vercel 路由、MCP API、匿名草稿及内部资源交付 |
| `mcp/` | Mac | 公共 MCP 工具与 Python 本地适配 |
| `schema/`，`interior_engine/space/`，`solver/`，`validate/` | Mac | Space/Scene 契约、空间几何与求解验证 |
| `interior_engine/catalog/items/` | Windows | 各家具 family/form 的建模函数 |
| `interior_engine/materials/`，`render/`，`tools/component_factory/` | Windows | Blender 材质、渲染、烘焙、测量、QA |
| `assets/manifests/` | Windows 产出，Mac 准入 | 已审核组件的版本化资产索引及校验 |
| `docs/`，`tests/`，`reference/` | 双方（PR 复核） | 标准、回归测试和验收凭证 |
| `output/` | 每台电脑本地 | 缓存、未审核模型与渲染结果，不同步 Git |

**现有代码不要盲目移动**：task22 的 `cloud/public/studio.*` 和 `tools/bake_assets.py` 仍在 Windows 未提交工作区。此轮只确立新目录边界、验证工具和规则；task22 单独验收并提交后，经过 PR 完成代码迁移与 Vercel 路径适配。

## 2. 不可绕过的规则

1. **只从 GitHub 同步提交**：每个修改都在主题分支提交并经 PR 复核；任何一台电脑不通过覆盖另一台目录同步代码。
2. **禁止直接操作对方的脏工作区**：发现 `git status --porcelain` 有修改，绝不 `reset --hard`、`clean -fd`、`stash pop`、强制切换、强推覆盖。
3. **绝不并发写相同文件**：Mac `mac/<topic>`，Windows 组件 `win/component-<family-or-batch>`；特殊共享文件（cloud、schema、release manifest）必须另开集成 PR 交接所有权。
4. **共享数据只发布已审核版本**：候选资产留 Windows 本地；发布用 Immutable `object_key + glb_sha256 + dimensions + QA + rights`；Git 只收 manifest，不收 GLB 下载签名 URL、Token 和渲染垃圾。
5. **变更前必须做只读状态检查**：`python tools/sync.py status`（本地）或 `python tools/sync.py fetch`（仅拉 refs，不触碰工作区）。`pull` 仅允许在 **干净的 main** 且可快进时执行。
6. **Windows task22 保护**：原目录 `C:\Users\i95i\mcp-workspace\interior` 上的 `catalog-baseline` 分支含未提交 task22。此目录不切换分支、不拉取到工作树；通过单独 Git worktree `C:\Users\i95i\mcp-workspace\interior-architecture` 读取新版结构并测试。task22 交付以后才决定合并。
7. **只有集成主线部署**：云端 Studio、MCP 对外契约、asset manifest 版本一起做集成验收；云端不依赖 Windows 在线 Blender，不向 Agent 公开 GLB export/download，工作流以 `get_scene` 结束。
8. **项目无无人值守双向同步/自动合并**：可以定时只读检查，不能在有活跃 Agent 的 Windows 工作区自动 `git pull` 或 push。自动化只做 PR 检查。
9. **GitHub 主线保护**：当前账号的 GitHub 私有仓库 Ruleset 查询返回 403（需 Pro 或公开仓库）。本项目保持 Private：通过 `.githooks/pre-push` 在两台机器阻止直接 push 到 `main`，用 GitHub PR CI 作为审核门槛。**此处只能做到本地限制**：Hook 可绕过，GitHub 服务端没有强制保护；若需真正强制禁止直推，需开通支持私有仓库 Ruleset 的套餐。
10. **行尾跨平台统一**：`.gitattributes` 指定源码 LF、PowerShell CRLF、模型二进制不做文本转换。

## 3. Mac 的日常命令

```bash
cd /Users/wahaha/Documents/Me/Project/cursor/interior
python3 tools/sync.py status
python3 tools/sync.py fetch       # 安全刷新 refs
git switch main                   # 仅在工作树干净时，确认没有未合并更改
python3 tools/sync.py pull        # 只快进 main，绝不 rebase/reset
git switch -c mac/scene-schema
# ... 修改代码、测试 ...
git add <selected files>
git commit -m "feat: ..."
git push -u origin mac/scene-schema
# GitHub PR -> 审核 -> merge
```

默认不要在 `mac/*` 特性分支直接执行 `sync.py pull`，它会拒绝。需更新分支基线时，先确保有提交，经过 review 决定 `git merge origin/main` 或另开 worktree，绝不自动 rebase 共享开发分支。

## 4. Windows 正在做 task22：无损接入

**此处是未来同类并行任务的标准隔离方案。** 不要在原有 `catalog-baseline` 目录运行 `git pull` 或 `git switch`。

```powershell
cd C:\Users\i95i\mcp-workspace\interior
git status --short --branch
git remote -v
# 缺少 origin 时，仅配置一次：
git remote add origin https://github.com/tubban1/interior.git
git fetch origin
git worktree add --detach C:\Users\i95i\mcp-workspace\interior-architecture origin/mac/schema-foundation

cd C:\Users\i95i\mcp-workspace\interior-architecture
& C:\Python314\python.exe tools\sync.py status
& C:\Python314\python.exe tools\sync.py layout
& C:\Python314\python.exe tools\component_factory\validate_manifest.py
& C:\Python314\python.exe -m unittest discover -s tests -p 'test_*.py' -v
& C:\Python314\python.exe -B tests\verify_scene.py
```

Windows 组件生产的下个批次必须在**新的干净 worktree 或新分支**进行，不触碰 task22 的在制代码：
`git worktree add -b win/component-sofa <new-sibling-directory> origin/main`。
同一时间只运行一个 Blender `-b -t 1` 资产构建，不从 GitHub 同步运行中的 `output`。

## 5. 云端 task22 交接协议

1. Windows 开发者结束 task22 后保存最终文件、生成报告、跑完验收、提交（独立分支/PR），保留真实的 fail/pass；不要清空工作区。
2. Mac `fetch` 该 PR，审核 `cloud/main.py`、`cloud/public/studio.*`、`tools/bake_assets.py`、manifest 和新接口，明确 no-export/get_scene 的实现证据。
3. 把 task22 与 Mac 的同步/Schema 分支在单独集成 PR 合并，先确认云端 Studio 路由与数据文件读取，再进行源码目录搬迁。
4. 合并到 `main` 后 Mac 和 Windows **干净的**工作区分别调用 `sync.py pull`；仍忙的原 task22 工作区不自动更新。
5. 发布 Vercel、Studio 3D 和 CDN 前另做浏览器、MCP、权限、资产 SHA 与回滚测试，绝不拿基础单测当上线验收。

## 6. 自动检查与故障恢复

`.github/workflows/verify.yml` 使用 Linux/Windows Runner 在 PR 上执行无 Blender 的跨平台测试、Schema/目录结构检查、组件分支范围校验及 manifest hash 校验。GitHub 执行状态要在合并前现场查看，未运行不等于通过。Mac 实机另测 Studio，Windows 实机另测 Blender。

当两台电脑 SHA 不同时，先确认是否在不同特性分支（正常）。`git log -1 --oneline` 与 `git status --short --branch` 可定位问题。冲突必须走 PR 解决，**不能用 reset --hard 或 force push“修同步”**。

资产对象存储不是 Git；如果 manifest 缺失 GLB，需要回到 Windows QA / 构建与对象存储核对 SHA，不要靠浏览器下载文件回填 Git。

## 7. 当前状态的含义

目录中的 `web/`、`cloud/`、`tools/component_factory/`、`assets/manifests/` 是真实存在的架构边界；但 `web/` 源码迁移及正式已审核资产发布仍待 task22 交付。初始 `index.v1.json` 的 `bootstrap_no_published_assets` **不能**取代 task22 的候选资产 manifest。

工具和工作流在 GitHub PR 上验证后再宣告端到端可用；没有执行 Blender/Vercel 的步骤必须如实标记未验收。
## 8. 在每台机器安装本地提交保护

```bash
python tools/install_hooks.py check
python tools/install_hooks.py install
```

该脚本只写 Git common-dir 的 `hooks/pre-push`，已有不同脚本则拒绝覆盖；适用于同仓库的所有 worktree。检查 `git push origin main` 将被阻止，PR 合并仍通过 GitHub 平台进行。它不会自动 pull、stash、切换分支或部署。

## 9. 所有 Agent 的 Windows 模型生产入口

无论 Codex、Claude 还是 ChatGPT，先读根目录 `AGENTS.md` 与 `docs/COMPONENT_FACTORY.md`，然后使用 `tools/component_factory/workflow.py` 通过有授权的 Windows Blender 执行 build/verify/stage；不会通过各 Agent 的临时脚本绕开日志和审核。隔离 worktree 可以共用 Windows 外置版本库，模型不能自动声称云端已发布。
