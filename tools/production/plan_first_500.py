#!/usr/bin/env python3
"""Rank all 2,973 open-world Family candidates and plan exactly 500 NEW
independent first-form model authoring attempts (10 x 50). Existing 88
registered Form sources are a separate QA baseline and never rebuilt.

S0 v4 name inventory is not a certified complete Form catalog. Where a
new Family lacks Form topology, the production row is explicitly BLOCKED
until an author proves one specific Form identity. Nothing is dispatched.
"""
from __future__ import annotations
from collections import Counter, defaultdict
import argparse, hashlib, json, pathlib, sys

ROOT=pathlib.Path(__file__).resolve().parents[2]
CAT=ROOT/"catalog"

# Editable product-coverage allocation for first 500, NOT a fundamental cap.
# Avoid saturation by household electronics/fasteners, while offering useful
# initial kitchen, living, bathroom, bedroom, garden, and workspace scenarios.
QUOTA={
 "seating":14, "dining_tables":4, "occasional_tables":6,
 "workstations":20,"storage":36,"sleeping":20,"lighting":26,
 "soft_furnishings":28,"tabletop":24,"mirrors_art":16,"plants_floral":16,
 "accessories":19,"celebrations":5,"architectural_shell":22,
 "kitchen_systems":36,"bath_plumbing":24,"laundry_utility":15,
 "appliances":32,"media_smart_home":17,"climate_air":12,
 "circulation_accessibility":8,"outdoor_garden":28,"children_pets":20,
 "safety_security":7,"tools_diy":10,"personal_care":7,
 "clothing_footwear":6,"mobility_recreation":7,"food_grocery":8,
 "home_infrastructure":7
}
assert sum(QUOTA.values())==500
VALUE={
 "seating":87,"dining_tables":86,"occasional_tables":86,
 "workstations":79,"storage":85,"sleeping":87,"lighting":85,
 "soft_furnishings":78,"tabletop":66,"mirrors_art":75,
 "plants_floral":72,"accessories":68,"celebrations":40,
 "architectural_shell":79,"kitchen_systems":86,"bath_plumbing":84,
 "laundry_utility":76,"appliances":82,"media_smart_home":75,
 "climate_air":72,"circulation_accessibility":68,"outdoor_garden":74,
 "children_pets":68,"safety_security":66,"tools_diy":53,
 "personal_care":53,"clothing_footwear":42,
 "mobility_recreation":45,"food_grocery":47,"home_infrastructure":54
}
CORE_TERMS={
 "chair","table","sofa","bench","bed","stool","lamp","shelf",
 "cabinet","wardrobe","drawer","sink","faucet","door","window","rug",
 "curtain","mirror","planter","plant","toilet","shower","bathtub",
 "refrigerator","oven","dishwasher","washing_machine","tv","couch",
 "cushion","desk","light","bowl","sofa_bed","bookcase","kitchen",
 "storage","coffee_table","side_table","headboard","radiator"
}
SIMPLE_FORMS={
 "rect","round","straight","single","open","fixed","floor",
 "standard","freestanding","basic","panel","wall_mount","dining",
 "drawer","door","single_door","small","single_bowl","low",
 "platform","plain","square","simple","two_seat"
}
COMPLEX_FORMS={"folding","articulated","spiral","L_corner","U_shape",
 "complex","multi","modular","smart","transformer","hinged","recliner"}
SPACE_RULE_CATEGORIES={"architectural_shell","kitchen_systems",
 "bath_plumbing","circulation_accessibility","climate_air"}
ROOM_BREADTH={
 "living":["seating","occasional_tables","storage","lighting","media_smart_home","soft_furnishings","mirrors_art"],
 "dining":["dining_tables","seating","lighting","tabletop"],
 "bedroom":["sleeping","storage","soft_furnishings","lighting"],
 "kitchen":["kitchen_systems","appliances","tabletop","storage"],
 "bathroom":["bath_plumbing","mirrors_art","accessories"],
 "home_office":["workstations","lighting","storage"],
 "balcony_garden":["outdoor_garden","plants_floral","lighting"],
 "garage":["tools_diy","storage","mobility_recreation"]
}
def load(p):return json.loads(pathlib.Path(p).read_text(encoding="utf-8-sig"))
def sha(doc):
    return hashlib.sha256(json.dumps(doc,sort_keys=True,ensure_ascii=False,
                                     separators=(",",":")).encode("utf8")).hexdigest()
def save(p,doc):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(doc,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")
def need(value,msg):
    if not value:raise ValueError(msg)

def score(f,existing_family,form_candidates):
    key=f["family_id"]
    words=set(key.split("_"))
    base=VALUE[f["category"]]
    mods={
      "curated_core_object":14 if words&CORE_TERMS else 0,
      "existing_S0_form_enumeration":19 if form_candidates else 0,
      "existing_family_source_reuse":0 if key not in existing_family else 8,
      "newly_discovered_coverage":7 if f["origin"]=="expanded_name_candidate" else 0,
      "residential_furnishing_focus":8 if f["category"] in
          {"seating","dining_tables","occasional_tables","storage",
           "sleeping","lighting","kitchen_systems","bath_plumbing","appliances"} else 0,
      "accessibility_or_safety_proof_caution":-10 if f["category"] in
          {"safety_security","circulation_accessibility"} else 0,
      "architectural_installation_dependency":-12 if f["category"] in SPACE_RULE_CATEGORIES else 0,
      "unfinished_Form_definition":-15 if not form_candidates else 0,
    }
    return base+sum(mods.values()),mods

def prepare_form(family,forms,advanced):
    """Prefer an already enumerated & low-dependency Form. Do not invent one."""
    if not forms:
        return None,[], "requires_Form_topology_definition"
    options=[]
    for x in forms:
        ops=set(x["geometry_operations_required"])
        unmet=sorted(ops&advanced)
        form=x["form"]
        v=100-20*len(unmet)
        if form in SIMPLE_FORMS:v+=15
        if form in COMPLEX_FORMS:v-=12
        if x["category"] in SPACE_RULE_CATEGORIES:v-=8
        options.append((v,form,unmet))
    options.sort(key=lambda r:(-r[0],r[1]))
    v,form,unmet=options[0]
    if unmet:return form,unmet,"requires_geometry_foundation"
    if family["category"] in SPACE_RULE_CATEGORIES:
        return form,[], "requires_space_contract_preflight"
    return form,[], "S3_candidate_after_acceptance"

def plan():
    v4=load(CAT/"home_inventory_open_world.v4.json")
    names=v4["families"]
    origin=load(CAT/"s0_item_model_inventory.v1.json")["items"]
    src=load(CAT/"s0_runtime_source_parameter_snapshot.v1.json")
    ext=load(CAT/"parametric_extensions.v1.json")
    s0=load(CAT/"s0_acceptance_receipt.v1.json")
    collision=load(CAT/"home_inventory_name_collisions.v4.json")
    unreviewed_overlap={x["candidate_family"] for x in
                        collision["potential_family_vs_form_relationships"]}
    need(len(names)==v4["counts"]["total_named_Family"],"v4 inventory incomplete")
    need(set(QUOTA)=={f["category"] for f in names},"quota category mismatch")
    need(len({f["family_id"] for f in names})==len(names),"duplicate Family")
    need(src["form_count"]==88 and src["native_param_count"]==601,"source model evidence changed")
    need(sum(f["source_status"]!="requires_new_model_source" for f in origin)==88,
         "registered Form reference drift")
    need(s0["taxonomy"]["distinct_form_item_contracts"]==1208,"S0 inventory drift")
    params=load(CAT/"home_parameter_domains_open_world.v4.json")
    need(len(params["group_domains"])==v4["counts"]["total_source_groups"],
         "parameter domain coverage changed")
    existing_family={f["family"] for f in origin if
                     f["source_status"]!="requires_new_model_source"}
    all_forms=defaultdict(list)
    for x in origin:
        if x["source_status"]=="requires_new_model_source":
            all_forms[x["family"]].append(x)
    used_legacy_forms={x["family"]+"/"+x["form"] for x in origin if
                       x["source_status"]!="requires_new_model_source"}
    ranked=[]
    for x in names:
        family=x["family_id"]
        has_source=family in existing_family
        options=all_forms[family]
        value,mods=score(x,existing_family,options)
        if has_source: value+=25
        # Source present is tracked as existing, not a fresh 500-build candidate.
        form,unmet,state=(None,[],"already_registered_QA_required") if has_source else prepare_form(
                           x,options,set(ext["geom_extensions"]))
        ranked.append({
            "family_id":family,"name_zh":x["name_zh"],"category":x["category"],
            "source_group":x["source_group"],"origin":x["origin"],
            "score":value,"score_parts":{"category_value":VALUE[x["category"]],**mods,
                     "existing_source_priority":25 if has_source else 0},
            "already_registered_family":has_source,
            "semantic_overlap_review_required":family in unreviewed_overlap,
            "registered_form_count":sum(y["family"]==family and y["source_status"]!="requires_new_model_source" for y in origin),
            "first_form_proposal":form,
            "unimplemented_geometry_prerequisites":unmet,
            "readiness":state,
            "form_status":"S0_enumerated" if options else "S0_first_form_undetermined",
            "source_forms_pending":len(options),
        })
    # Overall rank for all 2973, including already existing models.
    ranked.sort(key=lambda f:(-f["score"],f["family_id"]))
    for i,f in enumerate(ranked,1):f["all_family_priority_rank"]=i
    pool=defaultdict(list)
    for x in ranked:
        if not x["already_registered_family"] and not x["semantic_overlap_review_required"]:
            pool[x["category"]].append(x)
    selected=[]
    for cat,number in QUOTA.items():
        choices=pool[cat]
        need(len(choices)>=number,"insufficient distinct candidates "+cat)
        selected+=choices[:number]
    need(len(selected)==500 and len({x["family_id"] for x in selected})==500,
         "selected 500 Family sources must be unique")
    # Producer ordering: ready with known Form first, then preflight, then
    # yet-unresolved Form topology. Keep category mix in waves via rotation.
    readiness_order={
      "S3_candidate_after_acceptance":0,
      "requires_space_contract_preflight":1,
      "requires_geometry_foundation":2,
      "requires_Form_topology_definition":3,
    }
    selected.sort(key=lambda x:(readiness_order[x["readiness"]],-x["score"],x["family_id"]))
    batches=[]
    queued=[]
    for i in range(10):
        # A real production queue is not created here: all 50 positions are
        # scheduled conditional targets, no assets are "made" or "accepted".
        rows=selected[i*50:(i+1)*50]
        tasks=[]
        for j,row in enumerate(rows,1):
            idx=i*50+j
            status=row["readiness"]
            item={
              "slot":idx, "family":row["family_id"],"name_zh":row["name_zh"],
              "category":row["category"],
              "first_form_ref":(row["family_id"]+"/"+row["first_form_proposal"]
                                if row["first_form_proposal"] else None),
              "form_definition_required_before_build":not bool(row["first_form_proposal"]),
              "blocking_dependencies":row["unimplemented_geometry_prerequisites"],
              "readiness":status,
              "target_status":"planned_not_claimed",
              "owner_S3":"authoring_agent",
              "owner_S4":"Windows Blender Night Factory",
              "owner_S5_S6":"independent_technical_and_visual_QA",
              "owner_S7_if_failed":"Claude defect remediation",
              "published":False
            }
            tasks.append(item)
            queued.append(item)
        batches.append({
          "night":i+1,
          "target_new_model_count":len(tasks),
          "first_slot":i*50+1,"last_slot":(i+1)*50,
          "known_form":sum(x["first_form_ref"] is not None for x in tasks),
          "unresolved_form":sum(x["first_form_ref"] is None for x in tasks),
          "ready_in_S1_subject_to_acceptance":sum(x["readiness"]=="S3_candidate_after_acceptance" for x in tasks),
          "blocked_at_plan_time":sum(x["readiness"]!="S3_candidate_after_acceptance" for x in tasks),
          "items":tasks,
          "date":"relative_night_"+str(i+1)+"_after_MCP_submission",
          "throughput_is_goal_not_observed":True
        })
    category_count=Counter(x["category"] for x in selected)
    need(category_count==Counter(QUOTA),"first500 editorial allocation mismatch")
    need(not any(x["semantic_overlap_review_required"] for x in selected),
         "unreviewed Family/Form name overlap cannot be sent to production")
    need(not any(x["first_form_ref"] in used_legacy_forms for x in queued if x["first_form_ref"]),
         "duplicate existing Form model in new build queue")
    all_readiness=Counter(x["readiness"] for x in selected)
    plan_doc={
        "schema_version":1,"stage":"S1","status":"first500_ranking_not_dispatched",
        "policy":"model500_v1_category_coverage_priority",
        "scope":"500 NEW independent first-reference Form candidates selected across all 2973 Family name candidates",
        "S0_inventory_source":"catalog/home_inventory_open_world.v4.json",
        "S0_inventory_semantic_sha256":sha(v4),
        "S0_registered_sources":88,"S0_registered_families":len(existing_family),
        "S0_registered_not_yet_cloud_published":True,
        "original_form_inventory":1208,
        "families_total_ranked":len(ranked),
        "potential_Family_Form_name_overlap_quarantined_from_selection":len(unreviewed_overlap),
        "first500_new_model_targets":len(selected),
        "production_nights":10,"models_target_per_night":50,
        "estimated_source_total_if_all_builds_succeed":88+500,
        "QA_approved_or_cloud_published_count_not_implied":True,
        "no_dispatch_no_blender_no_branch_leases":True,
        "caveat":"The 500 plan is editorial planning, not 500 build-ready executable jobs. Newly enumerated families need Form definition; geometry/space prerequisites must be satisfied.",
        "category_quota":QUOTA,"category_weights":VALUE,
        "selected_readiness":dict(all_readiness),
        "selection_method":"per-category target quotas; within each ranked by common room usage, known Form readiness, value, and source reuse",
        "ranking":ranked,
        "selection":[{"rank":i+1,**x} for i,x in enumerate(selected)],
        "nightly_batches":batches,
        "category_to_typical_rooms":ROOM_BREADTH
    }
    check={
      "schema_version":1,"status":"planned_not_dispatched",
      "total_family_names":len(names),"selected_new_family_model_slots":500,
      "source_existing_form_count":88,"source_existing_family_count":len(existing_family),
      "nights":10,"target_per_night":50,
      "sum_slots":sum(x["target_new_model_count"] for x in batches),
      "readiness":dict(all_readiness),
      "category_selected":dict(category_count),
      "unresolved_form_count":sum(x["first_form_ref"] is None for x in queued),
      "not_a_form_topology_enumeration":True,
      "not_an_asset_acceptance":True,"not_started":True
    }
    return plan_doc,check

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=pathlib.Path,default=CAT)
    args=p.parse_args()
    try:
        result,receipt=plan()
        save(args.out/"model_500_priority_plan.v1.json",result)
        save(args.out/"model_500_plan_receipt.v1.json",receipt)
        print(json.dumps({"ok":True,"receipt":receipt,
            "first20":[(x["family_id"],x["first_form_proposal"],x["readiness"])
                       for x in result["selection"][:20]]},ensure_ascii=False))
    except (ValueError,AssertionError,KeyError, OSError) as e:
        print(json.dumps({"ok":False,"error":str(e)}),file=sys.stderr)
        sys.exit(2)
if __name__=="__main__":
    main()