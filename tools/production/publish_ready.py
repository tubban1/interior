"""Publish a fully admitted Ready GLB to immutable Vercel Blob and emit PR proposal files."""
from __future__ import annotations
import argparse, hashlib, json, math, shutil, sys, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"tools/production"),str(ROOT/"tools/component_factory")]
from five_stage_packet import validate, HandoffRejected
from production_release_guard import verify_cloud_manifest, verify_receipt, ReleaseBlocked
from production_release_guard import GATES
from visual_review_contract import validate_review, kind

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def verify_admitted_item_metadata(packet:dict, packet_path:Path, glb:Path,
                                  admission:dict)->dict:
    """Bind the *actual* release metadata to both QA and independent admission.

    Existing published assets are immutable; this stronger gate is only for
    NEW publication proposals. A stale or substituted item.json fails before
    the first remote GET and cannot be promoted into catalog dimensions.
    """
    path=glb.with_name("item.json")
    if not path.is_file() or path.is_symlink():
        raise ValueError("Verified generated item.json metadata is required")
    evidence=[e for e in packet.get("evidence",[])
              if e.get("role")=="item_metadata"]
    if len(evidence)!=1:
        raise ValueError("Stage-3 Ready packet must pin item_metadata SHA")
    record=evidence[0]
    expected=sha(path)
    candidate=(packet_path.resolve().parent/record["path"]).resolve()
    if (candidate!=path.resolve() or expected!=record.get("sha256")):
        raise ValueError("Item metadata SHA differs from Stage-3 Ready evidence")
    geometry=(admission.get("gates") or {}).get("geometry") or {}
    if geometry.get("item_metadata_sha256")!=expected:
        raise ValueError("Independent geometry admission must pin exact item metadata SHA")
    machines=[e for e in packet.get("evidence",[]) if e.get("role")=="machine_qa"]
    if len(machines)!=1:
        raise ValueError("Machine QA evidence missing")
    machine_file=(packet_path.resolve().parent/machines[0]["path"]).resolve()
    machine=json.loads(machine_file.read_text(encoding="utf-8-sig"))
    if machine.get("item_metadata_sha256")!=expected:
        raise ValueError("Machine QA must bind approved item metadata SHA")
    item=json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(item,dict):
        raise ValueError("Invalid item metadata")
    bbox=item.get("bbox_cm") or (item.get("metadata") or {}).get("bbox_cm")
    if not isinstance(bbox,dict):
        raise ValueError("Bounding box metadata missing")
    for key in ("min","max","size"):
        vector=bbox.get(key)
        if (not isinstance(vector,list) or len(vector)!=3 or any(
                type(n) not in (int,float) or not math.isfinite(n) for n in vector)):
            raise ValueError("Bounding box must contain finite min/max/size vectors")
    if any(s<=0 or not math.isclose(mx-mn,s,abs_tol=0.6)
           for mn,mx,s in zip(bbox["min"],bbox["max"],bbox["size"])):
        raise ValueError("Bounding box dimensions not consistent with min/max")
    # An item SHA binds metadata bytes, but does not by itself prove its
    # *physical* dimensions. Compare it with the exact GLB's independent
    # Blender reimport measurements from machine QA, also approved at the
    # geometry gate. This prevents a false bbox pinned before review.
    if machine.get("sha256")!=admission.get("glb_sha256") or (
            machine.get("blender_reimport") is not True):
        raise ValueError("Machine QA must reimport the exact approved GLB")
    measured=(machine.get("facts") or {}).get("bbox_cm")
    if (not isinstance(measured,list) or len(measured)!=3 or any(
            type(v) not in (int,float) or not math.isfinite(v) or v<=0
            for v in measured)):
        raise ValueError("Independent Blender reimport bbox evidence missing")
    if geometry.get("measured_bbox_cm")!=measured:
        raise ValueError("Independent geometry admission must approve measured reimport bbox")
    if any(abs(actual-reported)>max(2.0,0.02*reported)
           for actual,reported in zip(measured,bbox["size"])):
        raise ValueError("Metadata bbox contradicts exact GLB Blender reimport measurement")
    params=item.get("actual_params") or item.get("params")
    if not isinstance(params,dict) or not params:
        raise ValueError("Blender actual parameter tuple missing")
    if any(isinstance(x,float) and not math.isfinite(x) for x in params.values()):
        raise ValueError("Non-finite parameter values in model release")
    return item


def prepare_catalog_proposal(root:Path, asset:dict, item:dict, previous:dict)->dict|None:
    """MCP requires manifest.catalog_forms == catalog_index.count on deploy.

    New reviewed Forms must appear in BOTH files. Signed assets cannot be
    admitted into an incoherent Form registry. Never infer metadata or fake
    Form geometry from the Family name; exact Blender generator evidence is
    mandatory for first publication of a Form.
    """
    catalog_path=root/"cloud/catalog_index.json"
    if not catalog_path.is_file():
        return None  # legacy isolated release fixtures lack catalog metadata
    catalog=json.loads(catalog_path.read_text(encoding="utf-8-sig"))
    key=asset["family"],asset["form"]
    existing={(r["family"],r["form"]) for r in catalog["items"]}
    if len(existing)!=catalog["count"]:
        raise ValueError("Cloud catalog Form inventory is not internally consistent")
    if key not in existing:
        source_path=root/"cloud/source_form_parameters.v1.json"
        if not source_path.is_file():
            raise ValueError("New released Form requires verified Blender source parameter registry")
        source=json.loads(source_path.read_text(encoding="utf-8-sig"))
        native=next((r for r in source["forms"]
                     if (r["family"],r["form"])==key),None)
        if native is None:
            raise ValueError("New published Form has no registered Blender generator")
        defaults={k:d["default"] for k,d in native["params"].items()}
        if asset["params"]!=defaults:
            raise ValueError("First Form publication must use the measured Blender default tier")
        metadata=item.get("metadata")
        bbox=item.get("bbox_cm") or (metadata or {}).get("bbox_cm")
        rules=item.get("layout_rules")
        if (not isinstance(metadata,dict) or not isinstance(bbox,dict)
                or not isinstance(bbox.get("size"),list)
                or not isinstance(rules,list) or not rules):
            raise ValueError("New Form needs actual generated metadata, bbox and layout rules")
        dimension_parameters={
            name:{"minimum":d.get("minimum"),"maximum":d.get("maximum"),
                  "default":d["default"],"unit":d.get("unit","unitless")}
            for name,d in native["params"].items()
            if d["type"] in ("number","integer")
        }
        catalog["items"].append({
            "family":asset["family"],"form":asset["form"],
            "params":native["params"],
            "default_params":defaults,
            "metadata":metadata,"bbox_cm":bbox,
            "mount":metadata.get("mount","floor"),
            "support_surfaces":metadata.get("support_surfaces",[]),
            "layout_rules":rules,"dimension_parameters":dimension_parameters,
        })
        catalog["items"].sort(key=lambda r:(r["family"],r["form"]))
        catalog["count"]=len(catalog["items"])
        catalog["families"]=sorted({r["family"] for r in catalog["items"]})
    previous["catalog_forms"]=catalog["count"]
    previous["catalog_families"]=len(catalog["families"])
    if (asset["family"],asset["form"]) not in {(r["family"],r["form"]) for r in catalog["items"]}:
        raise ValueError("Released asset missing from proposed catalog")
    return catalog


def publish(packet_path,glb,admission_path,*,dry_run=True,out=ROOT/"output/production/publish-proposals",evidence_root=ROOT,staged_receipt=None):
    packet=json.loads(packet_path.read_text(encoding="utf-8-sig")); folder=packet_path.resolve().parent
    checked=validate(packet,folder)
    if checked["stage"]!=3 or checked["result"]!="ready": raise ValueError("Publishing requires a verified Stage-3 Ready packet")
    glb=glb.resolve(); digest=sha(glb)
    entry=next((x for x in packet["evidence"] if x["role"]=="candidate_glb"),None)
    if not entry or entry["sha256"]!=digest: raise ValueError("GLB is not the exact Ready candidate")
    admission=json.loads(admission_path.read_text(encoding="utf-8-sig"))
    required=("family","form","version","asset_id","reviewer","reviewed_at","gates")
    if any(not admission.get(k) for k in required): raise ValueError("Existing seven-gate admission receipt required; no evidence will be synthesized")
    gates=admission.get("gates")
    if not isinstance(gates,dict) or any(not isinstance(gates.get(g),dict) or gates[g].get("status")!="PASS" or not gates[g].get("proofs") for g in GATES): raise ValueError("All seven existing release gates and proof references must be present and PASS")
    if admission.get("glb_sha256")!=digest: raise ValueError("Seven-gate receipt must pin the exact Ready GLB SHA")
    visual_hashes=[]
    for gate in GATES:
        allowed=("human","vision") if gate=="visual" else (("human","vision","system") if gate=="studio" else ("human","system"))
        if kind(gates[gate].get("reviewer")) not in allowed: raise ValueError("Invalid reviewer for release gate: "+gate)
        for proof in gates[gate]["proofs"]:
            rel=proof.get("path")
            if not isinstance(rel,str) or not rel.startswith("docs/asset-admissions/") or ".." in Path(rel).parts: raise ValueError("Invalid existing gate evidence path")
            source=evidence_root/rel
            if not source.is_file() or sha(source)!=proof.get("sha256"): raise ValueError("Existing gate proof missing or hash mismatch: "+rel)
            if gate=="visual": visual_hashes.append(proof["sha256"])
    if gates["geometry"].get("glb_validator_errors")!=0 or gates["geometry"].get("reimport_material_fidelity") is not True: raise ValueError("Geometry/material gate evidence incomplete")
    if gates["visual"].get("verdict")!="ADMITTED": raise ValueError("Visual gate not admitted")
    if gates["rights"].get("license_verified") is not True: raise ValueError("Rights gate incomplete")
    if gates["studio"].get("browser_rendered") is not True: raise ValueError("Studio gate incomplete")
    if gates["devices"].get("desktop") is not True or gates["devices"].get("mobile") is not True: raise ValueError("Device gate incomplete")
    if gates["staging"].get("deployed_tested") is not True or gates["staging"].get("remote_sha256")!=digest: raise ValueError("Staging gate must prove the exact remote SHA")
    if gates["rollback"].get("fallback_tested") is not True: raise ValueError("Rollback gate incomplete")
    try: validate_review(admission,digest,visual_hashes)
    except ValueError as exc: raise ValueError("Visual review is not independently valid: "+str(exc)) from exc
    policy=json.loads((ROOT/"catalog/release_storage_policy.v1.json").read_text(encoding="utf8"))
    key=policy["immutable_path_template"].format(
        family=admission["family"],form=admission["form"],
        version=admission["version"],sha256=digest)
    if packet.get("task_id")!="family:%s/form:%s"%(admission["family"],admission["form"]):
        raise ValueError("Ready packet task ID must bind exact Family/Form")
    if dry_run:
        return {"status":"dry_run","family":admission["family"],"form":admission["form"],
                "key":key,"glb_sha256":digest,"ready_packet":str(packet_path),
                "admission_receipt":str(admission_path),"network_called":False,
                "requires_staged_blob_receipt":True}
    if staged_receipt is None:
        raise ValueError("First stage immutable GLB through stage_blob.py and collect 7 independent gate proofs")
    staged=json.loads(Path(staged_receipt).read_text(encoding="utf-8-sig"))
    if staged.get("state")!="staging_only_not_published" or staged.get("network_called") is not True:
        raise ValueError("Actual staging receipt with GET byte verification required")
    if (staged.get("task_id")!=packet["task_id"] or
        staged.get("glb_sha256")!=digest or staged.get("remote_sha256")!=digest or
        staged.get("key")!=key or staged.get("source_commit")!=packet["source_commit"]):
        raise ValueError("Staged GLB identity/commit/hash not equal to exact approved candidate")
    url=staged.get("staged_url","")
    parts=__import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(url)
    if (parts.scheme!="https" or parts.hostname!=policy["connected_blob_public_host"] or
        parts.query or parts.fragment or not parts.path.endswith("/"+digest+".glb")):
        raise ValueError("Staged URL must match exact configured Interior Blob host/path")
    if admission.get("public_url") and admission["public_url"]!=url:
        raise ValueError("Admission public URL differs from verified staging URL")
    # Never trust a mutable sibling file after GLB/stage review. Bind its
    # bytes to independent geometry admission and machine QA before network.
    item=verify_admitted_item_metadata(packet,packet_path,glb,admission)
    if item.get("family")!=admission["family"] or item.get("form")!=admission["form"]:
        raise ValueError("Generated metadata Family/Form mismatch")
    h=hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(url,method="GET"),timeout=90) as response:
        for part in iter(lambda:response.read(1048576),b""): h.update(part)
    remote_sha=h.hexdigest()
    if remote_sha!=digest:
        raise ValueError("Current remote GET SHA differs from admitted candidate")
    admission["public_url"]=url
    admission["glb_sha256"]=digest
    if out.exists(): raise ValueError("Manifest proposal path already exists; outputs are immutable")
    bbox=item.get("bbox_cm") or (item.get("metadata") or {}).get("bbox_cm")
    if not isinstance(bbox,dict) or not isinstance(bbox.get("size"),list):
        raise ValueError("Actual item bounding box required, not fabricated")
    metadata=item.get("metadata") or {}
    asset={
        "id":admission["asset_id"],"family":admission["family"],
        "form":admission["form"],"version":admission["version"],
        "bbox":bbox,"metadata":metadata,"mount":metadata.get("mount","floor"),
        "params":item.get("actual_params") or item.get("params") or {},
        "support_surfaces":metadata.get("support_surfaces",[]),
        "tier_params":{},"size_bytes":glb.stat().st_size,
        "glb_relative_path":key,
        "reviewed":True,"public_url":url,"glb_sha256":digest,
    }
    out.mkdir(parents=True,exist_ok=False)
    proof_root=out/"docs/asset-admissions"
    proof_root.mkdir(parents=True,exist_ok=True)
    for gate in GATES:
        for proof in admission["gates"][gate]["proofs"]:
            rel=proof["path"]
            source=evidence_root/rel
            dest=out/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():shutil.copyfile(source,dest)
            if sha(dest)!=proof["sha256"]:
                raise ValueError("Copied gate proof no longer matches source SHA")
    receipt=proof_root/admission["family"]/admission["form"]/(admission["version"]+"-"+digest[:8]+".json")
    receipt.parent.mkdir(parents=True,exist_ok=True)
    if receipt.exists(): raise ValueError("Immutable admission receipt collision")
    admission["schema_version"]="1.0"
    receipt.write_text(json.dumps(admission,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8",newline="\n")
    asset["admission_receipt"]=receipt.relative_to(out).as_posix()
    asset["admission_sha256"]=sha(receipt)
    current=json.loads((ROOT/"cloud/manifest.json").read_text(encoding="utf-8-sig"))
    # Existing published GLBs must keep all signed receipts and gate proofs
    # when a new proposal includes them in its combined offline manifest.
    for old_asset in current["assets"]:
        if old_asset.get("reviewed") is not True or not old_asset.get("public_url"):
            continue
        old_receipt=old_asset.get("admission_receipt")
        verify_receipt(ROOT,old_receipt,old_asset)
        prior=json.loads((ROOT/old_receipt).read_text(encoding="utf-8-sig"))
        carry=[old_receipt]+[proof["path"] for gate in prior["gates"].values()
                             for proof in gate["proofs"]]
        for relative in sorted(set(carry)):
            source=ROOT/relative
            target=out/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists(): shutil.copyfile(source,target)
            if sha(target)!=sha(source):
                raise ValueError("Existing published model gate evidence changed: "+relative)
    entries=current["assets"]
    if any(x.get("id")==asset["id"] for x in entries):
        raise ValueError("Asset ID already in production manifest; do not mutate immutable version")
    prior_form={(x["family"],x["form"]) for x in entries}
    prior_family={x["family"] for x in entries}
    entries.append(asset)
    current["asset_count"]=len(entries)
    # A new Form may already be present in the old static cloud catalog;
    # blindly incrementing manifest.catalog_forms would break all MCP startup.
    proposed_catalog=prepare_catalog_proposal(ROOT,asset,item,current)
    if proposed_catalog is None:
        # Only legacy test fixtures with no catalog file use the historical
        # fallback; production always enforces exact catalog/manifest parity.
        if (asset["family"],asset["form"]) not in prior_form:
            current["catalog_forms"]=int(current.get("catalog_forms",len(prior_form)))+1
        if asset["family"] not in prior_family:
            current["catalog_families"]=int(current.get("catalog_families",len(prior_family)))+1
    current["total_glb_bytes"]=int(current.get("total_glb_bytes",0))+asset["size_bytes"]
    catalog_proposal_path=None
    if proposed_catalog is not None:
        catalog_proposal_path=out/"proposed_cloud_catalog_index.json"
        catalog_proposal_path.write_text(
            json.dumps(proposed_catalog,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8",newline="\n")
    manifest=out/"proposed_cloud_manifest.json"
    manifest.write_text(json.dumps(current,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8",newline="\n")
    guarded=verify_cloud_manifest(manifest,root=out,allowed_hosts=set(policy["allowed_hosts"]))
    return {"status":"remote_verified_manifest_proposal_not_live",
            "url":url,"key":key,"glb_sha256":digest,"remote_sha256":remote_sha,
            "receipt":str(receipt),"manifest_proposal":str(manifest),
            "catalog_proposal":str(catalog_proposal_path) if catalog_proposal_path else None,
            "release_guard":guarded}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--packet",type=Path,required=True); p.add_argument("--glb",type=Path,required=True); p.add_argument("--admission",type=Path,required=True); p.add_argument("--out",type=Path,default=ROOT/"output/production/publish-proposals"); p.add_argument("--staged-receipt",type=Path); p.add_argument("--publish",action="store_true",help="verify already staged Blob and produce immutable PR proposal; default offline dry-run")
    a=p.parse_args();
    try: print(json.dumps(publish(a.packet,a.glb,a.admission,dry_run=not a.publish,out=a.out,staged_receipt=a.staged_receipt),indent=2,sort_keys=True)); return 0
    except (ValueError,OSError,HandoffRejected,ReleaseBlocked,RuntimeError) as e: print(json.dumps({"status":"blocked","reason":str(e)}),file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
