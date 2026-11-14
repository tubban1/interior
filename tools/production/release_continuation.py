"""Fail-closed, idempotent Interior Stage-4 -> Stage-5 continuation driver.

Ready is a trigger to DO work, not an approval to skip remote evidence. With
--stage, automatically upload every new exact Ready SHA when the runner's OWN
secure runtime environment already supplies BLOB_READ_WRITE_TOKEN. No secret
retrieval/cross-connector transfer. Missing credentials are a retryable
infrastructure blocker; never re-optimize the geometry as a workaround.

The remaining steps (real device/browser capture, evidence-hashed admission,
manifest PR/CI, production MCP readback) are evaluated on every run. This driver
does not create evidence or forge approvals, merge PRs, or claim publication.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "production"))
sys.path.insert(0, str(ROOT / "tools" / "component_factory"))
import stage_blob
from production_release_guard import verify_receipt

SCHEMA = "interior.release_continuation.v1"
VERSION = "1.0.0"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for part in iter(lambda: stream.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def check_remote(url, expected):
    h = hashlib.sha256()
    with urlopen(Request(url, method="GET"), timeout=90) as response:
        for part in iter(lambda: response.read(1048576), b""):
            h.update(part)
    return h.hexdigest() == expected


def inspect_one(folder, published, *, repo=ROOT, upload=False, audit_remote=False):
    folder = Path(folder)
    row = {"key": folder.name, "status": "blocked_invalid_ready_packet",
           "owner": "QA integrator", "next_action": "Check authentic evidence and SHA"}
    packet_file = folder / "stage3.packet.json"
    if not packet_file.is_file():
        row.update(status="no_signed_ready_packet",
                   next_action="Complete independent Stage-4 review, sign exact GLB SHA")
        return row
    try:
        packet, sha = stage_blob.check_ready(packet_file, folder / "asset.glb")
        task = packet["task_id"]
        family, form = folder.name.split("__", 1)
        if task != f"family:{family}/form:{form}":
            raise ValueError("Stage-3 task ID mismatches Family/Form folder")
        row.update(family=family, form=form, glb_sha256=sha,
                   source_commit=packet["source_commit"])
        live = published.get((family, form))
        if live:
            if live.get("glb_sha256") != sha:
                row.update(status="blocked_existing_form_version",
                           owner="release integrator",
                           next_action="Explicit replacement/version review required; do not overwrite published SHA")
            else:
                row.update(status="published_manifest", owner="live QA",
                           next_action="Check production MCP/Viewer and remote GET before claiming live")
            return row

        rights = (folder / "rights_verified_stage4.json")
        if not rights.is_file():
            row.update(status="waiting_rights_evidence", owner="source rights auditor",
                       next_action="Verify original provenance against committed source and attach separate signed right-to-publish evidence")
            return row
        stage_path = folder / "stage4_staging_receipt.json"
        # This runs authentic Stage-3 packet, GLB and rights checks, never network.
        details = stage_blob.stage(packet_file, folder / "asset.glb", family=family,
                                   form=form, version=VERSION, rights_path=rights,
                                   out=stage_path, dry_run=True)
        row["immutable_path"] = details["key"]
        if not stage_path.is_file():
            if not upload:
                row.update(status="ready_to_stage", owner="publisher",
                           next_action="Run --stage in authorized Vercel Blob runtime; verify exact remote GET SHA")
                return row
            if not os.environ.get("BLOB_READ_WRITE_TOKEN"):
                row.update(status="waiting_runtime_blob_credentials", owner="platform integrator",
                           next_action="Run publisher in already-authorized Vercel runtime (no secret copy across connectors)")
                return row
            staged = stage_blob.stage(packet_file, folder / "asset.glb", family=family,
                       form=form, version=VERSION, rights_path=rights,
                       out=stage_path, dry_run=False)
            row["staged_now"] = True
        else:
            staged = read(stage_path)

        if (staged.get("network_called") is not True or
            staged.get("glb_sha256") != sha or staged.get("remote_sha256") != sha or
            staged.get("key") != details["key"] or
            staged.get("source_commit") != packet["source_commit"] or
            staged.get("state") != "staging_only_not_published"):
            raise ValueError("Existing remote staging receipt conflicts with signed SHA")
        url = staged.get("staged_url")
        if not isinstance(url, str) or not url.startswith("https://"):
            raise ValueError("No remote verified URL")
        row["staged_url"] = url
        row["receipt_sha256"] = digest(stage_path)
        if upload or audit_remote:
            if not check_remote(url, sha):
                raise ValueError("Remote binary GET SHA no longer matches Ready GLB")
            row["remote_verified_now"] = True

        name = f"{VERSION}-{sha[:8]}.json"
        admission = repo / "docs" / "asset-admissions" / family / form / name
        if not admission.is_file():
            row.update(status="staged_awaiting_browser_and_admission",
                       owner="browser/device QA + release integrator",
                       next_action="Remote desktop/mobile Three.js QA and genuine seven-gate SHA-pinned admission; then PR/CI")
            return row
        asset = {"family": family, "form": form, "id": read(admission).get("asset_id"),
                 "glb_sha256": sha, "admission_receipt":
                 admission.relative_to(repo).as_posix(),
                 "admission_sha256": digest(admission), "public_url": url}
        verify_receipt(repo, asset["admission_receipt"], asset)
        if not row.get("remote_verified_now"):
            row.update(status="admitted_awaiting_remote_recheck", owner="publisher",
                       next_action="Run --audit-remote and verify immutable Blob SHA again")
        else:
            row.update(status="admitted_ready_for_manifest_pr", owner="publisher",
                       next_action="Integrate exact immutable SHA via manifest PR/CI then verify live MCP + Viewer")
        return row
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as e:
        row.update(status="blocked_evidence_or_remote", error=str(e)[:350],
                   owner="release integrator", next_action="Fix named evidence/transport blocker; never invent PASS")
        return row


def run(source, manifest, *, repo=ROOT, upload=False, audit_remote=False):
    rows = read(manifest)["assets"]
    published = {(x["family"], x["form"]): x for x in rows if x.get("reviewed") and x.get("public_url")}
    source = Path(source)
    records = [inspect_one(p, published, repo=repo, upload=upload,
                            audit_remote=audit_remote)
               for p in sorted(source.iterdir()) if p.is_dir()
               and (p / "stage3.packet.json").is_file()]
    counts = dict(Counter(r["status"] for r in records))
    return {"schema_version": SCHEMA,
            "as_of": datetime.now(timezone.utc).isoformat(),
            "manifest_published_count": len(published), "ready_packets_seen": len(records),
            "status_counts": counts,
            "published_count_verified_live": False,
            "public_storage_policy_warning": "Current Interior Blob policy is public; remote GLB URL is directly retrievable",
            "items": records}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "output/release_stage3_20261114")
    parser.add_argument("--manifest", type=Path, default=ROOT / "cloud/manifest.json")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--stage", action="store_true", help="Upload signed Ready GLBs when token is ALREADY in runner's own environment")
    parser.add_argument("--audit-remote", action="store_true", help="Actually GET/SHA each staged immutable GLB")
    ns = parser.parse_args(argv)
    try:
        result = run(ns.source, ns.manifest, repo=ROOT,
                     upload=ns.stage, audit_remote=ns.audit_remote)
        if ns.out:
            ns.out.parent.mkdir(parents=True, exist_ok=True)
            temporary = ns.out.with_suffix(ns.out.suffix + ".tmp")
            temporary.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            temporary.replace(ns.out)
        print(json.dumps({k:v for k,v in result.items() if k!="items"}, ensure_ascii=False, indent=2))
        for x in result["items"]:
            print(x["key"], x["status"], x.get("glb_sha256", "")[:12],
                  (x.get("error") or x.get("next_action") or "")[:110])
        return 0
    except (ValueError, OSError, KeyError) as e:
        print("RELEASE_QUEUE_FAILED:", str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
