#!/usr/bin/env python3
"""S0 canonical whole-home classification and parameter coverage auditor.

The MODEL is Category -> [optional subcategory] -> Family -> Form -> typed
parameter contract. The 44 archived inventory clusters are NOT required public
Group nodes: 24 base clusters become category defaults, and 20 are optional
specialties. A specialty's parameter set is an alternative scope, NOT a union
with base-category parameters (e.g. gym equipment is not a desk).

This is authoring/design coverage, NOT evidence of an authored Blender generator,
certified building installation, or Three.js dynamic geometry.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
def load(name):
    return json.loads((ROOT/"catalog"/name).read_text(encoding="utf-8-sig"))
def fingerprint(file):
    return sha256(file.read_bytes()).hexdigest()
def dump(file,doc):
    file.parent.mkdir(parents=True,exist_ok=True)
    temp=file.with_name(file.name+".tmp")
    temp.write_text(json.dumps(doc,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")
    temp.replace(file)
def require(condition,message):
    if not condition:raise ValueError("S0 contract failure: "+message)

def build(runtime_file=None):
    categories=load("home_categories.v1.json")["categories"]
    inventory=load("home_object_inventory.v1.json")
    profiles=load("home_parameter_profiles.v1.json")
    ontology=load("home_parameter_ontology.v1.json")["parameters"]
    base=load("parametric_rules.v1.json")
    extensions=load("parametric_extensions.v1.json")
    native=load("form_parameters_windows.v1.json")["forms"]
    adapters=load("parametric_adapters.v1.json")["forms"]
    roadmap=load("model_roadmap.v1.json")["jobs"]
    groups=inventory["clusters"]
    group_profiles=profiles["groups"]
    fams=profiles["families"]
    catids=[c["id"] for c in categories]
    require(len(catids)==len(set(catids))==24,"24 unique category IDs")
    group_ids=[x["cluster"] for x in groups]
    require(len(group_ids)==len(set(group_ids))==44,"44 unique inventory clusters")
    bygroup={x["id"]:x for x in group_profiles}
    require(set(bygroup)==set(group_ids),"inventory/profile group bijection")
    require(len(fams)==500 and len(set(f["family"] for f in fams))==500,"500 unique families")
    require(len(ontology)==173,"173 unique typed semantic names")
    semantic_names=set(ontology)
    for param,spec in ontology.items():
        require(param==spec["name"] and spec.get("unit") and spec.get("value_kind"),
                "typed ontology "+param)
        require(spec.get("runtime_availability")=="contract_only_until_form_source_and_browser_qa",
                "unverified parameter falsely marked runtime ready "+param)
    catmap={c["id"]:c for c in categories}
    special={}
    categories_view={}
    group_to_location={}
    for cat in categories:
        g=next((x for x in groups if x["cluster"]==cat["id"]),None)
        require(g is not None and g["primary_category"]==cat["id"],
                "base category profile missing "+cat["id"])
        p=bygroup[g["cluster"]]
        categories_view[cat["id"]]={
          "id":cat["id"],"label_zh":cat.get("label_zh"),
          "profile":_profile(p,semantic_names),
          "subcategory_ids":[]}
    for g in groups:
        cat=g["primary_category"]
        require(cat in catmap,"orphan group "+g["cluster"])
        p=bygroup[g["cluster"]]
        require(p["parent"]==cat,"bad group parent "+g["cluster"])
        require(set(x["name"] for x in p["required_params"])==
                set(g["required_parameter_semantics"]),
                "profile/inventory param drift "+g["cluster"])
        if g["cluster"]==cat:
            group_to_location[g["cluster"]]=(cat,None)
        else:
            id=g["cluster"]
            require(id not in special,"duplicate specialty "+id)
            special[id]={"id":id,"category":cat,
                          "profile":_profile(p,semantic_names)}
            group_to_location[id]=(cat,id)
            categories_view[cat]["subcategory_ids"].append(id)
    require(len(special)==20,"S0 must contain 20 meaningful optional specialties")
    family_map={}
    form_map={}
    invforms={(g["cluster"],f["id"],form) for g in groups
              for f in g["candidate_families"] for form in f["forms"]}
    for f in fams:
        group=f["group"]
        require(group in group_to_location,"unknown family group "+f["family"])
        cat,sub=group_to_location[group]
        fid=f["family"]
        form_ids=[x["id"] for x in f["forms"]]
        require(len(form_ids)==len(set(form_ids)) and form_ids,
                "family form duplicate/empty "+fid)
        source_profile=(categories_view[cat]["profile"] if sub is None else special[sub]["profile"])
        record={"family":fid,"category":cat,"subcategory":sub,
                "parameter_scope":"category" if sub is None else "subcategory",
                "required_parameter_names":source_profile["required_parameter_names"],
                "geometry_operations":source_profile["geometry_operations"],
                "material_families":source_profile["material_families"],
                "material_slots":f["material_slots"],
                "environments":source_profile["environments"],
                "forms":[{"id":frm,"authoring_stage":"source_snapshot_only"
                          if x["existing"] else "design_candidate",
                          "form_specific_typed_bounds":"historic_native_source_snapshot"
                          if x["existing"] else "requires_form_authoring"}
                         for x in f["forms"] for frm in [x["id"]]]}
        family_map[fid]=record
        for frm in form_ids:
            key=fid+"/"+frm
            require(key not in form_map,"duplicate Family/Form identity "+key)
            form_map[key]=record
    require(len(form_map)==1208,"1208 unique forms")
    require({(group,fam,frm) for fam,f in family_map.items()
             for frm in [x["id"] for x in f["forms"]]
             for group in [next(g for g,loc in group_to_location.items()
                                if loc==(f["category"],f["subcategory"]))]}==invforms,
             "candidate inventory and canonical forms differ")
    source={(f["family"],f["form"]):f for f in native}
    adapt={(f["family"],f["form"]):f for f in adapters}
    require(len(source)==len(adapt)==72 and set(source)==set(adapt),
            "72 archived native forms/adapters must match")
    role_totals=Counter()
    mapping_totals=Counter()
    binding_audit=[]
    for key,form in sorted(source.items()):
        fid,frm=key
        require(fid+"/"+frm in form_map,
                "historic source form not in canonical taxonomy "+str(key))
        a=adapt[key]
        roles=a["source_param_groups"]
        role_index={}
        for role,keys in roles.items():
            for name in keys:
                require(name not in role_index,"duplicate native role "+str(key)+":"+name)
                role_index[name]=role
        require(set(role_index)==set(form["params"]),
                "missing native parameter roles "+str(key))
        slots={x["param"]:x["slot"] for x in a["source_surface_selector_proposals"]}
        req=set(family_map[fid]["required_parameter_names"])
        for pname,spec in form["params"].items():
            role=role_index[pname]
            candidate=pname+"_cm"
            direct=role in ("geometry_dimensions","geometry_structure") and spec.get("unit")=="cm" and candidate in req
            if direct:
                state="direct_semantic_binding"
                target=candidate
            elif role=="appearance_selectors" and pname in slots:
                state="material_slot_binding"
                target=slots[pname]
            elif role in ("geometry_dimensions","geometry_structure") and spec.get("unit")=="cm" and candidate in ontology:
                state="candidate_global_semantic_match_needs_review"
                target=candidate
            else:
                state="native_role_only_needs_review"
                target=None
            role_totals[role]+=1
            mapping_totals[state]+=1
            binding_audit.append({"family":fid,"form":frm,"native_name":pname,
              "role":role,"native_type":spec["type"],"unit":spec.get("unit"),
              "binding_status":state,"canonical_target":target,
              "native_has_default":"default" in spec,
              "native_has_numeric_bounds":"minimum" in spec and "maximum" in spec})
    require(len(binding_audit)==504,"504 native parameters accounted for")
    extras=[]
    for job in roadmap:
        key=job["family"]+"/"+job["form"]
        if key not in form_map:
            extras.append({"task_id":job["id"],"requested_ref":key,
              "category":job["category"],
              "decision":"needs_canonical_identity_review",
              "size_suffixed":bool(re.search(r"_\d+(?:cm)?$",job["form"]))})
    decisions=load("s0_identity_decisions.v1.json")
    by_task={j["task_id"]:j for j in decisions["decisions"]}
    require(len(by_task)==29 and len(decisions["decisions"])==29,
            "S0 requires exactly 29 distinct identity decisions")
    require({x["task_id"] for x in extras}<=set(by_task),
            "unreviewed legacy roadmap Family/Form identity")
    require({x["id"] for x in roadmap if x["id"] in by_task}==set(by_task),
            "decisions refer to unknown roadmap tasks")
    require(sum(x["decision"]=="new_topology" for x in decisions["decisions"])==2,
            "two reviewed genuinely new topologies required")
    for d in decisions["decisions"]:
        require(d["canonical_ref"] in form_map,
                "nonexistent target form in identity decision "+d["task_id"])
    for j in roadmap:
        d=by_task.get(j["id"])
        if d:
            require(j["family"]+"/"+j["form"] != d["canonical_ref"] or d["decision"]=="new_topology",
                    "unexpected unneeded roadmap identity decision "+j["id"])
    require(len(decisions["ownership_decisions"])==2,
            "primary category ownership review incomplete")
    require(len(decisions["source_id_migration"])==1,
            "Blender registry name migration decision absent")
    runtime={}
    if runtime_file:
        run=json.loads(Path(runtime_file).read_text(encoding="utf-8-sig"))
        live={(f["family"],f["form"]) for f in run["forms"]}
        reqbase=set(source)
        live_index={(f["family"],f["form"]):f for f in run["forms"]}
        require(len(live_index)==len(run["forms"])==88,"current Registry 88 unique forms required")
        require(all(isinstance(f.get("params"),dict) and f["params"] for f in run["forms"]),
                "Runtime must supply original numeric/enum parameter descriptors")
        for key,old in source.items():
            require(key in live_index and old["params"]==live_index[key]["params"],
                    "old spec conflicts with current Blender Registry "+str(key))
        runtime={
          "real_blender_family_count":run["family_count"],
          "real_blender_form_count":run["form_count"],
          "full_runtime_native_parameter_count":sum(len(f["params"]) for f in run["forms"]),
          "new_runtime_native_parameter_count":sum(len(f["params"]) for f in run["forms"] if (f["family"],f["form"]) not in reqbase),
          "current_registry_params_verified":True,
          "current_forms_not_in_archived_native_specs":len(live-reqbase),
          "runtime_forms_outside_candidate_inventory":len(live-{tuple(k.split("/",1)) for k in form_map}),
          "current_forms_not_in_archived_native_specs_list":[f+"/"+t for f,t in sorted(live-reqbase)],
          "registry_source_commit":run.get("source_commit")}
        require(run["form_count"]==len(live),"runtime Registry duplicate forms")
    totals={
      "categories":len(categories_view),"optional_subcategories":len(special),
      "redundant_required_groups_eliminated":len(categories_view),
      "family_count":len(family_map),"candidate_form_count":len(form_map),
      "semantic_parameter_count":len(ontology),
      "historic_source_form_count":len(source),
      "historic_native_parameter_count":len(binding_audit),
      "direct_semantic_bindings":mapping_totals["direct_semantic_binding"],
      "material_slot_bindings":mapping_totals["material_slot_binding"],
      "candidate_global_semantic_matches":mapping_totals["candidate_global_semantic_match_needs_review"],
      "native_role_only_unmapped":mapping_totals["native_role_only_needs_review"],
      "native_binding_review_needed":mapping_totals["candidate_global_semantic_match_needs_review"]+mapping_totals["native_role_only_needs_review"],
      "planned_forms_without_native_specs":len(form_map)-len(source),
      "roadmap_names_outside_candidate_baseline":len(extras),
      "roadmap_identity_decisions_approved":len(decisions["decisions"]),
      "roadmap_added_distinct_forms":2,
      "geometry_operations_defined":len(base["geometry_operations"])+len(extensions["geom_extensions"]),
      "geometry_extensions_schema_only":len(extensions["geom_extensions"]),
      "material_families_defined":len(base["material_system"]["material_families"])+len(extensions["material_families"]),
      "material_extensions_schema_only":len(extensions["material_families"])}
    source_names=("home_categories.v1.json","home_object_inventory.v1.json",
      "home_parameter_profiles.v1.json","home_parameter_ontology.v1.json",
      "parametric_rules.v1.json","parametric_extensions.v1.json",
      "form_parameters_windows.v1.json","parametric_adapters.v1.json",
      "model_roadmap.v1.json","s0_identity_decisions.v1.json")
    canonical={"schema_version":2,"stage":"S0","generated_at":datetime.now(timezone.utc).isoformat(),
      "source_sha256":{name:fingerprint(ROOT/"catalog"/name) for name in source_names},
      "identity":"category -> optional subcategory -> family -> form; only family/form is the model registry key",
      "inheritance":"global semantic dictionary -> (category base profile OR specialty profile) -> family slots -> authored form override -> instance value",
      "subcategory_policy":"Only 20 distinct specialties; base-group proxy nodes do not exist in canonical API.",
      "environments_policy":"indoor/outdoor/balcony/garden and physical mount are orthogonal facets, not alternative family IDs",
      "no_implicit_bounds":True,"no_fabricated_runtime_implementation":True,
      "parameters":{k:{"value_kind":v["value_kind"],"unit":v["unit"],
              "runtime_availability":v["runtime_availability"]}
              for k,v in ontology.items()},
      "category_profiles":list(categories_view.values()),
      "subcategories":list(special.values()),
      "families":list(family_map.values()),
      "source_parameter_bindings":binding_audit,
      "roadmap_noncanonical_requests":extras,
      "roadmap_identity_decisions":decisions["decisions"],
      "source_registry_name_migrations":decisions["source_id_migration"],
      "category_ownership_decisions":decisions["ownership_decisions"],
      "runtime_snapshot":runtime,"totals":totals,
      "coverage":{"taxonomy_linkage_complete":True,
                  "all_forms_have_inherited_typed_proposals":True,
                  "form_specific_numeric_constraints_complete":False,
                  "native_semantic_binding_review_complete":False,
                  "native_roles_classified_for_future_parameter_review":True,
                  "roadmap_form_identity_review_completed":True,
                  "form_parameter_mapping_deferred_to_S3":True,
                  "specialized_geometry_implemented":False,
                  "specialized_materials_browser_verified":False,
                  "form_browser_dynamic_geometry_proven":False,
                  "S0_design_system_frozen":True},
      "status":"S0_design_catalog_signed_form_build_and_numeric_ranges_deferred_to_S3"}
    return canonical

def _profile(group,ontology):
    names=[x["name"] for x in group["required_params"]]
    require(len(names)==len(set(names)) and bool(names),"duplicate/empty required params")
    require(set(names)<=ontology,"unknown parameter names")
    require(group["geometry_ops"] and group["material_families"],"missing geometry/material profile")
    return {
      "required_parameter_names":names,
      "geometry_operations":[x["op"] for x in group["geometry_ops"]],
      "material_families":[x["id"] for x in group["material_families"]],
      "environments":group["environment_profiles"],
      "bounds_status":"not_authored_for_generic_future_forms",
      "geometry_implementation":"source_authoring_required_per_form",
    }

def gap_ledger(catalog):
    """S0 signed. Form-specific parameter mapping remains a S3 work ticket, not S0 blocker."""
    rt=catalog["runtime_snapshot"]
    return {"schema_version":3,"generated_at":catalog["generated_at"],
      "S0_signoff_approved":catalog["coverage"]["S0_design_system_frozen"],
      "status":"S0_taxonomy_identity_semantic_contract_signed",
      "resolved_in_S0":{"roadmap_identity_reviewed":29,
                        "new_topologies":2,
                        "native_control_roles_recorded":catalog["totals"]["historic_native_parameter_count"],
                        "category_ownership_decisions":2,
                        "current_registry_form_specs_retrieved":rt.get("real_blender_form_count",0)},
      "deferred_not_S0_failures":{
        "S3_future_form_numeric_bounds":catalog["totals"]["planned_forms_without_native_specs"],
        "S3_semantic_promotions_for_user_review":catalog["totals"]["native_binding_review_needed"],
        "S3_registry_source_renames":len(catalog["source_registry_name_migrations"]),
        "S3_geometry_extensions_to_implement":catalog["totals"]["geometry_extensions_schema_only"],
        "S3_material_extensions_to_implement":catalog["totals"]["material_extensions_schema_only"]},
      "items_pending_S0_review":[]}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--runtime",type=Path)
    a=p.parse_args(argv)
    try:
        doc=build(a.runtime)
        dump(a.out,doc)
        gaps=a.out.with_name("s0_gap_ledger.v2.json")
        dump(gaps,gap_ledger(doc))
        print(json.dumps({"ok":True,"status":doc["status"],"totals":doc["totals"],
         "runtime_snapshot":doc["runtime_snapshot"],"output":str(a.out),
         "gap_ledger":str(gaps)},ensure_ascii=False))
        return 0
    except (ValueError,KeyError,OSError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False),file=sys.stderr)
        return 2

if __name__=="__main__":sys.exit(main())
