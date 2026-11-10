"""Deterministic catalog index, run only with Blender -b -t 1 --python tools/build_catalog_index.py -- --dest output/mcp/catalog_index.json."""
import argparse
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bpy
from interior_engine.catalog import registry


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default="output/mcp/catalog_index.json")
    opts = ap.parse_args(argv)
    dest = pathlib.Path(opts.dest)
    if not dest.is_absolute():
        dest = ROOT / dest
    allowed = (ROOT / "output" / "mcp").resolve()
    if not dest.resolve().is_relative_to(allowed):
        raise ValueError("Catalog index destination must be output/mcp/")
    start = time.monotonic()
    entries = []
    for spec in registry.list_items():
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete(use_global=False)
        family, form = spec["family"], spec["form"]
        record = registry.generate(family, form, {}, instance_id="catalog_measure")[1]
        dims = {k: {"minimum": v.get("minimum"), "maximum": v.get("maximum"), "default": v["default"], "unit": v.get("unit", "unitless")} for k, v in spec["params"].items() if v["type"] in ("number", "integer")}
        entries.append({"family": family, "form": form, "params": spec["params"],
                        "metadata": record["metadata"], "bbox_cm": record["bbox_cm"],
                        "default_params": record["actual_params"],
                        "mount": record["metadata"].get("mount", "floor"),
                        "support_surfaces": record["metadata"].get("support_surfaces", []),
                        "dimension_parameters": dims,
                        "layout_rules": spec["layout_rules"]})
        print("INDEX_PROGRESS", len(entries), family, form, flush=True)
    index = {"version": "1.0", "count": len(entries), "families": sorted({e["family"] for e in entries}),
             "items": entries}
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(index, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    dest.write_text(data, encoding="utf-8")
    import hashlib
    print("INDEX_RESULT", json.dumps({"path": str(dest), "count": len(entries),
                                       "sha256": hashlib.sha256(data.encode("utf-8")).hexdigest(),
                                       "elapsed_s": round(time.monotonic() - start, 3)}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
