"""Review actual GLB reimport screenshots using independent Codex CLI.

One visual pass per immutable GLB SHA. A failed review returns a structured
optimizer handoff; rerendering unchanged bytes is NOT a repair attempt.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools/component_factory"))
from visual_review_contract import validate_review, VisualReviewError
SCORES=("proportions","material_fidelity","style_fit","visible_geometry")
SCHEMA={"type":"object","additionalProperties":False,
        "required":["decision","confidence","scores","issues"],"properties":{
        "decision":{"type":"string","enum":["approve","needs_optimization"]},
        "confidence":{"type":"number"},
        "scores":{"type":"object","additionalProperties":False,
                  "required":list(SCORES),
                  "properties":{key:{"type":"number"} for key in SCORES}},
        "issues":{"type":"array","items":{"type":"string"}}}}

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda:f.read(1048576),b""):h.update(part)
    return h.hexdigest()

def image_sha(path):
    if not path.is_file():
        raise ValueError("Missing actual visual evidence image")
    with path.open("rb") as f: magic=f.read(12)
    if not (magic.startswith(bytes.fromhex("89504e470d0a1a0a")) or
            magic.startswith(bytes.fromhex("ffd8ff")) or
            (magic[:4]==b"RIFF" and magic[8:12]==b"WEBP")):
        raise ValueError("Invalid image signature")
    return sha(path)

def review_images(images,glb_sha,producer_agent,*,out,codex="codex",attempt_id=None,previous_repairs=0,runner=None):
    if not isinstance(glb_sha,str) or len(glb_sha)!=64 or any(c not in "0123456789abcdef" for c in glb_sha):
        raise ValueError("Exact lowercase GLB SHA256 required")
    if not producer_agent or len(producer_agent)<4:
        raise ValueError("Named producer required")
    if not isinstance(previous_repairs,int) or not 0<=previous_repairs<=2:
        raise ValueError("Only two optimization attempts after first candidate")
    if not isinstance(images,list) or not 2<=len(images)<=8:
        raise ValueError("At least two actual multi-angle images required")
    images=[Path(p).resolve() for p in images]
    hashes=[image_sha(p) for p in images]
    reviewer="vision:openai/codex-cli"
    if producer_agent==reviewer or producer_agent.startswith("vision:openai/codex"):
        raise ValueError("Producer cannot review the same candidate")
    exe=shutil.which(codex) if runner is None else codex
    if not exe:
        return {"status":"blocked","reason":"Codex CLI visual reviewer unavailable"}
    out=Path(out).resolve()
    if out.exists():
        raise ValueError("Immutable review output already exists")
    out.mkdir(parents=True,exist_ok=False)
    schema=out/"scores.schema.json"
    schema.write_text(json.dumps(SCHEMA,sort_keys=True),encoding="utf8")
    last=out/"model_response.json"
    prompt=("Independently inspect every attached GLB-reimport image by a DIFFERENT producer. "
            "Check table/chair geometry, material realism, repetitive stripes, joins, supports, foot contact and visual style. "
            "Return only four numeric scores 1..5, confidence 0..1 and actionable issues. "
            "Approve only when all four scores >=4, confidence >=0.85 and issues empty; else needs_optimization. "
            "Visual only: you cannot attest rights, hash, hidden mesh geometry, remote availability or rollback. "
            "Candidate GLB SHA "+glb_sha+"; actual input image hashes "+",".join(hashes)+".")
    args=[exe,"exec","--skip-git-repo-check","--ephemeral","-s","read-only"]
    for img in images:args.extend(["--image",str(img)])
    args.extend(["--output-schema",str(schema),"--output-last-message",str(last),prompt])
    if runner is None:
        proc=subprocess.run(args,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=600)
        ok=proc.returncode==0
    else:
        ok=bool(runner(args,last))
    if not ok or not last.is_file():
        return {"status":"blocked","reason":"Independent vision model call failed"}
    result=json.loads(last.read_text(encoding="utf-8-sig"))
    if not isinstance(result,dict) or set(result)!=set(SCHEMA["required"]):
        raise ValueError("Review response schema mismatch")
    if not isinstance(result.get("scores"),dict) or set(result["scores"])!=set(SCORES):
        raise ValueError("Missing score dimension")
    if not isinstance(result.get("issues"),list) or not all(isinstance(i,str) and i.strip() for i in result["issues"]):
        raise ValueError("Invalid visual issue list")
    review={"reviewer":reviewer,"producer_agent":producer_agent,"source_glb_sha256":glb_sha,
            "vision_assessment":{
              "model_id":reviewer,"glb_sha256":glb_sha,
              "visual_evidence_sha256":hashes[0],"all_visual_evidence_sha256":hashes,
              "confidence":result["confidence"],"scores":result["scores"],
              "issues":result["issues"],"decision":result["decision"]},
            "actual_invocation":{"runner":"Codex CLI","attempt_id":attempt_id,
              "reviewed_at":datetime.now(timezone.utc).isoformat(),
              "underlying_model_version":"not_exposed_by_cli",
              "images":[{"name":p.name,"sha256":h} for p,h in zip(images,hashes)]}}
    approved=False
    if result["decision"]=="approve":
        try:
            validate_review(review,glb_sha,hashes)
            approved=True
        except VisualReviewError as exc:
            review["validation_failure"]=str(exc)
    rp=out/"visual_review.json"
    rp.write_text(json.dumps(review,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    if approved:
        return {"status":"visual_approved_pending_other_gates","review":str(rp),
                "glb_sha256":glb_sha,"image_sha256":hashes[0]}
    details={"status":"needs_optimization" if previous_repairs<2 else "blocked_after_two_repairs",
             "previous_repairs":previous_repairs,
             "next_attempt_required":previous_repairs<2,
             "must_produce_new_glb_sha":True,
             "candidate_glb_sha256":glb_sha,"producer_agent":producer_agent,
             "reviewer":reviewer,"issues":result["issues"],
             "scores":result["scores"],"confidence":result["confidence"],
             "images_sha256":hashes}
    hp=out/"optimizer_handoff.json"
    hp.write_text(json.dumps(details,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    return {**details,"review":str(rp),"optimizer_handoff":str(hp)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--image",action="append",type=Path,required=True)
    p.add_argument("--glb-sha",required=True)
    p.add_argument("--producer",required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--attempt-id",required=True)
    p.add_argument("--previous-repairs",type=int,default=0)
    p.add_argument("--codex",default="codex")
    a=p.parse_args()
    try:
        result=review_images(a.image,a.glb_sha,a.producer,out=a.out,
                             attempt_id=a.attempt_id,previous_repairs=a.previous_repairs,codex=a.codex)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0 if result["status"]=="visual_approved_pending_other_gates" else 3
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"blocked","reason":str(e)},ensure_ascii=False),file=sys.stderr)
        return 2
if __name__=="__main__":
    raise SystemExit(main())
