#!/usr/bin/env python3
"""Reconcile local Interior GLB history into one immutable, versioned source index.

This indexes *bytes*; it never copies/deletes files, grants Stage-3 Ready,
publishes a GLB, or changes the canonical Family/Form parameter contracts.
The full path/host receipts stay in ignored output and are not committed.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
SCHEMA = "interior.source-glb-corpus.v1"


class CorpusError(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise CorpusError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def digest(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def rows_from_windows(data):
    need("glb_versions" in data, "Not a Windows GLB inventory")
    for entry in data["glb_versions"]:
        need(isinstance(entry.get("copies"), list) and entry["copies"],
             "Missing Windows evidence copies")
        for copy in entry["copies"]:
            yield entry["sha256"], entry["size"], copy["path"], "windows"


def rows_from_mac(data):
    need("files" in data, "Not a Mac GLB inventory")
    for entry in data["files"]:
        yield entry["sha256"], entry["size"], entry["path"], "mac"


def load_rows(win, mac, verify_host=None):
    seen_paths = {}
    assets = {}
    counts = Counter()
    for data, origin, generator in ((read(win), "windows", rows_from_windows),
                                    (read(mac), "mac", rows_from_mac)):
        for sha, size, path, host in generator(data):
            need(host == origin and isinstance(sha, str) and SHA_RE.fullmatch(sha),
                 "Invalid SHA256/host in evidence")
            need(isinstance(size, int) and size >= 12, "Invalid GLB byte count")
            need(isinstance(path, str) and path, "Missing file location")
            identity = (host, path)
            prior = seen_paths.setdefault(identity, (sha, size))
            need(prior == (sha, size), "Conflicting snapshot for the same file")
            row = assets.setdefault(sha, {"sha256": sha, "size": size, "hosts": set(),
                                           "copies_by_host": Counter()})
            need(row["size"] == size, "Same SHA has conflicting file sizes")
            row["hosts"].add(host)
            row["copies_by_host"][host] += 1
            counts[host] += 1
            if verify_host == host:
                location = Path(path)
                need(location.is_file(), "GLB vanished from original host: " + path)
                need(location.stat().st_size == size and digest(location) == sha,
                     "GLB changed after inventory: " + path)
    return assets, counts


def build(win, mac, *, root=ROOT, verify_host=None):
    root = Path(root)
    assets, counts = load_rows(win, mac, verify_host)
    manifest = read(root / "cloud/manifest.json")
    catalog = read(root / "cloud/catalog_index.json")
    families = read(root / "catalog/home_inventory_open_world.v4.json")
    forms = read(root / "catalog/s0_item_model_inventory.v1.json")
    need(len(families["families"]) == families["counts"]["total_named_Family"],
         "Family universe count drift")
    need(len(forms["items"]) == forms["model_count"], "Form reference count drift")
    need(len(catalog["items"]) == catalog["count"], "Cloud catalog count drift")
    need(len(manifest["assets"]) == manifest["asset_count"], "Manifest count drift")
    bound = defaultdict(list)
    for entry in manifest["assets"]:
        sha = entry["glb_sha256"]
        need(SHA_RE.fullmatch(sha) is not None, "Manifest contains invalid GLB SHA")
        need(sha in assets, "Manifest GLB is missing from both host inventories: " + sha)
        bound[sha].append({"asset_id": entry["id"],
                           "family": entry["family"], "form": entry["form"]})
    # The byte corpus is provenance, not a publication verdict. Release state
    # is borrowed only from the independently signed and hash-verified live
    # Manifest, never from copied files or an unreviewed producer assertion.
    published_shas={a["glb_sha256"] for a in manifest["assets"]
                    if a.get("reviewed") is True and a.get("public_url")}
    rows = []
    for sha in sorted(assets):
        asset = assets[sha]
        rows.append({"sha256": sha, "bytes": asset["size"],
                     "hosts": sorted(asset["hosts"]),
                     "file_copies": sum(asset["copies_by_host"].values()),
                     "manifest_refs": sorted(bound.get(sha, []),
                                             key=lambda x: x["asset_id"]),
                     "release_status": ("published_sha_locked" if sha in published_shas
                                        else "unapproved_source_only")})
    counts_summary = {
        "file_copies": sum(counts.values()),
        "file_copies_windows": counts["windows"],
        "file_copies_mac": counts["mac"],
        "unique_glb_sha256": len(rows),
        "mac_only_unique": sum(r["hosts"] == ["mac"] for r in rows),
        "windows_only_unique": sum(r["hosts"] == ["windows"] for r in rows),
        "shared_unique": sum(len(r["hosts"]) == 2 for r in rows),
        "manifest_entries": len(manifest["assets"]),
        "manifest_missing_sha": 0,
        "named_families": len(families["families"]),
        "s0_reference_forms_not_built_claims": len(forms["items"]),
        "runtime_forms": len(catalog["items"]),
        "published_assets": sum(bool(x.get("public_url") and x.get("reviewed") is True)
                                for x in manifest["assets"]),
    }
    params = {}
    for filename in (
        "catalog/home_inventory_open_world.v4.json",
        "catalog/s0_item_model_inventory.v1.json",
        "catalog/home_parameter_ontology.v1.json",
        "catalog/home_parameter_domains_open_world.v4.json",
        "catalog/model_500_priority_plan.v1.json",
        "catalog/s0_runtime_source_parameter_snapshot.v1.json",
        "cloud/catalog_index.json",
        "cloud/manifest.json",
    ):
        params[filename] = digest(root / filename)
    return {"schema_version": SCHEMA,
            "source": "Mac+Windows independently hashed GLB inventories",
            "proof_limit": "GLB byte copies alone do not establish QA or publication. Published SHA markers are derived exclusively from the seven-gate-signed production Manifest.",
            "parameter_sources_sha256": params, "counts": counts_summary,
            "glb_versions": rows}


def verify_corpus(document, *, root=ROOT):
    need(document.get("schema_version") == SCHEMA, "Unrecognized corpus format")
    expected = document["counts"]
    sha_list = document["glb_versions"]
    need(len(sha_list) == expected["unique_glb_sha256"], "Bad corpus total")
    need(len({x["sha256"] for x in sha_list}) == len(sha_list),
         "Duplicate version in canonical corpus")
    need(sum(x["file_copies"] for x in sha_list) == expected["file_copies"],
         "File copy total mismatch")
    for path, sha in document["parameter_sources_sha256"].items():
        need(digest(Path(root) / path) == sha, "Parameter/manifest source drift: " + path)
    manifest = read(Path(root) / "cloud/manifest.json")
    indexed = {x["sha256"] for x in sha_list}
    need(all(x["glb_sha256"] in indexed for x in manifest["assets"]),
         "Current manifest references a missing GLB")
    need(expected["published_assets"] == sum(bool(x.get("public_url") and x.get("reviewed") is True)
                                              for x in manifest["assets"]),
         "Actual release count changed")
    return expected


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows", type=Path, help="Existing Windows SHA receipt")
    parser.add_argument("--mac", type=Path, help="Existing Mac SHA receipt")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--verify-local", choices=("windows", "mac"))
    parser.add_argument("--verify-index", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.verify_index:
            counts = verify_corpus(read(args.verify_index), root=args.root)
        else:
            need(args.windows is not None and args.mac is not None and args.out is not None,
                 "--windows --mac --out required to build unified source index")
            data = build(args.windows, args.mac, root=args.root, verify_host=args.verify_local)
            counts = verify_corpus(data, root=args.root)
            # No manifest or GLB mutation. Atomic replace only this generated index.
            args.out.parent.mkdir(parents=True, exist_ok=True)
            temp = args.out.with_name(args.out.name + ".tmp")
            # Explicit LF on Windows and macOS: the Git index must be byte-identical.
            with temp.open("w", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
            temp.replace(args.out)
        print(json.dumps({"ok": True, "counts": counts}, sort_keys=True))
        return 0
    except (CorpusError, OSError, KeyError, TypeError, ValueError) as e:
        print(json.dumps({"ok": False, "reason": str(e)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
