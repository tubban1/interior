# task21 收尾

先读 `prompts\wrapup-common.md` 和 `prompts\21-deploy-remote-mcp.md`。上一轮对话在“完善了文档测试”之后连接中断了。**不要重跑已完成的步骤，不要重建 Tunnel 或 DNS。**

## 当前状态（Claude 核对过磁盘和外网）

- 外网 `https://interior.world2.co/mcp`：无 token、错 token、`/files/` 路径逃逸都返回 401（Claude 从外部实测）。
- `output\task21\regression_results.json`：`verify_scene`、`verify_mcp_persistence`、`verify_mcp` 退出码都是 0；verify_mcp 三轮 JSON 哈希 `e66aadf7…`（因 `get_catalog` 瘦身而变化）、GLB 哈希仍为 `dacb03c4…`。
- 新文件：`mcp\interior_mcp\http_transport.py`、`tests\verify_remote_mcp.py`、`tools\run_remote_mcp.ps1`、`tools\task21_regressions.py`。
- **`output\task21\report.md` 还是开工时的草稿**；`docs\STRUCTURE.md`、`docs\LESSONS.md` 未更新。

## Claude 复核发现的问题（必须修）

**Blender 调用阻塞整个服务器，排队上限形同虚设。** MCP SDK 1.x 的 FastMCP 对同步工具函数是在事件循环里直接调用的（`mcp\server\fastmcp\utilities\func_metadata.py`：非 async 函数 `return fn(**arguments)`）。`server.py` 里的工具都是同步函数，所以：

- 一次 `preview` 期间（EEVEE 约 49 秒，超时可达 180 秒），整个 HTTP 服务对所有请求都无响应，包括 `get_catalog`、`validate` 这类纯 Python 调用，以及 401 拒绝；
- `BoundedSemaphore(4)` 永远不会遇到并发，`BUSY` 不可能触发；`verify_remote_mcp.py` 也没有并发测试。

修法建议：远程模式下把工具注册为 `async` 函数，Blender 类工具（`preview_item`、`preview`、`export`）通过 `anyio.to_thread.run_sync` 放到线程里执行，保留“1 个执行 + 3 个等待、超出返回 BUSY”的语义；纯 Python 工具也放线程或确认足够快。stdio 模式行为和 `tests\verify_mcp.py` 的哈希不能变。

## 要做的事（按顺序）

1. **先按磁盘上已有结果重写 `report.md`**（按 `prompts\21-deploy-remote-mcp.md` 的汇报要求逐项写），再修上面的问题。
2. 修阻塞问题后加并发测试（可以放进 `tests\verify_remote_mcp.py` 或新脚本），通过本机 127.0.0.1 HTTP 即可，证明：
   - 一个 EEVEE `preview` 正在跑时，另一个客户端的 `get_catalog` 在 1 秒内返回；
   - 同时发起 5 个 Blender 类调用时，第 5 个立刻返回 `BUSY`，其余按顺序完成，Blender 始终只有 1 个进程。
3. 重启 HTTP 服务（用 `tools\run_remote_mcp.ps1 -Stop` 再启动，不动 Tunnel 配置），再从公网跑一次 `verify_remote_mcp.py` 完整流程。
4. 本地回归：系统 Python 直接跑 `tests\verify_scene.py`、`tests\verify_mcp.py`、`tests\verify_mcp_persistence.py`，退出码都是 0，`verify_mcp` 哈希不变（`e66aadf7…` / `dacb03c4…`）。
5. 更新 `docs\STRUCTURE.md`（http_transport、远程数据目录、启动脚本）和 `docs\LESSONS.md`（同步工具阻塞事件循环、Tunnel 部署经验）；确认 `mcp\README.md` 里没有任何 token。
6. 报告第 6 节写清楚：Claude Code 远程连接命令（token 用占位符）；claude.ai / ChatGPT 连接器目前能否连接（没有 OAuth 就写不能，以及还差什么）；电脑重启后服务不会自动恢复（没装 Windows 服务）。

规则不变：不 commit、不切分支；token 和凭据不进仓库、报告、日志；不改 world2.co 其他东西；**装 Windows 服务前先问我**。完成后告诉我 report.md 路径，如实汇报。
