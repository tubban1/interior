"""One project store for Room / Home / House; immutable House revisions.

House geometry is a precise, typed architectural site. All structural edits
are server-side revalidated by the same real-world geometry engine. No
second DB, no client ownership, no fake construction certification.
"""
from __future__ import annotations
import copy
import hashlib
import json
from typing import Any

from .curved_geometry import CurveError
from .house_scene import build as build_scene
from .realworld_profile import SCHEMA as SITE_SCHEMA

SCHEMA = "interior.house.project.v1"


def _sha(value: Any) -> str:
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def pack(site: dict, required_outline_kind: str | None) -> dict:
    if not isinstance(site, dict) or site.get("schema") != SITE_SCHEMA:
        raise CurveError("INVALID_REALWORLD_SITE_SCHEMA", f"expected {SITE_SCHEMA}")
    return {"schema": SCHEMA, "site": copy.deepcopy(site),
            "required_outline_kind": required_outline_kind}


def evaluate(plan: dict) -> dict:
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise CurveError("INVALID_HOUSE_PROJECT", f"expected {SCHEMA}")
    # Fail closed on unknown persisted fields, including any attempt to turn
    # off required outline verification by injecting a third-party key.
    if set(plan) != {"schema", "site", "required_outline_kind"}:
        raise CurveError("INVALID_HOUSE_PROJECT", "House project keys are strictly defined")
    result = build_scene(plan["site"], required_outline_kind=plan["required_outline_kind"])
    # Geometry is fully validated before committing, but GLB-like triangle
    # arrays are a *view*, not durable source. Revisions retain only
    # analytic source, compact metrics and auditable digests; re-mesh on
    # authorized get_scene. Avoid repeatedly storing large mesh JSON in Neon.
    for level in result["levels"]:
        level.pop("mesh", None)
    for connector in result["vertical_connections"]:
        stair = connector.get("stair")
        if isinstance(stair, dict):
            stair.pop("mesh", None)
    digests = {"house:constraints": _sha({
        "required_outline_kind": plan["required_outline_kind"],
        "required_features": plan["site"].get("required_features"),
        "jurisdiction": plan["site"].get("jurisdiction"),
    })}
    for level in plan["site"]["storeys"]:
        digests[level["id"]] = _sha(level)
    for link in plan["site"].get("vertical_connections", []):
        digests["connector:" + link["id"]] = _sha(link)
    result["source_digests"] = digests
    result["fingerprint"] = _sha({k: v for k, v in result.items()
                                 if k not in ("fingerprint", "source_digests")})
    return result


def apply(plan: dict, op: dict) -> tuple[dict, set[str], None]:
    """Precise mutation, with store-level optimistic locking and digest checks.

    All changed levels/connectors must be explicit. The source itself is
    authoritative, not the rendered triangles or any positional guess.
    """
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise CurveError("INVALID_HOUSE_PROJECT", "House project expected")
    if not isinstance(op, dict):
        raise CurveError("INVALID_HOUSE_OPERATION", "operation must be an object")
    kind = op.get("kind")
    if kind not in ("set_house_level", "set_house_connector",
                    "replace_house_site"):
        raise CurveError("INVALID_HOUSE_OPERATION", "Unsupported House operation")
    nxt = copy.deepcopy(plan)
    site = nxt["site"]
    changed: set[str] = set()

    if kind == "set_house_level":
        level_id = op.get("level_id")
        incoming = op.get("level")
        if not isinstance(level_id, str) or not isinstance(incoming, dict) or incoming.get("id") != level_id:
            raise CurveError("INVALID_HOUSE_OPERATION", "Matching level_id and full level are required")
        current = next((l for l in site["storeys"] if l["id"] == level_id), None)
        if current is None:
            raise CurveError("UNKNOWN_HOUSE_LEVEL", "House level not found")
        if (incoming.get("envelope") != current.get("envelope") and
            current["envelope"].get("coordinate_basis") == "user_measured" and
            op.get("confirm_measured_outline_change") is not True):
            raise CurveError("HOUSE_MEASURED_OUTLINE_CONFIRMATION_REQUIRED",
                             "Confirm changing the user-declared measured level boundary")
        site["storeys"] = [copy.deepcopy(incoming) if row["id"] == level_id else row
                           for row in site["storeys"]]
        changed.add(level_id)
    elif kind == "set_house_connector":
        connector_id = op.get("connector_id")
        incoming = op.get("connector")
        if not isinstance(connector_id, str) or not isinstance(incoming, dict) or incoming.get("id") != connector_id:
            raise CurveError("INVALID_HOUSE_OPERATION", "Matching connector ID and connector object required")
        if not any(c["id"] == connector_id for c in site.get("vertical_connections", [])):
            raise CurveError("UNKNOWN_HOUSE_CONNECTOR", "House connector not found")
        site["vertical_connections"] = [
            copy.deepcopy(incoming) if c["id"] == connector_id else c
            for c in site["vertical_connections"]]
        changed.add("connector:" + connector_id)
    else:
        incoming = op.get("site")
        if not isinstance(incoming, dict) or incoming.get("schema") != SITE_SCHEMA:
            raise CurveError("INVALID_HOUSE_OPERATION", "A complete real-world site is required")
        if op.get("confirm_replace_site") is not True:
            raise CurveError("HOUSE_REPLACEMENT_CONFIRMATION_REQUIRED",
                             "Replacing an entire House site requires explicit confirmation")
        nxt["site"] = copy.deepcopy(incoming)
        changed.add("*")

    # Build on every edit, before the store opens its write transaction.
    # Re-check invariant shape required by the initial user: never downgrade it.
    evaluate(nxt)
    return nxt, changed, None
