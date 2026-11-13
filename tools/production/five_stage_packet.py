"""Portable, hash-verified 0-4 stage handoff packets for Mac/Windows.

Stages can be connected manually today. Once automated, the same packet
contract becomes a durable event envelope. The packet is never proof of
human/AI approval without its actual referenced QA evidence.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = "interior.five_stage.packet.v1"
SHA = re.compile(r"^[a-f0-9]{64}$")
COMMIT = re.compile(r"^[a-f0-9]{40}$")
ID = re.compile(r"^[A-Za-z0-9_.:-]{3,120}$")
TASK_ID = re.compile(r"^family:[a-z][a-z0-9_]{0,80}/form:(?:[A-Za-z][A-Za-z0-9_]{0,80}|undefined)$")
ALLOWED_HOSTS = {"mac", "windows", "cloud"}
ALLOWED_RESULTS = {
    0: {"complete", "blocked"},
    1: {"planned", "blocked"},
    2: {"completed", "failed", "blocked"},
    3: {"ready", "needs_optimization", "blocked"},
    4: {"published", "failed", "blocked"},
}
REQUIRED_EVIDENCE = {
    (0, "complete"): {"contract_snapshot"},
    (1, "planned"): {"task_plan"},
    (2, "completed"): {"candidate_glb", "build_record", "reimport_record"},
    (3, "ready"): {"candidate_glb", "machine_qa", "visual_review", "viewer_capture"},
    (4, "published"): {"release_receipt", "remote_sha_evidence", "live_mcp_smoke"},
}


class HandoffRejected(ValueError):
    pass


def demand(ok, message):
    if not ok:
        raise HandoffRejected(message)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _local_file(folder: Path, relative: str) -> Path:
    demand(isinstance(relative, str) and len(relative) < 200
           and "\\" not in relative and not relative.startswith("/"),
           "Artifact must be a portable relative path")
    parts = relative.split("/")
    demand(all(x not in ("", ".", "..", ".git") for x in parts),
           "Path traversal or nonportable path")
    resolved = (folder / relative).resolve()
    demand(resolved.is_relative_to(folder.resolve())
           and resolved.is_file() and not resolved.is_symlink(),
           "Evidence is missing, symlinked or outside the handoff package")
    return resolved


def validate(packet: dict, folder: Path) -> dict:
    demand(isinstance(packet, dict) and packet.get("schema_version") == SCHEMA,
           "Wrong packet schema")
    stage = packet.get("stage")
    demand(type(stage) is int and stage in ALLOWED_RESULTS, "Invalid 0-4 stage")
    result = packet.get("result")
    demand(result in ALLOWED_RESULTS[stage], "Result not permitted at this stage")
    if result in ("blocked", "failed", "needs_optimization"):
        demand(isinstance(packet.get("reason"), str) and
               8 <= len(packet["reason"]) <= 500,
               "Blocked/failure/repair packet requires a substantive reason")
    demand(isinstance(packet.get("task_id"), str) and
           (ID.fullmatch(packet["task_id"]) or TASK_ID.fullmatch(packet["task_id"])),
           "Invalid task ID")
    demand(isinstance(packet.get("attempt_id"), str) and ID.fullmatch(packet["attempt_id"]),
           "Invalid attempt ID")
    demand(isinstance(packet.get("contract_sha256"), str) and SHA.fullmatch(packet["contract_sha256"]),
           "Missing pinned S0 contract hash")
    demand(isinstance(packet.get("source_commit"), str) and COMMIT.fullmatch(packet["source_commit"]),
           "Source Git SHA required")
    executor = packet.get("executor")
    demand(isinstance(executor, dict)
           and executor.get("host") in ALLOWED_HOSTS
           and isinstance(executor.get("agent"), str)
           and 3 <= len(executor["agent"]) <= 120,
           "Agent identity and Mac/Windows/cloud host required")
    try:
        stamp = datetime.fromisoformat(packet["created_at"].replace("Z", "+00:00"))
        demand(stamp.tzinfo is not None, "Timestamp must specify timezone")
    except (KeyError, AttributeError, TypeError, ValueError) as exc:
        raise HandoffRejected("Invalid timestamp") from exc
    if stage > 0:
        prev = packet.get("previous_packet_sha256")
        demand(isinstance(prev, str) and SHA.fullmatch(prev),
               "Stages 1-4 must link to previous stage packet SHA")
    evidence = packet.get("evidence")
    demand(isinstance(evidence, list) and len(evidence) <= 30, "Evidence list invalid")
    seen_paths = set()
    actual_roles = set()
    for x in evidence:
        demand(isinstance(x, dict), "Invalid evidence entry")
        role, relpath, sha = x.get("role"), x.get("path"), x.get("sha256")
        demand(isinstance(role, str) and ID.fullmatch(role), "Invalid evidence role")
        demand(isinstance(sha, str) and SHA.fullmatch(sha), "Missing evidence SHA")
        demand(relpath not in seen_paths, "Duplicate evidence file")
        demand(role not in actual_roles, "Duplicate evidence role")
        seen_paths.add(relpath)
        actual_roles.add(role)
        f = _local_file(folder, relpath)
        demand(digest(f) == sha, "Evidence SHA mismatch for " + relpath)
    missing = REQUIRED_EVIDENCE.get((stage, result), set()) - actual_roles
    demand(not missing, "Missing evidence roles: " + ",".join(sorted(missing)))
    role_map = {x["role"]: x for x in evidence}
    if (stage, result) in ((2, "completed"), (3, "ready")):
        # Validate the actual binary, not merely its extension or file hash.
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"component_factory"))
        from workflow import inspect_glb
        try:
            inspect_glb(_local_file(folder, role_map["candidate_glb"]["path"]))
        except (ValueError, OSError, RuntimeError) as exc:
            raise HandoffRejected("Candidate GLB did not pass format/material gate: "+str(exc)) from exc
    if stage == 0 and result == "complete":
        demand(role_map["contract_snapshot"]["sha256"] == packet["contract_sha256"],
               "Stage-0 contract evidence hash must match pinned contract")
    if stage == 3 and result == "ready":
        # All three independent facts must refer to the same candidate bytes.
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"component_factory"))
        from visual_review_contract import validate_review, VisualReviewError
        glb_sha = role_map["candidate_glb"]["sha256"]
        visual_file = _local_file(folder, role_map["visual_review"]["path"])
        machine_file = _local_file(folder, role_map["machine_qa"]["path"])
        img_file = _local_file(folder, role_map["viewer_capture"]["path"])
        with img_file.open("rb") as img:
            magic = img.read(12)
        demand(magic.startswith((b"\x89PNG\r\n\x1a\n",b"\xff\xd8\xff"))
               or (magic.startswith(b"RIFF") and magic[8:12] == b"WEBP"),
               "Stage-3 viewer capture must be an image")
        try:
            review = json.loads(visual_file.read_text(encoding="utf-8-sig"))
            machine = json.loads(machine_file.read_text(encoding="utf-8-sig"))
            demand(machine.get("ok") is True and machine.get("sha256") == glb_sha,
                   "Machine QA does not pass exact candidate GLB")
            demand(review.get("source_glb_sha256") == glb_sha,
                   "Visual review source GLB does not match candidate")
            validate_review(review,glb_sha,[role_map["viewer_capture"]["sha256"]])
        except (VisualReviewError, ValueError, TypeError, OSError) as exc:
            raise HandoffRejected("Stage-3 independent visual QA invalid: " + str(exc)) from exc
    return {
        "ok": True, "task_id": packet["task_id"], "stage": stage,
        "result": result, "attempt_id": packet["attempt_id"],
        "agent": executor["agent"], "host": executor["host"],
        "evidence_count": len(evidence),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify", help="Validate a copied handoff JSON against exact local artifacts")
    v.add_argument("--packet", type=Path, required=True)
    m = sub.add_parser("make", help="Create one immutable evidence packet; do not copy/approve assets")
    for arg in (m,):
        arg.add_argument("--out", type=Path, required=True)
        arg.add_argument("--stage", type=int, required=True)
        arg.add_argument("--result", required=True)
        arg.add_argument("--task-id", required=True)
        arg.add_argument("--attempt-id", required=True)
        arg.add_argument("--contract-sha256", required=True)
        arg.add_argument("--source-commit", required=True)
        arg.add_argument("--agent", required=True)
        arg.add_argument("--host", choices=sorted(ALLOWED_HOSTS), required=True)
        arg.add_argument("--previous-packet-sha256")
        arg.add_argument("--evidence", action="append", default=[],
                         help="role=portable/relative/path (file must already exist beside output)")
        arg.add_argument("--reason",help="Required for blocked/failed/needs_optimization results")
    ns = p.parse_args(argv)
    try:
        if ns.command == "verify":
            packet = json.loads(ns.packet.read_text(encoding="utf-8-sig"))
            result = validate(packet, ns.packet.resolve().parent)
            result["packet_sha256"] = digest(ns.packet)
        else:
            demand(not ns.out.exists(), "Packet already exists, refusing to overwrite")
            evidence = []
            for value in ns.evidence:
                demand("=" in value, "Evidence syntax role=relative/path")
                role, path = value.split("=", 1)
                file = _local_file(ns.out.resolve().parent, path)
                evidence.append({"role": role, "path": path, "sha256": digest(file)})
            packet = {
                "schema_version": SCHEMA, "stage": ns.stage, "result": ns.result,
                "task_id": ns.task_id, "attempt_id": ns.attempt_id,
                "contract_sha256": ns.contract_sha256, "source_commit": ns.source_commit,
                "previous_packet_sha256": ns.previous_packet_sha256,
                "executor": {"agent": ns.agent, "host": ns.host},
                "created_at": datetime.now(timezone.utc).isoformat(),
                "reason": ns.reason,
                "evidence": evidence,
            }
            result = validate(packet, ns.out.resolve().parent)
            ns.out.parent.mkdir(parents=True,exist_ok=True)
            ns.out.write_text(json.dumps(packet,indent=2,ensure_ascii=False)+"\n",
                              encoding="utf8")
            result["packet_sha256"] = digest(ns.out)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0
    except (HandoffRejected, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "reason": str(exc)},ensure_ascii=False),
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
