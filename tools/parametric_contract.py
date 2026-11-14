#!/usr/bin/env python3
"""Interior's read-only, versioned category/form/geometry/material authoring contract.

Mac owns this contract; Windows registry + Blender remain the geometry authority.
This module validates plans and exact existing generator params. It DOES NOT deform
GLBs, produce textures, grant browser parameter editing, stage/publish models, or
modify the nine public MCP tools.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog"


class ContractError(ValueError):
    pass


def read(name: str) -> dict:
    return json.loads((CATALOG / name).read_text(encoding="utf-8"))


def load() -> tuple[dict, dict, dict, dict, dict]:
    return (
        read("home_categories.v1.json"),
        read("parametric_rules.v1.json"),
        read("form_parameters_windows.v1.json"),
        read("parametric_adapters.v1.json"),
        json.loads((ROOT / "schema" / "parametric_template.v1.json").read_text(encoding="utf-8")),
    )


def validate_source_value(p: dict, value: object, label: str) -> None:
    typ = p["type"]
    if typ == "integer":
        if type(value) is not int:
            raise ContractError(f"{label}: integer required")
    elif typ == "number":
        if type(value) not in (float, int):
            raise ContractError(f"{label}: finite number required")
        if not __import__("math").isfinite(value):
            raise ContractError(f"{label}: non-finite number")
    elif typ == "string":
        if type(value) is not str:
            raise ContractError(f"{label}: string required")
    elif typ == "boolean":
        if type(value) is not bool:
            raise ContractError(f"{label}: boolean required")
    else:
        raise ContractError(f"{label}: unknown source type {typ}")
    if "minimum" in p and value < p["minimum"]:
        raise ContractError(f"{label}: less than {p['minimum']}")
    if "maximum" in p and value > p["maximum"]:
        raise ContractError(f"{label}: exceeds {p['maximum']}")
    if "enum" in p and value not in p["enum"]:
        raise ContractError(f"{label}: not an allowed enum value")


def catalog_validate() -> dict:
    taxonomy, rules, source, adapters, template = load()
    if not all(x["schema_version"] == 1 for x in (taxonomy, rules, source, adapters)):
        raise ContractError("Unknown schema version")
    categories = taxonomy["categories"]
    policies = rules["category_policies"]
    if len(categories) != 24 or len({x["id"] for x in categories}) != 24:
        raise ContractError("Expected unique complete category taxonomy")
    pmap = {p["id"]: p for p in policies}
    if len(pmap) != len(policies) or set(pmap) != {x["id"] for x in categories}:
        raise ContractError("Each category must have exactly one parametric policy")
    ownership = {}
    for c in categories:
        if c["id"] not in {x["category"] for x in adapters["category_readiness"]}:
            raise ContractError(f"Missing category readiness: {c['id']}")
        policy = pmap[c["id"]]
        if not policy["allowed_operations"]:
            raise ContractError(f"Missing geometry operations: {c['id']}")
        if not policy["proposed_slots"]:
            raise ContractError(f"Missing surface roles: {c['id']}")
        if not set(policy["allowed_operations"]) <= set(rules["geometry_operations"]):
            raise ContractError(f"Unknown geometry operation: {c['id']}")
        if not set(policy["allowed_material_families"]) <= set(rules["material_system"]["material_families"]):
            raise ContractError(f"Unknown physical material: {c['id']}")
        for family in c["existing_families"]:
            if family in ownership:
                raise ContractError(f"Multiple primary categories for family {family}")
            ownership[family] = c["id"]
    if len(ownership) != 31:
        raise ContractError("Registry must map current 31 existing families")
    if len([x for x in categories if not x["existing_families"]]) != 11:
        raise ContractError("Expected 11 planned families-empty category profiles")

    forms = source["forms"]
    desc = adapters["forms"]
    index = {(x["family"], x["form"]): x for x in forms}
    adapters_by_key = {(x["family"], x["form"]): x for x in desc}
    if len(index) != 72 or len(forms) != 72 or len(adapters_by_key) != 72 or len(desc) != 72:
        raise ContractError("Must cover all 72 current Blender registered forms exactly")
    if set(index) != set(adapters_by_key):
        raise ContractError("Every Windows family/form must have an adapter")
    if source["source_commit"] != adapters["source_windows_commit"]:
        raise ContractError("Source revision mismatched")

    # Check independently against Mac's last admitted asset candidates.
    manifest = json.loads((ROOT / "cloud" / "manifest.json").read_text(encoding="utf-8"))
    declared = {(x["family"], x["form"]) for x in manifest["assets"]}
    runtime_catalog=json.loads((ROOT/"cloud/catalog_index.json").read_text(encoding="utf-8"))
    known={(x["family"],x["form"]) for x in runtime_catalog["items"]}
    # Historical 72-form metadata is retained for schema compatibility, but
    # production Manifest is a *release ledger*, not storage for 90 unapproved
    # temporary candidates. They must not appear as public/selectable GLBs.
    if not set(index).issubset(known) or not declared.issubset(known):
        raise ContractError("Source and published Family/Form identities missing from catalog")
    if any(x.get("reviewed") is not True or not x.get("public_url") for x in manifest["assets"]):
        raise ContractError("Production Manifest may only contain fully published GLBs")
    # The 72-form historical source snapshot must remain immutable, and
    # every additional released Family/Form needs seven independent gates.
    extra = [a for a in manifest["assets"] if (a["family"], a["form"]) not in index]
    if extra:
        import sys
        component_dir = ROOT / "tools/component_factory"
        if str(component_dir) not in sys.path:
            sys.path.insert(0, str(component_dir))
        from production_release_guard import verify_cloud_manifest
        try:
            verified = verify_cloud_manifest(ROOT / "cloud/manifest.json", root=ROOT)
        except Exception as exc:
            raise ContractError("New cloud Form lacks valid signed publication proof") from exc
        if (any(a.get("reviewed") is not True or not a.get("public_url") for a in extra)
            or verified["published_with_pinned_admission"] < len(extra)):
            raise ContractError("New Form must be actually published with seven signed gates")

    total_params = 0
    roles = ("geometry_dimensions", "geometry_structure", "appearance_selectors",
             "pattern_controls", "lighting_controls", "procedural_controls")
    for key, form in index.items():
        adapter = adapters_by_key[key]
        if adapter["category"] != ownership[form["family"]]:
            raise ContractError(f"{key}: wrong primary category")
        if adapter["runtime_state"] != "static_glb_only_not_parameterized":
            raise ContractError(f"{key}: browser runtime support must be separately verified")
        if adapter["component_anchor_status"] != "windows_component_export_required":
            raise ContractError(f"{key}: component export not verified")
        if not set(adapter["proposed_geometry_ops"]) <= set(pmap[adapter["category"]]["allowed_operations"]):
            raise ContractError(f"{key}: category geometry operations mismatch")
        src_keys = set(form["params"])
        groups = adapter["source_param_groups"]
        tagged = [p for role in roles for p in groups.get(role, [])]
        if len(tagged) != len(set(tagged)) or set(tagged) != src_keys:
            raise ContractError(f"{key}: missing or duplicate parameter role")
        for binding in adapter["source_surface_selector_proposals"]:
            if binding["param"] not in groups["appearance_selectors"]:
                raise ContractError(f"{key}: non-appearance selector used as material")
        for name, param in form["params"].items():
            validate_source_value(param, param["default"], f"{key}.{name}")
        total_params += len(src_keys)

    if total_params != 504 or adapters["counts"]["source_parameters"] != total_params:
        raise ContractError("Windows param snapshot is incomplete")
    if len(adapters["category_readiness"]) != 24:
        raise ContractError("All 24 categories need readiness records")
    for entry in adapters["category_readiness"]:
        if entry["runtime_ready"]:
            raise ContractError("Cannot claim browser support without QA")
        if entry["forms"] != sum(1 for a in desc if a["category"] == entry["category"]):
            raise ContractError("Category form count inconsistent")

    # Authoring JSON Schema must itself be well formed.
    try:
        import jsonschema
    except ImportError:
        pass
    else:
        jsonschema.Draft202012Validator.check_schema(template)

    return {"ok": True, "category_policies": len(categories),
            "existing_families": len(ownership), "forms": len(forms),
            "source_params": total_params,
            "future_categories_without_models": 11,
            "geometry_operations": len(rules["geometry_operations"]),
            "physical_material_families": len(rules["material_system"]["material_families"]),
            "runtime_verified_forms": 0,
            "note": "Design contracts and Blender param constraints verified, NOT Three.js parameter implementation"}


def describe(family: str, form: str) -> dict:
    catalog_validate()
    taxonomy, rules, source, adapters, _ = load()
    key = (family, form)
    sp = next((x for x in source["forms"] if (x["family"],x["form"]) == key), None)
    ap = next((x for x in adapters["forms"] if (x["family"],x["form"]) == key), None)
    if not sp or not ap:
        raise ContractError(f"Unknown model form: {family}/{form}")
    cp = next(x for x in rules["category_policies"] if x["id"] == ap["category"])
    return {"id": ap["id"], "category_policy": cp, "source_parameters": sp["params"],
            "proposed_adapters": ap,
            "runtime_ready": False, "browser_material_editable": False}


def normalize_params(family: str, form: str, changes: dict) -> dict:
    if not isinstance(changes, dict):
        raise ContractError("Parameter overrides must be an object")
    info = describe(family, form)
    src = info["source_parameters"]
    unknown = set(changes) - set(src)
    if unknown:
        raise ContractError("Unknown parameters: " + ", ".join(sorted(unknown)))
    for key, value in changes.items():
        validate_source_value(src[key], value, f"{family}/{form}.{key}")
    merged = {name: p["default"] for name,p in src.items()}
    merged.update(changes)
    return {"family":family,"form":form,"params":merged,
            "threejs_runtime_applied":False,
            "geometry_source":"Windows Blender generator parameter constraints only"}


HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


def validate_material(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ContractError("Material must be a JSON object")
    _, rules, _, _, _ = load()
    extension = read("parametric_extensions.v1.json")
    materials = {**rules["material_system"]["material_families"],
                 **extension["material_families"]}
    allowed_payload={"slot","category","subcategory","family","form","material_family","material_type","colorway","pattern","roughness","metalness","ior","finish_ref"}
    if set(payload) - allowed_payload:
        raise ContractError("Unknown material fields: " + ", ".join(sorted(set(payload)-allowed_payload)))
    name=payload.get("material_family")
    if name not in materials:
        raise ContractError(f"Unknown material family: {name}")
    category=payload.get("category")
    subgroup=payload.get("subcategory")
    if subgroup is not None and subgroup==category:
        raise ContractError("Redundant category-as-subcategory is forbidden in S0 canonical hierarchy")
    if subgroup:
        groups=read("home_parameter_profiles.v1.json")
        group=next((g for g in groups["groups"] if g["id"]==subgroup),None)
        if group is None or group["parent"]!=category:
            raise ContractError("Invalid subcategory-to-category mapping")
        group_materials={m["id"] for m in group["material_families"]}
        group_materials |= {m for m,s in extension["material_families"].items()
                            if subgroup in s.get("applicable_subcategories",[])}
        if name not in group_materials:
            raise ContractError("Material not permitted for subcategory")
        if payload.get("family"):
            f=next((f for f in groups["families"] if f["family"]==payload["family"]),None)
            if f is None or f["group"]!=subgroup or payload.get("form") not in {x["id"] for x in f["forms"]}:
                raise ContractError("Invalid material family/form mapping")
            if payload.get("slot") not in f["material_slots"]:
                raise ContractError("Material slot not declared for family")
        else:
            policy=next((c for c in rules["category_policies"] if c["id"]==category),None)
            if policy is None or payload.get("slot") not in policy["proposed_slots"]:
                raise ContractError("Unapproved material slot")
    elif category is not None:
        policy=next((c for c in rules["category_policies"] if c["id"]==category),None)
        if policy is None:
            raise ContractError("Unknown category")
        if name not in policy["allowed_material_families"]:
            raise ContractError("Material family is not permitted for category")
        if payload.get("slot") not in policy["proposed_slots"]:
            raise ContractError("Surface slot is not declared in category; add it through a reviewed policy")
    spec=materials[name]
    subtype=payload.get("material_type")
    if subtype not in spec["types"]:
        raise ContractError(f"Invalid material type {subtype} for {name}")
    colorway=payload.get("colorway")
    if not isinstance(colorway, dict):
        raise ContractError("colorway is required")
    if set(colorway)-{"mode","colors","region_mask_ref"}:
        raise ContractError("Unknown colorway fields")
    mode=colorway.get("mode")
    if mode not in spec["color_modes"]:
        raise ContractError(f"Colorway mode {mode} not supported by {name}")
    colors=colorway.get("colors")
    if not isinstance(colors, list) or not 1 <= len(colors) <= 16 or not all(isinstance(c,str) and HEX.fullmatch(c) for c in colors):
        raise ContractError("Colorway must contain 1-16 sRGB #RRGGBB colors")
    if mode=="solid" and len(colors)!=1:
        raise ContractError("Solid colorway needs exactly one color")
    if mode in ("multi","heather","blend") and len(colors)<2:
        raise ContractError("Multi, heather and blend require at least two colors")
    if mode=="multi":
        mask=colorway.get("region_mask_ref")
        if not isinstance(mask,str) or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,128}",mask):
            raise ContractError("Multi region colorway needs a vetted region_mask_ref or separate slots")
    if mode=="pattern" and len(colors)<2:
        raise ContractError("Pattern colorway needs at least two palette colors")
    pattern=payload.get("pattern")
    if mode=="pattern" and (not isinstance(pattern,dict) or pattern.get("pattern_type") in (None,"none")):
        raise ContractError("Pattern colorway needs an explicit physical pattern")
    if pattern is not None:
        if not isinstance(pattern, dict) or set(pattern)-{"pattern_type","repeat_cm","rotation_deg","seed","catalog_ref"}:
            raise ContractError("Unknown pattern fields")
        if pattern.get("pattern_type") not in spec["patterns"]:
            raise ContractError("Pattern is not supported by material family")
        repeat=pattern.get("repeat_cm")
        if type(repeat) not in (int,float) or not __import__("math").isfinite(repeat) or not 0 < repeat <= 10000:
            raise ContractError("Pattern repeat must be finite positive centimetres")
        rotation=pattern.get("rotation_deg",0)
        if type(rotation) not in (int,float) or not -360 <= rotation <= 360:
            raise ContractError("Invalid pattern rotation")
        if "source_url" in pattern or "shader" in pattern:
            raise ContractError("Arbitrary remote shader/texture code forbidden")
    for key, lower, upper in (("roughness",0,1),("metalness",0,1),("ior",1,3)):
        if key in payload:
            v=payload[key]
            if type(v) not in (int,float) or not __import__("math").isfinite(v) or not lower<=v<=upper:
                raise ContractError(f"Invalid {key}")
    if "finish_ref" in payload and (not isinstance(payload["finish_ref"],str) or
                                     not re.fullmatch(r"[a-zA-Z0-9_.-]{1,128}",payload["finish_ref"])):
        raise ContractError("Invalid finish catalog reference")
    slot=payload.get("slot")
    if not isinstance(slot,str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}",slot):
        raise ContractError("Named material slot required")
    return {"valid":True,"slot":slot,"material_family":name,
            "colorway_mode":mode,"physical_texture_scale_required":bool(pattern),
            "browser_implementation_verified":False}


def validate_template(doc: dict) -> dict:
    """Validate a NEW Blender component contract against category and material policy.

    The returned status is design QA only. This cannot sign human approvals or
    make a GLB/runtime rendering available.
    """
    if not isinstance(doc, dict):
        raise ContractError("Template must be an object")
    tax, rules, _, _, shape = load()
    try:
        import jsonschema
    except ImportError as e:
        raise ContractError("jsonschema is required for checking component templates") from e
    try:
        jsonschema.validate(doc, shape)
    except jsonschema.ValidationError as e:
        raise ContractError("Invalid component template: " + e.message) from e
    cat=next((c for c in rules["category_policies"] if c["id"]==doc["category"]),None)
    if cat is None:
        raise ContractError("Unknown category")
    ext=read("parametric_extensions.v1.json")
    profile=read("home_parameter_profiles.v1.json")
    subgroup=doc.get("subcategory")
    family=next((f for f in profile["families"] if f["family"]==doc["family"]),None)
    if family is None or doc["form"] not in {x["id"] for x in family["forms"]}:
        raise ContractError("New component must first be admitted to canonical S0 Family/Form inventory")
    group=next((g for g in profile["groups"] if g["id"]==family["group"]),None)
    if group is None or group["parent"]!=doc["category"]:
        raise ContractError("Incorrect canonical category for family/form")
    expected_subcategory=group["id"] if group["id"]!=group["parent"] else None
    if doc.get("subcategory")!=expected_subcategory:
        raise ContractError("S0 requires only meaningful optional specialty, not duplicate category group")
    effective_ops=set(cat["allowed_operations"]) | {x["op"] for x in group["geometry_ops"]}
    if doc.get("environment_profile") and doc["environment_profile"] not in group["environment_profiles"]:
        raise ContractError("Environment not declared for canonical Family/Form")
    ids=[p["part_id"] for p in doc["parts"]]
    if len(set(ids))!=len(ids):
        raise ContractError("Duplicate component part_id")
    operations=effective_ops
    for p in doc["parts"]:
        op=p["geometry_operation"]
        if op not in operations:
            raise ContractError("Geometry operation not allowed by category/subcategory: " + op)
        if op in ext["geom_extensions"]:
            special=ext["geom_extensions"][op]
            if not p.get("operation_parameters"):
                raise ContractError("Special geometry requires operation_parameters: " + op)
            try:
                jsonschema.validate(p["operation_parameters"],special["input_json_schema"])
            except jsonschema.ValidationError as e:
                raise ContractError("Invalid specialized geometry operation "+op+": "+e.message) from e
            if op in ("terrain_heightfield","fabric_tension","water_surface") and doc["authoring_status"]=="browser_runtime_verified":
                raise ContractError("Specialized geometry has no verified browser implementation")
        if p["material_slot"] not in doc["material_slots"]:
            raise ContractError("Part references undeclared material slot: " + p["material_slot"])
        if op=="rigid_uniform" and ("min_scale" not in p or "max_scale" not in p):
            raise ContractError("Uniform scale needs form-specific bounds")
        if "min_scale" in p and "max_scale" in p and p["min_scale"]>p["max_scale"]:
            raise ContractError("Inverted scale bounds")
        if op=="repeat_modules":
            keys=("min_modules","max_modules","min_module_width_cm","max_module_width_cm")
            if any(k not in p for k in keys):
                raise ContractError("Repeat module needs exact number and size constraints")
            if p["min_modules"]>p["max_modules"] or p["min_module_width_cm"]>p["max_module_width_cm"]:
                raise ContractError("Inverted repeat module bounds")
        if doc["authoring_status"]!="draft" and "source_mesh_ref" not in p:
            raise ContractError("Built form lacks source mesh reference for " + p["part_id"])
        if op in ("stretch_zone","reposition_supports","articulate") and not p.get("dependent_parameters"):
            raise ContractError("Geometry operation must name its controlling parameters")
        if not set(p.get("dependent_parameters",[])) <= set(doc["dimensions"]["parametric_keys"]):
            raise ContractError("Part depends on undeclared parametric key")
    for slot, m in doc["material_slots"].items():
        payload={"category":doc["category"],"slot":slot,"material_family":m["material_family"],
                 "material_type":m.get("material_type"),"colorway":m["colorway"]}
        if subgroup:
            payload.update({"subcategory":subgroup,"family":doc["family"],"form":doc["form"]})
        if "pattern" in m:
            pattern=m["pattern"]
            payload["pattern"]={"pattern_type":pattern["pattern_type"],
                                "repeat_cm":pattern["repeat_cm"]}
            for key in ("rotation_deg","seed","catalog_ref"):
                if key in pattern:payload["pattern"][key]=pattern[key]
        for key in ("roughness","metalness","ior"):
            if key in m:payload[key]=m[key]
        validate_material(payload)
    if doc["authoring_status"]!="draft" and "source_commit" not in doc.get("provenance",{}):
        raise ContractError("Built model needs source commit provenance")
    return {"valid":True,"category":doc["category"],"subcategory":subgroup,
            "form":doc["family"]+"/"+doc["form"],
            "parts":len(ids),"material_slots":len(doc["material_slots"]),
            "specialized_geometry_schema_only":any(p["geometry_operation"] in ext["geom_extensions"] for p in doc["parts"]),
            "authoring_status":doc["authoring_status"],"human_approved":False,
            "browser_verified_by_this_check":False}


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("validate")
    d=sub.add_parser("describe")
    d.add_argument("--family",required=True);d.add_argument("--form",required=True)
    d=sub.add_parser("check-params")
    d.add_argument("--family",required=True);d.add_argument("--form",required=True)
    d.add_argument("--params",required=True)
    d=sub.add_parser("check-material")
    d.add_argument("--json",required=True)
    d=sub.add_parser("check-template")
    d.add_argument("--file",type=Path,required=True)
    args=p.parse_args()
    try:
        if args.action=="validate": result=catalog_validate()
        elif args.action=="describe": result=describe(args.family,args.form)
        elif args.action=="check-params":
            result=normalize_params(args.family,args.form,json.loads(args.params))
        elif args.action=="check-template":
            result=validate_template(json.loads(args.file.read_text(encoding="utf-8")))
        else:result=validate_material(json.loads(args.json))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ContractError,ValueError,KeyError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
