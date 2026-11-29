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
import math

from .furnish import engine  # V1 CloudError via the same import path

CloudError = engine.CloudError
ALL = "*"
KINDS = ("furnish_space", "move_furniture", "add_furniture", "remove_furniture",
         "update_furniture", "set_room_finishes", "set_opening", "remove_opening",
         "set_space_boundary", "replace_plan")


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
    if kind == "move_furniture":
        sid, iid = op.get("space_id"), op.get("item_id")
        target = op.get("position_floor_cm")
        if (not isinstance(sid, str) or not isinstance(iid, str) or
                not isinstance(target, list) or len(target) != 2 or
                any(type(x) not in (int, float) or not math.isfinite(x)
                    for x in target)):
            raise CloudError("INVALID_FURNITURE_MOVE",
                             "space_id, item_id and finite floor [x,y] in cm are required")
        space = _space(new, sid)
        current = next((r for r in result.get("rooms", []) if r["id"] == sid), None)
        if current is None or not current.get("v1_scene_items"):
            raise CloudError("FURNITURE_EDIT_UNSUPPORTED",
                             "This room has no editable V1 furnishing recipe", reference=sid)
        from .furnish import engine
        rows = copy.deepcopy(current["v1_scene_items"])
        row = next((x for x in rows if x["id"] == iid), None)
        if row is None:
            raise CloudError("UNKNOWN_FURNITURE", "Furniture not found in room", reference=iid)
        asset = engine.find_asset(row["family"], row["form"], row.get("params", {}))
        if asset.get("metadata", {}).get("mount", "floor") != "floor":
            raise CloudError("FURNITURE_EDIT_UNSUPPORTED",
                             "Direct dragging is only permitted for floor-mounted furniture")
        origin = current["local_origin_cm"]
        local = [float(target[0]) - origin[0], float(target[1]) - origin[1]]
        layout = engine.make_space(current["v1_space"])
        zone = next((z for z in layout["zones"] if z["id"] == "zone_01"), None)
        if zone is None:
            raise CloudError("FURNITURE_EDIT_UNSUPPORTED", "Editable floor zone is missing")
        verts = zone["polygon_cm"]
        center = [sum(pt[axis] for pt in verts) / len(verts) for axis in (0, 1)]
        offset = [round(local[i] - center[i], 3) for i in (0, 1)]
        if any(abs(v) > 2000 for v in offset):
            raise CloudError("INVALID_FURNITURE_MOVE", "Requested position is out of bounds")
        row["place"] = {"zone": "zone_01", "at": "editor", "offset_cm": offset}
        original = next((x for x in current["furnishing"].get("items", [])
                         if x["id"] == iid), None)
        if original:
            yaw = float(original.get("rotation_deg", 0))
            if abs(yaw / 90 - round(yaw / 90)) < 1e-5:
                row["rotation"] = {"yaw_quadrant": int(round(yaw / 90)) % 4}
        # Never bypass the V1 compiler: the persisted explicit_items are
        # recompiled on every edit/undo and checked against all G1-G8 gates.
        space["furnish"] = {"request": "Verified furniture layout",
                            "explicit_items": rows}
        return new, {sid}, None
    if kind in ("add_furniture", "remove_furniture", "update_furniture"):
        # All three operations re-use V1's authoritative compiler via
        # furnish(... explicit_items ...). No raw XYZ, unknown asset, new
        # GLB tier or unchecked material is ever persisted.
        sid = op.get("space_id")
        room = _space(new, sid)
        current = next((r for r in result.get("rooms", []) if r["id"] == sid), None)
        if current is None:
            raise CloudError("UNKNOWN_SPACE", "Space not found", reference=sid)
        rows = copy.deepcopy(current.get("v1_scene_items") or [])
        from .furnish import engine
        if kind == "add_furniture":
            item = op.get("item")
            if not isinstance(item, dict) or not item.get("id"):
                raise CloudError("INVALID_FURNITURE", "Specify a published furniture item with an id")
            iid = engine.safe_id(item["id"])
            if any(row["id"] == iid for row in rows):
                raise CloudError("DUPLICATE_ITEM_ID", "Furniture item id already exists", reference=iid)
            engine.reject_coordinates(item)
            rows.append(copy.deepcopy(item))
        else:
            iid = engine.safe_id(op.get("item_id"))
            existing = next((row for row in rows if row["id"] == iid), None)
            if existing is None:
                raise CloudError("UNKNOWN_FURNITURE", "Furniture item not found", reference=iid)
            if kind == "remove_furniture":
                dependents = sorted(row["id"] for row in rows
                                    if row["id"] != iid and
                                    isinstance(row.get("place"), dict) and
                                    row["place"].get("relative_to") == iid)
                if dependents:
                    raise CloudError("FURNITURE_HAS_DEPENDENTS",
                                     "Re-anchor dependent furniture before deleting its host",
                                     reference=dependents)
                rows = [row for row in rows if row["id"] != iid]
            else:
                changes = op.get("changes")
                if (not isinstance(changes, dict) or not changes or
                        set(changes) - {"appearance", "params"}):
                    raise CloudError("INVALID_FURNITURE_UPDATE",
                                     "Only reviewed appearance/params may change")
                for key, value in changes.items():
                    existing[key] = copy.deepcopy(value)
        if rows:
            if len(rows) > 30:
                raise CloudError("TOO_MANY_ITEMS", "At most 30 items per room")
            room["furnish"] = {"request": "Verified unified editor update",
                               "explicit_items": rows}
        else:
            room.pop("furnish", None)
            if new.get("plan_scope") == "room":
                new["allow_empty_room"] = True
        return new, {sid}, None
    if kind == "set_room_finishes":
        sid = op.get("space_id")
        _space(new, sid)
        # Validate against the same established V1 finish/material allowlist;
        # the result is revalidated and versioned by the V2 project store.
        import room_styling
        from . import wallgraph
        surfaces = copy.deepcopy(wallgraph.DEFAULT_SURFACES)
        old = (new.get("room_finishes") or {}).get(sid)
        if old is not None:
            room_styling.apply_finishes({"surfaces": surfaces}, old)
        room_styling.apply_finishes({"surfaces": surfaces}, op.get("finishes"))
        new.setdefault("room_finishes", {})[sid] = surfaces
        return new, {sid}, None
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
    old_scope = plan.get("plan_scope", "dwelling")
    new_scope = p.get("plan_scope", "dwelling")
    if old_scope != new_scope and not (
            old_scope == "room" and new_scope == "dwelling" and
            op.get("confirm_scope_upgrade") is True):
        raise CloudError("SCOPE_CHANGE_REQUIRES_CONFIRMATION",
                         "Only an explicitly confirmed single-room-to-home upgrade is allowed")
    if (plan.get("site_outline_cm") is not None and
            p.get("site_outline_cm") != plan["site_outline_cm"] and
            op.get("confirm_site_outline_change") is not True):
        raise CloudError("SITE_OUTLINE_CHANGE_REQUIRES_CONFIRMATION",
                         "A measured site must not be replaced or dropped without explicit confirmation")
    return copy.deepcopy(p), {ALL}, None


def space_digests(result: dict) -> dict:
    # House has independently versioned storeys and cross-storey connector
    # digests; never reinterpret these as residential V1 room furniture.
    if result.get("schema")=="interior.house.validation.v1":
        return dict(result["level_digests"])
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
