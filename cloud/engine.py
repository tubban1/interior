"""Bpy-free deterministic Interior compiler. The measured GLB manifest is authoritative.

No geometry estimates and no local disk scene state. All external dimensions are cm.
Only exact pre-baked parameter tiers may be referenced.
"""
from __future__ import annotations
import copy
import json
import math
import pathlib
import re
import item_appearance
import parameter_system

from interior_engine.space.layout import derive
from interior_engine.solver.relations import resolve
from interior_engine.validate.scene_checks import validate as check_scene

HERE = pathlib.Path(__file__).resolve().parent
_ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$")
_FORBIDDEN = {"x", "y", "z", "xyz", "position", "position_cm", "rotation_deg", "euler", "coordinates"}
MAX_SCENE_ITEMS = 40

class CloudError(ValueError):
    def __init__(self, code: str, message: str, *, reference=None, details=None):
        super().__init__(message)
        self.code = code
        self.reference = reference
        self.details = details

def load_data():
    with (HERE / "manifest.json").open("r", encoding="utf-8") as stream:
        manifest = json.load(stream)
    with (HERE / "catalog_index.json").open("r", encoding="utf-8") as stream:
        catalog = json.load(stream)
    if manifest.get("catalog_forms") != catalog.get("count"):
        raise RuntimeError("Offline manifest/catalog version mismatch")
    return manifest, catalog

MANIFEST, CATALOG = load_data()
ENTRIES = {(x["family"], x["form"]): x for x in CATALOG["items"]}
TIERS = {}
for asset in MANIFEST["assets"]:
    TIERS.setdefault((asset["family"], asset["form"]), []).append(asset)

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

def _entry(family, form):
    try:
        return ENTRIES[(family, form)]
    except KeyError:
        raise CloudError("UNKNOWN_FORM", "Unknown catalog family/form", reference=str(family)+"/"+str(form))

def _validated_params(entry, supplied):
    # Published catalog_index is a SINGLE frozen tier and must not collapse
    # the legal range of the *actual* Blender generator. The live source
    # registry is authoritative for type, numeric bounds and choices.
    return parameter_system._normalize_source_params(
        entry["family"],entry["form"],supplied,entry.get("default_params",{}))


def find_asset(family, form, params=None):
    if (family,form) not in ENTRIES:
        # Blender source may already implement the form although no approved
        # GLB was selected for the offline cloud manifest.
        if parameter_system.native_form(family,form):
            actual=parameter_system._normalize_source_params(family,form,params)
            raise CloudError("PARAM_TIER_UNAVAILABLE",
                             "Blender-native form exists but has no approved published GLB",
                             reference=str(family)+"/"+str(form),
                             details={"family":family,"form":form,"params":actual})
        return _entry(family,form)  # Raises UNKNOWN_FORM
    entry = _entry(family, form)
    actual = _validated_params(entry, params)
    tiers = TIERS.get((family, form), [])
    asset = next((a for a in tiers if a["params"] == actual), None)
    if not asset:
        raise CloudError("PARAM_TIER_UNAVAILABLE",
                         "Source-valid parameter combination requires a reviewed, published GLB",
                         reference=str(family)+"/"+str(form),
                         details={"family":family,"form":form,"params":actual})
    if not asset.get("public_url") or asset.get("reviewed") is not True:
        raise CloudError("ASSET_NOT_PUBLISHED", "Asset not QA-approved and available on CDN", reference=asset["id"])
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
        # Bounded UI editing uses a zone-relative offset, NEVER a raw global
        # position. Full scene validation (bounds/collisions/doors/clearance)
        # still runs. This is the only supported point-placement relation.
        if "zone" in rel and rel.get("at") == "editor":
            offset = rel.get("offset_cm")
            if not (isinstance(offset, list) and len(offset) == 2
                    and all(type(n) in (int, float) and math.isfinite(n)
                            and -2000 <= n <= 2000 for n in offset)
                    and set(rel) == {"zone", "at", "offset_cm"}):
                raise CloudError("INVALID_EDITOR_PLACEMENT",
                                 "Editor point requires finite zone-relative [dx,dy] offsets")
        if "offset_cm" in rel and rel.get("at") != "editor":
            raise CloudError("INVALID_EDITOR_PLACEMENT", "Offsets are only valid for editor anchors")
        rotation = item.get("rotation")
        if isinstance(rotation, dict) and "yaw_quadrant" in rotation:
            if (set(rotation) != {"yaw_quadrant"}
                    or type(rotation["yaw_quadrant"]) is not int
                    or rotation["yaw_quadrant"] not in range(4)):
                raise CloudError("INVALID_EDITOR_ROTATION",
                                 "Use a 0–3 quarter-turn for floor furniture")
            # Keep rotation/pivot safe and predictable for user edits.
            if "zone" not in rel:
                raise CloudError("INVALID_EDITOR_ROTATION",
                                 "Quarter-turn edits require a zone anchor")
        asset = find_asset(item["family"], item["form"], item.get("params", {}))
        if "zone" in rel and rel.get("at") == "editor":
            if asset.get("metadata", {}).get("mount", "floor") != "floor":
                raise CloudError("INVALID_EDITOR_PLACEMENT",
                                 "Direct drag edits are only supported for floor items")
        # Appearance is independent of the immutable, reviewed GLB tier.
        # Never substitute new params/asset IDs to fake a different finish.
        item_appearance.validate(item.get("appearance"), asset)
        selected_assets[iid] = asset
        models[iid] = {"bbox_cm": asset["bbox"], "metadata": asset["metadata"],
                       "actual_params": asset["params"], "family": asset["family"], "form": asset["form"]}
    solved = resolve(scene, layout, models)
    checks = check_scene(scene, layout, solved, models)
    for row in solved.get("items", []):
        asset = selected_assets[row["id"]]
        row["asset_id"] = asset["id"]
        # Effective geometry params are the audited *whole* published tier,
        # not a partial/empty request. Agents and UI need the real values.
        row["params"] = copy.deepcopy(asset["params"])
        row["glb_url"] = asset["public_url"]
        source = next(x for x in items if x["id"] == row["id"])
        appearance = item_appearance.validate(source.get("appearance"), asset)
        if appearance is not None:
            row["appearance"] = appearance
            # Trusted names are extracted from actual immutable GLB JSON
            # chunks. Nothing in the browser may guess an unrelated slot.
            names=parameter_system.editable_slots(asset)
            colors=item_appearance.resolved_material_colors(appearance,asset)
            row["appearance_materials"]={name:names[name] for name in colors}
            legacy=item_appearance.UPHOLSTERY_PROFILES.get(
                (asset["family"],asset["form"]))
            if "upholstery_color" in appearance and legacy:
                row["appearance_material"]=legacy[1]
    return {"layout": layout, "solution": solved, "validation": checks}
