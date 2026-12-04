"""Whole-home V2 service layer for ChatGPT MCP and a signed 3D Viewer.

Separate from V1 service and database tables. Never use a supplied owner_id
for anonymous MCP requests; project_key is the sole edit authority.
"""
from __future__ import annotations

import re
import hashlib
import anonymous_access
from . import floorplan, project_store, scene, view_access, swing, ops, validator

HANDLE = re.compile(r"^imp_[0-9a-f]{32}$")


def propose(brief: dict) -> dict:
    """Return ranked variants; does not persist or invent site measurements."""
    return floorplan.generate(brief)


def create(brief: dict, title: str = "", rank: int = 1, base_url: str = "",
           retry_token: str | None = None, source_hash: str | None = None,
           network_hash: str | None = None) -> dict:
    proposed = propose(brief)
    if not proposed.get("ok"):
        return {"ok": False, "saved": False, "proposal": proposed}
    rows = proposed["variants"]
    if type(rank) is not int or not 1 <= rank <= len(rows):
        return {"ok": False, "saved": False, "error": {
            "code": "INVALID_VARIANT", "message": "Select an available ranked variant"}}
    chosen = rows[rank - 1]
    swing_check = swing.check(chosen["evaluation"], chosen["plan"])
    if not swing_check["pass"]:
        return {"ok": False, "saved": False, "error": {
            "code": "DOOR_SWING_BLOCKED",
            "message": "The requested layout lacks a collision-free door-leaf swing",
            "doors": [x for x in swing_check["doors"] if not x["pass"]]}}
    # A saved V2 project must keep the physical door-swing gate on every edit.
    save_plan = dict(chosen["plan"])
    save_plan["door_swing_required"] = True
    if retry_token is None:
        stored, key = project_store.create_anonymous(save_plan, title, source_hash=source_hash,
                                                     network_hash=network_hash)
    else:
        # V1's server-derived retry capability is recoverable across instances.
        # Raw nonce is never persisted; only an opaque deterministic receipt ID.
        key = anonymous_access.derive_retry_key(retry_token)
        receipt_id = "h" + hashlib.sha256(
            ("wholehome:create:" + retry_token).encode("utf-8")).hexdigest()
        stored = project_store.create(save_plan, title,
                                      anonymous_key=key,
                                      idempotency_key=receipt_id, source_hash=source_hash,
                                       network_hash=network_hash)
    response = summary(stored, base_url)
    response.update({"project_key": key, "selected_variant": chosen["variant_id"],
                     "alternatives": [{"rank": v["rank"], "variant_id": v["variant_id"],
                                       "template": v["template"], "score": v["score"]["total"]}
                                      for v in rows],
                     "plan_basis": chosen["plan_basis"]})
    return response


def summary(saved: dict, base_url: str = "") -> dict:
    result = saved["result"]
    graph = result["graph"]
    view = view_access.url(saved["project_id"], base_url) if base_url else None
    gaps = [dict(room=r["id"], **g)
            for r in result["rooms"] for g in r["furnishing"].get("asset_gaps", [])]
    swings = swing.check(result, saved["plan"])
    return {"ok": True, "saved": True, "project_id": saved["project_id"],
            "revision": saved["revision"], "expires_at": saved["expires_at"], "viewer_url": view,
            "rooms": [{"id": r["id"], "name": r.get("name"), "function": r.get("function"),
                       "net_area_m2": r["net_area_m2"]} for r in graph["rooms"]],
            "openings": [{"id": o["id"], "type": o["type"], "wall": o["wall"],
                          "width_cm": o["width_cm"]} for o in graph["openings"]],
            "gates": [{"id": g["id"], "pass": g["pass"]} for g in result["gates"]],
            "asset_gaps": gaps, "door_swing": swings}


def read(project_id: str, project_key: str, base_url: str = "") -> dict:
    saved = project_store.get(project_id, anonymous_key=project_key)
    return {"project": summary(saved, base_url), "plan": saved["plan"],
            "evaluation": saved["result"]}


def edit(project_id: str, project_key: str, expected_revision: int,
         operation: dict, retry_token: str | None = None, base_url: str = "", *, owner_id=None) -> dict:
    auth={"owner_id":owner_id} if owner_id is not None else {"anonymous_key":project_key}
    current = project_store.get(project_id, **auth)
    # This independent preflight uses the current revision but never writes;
    # project_store.mutate then re-verifies expected_revision under the row lock.
    # Replayed idempotent edits are handled by project_store itself.
    if current["revision"] == expected_revision:
        candidate, affected, hook = ops.apply(current["plan"], current["result"], operation)
        checked = validator.evaluate(candidate)
        if not checked.get("ok"):
            return {"ok": False, "saved": False, "error": {
                "code": "WHOLEHOME_VALIDATION_FAILED",
                "failed_gates": checked.get("failed_gates", []),
                "errors": checked.get("errors", [])}}
        swings = swing.check(checked, candidate)
        if not swings["pass"]:
            return {"ok": False, "saved": False, "error": {
                "code": "DOOR_SWING_BLOCKED",
                "doors": [x for x in swings["doors"] if not x["pass"]]}}
    saved = project_store.mutate(project_id, operation, expected_revision,
                                 **auth, idempotency_key=retry_token)
    return summary(saved, base_url)


def undo(project_id: str, project_key: str, expected_revision: int,
         retry_token: str | None = None, base_url: str = "") -> dict:
    saved = project_store.undo(project_id, expected_revision,
                               anonymous_key=project_key, idempotency_key=retry_token)
    return summary(saved, base_url)


def remove(project_id: str, project_key: str) -> dict:
    project_store.delete(project_id, anonymous_key=project_key)
    return {"ok": True, "deleted": True}


def private_scene(project_id: str, project_key: str, base_url: str = "") -> dict:
    saved = project_store.get(project_id, anonymous_key=project_key)
    result = scene.project(saved["result"], saved["plan"])
    result["viewer_url"] = view_access.url(project_id, base_url) if base_url else None
    result["revision"] = saved["revision"]
    result["project_id"] = project_id
    result["design_scope"] = ("room" if saved["plan"].get("plan_scope") == "room"
                              else "project" if saved["plan"].get("plan_scope") == "general"
                              else "home")
    result["ok"] = True
    return result


def public_scene(project_id: str, view_token: str) -> dict:
    """Use only after constant-time signed-view verification."""
    if not view_access.authorize(project_id, view_token):
        raise PermissionError("Invalid or expired viewer capability")
    from .furnish import engine
    with project_store.v1_store.db_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT head_revision FROM wholehome_projects WHERE handle=%s AND expires_at>now()",
                    (project_id,))
        row = cur.fetchone()
        if row is None:
            raise PermissionError("Project unavailable")
        stored = project_store._revision(cur, project_id, row["head_revision"])
        if stored is None:
            raise PermissionError("Revision unavailable")
        return scene.project(stored["result"], stored["plan"])
