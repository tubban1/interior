"""Interior's single source for actual *runtime* parameter capability truth.

Source model parameters are the typed Blender catalog_index records, not
invented Agent schema fields. Every published GLB currently represents one
fully instantiated parameter tuple. Its exact GLB material slots are audited
and fingerprinted in material_inventory.v1.json. Runtime colors may change
without rebaking geometry; dimension, topology, material type, mechanism,
accessory and other generator values need a matching *approved* tier or a
future Blender-authoring + human-review + publish cycle.

The 1208 design-only S0 archetypes/semantic contract are NOT Blender runtime.
Neither this module nor the Vercel process creates fake geometry.
"""
from __future__ import annotations

from collections import Counter
import copy
import json
import hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parent
with (HERE/"material_inventory.v1.json").open(encoding="utf-8") as fh:
    MATERIAL_DOCUMENT=json.load(fh)
if MATERIAL_DOCUMENT.get("schema_version")!=1:
    raise RuntimeError("Unsupported published material inventory")
MATERIAL_INDEX={(r["family"],r["form"],r["glb_sha256"]):r
                for r in MATERIAL_DOCUMENT["assets"]}
assert len(MATERIAL_INDEX)==len(MATERIAL_DOCUMENT["assets"])
with (HERE/"source_form_parameters.v1.json").open(encoding="utf-8") as fh:
    SOURCE_DOCUMENT=json.load(fh)
if SOURCE_DOCUMENT.get("schema_version")!=1:
    raise RuntimeError("Unsupported native Blender parameter catalog")
SOURCE_INDEX={(r["family"],r["form"]):r for r in SOURCE_DOCUMENT["forms"]}
assert len(SOURCE_INDEX)==SOURCE_DOCUMENT["count"]
assert sum(len(r["params"]) for r in SOURCE_DOCUMENT["forms"])==SOURCE_DOCUMENT["native_param_count"]

# A material's opaque colour is an editable *visual* channel; this does not
# authorize replacement of its physical material family or prove structural
# safety. Mirrors/illuminants cannot simply be tinted like opaque paint.
NON_TINTABLE={"mirror","bulb_opal","flame"}
MAX_MATERIAL_COLORS=16


def native_form(family: str,form: str) -> dict | None:
    return SOURCE_INDEX.get((family,form))


def native_descriptors(family: str,form: str) -> dict | None:
    value=native_form(family,form)
    return value["params"] if value else None


def _normalize_source_params(family: str,form: str,requested: dict | None,
                             defaults: dict | None = None) -> dict:
    import engine
    spec=native_descriptors(family,form)
    if spec is None:
        raise engine.CloudError("UNKNOWN_FORM","No Blender-authored model exists for family/form")
    if requested is None:requested={}
    if not isinstance(requested,dict):
        raise engine.CloudError("INVALID_PARAMS","params must be an object")
    engine.reject_coordinates(requested)
    unknown=set(requested)-set(spec)
    if unknown:
        raise engine.CloudError("UNKNOWN_PARAMETER","Unknown parameters: "+", ".join(sorted(unknown)))
    defaults=defaults or {}
    values={}
    for name,descriptor in spec.items():
        val=requested.get(name,defaults.get(name,descriptor["default"]))
        typ=descriptor["type"]
        if typ=="number":
            valid=type(val) in (int,float)
        elif typ=="integer":
            valid=type(val) is int
        elif typ=="boolean":
            valid=type(val) is bool
        else:
            valid=type(val) is str
        if not valid:
            raise engine.CloudError("INVALID_TYPE","Invalid Blender parameter type: "+name)
        if typ in ("number","integer"):
            if not __import__("math").isfinite(val):
                raise engine.CloudError("INVALID_TYPE","Non-finite Blender numeric parameter: "+name)
            if not (descriptor.get("minimum",float("-inf")) <= val
                    <= descriptor.get("maximum",float("inf"))):
                raise engine.CloudError("PARAM_OUT_OF_RANGE","Outside Blender source range: "+name)
        if "enum" in descriptor and val not in descriptor["enum"]:
            raise engine.CloudError("INVALID_ENUM","Unavailable Blender enum value: "+name)
        values[name]=val
    return values


def profile(asset: dict) -> dict | None:
    if not asset or asset.get("reviewed") is not True or not asset.get("public_url"):
        return None
    row=MATERIAL_INDEX.get((asset.get("family"),asset.get("form"),asset.get("glb_sha256")))
    if row is None or row.get("asset_id")!=asset.get("id"):
        return None
    return row


def editable_slots(asset: dict) -> dict[str,str]:
    audited=profile(asset)
    if audited is None:return {}
    return {m["material"].removeprefix("Interior/"):m["material"]
            for m in audited["materials"]
            if m["opaque"] and m["material"].removeprefix("Interior/") not in NON_TINTABLE}


def slot_controls(asset: dict) -> list[dict]:
    """Exact exposed channel IDs and honest capability statuses for a GLB."""
    audited=profile(asset)
    if audited is None:return []
    out=[]
    for m in audited["materials"]:
        name=m["material"].removeprefix("Interior/")
        editable=m["opaque"] and name not in NON_TINTABLE
        out.append({
            "slot":name,
            "material_family":name,
            "color_edit": "ready" if editable else "requires_material_renderer_review",
            "physical_material_replace": "requires_blender_build_and_qa",
            "has_texture":m["has_base_color_texture"],
            "has_normal_map":m["has_normal_map"],
            "roughness":m["roughness"],
            "metallic":m["metallic"],
        })
    return out


def parameter_contract(family: str, form: str, current_params: dict | None = None) -> dict:
    import engine
    source=native_form(family,form)
    if source is None:
        raise engine.CloudError("UNKNOWN_FORM","No authored Blender form exists")
    published=[a for a in engine.TIERS.get((family,form),())
               if a.get("reviewed") and a.get("public_url")]
    frozen=engine.ENTRIES.get((family,form))
    defaults=(frozen or {}).get("default_params",{})
    current=_normalize_source_params(family,form,current_params,defaults)
    chosen=next((a for a in published if a["params"]==current),None)
    slots=slot_controls(chosen) if chosen else []
    params={}
    for name,description in source["params"].items():
        available=sorted({json.dumps(a["params"][name],sort_keys=True) for a in published
            if all(a["params"][k]==v for k,v in current.items() if k!=name)})
        values=[json.loads(x) for x in available]
        descriptor={k:copy.deepcopy(v) for k,v in description.items()
              if k in ("type","unit","description","default","minimum","maximum","enum")}
        descriptor["current"]=current[name]
        descriptor["renderable_values"]=values
        descriptor["runtime_mode"]="published_tier_only"
        descriptor["other_valid_values"]="requires_blender_build_and_qa"
        params[name]=descriptor
    return {
        "family":family, "form":form,
        "source":"live_Blender_registry_snapshot",
        "source_parameters":params,
        "source_param_count":len(params),
        "published_tiers":len(published),
        "current_tier_published":chosen is not None,
        "current_material_slots":slots,
        "material_color_runtime":"audited_opaque_slots_only",
        "generator_runtime":"Blender offline, not in Vercel",
        "unpublished_parameter_combination_policy":"needs_generation_no_mutation",
    }


def capability_summary() -> dict:
    import engine
    published=[a for a in engine.MANIFEST["assets"]
               if a.get("reviewed") and a.get("public_url")]
    published_index={(a["family"],a["form"]):a for a in published}
    all_forms=[]
    for key,source in sorted(SOURCE_INDEX.items()):
        a=published_index.get(key)
        all_forms.append({
            "family":key[0],"form":key[1],
            "native_parameters":list(source["params"]),
            "published_tiers":len([x for x in published
                  if (x["family"],x["form"])==key]),
            "runtime_geometry":"published_tiers_only" if a else "source_only",
            "audited_material_colors":len(editable_slots(a)) if a else 0,
        })
    return {
        "mode":"native_form_registry_plus_approved_glb_runtime",
        "hierarchy":"category / optional subcategory / family / form / parameter",
        "source_registered_forms":len(SOURCE_INDEX),
        "source_registered_families":len({x[0] for x in SOURCE_INDEX}),
        "native_source_parameters":SOURCE_DOCUMENT["native_param_count"],
        "source_blender_version":SOURCE_DOCUMENT["blender_version"],
        "published_material_assets_audited":len(MATERIAL_INDEX),
        "published_glb_tiers":len(published),
        "material_channels_verified":sum(len(x["materials"]) for x in MATERIAL_DOCUMENT["assets"]),
        "runtime_color_edits":"per-item material_colors on audited opaque material slots",
        "runtime_geometry_edits":"existing exact approved GLB parameter tuples ONLY",
        "nonrenderable_source_valid_params":"requires_generation_no_mutation",
        "generation_pipeline":"Blender source -> GLB -> bbox/geometry QA -> visual QA -> approval -> CDN publication -> manifest",
        "design_only_s0_forms":1208,
        "design_only_note":"S0 taxonomy and inherited parameter semantics are authoring contracts, not Blender/browser model implementations",
        "catalog_forms":all_forms,
    }


def needs_generation(family: str, form: str, requested_params: dict) -> dict:
    contract=parameter_contract(family,form,requested_params)
    request={
        "schema_version":1,
        "family":family,"form":form,
        "params":copy.deepcopy(requested_params),
        "blender_source_commit":SOURCE_DOCUMENT["source_git_commit"],
        "publication_policy":"candidate_then_independent_qa_admission_required",
    }
    encoded=json.dumps(request,ensure_ascii=False,sort_keys=True,
                       separators=(",",":")).encode("utf-8")
    request["fingerprint_sha256"]=hashlib.sha256(encoded).hexdigest()
    return {
        "ok":True,
        "status":"needs_generation",
        "saved":False,
        "reason":"parameter_variant_not_published",
        "family":family,"form":form,
        "requested_parameters":copy.deepcopy(requested_params),
        "generation_request":request,
        "queued":False,
        "required_workflow":"Blender generate -> geometry/visual QA -> human approval -> publish verified GLB -> retry",
        "source_parameters":contract["source_parameters"],
        "published_tiers":contract["published_tiers"],
        "question":"This is a valid authored parameter combination but there is no approved rendered GLB. Do not claim it was applied until generation and publication finish.",
    }
