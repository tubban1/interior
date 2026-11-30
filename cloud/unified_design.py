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
from wholehome import floorplan, integration, project_store, validator, house_scene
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
    analytic_site: dict | None = Field(default=None, description="Explicit interior.realworld.site.v1 for Room, Home or Project with analytic line/circle/ellipse boundaries, one storey, declared room_layout and optional openings and published furniture. Alternative to a rectangular room or home template.")
    house: dict | None = Field(default=None, description=(
        "Typed interior.realworld.site.v1 architectural floors, voids and "
        "vertical connection geometry. Optional per-storey room_layout contains explicit "
        "analytic indoor spaces and optional partition_openings. House validates physical partition geometry but cannot claim "
        "facade fixtures, egress or building-code approval."))
    # Explicit evidence of a mandatory unsupported shape must not disappear.
    required_outline_kind: Literal["rectilinear", "ellipse", "elliptical", "circle",
                                   "circular", "curved", "semicircular"] | None = Field(
        default=None,
        description="Mandatory original user-requested outer shape. Preserve 椭圆形 as elliptical; never silently substitute rectangle.")

    @model_validator(mode="after")
    def exclusive_scope(self):
        options = {"room": self.room, "home": self.home, "project": self.project,
                   "house": self.house}
        if self.analytic_site is not None:
            if self.scope == "house" or any(x is not None for x in options.values()):
                raise ValueError("analytic_site replaces the room, home or project brief; use house for House")
            return self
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
    if brief.analytic_site is not None:
        return None  # independently audited analytic source, no rectangular substitution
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
    if b.scope == "house" or b.analytic_site is not None:
        return house_scene.build(b.house if b.scope == "house" else b.analytic_site, required_outline_kind=b.required_outline_kind, design_scope=b.scope)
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
    if b.scope == "house" or b.analytic_site is not None:
        if rank != 1:
            return {"scope":b.scope,"ok":False,"saved":False,
                    "error":{"code":"INVALID_VARIANT",
                             "message":"One verified analytic geometry is accepted per create"}}
        plan={"schema":"interior.house.plan.v1","plan_scope":b.scope,
              "site":b.house if b.scope == "house" else b.analytic_site,"required_outline_kind":b.required_outline_kind}
        if retry_token is None:
            stored,key=project_store.create_anonymous(
                plan,title,source_hash=source_hash,network_hash=network_hash)
        else:
            key=anonymous_access.derive_retry_key(retry_token)
            receipt_id="s"+hashlib.sha256(
                ("unified:create:analytic:"+b.scope+":"+retry_token).encode("utf8")).hexdigest()
            stored=project_store.create(plan,title,anonymous_key=key,
                idempotency_key=receipt_id,source_hash=source_hash,
                network_hash=network_hash)
        return {**_house_summary(stored),"project_key":key}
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


def _scope_from_plan(plan: dict) -> str:
    if plan.get("schema") == "interior.house.plan.v1":
        return plan["plan_scope"]
    return ("house" if plan.get("plan_scope") == "house"
            else "room" if plan.get("plan_scope") == "room"
            else "project" if plan.get("plan_scope") == "general" else "home")


def _house_summary(saved: dict) -> dict:
    r=saved["result"]
    return {"ok":True,"saved":True,"scope":r.get("scope","house"),
            "status":"geometry_validated_only","full_3d_complete":False,
            "release_approved":False,
            "project_id":saved["project_id"],
            "revision":saved["revision"],
            "expires_at":saved["expires_at"],
            "levels":r["levels"],"totals":r["totals"],
            "outstanding_gates":r["outstanding_gates"],
            "viewer_url":None,
            "warning":"Stored analytic geometry and optional interior partition geometry only; no verified "
                      "egress, door/window product geometry or automatic full furnishing."}


def get_design(project_id: str, project_key: str, base_url: str = "") -> dict:
    stored=project_store.get(project_id,anonymous_key=project_key)
    if stored["plan"].get("schema")=="interior.house.plan.v1":
        return {"ok":True,"scope":_scope_from_plan(stored["plan"]),"project":_house_summary(stored),
                "plan":stored["plan"],"evaluation":stored["result"]}
    result = integration.read(project_id, project_key, base_url)
    return {"scope": _scope_from_plan(result["plan"]), **result}


def edit_design(project_id: str, project_key: str, expected_revision: int,
                operation: dict, retry_token: str | None = None, base_url: str = "") -> dict:
    stored=project_store.get(project_id,anonymous_key=project_key)
    if stored["plan"].get("schema")=="interior.house.plan.v1":
        changed=project_store.mutate(project_id,operation,expected_revision,
                                     anonymous_key=project_key,idempotency_key=retry_token)
        return _house_summary(changed)
    return integration.edit(project_id, project_key, expected_revision, operation,
                            retry_token, base_url)


def undo_design(project_id: str, project_key: str, expected_revision: int,
                retry_token: str | None = None, base_url: str = "") -> dict:
    stored=project_store.get(project_id,anonymous_key=project_key)
    if stored["plan"].get("schema")=="interior.house.plan.v1":
        changed=project_store.undo(project_id,expected_revision,
                                   anonymous_key=project_key,idempotency_key=retry_token)
        return _house_summary(changed)
    return integration.undo(project_id, project_key, expected_revision, retry_token, base_url)


def get_scene(project_id: str, project_key: str, base_url: str = "") -> dict:
    stored=project_store.get(project_id,anonymous_key=project_key)
    if stored["plan"].get("schema")=="interior.house.plan.v1":
        if stored["result"].get("fingerprint")!=project_store._sha(stored["plan"]):
            raise project_store.CloudError("HOUSE_REVISION_INTEGRITY_FAILURE",
                "Saved House geometry digest does not match the revision source")
        preview=house_scene.build(stored["plan"]["site"],
            required_outline_kind=stored["plan"].get("required_outline_kind"), design_scope=_scope_from_plan(stored["plan"]))
        return {**preview,"saved":True,"project_id":stored["project_id"],
                "revision":stored["revision"],"expires_at":stored["expires_at"],
                "editable_geometry":True,"editable":False}
    return integration.private_scene(project_id, project_key, base_url)


def delete_design(project_id: str, project_key: str) -> dict:
    return integration.remove(project_id, project_key)
