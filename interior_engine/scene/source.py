"""Pure-Python scene source and deterministic measured metadata cache (never imports bpy)."""
import json, hashlib, pathlib

from interior_engine.space.layout import derive

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_CACHE = ROOT / "output" / "cache" / "items"
TEST_FIXTURES = ROOT / "tests" / "fixtures" / "item_metadata"


def load_scene(path):
    src = pathlib.Path(path)
    if not src.is_absolute():
        src = ROOT / src
    scene = json.loads(src.read_text(encoding="utf-8-sig"))
    if isinstance(scene["space"], dict) and "ref" in scene["space"]:
        ref = scene["space"]["ref"].replace("\\", "/")
        if not ref.startswith("cases/spaces/") or ".." in pathlib.PurePosixPath(ref).parts:
            raise ValueError("Space ref outside allowlisted cases/spaces")
        params = json.loads((ROOT / ref).read_text(encoding="utf-8"))
    else:
        params = scene["space"]
    return scene, params, derive(params)


def metadata_key(family, form, params):
    raw = json.dumps({"family": family, "form": form, "params": params},
                     sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def normalize_record(record):
    return {"bbox_cm": record["bbox_cm"], "metadata": record["metadata"],
            "actual_params": record.get("actual_params", {}),
            "family": record["family"], "form": record["form"]}


def _directories(cache_dirs=None):
    if isinstance(cache_dirs, (str, pathlib.Path)):
        cache_dirs = [cache_dirs]
    # Caller overrides first, stable shared cache second, version-controlled fixtures last.
    candidates = list(cache_dirs or []) + [DEFAULT_CACHE, TEST_FIXTURES]
    return [pathlib.Path(d) for d in candidates]


def cached_models(scene, cache_dirs=None):
    """Return (measured_models, None) or (partial_models, MEASUREMENT_REQUIRED).

    Missing item identifiers and full requested specs are returned together so the
    caller may generate exact metadata in Blender, without estimating dimensions.
    """
    catalog = {}
    for directory in _directories(cache_dirs):
        if not directory.is_dir():
            continue
        for item_file in sorted(directory.glob("*/item.json")):
            try:
                j = json.loads(item_file.read_text(encoding="utf-8-sig"))
                key = (j["family"], j["form"],
                       json.dumps(j.get("actual_params", {}), sort_keys=True))
                # Earlier configured directories take precedence.
                if key not in catalog:
                    catalog[key] = normalize_record(j)
            except (OSError, ValueError, KeyError):
                continue
    models = {}
    missing = []
    for item in scene.get("items", []):
        requested = item.get("params", {})
        matches = [v for (family, form, _), v in catalog.items()
                   if family == item["family"] and form == item["form"]
                   and all(v["actual_params"].get(key) == val for key, val in requested.items())]
        if matches:
            models[item["id"]] = matches[0]
        else:
            missing.append({"id": item["id"], "family": item["family"],
                            "form": item["form"], "params": requested})
    issue = None
    if missing:
        issue = {"code": "MEASUREMENT_REQUIRED",
                 "message": "Exact Blender item metadata required",
                 "item_ids": [x["id"] for x in missing],
                 "missing": missing,
                 "suggestion": "Generate these forms/params with Blender then update metadata cache"}
    return models, issue


def record_cache(record, folder=DEFAULT_CACHE):
    actual = record["actual_params"]
    directory = pathlib.Path(folder) / (
        record["family"] + "_" + record["form"] + "_" +
        metadata_key(record["family"], record["form"], actual))
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "item.json").write_text(
        json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")
    return directory
