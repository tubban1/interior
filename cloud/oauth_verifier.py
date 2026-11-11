"""OAuth 2.1 MCP Resource Server verifier for third-party OIDC/OAuth issuer.

OAuth token issuance/consent happens at INTERIOR_OAUTH_ISSUER.
This server validates JWTs against an HTTPS JWKS and binds them to an exact
Interior MCP audience. It never trusts user-supplied account IDs or bypasses
audience/scope checks. Configuration is required before production submission.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
import os
from urllib.parse import urlparse

import jwt
from jwt import PyJWKClient, PyJWTError
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from pydantic import AnyHttpUrl


@dataclass(frozen=True)
class OAuthConfig:
    issuer: str
    jwks_url: str
    audience: str
    # Managed Neon Auth currently advertises OIDC scopes, not custom
    # per-tool scopes. A user-approved resource-bound access token can grant
    # the documented full set of Interior design actions, only when the
    # operator explicitly enables the single-resource consent policy.
    full_design_consent: bool = False

    @classmethod
    def from_environment(cls, public_base_url: str) -> "OAuthConfig | None":
        issuer = os.environ.get("INTERIOR_OAUTH_ISSUER", "").strip().rstrip("/")
        jwks = os.environ.get("INTERIOR_OAUTH_JWKS_URL", "").strip()
        audience = os.environ.get("INTERIOR_OAUTH_AUDIENCE", "").strip()
        if not issuer and not jwks and not audience:
            return None
        if not all((issuer, jwks, audience)):
            raise RuntimeError("OAuth issuer, JWKS URL and audience must be configured together")
        for key, url in (("issuer", issuer), ("JWKS URL", jwks), ("audience", audience)):
            parsed = urlparse(url)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
                raise RuntimeError(f"Interior OAuth {key} requires an HTTPS URL without embedded credentials")
        if audience != public_base_url.rstrip("/") + "/mcp":
            raise RuntimeError("OAuth audience must match the exact configured Interior MCP resource")
        # JWKS is operator configuration, never an arbitrary user-provided URL.
        policy = os.environ.get("INTERIOR_OAUTH_RESOURCE_PERMISSION_POLICY", "").strip()
        if policy and policy != "all_design_actions":
            raise RuntimeError("Unsupported OAuth resource permission policy")
        if policy and not urlparse(issuer).hostname.endswith(".neon.tech"):
            raise RuntimeError("Resource-wide Interior consent policy requires managed Neon Auth")
        return cls(issuer=issuer, jwks_url=jwks, audience=audience,
                   full_design_consent=(policy == "all_design_actions"))


class JwtOAuthVerifier:
    """Validates signed access JWTs and maps verified claims to MCP AccessToken."""

    def __init__(self, config: OAuthConfig):
        self.config = config
        self.jwks = PyJWKClient(
            config.jwks_url,
            cache_jwk_set=True,
            lifespan=300,
            timeout=5,
        )

    async def verify_token(self, token: str) -> AccessToken | None:
        if not isinstance(token, str) or not token or len(token) > 10000:
            return None
        try:
            return await asyncio.to_thread(self._verify_sync, token)
        except (PyJWTError, ValueError, TypeError, KeyError, OSError):
            return None

    def _verify_sync(self, token: str) -> AccessToken | None:
        key = self.jwks.get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            key.key,
            # Managed Neon Auth signs resource JWTs with Ed25519 (EdDSA).
            # Never use algorithm choices provided by unverified headers.
            algorithms=["EdDSA", "RS256", "ES256"],
            issuer=self.config.issuer,
            audience=self.config.audience,
            options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            leeway=30,
        )
        subject = claims.get("sub")
        if not isinstance(subject, str) or not 1 <= len(subject) <= 180:
            return None
        scope_value = claims.get("scope", "")
        if isinstance(scope_value, str):
            scopes = list(dict.fromkeys(scope_value.split()))
        else:
            claim_scopes = claims.get("scp", [])
            scopes = claim_scopes if isinstance(claim_scopes, list) else []
        scopes = [s for s in scopes if isinstance(s, str) and len(s) <= 128]
        if self.config.full_design_consent:
            # Neon Managed OAuth Provider currently offers default OIDC
            # scopes only. The authorization page explicitly discloses that
            # approving the protected Interior MCP resource grants the
            # ability to read, create, edit and delete one's designs.
            # The JWT must be a user delegated token, not client_credentials,
            # and must be valid specifically for this exact MCP audience.
            if "openid" not in scopes or not isinstance(claims.get("sub"), str):
                return None
            scopes = [
                "interior:design:read", "interior:design:write",
                "interior:design:delete",
            ]
        client = claims.get("client_id") or claims.get("azp") or "oauth-client"
        if not isinstance(client, str) or len(client) > 180:
            return None
        return AccessToken(
            token=token, client_id=client, scopes=scopes,
            expires_at=int(claims["exp"]), resource=self.config.audience,
            subject=subject,
        )


def mcp_oauth_settings(config: OAuthConfig) -> AuthSettings:
    return AuthSettings(
        issuer_url=AnyHttpUrl(config.issuer),
        resource_server_url=AnyHttpUrl(config.audience),
        validate_token_resource=True,
    )
