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

from functools import lru_cache
from collections import Counter
import copy
import json
import hashlib
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
if (HERE/".parameter_apply.pending").exists():
    raise RuntimeError("Interrupted parameter registry update; recover before serving")
from parameter_compiler import resolve as resolve_compiled, digest as compiler_digest
# Production Vercel never parses the full native or compiled Form dictionary;
# it loads the global index and only the needed per-Family recipe shard.
USE_SHARDS=(os.getenv("INTERIOR_PARAMETER_REGISTRY_MODE")=="sharded"
            or os.getenv("VERCEL_ENV") in ("production","preview"))
if USE_SHARDS:
    SHARD_ROOT=HERE/"parameter_registry"
    with (SHARD_ROOT/"index.v1.json").open(encoding="utf-8") as fh:
        SHARD_INDEX=json.load(fh)
    if SHARD_INDEX.get("schema_version")!=1:
        raise RuntimeError("Unsupported sharded parameter index")
    SOURCE_DOCUMENT={
        "source_git_commit":SHARD_INDEX["source_git_commit"],
        "blender_version":SHARD_INDEX["source_blender_version"],
        "native_param_count":SHARD_INDEX["source_native_param_count"],
    }
    SOURCE_INDEX={(family,form):None
                  for family,profile in SHARD_INDEX["families"].items()
                  for form in profile["forms"]}
    COMPILED_PARAMETERS={"version":1,"source_sha256":SHARD_INDEX["source_sha256"],
                         "metrics":{"forms":len(SOURCE_INDEX)}}
else:
    SHARD_INDEX=None
    with (HERE/"compiled_parameter_registry.v1.json").open(encoding="utf-8") as fh:
        COMPILED_PARAMETERS=json.load(fh)
    with (HERE/"source_form_parameters.v1.json").open(encoding="utf-8") as fh:
        SOURCE_DOCUMENT=json.load(fh)
    if SOURCE_DOCUMENT.get("schema_version")!=1:
        raise RuntimeError("Unsupported native Blender parameter catalog")
    SOURCE_INDEX={(r["family"],r["form"]):r for r in SOURCE_DOCUMENT["forms"]}
    assert len(SOURCE_INDEX)==SOURCE_DOCUMENT["count"]
    assert sum(len(r["params"]) for r in SOURCE_DOCUMENT["forms"])==SOURCE_DOCUMENT["native_param_count"]
    if COMPILED_PARAMETERS["source_sha256"]!=compiler_digest(SOURCE_DOCUMENT):
        raise RuntimeError("P1 parameter compiler source hash mismatch")
    if len(COMPILED_PARAMETERS["forms"])!=len(SOURCE_INDEX):
        raise RuntimeError("P1 compiled Form set differs from Blender registry")

_MIGRATIONS_FILE=HERE/"parameter_contract_migrations.v1.json"
CONTRACT_MIGRATIONS=(json.loads(_MIGRATIONS_FILE.read_text(encoding="utf-8")).get("migrations",[])
                     if _MIGRATIONS_FILE.is_file() else [])

with (HERE/"material_inventory.v1.json").open(encoding="utf-8") as fh:
    MATERIAL_DOCUMENT=json.load(fh)
if MATERIAL_DOCUMENT.get("schema_version")!=1:
    raise RuntimeError("Unsupported published material inventory")
MATERIAL_INDEX={(r["family"],r["form"],r["glb_sha256"]):r
                for r in MATERIAL_DOCUMENT["assets"]}
assert len(MATERIAL_INDEX)==len(MATERIAL_DOCUMENT["assets"])

# A material's opaque colour is an editable *visual* channel; this does not
# authorize replacement of its physical material family or prove structural
# safety. Mirrors/illuminants cannot simply be tinted like opaque paint.
NON_TINTABLE={"mirror","bulb_opal","flame"}
MAX_MATERIAL_COLORS=16


def native_form(family: str,form: str) -> dict | None:
    if (family,form) not in SOURCE_INDEX:return None
    if USE_SHARDS:
        return {"family":family,"form":form,"params":_resolved_native(family,form)}
    return SOURCE_INDEX[(family,form)]


@lru_cache(maxsize=128)
def _shard(family:str)->dict:
    if not USE_SHARDS:raise RuntimeError("Not in shard mode")
    if family not in SHARD_INDEX["families"]:raise KeyError(family)
    path=SHARD_ROOT/"families"/(family+".json")
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHARD_INDEX["families"][family].get("shard_sha256"):
        raise RuntimeError("Parameter shard content hash mismatch: "+family)
    data=json.loads(raw)
    if data.get("version")!=1 or data.get("family")!=family:
        raise RuntimeError("Untrusted parameter shard: "+family)
    if set(data["forms"])!=set(SHARD_INDEX["families"][family]["forms"]):
        raise RuntimeError("Parameter shard Form inventory mismatch")
    return data


@lru_cache(maxsize=2048)
def _resolved_native(family: str,form: str) -> dict:
    if USE_SHARDS:
        profile=SHARD_INDEX["families"][family]
        registry={
            "version":1,
            "global_parameters":SHARD_INDEX["global_parameters"],
            "families":{family:{"traits":profile["traits"],"shared":profile["shared"]}},
            "forms":{family+"/"+name:entry
                     for name,entry in _shard(family)["forms"].items()},
        }
        return resolve_compiled(registry,family,form)
    return resolve_compiled(COMPILED_PARAMETERS,family,form)


def native_descriptors(family: str,form: str) -> dict | None:
    if (family,form) not in SOURCE_INDEX:return None
    return _resolved_native(family,form)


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
    migrations=[{"id":m["id"],"param":m["param"],
                 "contract_version_from":m["contract_version_from"],
                 "contract_version_to":m["contract_version_to"],
                 "numeric_behavior":m["numeric_behavior"],
                 "legacy_description":m["legacy_description"]}
                for m in CONTRACT_MIGRATIONS if (m["family"],m["form"])==(family,form)]
    extra={"contract_version":max(m["contract_version_to"] for m in migrations),
           "contract_migrations":migrations} if migrations else {}
    return {
        **extra,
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
    """Constant-size startup summary: 100k Forms must NOT grow this response."""
    import engine
    published=[a for a in engine.MANIFEST["assets"]
               if a.get("reviewed") and a.get("public_url")]
    return {
        "mode":"native_form_registry_plus_approved_glb_runtime",
        "hierarchy":"global / trait / family / form_recipe / instance",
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
        "generation_pipeline":"Blender -> geometry/visual QA -> independent approval -> CDN publish",
        "design_only_s0_forms":1208,
        "discovery":{
            "mode":"progressive_MCP_resource_templates",
            "search_uri_template":"interior://catalog/search/{query}",
            "family_uri_template":"interior://catalog/family/{family}/{offset}",
            "form_uri_template":"interior://catalog/form/{family}/{form}",
            "http_search":"/api/catalog/search?q=...",
            "http_family":"/api/catalog/family/{family}?offset=0",
            "http_form":"/api/catalog/form/{family}/{form}",
            "max_search_results":8,
            "note":"Only selected Form Schema is transmitted. Design-only candidates are never presented as published GLBs.",
        },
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
