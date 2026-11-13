"""Read-only five-stage Interior progress report.

Does NOT seed/claim/alter the legacy S2 SQLite, invoke an Agent/Blender, or
publish anything. Reads the canonical S0/S1 plan, optional local SQLite
snapshot, asset QA audit, and cloud manifest. Every count carries provenance.
"""
from __future__ import annotations
import argparse
from contextlib import closing
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
STAGES = (
    ("0", "Model catalog and parameter contract", "catalog"),
    ("1", "Gap analysis and execution list", "plan"),
    ("2", "Flexible build execution", "build"),
    ("3", "Independent QA / optimization / Ready", "review"),
    ("4", "Immutable cloud publication", "release"),
)


def read_json(path: Path):
    if not path or not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("Expected JSON object: " + str(path))
    return data


def read_queue(path: Path):
    if not path or not path.is_file():
        return {"exists": False, "counts": {}, "attempts": 0, "events": 0}
    # Strictly read-only: no WAL creation or mutation of the single-writer DB.
    uri = path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=3)) as db:
        counts = dict(db.execute("SELECT status,COUNT(*) FROM tasks GROUP BY status").fetchall())
        attempts = db.execute("SELECT COALESCE(SUM(attempts),0) FROM tasks").fetchone()[0]
        events = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    return {"exists": True, "counts": counts, "attempts": attempts,
            "events": events, "path": str(path)}


def build_report(root: Path, *, queue: Path | None = None,
                 audit: Path | None = None) -> dict:
    inventory = read_json(root / "catalog/home_inventory_open_world.v4.json") or {}
    receipt = read_json(root / "catalog/s1_acceptance_receipt.v1.json") or {}
    plan = read_json(root / "catalog/s1_priority_plan.v1.json") or {}
    first500 = read_json(root / "catalog/model_500_priority_plan.v1.json") or {}
    manifest = read_json(root / "cloud/manifest.json") or {}
    actual_queue = read_queue(queue or (root / "output/production/s2_queue.sqlite3"))
    audit_data = read_json(audit) if audit else None
    aq = (audit_data or {}).get("summary", {})
    manifest_assets = manifest.get("assets", [])
    if not isinstance(manifest_assets, list):
        raise ValueError("Invalid cloud asset manifest")
    jobs = plan.get("tasks", [])
    if not isinstance(jobs, list):
        jobs = []
    priority = Counter(t.get("priority", "unknown") for t in jobs)
    execution = actual_queue["counts"]
    audit_pass = aq.get("machine_statuses", {}).get("pass") if aq else None
    audit_fail = aq.get("machine_statuses", {}).get("failed") if aq else None
    asset_released = [a for a in manifest_assets if
                      a.get("reviewed") is True and a.get("public_url")]
    stages = [
        {
            "stage": 0, "title": STAGES[0][1],
            "input": "home parameter ontology, profiles and inventory",
            "metrics": {
                "total_universe_families": len(inventory.get("families", []))
                if isinstance(inventory.get("families"), list) else None,
                "registered_families": first500.get("S0_registered_families"),
                "registered_source_forms": receipt.get("existing_source_tasks"),
                "contract_entries": receipt.get("prioritized_items"),
                "contract_digest": receipt.get("s0_source_digest"),
            },
            "output": "version-pinned canonical catalog; valid family/form/parameter contract",
             "status": "pinned_s1_contract_snapshot_not_current_reverified" if receipt.get(
                "s0_source_digest") else "unverified",
        },
        {
            "stage": 1, "title": STAGES[1][1],
            "input": "pinned stage-0 contract + actual source registry and model QA status",
            "metrics": {
                "prioritized_tasks": len(jobs),
                "priority_counts": dict(priority),
                "existing_source_review_tasks": receipt.get("existing_source_tasks"),
                "new_form_tasks": receipt.get("new_form_tasks"),
                "first_500_plan_exists": bool(first500),
                "first_500_new_model_targets": first500.get("first500_new_model_targets"),
                "nightly_target": first500.get("models_target_per_night"),
                "planned_nights": first500.get("production_nights"),
                "old_queue_is_stale": receipt.get("S2_existing_37_item_legacy_queue_is_stale"),
            },
            "output": "stable task_id, type, priority, dependencies and pinned source contract",
            "status": "planning_only" if jobs else "no_plan",
        },
        {
            "stage": 2, "title": STAGES[2][1],
            "input": "stage-1 executable task and assigned Agent + host + Blender tool",
            "metrics": {
                "legacy_queue_tasks": sum(execution.values()),
                "legacy_queue_statuses": execution,
                "legacy_queue_claim_attempts": actual_queue["attempts"],
                "legacy_queue_events": actual_queue["events"],
                "audited_local_build_candidates": (aq.get("sources", {}).get("factory_run")
                                                   if aq else None),
                "linked_to_current_s1_task_ids": None,
            },
            "output": "attempt_id + immutable source SHA + GLB SHA + build/render/reimport logs",
            "status": "legacy_queue_not_migrated" if receipt.get(
                "S2_existing_37_item_legacy_queue_is_stale") else "unverified",
        },
        {
            "stage": 3, "title": STAGES[3][1],
            "input": "stage-2 candidate GLB and verified technical/visual/browser evidence",
            "metrics": {
                "audited_candidates": aq.get("total") if aq else None,
                "technical_pass": audit_pass,
                "technical_failed": audit_fail,
                "human_or_vision_approved": sum(
                    1 for a in (audit_data or {}).get("assets", [])
                    if a.get("review_status") in ("approved", "vision_approved", "human_approved")
                ) if audit_data else None,
                "ready_list_count": None,
                "vision_model_calls": None,
                "repair_attempts": None,
            },
            "output": "GLB Ready receipt with independent visual assessment, evidence SHA and machine checks",
            "status": "audit_only_not_visual_approval" if audit_data else "no_audit_snapshot",
        },
        {
            "stage": 4, "title": STAGES[4][1],
            "input": "stage-3 ready asset + pinned admission and remote content SHA",
            "metrics": {
                "manifest_assets": len(manifest_assets),
                "published_manifest_entries": len(asset_released),
                "live_mcp_verified": None,
                "last_deployment_sha": None,
            },
            "output": "production URL + remote SHA confirmation + Browser/MCP smoke + rollback receipt",
            "status": "manifest_only_not_live_proof",
        },
    ]
    return {
        "schema_version": "interior.five_stage.dashboard.v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "project": str(root),
            "s1_receipt": str(root / "catalog/s1_acceptance_receipt.v1.json"),
            "s1_plan": str(root / "catalog/s1_priority_plan.v1.json"),
            "legacy_queue": str(queue or root / "output/production/s2_queue.sqlite3"),
            "asset_audit": str(audit) if audit else None,
            "cloud_manifest": str(root / "cloud/manifest.json"),
        },
        "principles": {
            "cross_stage_handoff": "manual_initially",
            "intra_stage_execution": "agent_and_host_flexible",
            "model_visual_review_default": True,
            "independent_reviewer_required": True,
            "machine_pass_is_not_ready": True,
            "manifest_entry_is_not_live_proof": True,
            "unknown_metrics_are_null_not_zero": True,
        },
        "stages": stages,
    }


def render_html(data: dict) -> str:
    cards = []
    for st in data["stages"]:
        metrics = "".join(
            "<tr><th>" + escape(k.replace("_", " ")) + "</th><td>" +
            escape("not measured" if v is None else (
                json.dumps(v, ensure_ascii=False) if isinstance(v,(dict,list)) else str(v))) +
            "</td></tr>"
            for k,v in st["metrics"].items())
        cards.append(
            f'<section><div class="index">{st["stage"]}</div>'
            f'<h2>{escape(st["title"])}</h2>'
            f'<p><b>Input:</b> {escape(st["input"])}</p>'
            f'<table>{metrics}</table>'
            f'<p><b>Output:</b> {escape(st["output"])}</p>'
            f'<p><b>Status:</b> {escape(st["status"])}</p></section>')
    return (
        '<!DOCTYPE html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Interior Five Stage Pipeline</title>'
        '<style>body{font:14px/1.6 system-ui;max-width:1500px;margin:28px auto;padding:0 18px;'
        'background:#f2f4f1;color:#244035}h1{font-size:29px}main{display:grid;'
        'grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:12px}'
        'section{background:white;border:1px solid #d2ddd5;padding:16px;border-radius:12px}'
        '.index{display:inline-block;background:#2c664f;color:white;'
        'font-size:20px;border-radius:9px;padding:4px 14px;font-weight:700}'
        'h2{font-size:19px}table{width:100%;border-collapse:collapse}'
        'th,td{padding:6px 0;border-bottom:1px solid #e5ebe5;text-align:left;'
        'vertical-align:top;word-break:break-word}th{width:55%;font-weight:500;color:#526a59}'
        'p{color:#456556}small{color:#697a70}</style>'
        '<h1>Interior · Five-stage production</h1>'
        '<p>Read-only evidence. Counts represent distinct sources: planned tasks,'
        ' old queue records, build runs, QA candidates and published assets.'
        ' Unknown is not zero; no task or GLB was approved by this report.</p>'
        '<main>' + "".join(cards) + '</main>'
        f'<p><small>Generated {escape(data["generated_at"])} · '
        'AI visual review is required separately for Ready</small></p></html>')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--html", type=Path)
    args = parser.parse_args(argv)
    result = build_report(args.root.resolve(), queue=args.queue, audit=args.audit)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n",encoding="utf8")
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(render_html(result),encoding="utf8")
    print(json.dumps({"stages":[{"stage":s["stage"],"status":s["status"],
                                 "metrics":s["metrics"]} for s in result["stages"]]},
                     ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
