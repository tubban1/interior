"""Minimal, safe user-visible OAuth pages are served without local passwords."""
from __future__ import annotations
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"cloud"))
import main

class AuthPagesTests(unittest.TestCase):
    def test_pages_render_and_do_not_leak_credentials(self):
        app=TestClient(main.app,base_url="https://interior.world2.co")
        for uri,marker in (("/auth/login","Sign in"),("/auth/consent","Authorize")):
            r=app.get(uri,params={"oauth_query":"fake-signed-input","client_id":"test-agent"})
            self.assertEqual(r.status_code,200)
            self.assertIn(marker,r.text)
            self.assertNotIn("fake-signed-input",r.text)
            self.assertEqual(r.headers.get("referrer-policy"),"no-referrer")
            self.assertIn("frame-ancestors 'none'",r.headers.get("content-security-policy",""))
        for uri in ("/auth/client.js","/auth/style.css"):
            r=app.get(uri)
            self.assertEqual(r.status_code,200,(uri,r.text[:250]))
        script=app.get("/auth/client.js").text
        self.assertIn("oauth_query",script)
        self.assertIn('params.has("sig")',script)
        self.assertIn("location.search.slice(1)",script)
        self.assertIn("oauth2/consent",script)
        self.assertNotIn("creator_secret",script)

    def test_auth_provider_configuration_only_valid_neon_https(self):
        app=TestClient(main.app,base_url="https://interior.world2.co")
        with patch.dict("os.environ",{"INTERIOR_NEON_AUTH_BASE_URL":"http://bad.example.test/auth"}):
            self.assertEqual(app.get("/auth/config").status_code,503)
        with patch.dict("os.environ",{"INTERIOR_NEON_AUTH_BASE_URL":"https://preview.neonauth.eu-central-1.aws.neon.tech/interior/auth"}):
            r=app.get("/auth/config")
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["base_url"],"https://preview.neonauth.eu-central-1.aws.neon.tech/interior/auth")
            self.assertEqual(r.headers["cache-control"],"no-store")
if __name__=="__main__":unittest.main()
