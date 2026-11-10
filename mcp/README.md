# Interior MCP — local stdio and authenticated remote HTTP (task21)

Requires Windows Python 3.14 and official Python MCP SDK **1.x** (`C:\Python314\python.exe -m pip install "mcp>=1.30,<2"`). FastMCP was removed in SDK 2.x. All public lengths are centimeters, and tools accept semantic wall/zone/item anchor relations, not raw XYZ or Euler values.

## Start on Windows
```powershell
cd C:\Users\i95i\mcp-workspace\interior
C:\Python314\python.exe -B mcp\run_server.py
```
The repo folder named `mcp` would normally shadow the installed SDK. `mcp/run_server.py` temporarily removes the project root from `sys.path` before SDK import, then restores engine imports. The default persisted state is `output/mcp`, overridable via `INTERIOR_MCP_DATA_ROOT`.

## First-time catalog index
```powershell
& 'C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe' -b -t 1 --python tools\build_catalog_index.py -- --dest output\mcp\catalog_index.json
```
Actual registry is measured under Blender. Two deterministic SHA-256 runs are logged in `output/task18/catalog_progress.log`.

## Claude Desktop configuration (`claude_desktop_config.json`)
```json
{
  "mcpServers": {
    "interior": {
      "command": "C:\\Python314\\python.exe",
      "args": [
        "-B",
        "C:\\Users\\i95i\\mcp-workspace\\interior\\mcp\\run_server.py"
      ],
      "env": {
        "PYTHONDONTWRITEBYTECODE": "1"
      }
    }
  }
}
```

## Claude Code configuration
```powershell
claude mcp add --transport stdio interior -- C:\Python314\python.exe -B C:\Users\i95i\mcp-workspace\interior\mcp\run_server.py
```

ChatGPT clients requiring remote MCP must use the task21 endpoint `https://interior.world2.co/mcp`; it uses private Bearer authentication, and actual ChatGPT connector compatibility depends on whether custom bearer headers are accepted. See remote deployment below. The local stdio service remains unchanged.

## Tools
`get_catalog`, `get_item_schema`, `preview_item`, `create_space`, `edit_space`, `create_scene`, `add_item`, `edit_item`, `remove_item`, `validate`, `preview`, `export`, `get_scene`, `list_scenes`, `undo`.

Return dictionaries contain `ok`, with structured errors `error.{code,message,suggestion,reference,item_ids,level}`. Scene states persist to `output/mcp/scenes/<id>/` with `scene.json`, `solution.json`, `validation.json`, `state.json`, and `history/v0001.json` etc. Scene source contains relative anchors only, for example `{"wall":"wall_B","along":"center"}` or `{"relative_to":"sofa_1","side":"front","distance_cm":30}`. Edits reject unexpected non-target changes.

## Task20 当前能力（已实际验证）

- 15 个 FastMCP stdio 工具可用。`preview_item` 已通过真实 SDK 生成独立 `preview.png` 与 `item.glb`，一次用时 2.861 s（`output/task20/verify_mcp_results.json`）。
- 场景 `preview(scene_id, quality="preview")` 使用 Workbench，返回 `plan.png` 和 `interior.png`，三轮真实 MCP 耗时 3.415–4.146 s；`quality="eevee"` 也成功出图，但测试约 48.95 s，**没有达到 10 秒**。尚未实现 EEVEE 异步队列、常驻 Blender 或 shader 编译/冷启动单独计时；快速交互优先 Workbench。
- 场景 `export` 使用 `scene_cli.py --no-render --dest <MCP 数据目录> --cache-dir <MCP 数据目录>`，导出 `scene.glb`、`scene.json`、`dimensions.json`，不额外渲染。Blender 真正重新导入 `scene.glb`，4 个 item ID 均是独立根对象（`output/task20/a6_reimport.json`）。
- `_run_blender()` 设置 `stdin=subprocess.DEVNULL`，Windows `CREATE_NO_WINDOW`，通过专用磁盘日志及 `blender_lock` 避免继承 stdio JSON-RPC 管道、抢占窗口和同服务并发执行。原 task18 的 180 s 超时已不再复现；不能仅凭前后对比断定历史问题的唯一原因。
- 纯 Python 求解读取调用者缓存、默认 `output/cache/items` 与版本化 `tests/fixtures/item_metadata`（21 组真实测量值）。更改未预先测量的数字参数仍可返回结构化 `MEASUREMENT_REQUIRED`，而不是猜测尺寸；先通过 `preview_item` 实际生成后再继续。
- `tests/verify_mcp.py` 以全新的 `output/task20/mcp_runs/batch_<id>/run_01..03/` 路径运行三轮真实 SDK stdio，失败时返回非零；A5 单件隔离三次动作、A6 重导入、A7 标准化 JSON SHA + GLB SHA 一致的本地技术验收均已通过。`tests/verify_mcp_persistence.py` 断开重新连接同一存储，15 个工具 schema 与场景恢复也已通过。
- 本服务**仅 stdio**，没有部署远程 HTTP MCP；需要独立授权的桥接才能让只支持远程 HTTP 的 ChatGPT 直接访问。尚未对 Claude Desktop/Claude Code/ChatGPT 三个正式客户端做跨端一致性验证。

## 验证命令与证据

在项目根目录执行（不要在已有作业运行时重复启动 Blender）：

```powershell
C:\Python314\python.exe -B -u tests\verify_mcp.py
C:\Python314\python.exe -B tests\verify_scene.py
C:\Python314\python.exe -B tests\verify_mcp_persistence.py
```

- 完整测试证据：`output/task20/verify_mcp_results.json`、`mcp_stdout.log`、`regression_results.json`、`regression_progress.log`。
- A6 Blender 重导入：`output/task20/a6_reimport.json`、`a6_stdout.log`。
- 31 个品类、72 形态、5 组确定性抽查：`output/task20/catalog_regression/results.json`。
- 四角度前沿和 8 场景三轮求解：`output/task20/rotation_4way.json`、`scene_audit.json`。
- 详细工程解释与尚未完成事项：`output/task20/report.md`。工作树保留改动，不做 Git commit、不切换分支。


## Task21: 远程 HTTP 部署（Windows + Cloudflare Tunnel）

- 公网 MCP：`https://interior.world2.co/mcp`，内部只监听 `127.0.0.1:18765`（端口 8765 被其他独立应用使用）。仅新建 Cloudflare `interior-windows` Tunnel 和独立 `interior` DNS；不变更 World2 其他服务。
- 远程模式：`C:\Python314\python.exe -B mcp\run_server.py --transport http --host 127.0.0.1 --port 18765`。默认不传 `--transport` 依旧为 stdio，已有本地 Claude Desktop、.mcp.json 和测试启动方式仍然有效。
- 数据目录：远程 `output/mcp_remote/`，本地 stdio 仍为 `output/mcp/`。远程目录需有从本地已经 Blender 测量的 `catalog_index.json`；首次启动脚本会在缺失时复制。所有渲染使用本机 Blender 5.2.3 `-b -t 1`；双模式共享 `output/.interior_blender.lock`；不使用 Cycles。
- 鉴权：Bearer token（至少 40 个字符），由 `INTERIOR_MCP_TOKEN_FILE` 指向仓库外的 `%LOCALAPPDATA%\InteriorMCP\secrets\bearer_token.txt`，或 `INTERIOR_MCP_BEARER_TOKEN` 环境变量；无效或缺少返回 401。不要将 token、完整带签名的下载 URL、Tunnel token 放进 Git、报告或日志。
- 安全：ASGI 入口优先验 token；禁止客户端指定任意文件路径/上级目录/盘符，场景和物件 ID 受格式约束；只允许远程数据目录内容作为可下载的产物；`preview`、`preview_item`、`export` 中的本机路径被转换为有效期 15 分钟的 HMAC 签名 HTTPS `/files/...` 链接。PNG 和 GLB 用二进制 GET 下载；GLB 返回 SHA-256 供客户端核对。不暴露本机绝对路径/日志路径。
- Blender 运行：一次仅执行一个渲染/导出，其余最多 3 个等待，超过返回结构化 `BUSY`；单项超时 180 秒。排队采用服务进程内信号量，额外由两种传输共用文件锁防止同时 Blender（外部非 Interior Blender 进程不受本锁控制）。
- `get_catalog(family=None)` 默认精简返回 72 个形态的 ID/说明/默认尺寸，约 18,799 字符；完整参数 `get_item_schema(family,form)`，可按 `family` 过滤。

### 启动与停止（非 Windows 服务）

在普通 PowerShell 用户会话中：
```powershell
cd C:\Users\i95i\mcp-workspace\interior
powershell -NoProfile -ExecutionPolicy Bypass -File tools\run_remote_mcp.ps1
# 不接 Tunnel，只测试本机：
powershell -NoProfile -ExecutionPolicy Bypass -File tools\run_remote_mcp.ps1 -NoTunnel
# 只停止由脚本 PID 文件记录且命令行匹配的 HTTP 和 Tunnel 进程：
powershell -NoProfile -ExecutionPolicy Bypass -File tools\run_remote_mcp.ps1 -Stop
```

`cloudflared.exe` 和 `cloudflared_token.txt` 存在于仓库外 `C:\Users\i95i\mcp-workspace\_ops\interior_remote\bin\` 和 `...\secrets\`；Tunnel 的公共入口规则由 Cloudflare 远程管理，无法使用旧机器上其他 Tunnel 的 token。启动日志在 `output/task21/http.*.log` 和 `tunnel.*.log`。**脚本不安装 Windows 服务，也不配置开机自启；需要管理员权限并先取得用户明确同意。** 当前 HTTP/Tunnel 进程停止或机器睡眠时远程访问会中断。

### Claude Code / Claude Desktop / claude.ai / ChatGPT

Claude Code 支持传 Bearer header 的远程 HTTP MCP：
```powershell
claude mcp add --transport http interior-remote https://interior.world2.co/mcp --header "Authorization: Bearer <TOKEN>"
```

`<TOKEN>` 仅为占位符，实际 token 需从本机仓库外安全文件获取，不在聊天、文档或终端日志中展示。Claude Desktop 在本 Windows 上继续按上方 stdio JSON 配置可工作；如需远程使用，取决于客户端版本和自定义 header 配置能力。claude.ai 与 ChatGPT 自定义远程连接器一般需要兼容的 OAuth 授权/受支持的认证设置；**本任务只提供 Bearer，尚未实现 OAuth，未实测两者的官方连接器，也未声明它们已经可连**。

### 实测回归和证据

- 本机 HTTP SDK 端到端：`C:\Python314\python.exe -B -u tests\verify_remote_mcp.py --local-test`。
- 公网 HTTP SDK 端到端：`C:\Python314\python.exe -B -u tests\verify_remote_mcp.py --url https://interior.world2.co/mcp`。
- stdio 系统 Python 回归：`tests/verify_scene.py`、`tests/verify_mcp.py`、`tests/verify_mcp_persistence.py`。
- 本次任务证据：`output/task21/local_http_results.json`、`external_http_results.json`、`regression_results.json`、各 stdout/stderr 日志；完整已验/未验见 `output/task21/report.md`。不要把历史 task20 的验收结果当成本次执行结果。
