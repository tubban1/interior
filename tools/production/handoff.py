#!/usr/bin/env python3
"""Interior production handoff adapter v1 (read-only inputs; writes isolated output snapshots).

S0-S2: plan; S4-S7 and S8/S9 readiness: ingest. Does not call Blender,
invoke an AI provider, stage assets, publish, modify active workers, or approve reviews.
One invocation is an immutable *observation*, not a real-time distributed queue.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
MATERIAL = "reference/benchmark/visual_standard.md"
ROADMAP = "catalog/model_roadmap.v1.json"
REQUIRED_SOURCES = [
    "catalog/home_object_inventory.v1.json",
    "catalog/home_categories.v1.json",
    "catalog/home_parameter_profiles.v1.json",
    "catalog/home_parameter_ontology.v1.json",
    "catalog/parametric_extensions.v1.json",
    ROADMAP,
    "docs/WHOLE_HOME_PARAMETER_CONTRACT_V1.md",
    "schema/parametric_template.v1.json",
    MATERIAL,
]
VALID_BATCH = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{2,80}$")
VALID_SHA = re.compile(r"^[0-9a-f]{64}$")


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path: Path):
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def save(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    tmp.replace(path)


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def git_sha(root: Path):
    proc = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                          capture_output=True, text=True, timeout=8)
    return proc.stdout.strip() if proc.returncode == 0 else None


def batch_path(batch, override=None):
    if not VALID_BATCH.fullmatch(batch):
        raise ValueError("batch id must be safe ASCII")
    dest = Path(override).resolve() if override else ROOT / "output" / "production" / batch
    if ROOT not in dest.parents or (ROOT / "output") not in dest.parents:
        raise ValueError("destination must be under this worktree's output/")
    return dest


def source_snapshot():
    src = {}
    for name in REQUIRED_SOURCES:
        p = ROOT / name
        src[name] = {"exists": p.is_file(), "sha256": digest(p) if p.is_file() else None}
    return {"stage": "S0", "generated_at": stamp(), "source_commit": git_sha(ROOT),
            "files": src,
            "valid": all(v["exists"] for v in src.values()),
            "owner": "ChatGPT/planner", "next": "S1_gap_analysis"}


def declared_register_calls():
    """Static source declarations, NOT proof of runtime registration or Blender pass."""
    found = {}
    path = ROOT / "interior_engine" / "catalog" / "items"
    for file in sorted(path.glob("*.py")):
        try:
            code = ast.parse(file.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeError):
            continue
        for node in ast.walk(code):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            if not (isinstance(fn, ast.Name) and fn.id == "register"):
                continue
            if len(node.args) < 2:
                continue
            a, b = node.args[:2]
            if isinstance(a, ast.Constant) and isinstance(a.value, str) and isinstance(b, ast.Constant) and isinstance(b.value, str):
                found[(a.value, b.value)] = str(file.relative_to(ROOT)).replace("\\", "/")
    return found


def plan(batch, output=None):
    dest = batch_path(batch, output)
    snapshot = source_snapshot()
    save(dest / "00_source_snapshot.json", snapshot)
    if not snapshot["valid"]:
        raise ValueError("source check failed; see 00_source_snapshot.json")
    roadmap = read(ROOT / ROADMAP)
    if roadmap.get("schema_version") != 1 or not isinstance(roadmap.get("jobs"), list):
        raise ValueError("Unsupported roadmap")
    registered = declared_register_calls()
    rows = []
    seen = set()
    for job in roadmap["jobs"]:
        key = (job["family"], job["form"])
        if job["id"] in seen:
            raise ValueError(f"Duplicate roadmap ID {job['id']}")
        seen.add(job["id"])
        present = key in registered
        status = "declared_in_source_needs_runtime_verification" if present else (
                 "blocked_on_dependency" if job["status"] != "ready_for_agent_authoring"
                 else "needs_new_form_authoring")
        rows.append({
            "task_id": job["id"], "kind": job["job_type"], "family": key[0],
            "form": key[1], "priority": job["priority"], "original_status": job["status"],
            "status": status, "registered_source_hint": registered.get(key),
            "source_plan": ROADMAP, "source_commit": snapshot["source_commit"],
            "params": job.get("params"), "host": job.get("host"),
            "required_qa": job.get("qa_required", []),
            "owner": "ChatGPT/code_author" if status == "needs_new_form_authoring" else "planner_or_reviewer",
            "next": "S3_authoring" if status == "needs_new_form_authoring" else "S2_dependency_or_runtime_check",
        })
    summary = dict(Counter(r["status"] for r in rows))
    save(dest / "01_gap_report.json", {"schema_version": 1, "batch_id": batch,
                                      "generated_at": stamp(),
                                      "method": "AST_static_register_calls_not_runtime_proof",
                                      "counts": summary, "items": rows})
    save(dest / "02_dispatch_snapshot.json", {"schema_version": 1, "batch_id": batch,
        "generated_at": stamp(), "type": "read_only_unclaimed_task_draft",
        "instructions": "Do not start Blender or claim an Agent from this snapshot.",
        "source_commit": snapshot["source_commit"], "tasks": rows})
    save(dest / "batch_status.json", {"batch_id": batch, "stage": "S0-S2",
        "status": "draft_requires_assignment", "count": len(rows), "summary": summary,
        "downstream": "S3 authoring; only after source/registry/dedup checks"})
    return {"batch_id": batch, "job_count": len(rows), "counts": summary, "dir": str(dest)}


def safe_run_path(runs_dir, run_id):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,100}", run_id):
        raise ValueError("Unsafe run_id")
    return Path(runs_dir) / run_id


def _load(path):
    if not path.is_file():
        return None
    try:
        return read(path)
    except (ValueError, OSError):
        return None


def inspect(run_id, runs_dir, host):
    directory = safe_run_path(runs_dir, run_id)
    build = _load(directory / "build.json") or {}
    imp = _load(directory / "import_check.json") or {}
    ins = _load(directory / "inspection.json") or {}
    qa = _load(directory / "qa" / "reimport_report.json") or {}
    files = list((directory / "items").glob("*/item.glb")) if (directory / "items").is_dir() else []
    checks = {"build_completed": build.get("status") == "built",
              "blender_reimport": imp.get("ok") is True,
              "inspection": ins.get("ok") is True,
              "exactly_one_glb": len(files) == 1}
    actual_sha = digest(files[0]) if len(files) == 1 else None
    checks["glb_sha_matches_inspection"] = bool(actual_sha and VALID_SHA.fullmatch(actual_sha)
                         and ins.get("file_sha256") == actual_sha)
    checks["glb_sha_matches_reimport"] = bool(actual_sha and imp.get("sha256") == actual_sha)
    report_path = directory / "qa" / "reimport_report.json"
    overview = directory / "qa" / "reimport_cycles.png"
    checks["qa_report_and_render"] = report_path.is_file() and overview.is_file()
    checks["qa_sha_matches_glb"] = bool(qa.get("sha256") == actual_sha and actual_sha)
    checks["qa_bbox_matches"] = qa.get("max_bbox_error_cm") == 0
    checks["qa_uv_and_material"] = (qa.get("all_meshes_have_uv") is True
                                 and qa.get("white_untextured_materials") == [])
    totals = qa.get("totals") or {}
    checks["qa_no_severe_mesh_errors"] = all(totals.get(k, 0) == 0 for k in
            ("degenerate_triangles", "duplicate_triangles", "welded_nonmanifold_edges"))
    technical = all(checks.values())
    status = ("technical_machine_pass" if technical else
              "build_failed" if build.get("status") == "failed" else
              "technical_incomplete_or_failed")
    evidence = {
        "host": host, "run_dir": str(directory), "build_json": str(directory / "build.json"),
        "build_log": str(directory / "build.log"),
        "import_check": str(directory / "import_check.json"),
        "inspection": str(directory / "inspection.json"),
        "qa_report": str(report_path), "qa_render": str(overview),
        "glb": str(files[0]) if len(files) == 1 else None,
        "preview": str(next((directory / "items").glob("*/preview.png"), "")) if (directory / "items").is_dir() else None,
    }
    return {"run_id": run_id, "source_commit": build.get("source_commit"),
            "family": (build.get("request") or {}).get("family"),
            "form": (build.get("request") or {}).get("form"),
            "params": (build.get("request") or {}).get("params"),
            "build_status": build.get("status"),
            "error": build.get("error"),
            "glb_sha256": actual_sha, "technical_gate": status,
            "checks": checks, "evidence": evidence,
            "advisories": {"opposed_corner_normals": totals.get("opposed_corner_normals", 0),
                           "white_untextured_materials": qa.get("white_untextured_materials"),
                           "mesh_totals": totals},
            "requires_visual_review": True, "requires_browser_review": True,
            "human_approved": False, "cloud_published": False}


def run_name(prefix, i, row):
    return (f"{prefix}-{i:02d}-{row['family']}-{row['form']}"
            .replace("_", "-").lower())


def ingest(batch, runs_dir, host, jobs_file=None, prefix=None, repair_prefix=None,
           single_run=None, task_id=None, output=None):
    dest = batch_path(batch, output)
    snapshot = source_snapshot()
    save(dest / "00_source_snapshot.json", snapshot)
    if bool(jobs_file) == bool(single_run):
        raise ValueError("Exactly one of --jobs or --run is required")
    if jobs_file:
        if not prefix:
            raise ValueError("--prefix is required for jobs ingest")
        jobs = read(Path(jobs_file))
        if not isinstance(jobs, list):
            raise ValueError("--jobs must contain a JSON list")
        inputs = [(f"{i:02d}", row, run_name(prefix, i, row),
                   run_name(repair_prefix, i, row) if repair_prefix else None)
                  for i, row in enumerate(jobs, 1)]
    else:
        # Family and form are read from the actual Blender request.json.
        request = _load(safe_run_path(runs_dir, single_run) / "request.json") or {}
        if "family" not in request or "form" not in request:
            raise ValueError("Single run needs request.json with family/form")
        inputs = [(task_id or single_run, request, single_run, None)]
    outputs, issues, visual, release = [], [], [], []
    for local_id, row, a_run, b_run in inputs:
        original = inspect(a_run, runs_dir, host)
        repair = inspect(b_run, runs_dir, host) if b_run and (
                 safe_run_path(runs_dir, b_run) / "build.json").is_file() else None
        chosen = repair if repair and repair["technical_gate"] == "technical_machine_pass" else original
        key = f"{batch}:{local_id}"
        if (chosen["family"], chosen["form"]) != (row["family"], row["form"]):
            chosen = dict(chosen)
            chosen["technical_gate"] = "invalid_job_mismatch"
        outputs.append({
            "task_id": key, "kind": row.get("kind", "rebuild"), "family": row["family"],
            "form": row["form"], "params": row.get("params"),
            "origin": {"jobs": str(jobs_file) if jobs_file else chosen["evidence"]["run_dir"],
                       "local_id": local_id, "qa_asset": row.get("qa_asset")},
            "original": original, "repair": repair, "selected": chosen,
            "status": "awaiting_S6_visual_browser" if chosen["technical_gate"] == "technical_machine_pass"
                      else "needs_S7_technical_repair",
            "next_actor": "independent_visual_browser_reviewer" if chosen["technical_gate"] == "technical_machine_pass"
                      else "Claude_optimization_agent",
        })
        if original["technical_gate"] != "technical_machine_pass":
            status = "resolved_and_reverified" if repair and repair["technical_gate"] == "technical_machine_pass" else "unresolved"
            issues.append({
                "issue_id": f"{batch}:{local_id}:technical",
                "task_id": key, "kind": "repair", "severity": "blocking",
                "status": status, "error": original.get("error"),
                "source_run": original["run_id"], "replacement_run": repair["run_id"] if repair else None,
                "source_commit": original["source_commit"],
                "source_glb_sha256": original["glb_sha256"],
                "evidence": original["evidence"],
                "agent": "Claude", "handoff_status": "queued_local_not_sent_to_agent" if status == "unresolved" else "closed_evidence_only",
                "requirements": "Fix common root cause in isolated worktree; new commit/run; rerun all S5 checks; no automatic approval."
            })
        if chosen["technical_gate"] == "technical_machine_pass":
            visual.append({
                "task_id": key, "run_id": chosen["run_id"], "glb_sha256": chosen["glb_sha256"],
                "source_commit": chosen["source_commit"], "evidence": chosen["evidence"],
                "visual_standard": str(ROOT / MATERIAL), "status": "awaiting_independent_review",
                "owner": "independent_QA", "input_reader": "read_only_verified_GLBS_and_Cycles_images",
                "required_result": "named_visual_assessment_plus_browser_studio_evidence_for_exact_glb_sha",
                "next": "S7_if_defect_else_S8_approval",
                "advisories": chosen["advisories"]
            })
            if chosen["advisories"]["opposed_corner_normals"]:
                issues.append({
                    "issue_id": f"{batch}:{local_id}:normals_review",
                    "task_id": key, "kind": "technical_review",
                    "severity": "investigate_not_confirmed_defect",
                    "status": "pending_independent_review",
                    "source_run": chosen["run_id"],
                    "glb_sha256": chosen["glb_sha256"],
                    "observed": chosen["advisories"],
                    "agent": "independent_QA",
                    "handoff_status": "queued_local_not_sent_to_agent"
                })
        # Do not treat absence of review as approval and do not stage/publish.
        review = _load(Path(chosen["evidence"]["run_dir"]) / "review.json")
        reasons = []
        if chosen["technical_gate"] != "technical_machine_pass":
            reasons.append("S5_not_passed")
        if not review:
            reasons.extend(("missing_human_review", "missing_browser_studio_approval", "missing_rights_approval"))
        else:
            if review.get("source_glb_sha256") != chosen["glb_sha256"]:
                reasons.append("review_GLBSHA_mismatch")
            if review.get("approved") is not True or not str(review.get("reviewer", "")).startswith("human:"):
                reasons.append("review_not_named_human_approved")
            if any((review.get("qa") or {}).get(k) is not True for k in
                   ("geometry", "dimensions", "materials", "visual", "studio", "rights")):
                reasons.append("review_missing_required_QA_flags")
            rights = review.get("rights") or {}
            if (rights.get("approved") is not True or rights.get("source") != "self_generated"
                    or not isinstance(rights.get("license"), str) or not rights["license"].strip()):
                reasons.append("rights_not_approved")
            evidence = review.get("evidence") or {}
            run_folder = Path(chosen["evidence"]["run_dir"]).resolve()
            for evidence_type in ("visual", "studio", "materials"):
                rel = evidence.get(evidence_type)
                if not isinstance(rel, str) or not rel.strip():
                    reasons.append("missing_review_evidence_" + evidence_type)
                    continue
                candidate = (run_folder / rel).resolve()
                if not candidate.is_relative_to(run_folder) or not candidate.is_file():
                    reasons.append("missing_or_unsafe_evidence_" + evidence_type)
        release.append({"task_id": key, "selected_sha256": chosen["glb_sha256"],
                        "S8_stage_eligible": not reasons, "not_release_authorization": True,
                        "blockers": reasons, "S9_published": False,
                        "next": "S8_human_approval_and_workflow_stage_then_remote_byte_check_Manifest_PR"})
    save(dest / "02_dispatch_snapshot.json", {
        "batch_id": batch, "type": "observed_input_jobs_not_unified_claimed_queue",
        "source": str(jobs_file) if jobs_file else str(runs_dir),
        "job_count": len(outputs), "items": [{"task_id": o["task_id"],
        "run_id": o["selected"]["run_id"], "kind": o["kind"],
        "family": o["family"], "form": o["form"], "next_actor": o["next_actor"]}
        for o in outputs]})
    save(dest / "03_build_technical.json", {
        "batch_id": batch, "schema_version": 1, "generated_at": stamp(),
        "method": "read_only_files_and_actual_GLB_SHA256_no_Blender_called",
        "items": outputs})
    save(dest / "04_visual_browser_queue.json", {
        "batch_id": batch, "owner": "independent_QA", "status": "pending_not_dispatched",
        "tasks": visual})
    save(dest / "05_optimization_handoff.json", {
        "batch_id": batch, "owner": "Claude_when_authorized",
        "delivery": "local_file_only_no_Claude_AI_invocation",
        "issues": issues})
    save(dest / "06_release_gate.json", {
        "batch_id": batch, "note": "Read-only eligibility; never stages/uploads/publishes",
        "items": release})
    counts = dict(Counter(o["status"] for o in outputs))
    status = {"schema_version": 1, "batch_id": batch, "generated_at": stamp(),
        "jobs": len(outputs), "counts": counts,
        "S5_machine_pass": len(visual),
        "S6_approved": 0, "S8_eligible": sum(x["S8_stage_eligible"] for x in release),
        "S8_actual_staged": "not_checked", "S9_actual_published": "not_checked",
        "AI_optimization_dispatched": False,
        "end_to_end": False, "next_owner": "independent_QA",
        "next_input": str(dest / "04_visual_browser_queue.json")}
    save(dest / "batch_status.json", status)
    report = [f"# Interior batch {batch}: evidence handoff",
      f"Generated UTC: {status['generated_at']}",
      f"Jobs: {len(outputs)}; S5 machine-pass: {len(visual)}; statuses: {counts}",
      f"S6 review tasks: {len(visual)}; S7 unresolved blocking issues: "
      f"{sum(i.get('status') == 'unresolved' for i in issues)}",
      "No reviewer/Studio approval has been inferred; no Claude invocation, staging or publication.",
      "",
      "| Stage | Input | Output | Owner -> receiver |",
      "|---|---|---|---|",
      "| S0 | catalog/contracts | 00_source_snapshot.json | planner -> S1 |",
      "| S2 | actual job list + run identity | 02_dispatch_snapshot.json | planner -> S4/S5 |",
      "| S4/S5 | run_dir item.glb + build/import/inspection/QA | 03_build_technical.json | Blender/QA -> S6 or S7 |",
      "| S6 | QA images + exact SHA + visual standard | 04_visual_browser_queue.json | independent QA -> S7 or S8 |",
      "| S7 | failed QA/root-cause evidence | 05_optimization_handoff.json | Claude on assignment -> new build/run |",
      "| S8/S9 | human approval/rights + immutable stage | 06_release_gate.json | authorized reviewer/publisher |",
      "",
      f"Next manual action: read {dest / '04_visual_browser_queue.json'} and perform independent S6/Studio review.",
      "The queues are explicit *local handoffs*, not a connected autonomous Claude/CI/publisher system."]
    (dest / "batch_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return {"batch_id": batch, "jobs": len(outputs), "S5_machine_pass": len(visual),
            "S7_issues": len(issues), "unresolved_blocking": sum(
                i.get("status")=="unresolved" for i in issues),
            "S8_eligible": status["S8_eligible"], "dir": str(dest)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    pp = sub.add_parser("plan")
    pp.add_argument("--batch", required=True)
    pp.add_argument("--output")
    ii = sub.add_parser("ingest")
    ii.add_argument("--batch", required=True)
    ii.add_argument("--runs-dir", type=Path, required=True)
    ii.add_argument("--jobs", type=Path)
    ii.add_argument("--prefix")
    ii.add_argument("--repair-prefix")
    ii.add_argument("--run")
    ii.add_argument("--task-id")
    ii.add_argument("--host", default="windows")
    ii.add_argument("--output")
    args = p.parse_args(argv)
    try:
        result = plan(args.batch, args.output) if args.command == "plan" else ingest(
            args.batch, args.runs_dir, args.host, args.jobs, args.prefix,
            args.repair_prefix, args.run, args.task_id, args.output)
        print(json.dumps({"ok": True, **result}, ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
