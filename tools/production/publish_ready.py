"""Publish a fully admitted Ready GLB to immutable Vercel Blob and emit PR proposal files."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"tools/production"),str(ROOT/"tools/component_factory")]
from five_stage_packet import validate, HandoffRejected
from production_release_guard import verify_cloud_manifest, ReleaseBlocked
from production_release_guard import GATES
from visual_review_contract import validate_review, kind

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def publish(packet_path,glb,admission_path,*,dry_run=True,out=ROOT/"output/production/publish-proposals",evidence_root=ROOT):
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
    if not os.environ.get("BLOB_READ_WRITE_TOKEN") and not dry_run: raise ValueError("BLOB_READ_WRITE_TOKEN is required in environment")
    key=f"interior/{admission['family']}/{admission['form']}/{digest[:8]}.glb"
    url=None; remote_sha=None
    if dry_run:
        return {"status":"dry_run","family":admission["family"],"form":admission["form"],"key":key,"glb_sha256":digest,"ready_packet":str(packet_path),"admission_receipt":str(admission_path),"network_called":False}
    script="""import { put } from '@vercel/blob'; import fs from 'node:fs'; const [file,key]=process.argv.slice(1); const r=await put(key,fs.createReadStream(file),{access:'public',addRandomSuffix:false,allowOverwrite:false,token:process.env.BLOB_READ_WRITE_TOKEN,contentType:'model/gltf-binary'}); process.stdout.write(JSON.stringify({url:r.url}));"""
    proc=subprocess.run(["node","--input-type=module","-e",script,str(glb),key],capture_output=True,text=True)
    if proc.returncode: raise RuntimeError("Vercel Blob SDK upload failed; credentials and raw diagnostics were suppressed")
    url=json.loads(proc.stdout)["url"]
    req=urllib.request.Request(url,method="GET")
    with urllib.request.urlopen(req,timeout=90) as response:
        h=hashlib.sha256()
        for part in iter(lambda:response.read(1024*1024),b""): h.update(part)
        remote_sha=h.hexdigest()
    if remote_sha!=digest: raise ValueError("Remote GET SHA mismatch; no proposal emitted")
    admission["public_url"]=url; admission["glb_sha256"]=digest
    # Mirror only pre-existing referenced evidence into the proposal package, then run
    # the repository's fail-closed release guard against the exact proposed manifest.
    asset={"id":admission["asset_id"],"family":admission["family"],"form":admission["form"],"version":admission["version"],"reviewed":True,"public_url":url,"glb_sha256":digest}
    out.mkdir(parents=True,exist_ok=True)
    package=out/"docs/asset-admissions"/admission["family"]/admission["form"]
    package.mkdir(parents=True,exist_ok=True)
    for gate in GATES:
        for proof in admission["gates"][gate]["proofs"]:
            rel=proof.get("path")
            if not isinstance(rel,str) or not rel.startswith("docs/asset-admissions/") or ".." in Path(rel).parts: raise ValueError("Invalid existing gate evidence path")
            source=evidence_root/rel
            if not source.is_file() or sha(source)!=proof.get("sha256"): raise ValueError("Existing gate proof missing or hash mismatch: "+rel)
            dest=out/rel; dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists(): shutil.copyfile(source,dest)
    receipt=package/(admission["version"]+"-"+digest[:8]+".json")
    if receipt.exists(): raise ValueError("Proposal exists; immutable output path will not be overwritten")
    receipt.write_text(json.dumps(admission,indent=2)+"\n",encoding="utf8")
    asset["admission_receipt"]=str(receipt.relative_to(ROOT)); asset["admission_sha256"]=sha(receipt)
    manifest={"asset_count":1,"assets":[asset]}; mp=out/(admission["asset_id"]+"-"+digest[:8]+".manifest.json"); mp.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf8")
    host=__import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(url).hostname
    guarded=verify_cloud_manifest(mp,root=out,allowed_hosts={host})
    return {"status":"remote_verified_manifest_proposal","url":url,"key":key,"glb_sha256":digest,"remote_sha256":remote_sha,"receipt":str(receipt),"manifest_proposal":str(mp),"release_guard":guarded}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--packet",type=Path,required=True); p.add_argument("--glb",type=Path,required=True); p.add_argument("--admission",type=Path,required=True); p.add_argument("--out",type=Path,default=ROOT/"output/production/publish-proposals"); p.add_argument("--publish",action="store_true",help="perform network upload and remote GET SHA verification; default is offline dry-run")
    a=p.parse_args();
    try: print(json.dumps(publish(a.packet,a.glb,a.admission,dry_run=not a.publish,out=a.out),indent=2,sort_keys=True)); return 0
    except (ValueError,OSError,HandoffRejected,ReleaseBlocked,RuntimeError) as e: print(json.dumps({"status":"blocked","reason":str(e)}),file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
