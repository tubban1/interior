"""Interior V2 INTERNAL preview app (served only by the staged V2 bundle).

Read-only packaging/health probe. No MCP, no public tools, no database writes,
no V1 routes. Exists so a real deployment can prove the V2 package is present
and importable; product endpoints come in later milestones.
"""
from __future__ import annotations

import json
import pathlib

from fastapi import FastAPI

from . import validator

HERE = pathlib.Path(__file__).resolve().parent
app = FastAPI(title="Interior V2 internal preview", docs_url=None, redoc_url=None, openapi_url=None)


def _build_info():
    p = HERE.parent / "BUILD_INFO.json"
    if not p.is_file():
        return {"source_commit": None, "tree_sha256": None, "file_count": None}
    info = json.loads(p.read_text(encoding="utf-8"))
    return {k: info.get(k) for k in ("source_commit", "tree_sha256", "file_count")}


@app.get("/v2/healthz")
def healthz():
    plan = json.loads((HERE / "examples" / "three_space.v0.json").read_text(encoding="utf-8"))
    result = validator.evaluate(plan, furnish=False)
    modules = sorted(p.name for p in HERE.glob("*.py"))
    return {"service": "interior-v2-preview", "internal": True, "build": _build_info(), "modules": modules,
            "example_geometry_ok": result["ok"], "example_failed_gates": result.get("failed_gates", [])}
