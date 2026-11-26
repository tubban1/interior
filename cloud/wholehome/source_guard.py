"""Transport-attested creation-source quota identity, never a tool argument.

Vercel sets x-vercel-forwarded-for itself. Behind another proxy or when the
identity is missing, whole-home *creation* fails closed; existing projects
remain readable/editable with their project capability. Vercel/OpenAI shared
egress IPs are not unique per-user identities.
"""
from __future__ import annotations
from contextvars import ContextVar
import hashlib
import hmac
import ipaddress
import os
from typing import Any

_source_hash: ContextVar[str | None] = ContextVar("wholehome_source_hash", default=None)


def _hash_address(addr: str) -> str | None:
    try:
        canonical = ipaddress.ip_address(addr.strip()).compressed
    except (ValueError, AttributeError):
        return None
    secret = os.environ.get("INTERIOR_VIEW_SIGNING_KEY", "")
    if len(secret) < 32:
        return None
    return hmac.new(secret.encode("utf-8"),
                    ("interior:wholehome:source-ip:v1:" + canonical).encode("ascii"),
                    hashlib.sha256).hexdigest()


def from_request(request: Any) -> str | None:
    """Use only headers inserted by a trusted, directly-facing Vercel edge.

    Never trust user-submitted IP fields, X-Real-IP, or upstream proxy chains.
    Local development uses socket peer IP, not a claimed forwarded header.
    """
    if os.environ.get("VERCEL_ENV") in ("production", "preview", "development"):
        raw = request.headers.get("x-vercel-forwarded-for")
    else:
        raw = request.client.host if request.client else None
    if not raw or "," in raw:
        return None
    return _hash_address(raw)


def set_from_request(request: Any):
    return _source_hash.set(from_request(request))


def reset(token) -> None:
    _source_hash.reset(token)


def current() -> str | None:
    return _source_hash.get()


def require_for_creation() -> str:
    digest = current()
    if digest is None:
        from .furnish import engine
        raise engine.CloudError("SOURCE_UNVERIFIED",
                                "Whole-home creation is unavailable until the request source can be verified")
    return digest
