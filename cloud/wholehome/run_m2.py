"""CLI: plan ranked whole-home variants from a structured brief (M2 phase 1).

    python cloud/wholehome/run_m2.py cloud/wholehome/examples/brief_200_4b2l2b.v0.json \
        --out docs/wholehome/m2 --gallery --determinism 0,1,4242

Writes, for every returned variant ``<variant_id>``:
  * ``<variant_id>.plan.json``    the generated ``interior.wholehome.floor.v0`` input
                                  (re-runnable with run_m05.py)
  * ``<variant_id>.result.json``  the full validator result (gates, WallGraph, V1 spaces, furniture)
  * ``<variant_id>.plan.svg``     top-down SVG drawn from that computed result
and ``<brief_id>.summary.json`` (ranking, scores, area, gates, rejected candidates).
``--gallery`` also renders the best valid layout of every template under
``templates/``. ``--determinism`` re-runs the planner in subprocesses with the
given PYTHONHASHSEED values and records the fingerprints.
Exit code 0 only when the brief produced gated variants.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))

from wholehome import floorplan, svg, typology  # noqa: E402


def _dump(path: pathlib.Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def summary(result: dict) -> dict:
    """The result without the bulky per-variant plan/evaluation payloads."""
    out = {k: v for k, v in result.items() if k != "variants"}
    out["variants"] = [{k: v for k, v in var.items() if k not in ("plan", "evaluation")}
                       for var in result.get("variants", [])]
    return out


def title(var: dict, tpl_titles: dict) -> str:
    return (f"{var['variant_id']} · rank {var['rank']} · {var['template']} ({tpl_titles[var['template']]}) · "
            f"score {var['score']['total']} · {var['plan_basis']} — M2 phase 1")


def determinism(brief_path: str, seeds: list[int]) -> dict:
    rows = {}
    for seed in seeds:
        env = dict(os.environ, PYTHONHASHSEED=str(seed))
        out = subprocess.run([sys.executable, str(HERE), brief_path, "--print-fingerprint"],
                             capture_output=True, text=True, env=env, check=False)
        rows[str(seed)] = out.stdout.strip()
    return {"pythonhashseed_fingerprints": rows, "identical": len(set(rows.values())) == 1}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--out")
    ap.add_argument("--print-fingerprint", action="store_true")
    ap.add_argument("--gallery", action="store_true")
    ap.add_argument("--determinism", default="")
    args = ap.parse_args(argv)
    brief = json.loads(pathlib.Path(args.brief).read_text(encoding="utf-8"))
    result = floorplan.generate(brief)
    if args.print_fingerprint:
        print(result.get("fingerprint") or floorplan.validator.fingerprint(result))
        return 0 if result["ok"] else 1
    if not args.out:
        ap.error("--out is required unless --print-fingerprint")
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tpl_titles = {t["id"]: t["title"] for t in typology.load_templates()}
    for var in result.get("variants", []):
        vid = var["variant_id"]
        _dump(out / f"{vid}.plan.json", var["plan"])
        _dump(out / f"{vid}.result.json", var["evaluation"])
        (out / f"{vid}.plan.svg").write_text(svg.render(var["evaluation"], title=title(var, tpl_titles)),
                                            encoding="utf-8")
    summ = summary(result)
    if args.gallery and result["ok"]:
        gdir = out / "templates"
        gdir.mkdir(exist_ok=True)
        gallery = []
        for tid in sorted(tpl_titles):
            sub = floorplan.generate({**brief, "id": brief["id"] + "_" + tid.split("_")[0],
                                      "templates": [tid], "variants": 2})
            row = {"template": tid, "title": tpl_titles[tid], "status": sub["status"]}
            if sub["ok"]:
                var = sub["variants"][0]
                (gdir / f"{tid}.plan.svg").write_text(svg.render(var["evaluation"], title=title(var, tpl_titles)),
                                                      encoding="utf-8")
                row.update({"variant": var["variant_id"], "aspect": var["aspect"], "score": var["score"]["total"],
                            "gates": var["gates"], "evaluation_fingerprint": var["evaluation_fingerprint"],
                            "svg": f"templates/{tid}.plan.svg"})
            else:
                row["errors"] = sub.get("errors")
            gallery.append(row)
        summ["template_gallery"] = gallery
    if args.determinism:
        summ["determinism"] = determinism(args.brief, [int(x) for x in args.determinism.split(",")])
    _dump(out / f"{result['brief_id']}.summary.json", summ)
    brief_line = {"brief": result["brief_id"], "status": result["status"], "fingerprint": result.get("fingerprint"),
                  "variants": [{"id": v["variant_id"], "template": v["template"], "score": v["score"]["total"],
                                "gates": v["gates"], "gross_m2": v["area"]["gross_m2"],
                                "gross_error_ratio": v["area"]["gross_error_ratio"]} for v in result.get("variants", [])],
                  "determinism": summ.get("determinism"), "errors": result.get("errors")}
    print(json.dumps(brief_line, ensure_ascii=False, indent=1))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
