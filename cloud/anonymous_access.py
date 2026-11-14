"""Anonymous Interior design capabilities (no identity or OAuth required).

A design key grants read, edit and delete for exactly one draft. Never put keys
in URLs, manifests, logs, telemetry, or publicly rendered metadata.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import secrets

from engine import CloudError

_KEY_RE = re.compile(r"^idk1_[A-Za-z0-9_-]{43}$")
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


def issue_key() -> str:
    """256 bits of unpredictable bearer authority for a single design."""
    return "idk1_" + secrets.token_urlsafe(32)


_RETRY_RE=re.compile(r"^[A-Za-z0-9_-]{32,128}$")

def derive_retry_key(retry_token: str) -> str:
    """Recreate the SAME anonymous capability after a lost tool response.

    Uses client-supplied high entropy plus a domain-separated server secret
    that is ALREADY configured for signed viewer URLs. No plaintext secret is
    saved. Caller must preserve its nonce until creation is acknowledged.
    """
    if not isinstance(retry_token,str) or not _RETRY_RE.fullmatch(retry_token):
        raise CloudError("INVALID_RETRY_TOKEN",
                         "Use a stable 32–128 character random base64url retry_token")
    secret=os.getenv("INTERIOR_ANON_RETRY_SIGNING_KEY") or os.getenv("INTERIOR_VIEW_SIGNING_KEY","")
    if len(secret)<32:
        raise CloudError("RETRY_NOT_CONFIGURED",
                         "Anonymous safe retry is not configured")
    raw=hmac.new(secret.encode("utf-8"),
                 b"interior:anonymous-create-idempotency:v1:"+retry_token.encode("ascii"),
                 hashlib.sha256).digest()
    return "idk1_"+base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def digest(key: str) -> str:
    if not isinstance(key, str) or _KEY_RE.fullmatch(key) is None:
        raise CloudError("DESIGN_ACCESS_DENIED", "Design not found or access denied")
    return hashlib.sha256(key.encode("ascii")).hexdigest()


def digest_for_database(key: str) -> str:
    """Digest candidate to store atomically with the anonymous draft."""
    return digest(key)


def authorize(presented: str, stored_digest: str | None) -> None:
    """Fail closed for null, malformed, revoked or mismatched credentials."""
    if not isinstance(stored_digest, str) or _DIGEST_RE.fullmatch(stored_digest) is None:
        raise CloudError("DESIGN_ACCESS_DENIED", "Design not found or access denied")
    candidate = digest(presented)
    if not hmac.compare_digest(candidate, stored_digest):
        raise CloudError("DESIGN_ACCESS_DENIED", "Design not found or access denied")
