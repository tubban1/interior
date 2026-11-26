"""Check a REAL deployment's file list: V1 must not contain V2, V2 must.

Input: a JSON file from the Vercel deployment-files API (nested
``{name,type,children}`` tree) or a plain text list of paths.

    python cloud/wholehome/packaging/verify_bundle.py --mode v1 files.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

V2_REQUIRED = ("wholehome/__init__.py", "wholehome/wallgraph.py", "wholehome/validator.py",
               "wholehome/project_store.py", "wholehome/preview_app.py", "BUILD_INFO.json")
INTEGRATED_REQUIRED = ("wholehome/mcp_tools.py", "wholehome/integration.py", "wholehome/scene.py",
                       "wholehome/view_access.py", "wholehome/swing.py",
                       "wholehome/source_guard.py", "wholehome/chatgpt_egress.json",
                       "public/wholehome-viewer.js", "ui/wholehome.html",
                       "wholehome/ui/wholehome-card-v1.html")
V1_REQUIRED = ("main.py", "anonymous_mcp.py", "engine.py", "store.py", "public/viewer.js")


def flatten(node, prefix=""):
    if isinstance(node, list):
        for n in node:
            yield from flatten(n, prefix)
        return
    name = node.get("name", "")
    path = f"{prefix}/{name}" if prefix else name
    kids = node.get("children")
    if kids:
        yield from flatten(kids, path)
    elif node.get("type") in (None, "file", "lambda"):
        yield path


def load(path: pathlib.Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return sorted(x.strip().lstrip("/") for x in text.splitlines() if x.strip())
    return sorted(p.lstrip("/") for p in flatten(data))


def _strip(paths):
    """Deployment trees may nest sources under src/ or the root directory name."""
    out = set()
    for p in paths:
        parts = p.split("/")
        for i in range(len(parts)):
            out.add("/".join(parts[i:]))
    return out


def check(paths, mode: str) -> dict:
    tails = _strip(paths)
    v2_present = sorted(p for p in paths if "/wholehome/" in "/" + p)
    if mode == "integrated":
        required = V1_REQUIRED + V2_REQUIRED[:-1] + INTEGRATED_REQUIRED
        missing = [r for r in required if r not in tails]
        return {"mode": mode, "ok": not missing, "missing": missing,
                "v2_file_count": len(v2_present)}
    if mode == "v1":
        missing = [r for r in V1_REQUIRED if r not in tails]
        ok = not v2_present and not missing
        return {"mode": mode, "ok": ok, "v2_files_found": v2_present, "v1_missing": missing}
    missing = [r for r in V2_REQUIRED if r not in tails]
    return {"mode": mode, "ok": not missing, "v2_missing": missing, "v2_file_count": len(v2_present)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("v1", "v2", "integrated"), required=True)
    ap.add_argument("files")
    a = ap.parse_args()
    r = check(load(pathlib.Path(a.files)), a.mode)
    print(json.dumps(r, indent=1))
    sys.exit(0 if r["ok"] else 1)
