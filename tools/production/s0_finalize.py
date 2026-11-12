#!/usr/bin/env python3
"""Freeze S0 item/form inventory, without creating Blender/GLB or approving assets.

Input: source-owned taxonomy/identity JSON + actual Blender registry params snapshot.
Output: canonical 1208 individual item-model contracts, 88 source spec receipts.
S0 closure means classification, identity, generic typed parameter vocabulary and
source scopes are complete. Per-form numeric authoring + 3D rendering are S3+.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from . import s0_canonical as core

ROOT=Path(__file__).resolve().parents[2]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def normalized_json_sha(path):
    """OS-independent semantic hash: no CRLF/LF or JSON whitespace drift."""
    document=json.loads(path.read_text(encoding="utf-8-sig"))
    return hashlib.sha256(json.dumps(document,sort_keys=True,separators=(",",":"),
                                     ensure_ascii=False).encode("utf8")).hexdigest()
def list_key(x):return x["family"]+"/"+x["form"]
def finalize(runtime_file,output_root):
    if not runtime_file.exists():raise ValueError("Real current Blender registry snapshot required")
    run=json.loads(runtime_file.read_text(encoding="utf-8-sig"))
    require=core.require
    require(run["blender_version"]=="5.2.3","unsupported Blender release")
    require(run["items_tree_oid"]==subprocess.check_output(
        ["git","-C",str(ROOT),"rev-parse","HEAD:interior_engine/catalog/items"],text=True).strip(),
        "runtime item source tree differs from current HEAD")
    require(run["registry_blob_oid"]==subprocess.check_output(
        ["git","-C",str(ROOT),"rev-parse","HEAD:interior_engine/catalog/registry.py"],text=True).strip(),
        "runtime registry implementation differs from current HEAD")
    assert run.get("form_count")==len(run["forms"])==88
    assert run.get("family_count")==46
    assert len({list_key(x) for x in run["forms"]})==88
    assert sum(len(x.get("params",{})) for x in run["forms"])==601
    for f in run["forms"]:
        assert len(f["params"])==f["param_count"]
        for name,spec in f["params"].items():
            require(spec.get("type") and "default" in spec,
                    "runtime parameter descriptor lacks type or default: "+list_key(f)+"/"+name)
            if spec["type"] in ("number","integer"):
                require("minimum" in spec and "maximum" in spec,
                        "numeric bounds absent from real source: "+list_key(f)+"/"+name)
    canonical=core.build(runtime_file)
    decisions=core.load("s0_identity_decisions.v1.json")
    counts=canonical["totals"]
    require(counts["candidate_form_count"]==1208,"candidate topology count")
    require(counts["roadmap_identity_decisions_approved"]==29,"roadmap review coverage")
    native_run={list_key(x):x for x in run["forms"]}
    inverse_migration={x["canonical_ref"]:x["runtime_ref"]
                       for x in decisions["source_id_migration"]}
    refs=set()
    rows=[]
    for fam in canonical["families"]:
        for form in fam["forms"]:
            ref=fam["family"]+"/"+form["id"]
            require(ref not in refs,"canonical duplicate "+ref)
            refs.add(ref)
            source_ref=ref if ref in native_run else inverse_migration.get(ref)
            source=native_run.get(source_ref)
            if source_ref and not source:raise ValueError("source migration missing "+source_ref)
            status=("source_registered_canonical" if source and ref==source_ref else
                    "source_registered_rename_required" if source else
                    "requires_new_model_source")
            rows.append({
              "item_id":ref,"category":fam["category"],
              **({"subcategory":fam["subcategory"]} if fam["subcategory"] else {}),
              "family":fam["family"],"form":form["id"],
              "source_status":status,
              "source_registry_ref":source_ref if source else None,
              "source_param_count":len(source["params"]) if source else 0,
              "generic_semantic_keys":fam["required_parameter_names"],
              "material_slots":fam["material_slots"],
              "supported_candidate_environments":fam["environments"],
              "geometry_operations_required":fam["geometry_operations"],
              "form_parameter_numeric_authoring":"source_registry_verified" if source else "S3_form_authoring_required",
              "model_reference_count":1,
              "same_generator_may_serve_multiple_forms":True,
              "GLB_export_or_publish_approved":False,
            })
    require(len(rows)==len(refs)==1208,"1208 unique model reference contracts")
    states=Counter(x["source_status"] for x in rows)
    require(states=={"source_registered_canonical":87,
                     "source_registered_rename_required":1,
                     "requires_new_model_source":1120},
            "S0 source ledger mismatch: "+str(states))
    canon_by_id={x["item_id"]:x for x in rows}
    for d in decisions["decisions"]:
        require(d["canonical_ref"] in canon_by_id,"mapped identity missing")
    receipt={
      "schema_version":3,"stage":"S0","status":"signed_design_inventory",
      "generated_at":datetime.now(timezone.utc).isoformat(),
      "source_input_digest_method":"canonical_sorted_JSON_UTF8_SHA256_cross_platform",
      "source_input_sha256":{
           name:normalized_json_sha(ROOT/"catalog"/name)
           for name in ("home_categories.v1.json","home_object_inventory.v1.json",
             "home_parameter_profiles.v1.json","home_parameter_ontology.v1.json",
             "s0_identity_decisions.v1.json")},
      "taxonomy":{"categories":24,"optional_subcategories":20,"families":500,
                  "distinct_form_item_contracts":1208,"shared_typed_semantic_keys":173},
      "source_geometry":{"blender_registered_forms":88,"registered_exact":87,
                         "registered_rename_required":1,"not_yet_registered":1120,
                         "native_source_parameter_descriptors":601,
                         "source_form_runtime_param_snapshots":88},
      "identity":{"reconciled_roadmap_ids":29,
                  "mapped_to_existing":27,"new_topologies_added":2,
                  "real_scene_composition_no_new_item":2},
      "scope":{
        "S0_taxonomy_identity_and_typed_semantics_frozen":True,
        "S3_numeric_ranges_and_material_binding_per_form_deferred":True,
        "Blender_source_rendered_or_QA_approved_by_S0":False,
        "browser_runtime_and_form_specific_bounds_are_S0_requirements":False,
        "asset_published_by_S0":False},
      "authoritative_source_files":["catalog/home_categories.v1.json",
        "catalog/home_object_inventory.v1.json","catalog/home_parameter_profiles.v1.json",
        "catalog/home_parameter_ontology.v1.json","catalog/s0_identity_decisions.v1.json"],
      "runtime_source_items_tree_oid":run["items_tree_oid"],
      "runtime_source_registry_blob_oid":run["registry_blob_oid"],
      "inventory_file":"catalog/s0_item_model_inventory.v1.json",
      "current_registry_param_file":"catalog/s0_runtime_source_parameter_snapshot.v1.json",
      "unresolved_S0_identity_decisions":0,
      "S1_consumption_gate":"S1 must read this canonical inventory and remap old roadmap before any S2 claims."
    }
    current_params={
      "schema_version":1,
      "status":"read_only_source_evidence_not_runtime_source_of_truth",
      "blender_version":run["blender_version"],
      "items_tree_oid":run["items_tree_oid"],
      "registry_blob_oid":run["registry_blob_oid"],
      "source_commit":run["source_commit"],
      "family_count":46,"form_count":88,
      "native_param_count":601,
      "forms":[{"family":f["family"],"form":f["form"],
                "generator":f["generator"],"params":f["params"]}
               for f in sorted(run["forms"],key=list_key)]}
    item_doc={
      "schema_version":1,
      "status":"S0_canonical_design_item_models_not_built_assets",
      "model_count":len(rows),
      "one_reference_geometry_per_distinct_form":True,
      "form_ids_not_size_or_material_variants":True,
      "reference_models_can_share_generator_implementations":True,
      "source_ownership":"catalog/home_object_inventory.v1.json+catalog/home_parameter_profiles.v1.json",
      "items":sorted(rows,key=lambda f:f["item_id"])}
    output_root.mkdir(parents=True,exist_ok=True)
    # Freeze derived files in Git catalog for Mac and Windows consumers; no GLB binary.
    for name,doc in (
      ("s0_item_model_inventory.v1.json",item_doc),
      ("s0_runtime_source_parameter_snapshot.v1.json",current_params),
      ("s0_acceptance_receipt.v1.json",receipt)):
        core.dump(ROOT/"catalog"/name,doc)
    core.dump(output_root/"s0_final_receipt.json",receipt)
    print(json.dumps({"ok":True,"forms":len(rows),"model_candidates":dict(states),
         "shared_ontology":173,"native_params":601,"roadmap":29,
         "source_sha":sha(runtime_file)},ensure_ascii=False))
    return receipt

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--runtime",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args(argv)
    try:finalize(args.runtime.resolve(),args.out.resolve());return 0
    except (ValueError,AssertionError,KeyError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
