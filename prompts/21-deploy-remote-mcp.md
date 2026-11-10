请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task21：把 Interior MCP 部署成远程 HTTP MCP，地址 **`https://interior.world2.co/mcp`**。你已经连接了 Vercel 和 Cloudflare，部署细节由你决定，下面是约束和验收标准。不切换分支、不做 git commit（由 Claude 审核后提交）。

## 先阅读

- README.md、docs\ARCHITECTURE.md、docs\STRUCTURE.md、docs\LESSONS.md、mcp\README.md
- prompts\wrapup-common.md（防 OWL 超时：先写报告草稿、长任务后台运行写日志、超时先看磁盘）
- output\task20\report.md（MCP 当前状态、性能、已知限制）
- 代码：`mcp\run_server.py`（目前 `build_server(FastMCP).run(transport="stdio")`）、`mcp\interior_mcp\server.py`、`mcp\interior_mcp\core.py`

## 现状和关键约束

- 现在是本机 stdio MCP（Python MCP SDK 1.30，FastMCP），15 个工具。`preview`、`preview_item`、`export` 要在**本机**调用 Blender 5.2.3 生成图片和 glb；纯 Python 部分（目录、空间、求解、校验）不需要 Blender。
- **Blender 只能在这台 Windows 电脑上跑**，Vercel / Cloudflare Workers 跑不了 Blender。所以建议架构：本机以 Streamable HTTP 方式运行 MCP 服务，通过 **Cloudflare Tunnel** 把 `interior.world2.co` 指到本机。如果你有更好的方案（例如纯 Python 部分放云端、出图回调本机），可以用，但要写清楚理由，且出图和导出必须真实可用。
- 先确认 `world2.co` 在 Cloudflare 上且你有权限管理 DNS；只新增 `interior` 这一个子域名，**不改动 world2.co 已有的任何 DNS 记录、Worker、页面或其他服务**。

## 要做的事

### 一、HTTP 传输（stdio 保持不变）

- `run_server.py` 增加参数，例如 `--transport stdio|http --host 127.0.0.1 --port 8765`；默认仍是 stdio，`tests\verify_mcp.py` 和项目里的 `.mcp.json` 不受影响。
- HTTP 服务只监听 `127.0.0.1`，由 Tunnel 对外，不直接暴露端口。
- 远程模式用独立数据目录（例如 `output\mcp_remote\`，通过 `INTERIOR_MCP_DATA_ROOT`），不和本地测试数据混在一起。

### 二、安全（这是一台个人电脑，对外暴露必须有门槛）

- **必须鉴权**：至少要 Bearer token（`Authorization: Bearer ...`），无 token 或错 token 返回 401。token 存在仓库外或被 .gitignore 忽略的文件 / 环境变量里，**不写进仓库、报告和日志**。
- 如果能做到，再加 OAuth（让 claude.ai 自定义连接器、ChatGPT 连接器也能接）；做不到就写清楚还差什么。
- 工具参数里的路径一律不信任：只能读写远程数据目录内部，拒绝 `..`、绝对路径、盘符。
- Blender 同时最多一个进程；排队上限（例如 3 个），超出返回结构化错误 `BUSY`；单次超时保留 180 秒。
- 返回给远程客户端的结果**不要暴露本机绝对路径**（如 `C:\Users\...`）。

### 三、远程客户端能拿到图片和模型

- 远程客户端读不到本机文件路径。`preview` / `preview_item` 返回的图片要让客户端能看到：例如直接作为 MCP 图片内容返回，或者返回带签名、有过期时间的 HTTPS 链接（同域名下例如 `/files/...`）。`export` 的 glb 同理给可下载链接。
- 选哪种写清楚理由。

### 四、顺便修：`get_catalog` 太大

- 现在 `get_catalog` 一次返回约 35 万字符，远程 AI 调用一次就占满上下文。改成默认返回简表（品类 → 形态 id、一句话说明、默认尺寸），控制在约 2 万字符内；完整参数通过 `get_item_schema(family, form)` 查。可以加可选参数 `family` 过滤。
- 同步更新 `tests\verify_mcp.py` 里相关断言，确保它仍然通过、三轮哈希仍一致（如果改动导致哈希变化，说明原因并给出新哈希）。

### 五、常驻运行

- 写一个启动脚本（例如 `tools\run_remote_mcp.ps1`），一键启动 HTTP MCP 和 Tunnel，日志写到 `output\task21\` 或远程数据目录。
- 把 cloudflared 装成 Windows 服务、开机自启需要管理员权限：**先在对话里问我，我同意再做**；否则只给出手动启动方法。
- Tunnel 凭据文件放在仓库外。

### 六、验收

1. 从外网（不走 127.0.0.1）访问 `https://interior.world2.co/mcp`：
   - 不带 token → 401；
   - 带 token，用 Python MCP SDK 的 Streamable HTTP 客户端连上，列出 15 个工具；
   - 跑完整流程：`get_catalog` → `create_space` → `create_scene` → `preview` → `add_item` → `edit_item` → `remove_item` → `validate` → `preview` → `export`，客户端能实际拿到 PNG 和 glb，并核对 glb sha256。
2. 记录远程调用耗时（和 task20 本地的 Workbench 3–4 秒对比）。
3. 给出 Claude Code 远程连接命令，例如：
   `claude mcp add --transport http interior-remote https://interior.world2.co/mcp --header "Authorization: Bearer <TOKEN>"`
   （报告里 token 用占位符）。
4. 本地回归不受影响：系统 Python 直接跑 `tests\verify_scene.py`、`tests\verify_mcp.py`、`tests\verify_mcp_persistence.py`，退出码都是 0。
5. 更新 `mcp\README.md`（远程部署、启动、鉴权、客户端配置）、`docs\STRUCTURE.md`、`docs\LESSONS.md`。

## 规则

- Blender：`C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe`，后台 `-b`，`-t 1`，同一时间只开一个 Blender 进程；只用 Workbench / EEVEE，不用 Cycles。
- 不改 `reference\` 和原型文件夹；不 commit、不切分支、不 checkout / reset / stash。
- 任何 token、密钥、凭据都不进仓库、不进报告、不进日志。
- 不动 world2.co 现有的任何东西，只加 `interior` 子域名。

## 汇报 `output\task21\report.md`

- 架构图（文字即可）和选择理由；
- 改了哪些文件、为什么；
- 鉴权、路径、并发的安全措施；
- 外网验收结果（日志路径、关键返回值、耗时表）；
- 本地回归结果；
- 启动和停止方法、Claude Code / Claude Desktop / claude.ai / ChatGPT 各自能否连接；
- 没做到的事；下一步建议。

完成后告诉我 report.md 的路径、远程地址和启动命令。如实汇报，做不到就写做不到。
