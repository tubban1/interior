#!/usr/bin/env python3
"""Fail-closed cleanup of reproducible GLB test artifacts, NOT model approval.

Only known disposable test/determinism/scene reimport GLBs are eligible.
Never removes a Stage-3 Ready GLB, source Manifest's sole copy, or source code.
Use --apply explicitly. Durable deletion receipts contain SHA and pathname
metadata, no binary duplicates. Any unmatched GLB remains for Form-level QA.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def category(path: Path) -> str | None:
    s = path.as_posix().lower().replace("\\", "/")
    name = path.name.lower()
    if "/determinism/" in s or "/determinism_" in s:
        return "reproducible_determinism"
    if "/catalog_regression/" in s:
        return "reproducible_catalog_regression"
    if "/regression/" in s or "/regression_" in s:
        return "reproducible_regression"
    if "/rotation_4way/" in s or "/a6_reimport/" in s:
        return "reproducible_roundtrip"
    if "/cache_probe/" in s:
        return "reproducible_cache_probe"
    if name == "roundtrip.glb" and "/qa_review_" in s:
        return "qa_roundtrip_copy"
    if name == "scene.glb" and ("/output/task" in s or "/output/mcp_remote/" in s):
        return "generated_scene_test"
    if name == "space.glb" and "/output/task" in s:
        return "generated_space_test"
    return None


def safe_roots(root: Path, archive: Path | None):
    roots = [root / "output"]
    if archive is not None:
        roots.append(archive)
    for path in roots:
        if not path.is_dir() or path.is_symlink():
            raise ValueError(f"Source root absent/symlink: {path}")
    return roots


def sha_refs(root: Path):
    manifest = json.loads((root / "cloud/manifest.json").read_text(encoding="utf-8-sig"))
    if len(manifest["assets"]) != manifest["asset_count"]:
        raise ValueError("Manifest count mismatch")
    pinned = {x["glb_sha256"] for x in manifest["assets"]}
    ready_paths = set()
    for packet_file in (root / "output").rglob("*.packet.json"):
        packet = json.loads(packet_file.read_text(encoding="utf-8-sig"))
        if packet.get("stage") == 3 and packet.get("result") == "ready":
            for entry in packet.get("evidence", []):
                if entry.get("role") == "candidate_glb":
                    # The exact signed-ready evidence file is protected.
                    ready_paths.add((packet_file.parent / entry["path"]).resolve())
                    pinned.add(entry["sha256"])
    return pinned, ready_paths


def inventory(root: Path, archive: Path | None):
    roots = safe_roots(root, archive)
    pinned, ready_paths = sha_refs(root)
    all_records = []
    targets = []
    for base in roots:
        for path in sorted(base.rglob("*.glb")):
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Refusing symlink / non-file GLB: {path}")
            actual = path.resolve(strict=True)
            if not actual.is_relative_to(base.resolve()):
                raise ValueError(f"Escaped root: {path}")
            kind = category(path)
            info = {"path": str(path), "sha256": digest(path),
                    "bytes": path.stat().st_size, "reason": kind}
            all_records.append(info)
            if kind and actual not in ready_paths:
                targets.append(info)
    by_sha = defaultdict(list)
    for row in all_records:
        by_sha[row["sha256"]].append(row)
    deleted_paths = {row["path"] for row in targets}
    # Byte-identical task snapshots are redundant. Prefer a canonical
    # output/items, task22, reviewed packet or Factory run copy; otherwise
    # retain exactly one task snapshot. Never select a signed packet path.
    def is_task_snapshot(record):
        s = Path(record["path"]).as_posix().lower()
        return re.search(r"/output/task[0-9]+/items/", s) is not None

    for sha, records in by_sha.items():
        survivors = [r for r in records if r["path"] not in deleted_paths]
        snapshots = sorted((r for r in survivors if is_task_snapshot(r)),
                           key=lambda x: x["path"])
        if not snapshots:
            continue
        other = [r for r in survivors if not is_task_snapshot(r)]
        redundant = snapshots if other else snapshots[1:]
        for record in redundant:
            if Path(record["path"]).resolve() not in ready_paths:
                record["reason"] = "identical_task_snapshot"
                targets.append(record)
                deleted_paths.add(record["path"])
    for sha in pinned:
        if sha not in by_sha:
            raise ValueError("Pinned Manifest/Ready GLB absent BEFORE cleanup: " + sha)
        if not any(row["path"] not in deleted_paths for row in by_sha[sha]):
            raise ValueError("Refusing removal of all copies of pinned SHA: " + sha)
    if any(Path(r["path"]).resolve() in ready_paths for r in targets):
        raise ValueError("A Stage-3 Ready file was scheduled for deletion")
    return targets, len(all_records), len({r["sha256"] for r in all_records}), len(pinned)


def execute(root: Path, archive: Path | None, *, apply: bool, receipt: Path):
    targets, original, unique, protected = inventory(root, archive)
    count_by_kind = dict(Counter(r["reason"] for r in targets))
    result = {"schema_version": "interior.glb-test-prune.v1",
              "status": "planned", "generated_at": datetime.now(timezone.utc).isoformat(),
              "root": str(root), "archive": str(archive) if archive else None,
              "files_before": original, "sha_before": unique, "pinned_sha_count": protected,
              "planned_files": len(targets),
              "planned_bytes": sum(r["bytes"] for r in targets),
              "categories": count_by_kind}
    if not apply:
        return result
    removed = []
    try:
        for entry in targets:
            path = Path(entry["path"])
            if path.is_symlink() or not path.is_file():
                raise ValueError("Target changed from regular file: " + str(path))
            if path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
                raise ValueError("Target SHA/size changed: " + str(path))
            path.unlink()
            removed.append(entry)
        result["status"] = "applied_verified"
    except Exception as err:
        result["status"] = "partial_failure"
        result["error"] = str(err)
        raise
    finally:
        result["removed_files"] = len(removed)
        result["removed_bytes"] = sum(x["bytes"] for x in removed)
        result["removed_records"] = removed
        receipt.parent.mkdir(parents=True, exist_ok=True)
        temp = receipt.with_name(receipt.name + ".tmp")
        with temp.open("w", encoding="utf8", newline="\n") as stream:
            json.dump(result, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write("\n")
        temp.replace(receipt)
    # All protected assets must remain after deletion, and a second plan must be empty.
    remain, after, _unique_after, _n = inventory(root, archive)
    if remain:
        raise ValueError(f"Unexpected remaining disposable assets: {len(remain)}")
    result["files_after"] = after
    result["unique_sha_after"] = _unique_after
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-prune-reproducible-tests", action="store_true")
    args = parser.parse_args(argv)
    if args.apply and not args.confirm_prune_reproducible_tests:
        parser.error("Must explicitly confirm removal of reproducible GLB test outputs")
    root = args.root.resolve()
    try:
        r = execute(root, args.archive, apply=args.apply,
                    receipt=args.receipt or root/"output/production/glb_test_prune_receipt.json")
        print(json.dumps({k:v for k,v in r.items() if k != "removed_records"},
                         ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
