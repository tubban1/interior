"""Read-only release readiness for offline Interior model candidates.

No model is approved by this tool. No GLB is uploaded, published or deleted.
Run against Claude/Night Factory output to reveal the actual pipeline blocker.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import hashlib

from visual_review_contract import validate_review, VisualReviewError


REVIEW_FLAGS = ("geometry", "dimensions", "materials", "visual", "studio", "rights")


def read_json(path: Path, default=None):
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return default


def published_assets(manifest: Path):
    data = read_json(manifest, {}) or {}
    return {
        (a.get("family"), a.get("form"), a.get("glb_sha256"))
        for a in data.get("assets", [])
        if a.get("reviewed") is True and isinstance(a.get("public_url"), str)
        and a["public_url"].startswith("https://")
        and isinstance(a.get("glb_sha256"), str)
    }


def local_assets(library: Path):
    data = read_json(library / "catalog.v1.json", {}) or {}
    return {(a.get("id"), a.get("glb_sha256")) for a in data.get("assets", [])}


def reviewed_with_real_proof(folder: Path, review: dict, sha: str) -> bool:
    """Same independent vision + rights evidence gates as workflow stage.

    This is local pre-staging eligibility only, NEVER cloud release admission.
    """
    if (review.get("approved") is not True
        or review.get("source_glb_sha256") != sha):
        return False
    qa = review.get("qa")
    if not isinstance(qa, dict) or not all(
        qa.get(k) is True for k in ("geometry","dimensions","materials",
                                   "visual","studio","rights")):
        return False
    rights = review.get("rights")
    if not (isinstance(rights, dict)
            and rights.get("approved") is True
            and rights.get("source") == "self_generated"
            and isinstance(rights.get("license"), str)
            and rights["license"].strip()):
        return False
    evidence = review.get("evidence")
    if not isinstance(evidence, dict):
        return False
    hashes = []
    for key in ("visual", "studio", "materials"):
        rel = evidence.get(key)
        if not isinstance(rel, str) or not rel or "\\" in rel:
            return False
        target = (folder / rel).resolve()
        if not target.is_file() or not target.is_relative_to(folder.resolve()):
            return False
        if key == "visual":
            hashes.append(hashlib.sha256(target.read_bytes()).hexdigest())
    try:
        validate_review(review, sha, hashes)
    except (VisualReviewError, TypeError, ValueError, OSError):
        return False
    return True


def inspect_candidate(folder: Path, local: set, published: set):
    check = read_json(folder / "inspection.json") or {}
    build = read_json(folder / "build.json") or {}
    importer = read_json(folder / "import_check.json") or {}
    qa = read_json(folder / "qa" / "reimport_report.json") or {}
    review = read_json(folder / "review.json") or {}
    family, form = check.get("family"), check.get("form")
    sha = check.get("file_sha256")
    candidate = {"run": folder.name, "family": family, "form": form,
                 "sha256": sha, "source_commit": check.get("source_commit"),
                 "evidence": {
                     "inspection": str(folder / "inspection.json"),
                     "reimport": str(folder / "import_check.json"),
                     "material": str(folder / "qa" / "reimport_report.json"),
                     "preview": str(folder / "qa" / "reimport_cycles.png"),
                 }}
    if not check or not build or not sha:
        candidate["stage"] = "incomplete_build"
    elif (check.get("ok") is not True or importer.get("ok") is not True
          or (importer.get("material_fidelity") or {}).get("ok") is not True
          or importer.get("sha256") != sha):
        candidate["stage"] = "machine_qa_failed"
    elif qa and (qa.get("all_meshes_have_uv") is False or
                 not isinstance(qa.get("materials"), list)):
        candidate["stage"] = "machine_qa_failed"
    elif not review:
        candidate["stage"] = "visual_review_required"
    elif not reviewed_with_real_proof(folder, review, sha):
        candidate["stage"] = "review_not_approved"
    elif (f"{family}_{form}".lower(), sha) not in local:
        candidate["stage"] = "approved_needs_local_stage"
    elif (family, form, sha) not in published:
        candidate["stage"] = "local_approved_needs_cloud_upload_and_browser_qa"
    else:
        candidate["stage"] = "cloud_published"
    return candidate


def audit(runs: Path, library: Path, manifest: Path):
    local = local_assets(library)
    published = published_assets(manifest)
    folders = sorted((d for d in runs.iterdir() if d.is_dir()), key=lambda d: d.name) if runs.is_dir() else []
    candidates = [inspect_candidate(d, local, published) for d in folders
                  if (d / "build.json").is_file() or (d / "inspection.json").is_file()]
    counts = dict(sorted(Counter(x["stage"] for x in candidates).items()))
    review_queue = []
    for c in candidates:
        if c["stage"] == "visual_review_required":
            review_queue.append({"run": c["run"], "family": c["family"],
                                 "form": c["form"], "sha256": c["sha256"],
                                 "next_action": "Independent named vision-model review (or exceptional human review) of exact GLB and original multi-angle Studio evidence"})
    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sources": {"runs": str(runs), "library": str(library),
                    "published_manifest": str(manifest)},
        "total_candidates": len(candidates),
        "stage_counts": counts,
        "local_library_entries": len(local),
        "published_manifest_entries": len(published),
        "review_queue": review_queue,
        "rules": {
            "machine_verified_is_not_approved": True,
            "independent_vision_or_human_review_required": True,
            "human_per_model_review_mandatory": False,
            "remote_binary_sha_required": True,
            "browser_studio_review_required": True,
            "automatic_publish": False,
        },
        "next": ("Review selected candidate SHA in the 3D Viewer, stage exact "
                 "approved version, upload GLB, GET and rehash remote bytes, "
                 "pass Browser QA, then merge published manifest PR."),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--manifest", type=Path,
                        default=Path("cloud/manifest.json"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--list", type=int, default=0,
                        help="Print up to N review queue items; 0 means summary only.")
    args = parser.parse_args(argv)
    result = audit(args.runs, args.library, args.manifest)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False),
                            encoding="utf-8")
    summary = {key: value for key, value in result.items()
               if key not in ("review_queue", "rules")}
    summary["review_queue_count"] = len(result["review_queue"])
    if args.list:
        summary["review_queue_sample"] = result["review_queue"][:args.list]
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
