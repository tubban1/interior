# Interior MCP — FastMCP stdio（task20 本机验收）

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

ChatGPT that only supports **remote HTTP MCP** cannot directly connect to this local stdio service. No remote endpoint was deployed; a separately authorized and supported bridge would be necessary.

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
