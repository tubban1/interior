"""Run independent Codex CLI image review over exact qa-render output; fail closed."""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools/component_factory"))
from visual_review_contract import validate_review, VisualReviewError

SCHEMA={"type":"object","required":["decision","confidence","scores","issues"],"additionalProperties":False,"properties":{"decision":{"enum":["approve","repair"]},"confidence":{"type":"number"},"scores":{"type":"object","required":["proportions","material_fidelity","style_fit","visible_geometry"],"additionalProperties":False,"properties":{k:{"type":"number"} for k in ("proportions","material_fidelity","style_fit","visible_geometry")}},"issues":{"type":"array","items":{"type":"string"}}}}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def review(run,producer,attempts=2,codex="codex",workflow=ROOT/"tools/component_factory/workflow.py"):
    if attempts!=2: raise ValueError("Exactly two repair attempts are permitted")
    cli=shutil.which(codex)
    if not cli: return {"status":"blocked","reason":"Codex CLI reviewer unavailable"}
    folder=ROOT/"output/component_factory/runs"/run
    glbs=list((folder/"items").glob("*/item.glb"))
    if len(glbs)!=1: raise ValueError("Expected exactly one candidate GLB")
    glb=glbs[0]; gsha=sha(glb); rounds=[]
    for n in range(3):
        out_name="qa" if n==0 else f"qa_repair{n}"
        cmd=[sys.executable,str(workflow),"qa-render","--run",run,"--out-name",out_name]
        proc=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        if proc.returncode: raise RuntimeError("workflow qa-render failed: "+proc.stderr[-1200:])
        report=json.loads(proc.stdout); rp=Path(report["report"]); data=json.loads(rp.read_text())
        if report["sha256"]!=gsha or data.get("sha256")!=gsha: raise ValueError("QA render GLB SHA mismatch")
        image=(rp.parent/data["renders"]["overview"]).resolve(); image_hash=sha(image)
        schema=folder/"vision_output.schema.json"; schema.write_text(json.dumps(SCHEMA),encoding="utf8")
        prompt=("Review the attached actual render for furniture proportions, material fidelity, style fit, and visible geometry. Return only schema JSON. Approve only if every score >=4, confidence >=0.85, and no issues. Candidate GLB SHA256: "+gsha+". Review image SHA256: "+image_hash)
        call=subprocess.run([cli,"exec","--image",str(image),"--output-schema",str(schema),prompt],cwd=ROOT,capture_output=True,text=True)
        try:
            parsed=json.loads(call.stdout[call.stdout.find("{"):call.stdout.rfind("}")+1]) if call.returncode==0 else {}
        except ValueError: parsed={}
        rounds.append({"attempt":n,"image_sha256":image_hash,"decision":parsed.get("decision","unavailable")})
        if parsed.get("decision")=="approve":
            candidate={"reviewer":"vision:openai/codex-cli","producer_agent":producer,"source_glb_sha256":gsha,"vision_assessment":{"model_id":"vision:openai/codex-cli","glb_sha256":gsha,"decision":"approve","confidence":parsed.get("confidence"),"scores":parsed.get("scores"),"issues":parsed.get("issues"),"visual_evidence_sha256":image_hash}}
            try: validate_review(candidate,gsha,[image_hash])
            except VisualReviewError as exc: rounds[-1]["decision"]="repair"; rounds[-1]["reason"]=str(exc); continue
            review_path=folder/"vision_review.json"
            if review_path.exists(): raise ValueError("Refusing to overwrite prior vision evidence")
            review_path.write_text(json.dumps(candidate,indent=2)+"\n",encoding="utf8")
            return {"status":"ready_candidate","glb_sha256":gsha,"image":str(image),"image_sha256":image_hash,"review":str(review_path),"rounds":rounds}
    return {"status":"blocked","reason":"Reviewer unavailable or two repair attempts did not meet admission contract","glb_sha256":gsha,"rounds":rounds}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--run",required=True); p.add_argument("--producer",required=True); p.add_argument("--codex",default="codex"); a=p.parse_args(); print(json.dumps(review(a.run,a.producer,codex=a.codex),indent=2));
if __name__=="__main__": main()
