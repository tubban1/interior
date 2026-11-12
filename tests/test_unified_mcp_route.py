"""One canonical route; bearer errors may not become anonymous authority."""
from __future__ import annotations
import asyncio
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"cloud"))
import main


class UnifiedMcpRoutingTests(unittest.TestCase):
    def test_both_oauth_resource_discovery_urls(self):
        from fastapi.testclient import TestClient
        from oauth_verifier import OAuthConfig
        config=OAuthConfig(issuer="https://auth.example.test",
                           jwks_url="https://auth.example.test/jwks",
                           audience=main.BASE_URL.rstrip("/")+"/mcp")
        with patch.object(main,"OAUTH_CONFIG",config):
            client=TestClient(main.app)
            for path in ("/.well-known/oauth-protected-resource",
                         "/.well-known/oauth-protected-resource/mcp"):
                result=client.get(path)
                self.assertEqual(result.status_code,200)
                self.assertEqual(result.json()["resource"],config.audience)
                self.assertEqual(result.json()["authorization_servers"],[config.issuer])

    def test_noauth_and_bearer_are_disjoint(self):
        destinations=[]
        async def oauth(scope,receive,send):
            destinations.append("oauth")
        async def anonymous(scope,receive,send):
            destinations.append("anonymous")
        async def empty_receive():
            return {"type":"http.request","body":b"","more_body":False}
        async def empty_send(msg):
            pass
        with patch.object(main,"_oauth_http",oauth),patch.object(main,"_anonymous_http",anonymous):
            for value,expected in (
                (None,"anonymous"),
                (b"Bearer valid-test-placeholder","oauth"),
                (b"Bearer invalid-test-placeholder","oauth"),
                (b"Basic suspicious","oauth"),
                (b"","oauth"),
            ):
                headers=[] if value is None else [(b"authorization",value)]
                asyncio.run(main._unified_mcp_app({
                    "type":"http","path":"/mcp","headers":headers},
                    empty_receive,empty_send))
                self.assertEqual(destinations[-1],expected)
        self.assertNotIn("/anonymous",[r.path for r in main.app.routes])
        self.assertIn("/",[r.path for r in main.app.routes])

if __name__ == "__main__":
    unittest.main()
