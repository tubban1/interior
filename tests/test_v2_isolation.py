"""V2 release-boundary guard: V1 functionality survives with the V2 flag OFF.

New MCP tools and viewer routes are explicit opt-in; geometry and persistence
remain in cloud/wholehome. No production deployment is implied by this test.
"""
from __future__ import annotations

import fnmatch
import os
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
V2_ALLOWLIST = (
    "cloud/wholehome/",
    "cloud/.vercelignore",
    "cloud/anonymous_mcp.py",
    "cloud/unified_design.py",
    "cloud/unified_mcp.py",
    "cloud/general_design.py",
    "cloud/main.py",
    "cloud/public/wholehome-viewer.js",
    "cloud/ui/wholehome.html",
    "docs/wholehome/",
    "tests/test_wholehome_",
    "tests/test_v2_",
)
V1_FROZEN = (
    "cloud/agent_service.py", "cloud/store.py", "cloud/engine.py",
    "cloud/layout_planner.py", "cloud/modern_mcp.py", "cloud/view_access.py",
    "cloud/public/viewer.js", "cloud/public/viewer.css", "cloud/ui/viewer.html", "cloud/interior_engine/", "cloud/migrations/", "cloud/vercel.json",
    "cloud/requirements.txt", "docs/contracts/",
)


def _ignore_patterns():
    lines = (ROOT / "cloud" / ".vercelignore").read_text(encoding="utf-8").splitlines()
    return [x.strip() for x in lines if x.strip() and not x.startswith("#")]


def _ignored(rel: str, patterns) -> bool:
    """gitignore-style subset: '/dir' anchors at root and covers everything below."""
    for p in patterns:
        anchored = p.startswith("/")
        pat = p.lstrip("/").rstrip("/")
        parts = rel.split("/")
        prefixes = ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]
        cands = prefixes if anchored else prefixes + parts
        if any(fnmatch.fnmatch(c, pat) for c in cands):
            return True
    return False


def freeze_violations(name_status_lines):
    # every path on the line (old AND new for renames/copies) must be V2-owned
    return [line for line in name_status_lines
            if not all(path.startswith(V2_ALLOWLIST) for path in line.split("\t")[1:])]


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


class BundleExclusion(unittest.TestCase):
    def test_wholehome_bundle_is_not_excluded(self):
        pats = _ignore_patterns()
        required = ["wholehome/wallgraph.py", "wholehome/project_store.py",
                    "wholehome/mcp_tools.py", "public/wholehome-viewer.js"]
        self.assertEqual([x for x in required if _ignored(x, pats)], [])
        for name in ("main.py", "anonymous_mcp.py"):
            body = (ROOT / "cloud" / name).read_text("utf8")
            self.assertIn("INTERIOR_WHOLEHOME_V2_ENABLED", body)

    def test_v1_runtime_files_are_not_excluded(self):
        pats = _ignore_patterns()
        for rel in ("main.py", "anonymous_mcp.py", "engine.py", "store.py", "public/viewer.js",
                    "interior_engine/space/layout.py", "manifest.json"):
            self.assertFalse(_ignored(rel, pats), rel)

    def test_v2_only_exposed_by_explicit_bridge_modules(self):
        # Explicitly reviewed opt-in adapters; keep every other V1 module isolated.
        allowed = {"main.py", "anonymous_mcp.py",
                   "unified_design.py", "unified_mcp.py", "general_design.py"}
        stray = [p.name for p in (ROOT / "cloud").glob("*.py")
                 if p.name not in allowed and
                 "wholehome" in p.read_text(encoding="utf8",errors="ignore")]
        self.assertEqual(stray, [])

    def test_no_v1_file_references_v2(self):
        offenders = []
        for base in ("cloud", "mcp", "web"):
            for path in (ROOT / base).rglob("*"):
                if (path.suffix not in (".py", ".js", ".json", ".html", ".mjs") or "wholehome" in path.parts
                        or "__pycache__" in path.parts):
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                if ("wholehome" in text or "project_store" in text) and                    path.relative_to(ROOT).as_posix() not in (
                       "cloud/main.py", "cloud/anonymous_mcp.py",
                       "cloud/unified_design.py", "cloud/unified_mcp.py",
                       "cloud/general_design.py",
                       "cloud/public/wholehome-viewer.js", "cloud/ui/wholehome.html"):
                    offenders.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(offenders, [])


class BranchFreeze(unittest.TestCase):
    def setUp(self):
        branch = os.getenv("GITHUB_HEAD_REF") or _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        if "wholehome" not in branch:
            self.skipTest("freeze applies only to whole-home V2 branches")
        if _git("rev-parse", "--verify", "origin/main").returncode != 0:
            self.skipTest("origin/main not fetched")

    def test_diff_touches_only_v2_allowlist(self):
        out = _git("diff", "--name-status", "origin/main...HEAD").stdout.splitlines()
        self.assertEqual(freeze_violations(out), [], "V2 branch changed V1 paths")

    def test_frozen_v1_paths_byte_identical(self):
        out = _git("diff", "--name-only", "origin/main...HEAD", "--", *V1_FROZEN).stdout.split()
        self.assertEqual(out, [])


class FreezeRuleItself(unittest.TestCase):
    def test_rule_rejects_v1_changes_and_accepts_v2(self):
        lines = ["M\tcloud/engine.py", "A\tcloud/wholehome/x.py", "M\tcloud/public/viewer.js",
                 "A\ttests/test_wholehome_m1.py", "R100\tcloud/store.py\tcloud/wholehome/store.py",
                 "A\tcloud/project_store.py"]
        self.assertEqual(freeze_violations(lines),
                         ["M\tcloud/engine.py", "M\tcloud/public/viewer.js",
                          "R100\tcloud/store.py\tcloud/wholehome/store.py", "A\tcloud/project_store.py"])

    def test_ignore_rule_does_not_hide_similar_v1_names(self):
        pats = _ignore_patterns()
        self.assertFalse(_ignored("wholehome/project_store.py", pats))
        self.assertFalse(_ignored("public/wholehome_viewer.js", pats))
