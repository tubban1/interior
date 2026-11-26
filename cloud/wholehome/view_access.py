"""Read-only signed view grants for Whole-home projects.

V1 imd_ signatures cannot authorize imp_ projects: distinct handles and
domain-separated HMAC. The creator project_key is never included in a URL.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import time

_HANDLE = re.compile(r"^imp_[0-9a-f]{32}$")
_TOKEN = re.compile(r"^(\d{10})\.([0-9a-f]{64})$")
MAX_AGE = 30 * 24 * 60 * 60


def _secret() -> bytes:
    value = os.environ.get("INTERIOR_VIEW_SIGNING_KEY", "")
    if len(value) < 32:
        raise RuntimeError("Whole-home viewer signing key is not configured")
    return value.encode("utf-8")


def issue(handle: str, ttl_seconds: int = MAX_AGE, *, now: int | None = None) -> str:
    if not isinstance(handle, str) or not _HANDLE.fullmatch(handle):
        raise ValueError("Invalid whole-home project handle")
    if not 60 <= ttl_seconds <= MAX_AGE:
        raise ValueError("Invalid read-only view TTL")
    expires = int(time.time() if now is None else now) + ttl_seconds
    mac = hmac.new(_secret(), f"{handle}:{expires}:viewer-v2".encode("ascii"),
                   hashlib.sha256).hexdigest()
    return f"{expires}.{mac}"


def authorize(handle: str, token: str | None, *, now: int | None = None) -> bool:
    if not isinstance(handle, str) or not _HANDLE.fullmatch(handle):
        return False
    if not isinstance(token, str):
        return False
    match = _TOKEN.fullmatch(token)
    if not match:
        return False
    expires = int(match.group(1))
    epoch = int(time.time() if now is None else now)
    if expires < epoch or expires > epoch + MAX_AGE:
        return False
    try:
        mac = hmac.new(_secret(), f"{handle}:{expires}:viewer-v2".encode("ascii"),
                       hashlib.sha256).hexdigest()
    except RuntimeError:
        return False
    return hmac.compare_digest(mac, match.group(2))


def url(handle: str, base_url: str) -> str | None:
    try:
        return base_url.rstrip("/") + "/v2/view/" + handle + "#v=" + issue(handle)
    except RuntimeError:
        return None
