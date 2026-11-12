#!/usr/bin/env python3
"""Import local browser QA reports into one S6 batch without granting approval.

Read exact run_id+SHA from 04_visual_browser_queue.json and independent Chrome
browser.v1.json. Validate three screenshot hashes after safe local transfer.
Files are submitted to a separate batch evidence directory. This is an
offline signed-by-hash exchange, not a transport or authorization mechanism.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

VALID_IMAGES = ("front", "side", "top")


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def attach(queue_file, reports_dir, out_dir):
    queue = read(queue_file)
    if not isinstance(queue.get("tasks"), list) or queue.get("status") != "pending_not_dispatched":
        raise ValueError("S6 queue contract required")
    if not queue.get("batch_id"):
        raise ValueError("missing batch_id")
    reports_dir = reports_dir.resolve()
    out_dir.mkdir(parents=True,exist_ok=True)
    rows=[]
    seen=set()
    for task in queue["tasks"]:
        run=task["run_id"]
        expected=task["glb_sha256"]
        if not run or "/" in run or "\\" in run or run in seen:
            raise ValueError("Unsafe or duplicate run ID")
        seen.add(run)
        report_file=reports_dir/(run+"-browser.v1.json")
        reasons=[]
        report=None
        if report_file.is_file():
            try:
                report=read(report_file)
            except (OSError,ValueError):
                reasons.append("corrupt_browser_report")
        else:
            reasons.append("browser_report_missing")
        if report is not None:
            if (report.get("run_id")!=run or report.get("glb_sha256")!=expected):
                reasons.append("source_run_or_GLBSHA_mismatch")
            if report.get("stage")!="S6_browser" or report.get("schema_version")!=1:
                reasons.append("browser_report_schema_incorrect")
            if report.get("browser_pass") is not True:
                reasons.append("browser_report_not_passed")
            shots=report.get("screenshots") or []
            got={x.get("view") for x in shots if isinstance(x,dict)}
            if got!=set(VALID_IMAGES) or len(shots)!=3:
                reasons.append("required_3_views_missing")
            for shot in shots:
                if not isinstance(shot,dict) or not shot.get("view") in VALID_IMAGES:
                    continue
                # Imported evidence may retain a foreign absolute Mac path.
                # Only the basename in the explicitly selected evidence folder
                # is accepted; never follow foreign/traversal paths.
                basename=Path(shot.get("path","").replace("\\","/")).name
                if basename != run+"-"+shot["view"]+".png":
                    reasons.append("unexpected_screenshot_filename_"+shot["view"])
                    continue
                file=reports_dir/basename
                if not file.is_file() or file.stat().st_size<1000:
                    reasons.append("screenshot_missing_"+shot["view"])
                elif digest(file)!=shot.get("sha256"):
                    reasons.append("screenshot_sha_mismatch_"+shot["view"])
            if report.get("visual_approved") is True or report.get("human_approved") is True or report.get("published") is True:
                reasons.append("unsafe_browser_report_claims_approval")
        rows.append({"task_id":task["task_id"],"run_id":run,"glb_sha256":expected,
                     "S6_browser_status":"browser_technical_pass" if not reasons else "browser_blocked",
                     "blockers":sorted(set(reasons)),
                     "source_report":str(report_file) if report_file.is_file() else None,
                     "source_report_sha256":digest(report_file) if report_file.is_file() else None,
                     "S6_visual_status":"awaiting_independent_visual_reviewer",
                     "S8_approved":False,"published":False})
    result={"schema_version":1,"batch_id":queue["batch_id"],
        "generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_queue":str(queue_file),"evidence_dir":str(reports_dir),
        "counts":dict(Counter(x["S6_browser_status"] for x in rows)),
        "total":len(rows),"items":rows,
        "human_visual_approvals":0,
        "next":"independent_visual_reviewer_issues_or_S8_human_approval"}
    dest=out_dir/"07_browser_technical.json"
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--queue",required=True,type=Path)
    p.add_argument("--reports-dir",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    try:
        result=attach(a.queue,a.reports_dir,a.out)
        print(json.dumps({"batch_id":result["batch_id"],"total":result["total"],
             "counts":result["counts"],"status":"no_human_approval_ever_inferred"}))
    except (OSError,ValueError,KeyError) as e:
        print(str(e),file=sys.stderr);return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
