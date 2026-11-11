"""Bpy-free deterministic Interior compiler. The measured GLB manifest is authoritative.

No geometry estimates and no local disk scene state. All external dimensions are cm.
Only exact pre-baked parameter tiers may be referenced.
"""
from __future__ import annotations
import copy
import hashlib
import json
import pathlib
import re
from xml.sax.saxutils import escape as xml_escape

from interior_engine.space.layout import derive
from interior_engine.solver.relations import resolve, dependencies
from interior_engine.validate.scene_checks import validate as check_scene

HERE = pathlib.Path(__file__).resolve().parent
_ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$")
_FORBIDDEN = {"x", "y", "z", "xyz", "position", "position_cm", "rotation_deg", "euler", "coordinates"}
MAX_SCENE_ITEMS = 40

class CloudError(ValueError):
    def __init__(self, code: str, message: str, *, reference=None, available_tiers=None):
        super().__init__(message)
        self.code, self.reference, self.available_tiers = code, reference, available_tiers
    def as_dict(self):
        out = {"code": self.code, "message": str(self)}
        if self.reference is not None:
            out["reference"] = self.reference
        if self.available_tiers is not None:
            out["available_tiers"] = self.available_tiers
        return out

def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def load_data():
    with (HERE / "manifest.json").open("r", encoding="utf-8") as stream:
        manifest = json.load(stream)
    with (HERE / "catalog_index.json").open("r", encoding="utf-8") as stream:
        catalog = json.load(stream)
    if manifest.get("catalog_forms") != catalog.get("count") or manifest.get("catalog_forms") != 72:
        raise RuntimeError("Offline manifest/catalog version mismatch")
    return manifest, catalog

MANIFEST, CATALOG = load_data()
ENTRIES = {(x["family"], x["form"]): x for x in CATALOG["items"]}
TIERS = {}
ASSET_BY_ID = {}
for asset in MANIFEST["assets"]:
    TIERS.setdefault((asset["family"], asset["form"]), []).append(asset)
    ASSET_BY_ID[asset["id"]] = asset

def safe_id(value):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise CloudError("INVALID_ID", "id must be 1-80 safe ASCII characters", reference="id")
    return value

def reject_coordinates(value):
    if isinstance(value, dict):
        for key, val in value.items():
            if key in _FORBIDDEN:
                raise CloudError("RAW_COORDINATES_FORBIDDEN", "Use anchor relationships, not XYZ", reference=key)
            reject_coordinates(val)
    elif isinstance(value, list):
        for sub in value:
            reject_coordinates(sub)

def get_catalog(family=None):
    if family is not None and family not in CATALOG["families"]:
        raise CloudError("UNKNOWN_FAMILY", "No such family", reference=family)
    items = [x for x in CATALOG["items"] if family is None or x["family"] == family]
    return {"count": len(items), "families": CATALOG["families"] if family is None else [family],
            "items": [{"family": x["family"], "form": x["form"],
                       "description": x.get("metadata", {}).get("description", "")[:100],
                       "tier_count": len(TIERS.get((x["family"], x["form"]), []))}
                      for x in items]}

def _entry(family, form):
    try:
        return ENTRIES[(family, form)]
    except KeyError:
        raise CloudError("UNKNOWN_FORM", "Unknown catalog family/form", reference=str(family)+"/"+str(form))

def get_item_schema(family, form):
    entry = _entry(family, form)
    return {"family": family, "form": form, "parameters": entry["params"],
            "available_tiers": [{"asset_id": a["id"], "params": a["params"],
                                 "bbox_cm": a["bbox"], "public_url": a["public_url"]}
                                for a in TIERS[(family, form)]]}

def _validated_params(entry, supplied):
    if supplied is None:
        supplied = {}
    if not isinstance(supplied, dict):
        raise CloudError("INVALID_PARAMS", "params must be an object")
    reject_coordinates(supplied)
    descriptors = entry["params"]
    unknown = set(supplied) - set(descriptors)
    if unknown:
        raise CloudError("UNKNOWN_PARAMETER", "Unknown parameters: " + ", ".join(sorted(unknown)),
                         reference="params")
    actual = {}
    for name, descriptor in descriptors.items():
        value = supplied.get(name, descriptor["default"])
        kind = descriptor["type"]
        ok = (kind == "number" and type(value) in (int, float)) or (
            kind == "integer" and type(value) is int) or (
            kind == "boolean" and type(value) is bool) or (
            kind == "string" and type(value) is str)
        if not ok:
            raise CloudError("INVALID_TYPE", "Invalid type for " + name, reference=name)
        if kind in ("number", "integer") and not (
            descriptor.get("minimum", float("-inf")) <= value <= descriptor.get("maximum", float("inf"))):
            raise CloudError("PARAM_OUT_OF_RANGE", "Outside schema range: " + name, reference=name)
        if "enum" in descriptor and value not in descriptor["enum"]:
            raise CloudError("INVALID_ENUM", "Unavailable enumeration value: " + name, reference=name)
        actual[name] = value
    return actual

def find_asset(family, form, params=None, require_public=True):
    entry = _entry(family, form)
    actual = _validated_params(entry, params)
    tiers = TIERS.get((family, form), [])
    asset = next((a for a in tiers if a["params"] == actual), None)
    if not asset:
        raise CloudError("PARAM_TIER_UNAVAILABLE",
                         "This combination was not pre-generated. Choose an exact tier.",
                         reference=str(family)+"/"+str(form),
                         available_tiers=[{"asset_id": t["id"], "params": t["params"]} for t in tiers])
    if require_public and (not asset.get("public_url") or asset.get("reviewed") is not True):
        raise CloudError("ASSET_NOT_PUBLISHED", "Asset not QA-approved and available on CDN", reference=asset["id"])
    return asset

def get_asset(asset_id):
    asset = ASSET_BY_ID.get(asset_id)
    if not asset:
        raise CloudError("UNKNOWN_ASSET", "Unknown asset ID", reference=asset_id)
    if not asset.get("public_url") or asset.get("reviewed") is not True:
        raise CloudError("ASSET_NOT_PUBLISHED", "Asset not QA-approved and published", reference=asset_id)
    return asset

def make_space(params):
    if not isinstance(params, dict):
        raise CloudError("INVALID_SPACE", "Space must be an object")
    reject_coordinates(params)
    safe_id(params.get("id"))
    layout = derive(params)
    if not layout["validation"]["ok"]:
        issue = layout["validation"]["errors"][0]
        raise CloudError(issue.get("code", "INVALID_SPACE"), issue.get("message", "Space invalid"),
                         reference=issue.get("reference"))
    return layout

def compile_scene(scene):
    if not isinstance(scene, dict):
        raise CloudError("INVALID_SCENE", "Scene must be a JSON object")
    reject_coordinates(scene)
    safe_id(scene.get("id"))
    items = scene.get("items")
    if not isinstance(items, list):
        raise CloudError("INVALID_ITEMS", "Scene items must be an array")
    if len(items) > MAX_SCENE_ITEMS:
        raise CloudError("ITEM_LIMIT", "A scene may contain no more than 40 items")
    if len({x.get("id") for x in items if isinstance(x, dict)}) != len(items):
        raise CloudError("DUPLICATE_ID", "Item ids must be unique")
    if not isinstance(scene.get("space"), dict):
        raise CloudError("INVALID_SPACE", "Scene must embed space parameters")
    layout = make_space(scene["space"])
    models = {}
    selected_assets = {}
    for item in items:
        if not isinstance(item, dict):
            raise CloudError("INVALID_ITEM", "Each item must be an object")
        iid = safe_id(item.get("id"))
        rel = item.get("place")
        if not isinstance(rel, dict) or len(set(rel) & {"wall","walls","zone","relative_to","around","on","attach_to"}) != 1:
            raise CloudError("AMBIGUOUS_ANCHOR", "Exactly one primary anchor is required", reference=iid)
        asset = find_asset(item["family"], item["form"], item.get("params", {}))
        selected_assets[iid] = asset
        models[iid] = {"bbox_cm": asset["bbox"], "metadata": asset["metadata"],
                       "actual_params": asset["params"], "family": asset["family"], "form": asset["form"]}
    solved = resolve(scene, layout, models)
    checks = check_scene(scene, layout, solved, models)
    for row in solved.get("items", []):
        asset = selected_assets[row["id"]]
        row["asset_id"] = asset["id"]
        row["glb_url"] = asset["public_url"]
    return {"layout": layout, "solution": solved, "validation": checks}

def schematic_svg(layout, solution, *, title="Interior plan"):
    outline = layout.get("outline_cm") or []
    if not outline:
        raise CloudError("INVALID_SPACE", "No outline to draw")
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    x0, x1 = min(xs)-45, max(xs)+45
    y0, y1 = min(ys)-45, max(ys)+45
    width, height = max(1, x1-x0), max(1, y1-y0)
    def sx(x): return x-x0
    def sy(y): return y1-y
    safe_title = xml_escape(str(title)[:72])
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.2f %.2f" width="900" role="img" aria-label="%s">' % (width,height,safe_title),
             '<rect width="100%" height="100%" fill="#f4f1eb"/>',
             '<polygon points="%s" fill="#e8e1d4" stroke="#685f57" stroke-width="5"/>' %
             ' '.join("%.2f,%.2f"%(sx(p[0]),sy(p[1])) for p in outline)]
    for wall in layout.get("walls", []):
        for opening in wall.get("openings", []):
            length = max(wall.get("length_cm",1),1)
            ax,ay = wall["start_cm"];bx,by=wall["end_cm"]
            p = opening.get("offset_cm",0)/length
            q = (opening.get("offset_cm",0)+opening.get("width_cm",0))/length
            xA,yA=sx(ax+(bx-ax)*p),sy(ay+(by-ay)*p)
            xB,yB=sx(ax+(bx-ax)*q),sy(ay+(by-ay)*q)
            color="#96b5bf" if opening["type"]=="window" else "#b88b58"
            parts.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="9"/>' %
                         (xA,yA,xB,yB,color))
    for item in solution.get("items", []):
        px,py,_ = item["position_cm"]
        ww,hh = item["extent_xy_cm"]
        angle = -item.get("rotation_deg",0)
        label = xml_escape(str(item["id"])[:60])
        parts.append('<g transform="translate(%.2f %.2f) rotate(%.2f)">' % (sx(px), sy(py), angle))
        parts.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="3" fill="#c2b29e" fill-opacity=".90" stroke="#4e4740" stroke-width="1.6"/>' % (-ww/2,-hh/2,ww,hh))
        parts.append('<text x="0" y="0" text-anchor="middle" dominant-baseline="middle" font-family="Arial,sans-serif" font-size="12" fill="#322e2b">%s</text></g>'%label)
    parts.append('</svg>')
    return ''.join(parts)

def scene_digest(scene, compiled):
    stable = {"scene": scene, "layout": compiled["layout"],
              "solution": compiled["solution"], "validation": compiled["validation"]}
    return hashlib.sha256(canonical(stable).encode("utf-8")).hexdigest()
