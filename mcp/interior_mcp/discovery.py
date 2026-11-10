"""Deterministic, bounded, lazy discovery over an offline-built catalog index.

This is a pure-Python service primitive: it does not import Blender, render assets,
access the network, or mutate the source index. The cloud/stdio MCP adapter can
expose it once the task22 public tool contract is finalized.
"""
from __future__ import annotations

import base64
import hashlib
import json
from collections import Counter
from typing import Any

DEFAULT_PAGE_SIZE = 12
MAX_PAGE_SIZE = 50
MAX_QUERY_LENGTH = 120
DISCOVERY_VERSION = "1"


class DiscoveryError(ValueError):
    """Client-correctable discovery failure with a stable machine code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def catalog_revision(index: dict[str, Any]) -> str:
    """Content-address the published manifest, not a wall-clock timestamp."""
    return hashlib.sha256(_canonical(index)).hexdigest()[:24]


def _encode_cursor(offset: int, revision: str, filter_hash: str) -> str:
    raw = _canonical({"v": DISCOVERY_VERSION, "o": offset, "r": revision, "f": filter_hash})
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _decode_cursor(cursor: str, revision: str, filter_hash: str) -> int:
    if not isinstance(cursor, str) or not cursor or len(cursor) > 512:
        raise DiscoveryError("INVALID_CURSOR", "Cursor must be a short encoded string")
    try:
        payload = json.loads(base64.b64decode(cursor + "=" * (-len(cursor) % 4), altchars=b"-_", validate=True))
    except (ValueError, TypeError, UnicodeDecodeError) as exc:
        raise DiscoveryError("INVALID_CURSOR", "Malformed discovery cursor") from exc
    if (
        not isinstance(payload, dict)
        or payload.get("v") != DISCOVERY_VERSION
        or payload.get("r") != revision
        or payload.get("f") != filter_hash
        or type(payload.get("o")) is not int
        or not 0 <= payload["o"] <= 1_000_000
    ):
        raise DiscoveryError("STALE_CURSOR", "Manifest or filters changed; start a fresh page")
    return payload["o"]


def browse_catalog_index(
    index: dict[str, Any],
    *,
    view: str = "families",
    family: str | None = None,
    query: str | None = None,
    limit: int = DEFAULT_PAGE_SIZE,
    cursor: str | None = None,
) -> dict[str, Any]:
    """Return compact, deterministic, filterable, paged catalog descriptors.

    view=families returns only families + counts; view=forms returns individual
    families/forms. Full parameter descriptors stay behind get_item_schema.
    Every page is pinned to a manifest revision; a changed manifest invalidates
    existing cursors instead of silently shifting page boundaries.
    """
    if view not in ("families", "forms"):
        raise DiscoveryError("INVALID_VIEW", "Use view=families or view=forms")
    if type(limit) is not int or not 1 <= limit <= MAX_PAGE_SIZE:
        raise DiscoveryError("INVALID_PAGE_SIZE", f"limit must be 1..{MAX_PAGE_SIZE}")
    if query is not None and (not isinstance(query, str) or len(query) > MAX_QUERY_LENGTH):
        raise DiscoveryError("INVALID_QUERY", f"query must be <= {MAX_QUERY_LENGTH} characters")
    if family is not None and (not isinstance(family, str) or len(family) > 100):
        raise DiscoveryError("INVALID_FAMILY", "Invalid family filter")
    if not isinstance(index, dict) or not isinstance(index.get("items"), list):
        raise DiscoveryError("INVALID_MANIFEST", "Catalog index requires an items array")

    all_items = index["items"]
    families = sorted({x["family"] for x in all_items})
    if family is not None and family not in families:
        raise DiscoveryError("UNKNOWN_FAMILY", "Family not found in this catalog revision")
    revision = catalog_revision(index)
    needle = (query or "").strip().replace("_", " ").casefold()
    tokens = needle.split()

    def matches(value: str) -> bool:
        normalized = value.casefold()
        return all(token in normalized for token in tokens)

    if view == "families":
        counts = Counter(x["family"] for x in all_items)
        rows = [
            {"family": name, "forms": counts[name]}
            for name in families
            if (family is None or name == family) and matches(name.replace("_", " "))
        ]
    else:
        rows = []
        for item in sorted(all_items, key=lambda x: (x["family"], x["form"])):
            if family is not None and item["family"] != family:
                continue
            meta = item.get("metadata") or {}
            if not matches(" ".join([
                item["family"].replace("_", " "), item["form"].replace("_", " "),
                str(meta.get("description") or ""),
                " ".join(str(v) for v in meta.get("tags", []) if isinstance(v, str)),
            ])):
                continue
            dims = item.get("dimension_parameters") or {}
            rows.append({
                "family": item["family"],
                "form": item["form"],
                "description": str(meta.get("description") or "")[:120],
                "default_dimensions_cm": {
                    key: dims[key].get("default") for key in sorted(dims)[:5]
                },
            })

    filter_hash = hashlib.sha256(_canonical({"view": view, "family": family, "query": needle})).hexdigest()[:16]
    offset = _decode_cursor(cursor, revision, filter_hash) if cursor else 0
    if offset > len(rows):
        raise DiscoveryError("INVALID_CURSOR", "Cursor is beyond end of filtered catalog")
    page = rows[offset:offset + limit]
    next_offset = offset + len(page)
    return {
        "ok": True,
        "view": view,
        "catalog_revision": revision,
        "total": len(rows),
        "count": len(page),
        "items": page,
        "next_cursor": (
            _encode_cursor(next_offset, revision, filter_hash)
            if next_offset < len(rows) else None
        ),
        "schema_hint": (
            "Call get_item_schema(family, form) for one variant's complete parameter constraints"
            if view == "forms" else "Call browse_catalog_index(view=forms, family=...) for variants"
        ),
    }
