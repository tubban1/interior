"""Reconcile canonical 500 Family priorities with live registered Family/Form units."""
from __future__ import annotations
import argparse,json,sys,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
COMMON_PRIORITY_FAMILIES={"armchair","bed","cabinet","chair","coffee_table","desk","lamp","mirror","rug","shelf","side_table","sofa","table","wardrobe"}
sys.path.insert(0,str(ROOT))

def declared_registrations(root):
    """Read explicit install(register) calls, independent of module filenames or bpy."""
    found=set()
    for path in sorted((root/"interior_engine/catalog/items").glob("*.py")):
        try: tree=ast.parse(path.read_text(encoding="utf-8-sig"))
        except (OSError,SyntaxError): continue
        for node in ast.walk(tree):
            if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) or node.name!="install" or not node.args.args: continue
            reg=node.args.args[0].arg
            for call in ast.walk(node):
                if isinstance(call,ast.Call) and isinstance(call.func,ast.Name) and call.func.id==reg and len(call.args)>=2:
                    family,form=call.args[:2]
                    if isinstance(family,ast.Constant) and isinstance(family.value,str) and isinstance(form,ast.Constant) and isinstance(form.value,str): found.add((family.value,form.value))
    return found

def build(root=ROOT,inventory=None,ranking=None,registered=None):
    inventory=inventory or json.loads((root/"catalog/home_inventory_open_world.v4.json").read_text(encoding="utf-8-sig"))
    ranking=ranking or json.loads((root/"catalog/model_500_priority_plan.v1.json").read_text(encoding="utf-8-sig"))
    if len(ranking.get("selection",[]))!=500: raise ValueError("Canonical target must contain 500 selected Families")
    runtime_status="verified"
    if registered is None:
        try:
            from interior_engine.catalog.registry import list_items
            registered={(x["family"],x["form"]) for x in list_items()}
        except ModuleNotFoundError as exc:
            if exc.name!="bpy": raise
            registered=declared_registrations(root);runtime_status="registry_install_declarations_only_bpy_unavailable"
    by={x["family_id"]:x for x in inventory["families"]}; tasks=[]
    for row in ranking["selection"]:
        fid=row["family_id"]
        if fid not in by: raise ValueError("Priority Family absent from current inventory: "+fid)
        family_forms=sorted(form for family,form in registered if family==fid)
        proposed=row.get("first_form_proposal")
        forms=family_forms or ([proposed] if proposed and proposed in by[fid].get("forms",[]) else [None])
        for form in forms:
            model=(fid,form) if form else None
            tasks.append({"task_id":f"family:{fid}/form:{form}" if form else f"family:{fid}/form:undefined","family_id":fid,"form":form,"priority_rank":row.get("rank"),"family_registered":bool(family_forms),"form_registered":bool(form and model in registered),"registration_evidence":"runtime_registry" if runtime_status=="verified" else "explicit_install_register_call","build_status":"unknown","qa_status":"unknown","published_status":"unknown"})
    # Independently observe evidence; never infer QA or publication from source registration.
    runs=root/"output/component_factory/runs"
    if runs.is_dir():
        for task in tasks:
            if not task["form"]: continue
            matches=[]
            for meta in runs.glob("*/items/*/item.json"):
                try:
                    d=json.loads(meta.read_text(encoding="utf-8-sig"))
                    if d.get("family")==task["family_id"] and d.get("form")==task["form"]:
                        glb=meta.with_name("item.glb"); matches.append((meta.parent.parent,glb))
                except (OSError,ValueError): continue
            if matches:
                folder,glb=matches[-1]; task["build_status"]="candidate_incomplete"
                try:
                    build=json.loads((folder/"build.json").read_text(encoding="utf-8-sig"))
                    if build.get("status")=="built" and (folder/"import_check.json").is_file() and glb.is_file(): task["build_status"]="verified_candidate"
                except (OSError,ValueError): pass
                task["build_evidence"]=str(folder)
                try:
                    report=json.loads((folder/"qa/reimport_report.json").read_text(encoding="utf-8-sig")); review=json.loads((folder/"vision_review.json").read_text(encoding="utf-8-sig"))
                    from tools.component_factory.visual_review_contract import validate_review
                    from hashlib import sha256
                    image=folder/"qa"/report["renders"]["overview"]
                    if report.get("sha256")==sha256(glb.read_bytes()).hexdigest() and image.is_file():
                        validate_review(review,report["sha256"],[sha256(image.read_bytes()).hexdigest()]); task["qa_status"]="vision_review_recorded"
                except (OSError,ValueError,KeyError,ImportError): pass
    manifest_path=root/"cloud/manifest.json"
    if manifest_path.is_file():
        try:
            assets=json.loads(manifest_path.read_text(encoding="utf-8-sig")).get("assets",[])
            for task in tasks:
                for asset in assets:
                    if asset.get("family")==task["family_id"] and asset.get("form")==task["form"]:
                        task["published_status"]="manifest_record_unverified"
                        try:
                            from tools.component_factory.production_release_guard import verify_cloud_manifest
                            verify_cloud_manifest(manifest_path,root=root)
                            if asset.get("reviewed") is True and asset.get("public_url"): task["published_status"]="release_guard_verified"
                        except (ValueError,OSError): pass
                        break
        except (OSError,ValueError,TypeError): pass
    selected_ids={x["family_id"] for x in ranking["selection"]}
    forms_by_family={}
    for family,form in registered: forms_by_family.setdefault(family,[]).append(form)
    multi=[]
    for family,forms in sorted(forms_by_family.items()):
        if len(forms)<2: continue
        for form in sorted(forms):
            priority=family in selected_ids or family in COMMON_PRIORITY_FAMILIES
            multi.append({"task_id":f"family:{family}/form:{form}","family_id":family,"form":form,"contract_kind":"registered_multi_form_coverage","priority_family":priority,"priority_reason":"selected_500_or_common_core_family" if priority else "existing_multi_form_coverage","form_registered":True,"registration_evidence":"runtime_registry" if runtime_status=="verified" else "explicit_install_register_call","build_status":"unknown","qa_status":"unknown","published_status":"unknown"})
    return {"schema_version":"interior.live_worklist.v1","target_families":500,"family_count_is_not_model_count":True,"registration_probe":runtime_status,"task_count":len(tasks),"registered_model_count":len(registered),"registered_priority_model_count":sum(t["form_registered"] for t in tasks),"priority_multi_form_contract_count":len(multi),"priority_multi_form_contracts":multi,"tasks":tasks}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",type=Path);a=p.parse_args();d=build();raw=json.dumps(d,indent=2,sort_keys=True)+"\n";
    if a.out:a.out.write_text(raw,encoding="utf8")
    print(json.dumps({k:d[k] for k in ("target_families","family_count_is_not_model_count","task_count","registered_model_count","registered_priority_model_count","priority_multi_form_contract_count")},sort_keys=True))
if __name__=="__main__":main()
