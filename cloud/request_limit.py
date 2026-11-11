"""Bounded per-instance HTTP burst protection with no database dependency.

This guard protects the public MCP handshake when Postgres is temporarily down.
It is NOT a global distributed quota: Vercel Firewall / network edge rate
protection is still required before a large public rollout. Private design
actions remain OAuth-authorized and Postgres-bound.
"""
from __future__ import annotations

import hashlib
import threading
import time

_LOCK = threading.Lock()
_WINDOWS: dict[str, tuple[float, int]] = {}
WINDOW_SECONDS = 60
MAX_BUCKETS = 4096


def allow(ip: str, action: str, limit: int = 30) -> bool:
    if not isinstance(ip, str) or not ip or len(ip) > 128:
        ip = "unknown"
    if not isinstance(action, str) or len(action) > 64:
        action = "request"
    if type(limit) is not int or not 1 <= limit <= 1000:
        return False
    key = hashlib.sha256((action + ":" + ip).encode("utf-8")).hexdigest()
    now = time.monotonic()
    with _LOCK:
        entry = _WINDOWS.get(key)
        if entry is not None and now - entry[0] < WINDOW_SECONDS:
            if entry[1] >= limit:
                return False
            _WINDOWS[key] = (entry[0], entry[1] + 1)
            return True
        if len(_WINDOWS) >= MAX_BUCKETS:
            stale = [k for k, (started, _) in _WINDOWS.items()
                     if now - started >= WINDOW_SECONDS]
            for k in stale:
                del _WINDOWS[k]
            if len(_WINDOWS) >= MAX_BUCKETS:
                oldest = min(_WINDOWS, key=lambda k: _WINDOWS[k][0])
                del _WINDOWS[oldest]
        _WINDOWS[key] = (now, 1)
        return True
