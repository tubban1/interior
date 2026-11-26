"""V1/V2 packaging split (review r1 BLOCKER 2), verified locally.

The REAL deployment check (Vercel file lists for a V1-mechanism deployment and
the V2 preview deployment) uses packaging/verify_bundle.py and needs owner
approval to create the preview project; see docs/wholehome/M1_PROJECT_STORE.md.
"""
from __future__ import annotations

import fnmatch
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

from wholehome.packaging import stage_preview, verify_bundle  # noqa: E402


def v1_upload_set():
    """Git-tracked cloud/ files minus cloud/.vercelignore (anchored-dir rules)."""
    pats = [x.strip() for x in (ROOT / "cloud/.vercelignore").read_text().splitlines()
            if x.strip() and not x.startswith("#")]
    out = []
    for rel in stage_preview.tracked_cloud_files():
        r = rel[len("cloud/"):]
        parts = r.split("/")
        prefixes = ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]
        if not any(fnmatch.fnmatch(c, p.lstrip("/").rstrip("/")) for p in pats for c in prefixes):
            out.append(r)
    return out


class PackagingSplit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="v2stage")
        cls.out = pathlib.Path(cls.tmp.name) / "v2-preview"
        cls.before = subprocess.run(["git", "status", "--porcelain", "cloud/"], cwd=ROOT,
                                    capture_output=True, text=True).stdout
        cls.info = stage_preview.stage(cls.out)
        cls.staged = sorted(p.relative_to(cls.out).as_posix() for p in cls.out.rglob("*") if p.is_file())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_v2_bundle_contains_v2_and_own_config(self):
        self.assertTrue(verify_bundle.check(self.staged, "v2")["ok"])
        self.assertNotIn("/wholehome", (self.out / ".vercelignore").read_text())
        self.assertIn("wholehome.preview_app", (self.out / "main.py").read_text())
        self.assertEqual(json.loads((self.out / "vercel.json").read_text())["framework"], "fastapi")

    def test_integrated_upload_set_contains_v1_and_v2(self):
        files = v1_upload_set()
        self.assertTrue(verify_bundle.check(files, "integrated")["ok"],
                        verify_bundle.check(files, "integrated")["missing"])

    def test_verifier_rejects_crossed_bundles(self):
        self.assertFalse(verify_bundle.check(self.staged, "v1")["ok"])  # V2 bundle is not a valid V1 bundle
        integrated = v1_upload_set()
        self.assertIn("wholehome/project_store.py", integrated)
        self.assertFalse(verify_bundle.check(integrated, "v1")["ok"])

    def test_vercel_tree_format_is_flattened(self):
        tree = [{"name": "src", "type": "directory", "children": [
            {"name": "main.py", "type": "file"},
            {"name": "wholehome", "type": "directory", "children": [{"name": "wallgraph.py", "type": "file"}]}]}]
        self.assertEqual(sorted(verify_bundle.flatten(tree)), ["src/main.py", "src/wholehome/wallgraph.py"])
        self.assertEqual(verify_bundle.check(list(verify_bundle.flatten(tree)), "v1")["v2_files_found"],
                         ["src/wholehome/wallgraph.py"])

    def test_build_info_hashes_every_file(self):
        info = json.loads((self.out / "BUILD_INFO.json").read_text())
        self.assertEqual(info["file_count"], len(self.staged) - 1)
        self.assertRegex(info["source_commit"], r"^[0-9a-f]{40}$")

    def test_staging_never_writes_into_cloud(self):
        after = subprocess.run(["git", "status", "--porcelain", "cloud/"], cwd=ROOT,
                               capture_output=True, text=True).stdout
        self.assertEqual(after, self.before)
        with self.assertRaises(SystemExit):
            stage_preview.stage(ROOT / "cloud" / "x")

    def test_staging_refuses_to_wipe_foreign_directories(self):
        with tempfile.TemporaryDirectory() as d:
            foreign = pathlib.Path(d) / "not-a-build"
            foreign.mkdir()
            (foreign / "keep.txt").write_text("user data")
            with self.assertRaises(SystemExit):
                stage_preview.stage(foreign)
            self.assertEqual((foreign / "keep.txt").read_text(), "user data")
            empty = pathlib.Path(d) / "empty"
            empty.mkdir()
            stage_preview.stage(empty)  # empty dir is fine
            stage_preview.stage(empty)  # and so is re-staging our own output
            self.assertTrue((empty / "BUILD_INFO.json").is_file())

    def test_staged_bundle_serves_only_internal_health(self):
        """Import the STAGED main.py in a clean process: cwd = staged dir, -E ignores PYTHONPATH."""
        probe = (
            "import json,sys\n"
            "from fastapi.testclient import TestClient\n"
            "import main\n"
            "c=TestClient(main.app)\n"
            "b=c.get('/v2/healthz').json()\n"
            "paths=sorted(r.path for r in main.app.routes if hasattr(r,'methods'))\n"
            "print(json.dumps({'ok':b['example_geometry_ok'],'modules':b['modules'],'build':b['build'],"
            "'mcp':c.get('/mcp').status_code,'openapi':c.get('/openapi.json').status_code,'paths':paths,"
            "'wholehome_from':sys.modules['wholehome'].__file__,"
            "'repo_on_path':[p for p in sys.path if p.replace(chr(92),'/').rstrip('/').endswith('/cloud')]}))\n")
        # Keep the OS environment (Windows needs SystemRoot etc. for asyncio/_overlapped,
        # WinError 10106 otherwise); drop only variables that could leak source paths.
        # -E ignores PYTHON* vars and -s the user site; cwd = staged dir is sys.path[0].
        env = {k: v for k, v in os.environ.items()
               if not k.upper().startswith("PYTHON") and k.upper() not in ("VIRTUAL_ENV",)}
        out = subprocess.run([sys.executable, "-E", "-s", "-c", probe], cwd=self.out, capture_output=True, text=True,
                             env=env)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        r = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertTrue(r["ok"])
        self.assertIn("project_store.py", r["modules"])
        self.assertEqual((r["mcp"], r["openapi"], r["paths"]), (404, 404, ["/v2/healthz"]))
        self.assertTrue(r["wholehome_from"].startswith(str(self.out.resolve())) or
                        r["wholehome_from"].startswith(str(self.out)))
        self.assertEqual(r["build"]["source_commit"], self.info["source_commit"])
        self.assertEqual(r["repo_on_path"], [])  # nothing from the repository's cloud/ leaked in
