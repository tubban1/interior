"""Signed read-only viewer capabilities; never put creator secret into URLs.

The reusable read-only capability lasts up to the 30-day draft retention.
It never grants edit/delete authority and can be used on multiple devices.

The capability is stored in the URL fragment (#v=...), not HTTP paths or query
strings, and the browser passes it in an X-Viewer-Capability request header.
Server signing key must be provided as INTERIOR_VIEW_SIGNING_KEY (>= 32 chars).
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import time

import engine

VIEW_TTL_SECONDS = 30 * 24 * 60 * 60

TOKEN_RE = re.compile(r"^(\d{10})\.([0-9a-f]{64})$")

def _key():
    secret = os.getenv("INTERIOR_VIEW_SIGNING_KEY", "")
    if len(secret) < 32:
        raise engine.CloudError("VIEW_NOT_CONFIGURED", "Read-only viewer is not configured")
    return secret.encode("utf-8")

def issue(handle: str, ttl_seconds: int = VIEW_TTL_SECONDS, *, now: int | None = None) -> str:
    if not isinstance(handle, str) or len(handle) != 36 or not handle.startswith("imd_"):
        raise engine.CloudError("INVALID_HANDLE", "Invalid design ID")
    if not (60 <= ttl_seconds <= VIEW_TTL_SECONDS):
        raise ValueError("Viewer TTL must be 60 seconds to 30 days")
    expires = int(now if now is not None else time.time()) + ttl_seconds
    digest = hmac.new(_key(), f"{handle}:{expires}:viewer-v1".encode("ascii"),
                      hashlib.sha256).hexdigest()
    return f"{expires}.{digest}"

def authorize(handle: str, token: str, *, now: int | None = None) -> bool:
    if not isinstance(token, str) or not TOKEN_RE.fullmatch(token):
        return False
    match = TOKEN_RE.fullmatch(token)
    expires = int(match.group(1))
    now = int(now if now is not None else time.time())
    if expires < now or expires > now + VIEW_TTL_SECONDS:
        return False
    try:
        expected = hmac.new(_key(), f"{handle}:{expires}:viewer-v1".encode("ascii"),
                            hashlib.sha256).hexdigest()
    except engine.CloudError:
        return False
    return hmac.compare_digest(expected, match.group(2))

def url(handle: str, base: str, *, now: int | None = None) -> str | None:
    try:
        return base.rstrip("/") + "/view/" + handle + "#v=" + issue(handle, now=now)
    except engine.CloudError as e:
        if e.code == "VIEW_NOT_CONFIGURED":
            return None
        raise
