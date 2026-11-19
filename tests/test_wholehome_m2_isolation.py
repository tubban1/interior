"""M2 phase 1 isolation: V2 stays under its own paths; V1 never references it.

The project-wide guard ``tests/test_v2_isolation.py`` lives on the unapproved M1
storage branch (PR #163), which M2 must not depend on. This file applies the
same rules to the M2 branch without importing anything from that branch.
"""
from __future__ import annotations

import os
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
V2_ALLOWLIST = ("cloud/wholehome/", "docs/wholehome/", "tests/test_wholehome_", "tests/test_v2_")
V1_FROZEN = ("cloud/anonymous_mcp.py", "cloud/agent_service.py", "cloud/store.py", "cloud/engine.py",
             "cloud/layout_planner.py", "cloud/interior_engine/", "cloud/public/", "cloud/ui/",
             "cloud/migrations/", "docs/contracts/")


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


class NoV1Coupling(unittest.TestCase):
    def test_no_v1_file_references_wholehome(self):
        offenders = []
        for base in ("cloud", "mcp", "web"):
            for path in (ROOT / base).rglob("*"):
                if (path.suffix not in (".py", ".js", ".json", ".html", ".mjs") or "wholehome" in path.parts
                        or "__pycache__" in path.parts or not path.is_file()):
                    continue
                if "wholehome" in path.read_text(encoding="utf-8", errors="ignore"):
                    offenders.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(offenders, [])

    def test_m2_does_not_use_m1_storage(self):
        pat = re.compile(r"^\s*(from|import)\s+[\w.]*(project_store|ops|receipts)\b", re.M)
        hits = [p.name for p in (ROOT / "cloud" / "wholehome").rglob("*.py") if pat.search(p.read_text("utf-8"))]
        self.assertEqual(hits, [])
        self.assertFalse((ROOT / "cloud" / "wholehome" / "project_store.py").exists())


class BranchFreeze(unittest.TestCase):
    def setUp(self):
        branch = os.getenv("GITHUB_HEAD_REF") or _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        if "wholehome" not in branch:
            self.skipTest("freeze applies only to whole-home V2 branches")
        if _git("rev-parse", "--verify", "origin/main").returncode != 0:
            self.skipTest("origin/main not fetched")

    def test_diff_touches_only_v2_paths(self):
        out = _git("diff", "--name-status", "origin/main...HEAD").stdout.splitlines()
        bad = [ln for ln in out if not all(p.startswith(V2_ALLOWLIST) for p in ln.split("\t")[1:])]
        self.assertEqual(bad, [])

    def test_frozen_v1_paths_unchanged(self):
        self.assertEqual(_git("diff", "--name-only", "origin/main...HEAD", "--", *V1_FROZEN).stdout.split(), [])


if __name__ == "__main__":
    unittest.main()
