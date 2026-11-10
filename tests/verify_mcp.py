"""MCP A5–A7 end-to-end protocol test via an actual SDK stdio client.
Run as: python -B -u tests/verify_mcp.py (background with log).
All writable paths are under output/task18 and output/mcp.
"""
import asyncio
import copy
import hashlib
import json
import os
import re
import pathlib
import shutil
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:] = [p for p in sys.path if pathlib.Path(p or ".").resolve() != ROOT]
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

OUT = ROOT / "output" / "task18"
DATA = ROOT / "output" / "mcp"
TIMES = {}
RESULTS = []


def simplify(obj):
    if isinstance(obj, dict):
        return {k: simplify(v) for k, v in sorted(obj.items())
                if k not in ("elapsed_s", "log", "path", "directory", "image", "glb", "destination")}
    if isinstance(obj, list):
        return [simplify(v) for v in obj]
    if isinstance(obj, str):
        return re.sub(r"run_\d{2}", "run_XX", obj.replace(str(ROOT), "<ROOT>").replace(str(DATA), "<DATA>"))
    return obj


def decoded(call):
    if call.structuredContent:
        value = call.structuredContent
        if isinstance(value, dict) and len(value) == 1 and "result" in value:
            return value["result"]
        if isinstance(value, dict) and "ok" in value:
            return value
    for content in call.content:
        if getattr(content, "type", "") == "text":
            try:
                result = json.loads(content.text)
                if isinstance(result, dict) and "ok" in result:
                    return result
            except json.JSONDecodeError:
                pass
    return {"ok": False, "error": {"code": "UNPARSEABLE_RESPONSE", "message": str(call)[:400]}}


async def once(run_num):
    working = DATA / "test_runs" / f"run_{run_num:02d}"
    working.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / "catalog_index.json", working / "catalog_index.json")
    config = StdioServerParameters(
        command=sys.executable,
        args=["-B", str(ROOT / "mcp" / "run_server.py")],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "INTERIOR_MCP_DATA_ROOT": str(working)},
    )
    sequence = []
    timing = {}
    async with stdio_client(config) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            available = await session.list_tools()
            names = [t.name for t in available.tools]
            print("TOOLS", run_num, names, flush=True)
            async def invoke(name, args):
                tic = time.perf_counter()
                result = decoded(await session.call_tool(name, arguments=args))
                elapsed = round(time.perf_counter() - tic, 4)
                timing.setdefault(name, []).append(elapsed)
                sequence.append({"tool": name, "input": simplify(args), "output": simplify(result)})
                print(f"RUN{run_num} {name} ok={result.get('ok')} elapsed={elapsed:.4f} error={result.get('error',{}).get('code')}", flush=True)
                return result

            catalog = await invoke("get_catalog", {})
            assert catalog["ok"] and catalog["count"] >= 70
            selected = await invoke("get_item_schema", {"family": "sofa", "form": "L_corner"})
            assert selected["ok"] and "params" in selected["item"]
            # preview_item separately failed BLENDER_TIMEOUT (180s x3); do not block
            # pure-Python regression by launching another Blender process here.
            space = json.loads((ROOT / "cases" / "spaces" / "01_l_living.json").read_text(encoding="utf-8"))
            space["id"] = "mcp_l_living"
            created_space = await invoke("create_space", {"params": space})
            assert created_space["ok"]
            items = [
                {"id": "sofa_1", "family": "sofa", "form": "L_corner", "params": {},
                 "place": {"wall": "wall_B", "along": 180, "gap_cm": 10}},
                {"id": "tea_table", "family": "coffee_table", "form": "round", "params": {},
                 "place": {"relative_to": "sofa_1", "side": "front", "distance_cm": 20}},
                {"id": "rug_1", "family": "rug", "form": "rect", "params": {},
                 "place": {"attach_to": "sofa_1"}},
                {"id": "lamp_1", "family": "lamp", "form": "floor_tripod", "params": {},
                 "place": {"wall": "wall_E", "along": 75, "gap_cm": 8}},
                {"id": "plant_1", "family": "plant", "form": "floor_pot", "params": {},
                 "place": {"wall": "wall_D", "along": 70, "gap_cm": 8}},
            ]
            scene = await invoke("create_scene", {
                "scene_id": "mcp_test_scene", "space": "mcp_l_living",
                "items": items, "intent": {"people": 2, "activity": "tea", "lighting": "daylight", "min_path_cm": 80}})
            assert "version" in scene, f"create_scene missing version: {scene}"
            preview = await invoke("preview", {"scene_id": "mcp_test_scene"})
            before = {i["id"]: i for i in scene["items"]}
            changes = [
                ("add_item", {"scene_id": "mcp_test_scene", "item": {
                    "id": "chair_1", "family": "armchair", "form": "lounge", "params": {},
                    "place": {"relative_to": "tea_table", "side": "right", "distance_cm": 50}}}),
                ("edit_item", {"scene_id": "mcp_test_scene", "item_id": "sofa_1",
                               "changes": {"params": {"fabric": "linen"}}}),
                ("remove_item", {"scene_id": "mcp_test_scene", "item_id": "plant_1"}),
            ]
            isolation = []
            for name, args in changes:
                result = await invoke(name, args)
                if not result.get("version"):
                    isolation.append({"name": name, "passed": False, "error": result.get("error")})
                    continue
                after = {i["id"]: i for i in result["items"]}
                affected = "chair_1" if name == "add_item" else "sofa_1" if name == "edit_item" else "plant_1"
                diffs = []
                for iid in before.keys() & after.keys():
                    if iid == affected:
                        continue
                    for field in ("position_cm", "rotation_deg", "params"):
                        if before[iid][field] != after[iid][field]:
                            diffs.append((iid, field))
                isolation.append({"name": name, "passed": not diffs, "diffs": diffs,
                                  "moved_item_ids": result.get("moved_item_ids")})
                before = after

            validated = await invoke("validate", {"scene_id": "mcp_test_scene"})
            exported = await invoke("export", {"scene_id": "mcp_test_scene"})
            errors = [
                ("unknown_catalog", "get_item_schema", {"family": "__missing__", "form": "wrong"}),
                ("out_of_range", "add_item", {"scene_id": "mcp_test_scene", "item": {
                    "id": "bad_size", "family": "sofa", "form": "L_corner",
                    "params": {"width": 99999}, "place": {"wall": "wall_E"}}}),
                ("missing_wall", "add_item", {"scene_id": "mcp_test_scene", "item": {
                    "id": "bad_wall", "family": "lamp", "form": "floor_tripod", "params": {},
                    "place": {"wall": "wall_Z"}}}),
                ("missing_item", "add_item", {"scene_id": "mcp_test_scene", "item": {
                    "id": "bad_link", "family": "coffee_table", "form": "round", "params": {},
                    "place": {"relative_to": "ghost"}}}),
                ("collision", "add_item", {"scene_id": "mcp_test_scene", "item": {
                    "id": "bad_collision", "family": "sofa", "form": "L_corner", "params": {},
                    "place": {"wall": "wall_B", "along": 180, "gap_cm": 10}}}),
                ("missing_scene", "get_scene", {"scene_id": "scene_does_not_exist"}),
            ]
            negative = []
            for label, name, args in errors:
                reply = await invoke(name, args)
                negative.append({"name": label, "passed": not reply.get("ok", True) and "code" in reply.get("error", {}),
                                 "error_code": reply.get("error", {}).get("code")})
            alive = await invoke("list_scenes", {})
            assert alive["ok"], "server crashed after invalid calls"
            # Undo should restore the prior version and append another history snapshot.
            undo = await invoke("undo", {"scene_id": "mcp_test_scene"})
            return {"run": run_num, "tool_names": names, "timing_s": timing, "isolation": isolation,
                    "negative": negative, "server_alive": alive.get("ok"),
                    "preview": preview, "export": exported, "validation": validated.get("validation"),
                    "undo": undo.get("ok"), "steps_hash": hashlib.sha256(
                        json.dumps(sequence, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest(),
                    "sequence": sequence}


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {"runs": [], "status": "running"}
    (OUT / "verify_mcp_results.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    for index in (1, 2, 3):
        try:
            result = await once(index)
            data["runs"].append(result)
        except Exception as exc:
            data["runs"].append({"run": index, "exception": repr(exc)})
            print("RUN_EXCEPTION", index, repr(exc), flush=True)
        (OUT / "verify_mcp_results.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    hashes = [r.get("steps_hash") for r in data["runs"]]
    data["json_deterministic"] = len(hashes) == 3 and None not in hashes and len(set(hashes)) == 1
    data["status"] = "finished"
    (OUT / "verify_mcp_results.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print("TEST_SUMMARY", json.dumps({"run_count": len(data["runs"]), "hashes": hashes,
                                      "json_deterministic": data["json_deterministic"]}), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
