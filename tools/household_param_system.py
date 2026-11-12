#!/usr/bin/env python3
"""Audit whole-home inherited parameter proposals, not unimplemented browser geometry.

Read-only checks make it hard for night model jobs to conflate different furniture
forms with dimension/color variants. This contract precedes Windows Blender authoring.
"""
from __future__ import annotations
import argparse, json, re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
C=ROOT/"catalog"
class IncompleteContract(ValueError):pass

def load(name):return json.loads((C/name).read_text(encoding="utf-8"))

def inventory_validate():
    profiles=load("home_parameter_profiles.v1.json")
    inv=load("home_object_inventory.v1.json")
    windows=load("form_parameters_windows.v1.json")
    categories=load("home_categories.v1.json")
    rules=load("parametric_rules.v1.json")
    ops=set(rules["geometry_operations"])|set(inv["proposed_geometry_extensions"])
    mats=set(rules["material_system"]["material_families"])|set(inv["proposed_material_family_extensions"])
    cats={c["id"] for c in categories["categories"]}
    entries={g["cluster"]:g for g in inv["clusters"]}
    grouped={g["id"]:g for g in profiles["groups"]}
    if len(entries)!=44 or set(entries)!=set(grouped):
        raise IncompleteContract("Missing or duplicated subcategory parameter definitions")
    families=profiles["families"]
    if len(families)!=500 or len({f["family"] for f in families})!=500:
        raise IncompleteContract("Expected 500 unique proposed object families")
    original={(f["family"],f["form"]) for f in windows["forms"]}
    cover=set()
    for group_id,group in grouped.items():
        original_g=entries[group_id]
        if group["parent"] not in cats or group["parent"]!=original_g["primary_category"]:
            raise IncompleteContract(f"Wrong category for {group_id}")
        if not group["required_params"] or not group["geometry_ops"] or not group["material_families"]:
            raise IncompleteContract(f"Missing typed parameters, geometry, or materials for {group_id}")
        keys=[p["name"] for p in group["required_params"]]
        if len(set(keys))!=len(keys) or set(keys)!=set(original_g["required_parameter_semantics"]):
            raise IncompleteContract(f"Dimension/function semantics drift: {group_id}")
        for p in group["required_params"]:
            if p["status"]!="proposed_until_form_defined" or p["bounds"]!="pending_form_authoring":
                raise IncompleteContract(f"Unreviewed param falsely marked ready: {group_id}")
            if not isinstance(p["unit"],str) or not p["unit"]:
                raise IncompleteContract(f"Missing unit semantics: {group_id}")
        if set(op["op"] for op in group["geometry_ops"])!=set(original_g["required_operations"]):
            raise IncompleteContract(f"Geometric operation drift: {group_id}")
        if not set(op["op"] for op in group["geometry_ops"])<=ops:
            raise IncompleteContract(f"Undeclared geometry primitive: {group_id}")
        if not set(m["id"] for m in group["material_families"])<=mats:
            raise IncompleteContract(f"Undeclared material family: {group_id}")
    family_lookup={f["family"]:f for f in families}
    for group in inv["clusters"]:
        for source in group["candidate_families"]:
            target=family_lookup[source["id"]]
            if target["group"]!=group["cluster"]:
                raise IncompleteContract("Wrong group inheritance: "+source["id"])
            if [x["id"] for x in target["forms"]]!=source["forms"]:
                raise IncompleteContract("Form identity drift: "+source["id"])
            if not target["material_slots"]:
                raise IncompleteContract("A family requires semantic material slots")
            for x in target["forms"]:
                ref=(source["id"],x["id"]);cover.add(ref)
                if bool(x["existing"]) != (ref in original):
                    raise IncompleteContract("Incorrect Blender source existence: "+str(ref))
    if len(cover)!=1208 or not original<=cover:
        raise IncompleteContract("Not all 1208 candidate shapes + 72 sources accounted for")
    if profiles["counts"]!={"categories":24,"groups":44,"families":500,"forms":1208,"source_numeric_bounds_forms":72,"runtime_parametric_verified":0}:
        raise IncompleteContract("Counts are inconsistent or runtime is falsely marked verified")
    return {
        "valid":True,"root_categories":24,"subcategory_parameter_profiles":44,
        "family_profiles":500,"candidate_geometry_forms":1208,"with_verified_windows_source_param_specs":72,
        "real_threejs_parameterized":0,"source_numeric_bounds_not_guessed":True,
        "unimplemented_geometry_ops":len(inv["proposed_geometry_extensions"]),
        "material_families_pending":len(inv["proposed_material_family_extensions"]),
        "note":"Family-level inherited parameter semantics are audited. Exact future form numeric bounds and browser capabilities still require per-form authoring and QA."
    }

def sprint_validate():
    inventory_validate()
    sprint=load("night_sprint_20261112.v1.json")
    original={(f["family"],f["form"]) for f in load("form_parameters_windows.v1.json")["forms"]}
    profiles=load("home_parameter_profiles.v1.json")
    families={x["family"]:x for x in profiles["families"]}
    jobs=sprint["jobs"]
    if len(jobs)!=80 or sprint["target_new_geometry_forms"]!=80:
        raise IncompleteContract("Night sprint must have exactly 80 distinct planned forms")
    if len(set((j["family"],j["form"]) for j in jobs))!=80:
        raise IncompleteContract("Duplicate sprint forms")
    if len(set(j["family"] for j in jobs))!=80:
        raise IncompleteContract("Sprint should start with unique family forms to maximize new model range")
    for idx,j in enumerate(jobs):
        ref=(j["family"],j["form"])
        if j["wave"]!=idx//10 or j["sprint_order"]!=idx+1:
            raise IncompleteContract("Wave numbering incorrect")
        if ref in original:
            raise IncompleteContract("Already-existing form is not a new model")
        if re.search(r"_\d+(?:cm)?$",j["form"]):
            raise IncompleteContract("Size-specific form names are not permitted")
        match=families.get(j["family"])
        if not match or j["subcategory"]!=match["group"] or j["form"] not in {x["id"] for x in match["forms"]}:
            raise IncompleteContract("Sprint form missing parameter profile")
        if j["outputs_verified"] or j["published"] or j["visual_human_approved"]:
            raise IncompleteContract("Proposed sprint cannot claim approvals or publication")
        if j["status"]!="planned_unclaimed":
            raise IncompleteContract("Committed roadmap may not mutate per-run state")
    return {"valid":True,"target":80,"waves":8,"max_per_wave":10,"actual_built":0,
            "shift_end":sprint["hard_stop_local"],"first10":[j["form_ref"] for j in jobs[:10]],
            "not_a_guarantee":"Every model must pass real Blender QA to count; no registered size variant."}

def describe(family):
    inventory_validate()
    profiles=load("home_parameter_profiles.v1.json")
    item=next((f for f in profiles["families"] if f["family"]==family),None)
    if not item:raise IncompleteContract("Unknown family: "+family)
    group=next(x for x in profiles["groups"] if x["id"]==item["group"])
    source=[f for f in load("form_parameters_windows.v1.json")["forms"] if f["family"]==family]
    public_family={key:value for key,value in item.items() if key!="group"}
    public_family["category"]=group["parent"]
    if group["id"]!=group["parent"]:
        public_family["specialty"]=group["id"]
    return {"family":public_family,"inherited_profile":group,
            "existing_windows_form_params":{x["form"]:x["params"] for x in source},
            "geometry_runtime_verified":False,"approval_required":True}

def detailed_contract_validate():
    """Every enumerated form resolves typed parameter and geometry/material metadata."""
    audit=inventory_validate()
    ontology=load("home_parameter_ontology.v1.json")
    extensions=load("parametric_extensions.v1.json")
    rules=load("parametric_rules.v1.json")
    profiles=load("home_parameter_profiles.v1.json")
    dictionary=ontology["parameters"]
    required={p["name"] for g in profiles["groups"] for p in g["required_params"]}
    if len(required)!=173 or set(dictionary)!=required:
        raise IncompleteContract("Missing or duplicated typed physical parameter")
    allowed_types=set(ontology["value_kinds"])
    for name, spec in dictionary.items():
        if name!=spec["name"] or spec["value_kind"] not in allowed_types:
            raise IncompleteContract(f"Unknown parameter type for {name}")
        if not spec.get("unit") or spec["runtime_availability"]!="contract_only_until_form_source_and_browser_qa":
            raise IncompleteContract("Incorrect parameter provenance or unit: "+name)
    existing_geo=set(rules["geometry_operations"])
    existing_mat=set(rules["material_system"]["material_families"])
    legacy=load("home_object_inventory.v1.json")
    if set(extensions["geom_extensions"]) != set(legacy["proposed_geometry_extensions"]):
        raise IncompleteContract("Missing proposed specialized geometry operations")
    if set(extensions["material_families"]) != set(legacy["proposed_material_family_extensions"]):
        raise IncompleteContract("Missing proposed physical material families")
    if existing_geo.intersection(extensions["geom_extensions"]) or existing_mat.intersection(extensions["material_families"]):
        raise IncompleteContract("Extension definitions must not shadow existing renderer operations")
    for op, spec in extensions["geom_extensions"].items():
        if not spec.get("input_contract") or not spec.get("topology_guards") or not spec.get("real_geometry"):
            raise IncompleteContract(f"Missing operational contract for {op}")
        if spec.get("impl_status") != "schema_only":
            raise IncompleteContract(f"Unverified geometry marked ready: {op}")
    group_ids={g["id"] for g in profiles["groups"]}
    for mat, spec in extensions["material_families"].items():
        if not all(spec.get(k) for k in ("types","color_modes","patterns","pbr_required","metric_required","safety_requirements","applicable_subcategories")):
            raise IncompleteContract(f"Missing new material properties: {mat}")
        if not set(spec["applicable_subcategories"])<=group_ids:
            raise IncompleteContract("New material assigned to non-existent subcategory: "+mat)
        if spec.get("impl_status") != "schema_only":
            raise IncompleteContract(f"Unverified material marked ready: {mat}")
    schema=json.loads((ROOT/"schema"/"parametric_template.v1.json").read_text(encoding="utf8"))
    ops_enum=set(schema["properties"]["parts"]["items"]["properties"]["geometry_operation"]["enum"])
    mats_enum=set(schema["properties"]["material_slots"]["patternProperties"]["^[a-z][a-z0-9_]*$"]["properties"]["material_family"]["enum"])
    if ops_enum!=existing_geo|set(extensions["geom_extensions"]) or mats_enum!=existing_mat|set(extensions["material_families"]):
        raise IncompleteContract("Blender authoring JSON schema does not expose complete ontology")
    if len(profiles["families"])!=500:
        raise IncompleteContract("Missing family metadata")
    all_forms=0;source_forms=0;extension_forms=0
    for family in profiles["families"]:
        group=next((g for g in profiles["groups"] if g["id"]==family["group"]),None)
        if group is None:raise IncompleteContract("Missing inherited group for "+family["family"])
        if not family["material_slots"]:
            raise IncompleteContract("Missing family surface roles")
        if not {x["op"] for x in group["geometry_ops"]} <= ops_enum:
            raise IncompleteContract("Missing required geometry operation")
        if not {x["id"] for x in group["material_families"]} <= mats_enum:
            raise IncompleteContract("Missing required physical material")
        if any(x["name"] not in dictionary for x in group["required_params"]):
            raise IncompleteContract("Missing inherited parameter data type")
        all_forms+=len(family["forms"]);source_forms+=sum(bool(x["existing"]) for x in family["forms"])
        extension_forms+=sum(any(x["op"] in extensions["geom_extensions"] for x in group["geometry_ops"]) for _ in family["forms"])
    if all_forms!=1208 or source_forms!=72:
        raise IncompleteContract("Family form coverage mismatch")
    return {**audit,"typed_physical_semantics":len(dictionary),"geometry_operation_definitions":len(ops_enum),
            "material_family_definitions":len(mats_enum),
            "specialized_geometry_schema_only":len(extensions["geom_extensions"]),
            "specialized_material_schema_only":len(extensions["material_families"]),
            "candidate_forms_with_specialized_geometry_requirements":extension_forms,
            "all_forms_have_inherited_typed_contract":True,
            "browser_parameterization_implemented":False}


def resolve_form(family,form):
    """Resolve contract for a *single* declared form, never invent missing bounds."""
    detailed_contract_validate()
    files=load("home_parameter_profiles.v1.json")
    item=next((f for f in files["families"] if f["family"]==family),None)
    if item is None:raise IncompleteContract("Unknown family: "+family)
    model=next((f for f in item["forms"] if f["id"]==form),None)
    if model is None:raise IncompleteContract("Unknown form: "+family+"/"+form)
    group=next(x for x in files["groups"] if x["id"]==item["group"])
    dict_=load("home_parameter_ontology.v1.json")["parameters"]
    source=next((x for x in load("form_parameters_windows.v1.json")["forms"] if x["family"]==family and x["form"]==form),None)
    extensions=load("parametric_extensions.v1.json")
    ops={x["op"] for x in group["geometry_ops"]}
    mat={x["id"] for x in group["material_families"]}
    additional_mat={m for m,p in extensions["material_families"].items()
                    if group["id"] in p["applicable_subcategories"]}
    mat |= additional_mat
    classification={"category":group["parent"]}
    if group["id"]!=group["parent"]:
        classification["subcategory"]=group["id"]
    return {"id":family+"/"+form,**classification,
            "family":family,"form":form,
            "status":"existing_windows_source_only" if source else "design_only_not_blender_implemented",
            "inherited_parameters":{x["name"]:dict_[x["name"]] for x in group["required_params"]},
            "geometry_operations":[{"id":x["op"],
               "definition_status":"schema_only" if x["op"] in extensions["geom_extensions"] else "defined_existing_category",
               "operation_required_fields":x.get("required_authoring_fields",[])}
                 for x in group["geometry_ops"]],
            "material_families":[{"id":name,"definition_status":"schema_only" if name in extensions["material_families"] else "defined_existing_category"}
                  for name in sorted(mat)],
            "material_slots":item["material_slots"],"environments":group["environment_profiles"],
            "source_blender_parameters":source["params"] if source else None,
            "source_numeric_bounds_complete":bool(source),
            "new_form_constraints":"must_be_authored_and_signed_before_build" if source is None else "Windows_native_registry_range",
            "requires_geometry_part_anchors":True,
            "threejs_live_geometry_verified":False,
            "material_browser_parity_verified":False}


def _valid_semantic(spec,value,field):
    import math
    kind=spec["value_kind"]
    if kind=="number":
        if type(value) not in (int,float) or not math.isfinite(value):
            raise IncompleteContract(field+" requires finite numeric value")
        if spec.get("negative_allowed") is False and value<0:
            raise IncompleteContract(field+" cannot be negative")
        if spec.get("strictly_positive_required") and value<=0:
            raise IncompleteContract(field+" must be greater than zero")
    elif kind=="integer":
        if type(value)!=int or value<0:
            raise IncompleteContract(field+" requires nonnegative integer")
    elif kind=="boolean":
        if type(value)!=bool:
            raise IncompleteContract(field+" requires boolean")
    elif kind=="semantic_id":
        if type(value)!=str or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.:-]{0,100}",value):
            raise IncompleteContract(field+" requires a safe semantic ID")
    elif kind in ("vector2_cm","vector3_cm"):
        n=2 if kind=="vector2_cm" else 3
        if not isinstance(value,list) or len(value)!=n or any(type(x) not in (float,int) or not math.isfinite(x) for x in value):
            raise IncompleteContract(field+" requires finite metric vector "+str(n))
        if "dimensions XYZ; positive" in spec.get("vector_basis","") and any(x<=0 for x in value):
            raise IncompleteContract(field+" requires positive bounding-box dimensions")
    else:raise IncompleteContract("Unsupported value_kind: "+kind)


def check_configuration(payload,stage="design"):
    """Validate a form request as design intent; never imply browser-ready geometry."""
    if not isinstance(payload,dict) or set(payload)-{"family","form","dimensions","materials","environment"}:
        raise IncompleteContract("Unknown configuration fields")
    ref=resolve_form(payload["family"],payload["form"])
    requested=payload.get("dimensions",{})
    if not isinstance(requested,dict) or set(requested)-set(ref["inherited_parameters"]):
        raise IncompleteContract("Unknown or invalid dimension parameters")
    for field,value in requested.items():
        _valid_semantic(ref["inherited_parameters"][field],value,field)
    environment=payload.get("environment")
    if environment is not None and environment not in ref["environments"]:
        raise IncompleteContract("Environment is not declared for this form")
    if stage not in ("design","build","browser"):
        raise IncompleteContract("Unknown requested validation stage")
    if stage=="build":
        if not ref["source_numeric_bounds_complete"]:
            raise IncompleteContract("Proposed new form lacks authored, real-world verified numeric ranges and Windows Blender source")
        # This is a *canonical* semantic DTO, not a Blender generator request.
        # Only an explicitly supported alias can be checked against source
        # ranges. A value not mapped must fail, not silently generate a wrong
        # size or falsely pass as a Blender-supported parameter.
        native=ref["source_blender_parameters"]
        for field,value in requested.items():
            if not field.endswith("_cm") or field[:-3] not in native or native[field[:-3]]["unit"]!="cm":
                raise IncompleteContract("No verified canonical-to-Blender parameter mapping for "+field)
            source_spec=native[field[:-3]]
            if source_spec["type"] not in ("number","integer") or type(value) not in (int,float):
                raise IncompleteContract("Non-numeric source constraint for "+field)
            if value<source_spec.get("minimum",float("-inf")) or value>source_spec.get("maximum",float("inf")):
                raise IncompleteContract("Out of verified source range for "+field)
        if not requested:
            raise IncompleteContract("Build-stage semantic request needs explicitly range-verified geometry params")
    if stage=="browser":
        raise IncompleteContract("No form in the inventory has been verified for Three.js parametric assembly")
    materials=payload.get("materials",{})
    if not isinstance(materials,dict) or set(materials)-set(ref["material_slots"]):
        raise IncompleteContract("Unknown material slot")
    matset={x["id"] for x in ref["material_families"]}
    extensions=load("parametric_extensions.v1.json")["material_families"]
    existing=load("parametric_rules.v1.json")["material_system"]["material_families"]
    for slot,mat in materials.items():
        if not isinstance(mat,dict) or "material_family" not in mat:
            raise IncompleteContract("Invalid material binding for "+slot)
        family=mat["material_family"]
        if family not in matset:
            raise IncompleteContract("Material is not compatible with subcategory")
        if family in extensions:
            spec=extensions[family]
            if stage=="build":
                raise IncompleteContract("Unimplemented material requires Blender source/GLB proof: "+family)
        else:spec=existing[family]
        if mat.get("material_type") not in spec["types"]:
            raise IncompleteContract("Unknown material subtype")
        col=mat.get("colorway")
        if not isinstance(col,dict) or col.get("mode") not in spec["color_modes"]:
            raise IncompleteContract("Unsupported colorway mode")
        colors=col.get("colors")
        if not isinstance(colors,list) or not 1<=len(colors)<=16 or any(not isinstance(x,str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}",x) for x in colors):
            raise IncompleteContract("Colorway requires 1-16 #RRGGBB sRGB colors")
        if col["mode"]=="solid" and len(colors)!=1:
            raise IncompleteContract("Solid requires exactly one color")
        if col["mode"] in ("heather","blend","multi","pattern") and len(colors)<2:
            raise IncompleteContract("Composite color requires at least two colors")
        if col["mode"]=="multi" and not col.get("region_mask_ref"):
            raise IncompleteContract("Multi requires a vetted region mask or multiple separate slots")
        if col["mode"]=="pattern":
            p=mat.get("pattern")
            if not isinstance(p,dict) or p.get("pattern_type") not in spec["patterns"] or p["pattern_type"]=="none":
                raise IncompleteContract("Pattern requires a supported named pattern")
            pitch=p.get("repeat_cm")
            import math
            if type(pitch) not in (int,float) or not math.isfinite(pitch) or pitch<=0:
                raise IncompleteContract("Pattern repeat_cm must be positive finite")
        if set(mat)-{"material_family","material_type","colorway","pattern","finish_ref","texture_basis"}:
            raise IncompleteContract("Unknown material keys")
        if mat.get("texture_basis","local_cm") not in ("local_cm","component_uv_with_physical_scale","baked_atlas_metric"):
            raise IncompleteContract("Texture basis must retain physical pitch")
    return {"valid":True,"id":ref["id"],"stage_checked":stage,
            "inherited_parameter_values_checked":len(requested),"material_slots_checked":len(materials),
            "numeric_range_verified_for_future_form":False if not ref["source_numeric_bounds_complete"] else "source_bounds_available_in_native_blender_parameters_only",
            "can_render_in_threejs":False,"can_claim_model_completed":False,"requires_future_per_form_authoring":not ref["source_numeric_bounds_complete"]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["validate","complete-contract","sprint","describe","resolve","check-config"])
    p.add_argument("--family",default=None)
    p.add_argument("--form",default=None)
    p.add_argument("--json",default=None,help="Validated design-instance JSON, not a production API")
    p.add_argument("--stage",choices=["design","build","browser"],default="design")
    a=p.parse_args()
    try:
        if a.action=="validate":x=inventory_validate()
        elif a.action=="complete-contract":x=detailed_contract_validate()
        elif a.action=="sprint":x=sprint_validate()
        elif a.action=="describe":x=describe(a.family or "")
        elif a.action=="resolve":x=resolve_form(a.family or "",a.form or "")
        else:x=check_configuration(json.loads(a.json or "{}"),a.stage)
        print(json.dumps(x,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,KeyError,TypeError) as e:
        print(json.dumps({"valid":False,"error":str(e)}))
        return 2
if __name__=="__main__":raise SystemExit(main())
