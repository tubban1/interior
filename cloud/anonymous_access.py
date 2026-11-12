"""Anonymous Interior design capabilities (no identity or OAuth required).

A design key grants read, edit and delete for exactly one draft. Never put keys
in URLs, manifests, logs, telemetry, or publicly rendered metadata.
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets

from engine import CloudError

_KEY_RE = re.compile(r"^idk1_[A-Za-z0-9_-]{43}$")
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


def issue_key() -> str:
    """256 bits of unpredictable bearer authority for a single design."""
    return "idk1_" + secrets.token_urlsafe(32)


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
