"""QA34 (Claude) parameter/geometry probe for candle/tealight, curtain/straight, floor_mat/door.

Blender 5.2.3 -b -t 1 under the shared factory lock:
  blender -b -t 1 --factory-startup --python tests/blender_qa34_claude_probe.py -- OUT_DIR

Per form: default, each numeric parameter at min / mid / max (others default), all-min, all-max and
every enum value. Each case must generate, keep every component_rules reference as a real part and
give a finite positive bbox. Form checks:
- candle/tealight: the votive (glass and ceramic) has no corner normal opposed to its face after
  modifiers (the 0.29 mm fold regression), at every holder size probed.
- curtain/straight: both panels carry the authored fabric UV layer after Solidify is applied.
- floor_mat/door: the measured bbox equals width x depth.
Invalid input (unknown key, NaN, +/-inf, bool, wrong type, bad enum) must raise TypeError/ValueError.
Writes OUT_DIR/claude_parameter_tests.json and prints QA34_CLAUDE_PROBE_OK / _FAIL.
"""
import json
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from interior_engine.catalog.registry import generate, get, normalize  # noqa: E402

FORMS = [("candle", "tealight"), ("curtain", "straight"), ("floor_mat", "door")]


def cases(spec):
    ps = spec["params"]
    yield "default", {}
    nums = {k: d for k, d in ps.items() if d["type"] in ("number", "integer") and "minimum" in d}
    for k, d in nums.items():
        lo, hi = d["minimum"], d["maximum"]
        mid = (lo + hi) / 2
        if d["type"] == "integer":
            mid = int(round(mid))
        for tag, v in (("min", lo), ("mid", mid), ("max", hi)):
            yield "%s=%s" % (k, tag), {k: v}
    yield "all_min", {k: d["minimum"] for k, d in nums.items()}
    yield "all_max", {k: d["maximum"] for k, d in nums.items()}
    for k, d in ps.items():
        for v in d.get("enum", []):
            if v != d.get("default"):
                yield "%s=%s" % (k, v), {k: v}


def bad_inputs(spec):
    yield {"__unknown__": 1}
    for k, d in spec["params"].items():
        if d["type"] in ("number", "integer"):
            for v in (float("nan"), float("inf"), float("-inf"), True, "3"):
                yield {k: v}
        elif "enum" in d:
            yield {k: "__bad__"}
            yield {k: 3}


def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    return ob.evaluated_get(dg)


def opposed_corners(ob):
    ev = evaluated(ob)
    me = ev.to_mesh()
    try:
        return sum(1 for poly in me.polygons for li in poly.loop_indices
                   if me.corner_normals[li].vector.dot(poly.normal) < 0)
    finally:
        ev.to_mesh_clear()


def form_checks(family, root, record, params):
    parts = {o.name.split("__")[-1]: o for o in root.children_recursive}
    out = {}
    if family == "candle":
        if "votive" in parts:
            out["votive_opposed_corners"] = opposed_corners(parts["votive"])
            out["ok"] = out["votive_opposed_corners"] == 0
    elif family == "curtain":
        # pair -> panel_left / panel_right; single_left / single_right -> panel
        panels = [o for n, o in parts.items() if (n == "panel" or n.startswith("panel_")) and not n.endswith("_hem")]
        uv = {}
        for o in panels:
            ev = evaluated(o)
            me = ev.to_mesh()
            uv[o.name.split("__")[-1]] = "authored_m" in me.uv_layers
            ev.to_mesh_clear()
        out["panels_with_authored_uv"] = uv
        out["ok"] = bool(panels) and all(uv.values())
    elif family == "floor_mat":
        size = record["bbox_cm"]["size"]
        a = record["actual_params"]
        out["bbox_matches_wd"] = abs(size[0] - a["width"]) < .05 and abs(size[1] - a["depth"]) < .05
        out["ok"] = out["bbox_matches_wd"]
    return out


def main():
    out = Path(sys.argv[sys.argv.index("--") + 1])
    report = {"blender": bpy.app.version_string, "forms": []}
    all_ok = True
    for family, form in FORMS:
        spec = get(family, form)
        rows = []
        for label, params in cases(spec):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            row = {"case": label, "params": params}
            try:
                root, record = generate(family, form, params)
                bpy.context.view_layer.update()
                names = {o.name.split("__")[-1] for o in root.children_recursive}
                rules = (record.get("metadata") or {}).get("component_rules") or {}
                refs = {x for v in rules.values() if isinstance(v, list) for x in v if isinstance(x, str)}
                size = record["bbox_cm"]["size"]
                row.update(bbox_cm=[round(v, 3) for v in size], parts=len(names),
                           missing_component_refs=sorted(refs - names), clamps=record.get("clamps", []))
                row["checks"] = form_checks(family, root, record, params)
                row["ok"] = (all(math.isfinite(v) and v > 0 for v in size) and not row["missing_component_refs"]
                             and row["checks"].get("ok", True))
            except Exception as exc:  # noqa: BLE001 - every failure is evidence
                row.update(ok=False, error="%s: %s" % (type(exc).__name__, exc))
            all_ok &= row["ok"]
            rows.append(row)
        rejected = []
        for params in bad_inputs(spec):
            try:
                normalize(spec, params)
                rejected.append({"params": repr(params), "rejected": False})
            except (TypeError, ValueError):
                rejected.append({"params": repr(params), "rejected": True})
        all_ok &= all(r["rejected"] for r in rejected)
        report["forms"].append({"family": family, "form": form, "cases": rows,
                                "valid_ok": sum(r["ok"] for r in rows), "valid_total": len(rows),
                                "invalid_rejected": sum(r["rejected"] for r in rejected),
                                "invalid_total": len(rejected), "invalid": rejected})
    report["passed"] = all_ok
    out.mkdir(parents=True, exist_ok=True)
    (out / "claude_parameter_tests.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(("QA34_CLAUDE_PROBE_OK " if all_ok else "QA34_CLAUDE_PROBE_FAIL ") + json.dumps(
        {f["family"]: [f["valid_ok"], f["valid_total"], f["invalid_rejected"], f["invalid_total"]] for f in report["forms"]}),
        flush=True)


if __name__ == "__main__":
    main()
