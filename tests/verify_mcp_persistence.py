"""Verify real MCP client reconnect reads same persistent scene after stdio restart."""
import asyncio
import copy
import json
import os
import pathlib
import shutil
import sys
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:] = [x for x in sys.path if pathlib.Path(x or ".").resolve() != ROOT]
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

STORE = ROOT / "output" / "task20" / "persistence_runs" / ("run_" + uuid.uuid4().hex[:12])
OUT = ROOT / "output" / "task20" / "persistence_smoke_result.json"

def unwrap(result):
    value = result.structuredContent
    if isinstance(value, dict):
        if "result" in value: return value["result"]
        if "ok" in value: return value
    for c in result.content:
        if getattr(c, "type", "") == "text":
            try:
                return json.loads(c.text)
            except (TypeError, ValueError):
                continue
    raise AssertionError("MCP client did not receive JSON dictionary")

async def main():
    STORE.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(ROOT / "output" / "mcp" / "catalog_index.json", STORE / "catalog_index.json")
    cfg = StdioServerParameters(
        command=sys.executable, args=["-B", str(ROOT / "mcp" / "run_server.py")],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE":"1", "INTERIOR_MCP_DATA_ROOT":str(STORE)},
    )
    space = json.loads((ROOT / "cases" / "spaces" / "01_l_living.json").read_text(encoding="utf8"))
    space["id"]="persist_room"
    original=None
    async with stdio_client(cfg) as (rd, wr):
        async with ClientSession(rd, wr) as s:
            await s.initialize()
            listing = await s.list_tools()
            assert len(listing.tools) == 15
            for tool in listing.tools:
                assert tool.description, tool.name
                assert tool.inputSchema["type"] == "object", tool.name
            created=unwrap(await s.call_tool("create_space", {"params":space}))
            assert created["ok"], created
            edited=unwrap(await s.call_tool("edit_space", {"space_id":"persist_room", "changes":{"context":{"time":"day"}}}))
            assert edited["ok"] and edited["space"]["parameters"]["context"]["time"] == "day", edited
            made=unwrap(await s.call_tool("create_scene", {
                "scene_id":"persist_scene", "space":"persist_room",
                "items":[{"id":"sofa_1", "family":"sofa", "form":"L_corner",
                          "params":{}, "place":{"wall":"wall_B","along":180,"gap_cm":10}}],
                "intent":{"activity":"tea","people":2},
            }))
            assert made["version"] == 1, made
            original=unwrap(await s.call_tool("get_scene", {"scene_id":"persist_scene"}))
            assert original["ok"], original
    # New independent subprocess, same disk root.
    async with stdio_client(cfg) as (rd, wr):
        async with ClientSession(rd, wr) as s:
            await s.initialize()
            restored=unwrap(await s.call_tool("get_scene", {"scene_id":"persist_scene"}))
            listed=unwrap(await s.call_tool("list_scenes", {}))
    assert restored == original, "Saved state differs after server restart"
    assert "persist_scene" in listed["scene_ids"], listed
    history=STORE / "scenes" / "persist_scene" / "history" / "v0001.json"
    assert history.is_file()
    result={"ok":True,"tools":15,"schemas":15,"restart_state_equal":True,
            "scene_id":"persist_scene","version":restored["version"],"history_path":str(history)}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(result,indent=2),encoding="utf8")
    print("PERSISTENCE_RESULT",json.dumps(result),flush=True)

if __name__=="__main__":
    asyncio.run(main())
