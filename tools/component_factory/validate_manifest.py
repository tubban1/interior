#!/usr/bin/env python3
"""Offline validation of sharded *approved* asset manifests (no Blender/network).

This does NOT validate remote GLB bytes or visual fidelity; those are separate QA
gates. Never confuse the uncommitted task22 cloud/manifest.json with this format.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
HEX64 = re.compile(r"^[0-9a-f]{64}$")
NAME = re.compile(r"^[a-z][a-z0-9_]*$")
FORM = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
VERSION = re.compile(r"^[0-9]+(?:\.[0-9]+){0,2}$")
OBJECT_KEY = re.compile(r"^components/[a-z0-9_][a-zA-Z0-9_./-]*\.glb$")
QA_FIELDS = ("geometry", "dimensions", "materials", "visual", "studio", "rights")
MAX_SHARD_BYTES = 2_000_000
MAX_COMPONENTS_PER_FAMILY = 1_000


class ManifestError(ValueError):
    pass


def need(condition: bool, message: str) -> None:
    if not condition:
        raise ManifestError(message)


def load_json(path: Path, limit_bytes: int = MAX_SHARD_BYTES) -> dict:
    need(path.is_file(), f"Missing manifest file: {path}")
    need(path.stat().st_size <= limit_bytes, f"Oversize manifest file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, UnicodeError) as exc:
        raise ManifestError(f"Invalid JSON: {path}: {exc}") from exc
    need(isinstance(data, dict), f"Manifest must be an object: {path}")
    return data


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def valid_number(value: object) -> bool:
    return type(value) in (int, float) and 0 < value <= 100_000 and value == value


def validate_shard(shard: dict, expected_family: str) -> int:
    need(shard.get("schema_version") == "1.0", "Shard schema_version must be 1.0")
    need(shard.get("family") == expected_family, "Shard family must match index family")
    components = shard.get("components")
    need(isinstance(components, list) and 1 <= len(components) <= MAX_COMPONENTS_PER_FAMILY,
         "Family shard must have 1..1000 approved components")
    seen = set()
    for item in components:
        need(isinstance(item, dict), "Component must be an object")
        cid = item.get("id")
        form = item.get("form")
        need(isinstance(cid, str) and bool(NAME.fullmatch(cid)) and cid not in seen,
             "Component id must be a unique safe lower-case identifier")
        seen.add(cid)
        need(isinstance(form, str) and bool(FORM.fullmatch(form)), "Invalid component form")
        version = item.get("version")
        need(isinstance(version, str) and bool(VERSION.fullmatch(version)), "Invalid version")
        sha = item.get("glb_sha256")
        need(isinstance(sha, str) and bool(HEX64.fullmatch(sha)), "Invalid GLB SHA256")
        key = item.get("object_key")
        need(isinstance(key, str) and bool(OBJECT_KEY.fullmatch(key))
             and all(segment not in ("", ".", "..") for segment in key.split("/")),
             "Unsafe object key")
        dims = item.get("bbox_cm")
        need(isinstance(dims, dict) and set(dims) == {"width", "depth", "height"}
             and all(valid_number(value) for value in dims.values()), "Invalid positive cm dimensions")
        slots = item.get("material_slots")
        need(isinstance(slots, list) and len(slots) <= 128
             and all(isinstance(s, str) and bool(NAME.fullmatch(s)) for s in slots),
             "Invalid material slots")
        rights = item.get("rights")
        need(isinstance(rights, dict) and rights.get("approved") is True
             and rights.get("source") == "self_generated"
             and isinstance(rights.get("license"), str) and bool(rights["license"].strip()),
             "Unapproved/undocumented asset rights")
        qa = item.get("qa")
        need(isinstance(qa, dict) and all(qa.get(field) is True for field in QA_FIELDS),
             "All geometry/dimensions/materials/visual/studio/rights QA flags must be true")
    return len(seen)


def validate_index(index_path: Path | None = None, *, root: Path = ROOT) -> dict:
    root = root.resolve()
    index_path = index_path or root / "assets" / "manifests" / "index.v1.json"
    index = load_json(index_path, 200_000)
    need(index.get("schema_version") == "1.0", "Index schema_version must be 1.0")
    state = index.get("state")
    need(state in ("bootstrap_no_published_assets", "published"), "Invalid release state")
    families = index.get("families")
    need(isinstance(families, list) and len(families) <= 500, "Invalid families list")
    need(bool(families) == (state == "published"), "Published state must match nonempty families")
    seen = set()
    total = 0
    for row in families:
        need(isinstance(row, dict), "Family entry must be an object")
        name = row.get("family")
        need(isinstance(name, str) and bool(NAME.fullmatch(name)) and name not in seen,
             "Invalid/duplicate family name")
        seen.add(name)
        rel = row.get("manifest_path")
        expected = f"assets/manifests/families/{name}.v1.json"
        need(rel == expected, "Family shard path must be exact project-relative path")
        digest = row.get("sha256")
        need(isinstance(digest, str) and bool(HEX64.fullmatch(digest)), "Missing shard SHA256")
        shard_path = root / expected
        need(shard_path.is_file() and shard_path.resolve().is_relative_to(root),
             "Missing or unsafe shard path")
        need(sha256_file(shard_path) == digest, "Family shard SHA256 mismatch")
        total += validate_shard(load_json(shard_path), name)
    return {
        "ok": True,
        "state": state,
        "families": len(families),
        "approved_components": total,
        "index_sha256": sha256_file(index_path),
        "binary_sha_verified": False,
        "note": "Metadata and shard digests only; object-store GLB bytes require separate verification",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=None)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        print(json.dumps(validate_index(args.index, root=args.root), sort_keys=True, indent=2))
        return 0
    except ManifestError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
