"""Submission-contract and OAuth resource-server security regression tests.

No external OAuth provider, DB, Blender, or private user records are touched.
"""
from __future__ import annotations
import asyncio
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from cryptography.hazmat.primitives.asymmetric import rsa, ed25519
import jwt
from mcp.server.auth.provider import AccessToken
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

import main
import auth
from oauth_verifier import OAuthConfig, JwtOAuthVerifier

NAMES = [
    "get_capabilities", "create_design", "get_design", "refine_design",
    "add_furniture", "remove_furniture", "undo_design", "delete_design",
    "get_scene"
]
READ_ONLY = {"get_capabilities", "get_design", "get_scene"}
DESTRUCTIVE = {"refine_design", "remove_furniture", "undo_design", "delete_design"}


class SubmissionContractTests(unittest.TestCase):
    def test_nine_tools_exact_accurate_safety_and_output_schema(self):
        tools = main.mcp._tool_manager.list_tools()
        self.assertEqual([t.name for t in tools], NAMES)
        for t in tools:
            a = t.annotations
            self.assertIs(a.readOnlyHint, t.name in READ_ONLY, t.name)
            self.assertIs(a.destructiveHint, t.name in DESTRUCTIVE, t.name)
            self.assertIs(a.openWorldHint, False, t.name)
            self.assertIs(a.idempotentHint, t.name in READ_ONLY, t.name)
            self.assertGreaterEqual(len(t.description), 45, t.name)
            self.assertTrue(t.fn_metadata.output_schema, t.name)
            props = t.parameters.get("properties", {})
            self.assertFalse(any("secret" in name.lower() or "password" in name.lower()
                                 for name in props), t.name)
            if t.name == "refine_design":
                self.assertIn("operations", props)
            else:
                self.assertNotIn("operations", props, t.name)
            self.assertNotIn("creator_secret", t.fn_metadata.output_schema.get("properties", {}))

    def test_no_identity_or_scope_cannot_read_private_design(self):
        with patch.object(auth, "get_access_token", return_value=None):
            with self.assertRaisesRegex(Exception, "Connect Interior using OAuth"):
                auth.actor(auth.READ)
            result=asyncio.run(main.get_design("imd_"+"a"*32))
            self.assertEqual(result["error"]["code"], "AUTH_REQUIRED")

    def test_scope_enforced_and_verified_subject_returned(self):
        token=AccessToken(token="fake",client_id="test-client",subject="user-1",
                          scopes=[auth.READ])
        with patch.object(auth,"get_access_token",return_value=token):
            self.assertEqual(auth.actor(auth.READ),"user-1")
            with self.assertRaisesRegex(Exception,"does not have permission"):
                auth.actor(auth.WRITE)
            with self.assertRaisesRegex(Exception,"does not have permission"):
                auth.actor(auth.DELETE)

    def test_preview_without_auth_issuer_rejects_private_write(self):
        with patch.object(auth,"get_access_token",return_value=None):
            sample=asyncio.run(main.create_design("Scandinavian living room"))
            self.assertEqual(sample["error"]["code"],"AUTH_REQUIRED")
        # Above test deliberately does not attempt a DB-backed creation:
        # missing dimensions are rejected even before authentication.


class JwtVerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537,key_size=2048)
        cls.public = cls.key.public_key()
        cls.ed_key = ed25519.Ed25519PrivateKey.generate()
        cls.config = OAuthConfig(
            issuer="https://auth.example.test",
            jwks_url="https://auth.example.test/keys",
            audience="https://interior.example.test/mcp",
        )

    def _token(self,**overrides):
        now=datetime.now(timezone.utc)
        claims = {"sub":"user-test","iss":self.config.issuer,"aud":self.config.audience,
                  "iat":int(now.timestamp()),"exp":int((now+timedelta(minutes=10)).timestamp()),
                  "scope":"interior:design:read interior:design:write",
                  "client_id":"chatgpt-test"}
        claims.update(overrides)
        return jwt.encode(claims,self.key,algorithm="RS256",headers={"kid":"test-key"})

    def _verify(self, token):
        verifier=JwtOAuthVerifier(self.config)
        with patch.object(verifier.jwks,"get_signing_key_from_jwt",
                          return_value=SimpleNamespace(key=self.public)):
            return asyncio.run(verifier.verify_token(token))

    def test_valid_signed_token_yields_subject_and_scopes(self):
        result=self._verify(self._token())
        self.assertIsNotNone(result)
        self.assertEqual(result.subject,"user-test")
        self.assertEqual(result.resource,self.config.audience)
        self.assertIn(auth.WRITE,result.scopes)

    def test_wrong_audience_issuer_expiry_or_unsigned_rejected(self):
        self.assertIsNone(self._verify(self._token(aud="https://other.example.test/mcp")))
        self.assertIsNone(self._verify(self._token(iss="https://evil.example.test")))
        self.assertIsNone(self._verify(self._token(exp=1_600_000_000)))
        self.assertIsNone(self._verify("fake.bearer.token"))

    def test_managed_neon_eddsa_resource_token_with_explicit_operator_policy(self):
        config=OAuthConfig(
            issuer="https://preview.neonauth.c-7.eu-central-1.aws.neon.tech/interior/auth",
            jwks_url="https://preview.neonauth.c-7.eu-central-1.aws.neon.tech/jwks.json",
            audience="https://interior.world2.co/mcp",
            full_design_consent=True)
        now=int(datetime.now(timezone.utc).timestamp())
        def token(**claims):
            body={"iss":config.issuer,"aud":[config.audience,config.issuer+"/oauth2/userinfo"],
                  "iat":now,"exp":now+500,"sub":"valid-owner","scope":"openid profile email",
                  "client_id":"consented-client"}
            body.update(claims)
            return jwt.encode(body,self.ed_key,algorithm="EdDSA",headers={"kid":"test-ed"})
        def verify(raw,config=config):
            verifier=JwtOAuthVerifier(config)
            with patch.object(verifier.jwks,"get_signing_key_from_jwt",
                              return_value=SimpleNamespace(key=self.ed_key.public_key())):
                return asyncio.run(verifier.verify_token(raw))
        approved=verify(token())
        self.assertIsNotNone(approved)
        self.assertEqual(approved.subject,"valid-owner")
        self.assertEqual(set(approved.scopes),{auth.READ,auth.WRITE,auth.DELETE})
        self.assertIsNone(verify(token(aud=["https://other.example.com/mcp"])))
        self.assertIsNone(verify(token(iss="https://evil.example.test")))
        self.assertIsNone(verify(token(exp=now-500)))
        self.assertIsNone(verify(token(scope="email profile")))
        wrong_key=ed25519.Ed25519PrivateKey.generate()
        forged=jwt.encode({"iss":config.issuer,"aud":config.audience,"iat":now,
                           "exp":now+500,"sub":"fake","scope":"openid"},
                          wrong_key,algorithm="EdDSA",headers={"kid":"test-ed"})
        self.assertIsNone(verify(forged))
        # OIDC scopes alone MUST NOT grant operations unless the verified
        # operator has explicitly chosen full-resource consent.
        safe=OAuthConfig(config.issuer,config.jwks_url,config.audience)
        unprivileged=verify(token(),safe)
        self.assertIsNotNone(unprivileged)
        self.assertNotIn(auth.WRITE,unprivileged.scopes)

    def test_resource_wide_policy_must_be_explicit_and_neon_only(self):
        env={
            "INTERIOR_OAUTH_ISSUER":"https://preview.neonauth.eu-central-1.aws.neon.tech/interior/auth",
            "INTERIOR_OAUTH_JWKS_URL":"https://preview.neonauth.eu-central-1.aws.neon.tech/jwks.json",
            "INTERIOR_OAUTH_AUDIENCE":"https://interior.world2.co/mcp",
            "INTERIOR_OAUTH_RESOURCE_PERMISSION_POLICY":"all_design_actions"}
        with patch.dict(os.environ,env):
            c=OAuthConfig.from_environment("https://interior.world2.co")
            self.assertTrue(c.full_design_consent)
        env["INTERIOR_OAUTH_ISSUER"]="https://evil.test"
        with patch.dict(os.environ,env):
            with self.assertRaises(RuntimeError):
                OAuthConfig.from_environment("https://interior.world2.co")

    def test_only_complete_operator_https_config_accepted(self):
        env={k:v for k,v in os.environ.items() if k not in
             ("INTERIOR_OAUTH_ISSUER","INTERIOR_OAUTH_JWKS_URL","INTERIOR_OAUTH_AUDIENCE")}
        with patch.dict(os.environ,env,clear=True):
            self.assertIsNone(OAuthConfig.from_environment("https://interior.example.test"))
        with patch.dict(os.environ,{
            "INTERIOR_OAUTH_ISSUER":"http://insecure.test",
            "INTERIOR_OAUTH_JWKS_URL":"http://insecure.test/keys",
            "INTERIOR_OAUTH_AUDIENCE":"https://interior.example.test/mcp",
        }):
            with self.assertRaises(RuntimeError):
                OAuthConfig.from_environment("https://interior.example.test")
        with patch.dict(os.environ,{
            "INTERIOR_OAUTH_ISSUER":self.config.issuer,
            "INTERIOR_OAUTH_JWKS_URL":self.config.jwks_url,
            "INTERIOR_OAUTH_AUDIENCE":"https://wrong.example.test/mcp",
        }):
            with self.assertRaises(RuntimeError):
                OAuthConfig.from_environment("https://interior.example.test")

if __name__=="__main__":
    unittest.main()
