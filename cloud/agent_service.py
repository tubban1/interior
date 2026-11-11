"""Interior agent-first v2 public DTOs and deterministic design preparation.

No provider LLM dependency: the calling Agent interprets a user prompt. The
server validates structured intent, space geometry and approved asset IDs.
Raw catalogue/index, solver internals and asset production code stay private.
"""
from __future__ import annotations

import copy
import re
import uuid

import engine

GOALS = {"new_design", "existing_space", "style_transfer", "refine_scene"}
REQUEST_LIMIT = 3000
MAX_MEDIA = 4
MAX_OPERATIONS = 8
_STATUSES = {"ready", "needs_input"}

def _valid_request(value: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= REQUEST_LIMIT:
        raise engine.CloudError("INVALID_REQUEST", "Design description must be 1–3000 characters")
    return value.strip()

def _safe_goal(value: str) -> str:
    if value not in GOALS:
        raise engine.CloudError("INVALID_GOAL", "Choose new_design, existing_space, style_transfer or refine_scene")
    return value

def _format_text(value, max_len=180):
    return str(value or "").strip()[:max_len]

def capabilities() -> dict:
    published = sum(
        bool(a.get("public_url")) and a.get("reviewed") is True
        for a in engine.MANIFEST.get("assets", [])
    )
    return {
        "ok": True,
        "version": "agent-first-v2-preview",
        "mcp_endpoint": "/mcp",
        "tools": ["get_capabilities", "create_design", "get_design", "refine_design", "get_scene"],
        "input_modes": ["text", "structured_space"],
        "photo_upload_available": False,
        "catalog": {"published_approved_assets": published, "furniture_ready": published > 0},
        "notes": "An Agent translates user requests into a structured room and edits. "
                 "Existing photos/blueprints require a future authorized media_ref bridge; "
                 "unreviewed GLBs are never published."
    }

def prepare_design(request: str, goal: str = "new_design", space: dict | None = None,
                   items: list[dict] | None = None, media_refs: list[str] | None = None,
                   allow_empty_room: bool = False):
    request = _valid_request(request)
    goal = _safe_goal(goal)
    if goal == "refine_scene":
        raise engine.CloudError("USE_REFINE_DESIGN", "Existing design revisions must use refine_design")
    if media_refs:
        if not isinstance(media_refs, list) or len(media_refs) > MAX_MEDIA:
            raise engine.CloudError("INVALID_MEDIA", "No more than four media references")
        return {"ok": True, "status": "needs_input",
                "question": "Image ingestion is not enabled in this release. Please describe the room and provide measurements.",
                "reason": "media_upload_not_available"}
    if space is None:
        return {"ok": True, "status": "needs_input",
                "question": "What are the room width and depth (in centimetres), and where are its doors/windows?",
                "reason": "space_measurements_required",
                "required": ["space.shell.type", "space.shell.width", "space.shell.depth"],
                "guidance": "Do not present guessed photo dimensions as measurements."}
    if not isinstance(space, dict):
        raise engine.CloudError("INVALID_SPACE", "Space must be a structured room object")
    if items is None:
        items = []
    if not isinstance(items, list) or len(items) > engine.MAX_SCENE_ITEMS:
        raise engine.CloudError("INVALID_ITEMS", "Invalid furniture items list")
    if not items and not allow_empty_room:
        published = capabilities()["catalog"]["published_approved_assets"]
        return {
            "ok": True, "status": "needs_input",
            "reason": "approved_furniture_unavailable" if not published else "furniture_selection_required",
            "question": ("Approved furniture models are not yet published. An Agent can create "
                         "an empty measured room, but must set allow_empty_room=true explicitly."
                         if not published else
                         "Please select suitable approved furniture; set allow_empty_room=true "
                         "only if the user explicitly wants an empty room."),
            "approved_assets_count": published,
        }
    # The cloud compiler itself checks every selected asset against the
    # exact approved/published tier. No client-supplied GLB URL is accepted.
    content = {
        "version": "1.0",
        "id": "scene_" + uuid.uuid4().hex[:12],
        "space": copy.deepcopy(space),
        "items": copy.deepcopy(items),
        "intent": {"goal": goal, "notes": request},
    }
    compiled = engine.compile_scene(content)
    if not compiled.get("validation", {}).get("ok", False):
        return {"ok": False, "status": "needs_input",
                "reason": "invalid_layout",
                "errors": (compiled.get("validation") or {}).get("errors", [])[:5]}
    return {"ok": True, "status": "ready", "data": content, "compiled": compiled,
            "summary": "Space constraints validated; " + str(len(items)) +
                       " published furniture items selected."}

def render_projection(row: dict) -> dict:
    """Only fields required for viewer, never full DB row or internal manifest."""
    layout = row.get("layout") or {}
    solution = row.get("solution") or {}
    permitted_layout = {
        "outline_cm": copy.deepcopy(layout.get("outline_cm", [])),
        "walls": copy.deepcopy(layout.get("walls", [])),
        "parameters": {
            "ceiling": copy.deepcopy((layout.get("parameters") or {}).get("ceiling", {})),
            "room_function": (layout.get("parameters") or {}).get("room_function", "multi_use"),
        },
    }
    permitted_items = []
    for item in solution.get("items", []):
        permitted_items.append({key: copy.deepcopy(item[key])
            for key in ("id", "family", "form", "asset_id", "glb_url",
                        "position_cm", "rotation_deg", "extent_xy_cm")
            if key in item})
    return {
        "ok": True,
        "handle": row["handle"],
        "version": row["version"],
        "title": _format_text(row.get("title")),
        "expires_at": row["expires_at"],
        "layout": permitted_layout,
        "solution": {"items": permitted_items},
    }

def design_projection(row: dict, viewer_url: str | None = None) -> dict:
    return {
        "ok": True, "design_id": row["handle"], "revision": row["version"],
        "status": "ready",
        "summary": _format_text((row.get("data") or {}).get("intent", {}).get("notes", ""),
                                220),
        "item_count": len(((row.get("solution") or {}).get("items") or [])),
        "expires_at": row["expires_at"], "viewer_url": viewer_url,
    }

def scene_projection(row: dict, viewer_url: str | None = None) -> dict:
    full = render_projection(row)
    return {
        "ok": True, "design_id": row["handle"], "revision": row["version"],
        "status": "ready", "viewer_url": viewer_url,
        "room": {"outline_cm": full["layout"]["outline_cm"],
                 "room_function": full["layout"]["parameters"]["room_function"]},
        # These are PUBLIC placements necessary to reason about the result,
        # not raw solver internals, private catalog scores or full GLB URLs.
        "objects": [{key: item[key] for key in
                     ("id", "family", "form", "asset_id", "position_cm",
                      "rotation_deg", "extent_xy_cm") if key in item}
                    for item in full["solution"]["items"]],
    }

def revision_transform(row: dict, expected_revision: int, instruction: str,
                       operations: list[dict]):
    """Transaction-scope transform; compare the revision INSIDE row-lock."""
    if type(expected_revision) is not int or expected_revision < 1:
        raise engine.CloudError("INVALID_REVISION", "expected_revision must be a positive integer")
    if row["version"] != expected_revision:
        raise engine.CloudError("VERSION_CONFLICT", "Refresh the latest design before modifying it")
    instruction = _valid_request(instruction)
    if not isinstance(operations, list) or not 1 <= len(operations) <= MAX_OPERATIONS:
        raise engine.CloudError("INVALID_OPERATIONS", "1–8 structured operations required")
    data = copy.deepcopy(row["data"])
    if data.get("version") != "1.0":
        raise engine.CloudError("INVALID_SCENE", "Unexpected scene schema version")
    for op in operations:
        if not isinstance(op, dict) or set(op) - {"type", "item_id", "item", "changes", "notes"}:
            raise engine.CloudError("INVALID_OPERATION", "Invalid structured change")
        action = op.get("type")
        if action == "set_intent":
            if set(op) - {"type", "notes"}:
                raise engine.CloudError("INVALID_OPERATION", "set_intent accepts notes only")
            notes = _valid_request(op.get("notes", ""))
            data.setdefault("intent", {})["notes"] = notes
        elif action == "remove":
            iid = engine.safe_id(op.get("item_id"))
            before = len(data["items"])
            data["items"] = [x for x in data["items"] if x["id"] != iid]
            if len(data["items"]) == before:
                raise engine.CloudError("UNKNOWN_ITEM", "Target furniture is not present")
        elif action == "add":
            item = op.get("item")
            if not isinstance(item, dict):
                raise engine.CloudError("INVALID_ITEM", "add requires item")
            iid = engine.safe_id(item.get("id"))
            if any(x["id"] == iid for x in data["items"]):
                raise engine.CloudError("ITEM_EXISTS", "Item ID already exists")
            data["items"].append(copy.deepcopy(item))
        elif action == "edit":
            iid = engine.safe_id(op.get("item_id"))
            target = next((x for x in data["items"] if x["id"] == iid), None)
            if target is None:
                raise engine.CloudError("UNKNOWN_ITEM", "Target furniture is not present")
            changes = op.get("changes")
            if not isinstance(changes, dict) or not changes or set(changes) - {"params", "place", "rotation", "form", "family"}:
                raise engine.CloudError("INVALID_CHANGES", "Only approved item fields may change")
            for key, value in changes.items():
                if key in ("params", "place") and isinstance(value, dict):
                    target.setdefault(key, {}).update(copy.deepcopy(value))
                else:
                    target[key] = copy.deepcopy(value)
        else:
            raise engine.CloudError("INVALID_OPERATION", "Allowed: set_intent, add, edit, remove")
    data["intent"]["notes"] = instruction
    compiled = engine.compile_scene(data)
    if not compiled.get("validation", {}).get("ok", False):
        raise engine.CloudError("INVALID_LAYOUT", "Modified design violates room constraints")
    # Keep all non-target objects stable even if the relation solver would
    # otherwise reposition them; the user asked for an incremental edit.
    touched = {op.get("item_id") for op in operations if op.get("item_id")}
    touched.update(op["item"]["id"] for op in operations
                   if op.get("type") == "add" and isinstance(op.get("item"), dict))
    before = {i["id"]: i for i in (row.get("solution") or {}).get("items", [])}
    after = {i["id"]: i for i in (compiled.get("solution") or {}).get("items", [])}
    for item_id in before.keys() & after.keys():
        if item_id in touched:
            continue
        for field in ("position_cm", "rotation_deg", "params"):
            if before[item_id].get(field) != after[item_id].get(field):
                raise engine.CloudError("UNEXPECTED_ITEM_MOVE",
                                        "Refinement would move an unrelated item")
    return data, compiled, None
