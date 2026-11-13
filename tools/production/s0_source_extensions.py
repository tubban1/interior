"""Verify immutable signed S0 geometry files while accepting additive S3 Form modules.

S0's signed 88-Form snapshot remains historical, not a mutable live registry.
New source modules can be added only when every signed file's git blob and mode
are unchanged and all additions are regular top-level Python item modules.
This is a source-integrity gate; it does NOT grant GLB QA or publication rights.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess

_OID = re.compile(r"[a-f0-9]{40,64}\Z")


def tree_entries(repo: Path, oid: str) -> dict[str, tuple[str, str]]:
    if not isinstance(oid, str) or not _OID.fullmatch(oid):
        raise ValueError("source tree mismatch: invalid tree OID")
    try:
        raw = subprocess.check_output(
            ["git", "-C", str(repo), "ls-tree", "-r", "-z", oid],
            stderr=subprocess.PIPE, timeout=9)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise ValueError("source tree mismatch: missing signed Git tree") from exc
    result = {}
    for item in raw.split(b"\x00"):
        if not item:
            continue
        header, path = item.split(b"\t", 1)
        mode, kind, blob = header.decode("ascii").split()
        if kind != "blob":
            raise ValueError("source tree mismatch: non-blob item")
        result[path.decode("utf8")] = (mode, blob)
    if not result:
        raise ValueError("source tree mismatch: empty signed tree")
    return result


def verify_additive_tree(repo: Path, signed_tree_oid: str,
                         current_tree_oid: str) -> dict:
    baseline = tree_entries(repo, signed_tree_oid)
    now = tree_entries(repo, current_tree_oid)
    removed = set(baseline) - set(now)
    modified = {name for name in baseline.keys() & now.keys()
                if baseline[name] != now[name]}
    added = set(now) - set(baseline)
    unsafe = {name for name in added
              if "/" in name or not name.endswith(".py")
              or now[name][0] != "100644" or name == "__init__.py"}
    if removed or modified or unsafe:
        raise ValueError(
            "source tree mismatch: signed S0 geometry changed or unsafe extension"
            f"; removed={sorted(removed)[:8]} modified={sorted(modified)[:8]}"
            f" unsafe_added={sorted(unsafe)[:8]}")
    return {"signed_files": len(baseline), "added_s3_modules": len(added),
            "current_files": len(now), "signed_source_unchanged": True}
