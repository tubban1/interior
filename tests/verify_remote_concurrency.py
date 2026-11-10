"""Task21b: prove remote FastMCP is event-loop responsive and Blender jobs are serialized.

Actual Blender EEVEE + three queued exports + one rejected export.
Writes only non-secret metrics to output/task21. Run with service already started.
"""
import asyncio
from contextlib import AsyncExitStack
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != ROOT]
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

OUT = ROOT / "output" / "task21"
OUT.mkdir(parents=True, exist_ok=True)
PROGRESS = OUT / "concurrency_progress.log"
RESULT = OUT / "concurrency_results.json"
URL = "http://127.0.0.1:18765/mcp"
SECRET = (Path(os.environ["LOCALAPPDATA"]) / "InteriorMCP" / "secrets" / "bearer_token.txt").read_text(encoding="utf-8").strip()


def log(message):
    line = f"{time.strftime('%H:%M:%S')} {message}"
    print(line, flush=True)
    with PROGRESS.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def decode(call):
    structured = call.structuredContent
    if isinstance(structured, dict):
        return structured.get("result", structured)
    for item in call.content:
        if getattr(item, "type", "") == "text":
            return json.loads(item.text)
    raise AssertionError("MCP response missing structured data")


def blender_count():
    # Observe total Blender processes; abort if another Blender is already active.
    result = subprocess.run(["tasklist.exe", "/FI", "IMAGENAME eq blender.exe",
                             "/FO", "CSV", "/NH"], capture_output=True,
                            encoding="utf-8", errors="replace", timeout=8,
                            creationflags=(subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0))
    if result.returncode != 0:
        raise AssertionError("tasklist failed")
    return sum(line.strip().lower().startswith('"blender.exe"')
               for line in result.stdout.splitlines())


async def open_session(stack):
    transport = await stack.enter_async_context(httpx.AsyncClient(
        headers={"Authorization": "Bearer " + SECRET},
        timeout=httpx.Timeout(210.0, connect=10.0), follow_redirects=False))
    reader, writer, _ = await stack.enter_async_context(streamable_http_client(URL, http_client=transport))
    session = await stack.enter_async_context(ClientSession(reader, writer))
    await session.initialize()
    return session


async def main():
    PROGRESS.write_text("", encoding="utf-8")
    before = await asyncio.to_thread(blender_count)
    assert before == 0, f"Other Blender processes already running: {before}"
    scene_id = "task21b_" + uuid.uuid4().hex[:12]
    space = json.loads((ROOT / "cases/spaces/01_l_living.json").read_text(encoding="utf-8"))
    source = json.loads((ROOT / "cases/scenes/01_l_living_tea.json").read_text(encoding="utf-8"))
    space["id"] = scene_id + "_space"
    metrics = {"status": "running", "url": URL, "scene_id": scene_id,
               "initial_blender_processes": before, "queue_limit": 4, "samples": [],
               "finished_order": [], "times_s": {}, "results": {}}
    stop_sampling = asyncio.Event()

    async def sample_blender():
        while not stop_sampling.is_set():
            count = await asyncio.to_thread(blender_count)
            metrics["samples"].append({"t": round(time.perf_counter(), 3), "count": count})
            await asyncio.sleep(0.2)

    async with AsyncExitStack() as stack:
        clients = []
        for index in range(6):
            log(f"Opening independent MCP session {index}")
            clients.append(await open_session(stack))
            log(f"Session {index} initialized")
        for name, args in [
            ("create_space", {"params": space}),
            ("create_scene", {"scene_id": scene_id, "space": space["id"],
                              "items": source["items"], "intent": source["intent"]})]:
            log(f"Calling setup {name}")
            response = await clients[0].call_tool(name, arguments=args)
            result = decode(response)
            log(f"Setup {name} ok={result.get('ok')} error={result.get('error')}")
            assert result.get("ok"), (name, result.get("error"))
        log("Created isolated concurrency scene")

        async def run_blender(client_index, tool_name, arguments):
            started = time.perf_counter()
            result = decode(await clients[client_index].call_tool(tool_name, arguments=arguments))
            elapsed = round(time.perf_counter() - started, 3)
            metrics["times_s"][f"blender_{client_index}"] = elapsed
            assert result.get("ok"), (client_index, tool_name, result.get("error"))
            metrics["finished_order"].append(client_index)
            log(f"Blender slot {client_index} {tool_name} succeeded elapsed={elapsed}s")
            return result

        sampler = asyncio.create_task(sample_blender())
        jobs = []
        try:
            jobs.append(asyncio.create_task(run_blender(0, "preview",
                         {"scene_id": scene_id, "quality": "eevee"})))
            # Do not merely sleep: ensure the real Blender subprocess is active.
            active = False
            for _ in range(80):
                if jobs[0].done():
                    raise AssertionError("EEVEE preview finished before its Blender process was observed")
                if metrics["samples"] and metrics["samples"][-1]["count"] == 1:
                    active = True
                    break
                await asyncio.sleep(0.2)
            assert active, "EEVEE Blender process did not appear"
            log("Observed active EEVEE Blender subprocess")

            start = time.perf_counter()
            catalog = decode(await clients[5].call_tool("get_catalog", arguments={}))
            catalog_seconds = round(time.perf_counter() - start, 3)
            metrics["times_s"]["catalog_during_eevee"] = catalog_seconds
            assert catalog.get("ok") and catalog.get("count") == 72
            assert catalog_seconds < 1.0, f"catalog blocked for {catalog_seconds}s"
            assert not jobs[0].done(), "EEVEE already ended before catalog response"
            log(f"Catalog responsive during EEVEE in {catalog_seconds}s")

            start = time.perf_counter()
            async with httpx.AsyncClient(timeout=10) as anonymous:
                denied = await anonymous.post(URL, content=b"{}")
            denied_seconds = round(time.perf_counter() - start, 3)
            metrics["results"]["anonymous_http_status"] = denied.status_code
            metrics["times_s"]["anonymous_during_eevee"] = denied_seconds
            assert denied.status_code == 401 and denied_seconds < 1.0
            log(f"Unauthorized request rejected during EEVEE in {denied_seconds}s")

            # Stagger admission only enough to verify FIFO assignment/order; all
            # three queue while EEVEE is still running (4 admitted total).
            for index in (1, 2, 3):
                jobs.append(asyncio.create_task(run_blender(
                    index, "export", {"scene_id": scene_id})))
                await asyncio.sleep(0.25)
                assert not jobs[0].done(), "EEVEE ended before queue was filled"
                log(f"Submitted queue slot {index}")

            start = time.perf_counter()
            fifth = decode(await clients[4].call_tool(
                "export", arguments={"scene_id": scene_id}))
            busy_seconds = round(time.perf_counter() - start, 3)
            metrics["times_s"]["fifth_busy"] = busy_seconds
            metrics["results"]["fifth"] = fifth
            assert fifth.get("ok") is False and fifth.get("error", {}).get("code") == "BUSY", fifth
            assert busy_seconds < 1.0, f"BUSY took {busy_seconds}s"
            assert not jobs[0].done(), "EEVEE already finished when BUSY was tested"
            log(f"Fifth Blender request returned BUSY in {busy_seconds}s")

            done = await asyncio.gather(*jobs)
            assert len(done) == 4
            assert metrics["finished_order"] == [0, 1, 2, 3], metrics["finished_order"]
        finally:
            stop_sampling.set()
            await sampler
            for job in jobs:
                if not job.done():
                    job.cancel()

    counts = [s["count"] for s in metrics["samples"]]
    metrics["max_observed_blender_processes"] = max(counts, default=0)
    metrics["sample_count"] = len(counts)
    metrics["blender_active_samples"] = sum(c == 1 for c in counts)
    assert metrics["max_observed_blender_processes"] == 1
    assert metrics["blender_active_samples"] > 0
    metrics["status"] = "passed"
    RESULT.write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log("PASS: catalog <1s, 401 <1s, 5th BUSY <1s, FIFO [0,1,2,3], Blender max=1")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        error = {"status": "failed", "error_type": type(exc).__name__,
                 "error_message": str(exc).replace(SECRET, "[redacted]")[:600]}
        RESULT.write_text(json.dumps(error, indent=2) + "\n", encoding="utf-8")
        log(f"FAIL {error['error_type']}: {error['error_message']}")
        raise
