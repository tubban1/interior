"""Fail-closed tests for short-lived, operator-only, exact GLB SHA ingress."""
import hashlib,sys,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock,patch
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import main
import one_time_bulk_stage_20261114 as ingress

class StagingIngressTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(main.app,base_url="https://interior.world2.co")
        self.token="test-only-operator-"*5
        self.secret=patch.object(ingress,"AUTH_SHA",hashlib.sha256(self.token.encode()).hexdigest())
        self.secret.start()
        self.addCleanup(self.secret.stop)
        self.valid={"x-interior-batch-capability":self.token,"content-type":"application/zlib"}
        self.glb=b"glTF"+(2).to_bytes(4,"little")+(512).to_bytes(4,"little")+b"\\x00"*500
        self.digest=hashlib.sha256(self.glb).hexdigest()
        self.allowed=patch.object(ingress,"ALLOWED",{self.digest:{"family":"table","form":"rect","bytes":len(self.glb)}})
        self.allowed.start()
        self.addCleanup(self.allowed.stop)
        self.url="/api/internal/bulk-stage-20261114/"+self.digest

    def test_missing_auth_never_uploads(self):
        with patch.object(ingress,"put_blob",new_callable=AsyncMock) as uploader:
            r=self.client.post(self.url,content=zlib.compress(self.glb),headers={"content-type":"application/zlib"})
            self.assertEqual(r.status_code,403)
            uploader.assert_not_called()

    def test_non_whitelisted_digest(self):
        r=self.client.post("/api/internal/bulk-stage-20261114/"+"a"*64,
                           content=zlib.compress(self.glb),headers=self.valid)
        self.assertEqual(r.status_code,404)

    def test_bad_compression_and_sha_never_upload(self):
        with patch.object(ingress,"put_blob",new_callable=AsyncMock) as uploader:
            r=self.client.post(self.url,content=b"not-valid-zlib"*4,headers=self.valid)
            self.assertEqual(r.status_code,422)
            changed=self.glb[:-2]+b"xy"
            r=self.client.post(self.url,content=zlib.compress(changed),headers=self.valid)
            self.assertEqual(r.status_code,422)
            uploader.assert_not_called()

    def test_valid_signed_glb_uploads_only_exact_path(self):
        public_url=("https://"+ingress.HOST+"/interior/table/rect/1.0.0/"+self.digest+".glb")
        with patch.object(ingress,"put_blob",new_callable=AsyncMock,
                          return_value=SimpleNamespace(url=public_url)) as uploader:
            r=self.client.post(self.url,content=zlib.compress(self.glb),headers=self.valid)
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(r.json()["status"],"staged_not_published")
            self.assertEqual(r.json()["sha256"],self.digest)
            uploader.assert_awaited_once()
            self.assertEqual(uploader.call_args.args[0],"interior/table/rect/1.0.0/"+self.digest+".glb")
            self.assertEqual(uploader.call_args.args[1],self.glb)

    def test_rejects_missing_zlib_content_type(self):
        r=self.client.post(self.url,content=zlib.compress(self.glb),
                           headers={"x-interior-batch-capability":self.token,"content-type":"text/plain"})
        self.assertEqual(r.status_code,415)
if __name__=="__main__":unittest.main()
