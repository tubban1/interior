"""First-party Interior Account and public plugin listing security checks."""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
import asyncio
import sys
import unittest
import httpx
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import account_portal
import anonymous_access
import main
import store
from engine import CloudError

BASE="https://interior.world2.co"
ORIGIN={"Origin":BASE, "Sec-Fetch-Site":"same-origin"}
TEST_HANDLE="imd_"+"a"*32


class AccountSecurityTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(main.app,base_url=BASE)
        patcher=patch.object(main.request_limit,"allow",return_value=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_domain_challenge_only_uses_real_portal_token(self):
        with patch.dict("os.environ",{"INTERIOR_OPENAI_APPS_CHALLENGE_TOKEN":""}):
            self.assertEqual(self.client.get("/.well-known/openai-apps-challenge").status_code,404)
        with patch.dict("os.environ",{"INTERIOR_OPENAI_APPS_CHALLENGE_TOKEN":"test-token-issued-by-review-portal"}):
            r=self.client.get("/.well-known/openai-apps-challenge")
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.content,b"test-token-issued-by-review-portal")
        with patch.dict("os.environ",{"INTERIOR_OPENAI_APPS_CHALLENGE_TOKEN":"bad value"}):
            self.assertEqual(self.client.get("/.well-known/openai-apps-challenge").status_code,404)

    def test_public_legal_and_support_pages(self):
        for endpoint,word in (("/privacy","Retention"),("/terms","Terms"),
                              ("/support","Support"),("/account","Interior Account")):
            with self.subTest(endpoint=endpoint):
                r=self.client.get(endpoint)
                self.assertEqual(r.status_code,200,r.text[:150])
                self.assertIn(word,r.text)
        self.assertEqual(self.client.get("/auth/login").status_code,404)
        self.assertEqual(self.client.get("/auth/consent").status_code,404)
        self.assertEqual(self.client.get("/.well-known/oauth-protected-resource").status_code,404)
        self.assertEqual(self.client.get("/account/app.js").status_code,200)
        self.assertEqual(self.client.get("/account/style.css").status_code,200)
        self.assertIn('href="/account/style.css"',self.client.get("/account").text)
        self.assertNotIn("<style>",self.client.get("/account").text)

    def test_private_account_api_requires_session(self):
        r=self.client.get("/api/account/session")
        self.assertEqual(r.status_code,200)
        self.assertFalse(r.json()["authenticated"])
        self.assertEqual(self.client.get("/api/account/designs").status_code,401)
        self.assertEqual(self.client.delete("/api/account/designs/"+TEST_HANDLE,headers=ORIGIN).status_code,401)
        self.assertEqual(self.client.post("/api/account/claim",headers=ORIGIN,json={
            "design_id":TEST_HANDLE,"design_key":anonymous_access.issue_key()}).status_code,401)

    def test_cross_site_writes_are_rejected(self):
        body={"email":"someone@example.test","password":"invalid-password"}
        self.assertEqual(self.client.post("/api/account/auth/sign-in",
                         headers={"Origin":"https://evil.example"},json=body).status_code,403)
        self.assertEqual(self.client.post("/api/account/claim",json={}).status_code,403)
        self.assertEqual(self.client.post("/api/account/auth/sign-in",
                         headers={**ORIGIN,"Sec-Fetch-Site":"cross-site"},json=body).status_code,403)
        self.assertEqual(self.client.post("/api/account/auth/unknown",headers=ORIGIN,json=body).status_code,404)

    def test_login_hides_password_and_sets_httponly_first_party_cookie(self):
        async def fake_upstream(_request,_method,_path,_payload=None):
            self.assertEqual(_path,"sign-in/email")
            return httpx.Response(200,json={"user":{"id":"x","email":"some@example.test"},
                "token":"DO_NOT_ECHO"},
                headers={"set-cookie":"better-auth.session_token=abc.123; Domain=neon.tech; Path=/; Secure; HttpOnly"})
        with patch.object(account_portal,"_upstream",fake_upstream):
            r=self.client.post("/api/account/auth/sign-in",headers=ORIGIN,json={
                "email":"some@example.test","password":"invalid-but-unit-test"})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json(),{"ok":True})
        self.assertNotIn("DO_NOT_ECHO",r.text)
        cookie=r.headers.get("set-cookie","")
        self.assertIn("HttpOnly",cookie)
        self.assertIn("Secure",cookie)
        self.assertNotIn("Domain=neon.tech",cookie)

    def test_verified_session_and_private_list_use_server_owned_id(self):
        async def session(_request,_method,_path,_payload=None):
            return httpx.Response(200,json={"session":{"id":"session-no-echo"},
                "user":{"id":"verified-123","email":"user@example.test","name":"QA"}})
        def listing(owner,limit):
            self.assertEqual(owner,"account:verified-123")
            self.assertEqual(limit,12)
            return []
        with patch.object(account_portal,"_upstream",session), \
             patch.object(store,"list_for_owner",side_effect=listing):
            r=self.client.get("/api/account/session",headers={
                "Cookie":"better-auth.session_token=masked-value"})
            self.assertTrue(r.json()["authenticated"])
            self.assertEqual(r.json()["user"]["email"],"user@example.test")
            self.assertNotIn("session-no-echo",r.text)
            r=self.client.get("/api/account/designs",headers={
                "Cookie":"better-auth.session_token=masked-value"})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(r.json()["designs"],[])

    def test_claim_takes_owner_from_verified_session_not_request(self):
        async def valid_user(_request):
            return {"id":"signed-qa-33","email":"qa@example.test","name":"QA"}
        called=[]
        def claim(handle,key,owner):
            called.append((handle,key,owner))
        key=anonymous_access.issue_key()
        with patch.object(account_portal,"verified_user",valid_user),\
             patch.object(account_portal,"claim_design",claim):
            r=self.client.post("/api/account/claim",headers=ORIGIN,json={
                "design_id":TEST_HANDLE,"design_key":key})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(called,[(TEST_HANDLE,key,"account:signed-qa-33")])

    def test_claim_db_lock_denies_wrong_key_and_revokes_correct_key(self):
        valid=anonymous_access.issue_key()
        row={"owner_id":"anonymous:"+anonymous_access.digest(valid)}
        cursor=Mock()
        cursor.execute.side_effect=lambda *args:row.update({"owner_id":"account:qa"}) \
            if args[0].startswith("UPDATE") else None
        conn=Mock()
        @contextmanager
        def db():
            yield conn,cursor
        # Actual helper opens conn and conn.cursor(); adapt the context manager.
        class Conn:
            def cursor(self):
                @contextmanager
                def cm():yield cursor
                return cm()
            def commit(self):pass
        @contextmanager
        def db_real():
            yield Conn()
        with patch.object(store,"db_connection",db_real),\
             patch.object(store,"_lookup_anonymous",return_value=row):
            with self.assertRaises(CloudError):
                account_portal.claim_design(TEST_HANDLE,anonymous_access.issue_key(),"account:qa")
            cursor.execute.assert_not_called()
            account_portal.claim_design(TEST_HANDLE,valid,"account:qa")
            self.assertEqual(row["owner_id"],"account:qa")
            with self.assertRaises(CloudError):
                store._authorize_anonymous(row,valid)

    def test_mcp_does_not_accept_website_or_stale_oauth_auth_headers(self):
        response=self.client.post("/mcp",headers={"Authorization":"Bearer stale-token"})
        self.assertEqual(response.status_code,401)
        self.assertNotIn("www-authenticate",response.headers)
        self.assertNotIn("session",response.text.lower())


if __name__=="__main__":
    unittest.main()
