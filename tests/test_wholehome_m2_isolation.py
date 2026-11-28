"""M2 integration isolation contract.

The old M2-only freeze (no project_store, no V1 bridges) is obsolete after
M1+M2+public MCP integration. These tests enforce the unified V2 allowlist
instead of silently skipping the former constraints.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import unittest

from tests.test_v2_isolation import V2_ALLOWLIST, V1_FROZEN, freeze_violations

ROOT = pathlib.Path(__file__).resolve().parents[1]
BRIDGES = {"cloud/main.py", "cloud/anonymous_mcp.py",
           "cloud/unified_design.py", "cloud/unified_mcp.py",
           "cloud/general_design.py",
           "cloud/public/wholehome-viewer.js", "cloud/ui/wholehome.html"}


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


class NoV1Coupling(unittest.TestCase):
    def test_only_declared_v2_bridges_reference_wholehome(self):
        offenders = []
        for base in ("cloud", "mcp", "web"):
            for path in (ROOT / base).rglob("*"):
                if (not path.is_file() or path.suffix not in
                        (".py", ".js", ".json", ".html", ".mjs") or
                        "wholehome" in path.parts or "__pycache__" in path.parts):
                    continue
                relative = path.relative_to(ROOT).as_posix()
                if ("wholehome" in path.read_text(encoding="utf-8", errors="ignore")
                        and relative not in BRIDGES):
                    offenders.append(relative)
        self.assertEqual(offenders, [])

    def test_m1_store_remains_inside_v2_namespace(self):
        self.assertTrue((ROOT / "cloud/wholehome/project_store.py").is_file())
        self.assertTrue((ROOT / "cloud/wholehome/ops.py").is_file())
        self.assertTrue((ROOT / "cloud/wholehome/migrations/v2_001_projects.sql").is_file())


class BranchFreeze(unittest.TestCase):
    def setUp(self):
        branch = os.getenv("GITHUB_HEAD_REF") or _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        if "wholehome" not in branch:
            self.skipTest("whole-home freeze runs only on V2 branches")
        if _git("rev-parse", "--verify", "origin/main").returncode:
            self.skipTest("origin/main must be fetched")

    def test_diff_uses_unified_v2_allowlist(self):
        out = _git("diff", "--name-status", "origin/main...HEAD").stdout.splitlines()
        self.assertEqual(freeze_violations(out), [], "Only explicit V2 files/bridges may change")

    def test_shared_v1_frozen_paths_are_identical(self):
        out = _git("diff", "--name-only", "origin/main...HEAD", "--", *V1_FROZEN).stdout.split()
        self.assertEqual(out, [])


if __name__ == "__main__":
    unittest.main()
