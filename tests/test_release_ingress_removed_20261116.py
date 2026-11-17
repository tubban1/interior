"""The 2026-11-16 exact-SHA release ingress was closed (authenticated replay -> HTTP 410) and is
now removed. These tests keep it removed: no upload route, no old batch writer in the app, no
allowlist shipped, and the internal path cannot accept a body."""
import sys, unittest
from pathlib import Path
from fastapi.testclient import TestClient
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
import main

BASE = "/api/internal/release-ingress-20261116/"


class ReleaseIngressRemovedTests(unittest.TestCase):
    def test_no_ingress_route_registered(self):
        paths = {getattr(r, "path", "") for r in main.app.routes}
        self.assertFalse(any("release-ingress-20261116" in p or "bulk-stage" in p for p in paths), paths)

    def test_upload_and_close_paths_do_not_accept(self):
        c = TestClient(main.app, base_url="https://interior.world2.co")
        for url in (BASE + "a" * 64, BASE + "close"):
            r = c.post(url, content=b"x" * 64, headers={"content-type": "application/zlib",
                                                       "x-interior-batch-capability": "x" * 64})
            self.assertIn(r.status_code, (404, 405), url)

    def test_ingress_sources_and_blob_writer_are_gone(self):
        self.assertFalse((ROOT / "cloud/release_ingress_20261116.py").exists())
        self.assertFalse((ROOT / "cloud/_release_ingress_allowlist_20261116.json").exists())
        req = (ROOT / "cloud/requirements.txt").read_text(encoding="utf-8")
        # Issue120 explicitly authorizes a distinct twelve-SHA batch. The old
        # batch must stay absent; only the separately tested new module may write.
        authorized = ROOT / "cloud/release_ingress_20261117.py"
        if authorized.exists():
            self.assertIn("vercel-blob==0.6.0", req)
        else:
            self.assertNotIn("vercel-blob", req)
        for p in (ROOT / "cloud").glob("*.py"):
            if p.name != "release_ingress_20261117.py":
                self.assertNotIn("put_blob", p.read_text(encoding="utf-8"), p.name)


if __name__ == "__main__":
    unittest.main()
