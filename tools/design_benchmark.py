"""Offline frozen-case spatial validation audit. No Blender; no network.

python tools/design_benchmark.py capture output/design-learning/baseline.json
python tools/design_benchmark.py compare output/design-learning/baseline.json output/design-learning/candidate.json
"""
from __future__ import annotations
import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
sys.path.insert(0, str(ROOT / "tests"))
import design_learning
import verify_scene

REQUIRED_ERRORS = {
    "collision":"ITEM_COLLISION", "door_block":"DOOR_BLOCKED",
    "floating":"NO_SUPPORT", "narrow_path":"PATH_NARROW",
    "roof":"ROOF_CLEARANCE", "unknown_reference":"UNKNOWN_ITEM",
    "unknown_wall":"UNKNOWN_WALL",
}


def capture():
    folder=ROOT/"cases"/"scenes"
    positive=sorted(folder.glob("*.json"))
    negative=sorted((folder/"invalid").glob("*.json"))
    if len(positive)!=8 or len(negative)!=7:
        raise ValueError("Benchmark requires the 8 positive and 7 negative cases")
    rows=[]
    for expected_valid, paths in ((True,positive),(False,negative)):
        for path in paths:
            measured=verify_scene.check(path)
            observed=measured.get("codes") or []
            required=None if expected_valid else REQUIRED_ERRORS[path.stem]
            rows.append({
                "case_id":("valid/" if expected_valid else "invalid/")+path.stem,
                "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                "expected_valid":expected_valid,
                "required_code":required,
                "observed_codes":sorted(set(observed)),
                "errors":len(measured.get("errors") or []),
                "warnings":len(measured.get("warnings") or []),
            })
    return {"suite":"interior-space-v1","cases":rows}


def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="mode",required=True)
    a=sub.add_parser("capture")
    a.add_argument("out",type=pathlib.Path)
    b=sub.add_parser("compare")
    b.add_argument("baseline",type=pathlib.Path)
    b.add_argument("candidate",type=pathlib.Path)
    args=p.parse_args()
    if args.mode=="capture":
        target=args.out.resolve()
        if not target.is_relative_to(ROOT/"output"):
            raise ValueError("Benchmark output must be in local output/ folder")
        data=capture()
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n",encoding="utf8")
        print(json.dumps({"cases":len(data["cases"]),"output":str(target)},ensure_ascii=False))
        return 0
    baseline=json.loads(args.baseline.read_text(encoding="utf8"))
    candidate=json.loads(args.candidate.read_text(encoding="utf8"))
    result=design_learning.evaluation_gate(baseline,candidate)
    print(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2))
    return 0 if result["eligible_for_review"] else 2


if __name__=="__main__":
    sys.exit(main())
