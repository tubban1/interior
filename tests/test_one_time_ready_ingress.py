"""Negative authorization tests for temporary exact-SHA operator Blob ingress.

Only valid signed approved binary identities and the one-time capability may
reach the provider. Tests never store a blob and never use live credentials.
"""
import hashlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import main
import one_time_ready_ingress as ingress

SHA_HEADBOARD="72a44161caf3280610f01727ddd277a7d5794276864aeed29af08ffd6951e201"

class ExactIngressTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(main.app,base_url="https://interior.world2.co")
        self.token="authorized-test-"*5
        self.p=patch.object(ingress,"AUTH_SHA",hashlib.sha256(self.token.encode()).hexdigest())
        self.p.start();self.addCleanup(self.p.stop)
        self.valid_headers={"x-interior-stage-capability":self.token,
                            "content-type":"model/gltf-binary"}

    def test_missing_token_denied(self):
        r=self.client.post("/api/internal/stage-ready-20261114/"+SHA_HEADBOARD,
                           content=b"glTF"+b"x"*40,
                           headers={"Content-Type":"model/gltf-binary"})
        self.assertEqual(r.status_code,403)

    def test_non_allowlisted_sha_rejected(self):
        r=self.client.post("/api/internal/stage-ready-20261114/"+"a"*64,
                           content=b"glTF"+b"x"*40,headers=self.valid_headers)
        self.assertEqual(r.status_code,404)

    def test_invalid_size_rejected(self):
        r=self.client.post("/api/internal/stage-ready-20261114/"+SHA_HEADBOARD,
                           content=b"glTF"+b"x"*40,headers=self.valid_headers)
        self.assertEqual(r.status_code,413)

    def test_wrong_content_type_rejected(self):
        r=self.client.post("/api/internal/stage-ready-20261114/"+SHA_HEADBOARD,
                           content=b"glTF"+b"x"*40,
                           headers={**self.valid_headers,"content-type":"text/plain"})
        self.assertEqual(r.status_code,413)

    def test_no_unverified_blob_can_reach_provider(self):
        with patch.object(ingress,"put_blob") as uploader:
            data=(b"glTF"+(2).to_bytes(4,"little")+b"x"*(949428-8))
            self.assertEqual(len(data),949428)
            r=self.client.post("/api/internal/stage-ready-20261114/"+SHA_HEADBOARD,
                               content=data,headers=self.valid_headers)
            self.assertEqual(r.status_code,422)
            uploader.assert_not_called()

if __name__=="__main__":unittest.main()
