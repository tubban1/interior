#!/usr/bin/env python3
"""S0 taxonomy contract + S1 actual Blender Registry gap audit + S2 dispatch inventory.
Strict read-only source; output evidence snapshot. S2 actual task leasing is queue_s2.py.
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
SOURCES=[
"catalog/home_object_inventory.v1.json",
"catalog/home_categories.v1.json",
"catalog/home_parameter_profiles.v1.json",
"catalog/home_parameter_ontology.v1.json",
"catalog/parametric_rules.v1.json",
"catalog/parametric_extensions.v1.json",
"catalog/parametric_adapters.v1.json",
"catalog/form_parameters_windows.v1.json",
"catalog/model_roadmap.v1.json",
"catalog/s0_identity_decisions.v1.json",
"catalog/s0_item_model_inventory.v1.json",
"catalog/s0_runtime_source_parameter_snapshot.v1.json",
"docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md",
"schema/parametric_template.v1.json",
"reference/benchmark/visual_standard.md",
]
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(ref):
    return subprocess.check_output(["git","-C",str(ROOT),"rev-parse",ref],
                                   text=True,stderr=subprocess.PIPE,timeout=7).strip()
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")
    tmp.replace(p)

def audit(runtime,out):
    source={p:{"exists":(ROOT/p).is_file(),"sha256":sha(ROOT/p) if (ROOT/p).is_file() else None} for p in SOURCES}
    missing=[p for p,v in source.items() if not v["exists"]]
    if missing:raise ValueError("S0 missing required files: "+",".join(missing))
    I,C,P,O,R=(read(ROOT/x) for x in (
      "catalog/home_object_inventory.v1.json","catalog/home_categories.v1.json",
      "catalog/home_parameter_profiles.v1.json","catalog/home_parameter_ontology.v1.json",
      "catalog/model_roadmap.v1.json"))
    errors=[]
    cats=C["categories"];clusters=I["clusters"];groups=P["groups"];families=P["families"]
    catids=[c["id"] for c in cats]
    groupids=[g["id"] for g in groups]
    invgroupids=[g["cluster"] for g in clusters]
    famids=[f["family"] for f in families]
    ontology=O["parameters"]
    def check(cond,msg):
        if not cond:errors.append(msg)
    check(len(cats)==P["counts"]["categories"] and len(set(catids))==len(cats),"category IDs/count invalid/duplicate")
    check(len(groups)==P["counts"]["groups"] and len(set(groupids))==len(groups),"group IDs invalid/duplicate")
    check(len(clusters)==len(groups) and len(set(invgroupids))==len(clusters),"inventory cluster IDs invalid/duplicate")
    check(set(groupids)==set(invgroupids),"profile groups != inventory clusters")
    check(len(families)==P["counts"]["families"] and len(set(famids))==len(families),"family count/duplicates")
    check(isinstance(ontology,dict) and len(ontology)>0,"ontology parameter count/type")
    gmap={g["id"]:g for g in groups}
    invmap={g["cluster"]:g for g in clusters}
    group_family=defaultdict(list)
    inv_form_set=set(); pro_form_set=set()
    for group in clusters:
        name=group["cluster"]
        check(group["primary_category"] in catids,f"unknown primary_category in {name}")
        if name in gmap:
            check(gmap[name]["parent"]==group["primary_category"],f"group parent mismatch {name}")
            declared_ops={x["op"] for x in gmap[name]["geometry_ops"]}
            check(set(group["required_operations"])<=declared_ops,f"geometry ops mismatch {name}")
            for pp in gmap[name]["required_params"]:
                check(pp["name"] in ontology, f"unknown required semantic {name}:{pp['name']}")
                if pp["name"] in ontology and pp["unit"] not in ("semantic",ontology[pp["name"]]["unit"]):
                    errors.append(f"unit mismatch {name}:{pp['name']}")
        for fam in group["candidate_families"]:
            for form in fam["forms"]:
                key=(name,fam["id"],form)
                check(key not in inv_form_set, f"duplicate inventory family/form {key}")
                inv_form_set.add(key)
    for fam in families:
        if fam["group"] not in invmap:
            errors.append("unknown family group "+fam["family"])
        group_family[fam["group"]].append(fam["family"])
        for form in fam["forms"]:
            key=(fam["group"],fam["family"],form["id"])
            check(key not in pro_form_set, f"duplicate profile form {key}")
            pro_form_set.add(key)
    check(inv_form_set==pro_form_set,
          f"candidate hierarchy differs: inventory_only={len(inv_form_set-pro_form_set)}, profile_only={len(pro_form_set-inv_form_set)}")
    check(len(pro_form_set)==P["counts"]["forms"],"candidate Form count differs from profile contract")
    check(sum(len(x["forms"]) for x in families)==len(pro_form_set),"candidate Form totals inconsistent")
    check(len({x["family"] for x in families})==len(families),"family duplicate")
    if isinstance(P.get("counts"),dict):
        for field,target in (("categories",len(cats)),("groups",len(groups)),("families",len(families)),("forms",len(pro_form_set))):
            check(P["counts"].get(field)==target,f"profile counts.{field} mismatch")
    for name,entry in ontology.items():
        check(entry.get("name")==name,f"ontology parameter key/name mismatch {name}")
    check(len(R["jobs"])==int(R.get("model_count",0)),"roadmap job count differs from contract")
    jobids=[j["id"] for j in R["jobs"]]
    check(len(set(jobids))==len(jobids),"duplicate roadmap job ID")
    check(len({(j["family"],j["form"]) for j in R["jobs"]})==len(jobids),"duplicate roadmap family/form")
    for job in R["jobs"]:
        check(job["category"] in catids,f"unknown roadmap category {job['id']}")
        check(job["job_type"]=="new_form",f"non new-form job in roadmap {job['id']}")
    group_summary=[{"id":g["cluster"],"category":g["primary_category"],
                    "family_count":len(g["candidate_families"]),
                    "form_count":sum(len(f["forms"]) for f in g["candidate_families"])}
                   for g in clusters]
    hierarchy=[{"category":c["id"],"label_zh":c.get("label_zh"),"groups":
                [g for g in group_summary if g["category"]==c["id"]]} for c in cats]
    s0={"schema_version":1,"stage":"S0","generated_at":datetime.now(timezone.utc).isoformat(),
        "source_commit":git("HEAD"),"files":source,
        "counts":{"categories":len(cats),"groups":len(groups),"families":len(families),
                  "candidate_forms":len(pro_form_set),"ontology_parameters":len(ontology),
                  "source_files":len(source)},
        "input_plan_status":P.get("status"),
        "hierarchy":hierarchy,
        "crosschecks":{"category_group_match":set(groupids)==set(invgroupids),
                       "family_form_bijection":inv_form_set==pro_form_set,
                       "required_group_params_resolve":not any(x.startswith("unknown required semantic") for x in errors)},
        "errors":errors,"passed":not errors}
    if errors:
        save(out/"00_s0_verified.json",s0)
        raise ValueError("S0 strict crosschecks failed: "+repr(errors[:20]))
    # S0's external taxonomy is Category -> [optional Subcategory] -> Family/Form.
    # Historical 44 inventory clusters are NOT 44 mandatory public Group nodes.
    if __package__:
        from .s0_canonical import build as canonical_build, gap_ledger as canonical_gaps
    else:
        from s0_canonical import build as canonical_build, gap_ledger as canonical_gaps
    canonical=canonical_build(runtime if runtime.is_file() else None)
    save(out/"00_s0_canonical.v2.json",canonical)
    save(out/"00_s0_gap_ledger.v2.json",canonical_gaps(canonical))
    s0["counts"]["optional_subcategories"]=canonical["totals"]["optional_subcategories"]
    s0["counts"]["canonical_group_nodes_eliminated"]=canonical["totals"]["redundant_required_groups_eliminated"]
    s0["canonical_file"]="00_s0_canonical.v2.json"
    s0["S0_gap_ledger_file"]="00_s0_gap_ledger.v2.json"
    s0["taxonomy_contract_passed"]=canonical["coverage"]["taxonomy_linkage_complete"]
    s0["S0_taxonomy_form_inventory_signed"]=canonical["coverage"]["S0_design_system_frozen"]
    s0["form_specific_numeric_bounds_completed"]=canonical["coverage"]["form_specific_numeric_constraints_complete"]
    save(out/"00_s0_verified.json",s0)
    if not runtime.is_file():raise ValueError("S1 requires real Blender Registry evidence: "+str(runtime))
    reg=read(runtime)
    items=reg.get("forms",[])
    keys={(f["family"],f["form"]) for f in items}
    check(len(items)==len(keys),"runtime registry has duplicate entries")
    check(reg.get("blender_version")=="5.2.3","runtime Blender is not 5.2.3")
    # Runtime source must match the same geometry source tree, not necessarily same
    # commit as this auditor (which only modifies separate production code).
    tree=git("HEAD:interior_engine/catalog/items")
    blob=git("HEAD:interior_engine/catalog/registry.py")
    # S0 captures immutable original geometry files, not a promise to freeze all
    # later S3 source growth. Every signed blob must remain byte-identical.
    if __package__:
        from .s0_source_extensions import verify_additive_tree
    else:
        from s0_source_extensions import verify_additive_tree
    try:
        verify_additive_tree(ROOT,reg.get("items_tree_oid"),tree)
    except ValueError:
        errors.append("runtime Registry item source tree mismatch")
    check(reg.get("registry_blob_oid")==blob,"runtime Registry source blob mismatch")
    check(reg.get("form_count")==len(items),"runtime registry count mismatch")
    if errors:raise ValueError("Runtime evidence invalid: "+repr(errors))
    planned={(f["family"],form["id"]) for f in families for form in f["forms"]}
    rows=[]
    for job in R["jobs"]:
        key=(job["family"],job["form"])
        if key in keys:
            state="registered_verified"
            actor="Windows_Registry_QA"
        elif job["status"]=="ready_for_agent_authoring":
            state="ready_for_authoring"
            actor="ChatGPT"
        elif job["status"]=="blocked_on_space_semantics":
            state="blocked_space_contract"
            actor="Mac_Space_Shell"
        else:
            state="deferred_future"
            actor="ChatGPT_planner"
        rows.append({"task_id":job["id"],"category":job["category"],"family":job["family"],
            "form":job["form"],"status":state,"original_roadmap_status":job["status"],
            "planned_extension_outside_baseline":key not in planned,
            "priority":job["priority"],"assigned_role":actor,"host":job["host"],
            "source_commit":git("HEAD"),"next_step":(
                "S3_source_authoring" if state=="ready_for_authoring" else
                "no_duplicate_build_source_registered" if state=="registered_verified" else
                "await_space_contract_acceptance" if state=="blocked_space_contract" else
                "future_roadmap_review"),
            "parameters":job.get("params")})
    counts=dict(Counter(x["status"] for x in rows))
    s1={"schema_version":1,"stage":"S1","generated_at":datetime.now(timezone.utc).isoformat(),
        "runtime_probe":str(runtime),"runtime_registry_count":len(items),
        "runtime_families":len(set(x["family"] for x in items)),
        "counts":counts,"roadmap_count":len(rows),
        "roadmap_outside_baseline":sum(x["planned_extension_outside_baseline"] for x in rows),
        "jobs":rows,"source_commit":git("HEAD"),"passed":not errors}
    save(out/"01_s1_runtime_gap.json",s1)
    s2={"schema_version":1,"stage":"S2","generated_at":datetime.now(timezone.utc).isoformat(),
        "source_commit":git("HEAD"),"source_s1_sha256":sha(out/"01_s1_runtime_gap.json"),
        "task_count":len(rows),"counts":counts,"tasks":rows,
        "transport":"Windows_single_writer_SQLite_via_authorized_OWL_LAB_command",
        "note":"Unclaimed tasks are not active ChatGPT/Claude AI invocations; actual leases are in task_queue_s2.py."}
    save(out/"02_s2_task_plan.json",s2)
    print(json.dumps({"ok":True,"S0":s0["counts"],"S1":counts,"registered_forms":len(items),
          "roadmap_outside_baseline":s1["roadmap_outside_baseline"],
          "dir":str(out)},ensure_ascii=False))
    return 0

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--runtime",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    try:sys.exit(audit(a.runtime.resolve(),a.out.resolve()))
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
