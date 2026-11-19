"""Whole-home edit operations: pure plan transforms with a declared scope.

Every operation returns (new_plan, affected_space_ids). The store evaluates the
new plan and then enforces that every space OUTSIDE the affected set compiles
to a byte-identical digest (generalised V1 ``UNEXPECTED_ITEM_MOVE`` guard).
Nothing here touches the database.
"""
from __future__ import annotations

import copy
import hashlib
import json

from .furnish import engine  # V1 CloudError via the same import path

CloudError = engine.CloudError
ALL = "*"
KINDS = ("furnish_space", "set_opening", "remove_opening", "set_space_boundary", "replace_plan")


def _space(plan, sid):
    s = next((x for x in plan.get("spaces", []) if isinstance(x, dict) and x.get("id") == sid), None)
    if s is None:
        raise CloudError("UNKNOWN_SPACE", "Space not found in project", reference=sid)
    return s


def _neighbours(result, sid):
    walls = (result or {}).get("graph", {}).get("walls", [])
    return {x for w in walls if sid in w["spaces"] for x in w["spaces"]}


def _opening_spaces(result, oid):
    for o in (result or {}).get("graph", {}).get("openings", []):
        if o["id"] == oid:
            return set(o["spaces"])
    return set()


def apply(plan: dict, result: dict, op: dict):
    """Return (new_plan, affected, post_hook). post_hook(new_result) -> extra affected ids."""
    if not isinstance(op, dict) or op.get("kind") not in KINDS:
        raise CloudError("INVALID_OPERATION", "kind must be one of " + ",".join(KINDS))
    kind = op["kind"]
    new = copy.deepcopy(plan)
    if kind == "furnish_space":
        s = _space(new, op.get("space_id"))
        fz = op.get("furnish")
        if fz is not None and not (isinstance(fz, dict) and isinstance(fz.get("request"), str)
                                   and 1 <= len(fz["request"]) <= 400):
            raise CloudError("INVALID_OPERATION", "furnish needs a request string (1-400 chars) or null")
        if fz is None:
            s.pop("furnish", None)
        else:
            s["furnish"] = copy.deepcopy(fz)
        return new, {s["id"]}, None
    if kind == "set_opening":
        o = op.get("opening")
        if not isinstance(o, dict) or not isinstance(o.get("id"), str):
            raise CloudError("INVALID_OPERATION", "opening object with id is required")
        rows = [x for x in new.get("openings", []) if x.get("id") != o["id"]]
        rows.append(copy.deepcopy(o))
        new["openings"] = sorted(rows, key=lambda x: str(x.get("id")))
        before = _opening_spaces(result, o["id"])
        return new, before, lambda r: _opening_spaces(r, o["id"])
    if kind == "remove_opening":
        oid = op.get("opening_id")
        if not any(x.get("id") == oid for x in new.get("openings", [])):
            raise CloudError("UNKNOWN_OPENING", "Opening not found in project", reference=oid)
        if oid == new.get("entrance_opening"):
            raise CloudError("ENTRANCE_REQUIRED", "Cannot remove the entrance; set another first")
        new["openings"] = [x for x in new["openings"] if x.get("id") != oid]
        return new, _opening_spaces(result, oid), None
    if kind == "set_space_boundary":
        sid = op.get("space_id")
        s = _space(new, sid)
        s["boundary_cm"] = copy.deepcopy(op.get("boundary_cm"))
        return new, _neighbours(result, sid) | {sid}, lambda r: _neighbours(r, sid)
    # replace_plan: explicit whole-project rewrite, everything may change
    p = op.get("plan")
    if not isinstance(p, dict):
        raise CloudError("INVALID_OPERATION", "replace_plan requires plan")
    return copy.deepcopy(p), {ALL}, None


def space_digests(result: dict) -> dict:
    out = {}
    for room in result.get("rooms", []):
        body = {"v1_space": room["v1_space"], "origin": room["local_origin_cm"],
                "furnishing": room["furnishing"]}
        out[room["id"]] = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False,
                                                    separators=(",", ":")).encode()).hexdigest()
    return out


def scope_violations(before: dict, after: dict, affected: set) -> list[dict]:
    if ALL in affected:
        return []
    bad = []
    for sid in sorted(set(before) | set(after)):
        if sid in affected:
            continue
        if before.get(sid) != after.get(sid):
            bad.append({"space_id": sid, "change": "removed" if sid not in after else
                        "added" if sid not in before else "modified"})
    return bad
