"""Fail-closed tests for the short-lived, operator-only, exact GLB SHA ingress."""
import hashlib, sys, unittest, zlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))
import main
import release_ingress_20261116 as ingress

BASE = "/api/internal/release-ingress-20261116/"


class ReleaseIngressTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app, base_url="https://interior.world2.co")
        p = patch.object(ingress, "DEADLINE", datetime.now(timezone.utc)+timedelta(hours=1)); p.start(); self.addCleanup(p.stop)
        p = patch.object(ingress, "is_closed", new_callable=AsyncMock, return_value=False); self.closed=p.start(); self.addCleanup(p.stop)
        self.token = "test-only-operator-" * 5
        p = patch.object(ingress, "AUTH_SHA", hashlib.sha256(self.token.encode()).hexdigest()); p.start(); self.addCleanup(p.stop)
        self.valid = {"x-interior-batch-capability": self.token, "content-type": "application/zlib"}
        self.glb = b"glTF" + (2).to_bytes(4, "little") + (512).to_bytes(4, "little") + b"\x00" * 500
        self.digest = hashlib.sha256(self.glb).hexdigest()
        p = patch.object(ingress, "ALLOWED", {self.digest: {"family": "table", "form": "rect", "bytes": len(self.glb), "version":"1.0.0"}})
        p.start(); self.addCleanup(p.stop)
        self.url = BASE + self.digest

    def test_shipped_allowlist_entries_are_exact(self):
        import json
        data = json.loads((ROOT / "cloud/_release_ingress_allowlist_20261116.json").read_text())
        self.assertEqual(len(data), 12)
        self.assertEqual(len({(v["family"],v["form"]) for v in data.values()}),12)
        for d, v in data.items():
            self.assertRegex(d, r"^[0-9a-f]{64}$")
            self.assertRegex(v["family"], r"^[a-z][a-z0-9_]+$"); self.assertRegex(v["form"], r"^[A-Za-z][A-Za-z0-9_]+$")
            self.assertGreater(int(v["bytes"]), 12)

    def test_placeholder_capability_never_authorizes(self):
        self.assertNotEqual(ingress.AUTH_SHA, hashlib.sha256(b"").hexdigest())

    def test_missing_auth_never_uploads(self):
        with patch.object(ingress, "put_blob", new_callable=AsyncMock) as up:
            r = self.client.post(self.url, content=zlib.compress(self.glb), headers={"content-type": "application/zlib"})
            self.assertEqual(r.status_code, 403); up.assert_not_called()

    def test_non_allowlisted_digest(self):
        r = self.client.post(BASE + "a" * 64, content=zlib.compress(self.glb), headers=self.valid)
        self.assertEqual(r.status_code, 404)

    def test_bad_compression_and_sha_never_upload(self):
        with patch.object(ingress, "put_blob", new_callable=AsyncMock) as up:
            r = self.client.post(self.url, content=b"not-valid-zlib" * 4, headers=self.valid)
            self.assertEqual(r.status_code, 422)
            r = self.client.post(self.url, content=zlib.compress(self.glb[:-2] + b"xy"), headers=self.valid)
            self.assertEqual(r.status_code, 422); up.assert_not_called()

    def test_valid_glb_uploads_only_exact_immutable_path(self):
        url = "https://" + ingress.HOST + "/interior/table/rect/1.0.0/" + self.digest + ".glb"
        with patch.object(ingress, "put_blob", new_callable=AsyncMock, return_value=SimpleNamespace(url=url)) as up:
            r = self.client.post(self.url, content=zlib.compress(self.glb), headers=self.valid)
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["status"], "staged_not_published")
            self.assertEqual(up.call_args.args[0], "interior/table/rect/1.0.0/" + self.digest + ".glb")
            self.assertEqual(up.call_args.args[1], self.glb)
            self.assertIs(up.call_args.kwargs["allow_overwrite"], False)

    def test_rejects_wrong_content_type(self):
        r = self.client.post(self.url, content=zlib.compress(self.glb),
                             headers={"x-interior-batch-capability": self.token, "content-type": "text/plain"})
        self.assertEqual(r.status_code, 415)

    def test_expired_and_disabled_never_upload(self):
        for name,value in [("AUTH_SHA", ""),("AUTH_SHA", "0"*64),("DEADLINE",datetime(2000,1,1,tzinfo=timezone.utc))]:
            with patch.object(ingress,name,value),patch.object(ingress,"put_blob",new_callable=AsyncMock) as up:
                self.assertEqual(self.client.post(self.url,content=zlib.compress(self.glb),headers=self.valid).status_code,403)
                up.assert_not_called()

    def test_closed_batch_and_state_error_fail_closed(self):
        with patch.object(ingress,"put_blob",new_callable=AsyncMock) as up:
            self.closed.return_value=True
            self.assertEqual(self.client.post(self.url,content=zlib.compress(self.glb),headers=self.valid).status_code,410)
            self.closed.side_effect=RuntimeError("unavailable")
            self.assertEqual(self.client.post(self.url,content=zlib.compress(self.glb),headers=self.valid).status_code,503)
            up.assert_not_called()

    def test_compression_bomb_and_trailing_stream_never_upload(self):
        with patch.object(ingress,"put_blob",new_callable=AsyncMock) as up:
            for body in [zlib.compress(b'x'*1000000),zlib.compress(self.glb)+b'extra',zlib.compress(self.glb)+zlib.compress(self.glb)]:
                self.assertEqual(self.client.post(self.url,content=body,headers=self.valid).status_code,422)
            up.assert_not_called()

    def test_stream_limit_and_bad_length(self):
        with patch.object(ingress,"put_blob",new_callable=AsyncMock) as up:
            for length,body in [('invalid',b'x'*20),('4200001',b'x'*20),('12',zlib.compress(self.glb))]:
                self.assertEqual(self.client.post(self.url,content=body,headers={**self.valid,'content-length':length}).status_code,413)
            up.assert_not_called()

    def test_allowlist_cannot_inject_path(self):
        with patch.dict(ingress.ALLOWED,{self.digest:{'family':'../other','form':'rect','bytes':512,'version':'1.0.0'}}),patch.object(ingress,'put_blob',new_callable=AsyncMock) as up:
            self.assertEqual(self.client.post(self.url,content=zlib.compress(self.glb),headers=self.valid).status_code,404)
            up.assert_not_called()

    def test_storage_overwrite_failure_not_reported_success(self):
        with patch.object(ingress,'put_blob',new_callable=AsyncMock,side_effect=RuntimeError('exists')):
            self.assertEqual(self.client.post(self.url,content=zlib.compress(self.glb),headers=self.valid).status_code,503)

    def test_close_persists_immutable_revocation(self):
        self.closed.side_effect=[False,True]
        url='https://'+ingress.HOST+'/'+ingress.CLOSE_KEY
        with patch.object(ingress,'put_blob',new_callable=AsyncMock,return_value=SimpleNamespace(url=url)) as up:
            r=self.client.post(BASE+'close',headers=self.valid)
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(up.call_args.args[0],ingress.CLOSE_KEY)
            self.assertIs(up.call_args.kwargs['allow_overwrite'],False)
        self.closed.side_effect=None;self.closed.return_value=True
        with patch.object(ingress,'put_blob',new_callable=AsyncMock) as up:
            self.assertEqual(self.client.post(BASE+'close',headers=self.valid).status_code,200)
            up.assert_not_called()


if __name__ == "__main__":
    unittest.main()
