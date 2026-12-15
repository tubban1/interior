"""V3 stage-2 parameter evidence for the group-04 candidates (INT-B-101..300). Blender only, no export.

  blender -b -t 1 --factory-startup --python tools/component_factory/group04_param_effects.py -- \
      --out-dir DIR [--start 101 --end 300]

Per Form (taskbook V3, stage 2): default, every numeric min/max, four intermediate values per numeric
parameter, every enum value, two coupled probes, invalid inputs, four orientations and same-input
determinism. A dimension parameter must move the measured mesh bbox to the requested size within
max(1 cm, 2%); every other parameter must change geometry, materials or the generated layout
metadata (clearance reservations) in at least one probe; the kind of effect is recorded per parameter.
Fail closed: a probe the recipe rejects inside its declared range is a contract defect, not a pass.
Writes DIR/INT-B-<n>/parameter_effect_tests.json. Does not sign visual QA or release.
"""
from __future__ import annotations
import argparse, hashlib, json, math, pathlib, sys, time

BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from interior_engine.catalog import registry  # noqa: E402
from interior_engine.catalog.group04_candidate import runtime  # noqa: E402

AXES = ("width_cm", "depth_cm", "height_cm")
MIDS = (0.2, 0.4, 0.6, 0.8)


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def measure(ob):
    """World bbox (cm), geometry hash and material signature of everything under the item root."""
    low = np.full(3, np.inf); high = -low; g = hashlib.sha256(); mats = set()
    for o in sorted(ob.children_recursive, key=lambda x: x.name):
        if o.type != "MESH":
            continue
        arr = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", arr)
        m = np.array(o.matrix_world); v = arr.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        low = np.minimum(low, v.min(0)); high = np.maximum(high, v.max(0))
        g.update(o.name.split(".")[0].encode()); g.update(np.round(v * 1e5).astype(np.int64).tobytes())
        for s in o.material_slots:
            if s.material:
                col = tuple(round(c, 4) for c in s.material.diffuse_color)
                mats.add((o.name, s.material.name, col))
    ms = hashlib.sha256(json.dumps(sorted(mats)).encode()).hexdigest()
    return [round(float(x) * 100, 4) for x in (high - low)], g.hexdigest(), ms


def probe(family, form, params, yaw=0.0):
    clear_scene()
    ob, record = registry.generate(family, form, params)
    if yaw:
        ob.rotation_euler[2] = math.radians(yaw)
    bpy.context.view_layer.update()
    size, geo, mat = measure(ob)
    if not all(math.isfinite(v) and v > 0 for v in size):
        raise AssertionError("nonpositive bbox %s" % size)
    meta = {k: v for k, v in record["metadata"].items() if k != "bbox_cm"}
    return {"bbox_cm": size, "geometry": geo, "materials": mat, "actual_params": record["actual_params"],
            "metadata": hashlib.sha256(json.dumps(meta, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
            "clearance_cm": meta.get("clearance_cm"), "clamps": record["clamps"]}


def invalid_cases(spec):
    yield "unknown_key", {"__no_such_param__": 1}
    for k, d in spec["params"].items():
        if d["type"] in ("number", "integer"):
            for label, v in (("nan", float("nan")), ("inf", float("inf")), ("string", "12"), ("bool", True)):
                yield f"{k}={label}", {k: v}
            if d["type"] == "integer":
                yield f"{k}=float", {k: float(d["default"]) + .5}
        else:
            yield f"{k}=int", {k: 3}
            if "enum" in d:
                yield f"{k}=bad_enum", {k: "__not_a_choice__"}


def mid(d, f):
    v = d["minimum"] + f * (d["maximum"] - d["minimum"])
    return int(round(v)) if d["type"] == "integer" else round(v, 4)


def run_item(n):
    entry = runtime.definition(n); c = entry["contract"]; fam, form = c["family"], c["form"]
    spec = registry.get(fam, form); P = spec["params"]
    out = {"task_id": f"INT-B-{n}", "family": fam, "form": form, "blender": bpy.app.version_string,
           "tolerance": "max(1 cm, 2%)", "cases": [], "invalid_input_cases": [], "orientation_cases": [],
           "failures": []}
    base = probe(fam, form, {}); out["default"] = base
    again = probe(fam, form, {})
    out["determinism"] = {"same_geometry": again["geometry"] == base["geometry"],
                          "same_materials": again["materials"] == base["materials"]}
    if not all(out["determinism"].values()):
        out["failures"].append("non-deterministic default build")
    for i, k in enumerate(AXES):
        if k in P and abs(base["bbox_cm"][i] - P[k]["default"]) > max(1.0, .02 * P[k]["default"]):
            out["failures"].append(f"default {k} measured {base['bbox_cm'][i]} != {P[k]['default']}")
    effect = {k: False for k in P}

    def case(label, params, keys):
        rec = {"case": label, "params": params}
        try:
            r = probe(fam, form, params)
        except Exception as exc:  # recipe rejected an in-range input
            rec.update(ok=False, error=f"{type(exc).__name__}: {exc}")
            out["failures"].append(f"{label}: in-range input rejected ({type(exc).__name__}: {exc})")
            out["cases"].append(rec); return
        rec.update(bbox_cm=r["bbox_cm"], geometry_changed=r["geometry"] != base["geometry"],
                   materials_changed=r["materials"] != base["materials"],
                   layout_metadata_changed=r["metadata"] != base["metadata"], ok=True)
        want = dict(r["actual_params"])
        for i, k in enumerate(AXES):
            if k in keys and abs(r["bbox_cm"][i] - want[k]) > max(1.0, .02 * want[k]):
                rec["ok"] = False
                out["failures"].append(f"{label}: {k} requested {want[k]} measured {r['bbox_cm'][i]}")
        if len(keys) == 1:
            kind = "geometry" if rec["geometry_changed"] else "materials" if rec["materials_changed"] else \
                "layout_metadata" if rec["layout_metadata_changed"] else None
            if kind and effect[keys[0]] != "geometry":
                effect[keys[0]] = kind
        out["cases"].append(rec)

    nums = {k: d for k, d in P.items() if d["type"] in ("number", "integer")}
    for k, d in nums.items():
        seen = {d["default"]}
        for label, v in [("min", d["minimum"]), ("max", d["maximum"])] + [(f"mid{int(f*100)}", mid(d, f)) for f in MIDS]:
            if v in seen or ("enum" in d and v not in d["enum"]):
                continue
            seen.add(v); case(f"{k}={label}", {k: v}, [k])
    for k, d in P.items():
        for v in d.get("enum", []):
            if v != d["default"]:
                case(f"{k}={v}", {k: v}, [k])
    dims = [k for k in AXES if k in nums]
    if len(dims) >= 2:
        a, b = dims[0], dims[-1]
        case("linked:%s=min+%s=max" % (a, b), {a: nums[a]["minimum"], b: nums[b]["maximum"]}, [a, b])
        case("linked:%s=max+%s=min" % (a, b), {a: nums[a]["maximum"], b: nums[b]["minimum"]}, [a, b])
    for k, hit in effect.items():
        if not hit:
            out["failures"].append(f"{k}: no probe changed geometry, materials or layout metadata")
    out["parameter_has_effect"] = effect
    for label, params in invalid_cases(spec):
        try:
            registry.normalize(spec, params)
            out["invalid_input_cases"].append({"case": label, "ok": False, "error": "accepted"})
            out["failures"].append(f"invalid input accepted: {label}")
        except (TypeError, ValueError) as exc:
            out["invalid_input_cases"].append({"case": label, "ok": True, "rejected": type(exc).__name__})
    w, d_, h = base["bbox_cm"]
    for yaw in (0, 90, 180, 270):
        r = probe(fam, form, {}, yaw)
        exp = [w, d_, h] if yaw % 180 == 0 else [d_, w, h]
        ok = all(abs(x - y) < .05 for x, y in zip(r["bbox_cm"], exp))
        out["orientation_cases"].append({"yaw_deg": yaw, "bbox_cm": r["bbox_cm"], "ok": ok})
        if not ok:
            out["failures"].append(f"orientation {yaw}: bbox {r['bbox_cm']} != {exp}")
    out["overall"] = "PASS" if not out["failures"] else "FAIL"
    out["scope"] = "Registry/Blender generation evidence only; not MCP, visual or release evidence."
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True); ap.add_argument("--start", type=int, default=101)
    ap.add_argument("--end", type=int, default=300)
    ns = ap.parse_args(argv); root = pathlib.Path(ns.out_dir); summary = []
    for n in range(ns.start, ns.end + 1):
        t = time.time()
        try:
            res = run_item(n)
        except Exception as exc:  # noqa: BLE001 - keep the cause, never a silent pass
            res = {"task_id": f"INT-B-{n}", "overall": "FAIL", "cases": [], "invalid_input_cases": [],
                   "failures": [f"harness error {type(exc).__name__}: {exc}"]}
        d = root / f"INT-B-{n}"; d.mkdir(parents=True, exist_ok=True)
        (d / "parameter_effect_tests.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        summary.append({"task_id": res["task_id"], "overall": res["overall"], "cases": len(res["cases"]),
                        "failures": res["failures"], "seconds": round(time.time() - t, 1)})
        print("EFFECTS", res["task_id"], res["overall"], len(res["failures"]), flush=True)
        (root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
