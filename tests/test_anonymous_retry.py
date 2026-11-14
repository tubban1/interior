from __future__ import annotations
import copy,hashlib,os,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"cloud"))
import anonymous_access,store,engine

class AnonymousRetryTests(unittest.TestCase):
    def test_deterministic_recovery_and_tenant_isolation(self):
        with patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":
              "audit-signing-key-at-least-thirty-two-characters"}):
            a=anonymous_access.derive_retry_key("A"*43)
            b=anonymous_access.derive_retry_key("A"*43)
            c=anonymous_access.derive_retry_key("B"*43)
            self.assertEqual(a,b)
            self.assertNotEqual(a,c)
            self.assertTrue(a.startswith("idk1_"))
            self.assertEqual(len(a),48)
            self.assertNotEqual(anonymous_access.digest(a),anonymous_access.digest(c))
        for value in ("short","a"*20,"bad:token"," "):
            with self.assertRaises(engine.CloudError):
                anonymous_access.derive_retry_key(value)

    def test_store_redrives_original_design_and_checks_request_fingerprint(self):
        data={"id":"room-one","space":{"id":"unstable"}}
        compiled={"layout":{},"solution":{}}
        kwargs={"retry_token":"Z"*43,"request_fingerprint":"e"*64}
        saved={}
        def fake_create(owner,data,compiled,title,idempotency_key=None,request_fingerprint=None):
            if idempotency_key in saved:
                self.assertEqual(saved[idempotency_key][2],request_fingerprint)
                return saved[idempotency_key][0]
            row={"handle":"imd_"+"c"*32,"version":1}
            saved[idempotency_key]=(row,owner,request_fingerprint)
            return row
        with patch.dict(os.environ,{"INTERIOR_VIEW_SIGNING_KEY":
              "audit-signing-key-at-least-thirty-two-characters"}):
            with patch.object(store,"create",side_effect=fake_create):
                first,k1=store.create_anonymous(data,compiled,**kwargs)
                repeated,k2=store.create_anonymous(data,compiled,**kwargs)
                self.assertEqual(first,repeated)
                self.assertEqual(k1,k2)
                self.assertEqual(len(saved),1)
                self.assertNotIn(k1,str(saved))
                self.assertTrue(next(iter(saved)).startswith("a"))

if __name__=="__main__":unittest.main()
