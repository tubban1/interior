"""Two-phase Stage-4 immutable Vercel Blob staging for a verified Stage-3 GLB.

This makes GLB publicly retrievable by a content-addressed URL but DOES NOT
mark it in Interior's published catalog. Only after remote Studio/device
validation and complete seven-gate release receipts may publish_ready finalize.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"tools/production"),str(ROOT/"tools/component_factory")]
from five_stage_packet import validate
from production_release_guard import read_json

SAFE=re.compile(r"^[A-Za-z][A-Za-z0-9_]{1,80}$")
VER=re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()

def check_ready(packet_path,glb_path):
    packet_path=Path(packet_path).resolve()
    packet=json.loads(packet_path.read_text(encoding="utf-8-sig"))
    status=validate(packet,packet_path.parent)
    if status["stage"]!=3 or status["result"]!="ready":
        raise ValueError("Stage-3 Ready receipt required before staging")
    glb_path=Path(glb_path).resolve()
    digest=sha(glb_path)
    record=next((e for e in packet["evidence"] if e.get("role")=="candidate_glb"),None)
    if not record or record["sha256"]!=digest or (packet_path.parent/record["path"]).resolve()!=glb_path:
        raise ValueError("GLB bytes do not equal the exact approved Ready packet artifact")
    return packet,digest

def stage(packet_path,glb_path,*,family,form,version,rights_path,out,
          dry_run=True,upload=None,download=None):
    packet,digest=check_ready(packet_path,glb_path)
    if not (SAFE.fullmatch(family or "") and SAFE.fullmatch(form or "") and VER.fullmatch(version or "")):
        raise ValueError("Family, Form and semantic release version required")
    if packet["task_id"]!="family:%s/form:%s"%(family,form):
        raise ValueError("Publication Family/Form must match authorized task ID")
    rights=read_json(Path(rights_path))
    if rights.get("asset_glb_sha256")!=digest or rights.get("license_verified") is not True:
        raise ValueError("Actual source and rights proof must bind this GLB and grant publication")
    source=rights.get("source")
    if source not in ("self_generated","licensed_explicitly"):
        raise ValueError("Rights provenance is missing or uncertain")
    if rights.get("source_commit")!=packet.get("source_commit"):
        raise ValueError("Rights provenance must bind the same reviewed source commit")
    policy=read_json(ROOT/"catalog/release_storage_policy.v1.json")
    host=policy["connected_blob_public_host"]
    if host not in policy["allowed_hosts"] or not host.endswith(".public.blob.vercel-storage.com"):
        raise ValueError("Blob public host not pinned to Interior project")
    key=policy["immutable_path_template"].format(family=family,form=form,version=version,sha256=digest)
    details={"schema_version":"interior.staged_blob.v1","state":"staging_only_not_published",
             "task_id":packet["task_id"],"attempt_id":packet["attempt_id"],
             "family":family,"form":form,"version":version,"key":key,"glb_sha256":digest,
             "rights_sha256":sha(rights_path),"ready_packet_sha256":sha(packet_path),
             "source_commit":packet.get("source_commit"),
             "public_host_pin":host,"network_called":False}
    if dry_run:return details
    if not os.getenv("BLOB_READ_WRITE_TOKEN") and upload is None:
        raise ValueError("Missing secure BLOB_READ_WRITE_TOKEN from Vercel project environment")
    if upload is None:
        uploader=ROOT/"tools/production/blob-upload/upload.mjs"
        deps=uploader.parent/"node_modules/@vercel/blob/package.json"
        if not (uploader.is_file() and deps.is_file()):
            raise RuntimeError("Pinned official Blob SDK missing; run npm ci in tools/production/blob-upload")
        # Minimal child environment: only the Blob token and PATH reach Node.
        child_env={"BLOB_READ_WRITE_TOKEN":os.environ["BLOB_READ_WRITE_TOKEN"],"PATH":os.environ.get("PATH","")}
        if os.name=="nt":child_env["SYSTEMROOT"]=os.environ.get("SYSTEMROOT","")
        proc=subprocess.run(["node",str(uploader),str(Path(glb_path).resolve()),key],
                            cwd=uploader.parent,capture_output=True,text=True,timeout=180,env=child_env)
        if proc.returncode!=0:
            raise RuntimeError("Vercel Blob stage failed (SDK or connection unavailable); no release")
        url=json.loads(proc.stdout)["url"]
    else:
        url=upload(Path(glb_path),key)
    parts=urlsplit(url)
    if (parts.scheme!="https" or parts.hostname!=host or
       parts.username is not None or parts.password is not None or
       not parts.path.endswith("/"+digest+".glb") or parts.query or parts.fragment):
        raise ValueError("Staged Blob URL does not match pinned exact store and immutable SHA")
    if download is None:
        with urlopen(Request(url,method="GET"),timeout=70) as response:
            h=hashlib.sha256()
            for chunk in iter(lambda:response.read(1048576),b""):h.update(chunk)
            remote=h.hexdigest()
    else:
        remote=download(url)
    if remote!=digest:
        raise ValueError("Remote GLB bytes differ from approved Stage-3 candidate; release blocked")
    details.update({"network_called":True,"staged_url":url,"remote_sha256":remote,
                    "staged_at":datetime.now(timezone.utc).isoformat()})
    out=Path(out).resolve()
    if out.exists():raise ValueError("Immutable staging receipt already exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(details,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return {**details,"staging_receipt_path":str(out)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("packet","glb","rights","out"):
        p.add_argument("--"+flag,type=Path,required=True)
    for flag in ("family","form","version"):
        p.add_argument("--"+flag,required=True)
    p.add_argument("--upload",action="store_true",help="Use Vercel Blob and verify remote GET; default no network")
    a=p.parse_args()
    try:
        print(json.dumps(stage(a.packet,a.glb,family=a.family,form=a.form,version=a.version,
            rights_path=a.rights,out=a.out,dry_run=not a.upload),ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError,RuntimeError,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"blocked","reason":str(e)},ensure_ascii=False),file=sys.stderr)
        return 2

if __name__=="__main__":raise SystemExit(main())
