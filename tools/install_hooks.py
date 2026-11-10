#!/usr/bin/env python3
"""Install the reviewed Interior local pre-push hook without overwriting hooks."""
from __future__ import annotations
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / ".githooks" / "pre-push"


def target_path() -> Path:
    common = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"], cwd=ROOT,
        capture_output=True, text=True, check=True,
        encoding="utf-8", errors="replace",
    ).stdout.strip()
    path = Path(common)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve() / "hooks" / "pre-push"


def install(mode: str) -> dict:
    dest = target_path()
    source_bytes = SRC.read_bytes()
    if dest.is_file() and dest.read_bytes() != source_bytes:
        raise RuntimeError(
            "Existing Git pre-push hook differs. Refusing to overwrite; review and merge hooks manually."
        )
    if mode == "install":
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.is_file():
            shutil.copyfile(SRC, dest)
        dest.chmod(dest.stat().st_mode | 0o111)
    return {
        "ok": True,
        "action": mode,
        "hook_path": str(dest),
        "installed": dest.is_file() and dest.read_bytes() == source_bytes,
        "scope": "Git common directory; shared with worktrees",
        "note": "Local hooks can be bypassed; GitHub server-side ruleset still recommended",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "install"])
    args = parser.parse_args()
    try:
        import json
        print(json.dumps(install(args.command), indent=2))
        return 0
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"HOOK_ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
