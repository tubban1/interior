"""Interior V3 exact-Form preflight and complete handoff gate (read only, fail closed).

It does NOT sign visual QA or release; HANDOFF_OK_NOT_PUBLISHED is never
evidence of Stage 4/5 approval. Use production_release_guard for publication.
"""
from __future__ import annotations
import argparse,hashlib,json,pathlib,re,struct,sys

SHA=re.compile(r"^[a-f0-9]{64}$")
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()
def load(p,errors,label):
    try:
        if not p.is_file():errors.append(label+": MISSING "+str(p));return {}
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError,UnicodeError,ValueError) as e:
        errors.append(label+": invalid JSON "+str(e));return {}
def check(task,repo,candidate,phase):
    errors=[];checks=[]
    t=load(task,errors,"task")
    i=t.get("identity") or {}
    family,form=i.get("family"),i.get("form")
    if not isinstance(family,str) or not re.fullmatch("[a-z][a-z0-9_]*",family):
        errors.append("task family ID invalid");family="_invalid"
    if not isinstance(form,str) or not re.fullmatch("[A-Za-z][A-Za-z0-9_]*",form):
        errors.append("task Form ID invalid");form="_invalid"
    reg=load(repo/"cloud"/"parameter_registry"/"families"/(family+".json"),errors,"official registry")
    registered=(reg.get("forms") or {}).get(form)
    if not isinstance(registered,dict):
        errors.append("FORM_NOT_REGISTERED: "+family+"/"+form)
    else:
        checks.append("registered_form")
    itempath=candidate/"item.json"
    item=load(itempath,errors,"runtime item contract")
    if item.get("family")!=family or item.get("form")!=form:
        errors.append("item.json identity mismatch")
    if item.get("version")!="1.0":
        errors.append("item.json version != 1.0")
    if item.get("generator")!=((registered or {}).get("generator")):
        errors.append("item.json generator != official registry generator")
    params=item.get("params")
    if not isinstance(params,dict) or not params:
        errors.append("item.json has no concrete Form params")
        params={}
    if isinstance(registered,dict) and set(registered.get("param_keys") or [])!=set(params):
        errors.append("item.json param keys != official registry")
    for key,p in params.items():
        if not isinstance(p,dict):errors.append(key+": param definition is not object");continue
        typ=p.get("type");v=p.get("default")
        if typ not in ("integer","number","string","boolean"):errors.append(key+": invalid type")
        if v is None:errors.append(key+": default missing")
        if not isinstance(p.get("description"),str) or not p.get("description").strip():
            errors.append(key+": description missing")
        if typ in ("integer","number"):
            if isinstance(v,bool) or not isinstance(v,(float,int)):
                errors.append(key+": numeric default invalid")
            if not all(isinstance(p.get(n),(float,int)) for n in ("minimum","maximum")):
                errors.append(key+": numeric min/max missing")
            elif isinstance(v,(float,int)) and not p["minimum"]<=v<=p["maximum"]:
                errors.append(key+": numeric default out of range")
        elif typ=="boolean" and not isinstance(v,bool):errors.append(key+": boolean default invalid")
        elif typ=="string" and not isinstance(v,str):errors.append(key+": string default invalid")
    for name in ("metadata","layout_rules","thumbnail"):
        if name not in item:errors.append("item.json missing "+name)
    meta=item.get("metadata")
    if not isinstance(meta,dict):meta={}
    for name in ("bbox_cm","mount","clearance_cm","support_surfaces","role"):
        if name not in meta:errors.append("item.json metadata missing "+name)
    resolution=load(candidate/"parameter_resolution.json",errors,"semantic resolution")
    excluded=resolution.get("not_applicable")
    if not isinstance(excluded,dict):
        errors.append("parameter_resolution.json must contain not_applicable reasons");excluded={}
    wanted=set(((t.get("parameter_contract") or {}).get("semantics") or {}))
    missing=wanted-set(params)-set(excluded)
    if missing:errors.append("unresolved task parameter semantics: "+",".join(sorted(missing)))
    for k,v in excluded.items():
        if k in params or not isinstance(v,str) or len(v.strip())<12:
            errors.append("invalid not_applicable reason: "+k)
    approval=load(candidate/"form_preflight_approval.json",errors,"form preflight approval")
    if (approval.get("family"),approval.get("form"))!=(family,form) or approval.get("approved") is not True:
        errors.append("form preflight approval not bound/approved")
    if not isinstance(approval.get("reviewer"),str) or len(approval["reviewer"].strip())<3:
        errors.append("named independent preflight reviewer missing")
    if not SHA.fullmatch(str(approval.get("item_json_sha256"))):
        errors.append("preflight SHA missing")
    elif itempath.is_file() and digest(itempath)!=approval["item_json_sha256"]:
        errors.append("preflight item.json SHA mismatch")
    if family=="bed_rail" or form=="safety":
        risk=load(candidate/"risk_profile.json",errors,"risk and mounting profile")
        required=("intended_use","target_user","compatible_bed_type","host_mount_anchor",
           "installation_height_cm","measured_opening_gaps_cm",
           "gap_measurement_evidence","applicable_requirements_or_not_certified","reviewer","decision")
        for k in required:
            if risk.get(k) in (None,"",[]):errors.append("risk_profile.json missing "+k)
        if risk.get("decision")!="APPROVED_FOR_DIGITAL_VISUALIZATION":
            errors.append("no signed digital visualization risk decision")
        if risk.get("physical_safety_certified") is True and not risk.get("independent_physical_certification_evidence"):
            errors.append("unsupported physical safety certification claim")
    if phase=="handoff":
        required=("item.glb","parameter_form.json","material_slots.json","build.json",
          "import_check.json","inspection.json","parameter_effect_tests.json",
          "qa/iso.png","qa/front.png","qa/back.png","qa/side.png","qa/top.png","qa/material_macro.png")
        for rel in required:
            if not (candidate/rel).is_file():errors.append("handoff missing "+rel)
        glb=candidate/"item.glb"
        if glb.is_file():
            try:
                with glb.open("rb") as fp:magic,version,size=struct.unpack("<4sII",fp.read(12))
                if magic!=b"glTF" or version!=2 or size!=glb.stat().st_size:
                    errors.append("GLB2 header/size failed")
                else:checks.append("glb_header");checks.append("sha:"+digest(glb))
            except (OSError,struct.error):errors.append("GLB header unreadable")
        effects=load(candidate/"parameter_effect_tests.json",errors,"parameter tests")
        if effects.get("overall")!="PASS" or not effects.get("cases") or not effects.get("invalid_input_cases"):
            errors.append("parameter effect/negative evidence missing")
        imp=load(candidate/"import_check.json",errors,"import check")
        if imp.get("status")!="PASS":errors.append("Blender reimport not confirmed")
    state="BLOCKED" if errors else ("PREFLIGHT_OK" if phase=="preflight" else "HANDOFF_OK_NOT_PUBLISHED")
    return {"task":t.get("task_id"),"family":family,"form":form,"phase":phase,
      "status":state,"errors":errors,"checks":checks,
      "scope":"Read-only structural gate; cannot approve visual quality, physical safety or release."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--task",type=pathlib.Path,required=True)
    p.add_argument("--repo-root",type=pathlib.Path,required=True)
    p.add_argument("--candidate-dir",type=pathlib.Path,required=True)
    p.add_argument("--phase",choices=("preflight","handoff"),default="preflight")
    p.add_argument("--out",type=pathlib.Path)
    args=p.parse_args()
    result=check(args.task,args.repo_root,args.candidate_dir,args.phase)
    payload=json.dumps(result,indent=2,ensure_ascii=False)
    print(payload)
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(payload+"\n",encoding="utf8")
    return 0 if result["status"]!="BLOCKED" else 2
if __name__=="__main__":sys.exit(main())
