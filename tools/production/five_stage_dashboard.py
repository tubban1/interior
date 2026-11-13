"""Authoritative Interior 0-4 dashboard; no obsolete S1/S2 compatibility.

Stage 0 reads the 2973-name open-world Family inventory. Stage 1 reads the
500-target worklist generated from that inventory. Stage 2/3 read verified
portable handoff packets if available. Stage 4 reads current cloud manifest.
A missing execution ledger is UNKNOWN, not zero or a passed status.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path

if __package__:
    from .five_stage_packet import validate, HandoffRejected
else:
    from five_stage_packet import validate, HandoffRejected

ROOT=Path(__file__).resolve().parents[2]
STAGES=("Family universe / contract", "Execution worklist", "Flexible build",
        "Independent vision QA / Ready", "Publish / verify")


def read(path: Path):
    if not path.is_file():
        return None
    data=json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data,dict):
        raise ValueError("Expected JSON object: "+str(path))
    return data


def packet_stats(folder: Path):
    if not folder.is_dir():
        return None
    records=[]
    rejected=[]
    for path in sorted(folder.rglob("*.packet.json")):
        try:
            record=json.loads(path.read_text(encoding="utf-8-sig"))
            records.append(validate(record,path.parent))
        except (ValueError, HandoffRejected, OSError) as exc:
            rejected.append({"file":str(path),"reason":str(exc)[:200]})
    return {"count":len(records),"results":dict(Counter((r["stage"],r["result"]) for r in records)),
            "build_agents":dict(Counter(r["agent"] for r in records if r["stage"]==2)),
            "build_hosts":dict(Counter(r["host"] for r in records if r["stage"]==2)),
            "vision_review_agents":dict(Counter(r["agent"] for r in records if r["stage"]==3)),
            "rejected_count":len(rejected),"rejected":rejected}



def read_review_evidence(root: Path, ledger: Path, *, run_roots=None):
    """Count actual independent Vision review decisions only after byte checks.

    Refusing missing remote-host evidence is safer than treating report JSON
    alone as a passed production QA. A negative review is never a Ready asset.
    """
    data=read(ledger)
    if not data or data.get("schema_version")!="interior.stage3.vision-review-ledger.v1":
        raise ValueError("Unknown Stage-3 visual review ledger")
    reviews=data.get("models")
    if not isinstance(reviews,list):
        raise ValueError("Missing Stage-3 review entries")
    roots=[root/"output/component_factory/runs"]+[Path(x) for x in (run_roots or [])]
    def h(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    seen=set()
    decisions=Counter()
    for row in reviews:
        attempt=row.get("attempt_id")
        if not isinstance(attempt,str) or not attempt or "/" in attempt or "\\" in attempt or attempt in seen:
            raise ValueError("Duplicate/unsafe Stage-3 review attempt")
        seen.add(attempt)
        run=next((x/attempt for x in roots if (x/attempt/"import_check.json").is_file()),None)
        if run is None:
            raise ValueError("Source GLB/QA run missing for reviewed attempt: "+attempt)
        glbs=list((run/"items").glob("*/item.glb"))
        if len(glbs)!=1 or h(glbs[0])!=row.get("glb_sha256"):
            raise ValueError("Stage-3 review GLB hash mismatch: "+attempt)
        qa=read(run/"import_check.json")
        if qa.get("ok") is not True or qa.get("sha256")!=row["glb_sha256"]:
            raise ValueError("Stage-3 review machine QA not for exact GLB")
        raw_path=row.get("raw_review_path")
        if (not isinstance(raw_path,str) or
                raw_path.count("/")!=1 or not raw_path.startswith("raw/") or
                ".." in raw_path or "\\" in raw_path):
            raise ValueError("Invalid original model response path")
        raw_file=ledger.parent/raw_path
        if not raw_file.is_file() or h(raw_file)!=row.get("raw_review_sha256"):
            raise ValueError("Independent reviewer response changed or missing")
        raw=read(raw_file)
        for field in ("decision","confidence","scores","issues"):
            expected="needs_optimization" if field=="decision" else row[field]
            if raw.get(field)!=expected:
                raise ValueError("Review summary is inconsistent with original Codex response")
        pictures=row.get("screenshots")
        if not isinstance(pictures,list) or len(pictures)<2:
            raise ValueError("Multi-angle visual evidence missing")
        for photo in pictures:
            view=photo.get("view")
            if view not in ("cycles","closeup","material","front","side","rear"):
                raise ValueError("Unsupported evidence view")
            image=run/"qa"/("reimport_"+view+".png")
            if not image.is_file() or h(image)!=photo.get("sha256"):
                raise ValueError("Visual evidence SHA mismatch for "+attempt)
        if row.get("ready") is not False:
            raise ValueError("A negative vision review must not be marked Ready")
        decisions[row["visual_state"]]+=1
    if data.get("visual_blocked")!=len(reviews) or data.get("visual_approved")!=0:
        raise ValueError("Stage-3 review count inconsistencies")
    return {"verified_actual_vision_reviews":len(reviews),
            "rejected_for_optimization":decisions.get("needs_optimization",0),
            "repair_budget_exhausted":sum(bool(x.get("repair_budget_exhausted")) for x in reviews)}

def stage2_status(packet_evidence, technically_verified_forms):
    """Keep GLB proofs separate from Stage-2 handoff packet acknowledgments."""
    if packet_evidence and packet_evidence["results"].get((2,"completed"),0)>0:
        return "completed_handoff_packets_verified"
    if technically_verified_forms:
        return "technical_glb_candidates_verified_handoff_unrecorded"
    return "waiting_for_execution_handoffs"


def build_report(root: Path, *, packets: Path | None = None,
                 run_roots: list[Path] | None = None,
                 review_ledger: Path | None = None) -> dict:
    inventory=read(root/"catalog/home_inventory_open_world.v4.json")
    worklist=read(root/"catalog/execution_worklist.v1.json")
    manifest=read(root/"cloud/manifest.json")
    if not inventory or not worklist or not manifest:
        raise ValueError("Missing canonical Family inventory, execution worklist or cloud manifest")
    if __package__:
        from .build_execution_worklist import canonical, sha
    else:
        from build_execution_worklist import canonical, sha
    family_count=len(inventory["families"])
    if family_count != inventory["counts"]["total_named_Family"]:
        raise ValueError("Family universe count mismatch")
    if sha(inventory)!=worklist["inventory_sha256"]:
        raise ValueError("Stale execution worklist: inventory version mismatch")
    ranking=read(root/"catalog/model_500_priority_plan.v1.json")
    if not ranking or sha(ranking)!=worklist["ranking_sha256"]:
        raise ValueError("Stale execution worklist: first-500 selection version mismatch")
    tasks=worklist["tasks"]
    if len(tasks)!=worklist["target_count"] or len({x["task_id"] for x in tasks})!=len(tasks):
        raise ValueError("Invalid or duplicate task identities")
    state_counts=dict(Counter(x["state"] for x in tasks))
    if state_counts!=worklist["counts_by_state"]:
        raise ValueError("Execution worklist state counts drifted")
    assets=manifest["assets"]
    if not isinstance(assets,list) or len(assets)!=manifest["asset_count"]:
        raise ValueError("Cloud manifest count mismatch")
    published=[a for a in assets if a.get("reviewed") is True and a.get("public_url")]
    packet_dir=packets or root/"output/production/five_stage_packets"
    pk=packet_stats(packet_dir)
    counts=pk["results"] if pk else {}
    live_forms=None
    if len(tasks)==500:
        if __package__:
            from .live_worklist import build as build_form_worklist
        else:
            from live_worklist import build as build_form_worklist
        live_forms=build_form_worklist(root=root,inventory=inventory,ranking=ranking,
                                       run_roots=run_roots)
    reviewed=read_review_evidence(root,Path(review_ledger),run_roots=run_roots) if review_ledger else None
    # Stage-2 historical corpus is a byte index, never a count of Ready Forms.
    corpus_path=root/"assets/manifests/source_corpus.v1.json"
    corpus_counts=None
    if corpus_path.is_file():
        if __package__:
            from .asset_corpus import verify_corpus
        else:
            from asset_corpus import verify_corpus
        corpus_counts=verify_corpus(read(corpus_path),root=root)
    stages=[
        {"stage":0,"title":STAGES[0],
         "status":"open_world_family_catalog_versioned",
         "metrics":{"named_families":family_count,
                    "categories":len(inventory.get("categories",[])),
                    "new_family_without_form_topology":inventory["counts"].get("new_Family_without_Form_topology_list"),
                    "family_inventory_sha256":sha(inventory)},
         "input":"versioned Family inventory, parameter ontology / profiles",
         "output":"pinned source inventory and family/form contract"},
        {"stage":1,"title":STAGES[1],"status":worklist["status"],
         "metrics":{"selected_family_targets":len(tasks),
                    "state_counts":state_counts,
                    "nightly_target":worklist["target_per_night"],
                    "planned_nights":worklist["planned_nights"],
                    "dispatched_tasks":sum(1 for x in tasks if x["dispatch_started"]),
                    "form_work_items":live_forms["form_tasks"] if live_forms else None,
                    "form_sources_declared":live_forms["source_declarations"] if live_forms else None,
                    "technical_form_candidates":live_forms["technically_verified_form_tasks"] if live_forms else None},
         "input":"stage-0 current inventory + selected first-500 ranking",
         "output":"500 stable family task IDs, first-form proposals, dependencies and slots"},
        {"stage":2,"title":STAGES[2],
         "status":stage2_status(pk,live_forms["technically_verified_form_tasks"] if live_forms else 0),
         "metrics":{"technically_verified_form_targets":
                         live_forms["technically_verified_form_tasks"] if live_forms else None,
                    "verified_build_attempts":counts.get((2,"completed"),0) if pk else None,
                    "failed_build_attempts":counts.get((2,"failed"),0) if pk else None,
                     "execution_by_agent":pk["build_agents"] if pk else None,
                    "execution_by_host":pk["build_hosts"] if pk else None,
                    "rejected_handoff_packets":pk["rejected_count"] if pk else None,
                    "historical_glb_sha_versions":corpus_counts["unique_glb_sha256"] if corpus_counts else None,
                    "historical_file_copies":corpus_counts["file_copies"] if corpus_counts else None,
                    "historical_mac_only_versions":corpus_counts["mac_only_unique"] if corpus_counts else None,
                    "historical_versions_are_not_Ready":True},
         "input":"stage-1 task and authorized Agent/host (Mac or Windows)",
         "output":"pinned candidate GLB and actual Blender/re-import artifacts"},
        {"stage":3,"title":STAGES[3],
         "status":"vision_reviewed_not_ready" if reviewed and reviewed["rejected_for_optimization"] else
                  ("packet_verified" if pk else "waiting_for_real_vision_reviews"),
         "metrics":{"ai_or_human_ready_receipts":counts.get((3,"ready"),0) if pk else None,
                    "needs_optimization_receipts":counts.get((3,"needs_optimization"),0) if pk else None,
                    "blocked_vision_qa_receipts":counts.get((3,"blocked"),0) if pk else None,
                    "review_executors_from_packets":pk["vision_review_agents"] if pk else None,
                    "independent_vision_calls":
                        reviewed["verified_actual_vision_reviews"] if reviewed else None,
                    "verified_actual_vision_reviews":reviewed["verified_actual_vision_reviews"] if reviewed else None,
                    "vision_needs_optimization":reviewed["rejected_for_optimization"] if reviewed else None,
                    "repair_budget_exhausted":reviewed["repair_budget_exhausted"] if reviewed else None},
         "input":"stage-2 immutable candidate + technical QA + real screenshots",
         "output":"independent vision scores, optimization issues or Ready receipt"},
        {"stage":4,"title":STAGES[4],"status":"manifest_only_not_live_proof",
         "metrics":{"manifest_asset_records":len(assets),
                    "published_manifest_entries":len(published),
                    "publication_receipts_verified":counts.get((4,"published"),0) if pk else None,
                    "live_http_mcp_verified":None},
         "input":"ready asset with admission and remote SHA proof",
         "output":"immutable production GLB, live Viewer and MCP verification"},
    ]
    return {
        "schema_version":"interior.five_stage.dashboard.v2",
        "generated_at":datetime.now(timezone.utc).isoformat(),
        "source":{
            "inventory":str(root/"catalog/home_inventory_open_world.v4.json"),
            "worklist":str(root/"catalog/execution_worklist.v1.json"),
            "stage_packets":str(packet_dir),
            "actual_review_ledger":str(review_ledger) if review_ledger else None,
            "cloud_manifest":str(root/"cloud/manifest.json"),
            "source_glb_corpus":str(corpus_path) if corpus_counts else None,
        },
        "source_semantics":{"source_of_truth":"open_world_family_inventory",
                            "first500_is_a_target_not_a_finished_model_count":True,
                            "no_1208_form_planner_or_37_task_queue":True,
                            "unknown_metrics_are_null_not_zero":True},
        "stages":stages,
    }


def render_html(data: dict):
    cards=[]
    for st in data["stages"]:
        metrics="".join(
            "<tr><th>"+escape(k.replace("_"," "))+"</th><td>"+
            escape("not measured" if v is None else json.dumps(v,ensure_ascii=False)
                   if isinstance(v,(dict,list)) else str(v))+"</td></tr>"
            for k,v in st["metrics"].items())
        cards.append(
            '<section><span class="num">'+str(st["stage"])+"</span>"+
            "<h2>"+escape(st["title"])+"</h2>"+
            "<p><b>Input:</b> "+escape(st["input"])+"</p><table>"+metrics+"</table>"+
            "<p><b>Output:</b> "+escape(st["output"])+"</p>"+
            "<p><b>Status:</b> "+escape(st["status"])+"</p></section>")
    return ('<!DOCTYPE html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Interior five-stage production</title>'
            '<style>body{font:14px/1.55 system-ui;max-width:1500px;margin:28px auto;padding:0 18px;background:#f2f4f1;color:#244035}'
            'main{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:12px}'
            'section{background:white;border:1px solid #d2ddd5;padding:16px;border-radius:12px}'
            '.num{display:inline-block;background:#2c664f;color:white;border-radius:9px;padding:4px 13px;font-weight:700}'
            'h2{font-size:19px}table{width:100%;border-collapse:collapse}th,td{padding:6px 0;border-bottom:1px solid #e5ebe5;text-align:left;vertical-align:top;overflow-wrap:anywhere}'
            'th{width:56%;color:#526a59;font-weight:500}p{color:#456556}</style>'
            '<h1>Interior | Five-stage production</h1>'
            '<p>Authoritative 2973-Family source and selected first-500 worklist. '
            'Missing execution evidence is not reported as success.</p>'
            '<main>'+"".join(cards)+"</main>"+
            '<p>Generated '+escape(data["generated_at"])+'</p></html>')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--packets",type=Path)
    p.add_argument("--review-ledger",type=Path,
                   help="Actual independent AI review ledger with verifiable GLB and screenshot evidence")
    p.add_argument("--runs",action="append",type=Path,default=[],
                   help="Additional actual Blender candidate runs from authorized mounted hosts")
    p.add_argument("--out",type=Path)
    p.add_argument("--html",type=Path)
    args=p.parse_args()
    report=build_report(args.root.resolve(),packets=args.packets,run_roots=args.runs,
                        review_ledger=args.review_ledger)
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if args.html:
        args.html.parent.mkdir(parents=True,exist_ok=True)
        args.html.write_text(render_html(report),encoding="utf8")
    print(json.dumps({"stages":[{"stage":s["stage"],"status":s["status"],
                                 "metrics":s["metrics"]} for s in report["stages"]]},
                     ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
