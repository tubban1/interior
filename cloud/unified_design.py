"""Unified Interior design service: a room is one Space in a Project.

New designs are stored exclusively in wholehome_projects/project_revisions.
The legacy V1 drafts store is NOT used for this API. External door/window
positions are never inferred, and room dimensions are clear INTERNAL cm.
This module does not make national building-code compliance claims.
"""
from __future__ import annotations

import hashlib
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

import anonymous_access
import general_design
from wholehome import floorplan, integration, project_store, validator, house_scene, house_project
from wholehome.input_contract import WholeHomeBrief, as_dict
from wholehome.wallgraph import SCHEMA as FLOOR_SCHEMA


class RoomBrief(BaseModel):
    model_config = ConfigDict(extra="forbid")
    room_function: Literal["living", "dining", "bedroom", "study", "multi_use"]
    clear_width_cm: float = Field(ge=150, le=4000)
    clear_depth_cm: float = Field(ge=150, le=4000)
    ceiling_height_cm: float = Field(default=270, ge=210, le=550)
    # A DESIGN ASSUMPTION, not an asserted existing structural measurement.
    assumed_wall_thickness_cm: float = Field(default=20, ge=5, le=60)
    furnish_request: str | None = Field(default=None, min_length=1, max_length=400)
    allow_empty_room: bool = False
    finishes: dict | None = Field(default=None,
        description="Optional validated floor/wall/ceiling color and material choices")

    @model_validator(mode="after")
    def require_intent(self):
        if self.furnish_request is None and not self.allow_empty_room:
            raise ValueError("Provide furnish_request or explicitly request an empty room")
        return self


class UnifiedDesignBrief(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_: Literal["interior.design.brief.v1"] = Field(alias="schema")
    scope: Literal["room", "home", "project", "house"]
    design_domain: str = Field(default="residential", min_length=1, max_length=80)
    room: RoomBrief | None = None
    home: WholeHomeBrief | None = None
    project: general_design.GeneralProgram | None = None
    house: dict | None = Field(default=None, description=(
        "Typed interior.realworld.site.v1 architectural floors, voids and "
        "vertical connection geometry. Full-house preview is read-only until "
        "true 3D stairs, fixtures, saves and building-code review exist."))
    # Explicit evidence of a mandatory unsupported shape must not disappear.
    required_outline_kind: Literal["rectilinear", "ellipse", "elliptical", "circle",
                                   "circular", "curved", "semicircular"] | None = Field(
        default=None,
        description="Mandatory original user-requested outer shape. Preserve 椭圆形 as elliptical; never silently substitute rectangle.")

    @model_validator(mode="after")
    def exclusive_scope(self):
        options = {"room": self.room, "home": self.home, "project": self.project,
                   "house": self.house}
        if options[self.scope] is None or sum(x is not None for x in options.values()) != 1:
            raise ValueError("Provide exactly one brief matching scope: room, home, project, or house")
        if (self.scope == "home" and self.required_outline_kind is not None and
                self.home.required_outline_kind is not None and
                self.required_outline_kind != self.home.required_outline_kind):
            raise ValueError("Conflicting mandatory outer shapes: never drop a user-required ellipse")
        return self


def _parsed(value: dict | UnifiedDesignBrief) -> UnifiedDesignBrief:
    return value if isinstance(value, UnifiedDesignBrief) else UnifiedDesignBrief.model_validate(value)


def _room_plan(room: RoomBrief) -> dict:
    """One Space / one WallGraph / zero invented doors, net dimensions preserved."""
    t = room.assumed_wall_thickness_cm
    width = room.clear_width_cm + t
    depth = room.clear_depth_cm + t
    space = {
        "id": "room_01", "name": room.room_function.replace("_", " ").title(),
        "function": room.room_function,
        "boundary_cm": [[0.0, 0.0], [width, 0.0], [width, depth], [0.0, depth]],
    }
    if room.furnish_request:
        space["furnish"] = {"request": room.furnish_request}
    plan = {
        "schema": FLOOR_SCHEMA,
        "id": "unified_room_01",
        "plan_scope": "room",
        "plan_basis": "measured_clear_internal",
        "room_dimensions_basis": "clear_internal_cm",
        "wall_thickness_assumed": True,
        "allow_empty_room": room.allow_empty_room,
        "wall_thickness_cm": {"exterior": t, "interior": t},
        "ceiling_height_cm": room.ceiling_height_cm,
        "spaces": [space],
        "openings": [],  # no invented entrances or windows
    }
    if room.finishes is not None:
        plan["room_finishes"] = {"room_01": room.finishes}
    return plan


def _shape_error(brief: UnifiedDesignBrief) -> dict | None:
    # The current whole-home generator assumes residential entry/living-room
    # typology. It cannot faithfully invent offices, restaurant kitchens or
    # commercial egress by renaming those rooms.
    if brief.scope == "home" and brief.design_domain != "residential":
        return {
            "ok": False, "saved": False, "status": "unsupported",
            "error": {
                "code": "NONRESIDENTIAL_MULTIZONE_UNSUPPORTED",
                "message": "Multi-room commercial/mixed-use planning requires a dedicated constraint model; no residential substitute was created",
            },
        }
    required = (brief.required_outline_kind or
                (brief.home.required_outline_kind if brief.scope == "home" else None))
    if brief.scope == "house":
        # A real multi-storey geometry kernel checks every actual storey;
        # don't use the old rectangular-template rejection for House.
        return None
    if required in ("ellipse", "elliptical", "circle", "circular",
                    "curved", "semicircular"):
        return {
            "ok": False, "saved": False, "status": "unsupported",
            "error": {
                "code": "CURVED_OUTLINE_UNSUPPORTED",
                "message": "A mandatory elliptical/circular/curved outer outline cannot currently be modeled faithfully; no rectangular substitute will be created",
                "required_outline_kind": required,
                "substitution_requires_explicit_user_consent": True,
            },
        }
    return None


def plan_design(brief: dict | UnifiedDesignBrief) -> dict:
    """Read-only; a single room or a complete dwelling uses the same gate stack."""
    b = _parsed(brief)
    blocked = _shape_error(b)
    if blocked:
        return {"schema": "interior.design.plan.v1", "scope": b.scope, **blocked}
    if b.scope == "house":
        return house_scene.build(b.house, required_outline_kind=b.required_outline_kind)
    if b.scope == "home":
        result = floorplan.generate(as_dict(b.home))
        return {**result, "schema": "interior.design.plan.v1",
                "scope": "home", "saved": False}
    if b.scope == "project":
        return general_design.plan(b.project)
    plan = _room_plan(b.room)
    checked = validator.evaluate(plan)
    if not checked["ok"]:
        return {"schema": "interior.design.plan.v1", "scope": "room", "ok": False,
                "saved": False, "status": checked["status"],
                "failed_gates": checked.get("failed_gates", []),
                "errors": checked.get("errors", []),
                "gates": checked.get("gates", [])}
    return {"schema": "interior.design.plan.v1", "scope": "room",
            "ok": True, "saved": False, "status": "ok",
            "variants": [{"rank": 1, "variant_id": "room_01",
                          "room_count": 1, "plan_basis": "measured_clear_internal",
                          "gates": checked["gates"]}],
            "assumptions": {"wall_thickness_cm": b.room.assumed_wall_thickness_cm,
                            "assumed_not_measured": True},
            "plan": plan}


def create_design(brief: dict | UnifiedDesignBrief, title: str = "", rank: int = 1,
                  retry_token: str | None = None, source_hash: str | None = None,
                  network_hash: str | None = None, base_url: str = "") -> dict:
    """Persist only validated designs, all with imp_ project IDs and revisions."""
    b = _parsed(brief)
    blocked = _shape_error(b)
    if blocked:
        return {"scope": b.scope, **blocked}
    if b.scope == "house":
        if rank != 1:
            return {"ok": False, "saved": False, "scope": "house",
                    "error": {"code": "INVALID_VARIANT", "message": "House has one verified geometry candidate"}}
        plan = house_project.pack(b.house, b.required_outline_kind)
        # Validate typed physical storeys, non-closed upper slabs, shape and
        # structure BEFORE creating a database or issuing a project key.
        house_project.evaluate(plan)
        if retry_token is None:
            stored, key = project_store.create_anonymous(plan, title,
                        source_hash=source_hash, network_hash=network_hash)
        else:
            key = anonymous_access.derive_retry_key(retry_token)
            receipt_id = "s" + hashlib.sha256(
                ("unified:create:house:" + retry_token).encode("utf-8")).hexdigest()
            stored = project_store.create(plan, title, anonymous_key=key,
                   idempotency_key=receipt_id, source_hash=source_hash,
                   network_hash=network_hash)
        return {**_house_summary(stored), "project_key": key}
    if b.scope == "home":
        created = integration.create(as_dict(b.home), title, rank, base_url,
                                     retry_token, source_hash, network_hash)
        return {"scope": "home", **created}
    if b.scope == "project":
        proposed = general_design.plan(b.project)
        if not proposed["ok"]:
            return {"scope": "project", "ok": False, "saved": False,
                    "proposal": proposed}
        if rank != 1:
            return {"scope": "project", "ok": False, "saved": False,
                    "error": {"code": "INVALID_VARIANT", "message": "Select the single verified general layout"}}
        plan = proposed["plan"]
        if retry_token is None:
            saved, key = project_store.create_anonymous(
                plan, title, source_hash=source_hash, network_hash=network_hash)
        else:
            key = anonymous_access.derive_retry_key(retry_token)
            receipt_id = "g" + hashlib.sha256(
                ("unified:create:project:" + retry_token).encode("utf-8")).hexdigest()
            saved = project_store.create(
                plan, title, anonymous_key=key, idempotency_key=receipt_id,
                source_hash=source_hash, network_hash=network_hash)
        return {"scope": "project", **integration.summary(saved, base_url),
                "project_key": key, "plan_basis": plan["plan_basis"]}
    if rank != 1:
        return {"scope": "room", "ok": False, "saved": False,
                "error": {"code": "INVALID_VARIANT", "message": "A room has one verified proposal"}}
    plan = _room_plan(b.room)
    # Use the exact same revision, auth, quota and validation store as a home.
    if retry_token is None:
        stored, key = project_store.create_anonymous(
            plan, title, source_hash=source_hash, network_hash=network_hash)
    else:
        key = anonymous_access.derive_retry_key(retry_token)
        receipt_id = "r" + hashlib.sha256(
            ("unified:create:room:" + retry_token).encode("utf-8")).hexdigest()
        stored = project_store.create(plan, title, anonymous_key=key,
                                      idempotency_key=receipt_id,
                                      source_hash=source_hash, network_hash=network_hash)
    result = integration.summary(stored, base_url)
    return {"scope": "room", **result, "project_key": key,
            "assumptions": {"wall_thickness_cm": b.room.assumed_wall_thickness_cm,
                            "assumed_not_measured": True}}


def _house_summary(saved: dict) -> dict:
    result = saved["result"]
    return {"ok": True, "saved": True, "scope": "house",
            "status": "geometry_validated_only",
            "project_id": saved["project_id"], "revision": saved["revision"],
            "expires_at": saved["expires_at"],
            "plan_basis": result["plan_basis"],
            "storeys": [{"id": s["id"], "elevation_cm": s["elevation_cm"],
                         "floor_area_m2": s["floor_area_m2"]} for s in result["levels"]],
            "connectors": [{"id": c["id"], "kind": c["kind"]}
                           for c in result["vertical_connections"]],
            "full_3d_complete": False,
            "release_approved": False,
            "viewer_url": None,
            "outstanding_gates": result["outstanding_gates"]}


def _scope_from_plan(plan: dict) -> str:
    return ("house" if plan.get("schema") == house_project.SCHEMA
            else "room" if plan.get("plan_scope") == "room"
            else "project" if plan.get("plan_scope") == "general" else "home")


def get_design(project_id: str, project_key: str, base_url: str = "") -> dict:
    stored = project_store.get(project_id, anonymous_key=project_key)
    if stored["plan"].get("schema") == house_project.SCHEMA:
        return {"scope": "house", "project": _house_summary(stored),
                "plan": stored["plan"],
                "evaluation": {**stored["result"], "saved": True,
                               "revision": stored["revision"]}}
    result = integration.read(project_id, project_key, base_url)
    return {"scope": _scope_from_plan(result["plan"]), **result}


def edit_design(project_id: str, project_key: str, expected_revision: int,
                operation: dict, retry_token: str | None = None, base_url: str = "") -> dict:
    current = project_store.get(project_id, anonymous_key=project_key)
    if current["plan"].get("schema") == house_project.SCHEMA:
        saved = project_store.mutate(project_id, operation, expected_revision,
                    anonymous_key=project_key, idempotency_key=retry_token)
        return _house_summary(saved)
    return integration.edit(project_id, project_key, expected_revision, operation,
                            retry_token, base_url)


def undo_design(project_id: str, project_key: str, expected_revision: int,
                retry_token: str | None = None, base_url: str = "") -> dict:
    current = project_store.get(project_id, anonymous_key=project_key)
    if current["plan"].get("schema") == house_project.SCHEMA:
        saved = project_store.undo(project_id, expected_revision,
                    anonymous_key=project_key, idempotency_key=retry_token)
        return _house_summary(saved)
    return integration.undo(project_id, project_key, expected_revision, retry_token, base_url)


def get_scene(project_id: str, project_key: str, base_url: str = "") -> dict:
    saved = project_store.get(project_id, anonymous_key=project_key)
    if saved["plan"].get("schema") == house_project.SCHEMA:
        # Re-build real physical render meshes only AFTER the private
        # capability has been checked. No heavy meshes in immutable JSONB
        # revision/receipt; this authoritative source re-evaluates the House.
        scene_data = house_scene.build(
            saved["plan"]["site"],
            required_outline_kind=saved["plan"]["required_outline_kind"])
        return {**scene_data, "saved": True, "project_id": project_id,
                "revision": saved["revision"], "expires_at": saved["expires_at"],
                "viewer_url": None, "editable": True,
                "editable_scope": "verified_storey_elevation_clear_height_only",
                "edit_source": saved["plan"]["site"]}
    return integration.private_scene(project_id, project_key, base_url)


def delete_design(project_id: str, project_key: str) -> dict:
    return integration.remove(project_id, project_key)
