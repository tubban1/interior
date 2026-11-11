"""Blender-only, deterministic catalog candidate plan generator.

Produces offline variation jobs from the authoritative parametric registry.
These are parameter variants, NOT new manually designed families/forms.
"""
import bpy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from interior_engine.catalog import registry  # noqa: E402


def token(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def variations(spec):
    fields = spec["params"]
    numerical = []
    for key, desc in fields.items():
        if desc.get("type") not in ("number", "integer"):
            continue
        if any(bad in key for bad in ("roughness", "metallic", "random", "seed")):
            continue
        if "minimum" not in desc or "maximum" not in desc:
            continue
        default, lo, hi = desc["default"], desc["minimum"], desc["maximum"]
        if default <= 0 or hi - lo < 0.001:
            continue
        priority = (
            0 if key in ("width", "diameter", "length", "depth") else
            1 if key in ("height", "back_height", "seat_height") else
            2
        )
        numerical.append((priority, key, desc))
    numerical.sort()
    if not numerical:
        return [{}]
    _priority, name, desc = numerical[0]
    default = desc["default"]
    lo, hi = desc["minimum"], desc["maximum"]
    result = []
    for factor in (0.85, 1.15):
        value = min(hi, max(lo, default * factor))
        if desc["type"] == "integer":
            value = int(round(value))
        else:
            value = round(value, 3)
        if value != default:
            result.append({name: value})
    return result or [{}]


def make_plan():
    jobs = []
    for spec in sorted(registry.list_items(), key=lambda item: (item["family"], item["form"])):
        family, form = spec["family"], spec["form"]
        for params in variations(spec):
            # Variation identity is content-addressed and independent of execution host.
            payload = {"family": family, "form": form, "params": params}
            digest = hashlib.sha256(token(payload).encode()).hexdigest()
            host = "mac" if int(digest[-2:], 16) % 2 == 0 else "windows"
            part = (family + "-" + form).replace("_", "-").lower()
            job_id = ("night-" + part[:28] + "-" + digest[:10]).strip("-")
            jobs.append({"id": job_id, "host": host, **payload,
                         "kind": "parameter_variation", "sha256": digest})
    jobs.sort(key=lambda job: job["id"])
    assert len({job["id"] for job in jobs}) == len(jobs)
    plan = {"schema_version": 1, "strategy": "bounded-parameter-variations-v1",
            "note": "Generates new parameter variants, not new geometry families; requires QA",
            "jobs": jobs}
    return plan


if __name__ == "__main__":
    import argparse
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    plan = make_plan()
    dst = Path(args.output)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("NIGHT_PLAN", json.dumps({"jobs": len(plan["jobs"]),
        "mac": sum(x["host"] == "mac" for x in plan["jobs"]),
        "windows": sum(x["host"] == "windows" for x in plan["jobs"])}), flush=True)
