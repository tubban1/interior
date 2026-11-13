"""Fail-closed versioned GLB release gate, modeled on published Bloomroom.

A QA result is NOT an admission. A source commit is NOT a GLB release.
Every published Interior manifest entry must have a pinned, evidence-hashed
independent visual-model or human review receipt, verified staged remote bytes and browser/device proof.
This script never approves a reviewer, uploads assets, or edits manifests.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from visual_review_contract import kind, validate_review, VisualReviewError

ROOT = Path(__file__).resolve().parents[2]
GATES = ("geometry", "visual", "rights", "studio", "devices", "staging", "rollback")
SHA = re.compile(r"^[a-f0-9]{64}$")
ID = re.compile(r"^[A-Za-z][A-Za-z0-9_]{1,100}$")
VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
RECEIPT = re.compile(
    r"^docs/asset-admissions/([a-z][a-z0-9_]*)/"
    r"([A-Za-z][A-Za-z0-9_]*)/([0-9]+\.[0-9]+\.[0-9]+)-([a-f0-9]{8})\.json$"
)
MAX_JSON = 2_000_000


class ReleaseBlocked(ValueError):
    pass


def need(condition, message: str):
    if not condition:
        raise ReleaseBlocked(message)


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def read_json(path: Path) -> dict:
    need(path.is_file() and path.stat().st_size <= MAX_JSON, "Missing/large JSON: " + str(path))
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, UnicodeError) as exc:
        raise ReleaseBlocked("Invalid JSON: " + str(path)) from exc
    need(isinstance(value, dict), "JSON root must be object")
    return value


def safe_evidence(root: Path, rel: str) -> Path:
    need(isinstance(rel, str) and rel.startswith("docs/asset-admissions/"),
         "Evidence must be durable and committed under docs/asset-admissions")
    need(not any(s in ("", ".", "..", ".git") for s in rel.split("/")),
         "Unsafe evidence path")
    need("\\" not in rel and not rel.startswith("/"), "Unsafe evidence path")
    candidate = root / rel
    need(candidate.is_file() and candidate.resolve().is_relative_to(root.resolve()),
         "Evidence missing or escaped root")
    need(not candidate.is_symlink(), "Evidence symlink forbidden")
    need(candidate.stat().st_size <= 30_000_000, "Oversize QA proof")
    return candidate


def verify_receipt(root: Path, rel: str, asset: dict) -> dict:
    match = RECEIPT.fullmatch(rel) if isinstance(rel, str) else None
    need(match is not None, "Receipt path must bind family/form/version/SHA8")
    family, form, version, sha8 = match.groups()
    need(family == asset.get("family") and form == asset.get("form"),
         "Receipt family/form mismatch")
    sha = asset.get("glb_sha256")
    need(isinstance(sha, str) and SHA.fullmatch(sha) is not None and sha.startswith(sha8),
         "Receipt short SHA does not identify published GLB")
    path = safe_evidence(root, rel)
    receipt_hash = asset.get("admission_sha256")
    need(isinstance(receipt_hash, str) and SHA.fullmatch(receipt_hash) is not None
         and sha_file(path) == receipt_hash,
         "Admission receipt SHA was modified")
    body = read_json(path)
    need(body.get("schema_version") == "1.0" and body.get("asset_id") == asset.get("id")
         and body.get("family") == family and body.get("form") == form
         and body.get("version") == version and body.get("glb_sha256") == sha
         and body.get("public_url") == asset.get("public_url"),
         "Admission identity/version/public URL mismatch")
    reviewer = body.get("reviewer")
    need(kind(reviewer) in ("human", "vision"),
         "A named human reviewer or vision model reviewer must attest the version")
    reviewed_at = body.get("reviewed_at")
    try:
        dt = datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
        need(dt.tzinfo is not None, "Review time requires timezone")
    except (TypeError, ValueError, AttributeError) as exc:
        raise ReleaseBlocked("Missing ISO review timestamp") from exc
    gates = body.get("gates")
    need(isinstance(gates, dict) and all(g in gates for g in GATES),
         "Seven release gates required")
    proof_count = 0
    for gate in GATES:
        g = gates[gate]
        need(isinstance(g, dict) and g.get("status") == "PASS",
             "Release gate not PASS: " + gate)
        gate_reviewer = g.get("reviewer")
        allowed = (("human", "vision") if gate == "visual" else
                   ("human", "vision", "system") if gate == "studio" else
                   ("human", "system"))
        need(kind(gate_reviewer) in allowed,
             "Wrong reviewer role for gate: " + gate)
        if gate == "visual":
            need(gate_reviewer == reviewer, "Visual model identity does not match admission reviewer")
        proofs = g.get("proofs")
        need(isinstance(proofs, list) and len(proofs) >= 1,
             "Gate evidence missing: " + gate)
        for proof in proofs:
            need(isinstance(proof, dict), "Invalid proof object")
            value = proof.get("sha256")
            need(isinstance(value, str) and SHA.fullmatch(value) is not None,
                 "Proof SHA missing: " + gate)
            file = safe_evidence(root, proof.get("path"))
            need(sha_file(file) == value, "Evidence modified: " + gate)
            proof_count += 1
    visual_hashes = [p["sha256"] for p in gates["visual"]["proofs"]]
    try:
        validate_review(body, sha, visual_hashes)
    except VisualReviewError as exc:
        raise ReleaseBlocked(str(exc)) from exc
    need(gates["geometry"].get("glb_validator_errors") == 0
         and gates["geometry"].get("reimport_material_fidelity") is True,
         "Geometry/material exporter verification missing")
    need(gates["visual"].get("verdict") == "ADMITTED",
         "Visual verdict not admitted")
    need(gates["rights"].get("license_verified") is True,
         "Rights evidence missing")
    need(gates["studio"].get("browser_rendered") is True,
         "Real 3D viewer not verified")
    need(gates["devices"].get("desktop") is True
         and gates["devices"].get("mobile") is True,
         "Desktop and mobile proof required")
    need(gates["staging"].get("deployed_tested") is True
         and gates["staging"].get("remote_sha256") == sha,
         "Remote binary SHA proof missing")
    need(gates["rollback"].get("fallback_tested") is True,
         "Rollback not proven")
    return {"asset_id": asset["id"], "version": version, "proofs": proof_count}


def verify_cloud_manifest(manifest: Path, *, root: Path = ROOT,
                          allowed_hosts: set[str] | None = None) -> dict:
    data = read_json(manifest)
    assets = data.get("assets")
    need(isinstance(assets, list) and data.get("asset_count") == len(assets),
         "Cloud manifest count mismatch")
    if allowed_hosts is None:
        policy = read_json(root / "catalog/release_storage_policy.v1.json")
        need(policy.get("schema_version") == "interior.release-storage.v1",
             "Unrecognized publication storage policy")
        hosts = policy.get("allowed_hosts")
        need(isinstance(hosts,list) and all(isinstance(x,str) and x for x in hosts),
             "Invalid public Blob hostname pinning")
        allowed_hosts = set(hosts)
    published = []
    seen_ids = set()
    for a in assets:
        need(isinstance(a, dict), "Invalid asset row")
        aid = a.get("id")
        need(isinstance(aid, str) and ID.fullmatch(aid) is not None
             and aid not in seen_ids, "Duplicate/unsafe asset ID")
        seen_ids.add(aid)
        approved = a.get("reviewed") is True
        url = a.get("public_url")
        if not (approved or url):
            need(not a.get("admission_receipt") and not a.get("admission_sha256"),
                 "Unpublished asset has an admission receipt")
            continue
        need(approved and isinstance(url, str), "Public URL without formal approval")
        parsed = urlsplit(url)
        need(parsed.scheme == "https" and parsed.hostname in allowed_hosts
             and parsed.username is None and parsed.password is None
             and not parsed.query and not parsed.fragment
             and parsed.path.endswith(".glb") and parsed.port in (None, 443),
             "GLB URL violates immutable HTTPS asset origin policy")
        sha = a.get("glb_sha256")
        need(isinstance(sha, str) and SHA.fullmatch(sha) is not None
             and sha[:8] in parsed.path,
             "Immutable GLB URL must contain the actual SHA8")
        published.append(verify_receipt(root, a.get("admission_receipt"), a))
    return {"ok": True, "assets": len(assets),
            "published_with_pinned_admission": len(published),
            "receipts_checked": published}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, default=ROOT / "cloud" / "manifest.json")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--host", action="append", default=[],
                    help="Override configured Interior release storage hosts (testing only)")
    ns = ap.parse_args()
    try:
        result = verify_cloud_manifest(ns.manifest, root=ns.root.resolve(),
                                       allowed_hosts=set(ns.host) if ns.host else None)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    except (ReleaseBlocked, OSError) as e:
        print(json.dumps({"ok": False, "blocker": str(e)}, ensure_ascii=False),
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
