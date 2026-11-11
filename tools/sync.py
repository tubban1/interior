#!/usr/bin/env python3
"""Safe cross-platform Interior synchronization policy. Python stdlib only.

Never switches branches, stashes, rebases, resets, force-pushes, or deploys.
Only 'pull' may advance the current WORKTREE and it requires clean local main,
an expected origin, and a provable fast-forward from origin/main.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_REMOTES = frozenset((
    "https://github.com/tubban1/interior.git",
    "https://github.com/tubban1/interior",
    "git@github.com:tubban1/interior.git",
))
REQUIRED_PATHS = (
    "AGENTS.md",
    "CLAUDE.md",
    "docs/COMPONENT_FACTORY.md",
    "docs/NIGHT_FACTORY.md",
    "tools/night_factory/worker.py",
    "tools/night_factory/jobs.v1.json",
    "tools/component_factory/workflow.py",
    "web/README.md",
    "cloud/README.md",
    "mcp/interior_mcp/server.py",
    "interior_engine/catalog/items/__init__.py",
    "tools/component_factory/README.md",
    "assets/manifests/index.v1.json",
    "docs/SCHEMA_DISCOVERY.md",
    "docs/SYNC_POLICY.md",
    "tests/test_catalog_discovery.py",
    ".github/workflows/verify.yml",
)
WIN_COMPONENT_PATHS = (
    "interior_engine/catalog/items/",
    "interior_engine/catalog/registry.py",
    "interior_engine/materials/",
    "interior_engine/render/",
    "tools/component_factory/",
    "assets/manifests/",
    "reference/",
    "tests/",
    "docs/",
)


class SyncError(RuntimeError):
    pass


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "Never"
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env,
        stdin=subprocess.DEVNULL, timeout=75,
    )
    if check and result.returncode != 0:
        raise SyncError(f"git {' '.join(args)} failed: {result.stderr.strip()[:500]}")
    return result


def current_branch() -> str:
    branch = git("symbolic-ref", "--short", "-q", "HEAD", check=False)
    return branch.stdout.strip() if branch.returncode == 0 else "(detached)"


def remote_is_expected() -> str:
    result = git("remote", "get-url", "origin", check=False)
    remote = result.stdout.strip() if result.returncode == 0 else ""
    if remote not in EXPECTED_REMOTES:
        raise SyncError("Origin must be exactly tubban1/interior; refusing sync")
    return remote


def is_clean() -> bool:
    return not git("status", "--porcelain=v1", "--untracked-files=normal").stdout.strip()


def ref(ref_name: str) -> str | None:
    p = git("rev-parse", "--verify", ref_name, check=False)
    return p.stdout.strip() if p.returncode == 0 else None


def layout_check() -> dict:
    missing = [str(name) for name in REQUIRED_PATHS if not (ROOT / name).is_file()]
    if missing:
        raise SyncError("Missing required architecture paths: " + ", ".join(missing))
    return {"ok": True, "paths_checked": len(REQUIRED_PATHS)}


def ownership_check(base: str, branch: str | None = None) -> dict:
    branch = branch or os.getenv("GITHUB_HEAD_REF") or current_branch()
    remote_is_expected()
    if not ref(base):
        raise SyncError(f"Base ref {base!r} not available. Run 'fetch' first")
    diff = git("diff", "--name-only", f"{base}...HEAD").stdout.splitlines()
    rejected = []
    if branch.startswith("win/component-"):
        rejected = [
            path for path in diff
            if not any(path == prefix.rstrip("/") or path.startswith(prefix) for prefix in WIN_COMPONENT_PATHS)
        ]
    if rejected:
        raise SyncError(
            f"Windows component branch {branch!r} changes shared API/deployment paths: "
            + ", ".join(rejected)
            + ". Use a separately reviewed integration PR instead."
        )
    return {"ok": True, "branch": branch, "changed_files": len(diff), "ownership_violations": 0}


def status() -> dict:
    remote = remote_is_expected()
    return {
        "repository": "tubban1/interior",
        "worktree": str(ROOT),
        "branch": current_branch(),
        "head": ref("HEAD"),
        "origin_main": ref("refs/remotes/origin/main"),
        "clean": is_clean(),
        "remote": remote,
        "note": "Status uses fetched refs; run 'fetch' for recent remote changes",
    }


def fetch() -> dict:
    remote_is_expected()
    git("fetch", "origin")
    return {"action": "fetch", **status()}


def pull_main() -> dict:
    remote_is_expected()
    if current_branch() != "main":
        raise SyncError("Pull is permitted only on local main; feature branches use PRs")
    if not is_clean():
        raise SyncError("Dirty worktree: refusing pull. Commit/finish work in its own branch first")
    # Fetch only after preflight; fetch never modifies working tree.
    git("fetch", "origin")
    head, target = ref("HEAD"), ref("refs/remotes/origin/main")
    if not head or not target:
        raise SyncError("Local HEAD or origin/main is missing")
    ancestor = git("merge-base", "--is-ancestor", head, target, check=False)
    if ancestor.returncode != 0:
        raise SyncError("Local main diverged from origin/main; refusing non-FF update")
    git("merge", "--ff-only", "origin/main")
    return {"action": "pull", "previous_head": head, **status()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "fetch", "pull", "layout"):
        sub.add_parser(name)
    own = sub.add_parser("ownership")
    own.add_argument("--base", default="origin/main")
    own.add_argument("--branch", default=None)
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            result = status()
        elif args.command == "fetch":
            result = fetch()
        elif args.command == "pull":
            result = pull_main()
        elif args.command == "layout":
            result = layout_check()
        else:
            result = ownership_check(args.base, args.branch)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    except (SyncError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())