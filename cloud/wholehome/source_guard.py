"""Transport-attested creation-source quota identity, never a tool argument.

Vercel sets x-vercel-forwarded-for itself. Behind another proxy or when the
identity is missing, whole-home *creation* fails closed; existing projects
remain readable/editable with their project capability.

ChatGPT calls arrive from OpenAI's shared egress IPs, so a per-IP quota would
make every ChatGPT user share ~20 projects per OpenAI IP. When, and only when,
the attested peer address is inside OpenAI's published ChatGPT egress ranges
(``chatgpt_egress.json``, from https://openai.com/chatgpt-connectors.json), the
anonymized ``_meta["openai/subject"]`` of the tools/call is used as the quota
identity. Anywhere else a client-sent subject is ignored, because any caller can
put one in ``_meta``. IPv6 addresses are bucketed by /64, since one host can
rotate freely inside its own /64.
"""
from __future__ import annotations
from contextvars import ContextVar
from functools import lru_cache
import hashlib
import hmac
import ipaddress
import json
import os
import pathlib
import re
from typing import Any

_source_hash: ContextVar[str | None] = ContextVar("wholehome_source_hash", default=None)
_network_hash: ContextVar[str | None] = ContextVar("wholehome_network_hash", default=None)
_EGRESS_FILE = pathlib.Path(__file__).with_name("chatgpt_egress.json")
_SUBJECT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/+=-]{7,255}$")


def _secret() -> bytes | None:
    # A dedicated key keeps quota counts stable across viewer-key rotation;
    # the viewer key remains a domain-separated fallback.
    secret = (os.environ.get("INTERIOR_WHOLEHOME_SOURCE_KEY")
              or os.environ.get("INTERIOR_VIEW_SIGNING_KEY", ""))
    return secret.encode("utf-8") if len(secret) >= 32 else None


def _digest(label: str) -> str | None:
    secret = _secret()
    if secret is None:
        return None
    return hmac.new(secret, ("interior:wholehome:" + label).encode("utf-8"),
                    hashlib.sha256).hexdigest()


def _parse(addr: str):
    try:
        ip = ipaddress.ip_address(addr.strip())
    except (ValueError, AttributeError):
        return None
    if ip.version == 6 and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return ip


@lru_cache(maxsize=1)
def _chatgpt_networks() -> tuple:
    try:
        data = json.loads(_EGRESS_FILE.read_text("utf-8"))
        return tuple(ipaddress.ip_network(p, strict=False) for p in data["prefixes"])
    except (OSError, ValueError, KeyError, TypeError):
        return ()  # fail safe: no subject trust, plain per-address quota


def is_chatgpt_egress(ip) -> bool:
    return any(ip.version == n.version and ip in n for n in _chatgpt_networks())


def _address_label(ip) -> str:
    if ip.version == 6:
        return "source-ip6-64:v2:" + str(ipaddress.ip_network(f"{ip}/64", strict=False))
    return "source-ip4:v2:" + ip.compressed


def _hash_address(addr: str) -> str | None:
    ip = _parse(addr)
    return None if ip is None else _digest(_address_label(ip))


def _network_label(ip) -> str:
    # Independent of the unverified OpenAI subject: different GPT Actions
    # coming through the same egress subnet all count towards this bucket.
    bits = 24 if ip.version == 4 else 64
    return "creation-egress-network:v1:" + str(ipaddress.ip_network(
        f"{ip}/{bits}", strict=False))


def network_from_request(request: Any) -> str | None:
    raw = _peer(request)
    ip = _parse(raw) if raw else None
    return None if ip is None else _digest(_network_label(ip))


def _peer(request: Any) -> str | None:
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
    return raw


def subject_from_body(body: bytes | None) -> str | None:
    """Return the tools/call ``_meta["openai/subject"]`` if well-formed, else None."""
    if not body:
        return None
    try:
        msg = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(msg, dict) or msg.get("method") != "tools/call":
        return None
    params = msg.get("params")
    meta = params.get("_meta") if isinstance(params, dict) else None
    subject = meta.get("openai/subject") if isinstance(meta, dict) else None
    if isinstance(subject, str) and _SUBJECT.fullmatch(subject):
        return subject
    return None


def from_request(request: Any, subject: str | None = None) -> str | None:
    raw = _peer(request)
    ip = _parse(raw) if raw else None
    if ip is None:
        return None
    if subject is not None and is_chatgpt_egress(ip):
        return _digest("chatgpt-subject:v1:" + subject)
    return _digest(_address_label(ip))


def set_from_request(request: Any, body: bytes | None = None):
    # Both identities are bound to the verified HTTP peer (not MCP arguments).
    return (_source_hash.set(from_request(request, subject_from_body(body))),
            _network_hash.set(network_from_request(request)))


def reset(tokens) -> None:
    source_token, network_token = tokens
    _network_hash.reset(network_token)
    _source_hash.reset(source_token)


def current_network() -> str | None:
    return _network_hash.get()


def require_network_for_creation() -> str:
    digest = current_network()
    if digest is None:
        from .furnish import engine
        raise engine.CloudError("SOURCE_UNVERIFIED",
                                "Creation requires an attested egress network")
    return digest


def current() -> str | None:
    return _source_hash.get()


def require_for_creation() -> str:
    digest = current()
    if digest is None:
        from .furnish import engine
        raise engine.CloudError("SOURCE_UNVERIFIED",
                                "Whole-home creation is unavailable until the request source can be verified")
    return digest
