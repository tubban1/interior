"""Task21 real SDK Streamable HTTP end-to-end test. Never logs credentials."""
import argparse
import asyncio
import hashlib
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:] = [x for x in sys.path if pathlib.Path(x or ".").resolve() != ROOT]
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

OUT = ROOT / "output" / "task21"
OUT.mkdir(parents=True, exist_ok=True)
DEFAULT_SECRET = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "InteriorMCP" / "secrets" / "bearer_token.txt"


def status_for(url, authorization=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if authorization is not None:
        headers["Authorization"] = authorization
    return httpx.post(url, content=b"{}", headers=headers, timeout=20,
                      follow_redirects=False).status_code


def unpack(call):
    result = call.structuredContent
    if isinstance(result, dict):
        return result.get("result", result)
    for x in call.content:
        if getattr(x, "type", None) == "text":
            try:
                return json.loads(x.text)
            except ValueError:
                pass
    raise AssertionError("No usable structured response")


def verify_private(result):
    serialized = json.dumps(result, ensure_ascii=False)
    assert "C:\\" not in serialized and "C:/" not in serialized, "Local path leaked"
    assert "\\Users\\" not in serialized, "Local username path leaked"


def download(url, local_test=False):
    if local_test:
        url = url.replace("https://interior.world2.co/", "http://127.0.0.1:18765/", 1)
    response = httpx.get(url, timeout=60, follow_redirects=False)
    response.raise_for_status()
    return response.content


async def exercise(endpoint, secret, local_test):
    report = {"endpoint": endpoint, "status": "running", "times_s": {}, "files": {}, "checks": {}}
    report["checks"]["no_token_status"] = status_for(endpoint)
    report["checks"]["bad_token_status"] = status_for(endpoint, "Bearer definitely-not-the-real-token")
    assert report["checks"]["no_token_status"] == 401
    assert report["checks"]["bad_token_status"] == 401
    request_id = "remote21_" + uuid.uuid4().hex[:12]
    source = json.loads((ROOT / "cases/scenes/01_l_living_tea.json").read_text(encoding="utf-8"))
    space = json.loads((ROOT / "cases/spaces/01_l_living.json").read_text(encoding="utf-8"))
    space["id"] = request_id + "_space"
    async with httpx.AsyncClient(headers={"Authorization": "Bearer " + secret},
                                 timeout=httpx.Timeout(210, connect=15), follow_redirects=False) as transport:
        async with streamable_http_client(endpoint, http_client=transport) as (reader, writer, _):
            async with ClientSession(reader, writer) as client:
                await client.initialize()
                names = sorted(t.name for t in (await client.list_tools()).tools)
                report["tools"] = names
                report["checks"]["tool_count"] = len(names)
                assert len(names) == 15, names

                async def invoke(name, arguments):
                    started = time.perf_counter()
                    out = unpack(await client.call_tool(name, arguments=arguments))
                    report["times_s"].setdefault(name, []).append(round(time.perf_counter() - started, 3))
                    verify_private(out)
                    assert out.get("ok"), (name, str(out.get("error", {}))[:400])
                    print(name, "ok", "elapsed", report["times_s"][name][-1], flush=True)
                    return out

                catalog = await invoke("get_catalog", {})
                report["catalog_size"] = len(json.dumps(catalog, ensure_ascii=False))
                assert catalog["count"] == 132 and report["catalog_size"] < 20000
                await invoke("create_space", {"params": space})
                await invoke("create_scene", {"scene_id": request_id + "_scene",
                              "space": space["id"], "items": source["items"], "intent": source["intent"]})
                first = await invoke("preview", {"scene_id": request_id + "_scene", "quality": "preview"})
                assert first["images"]["interior"].startswith("https://interior.world2.co/files/")
                png = download(first["images"]["interior"], local_test)
                assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) > 1000
                report["files"]["preview_png_bytes"] = len(png)
                await invoke("add_item", {"scene_id": request_id + "_scene", "item": {
                    "id": "extra_plant", "family": "plant", "form": "floor_pot",
                    "params": {}, "place": {"wall": "wall_C", "along": 100, "gap_cm": 8}}})
                await invoke("edit_item", {"scene_id": request_id + "_scene", "item_id": "sofa_1",
                              "changes": {"params": {"fabric": "linen"}}})
                await invoke("remove_item", {"scene_id": request_id + "_scene", "item_id": "extra_plant"})
                await invoke("validate", {"scene_id": request_id + "_scene"})
                await invoke("preview", {"scene_id": request_id + "_scene", "quality": "preview"})
                exported = await invoke("export", {"scene_id": request_id + "_scene"})
                glb = download(exported["glb"], local_test)
                digest = hashlib.sha256(glb).hexdigest()
                assert glb[:4] == b"glTF" and len(glb) > 1000
                assert digest == exported["glb_sha256"]
                report["files"]["glb_bytes"] = len(glb)
                report["files"]["glb_sha256"] = digest
                invalid = unpack(await client.call_tool("create_scene", arguments={
                    "scene_id": "bad_remote", "space": {"ref": "../secret.json"}, "items": []}))
                assert invalid["ok"] is False and invalid["error"]["code"] == "PATH_FORBIDDEN", invalid
                verify_private(invalid)
                report["checks"]["path_escape"] = invalid["error"]["code"]
    report["status"] = "passed"
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--url", default="http://127.0.0.1:18765/mcp")
    cli.add_argument("--local-test", action="store_true")
    args = cli.parse_args()
    secret = DEFAULT_SECRET.read_text(encoding="utf-8").strip()
    result_path = OUT / ("local_http_results.json" if args.local_test else "external_http_results.json")
    try:
        result = asyncio.run(exercise(args.url, secret, args.local_test))
    except Exception as exc:
        result = {"endpoint": args.url, "status": "failed", "exception_type": type(exc).__name__,
                  "exception_message": str(exc).replace(secret, "[REDACTED]")[:500]}
        result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("FAILED", result["exception_type"], result["exception_message"], flush=True)
        raise
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SUCCESS", result_path, flush=True)
