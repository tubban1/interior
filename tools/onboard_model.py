#!/usr/bin/env python3
"""P2 safe Form onboarding: propose -> native Blender sync -> independent GLB audit.

Never writes reviewed flags, staged URLs, production manifest or admissions.
Uses parameter compiler for every new Form, checks topology identity and exact
source generator. The existing 5-stage tools remain the only publish path.
"""
from __future__ import annotations
import argparse,ast,copy,hashlib,json,re,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"cloud"),str(ROOT/"tools/component_factory")]
import parameter_compiler
from parameter_compiler import compile_registry,resolve,digest
import catalog_discovery
from production_release_guard import verify_receipt
from build_parameter_shards import files as shard_files
from production.atomic_checkout_update import apply as apply_atomic_registry, recover as recover_atomic_registry

SAFE=re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{0,80}$")
GEN=re.compile(r"^interior_engine\.catalog\.items\.([_a-z][_a-z0-9]*):([a-zA-Z][_a-zA-Z0-9]*)$")
SOURCE=ROOT/"cloud/source_form_parameters.v1.json"
COMPILED=ROOT/"cloud/compiled_parameter_registry.v1.json"
INVENTORY=ROOT/"cloud/material_inventory.v1.json"

class OnboardError(ValueError):pass

def schema_check(name, spec):
    if not SAFE.fullmatch(name) or not isinstance(spec,dict):
        raise OnboardError("Invalid parameter identifier/descriptor")
    if set(spec)-{"type","unit","default","minimum","maximum","enum","description"}:
        raise OnboardError("Unknown native descriptor fields")
    kind=spec.get("type");val=spec.get("default")
    if kind=="number":typ=type(val) in (int,float)
    elif kind=="integer":typ=type(val) is int
    elif kind=="boolean":typ=type(val) is bool
    elif kind=="string":typ=type(val) is str
    else:typ=False
    if not typ:raise OnboardError("Default/type mismatch: "+name)
    if kind in ("number","integer"):
        import math
        if not math.isfinite(val):raise OnboardError("Non-finite default")
        for field in ("minimum","maximum"):
            if field in spec and type(spec[field]) not in (float,int):
                raise OnboardError("Invalid numeric bound")
        if "minimum" in spec and val<spec["minimum"]:raise OnboardError("Default below minimum")
        if "maximum" in spec and val>spec["maximum"]:raise OnboardError("Default above maximum")
        if "minimum" in spec and "maximum" in spec and spec["minimum"]>spec["maximum"]:
            raise OnboardError("Range inverted")
    if "enum" in spec:
        if not isinstance(spec["enum"],list) or val not in spec["enum"] or len(spec["enum"])>100:
            raise OnboardError("Invalid enum/default: "+name)
    return True

def generator_source(generator):
    """Static evidence only; Blender execution and QA still required."""
    if not isinstance(generator,str):return None
    m=GEN.fullmatch(generator)
    if not m:return None
    file=ROOT/"interior_engine/catalog/items"/(m.group(1)+".py")
    if not file.is_file():return None
    try:
        tree=ast.parse(file.read_text(encoding="utf-8-sig"))
        funcs={x.name for x in ast.walk(tree) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
    except (OSError,SyntaxError):return None
    return file.as_posix() if m.group(2) in funcs else None

def propose(spec:dict)->dict:
    if not isinstance(spec,dict):
        raise OnboardError("Form proposal must be JSON object")
    allowed={"family","form","inherit_from","params","overrides","remove_params","generator","reason","traits"}
    if set(spec)-allowed:raise OnboardError("Unknown proposal fields")
    family,form=spec.get("family"),spec.get("form")
    if not isinstance(family,str) or not SAFE.fullmatch(family) or not isinstance(form,str) or not SAFE.fullmatch(form):
        raise OnboardError("Invalid family/form identifier")
    family_info=next((r for r in catalog_discovery.inventory()["families"] if r["family"]==family),None)
    if family_info is None:
        raise OnboardError("Family not in approved ontology; review Category/Family identity first")
    source=json.loads(SOURCE.read_text(encoding="utf-8"))
    source_index={(f["family"],f["form"]):f for f in source["forms"]}
    previous=source_index.get((family,form))
    inherited=spec.get("inherit_from")
    if inherited:
        original=source_index.get((family,inherited))
        if original is None:raise OnboardError("inherit_from must name an authored Form of this Family")
        params=copy.deepcopy(original["params"])
    else:params={}
    fresh=spec.get("params",{})
    changed=spec.get("overrides",{})
    if not isinstance(fresh,dict) or not isinstance(changed,dict):
        raise OnboardError("params/overrides must be objects")
    if set(fresh)&set(changed):
        raise OnboardError("Use either new params or overrides for a key")
    for k in spec.get("remove_params",[]):
        if k not in params:raise OnboardError("Cannot remove inherited unknown param: "+str(k))
        del params[k]
    for key,entry in fresh.items():
        if key in params:raise OnboardError("Inherited key must use overrides: "+key)
        params[key]=copy.deepcopy(entry)
    for key,changes in changed.items():
        if key not in params or not isinstance(changes,dict):
            raise OnboardError("Override missing base parameter: "+str(key))
        params[key].update(copy.deepcopy(changes))
    if not params:raise OnboardError("Form has no native parameters; add or inherit them")
    for k,d in params.items():schema_check(k,d)
    inferred=sorted({parameter_compiler.trait_for(k) for k in params})
    if "traits" in spec and sorted(set(spec["traits"]))!=inferred:
        raise OnboardError("Trait declaration disagrees with semantic parameter classification")
    generator=spec.get("generator",previous["generator"] if previous else None)
    evidence=generator_source(generator)
    if previous and previous["params"]!=params:
        raise OnboardError("Existing native Form schema mutation requires a versioned migration")
    if previous and previous["generator"]!=generator:
        raise OnboardError("Existing generator cannot be silently replaced")
    # Compile the candidate as a synthetic registry without authorizing it
    # as real: the successful roundtrip only proves Schema consistency.
    if not previous:
        trial=copy.deepcopy(source)
        trial["forms"].append({"family":family,"form":form,
                              "generator":generator or "design_only:missing",
                              "params":params})
        trial["count"]=len(trial["forms"])
        trial["native_param_count"]=sum(len(x["params"]) for x in trial["forms"])
        compiled=compile_registry(trial)
        if resolve(compiled,family,form)!=params:
            raise OnboardError("Candidate parameter roundtrip mismatch")
    return {
        "family":family,"form":form,"category":family_info["category"],
        "status":"already_registered" if previous else
                 ("generator_source_found_needs_blender_registration" if evidence else "needs_generator"),
        "parameters":params,"traits":inferred,
        "generator":generator,"generator_source":evidence,
        "already_registered":bool(previous),
        "publishable":False,"reviewed":False,
        "candidate_fingerprint":digest({"family":family,"form":form,"params":params,
                                        "generator":generator}),
        "next_step":"Register in Blender catalog/items, export live registry, sync-source, "
                    "run component factory and independent five-stage QA",
    }

MIGRATIONS=ROOT/"cloud/parameter_migrations"
MIGRATION_ID=re.compile(r"^[0-9]{8}-[a-z0-9-]{1,48}$")

def check_migration(migration,old,latest,changed):
    """A reviewed, committed migration may replace the contract of UNPUBLISHED Forms only.

    Every changed Form must be listed with the exact digest of its old and new
    registry entry; nothing listed may be published, unchanged or unknown.
    """
    if not isinstance(migration,dict) or migration.get("schema_version")!=1:
        raise OnboardError("Invalid parameter migration")
    if not MIGRATION_ID.fullmatch(migration.get("id") or ""):
        raise OnboardError("Migration ID must be YYYYMMDD-<slug>")
    reason=migration.get("reason")
    if not isinstance(reason,str) or not 20<=len(reason)<=600:
        raise OnboardError("Migration requires a substantive reason")
    rows=migration.get("forms")
    if not isinstance(rows,list) or not rows:raise OnboardError("Migration lists no Forms")
    listed={}
    for row in rows:
        key=(row.get("family"),row.get("form"))
        if key in listed:raise OnboardError("Duplicate Form in migration")
        listed[key]=row
    if set(listed)!=set(changed):
        raise OnboardError("Migration must list exactly the changed Forms; unlisted=%s stale=%s"%(
            sorted(set(changed)-set(listed)),sorted(set(listed)-set(changed))))
    manifest=json.loads((ROOT/"cloud/manifest.json").read_text(encoding="utf-8"))
    published={(a["family"],a["form"]) for a in manifest["assets"]}
    for key,row in listed.items():
        if key in published:
            raise OnboardError("Published Form contract is immutable: %s/%s"%key)
        if row.get("old_sha256")!=digest(old[key]) or row.get("new_sha256")!=digest(latest[key]):
            raise OnboardError("Migration digest mismatch for %s/%s"%key)
    return sorted(listed)

def sync_source(source:dict,*,apply:bool=False,blender_provenance:bool=False,migration=None)->dict:
    current=json.loads(SOURCE.read_text(encoding="utf-8"))
    if not isinstance(source,dict) or source.get("schema_version")!=1 or not source.get("blender_version"):
        raise OnboardError("Invalid live Blender registry snapshot")
    if source.get("count")!=len(source.get("forms",[])):
        raise OnboardError("Count mismatch")
    if source.get("native_param_count")!=sum(len(x.get("params",{})) for x in source["forms"]):
        raise OnboardError("Native parameter count mismatch")
    old={(x["family"],x["form"]):x for x in current["forms"]}
    latest={(x["family"],x["form"]):x for x in source["forms"]}
    if len(latest)!=len(source["forms"]):raise OnboardError("Duplicate Family/Form registration")
    removed=set(old)-set(latest)
    changed={k for k in old.keys()&latest.keys() if old[k]!=latest[k]}
    if removed:
        raise OnboardError("Existing source Form deleted/changed; separate migration required")
    migrated=[]
    if changed:
        if migration is None:
            raise OnboardError("Existing source Form deleted/changed; separate migration required")
        migrated=check_migration(migration,old,latest,changed)
        for family,form in migrated:
            entry=latest[(family,form)]
            if not generator_source(entry["generator"]):
                raise OnboardError("Unverifiable migrated Blender generator: "+family+"/"+form)
            for k,d in entry["params"].items():schema_check(k,d)
    elif migration is not None:
        raise OnboardError("Migration supplied but no existing Form changed")
    families={x["family"] for x in catalog_discovery.inventory()["families"]}
    additions=sorted(set(latest)-set(old))
    for family,form in additions:
        entry=latest[(family,form)]
        if family not in families:raise OnboardError("Unknown Family in new Blender source: "+family)
        if not generator_source(entry["generator"]):
            raise OnboardError("Unverifiable new Blender generator: "+family+"/"+form)
        for k,d in entry["params"].items():schema_check(k,d)
    compiled=compile_registry(source)
    for row in source["forms"]:
        if resolve(compiled,row["family"],row["form"])!=row["params"]:
            raise OnboardError("Compiled source drift")
    shards=shard_files(compiled,source)
    if apply:
        if not blender_provenance:
            raise OnboardError("Apply requires fresh Blender execution, not arbitrary JSON")
        # Stage all artifacts, durable backups, fail-closed crash marker.
        # Git PR/CI then commits the complete verified metadata set.
        target=ROOT/"cloud/parameter_registry"
        staged={target/rel:raw for rel,raw in shards.items()}
        staged[SOURCE]=json.dumps(source,sort_keys=True,ensure_ascii=False,indent=2)+"\n"
        staged[COMPILED]=json.dumps(compiled,sort_keys=True,ensure_ascii=False,indent=2)+"\n"
        apply_atomic_registry(ROOT,staged)
    return {"status":"source_synced" if apply else "sync_dry_run",
            "new_forms":[{"family":a,"form":b} for a,b in additions],
            "existing_forms_preserved":len(old)-len(migrated),
            "migrated_unpublished_forms":[{"family":a,"form":b} for a,b in migrated],
            "migration_id":migration["id"] if migration else None,
            "compiled_forms":len(latest),
            "family_shards":len(shards)-1,
            "schema_sha256":digest(compiled),
            "asset_published":False,"approval_bypassed":False}

def audit_published_asset(asset_id:str,glb_path:Path,*,apply:bool=False)->dict:
    import struct
    manifest=json.loads((ROOT/"cloud/manifest.json").read_text(encoding="utf-8"))
    candidates=[a for a in manifest["assets"] if a.get("id")==asset_id]
    if len(candidates)!=1:raise OnboardError("Asset not present uniquely in approved manifest")
    asset=candidates[0]
    if not (asset.get("reviewed") is True and asset.get("public_url") and
            asset.get("glb_sha256") and asset.get("admission_receipt")):
        raise OnboardError("No approved publication/independent gate receipt")
    verify_receipt(ROOT,asset["admission_receipt"],asset)
    blob=glb_path.read_bytes()
    if hashlib.sha256(blob).hexdigest()!=asset["glb_sha256"]:
        raise OnboardError("Actual local GLB does not match admitted published SHA")
    if len(blob)<20 or blob[:4]!=b"glTF" or int.from_bytes(blob[8:12],"little")!=len(blob):
        raise OnboardError("Invalid full GLB file")
    length=int.from_bytes(blob[12:16],"little")
    if blob[16:20]!=b"JSON" or length>20000000:raise OnboardError("Invalid GLB JSON chunk")
    payload=json.loads(blob[20:20+length].decode("utf8"))
    from collections import Counter
    usage=Counter(q.get("material") for mesh in payload.get("meshes",[])
                  for q in mesh.get("primitives",[]) if "material" in q)
    rows=[]
    for idx,mat in enumerate(payload.get("materials",[])):
        name=mat.get("name","")
        if not re.fullmatch(r"(?:Interior/)?[a-z0-9_]+",name) or usage[idx]<=0:
            continue
        pbr=mat.get("pbrMetallicRoughness",{})
        rows.append({
            "material":name,"mesh_primitives":usage[idx],
            "opaque":mat.get("alphaMode","OPAQUE")=="OPAQUE" and not any(
                name in mat.get("extensions",{}) for name in ("KHR_materials_transmission","KHR_materials_volume")),
            "metallic":round(float(pbr.get("metallicFactor",1)),3),
            "roughness":round(float(pbr.get("roughnessFactor",1)),3),
            "has_base_color_texture":"baseColorTexture" in pbr,
            "has_normal_map":"normalTexture" in mat,
            "has_roughness_texture":"metallicRoughnessTexture" in pbr,
        })
    if not rows:raise OnboardError("No verified named/material-used GLB slots")
    inventory=json.loads(INVENTORY.read_text(encoding="utf-8"))
    key=(asset["family"],asset["form"],asset["glb_sha256"])
    prior=next((a for a in inventory["assets"] if (a["family"],a["form"],a["glb_sha256"])==key),None)
    row={"asset_id":asset_id,"family":asset["family"],"form":asset["form"],
         "glb_sha256":asset["glb_sha256"],"materials":sorted(rows,key=lambda m:m["material"])}
    if prior and prior!=row:raise OnboardError("Existing immutable SHA material audit drift")
    if apply and not prior:
        inventory["assets"].append(row)
        inventory["assets"].sort(key=lambda x:(x["family"],x["form"],x["glb_sha256"]))
        INVENTORY.write_text(json.dumps(inventory,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    return {"status":"already_audited" if prior else ("audited" if apply else "audit_dry_run"),
            "asset_id":asset_id,"sha256":asset["glb_sha256"],
            "audited_material_slots":len(rows),"asset_published_previously":True,
            "manifest_modified":False,"approval_bypassed":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="op",required=True)
    a=sub.add_parser("propose");a.add_argument("--spec",type=Path,required=True)
    a.add_argument("--out",type=Path)
    b=sub.add_parser("sync-source");b.add_argument("--blender",type=Path,required=True)
    b.add_argument("--apply",action="store_true")
    b.add_argument("--migration",type=Path,help="Committed cloud/parameter_migrations/<id>.json")
    b.add_argument("--dump-live",type=Path,help="Also write the live Blender snapshot here (for drafting a migration)")
    c=sub.add_parser("audit-asset");c.add_argument("--asset-id",required=True)
    c.add_argument("--glb",type=Path,required=True);c.add_argument("--apply",action="store_true")
    sub.add_parser("recover-source",help="Restore metadata after interrupted apply")
    args=p.parse_args()
    try:
        if args.op=="recover-source":
            result=recover_atomic_registry(ROOT)
        elif args.op=="propose":
            result=propose(json.loads(args.spec.read_text(encoding="utf-8")))
            if args.out:
                if args.out.exists():raise OnboardError("Do not overwrite an immutable proposal")
                args.out.parent.mkdir(parents=True,exist_ok=True)
                args.out.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
        elif args.op=="sync-source":
            if not args.blender.is_file():raise OnboardError("Blender executable required")
            migration=None
            if args.migration:
                path=args.migration.resolve()
                if path.parent!=MIGRATIONS.resolve() or not path.is_file():
                    raise OnboardError("Migration must be a file in cloud/parameter_migrations")
                migration=json.loads(path.read_text(encoding="utf-8"))
                if migration.get("id")!=path.stem:raise OnboardError("Migration ID must equal its file name")
            import workflow
            with tempfile.TemporaryDirectory(prefix="interior-parameter-sync-") as dir:
                dst=Path(dir)/"source.json"
                # One Blender process machine-wide: take the shared lock.
                with workflow.file_lock(".interior_blender.lock"):
                    proc=subprocess.run([str(args.blender),"-b","-t","1","--python",
                            str(ROOT/"tools/export_live_blender_registry.py"),"--",
                            "--out",str(dst)],cwd=ROOT,text=True,capture_output=True,timeout=180)
                if proc.returncode!=0 or not dst.is_file():
                    raise OnboardError("Real Blender registry export failed: "+proc.stderr[-500:])
                live=json.loads(dst.read_text())
                if args.dump_live:
                    args.dump_live.write_text(json.dumps(live,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
                result=sync_source(live,apply=args.apply,blender_provenance=True,migration=migration)
        else:result=audit_published_asset(args.asset_id,args.glb,apply=args.apply)
        print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))
        return 0
    except (OnboardError,ValueError,OSError,subprocess.TimeoutExpired) as error:
        print(json.dumps({"status":"blocked","reason":str(error)}),file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
