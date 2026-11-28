"""P0 read-only stratified coverage probe; never creates or stores a project.

Usage:
  python tools/wholehome_coverage_matrix.py --mode geometry
  python tools/wholehome_coverage_matrix.py --mode full --limit 2
The synthetic cases do not establish global population coverage.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys
import time
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"cloud"))
from wholehome import floorplan as fp, topology_search as ts, typology as ty


def geometry_probe(brief: dict) -> dict:
    nb, failure = fp.parse_brief(brief)
    if failure:
        return {"ok": False, "status": failure[0], "reason_codes":
                [e["code"] for e in failure[1]], "geometry_valid": 0}
    rect = None
    spec = None
    if nb["outline_cm"] is not None:
        rect, failure = fp._outline_rect(nb["outline_cm"])
        if failure and failure[0] == "unsupported" and failure[1][0]["code"] == "MEASURED_OUTLINE_NOT_RECTANGLE":
            spec = ts.measured_l_spec(nb["outline_cm"])
            if spec is not None:
                rect, failure = spec["bbox"], None
        if failure:
            return {"ok": False, "status": failure[0], "reason_codes":
                    [e["code"] for e in failure[1]], "geometry_valid": 0}
    if spec:
        pool = ts.measured_l_templates(spec)
    else:
        generated = ts.compact_templates(nb["counts"])
        # Bounded smoke probes should sample all search FAMILIES before
        # exhausting their budget on aspect/mirror repetitions in old
        # templates. In particular, a three-bedroom bilateral solution must
        # not be counted as missing merely because its family appears later.
        spine = [t for t in generated if "corridor_spine" in t["id"]]
        bilateral = [t for t in generated if "split_bedroom_spine" in t["id"]]
        others = [t for t in generated if t not in spine + bilateral]
        pool = ty.load_templates() + spine + bilateral + others
    # The sampled probe is intentionally finite. A negative result is NOT
    # evidence of true physical infeasibility or a population coverage rate.
    seen, reasons = set(), set()
    checked = 0
    MAX_PROBE_CANDIDATES = 128
    for tpl in pool:
        aspects = [round(rect[2]/rect[3], 4)] if rect else tpl["outline"]["aspects"][:3]
        for a in aspects:
            for mirrored in (False, True):
                checked += 1
                c = fp._candidate(nb, tpl, a, mirrored, rect, measured_void=
                                  (spec or {}).get("void_local_cm"))
                if c["ok"]:
                    sig = tuple((sp["id"], tuple(tuple(p) for p in sp["boundary_cm"]))
                                for sp in c["plan"]["spaces"])
                    seen.add(sig)
                else:
                    reasons.update(e["code"] for e in c.get("reasons", []))
                if checked >= MAX_PROBE_CANDIDATES or len(seen) >= 3:
                    break
            if checked >= MAX_PROBE_CANDIDATES or len(seen) >= 3:
                break
        if checked >= MAX_PROBE_CANDIDATES or len(seen) >= 3:
            break
    return {"ok": len(seen)>0, "status": "geometry_candidate" if seen else "no_candidate_within_probe",
            "geometry_valid": len(seen), "candidates_checked": checked,
            "reason_codes": sorted(reasons), "truncated": checked>=64}


def run(mode="geometry", limit=None):
    matrix = json.loads((ROOT/"docs/wholehome/global_coverage_matrix_v1.json").read_text("utf8"))
    cases = matrix["cases"][:limit] if limit is not None else matrix["cases"]
    results = []
    for case in cases:
        t0=time.perf_counter()
        try:
            if mode=="geometry":
                result=geometry_probe(case["brief"])
            else:
                d=fp.generate(case["brief"])
                result={"ok":d["ok"],"status":d["status"],
                        "valid_variants":len(d.get("variants",[])),
                        "reason_codes":[r["code"] for r in d.get("errors",[])],
                        "generated_attempts":d.get("generated_attempts",0)}
        except Exception as exc:
            result={"ok":False,"status":"probe_exception",
                    "reason_codes":[type(exc).__name__]}
        results.append({"case":case["id"],"group":case["group"],"mode":mode,
                        "elapsed_ms":round((time.perf_counter()-t0)*1000),
                        **result})
    grouped=defaultdict(list)
    for result in results:
        grouped[result["group"]].append(result)
    summary={g:{"tested":len(rs),"passes":sum(1 for r in rs if r["ok"]),
                "pass_fraction":round(sum(1 for r in rs if r["ok"])/len(rs),3)}
             for g,rs in sorted(grouped.items())}
    return {"schema":"interior.coverage_report.v1","mode":mode,
            "sample_note":"Synthetic scenarios only; no local-code or global-population claims",
            "summary_by_group":summary,"results":results}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=("geometry","full"),default="geometry")
    p.add_argument("--limit",type=int,default=None)
    p.add_argument("--output",type=pathlib.Path,default=None)
    opts=p.parse_args()
    report=run(mode=opts.mode,limit=opts.limit)
    data=json.dumps(report,ensure_ascii=False,indent=2)
    if opts.output:
        opts.output.write_text(data+"\n",encoding="utf8")
    else:
        print(data)
