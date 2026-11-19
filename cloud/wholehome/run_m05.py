"""CLI: evaluate a whole-home floor plan and write result JSON + top-down SVG.

    python cloud/wholehome/run_m05.py cloud/wholehome/examples/three_space.v0.json \
        --out docs/wholehome/m05

Writes ``<plan_id>.result.json`` (canonical, sorted keys) and
``<plan_id>.plan.svg``. Exit code 0 only when every gate passes.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))

from wholehome import svg, validator  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--out", required=True)
    ap.add_argument("--print-fingerprint", action="store_true")
    args = ap.parse_args(argv)
    plan = json.loads(pathlib.Path(args.plan).read_text(encoding="utf-8"))
    result = validator.evaluate(plan)
    result["fingerprint"] = validator.fingerprint({k: v for k, v in result.items() if k != "fingerprint"})
    if args.print_fingerprint:
        print(result["fingerprint"])
        return 0 if result["ok"] else 1
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pid = result.get("plan_id") or "plan"
    (out / f"{pid}.result.json").write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    if result.get("gates"):
        (out / f"{pid}.plan.svg").write_text(svg.render(result), encoding="utf-8")
    summary = {"plan_id": pid, "ok": result["ok"], "status": result["status"],
               "gates": {g["id"]: g["pass"] for g in result.get("gates", [])},
               "errors": result.get("errors"), "fingerprint": result["fingerprint"]}
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
