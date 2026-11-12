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
    if len(cover)!=1206 or not original<=cover:
        raise IncompleteContract("Not all 1206 candidate shapes + 72 sources accounted for")
    if profiles["counts"]!={"categories":24,"groups":44,"families":500,"forms":1206,"source_numeric_bounds_forms":72,"runtime_parametric_verified":0}:
        raise IncompleteContract("Counts are inconsistent or runtime is falsely marked verified")
    return {
        "valid":True,"root_categories":24,"subcategory_parameter_profiles":44,
        "family_profiles":500,"candidate_geometry_forms":1206,"with_verified_windows_source_param_specs":72,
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
    return {"family":item,"inherited_profile":group,
            "existing_windows_form_params":{x["form"]:x["params"] for x in source},
            "geometry_runtime_verified":False,"approval_required":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["validate","sprint","describe"])
    p.add_argument("--family",default=None)
    a=p.parse_args()
    try:
        x=inventory_validate() if a.action=="validate" else sprint_validate() if a.action=="sprint" else describe(a.family or "")
        print(json.dumps(x,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,KeyError) as e:
        print(json.dumps({"valid":False,"error":str(e)}))
        return 2
if __name__=="__main__":raise SystemExit(main())
