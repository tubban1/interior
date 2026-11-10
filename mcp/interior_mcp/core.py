"""Disk-backed, Python-only Interior scene service. All external dimensions are cm."""
import copy
import hashlib
import json
import os
import pathlib
import re
import subprocess
import time
from contextlib import contextmanager

from interior_engine.space.layout import derive
from interior_engine.solver.relations import resolve, dependencies
from interior_engine.validate.scene_checks import validate as scene_validate

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = pathlib.Path(os.environ.get("INTERIOR_MCP_DATA_ROOT", str(ROOT / "output" / "mcp"))).resolve()
BLENDER = pathlib.Path(os.environ.get(
    "INTERIOR_BLENDER", r"C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe"
))
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$")
_DISALLOWED = {"x", "y", "z", "xyz", "position", "position_cm", "rotation_deg", "euler", "coordinates"}


class Problem(Exception):
    def __init__(self, code, message, suggestion="Check tool arguments", reference=None, item_ids=()):
        super().__init__(message)
        self.issue = {"code": code, "message": message, "suggestion": suggestion,
                      "reference": reference, "item_ids": list(item_ids), "level": "error"}


def failure(ex):
    if isinstance(ex, Problem):
        return {"ok": False, "error": ex.issue}
    return {"ok": False, "error": {"code": "INTERNAL_ERROR", "message": str(ex),
                                  "suggestion": "Inspect server log or report issue",
                                  "reference": None, "item_ids": [], "level": "error"}}


def _id(value):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise Problem("INVALID_ID", "Expected safe ASCII identifier (1-80 chars)", reference="id")
    return value


def _no_coordinates(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in _DISALLOWED:
                raise Problem("RAW_COORDINATES_FORBIDDEN", "Use wall/zone/item relations; do not send XYZ or Euler coordinates", reference=key)
            _no_coordinates(value)
    elif isinstance(node, list):
        for v in node:
            _no_coordinates(v)


def _json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def _read(path):
    if not path.is_file():
        raise Problem("NOT_FOUND", "Missing file: " + path.name, "Create the resource first", reference=str(path))
    return json.loads(path.read_text(encoding="utf-8-sig"))


@contextmanager
def blender_lock():
    """Cross-process exclusive lock; does not kill foreign Blender sessions."""
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / ".blender.lock"
    stream = open(path, "a+b")
    try:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            if stream.tell() == 0:
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise Problem("BLENDER_BUSY", "An Interior MCP Blender task is already running", "Retry later")
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Problem("BLENDER_BUSY", "An Interior MCP Blender task is already running")
        yield
    finally:
        try:
            if os.name == "nt":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        finally:
            stream.close()


class Interior:
    def __init__(self):
        self.data = DATA
        self.catalog_path = self.data / "catalog_index.json"

    def _catalog(self):
        if not self.catalog_path.is_file():
            raise Problem("CATALOG_INDEX_MISSING", "catalog_index.json has not been built",
                          "Run Blender -b -t 1 --python tools/build_catalog_index.py -- --dest output/mcp/catalog_index.json")
        return _read(self.catalog_path)

    def _entry(self, family, form):
        for item in self._catalog()["items"]:
            if item["family"] == family and item["form"] == form:
                return item
        raise Problem("UNKNOWN_FORM", "Unknown family/form: " + str(family) + "/" + str(form),
                      "Call get_catalog to list available forms", reference="family/form")

    def get_catalog(self):
        index = self._catalog()
        return {"ok": True, "count": index["count"], "families": index["families"], "items": index["items"]}

    def get_item_schema(self, family, form):
        return {"ok": True, "item": self._entry(family, form)}

    def _params(self, entry, params):
        if not isinstance(params, dict):
            raise Problem("INVALID_PARAMS", "params must be an object", reference="params")
        _no_coordinates(params)
        descriptors = entry["params"]
        unknown = set(params) - set(descriptors)
        if unknown:
            raise Problem("UNKNOWN_PARAMETER", "Unsupported item parameter(s): " + ", ".join(sorted(unknown)),
                          "Use get_item_schema", reference="params")
        actual = {}
        for name, desc in descriptors.items():
            value = params.get(name, desc["default"])
            typ = desc["type"]
            if typ == "number":
                valid = isinstance(value, (int, float)) and not isinstance(value, bool)
            elif typ == "integer":
                valid = isinstance(value, int) and not isinstance(value, bool)
            elif typ == "boolean":
                valid = isinstance(value, bool)
            else:
                valid = isinstance(value, str)
            if not valid:
                raise Problem("INVALID_TYPE", name + " must be " + typ, reference=name)
            if typ in ("number", "integer") and (
                value < desc.get("minimum", float("-inf")) or value > desc.get("maximum", float("inf"))):
                raise Problem("PARAM_OUT_OF_RANGE", name + " is outside declared range",
                              "Use the minimum/maximum from get_item_schema", reference=name)
            if "enum" in desc and value not in desc["enum"]:
                raise Problem("INVALID_ENUM", name + " is not an allowed choice",
                              "Choose one of " + ", ".join(map(str, desc["enum"])), reference=name)
            actual[name] = value
        return actual

    def _run_blender(self, script, cli_args, label, timeout_s=180):
        if not BLENDER.is_file():
            raise Problem("BLENDER_MISSING", "Configured Blender executable not found", reference=str(BLENDER))
        logs = self.data / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        safe_label = re.sub(r"[^A-Za-z0-9_-]", "_", label)
        log = logs / (safe_label + ".log")
        cmd = [str(BLENDER), "-b", "-t", "1", "--python", str(ROOT / script), "--"] + list(map(str, cli_args))
        with blender_lock(), log.open("w", encoding="utf-8") as stream:
            stream.write("COMMAND: " + subprocess.list2cmdline(cmd) + "\n")
            stream.flush()
            start = time.monotonic()
            process = subprocess.Popen(cmd, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, shell=False)
            try:
                rc = process.wait(timeout=timeout_s)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise Problem("BLENDER_TIMEOUT", "Blender exceeded " + str(timeout_s) + " seconds",
                              "See logged command progress", reference=str(log))
            if rc != 0:
                raise Problem("BLENDER_FAILED", "Blender CLI exited with code " + str(rc),
                              "Inspect progress log", reference=str(log))
            return {"log": str(log), "elapsed_s": round(time.monotonic() - start, 3)}

    def _model(self, item):
        entry = self._entry(item["family"], item["form"])
        full = self._params(entry, item.get("params", {}))
        # The default catalog bbox is measured in Blender. Changed numeric dimensions
        # require a separate measured item cache; never silently invent a new bbox.
        changed_size = [key for key, value in full.items()
                        if entry["params"][key]["type"] in ("number", "integer")
                        and value != entry["default_params"][key]]
        if changed_size:
            raise Problem("MEASUREMENT_REQUIRED",
                          "Changed numeric parameters need a measured Blender bbox: " + ", ".join(changed_size),
                          "Call preview_item first; dynamic bbox solver integration is a follow-up",
                          reference="params", item_ids=[item["id"]])
        return {"bbox_cm": entry["bbox_cm"], "metadata": entry["metadata"],
                "actual_params": full, "family": item["family"], "form": item["form"]}

    def preview_item(self, family, form, params=None):
        params = params or {}
        entry = self._entry(family, form)
        actual = self._params(entry, params)
        request = {"family": family, "form": form, "params": actual}
        tag = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()[:16]
        request_file = self.data / "requests" / (tag + ".json")
        _json(request_file, request)
        info = self._run_blender("tools/item_cli.py",
                                 ["--request-file", str(request_file), "--dest", str(self.data / "items")],
                                 "item_" + tag)
        items = sorted((self.data / "items").glob(f"{family}_{form}_*/item.json"))
        matches = []
        for item in items:
            record = _read(item)
            if record.get("actual_params") == actual:
                matches.append((item, record))
        if not matches:
            raise Problem("ITEM_OUTPUT_MISSING", "item_cli reported success but produced no matching item metadata")
        item_path, record = matches[-1]
        return {"ok": True, "directory": str(item_path.parent),
                "image": str(item_path.parent / "preview.png"),
                "glb": str(item_path.parent / "item.glb"),
                "bbox_cm": record["bbox_cm"], **info}

    def _space_file(self, sid):
        return self.data / "spaces" / _id(sid) / "space.json"

    def _space(self, params):
        _no_coordinates(params)
        if not isinstance(params, dict):
            raise Problem("INVALID_SPACE", "Space params must be a JSON object")
        result = derive(params)
        if not result["validation"]["ok"]:
            errors = result["validation"]["errors"]
            raise Problem(errors[0]["code"], errors[0]["message"], errors[0]["suggestion"],
                          errors[0].get("reference"))
        return result

    def create_space(self, params):
        result = self._space(params)
        sid = _id(params["id"])
        path = self._space_file(sid)
        if path.exists():
            raise Problem("SPACE_EXISTS", "space_id already exists", reference=sid)
        _json(path, params)
        return {"ok": True, "space_id": sid, "space": result, "path": str(path)}

    def edit_space(self, space_id, changes):
        file = self._space_file(space_id)
        data = _read(file)
        if not isinstance(changes, dict):
            raise Problem("INVALID_CHANGES", "changes must be an object")
        _no_coordinates(changes)
        def merge(dst, patch):
            for k, value in patch.items():
                if isinstance(value, dict) and isinstance(dst.get(k), dict):
                    merge(dst[k], value)
                else:
                    dst[k] = copy.deepcopy(value)
        merge(data, changes)
        if data.get("id") != space_id:
            raise Problem("IMMUTABLE_ID", "Cannot rename space via edit_space")
        result = self._space(data)
        _json(file, data)
        return {"ok": True, "space_id": space_id, "space": result}

    def _scene_dir(self, sid):
        return self.data / "scenes" / _id(sid)

    def _load_scene(self, sid):
        folder = self._scene_dir(sid)
        return _read(folder / "scene.json")

    def _calculate(self, scene):
        _no_coordinates(scene)
        if not isinstance(scene.get("items"), list):
            raise Problem("INVALID_ITEMS", "items must be a list")
        if len(scene["items"]) != len(set(it.get("id") for it in scene["items"])):
            raise Problem("DUPLICATE_ID", "Item IDs must be distinct")
        for item in scene["items"]:
            _id(item["id"])
            if not isinstance(item.get("place"), dict) or not item["place"]:
                raise Problem("MISSING_ANCHOR", "Each item requires a relational place", reference=item["id"])
            if len(set(item["place"]) & {"wall", "walls", "zone", "relative_to", "around", "on", "attach_to"}) != 1:
                raise Problem("AMBIGUOUS_ANCHOR", "Exactly one primary anchor must be supplied", reference=item["id"])
        if isinstance(scene["space"], str):
            params = _read(self._space_file(scene["space"]))
        elif isinstance(scene["space"], dict):
            params = scene["space"]
        else:
            raise Problem("INVALID_SPACE", "space must be a space_id or Space params")
        layout = self._space(params)
        models = {item["id"]: self._model(item) for item in scene["items"]}
        solution = resolve(scene, layout, models)
        checks = scene_validate(scene, layout, solution, models)
        return layout, solution, checks

    def _commit(self, scene, prior=None, changed=None):
        sid = _id(scene["id"])
        layout, solved, checks = self._calculate(scene)
        if prior is not None and changed != "__undo_all__":
            old = _read(self._scene_dir(sid) / "solution.json")
            before = {x["id"]: x for x in old["items"]}
            after = {x["id"]: x for x in solved["items"]}
            moved = []
            for iid in before.keys() & after.keys():
                if iid == changed:
                    continue
                for attr in ("position_cm", "rotation_deg", "params"):
                    if before[iid][attr] != after[iid][attr]:
                        moved.append({"id": iid, "field": attr, "before": before[iid][attr], "after": after[iid][attr]})
            if moved:
                raise Problem("UNEXPECTED_ITEM_MOVE", "Non-target item state changed during single-item edit",
                              "Avoid dependencies on resized items or change scene intentionally",
                              reference=moved)
            if not checks["ok"] and (prior.get("checks", {}).get("errors") != checks["errors"]):
                # Refuse new collisions, but allow an existing warning to persist.
                prev = {json.dumps(e, sort_keys=True) for e in prior.get("checks", {}).get("errors", [])}
                introduced = [e for e in checks["errors"] if json.dumps(e, sort_keys=True) not in prev]
                if introduced:
                    e = introduced[0]
                    raise Problem(e["code"], e["message"], e.get("suggestion", "Resolve collision"),
                                  e.get("reference"), e.get("item_ids", []))
        folder = self._scene_dir(sid)
        version = 1 if prior is None else prior["version"] + 1
        scene = copy.deepcopy(scene)
        scene["version"] = "1.0"
        _json(folder / "scene.json", scene)
        _json(folder / "solution.json", solved)
        _json(folder / "validation.json", checks)
        _json(folder / "history" / f"v{version:04d}.json",
              {"version": version, "scene": scene, "solution": solved, "validation": checks})
        _json(folder / "state.json", {"version": version, "scene_id": sid})
        moved_ids = []  # A5 intentionally rejects any incidental movement.
        return {"ok": checks["ok"], "scene_id": sid, "version": version, "space": layout,
                "items": solved["items"], "validation": checks,
                "changed_item_id": changed, "moved_item_ids": moved_ids}

    def create_scene(self, space, items, intent=None, scene_id=None):
        sid = _id(scene_id or ("scene_" + hashlib.sha256(
            json.dumps({"space": space, "items": items, "intent": intent or {}}, sort_keys=True).encode()).hexdigest()[:12]))
        if (self._scene_dir(sid) / "scene.json").exists():
            raise Problem("SCENE_EXISTS", "scene_id exists; use get_scene/edit_item instead", reference=sid)
        scene = {"version": "1.0", "id": sid, "space": space,
                 "items": copy.deepcopy(items), "intent": copy.deepcopy(intent or {})}
        return self._commit(scene)

    def _prior(self, sid):
        folder = self._scene_dir(sid)
        return {"scene": self._load_scene(sid),
                "checks": _read(folder / "validation.json"),
                "version": _read(folder / "state.json")["version"]}

    def add_item(self, scene_id, item):
        prior = self._prior(scene_id)
        _id(item["id"])
        if any(it["id"] == item["id"] for it in prior["scene"]["items"]):
            raise Problem("ITEM_EXISTS", "Duplicate item ID", reference=item["id"])
        scene = copy.deepcopy(prior["scene"])
        scene["items"].append(copy.deepcopy(item))
        return self._commit(scene, prior=prior, changed=item["id"])

    def edit_item(self, scene_id, item_id, changes):
        prior = self._prior(scene_id)
        scene = copy.deepcopy(prior["scene"])
        item = next((it for it in scene["items"] if it["id"] == item_id), None)
        if item is None:
            raise Problem("UNKNOWN_ITEM", "Item does not exist", reference=item_id)
        if not isinstance(changes, dict):
            raise Problem("INVALID_CHANGES", "changes must be a dict")
        _no_coordinates(changes)
        if set(changes) - {"params", "place", "rotation", "form", "family"}:
            raise Problem("IMMUTABLE_ITEM_ID", "Only params/place/rotation/form/family are editable")
        for k, value in changes.items():
            if k in ("params", "place") and isinstance(value, dict):
                item.setdefault(k, {}).update(copy.deepcopy(value))
            else:
                item[k] = copy.deepcopy(value)
        return self._commit(scene, prior=prior, changed=item_id)

    def remove_item(self, scene_id, item_id):
        prior = self._prior(scene_id)
        scene = copy.deepcopy(prior["scene"])
        if not any(it["id"] == item_id for it in scene["items"]):
            raise Problem("UNKNOWN_ITEM", "Item does not exist", reference=item_id)
        used_by = [it["id"] for it in scene["items"] if it["id"] != item_id and item_id in dependencies(it)]
        if used_by:
            raise Problem("ITEM_HAS_DEPENDENTS", "Remove or reanchor dependent items first",
                          "Dependent item IDs: " + ", ".join(used_by), reference=item_id, item_ids=used_by)
        scene["items"] = [it for it in scene["items"] if it["id"] != item_id]
        return self._commit(scene, prior=prior, changed=item_id)

    def validate(self, scene_id):
        scene = self._load_scene(scene_id)
        layout, solved, checks = self._calculate(scene)
        return {"ok": checks["ok"], "scene_id": scene_id, "validation": checks,
                "items": solved["items"], "space_validation": layout["validation"]}

    def get_scene(self, scene_id):
        prior = self._prior(scene_id)
        folder = self._scene_dir(scene_id)
        return {"ok": True, "scene_id": scene_id, "version": prior["version"],
                "scene": prior["scene"], "solution": _read(folder / "solution.json"),
                "validation": prior["checks"]}

    def list_scenes(self):
        directory = self.data / "scenes"
        ids = sorted(p.name for p in directory.iterdir() if p.is_dir() and (p / "scene.json").exists()) if directory.exists() else []
        return {"ok": True, "scene_ids": ids}

    def undo(self, scene_id):
        prior = self._prior(scene_id)
        if prior["version"] < 2:
            raise Problem("UNDO_UNAVAILABLE", "No earlier version to restore")
        history = _read(self._scene_dir(scene_id) / "history" / f"v{prior['version'] - 1:04d}.json")
        return self._commit(history["scene"], prior=prior, changed="__undo_all__")

    def _scene_cli_safe(self):
        # Existing CLI unconditionally calls record_cache(...,ROOT/output/task16/items).
        # Strict parallel rules prohibit writing to another task's output. Refuse
        # rather than silently break the contract or import/patch scene_cli internals.
        raise Problem("SCENE_CLI_OUTPUT_CONFLICT",
                      "Current scene_cli.py writes output/task16/items outside task18 ownership",
                      "Shared-file merge must add a --cache-dir or env override before scene preview/export")

    def preview(self, scene_id, views=None, quality="preview"):
        self._load_scene(scene_id)
        self._scene_cli_safe()

    def export(self, scene_id):
        self._load_scene(scene_id)
        self._scene_cli_safe()
