"""task23 P1: generate every registered item across its declared parameter domain (Blender, no export).

Run only with Windows Blender 5.2.3 LTS, background, single thread, under the shared lock:
  blender -b -t 1 --factory-startup --python tools/component_factory/param_sweep.py -- --out FILE [--family F]

Valid probes per family/form: default, each numeric min and max (others default), all-min,
all-max, and every enum value (others default). Every valid probe must generate, give a finite
positive bbox and use only resolvable materials. Invalid probes (unknown key, NaN, +/-inf,
wrong type, bool-as-number, unknown enum) must be rejected with TypeError/ValueError before any
geometry is built. Out-of-range numbers are clamped by design and reported, not counted as errors.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import time
import traceback

BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE))

import bpy  # noqa: E402

from interior_engine.catalog import registry  # noqa: E402


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def valid_cases(spec):
    params = spec["params"]
    yield "default", {}
    nums = {k: d for k, d in params.items() if d["type"] in ("number", "integer")}
    for k, d in nums.items():
        for edge in ("minimum", "maximum"):
            if edge in d:
                yield f"{k}={edge[:3]}", {k: d[edge]}
    if nums:
        yield "all_min", {k: d["minimum"] for k, d in nums.items() if "minimum" in d}
        yield "all_max", {k: d["maximum"] for k, d in nums.items() if "maximum" in d}
    for k, d in params.items():
        for v in d.get("enum", []):
            if v != d["default"]:
                yield f"{k}={v}", {k: v}


def invalid_cases(spec):
    params = spec["params"]
    yield "unknown_key", {"__no_such_param__": 1}
    for k, d in params.items():
        if d["type"] in ("number", "integer"):
            for label, v in (("nan", float("nan")), ("inf", float("inf")), ("-inf", float("-inf")),
                             ("string", "12"), ("bool", True)):
                yield f"{k}={label}", {k: v}
            if d["type"] == "integer":
                yield f"{k}=float", {k: float(d["default"]) + .5}
        elif d["type"] == "string":
            yield f"{k}=int", {k: 3}
            if "enum" in d:
                yield f"{k}=bad_enum", {k: "__not_a_choice__"}


def run_case(family, form, params):
    clear_scene()
    ob, record = registry.generate(family, form, params)
    size = record["bbox_cm"]["size"]
    if not all(math.isfinite(v) and v > 0 for v in size):
        raise ValueError(f"nonpositive/nonfinite bbox {size}")
    mats = sorted({s.material.name for o in [ob] + list(ob.children_recursive)
                   for s in getattr(o, "material_slots", []) if s.material})
    parts = len([o for o in ob.children_recursive if o.type in ("MESH", "CURVE")])
    return {"bbox_cm": [round(v, 3) for v in size], "parts": parts, "materials": mats,
            "clamps": record.get("clamps", [])}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--family", action="append")
    ns = ap.parse_args(argv)
    t0 = time.time()
    report = {"blender": bpy.app.version_string, "items": [], "summary": {}}
    ok_valid = bad_valid = ok_invalid = bad_invalid = 0
    for spec in registry.list_items():
        fam, form = spec["family"], spec["form"]
        if ns.family and fam not in ns.family:
            continue
        entry = {"family": fam, "form": form, "valid": [], "invalid": []}
        for label, params in valid_cases(spec):
            try:
                res = run_case(fam, form, params)
                entry["valid"].append({"case": label, "ok": True, **res})
                ok_valid += 1
            except Exception as exc:  # noqa: BLE001 - record every failure
                entry["valid"].append({"case": label, "ok": False, "params": params,
                                       "error": f"{type(exc).__name__}: {exc}",
                                       "trace": traceback.format_exc(limit=3)})
                bad_valid += 1
        for label, params in invalid_cases(spec):
            try:
                registry.normalize(spec, params)
                entry["invalid"].append({"case": label, "ok": False, "error": "accepted"})
                bad_invalid += 1
            except (TypeError, ValueError) as exc:
                entry["invalid"].append({"case": label, "ok": True, "rejected": type(exc).__name__})
                ok_invalid += 1
            except Exception as exc:  # noqa: BLE001
                entry["invalid"].append({"case": label, "ok": False, "error": f"{type(exc).__name__}: {exc}"})
                bad_invalid += 1
        report["items"].append(entry)
        print(f"SWEEP {fam}/{form} valid_fail={sum(not c['ok'] for c in entry['valid'])}", flush=True)
    report["summary"] = {"forms": len(report["items"]), "valid_ok": ok_valid, "valid_failed": bad_valid,
                         "invalid_rejected": ok_invalid, "invalid_not_rejected": bad_invalid,
                         "seconds": round(time.time() - t0, 1)}
    out = pathlib.Path(ns.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("SWEEP_SUMMARY " + json.dumps(report["summary"]), flush=True)


if __name__ == "__main__":
    main()
