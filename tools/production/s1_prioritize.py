#!/usr/bin/env python3
"""S1 canonical whole-home model authoring priority planner.

Pure planning only; no Blender invocation, task leasing, agent activation, or
asset publication. Reads the signed S0 catalog (1208 forms) and outputs a
reproducible ranked 1120 model authoring backlog plus 88 existing-source gates.

Priority and readiness are separate. Advanced geometry and installed space-shell
contracts are explicit prerequisites rather than automatically dispatchable tasks.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
CATALOG=ROOT/"catalog"

# Product impact weights are editorial, versioned S1 planning assumptions,
# not observed usage analytics. They can be reviewed without modifying S0.
CATEGORY_VALUE={
 "seating":60,"sleeping":58,"dining_tables":56,"occasional_tables":55,
 "storage":54,"workstations":52,"lighting":51,"soft_furnishings":49,
 "architectural_shell":50,"kitchen_systems":50,"circulation_accessibility":48,
 "safety_security":47,"bath_plumbing":46,"media_smart_home":46,
 "appliances":45,"climate_air":43,"outdoor_garden":43,"laundry_utility":42,
 "mirrors_art":42,"children_pets":41,"plants_floral":40,"tabletop":38,
 "accessories":35,"celebrations":25,
}
BASE_FORM_NAMES={
 "rect","round","simple","straight","single","two_seat","three_seat",
 "fixed","open","floor","dining","bed","wall_mount","freestanding",
 "panel","single_bowl","door","drawer","standard","single_door",
 "narrow","top","tabletop","modular","low","basic","full","wall","single_pole",
}
# These fields describe known spatial-installation rules that Mac must prove.
# They are not grounds to delete families or pretend source does not exist.
SPACE_SHELL_CATEGORIES={
 "architectural_shell","kitchen_systems","bath_plumbing",
 "circulation_accessibility","climate_air",
}
PRIORITY_BUCKETS=("P0","P1","P2","P3","P4")
S0_INPUTS=(
 "home_categories.v1.json","home_object_inventory.v1.json",
 "home_parameter_profiles.v1.json","home_parameter_ontology.v1.json",
 "s0_identity_decisions.v1.json",
)

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def js_digest(doc):
    raw=json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf8")).hexdigest()
def save(path,doc):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+".tmp")
    temp.write_text(json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    temp.replace(path)
def ensure(yes,msg):
    if not yes:raise ValueError("S1 input contract invalid: "+msg)
def git(arg):
    return subprocess.check_output(["git","-C",str(ROOT),"rev-parse",arg],
                                   text=True,timeout=8).strip()
def key(record):return record["item_id"]

def validate_s0(receipt, inventory, runtime):
    ensure(receipt["stage"]=="S0" and receipt["status"]=="signed_design_inventory",
           "S0 has not been signed")
    ensure(receipt["unresolved_S0_identity_decisions"]==0,
           "S0 unresolved name decisions")
    ensure(receipt["taxonomy"]["distinct_form_item_contracts"]==1208,
           "S0 reference model count mismatch")
    ensure(inventory["model_count"]==1208 and len(inventory["items"])==1208,
           "S0 item inventory count mismatch")
    ensure(len({x["item_id"] for x in inventory["items"]})==1208,
           "Duplicate Family/Form identity")
    ensure(runtime["form_count"]==len(runtime["forms"])==88,
           "S0 source parameter registry completeness mismatch")
    ensure(runtime["native_param_count"]==601,"Current native parameter snapshot mismatch")
    ensure(receipt["runtime_source_items_tree_oid"]==runtime["items_tree_oid"],
           "S0 runtime source mismatch")
    ensure(receipt["runtime_source_registry_blob_oid"]==runtime["registry_blob_oid"],
           "S0 registry code mismatch")
    if __package__:
        from .s0_source_extensions import verify_additive_tree
    else:
        from s0_source_extensions import verify_additive_tree
    try:
        verify_additive_tree(ROOT,runtime["items_tree_oid"],
                             git("HEAD:interior_engine/catalog/items"))
    except ValueError as exc:
        raise ValueError("S1 input contract invalid: Registry signed source"
                         " tree tampered (not an additive S3 extension)") from exc
    ensure(runtime["registry_blob_oid"]==git("HEAD:interior_engine/catalog/registry.py"),
           "Registry implementation changed since signed S0")
    for name in S0_INPUTS:
        ensure(js_digest(read(CATALOG/name))==receipt["source_input_sha256"][name],
               "S0 input changed since signoff: "+name)
    ensure(receipt["source_geometry"]["not_yet_registered"]==1120,
           "S0 source count mismatch")
    ensure(len(CATEGORY_VALUE)==24,"priority weights must account for all 24 categories")
    ensure({x["category"] for x in inventory["items"]}==set(CATEGORY_VALUE),
           "unweighted category in canonical inventory")

def roadmap_index(items):
    original=read(CATALOG/"model_roadmap.v1.json")["jobs"]
    decisions=read(CATALOG/"s0_identity_decisions.v1.json")
    mapping={x["task_id"]:x for x in decisions["decisions"]}
    refs={x["item_id"] for x in items}
    result=[]
    by_canonical=defaultdict(list)
    for j in original:
        canonical=(mapping[j["id"]]["canonical_ref"]
                   if j["id"] in mapping else j["family"]+"/"+j["form"])
        ensure(canonical in refs,"unreconciled roadmap task "+j["id"]+" "+canonical)
        d=mapping.get(j["id"],{})
        row={"legacy_task_id":j["id"],"legacy_requested_item":j["family"]+"/"+j["form"],
             "canonical_item":canonical,
             "identity_resolution":d.get("decision","same_canonical_form"),
             "legacy_priority":j["priority"],
             "legacy_status_is_not_dispatch_authority":j["status"],
             "requires_scene_assembly":d.get("decision") in ("scene_composition_only","compose_existing_items")}
        by_canonical[canonical].append(row)
        result.append(row)
    ensure(len(result)==37 and len({j["legacy_task_id"] for j in result})==37,
           "37 original task IDs must reconcile")
    ensure(len(mapping)==29 and set(mapping)=={j["legacy_task_id"] for j in result
                                             if j["identity_resolution"]!="same_canonical_form"},
           "all 29 S0 identity decisions must reconcile")
    return result,by_canonical

def pick_seed(family_rows, already_source):
    """Choose one family base form for missing Family, do not create 1120 generators."""
    anchors={}
    for fam,rows in family_rows.items():
        if fam in already_source:continue
        def score(row):
            f=row["form"]
            # Prefer a simpler unblocked geometry for initial family bootstrap.
            ext=row["_advanced_count"]
            space=row["_space_required"]
            return (space+bool(ext),ext,-int(f in BASE_FORM_NAMES),
                    len(f),f)
        anchors[fam]=min(rows,key=score)["item_id"]
    return anchors

def plan():
    receipt=read(CATALOG/"s0_acceptance_receipt.v1.json")
    inventory=read(CATALOG/"s0_item_model_inventory.v1.json")
    runtime=read(CATALOG/"s0_runtime_source_parameter_snapshot.v1.json")
    validate_s0(receipt,inventory,runtime)
    original_tasks,legacy_map=roadmap_index(inventory["items"])
    ext=read(CATALOG/"parametric_extensions.v1.json")
    advanced=set(ext["geom_extensions"])
    advanced_materials=set(ext["material_families"])
    current_families={f["family"] for f in runtime["forms"]}
    current_categories={f["category"] for f in inventory["items"]
                         if f["source_status"]!="requires_new_model_source"}
    rows=[]
    for item in inventory["items"]:
        d=dict(item)
        needed=set(item["geometry_operations_required"])
        adv=sorted(needed&advanced)
        material=sorted(set(item.get("material_slots",[]))&advanced_materials) if isinstance(item.get("material_slots"),list) else []
        space=item["category"] in SPACE_SHELL_CATEGORIES
        d["_advanced_count"]=len(adv)
        d["_space_required"]=int(space)
        d["_advanced"]=adv
        d["_material_extension_candidate"]=material
        rows.append(d)
    by_family=defaultdict(list)
    for r in rows:by_family[r["family"]].append(r)
    seed=pick_seed(by_family,current_families)
    results=[]
    for x in rows:
        ref=x["item_id"]
        old=legacy_map[ref]
        missing=x["source_status"]=="requires_new_model_source"
        geometry=x["_advanced"]
        space=bool(x["_space_required"])
        mat=x["_material_extension_candidate"]
        reasons=[]
        if missing:
            if geometry:reasons.extend("geometry_schema_only:"+v for v in geometry)
            if space:reasons.append("mac_space_shell_installation_rules")
        bootstrap=seed.get(x["family"])
        if missing and bootstrap and bootstrap!=ref:
            reasons.append("family_generator_bootstrap:"+bootstrap)
        if not missing:
            work="source_registered_rename" if x["source_status"]=="source_registered_rename_required" else "source_registered_existing"
            tier="P0"
        elif geometry or space:
            work="blocked_dependency"
            tier="P4"
        else:
            work="new_form_source_needed"
            tier=None
        # Explicit versioned deterministic heuristic. This is a planning score,
        # not model quality or user request count.
        score=CATEGORY_VALUE[x["category"]]
        components={"category_value":score}
        modifiers=[
          ("family_has_existing_generator",11 if x["family"] in current_families else 0),
          ("first_form_of_unbuilt_family",14 if bootstrap==ref else 0),
          ("category_has_no_registered_models",8 if x["category"] not in current_categories else 0),
          ("simple_or_base_form",8 if x["form"] in BASE_FORM_NAMES else 0),
          ("legacy_P1",12 if any(t["legacy_priority"]=="P1" for t in old) else 0),
          ("legacy_P2",6 if any(t["legacy_priority"]=="P2" for t in old) else 0),
          ("specialized_geometry_effort",-10 if geometry else 0),
          ("mac_space_rules_effort",-8 if space else 0),
          ("material_extension_review",-3 if mat else 0),
          ("complex_topology_requires_more_QA",-14 if x["form"] in {"modular","L_corner","U_shape","curved","sleeper","recliner","folding","spiral","articulated","multi"} else 0),
          ("safety_appearance_is_not_safety_certification",-12 if x["category"]=="safety_security" else 0),
        ]
        for name,value in modifiers:
            score+=value
            components[name]=value
        if missing and tier is None:
            if score>=70:tier="P1"
            elif score>=55:tier="P2"
            else:tier="P3"
        # Readiness: blocked if mandatory geometry/space prerequisites exist;
        # family bootstrap must be established first for subsequent forms.
        if not missing:status="registered_source_needs_technical_and_visual_QA"
        elif geometry or space:status="blocked_foundation"
        elif bootstrap and bootstrap!=ref:status="await_family_generator"
        else:status="eligible_for_S3_after_S1_acceptance"
        results.append({
          "item_id":ref,
          "priority":tier,"priority_score":score,"priority_components":components,
          "status":status,"work_kind":work,
          "category":x["category"],"subcategory":x.get("subcategory"),
          "family":x["family"],"form":x["form"],
          "source_status":x["source_status"],
          "source_registry_ref":x["source_registry_ref"],
          "existing_family_source":x["family"] in current_families,
          "family_bootstrap_item":bootstrap,
          "has_advanced_geometry_prerequisite":bool(geometry),
          "advanced_geometry_required":geometry,
          "requires_mac_space_shell":space,
          "material_extension_review":mat,
          "dependency_gates":reasons,
          "source_parameter_count":x["source_param_count"],
          "legacy_roadmap_tasks":[t["legacy_task_id"] for t in old],
          "authoring_actor":"ChatGPT",
          "execution_node":"Windows_Blender_when_S3_source_ready",
          "form_output_contract":"S3 source module + registry spec + source commit; S4/S5 independent GLB technical QA",
          "approval_required":True,
        })
    rank={"P0":0,"P1":1,"P2":2,"P3":3,"P4":4}
    results.sort(key=lambda j:(rank[j["priority"]],-j["priority_score"],j["item_id"]))
    for i,r in enumerate(results,1):r["priority_order"]=i
    missing=[x for x in results if x["source_status"]=="requires_new_model_source"]
    ensure(len(results)==1208 and len(missing)==1120,"S1 full coverage missing")
    ensure(sum(j["priority"]=="P0" for j in results)==88,"S1 P0 count")
    ensure(len({j["item_id"] for j in results})==1208,"S1 identity duplication")
    ensure(len({j["item_id"] for j in missing})==1120,"duplicate new model task")
    bucket=Counter(j["priority"] for j in results)
    status=Counter(j["status"] for j in results)
    geomblocked=sum(bool(x["has_advanced_geometry_prerequisite"]) for x in missing)
    spaceblocked=sum(bool(x["requires_mac_space_shell"]) for x in missing)
    with_family=sum("family_generator_bootstrap:" in " ".join(x["dependency_gates"]) for x in missing)
    catcounts={}
    for cat in CATEGORY_VALUE:
        subset=[x for x in results if x["category"]==cat]
        catcounts[cat]={
          "total":len(subset),
          "registered":sum(x["priority"]=="P0" for x in subset),
          "new":sum(x["priority"]!="P0" for x in subset),
          "priority":dict(Counter(x["priority"] for x in subset)),
          "blocked_foundation":sum(x["status"]=="blocked_foundation" for x in subset)}
    grouped_by_family=Counter(x["family"] for x in missing)
    first_batch=[]
    batch_categories=Counter()
    batch_families=set()
    for candidate in results:
        if candidate["priority"]!="P1" or candidate["status"]!="eligible_for_S3_after_S1_acceptance":continue
        if batch_categories[candidate["category"]]>=2 or candidate["family"] in batch_families:continue
        first_batch.append(candidate["item_id"])
        batch_families.add(candidate["family"])
        batch_categories[candidate["category"]]+=1
        if len(first_batch)==12:break
    ensure(len(first_batch)==12,"Could not produce 12 diversified first pilot candidates")
    plan_doc={
      "schema_version":1,"stage":"S1","status":"ranked_not_dispatched",
      "generated_at":datetime.now(timezone.utc).isoformat(),
      "s0_source_manifest":"catalog/s0_item_model_inventory.v1.json",
      "s0_acceptance_digest":js_digest(receipt),
      "s0_baseline_git_commit":git("HEAD"),
      "source_geometry_item_tree_oid":runtime["items_tree_oid"],
      "priority_policy_version":"whole_home_priorities_20261112_v1",
      "scope":"All 1208 reference form model records; 88 already registered need QA/one rename, 1120 unbuilt",
      "counts":{
        "catalog_item_records":1208,"registered_source_needs_QA":88,
        "missing_new_model_sources":1120,
        "candidate_families":500,
        "families_with_registered_sources":len(current_families),
        "families_without_sources":len(set(x["family"] for x in missing)-current_families),
        "new_family_generator_bootstrap_candidates":len(seed),
        "new_source_forms_with_advanced_geometry_requirements":geomblocked,
        "new_source_forms_with_mac_space_shell_requirements":spaceblocked,
        "new_form_family_generator_dependents":with_family,
        "priority_tiers":dict(bucket),
        "readiness_states":dict(status)},
      "category_workload":catcounts,
      "suggested_first_12_cross_category_pilot":first_batch,
      "ranking_rules":{
        "category_weights":CATEGORY_VALUE,
        "P1_score_min":70,"P2_score_min":55,
        "P3":"all other unblocked forms",
        "P4":"mandatory inherited geometry extension or Mac spatial contract not verified",
        "P0":"existing source requires independent QA and canonical registry rename",
        "unclaimed":True,
        "priority_not_execution_permission":True,
        "family_bootstrap_first":True,
        "forbid_dimension_as_new_form":True},
      "tasks":results}
    rec={"schema_version":1,"stage":"S1","status":"planning_complete_not_automatically_dispatched",
         "generated_at":plan_doc["generated_at"],
         "s0_source_digest":js_digest(receipt),
         "s1_plan_file":"catalog/s1_priority_plan.v1.json",
         "s1_roadmap_file":"catalog/s1_legacy_roadmap_reconciliation.v1.json",
         "prioritized_items":1208,"new_form_tasks":1120,"existing_source_tasks":88,
         "P0":["existing source QA and one canonical source rename"],
         "S2_requires_explicit_queue_migration":True,
         "S2_existing_37_item_legacy_queue_is_stale":True,
         "AI_automatically_launched":False,
         "asset_published":False}
    reconciliation={
        "schema_version":1,"stage":"S1","original_roadmap_count":37,
        "identity_decisions_count":29,
        "mapped_to_canonical":37,
        "S2_new_form_task_count_not_37":True,
        "notes":"All old IR task IDs are references only, not independent production task IDs.",
        "tasks":[{**r,"actual_source_registered":next(t["priority"]=="P0"
                    for t in results if t["item_id"]==r["canonical_item"])}
                 for r in original_tasks]}
    return plan_doc,reconciliation,rec

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--out",default=str(CATALOG))
    args=p.parse_args(argv)
    try:
        plan_doc,reconciled,receipt=plan()
        out=Path(args.out)
        save(out/"s1_priority_plan.v1.json",plan_doc)
        save(out/"s1_legacy_roadmap_reconciliation.v1.json",reconciled)
        save(out/"s1_acceptance_receipt.v1.json",receipt)
        print(json.dumps({"ok":True,"counts":plan_doc["counts"],
                         "top_10_unbuilt":[{"id":x["item_id"],
                             "priority":x["priority"],"score":x["priority_score"],
                             "status":x["status"]} for x in plan_doc["tasks"] if x["priority"]!="P0"][:10]},
                         ensure_ascii=False))
        return 0
    except (ValueError,AssertionError,KeyError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False),file=sys.stderr)
        return 2

if __name__=="__main__":sys.exit(main())
