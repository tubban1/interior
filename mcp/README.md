# Interior MCP task18 — FastMCP stdio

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

## Important known blockers
1. **Scene `preview` and `export` not yet operational:** current shared `tools/scene_cli.py` unconditionally writes cache into `output/task16/items` even when `--dest` is redirected. Task18 is forbidden to write that directory while task19 changes the CLI. Both tools therefore return `SCENE_CLI_OUTPUT_CONFLICT` instead of violating the parallel contract. A later merged change must support a redirected cache path; A6 GLB reimport and full A7 parity are not yet verified.
2. **Standalone `preview_item` timed out** on three real SDK calls, each after 180 seconds; evidence `output/task18/verify_mcp_blender_timeout.stdout.log`. Do not regard it as passed. No repeat Blender run is launched in the pure-Python regression.
3. Non-default numeric item dimensions require measured bounds not yet wired into pure-Python solver, so the server returns `MEASUREMENT_REQUIRED` instead of inventing bounding boxes. Colour/material string changes are supported.

## Verification
```powershell
C:\Python314\python.exe -B -u tests\verify_mcp.py
```
The test uses an actual SDK stdio client and isolates each of three runs under `output/mcp/test_runs/`. Results and timings are `output/task18/verify_mcp_results.json`, stdout/stderr logs alongside. Long operations must be launched detached with disk progress logs and checked after OWL timeouts, not blindly rerun.

No commit, branch switch or unauthorized shared-engine change is made by task18.