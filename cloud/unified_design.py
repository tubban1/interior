"""Unified Interior design service: a room is one Space in a Project.

New designs are stored exclusively in wholehome_projects/project_revisions.
The legacy V1 drafts store is NOT used for this API. External door/window
positions are never inferred, and room dimensions are clear INTERNAL cm.
This module does not make national building-code compliance claims.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

import general_design
from wholehome import floorplan, integration, project_store, validator, house_scene, scene, swing
from wholehome.analytic_requirements import AnalyticRequirements, verify as verify_analytic_requirements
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


class AutoFurnitureRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    level_id: str = Field(min_length=1, max_length=40)
    room_id: str = Field(min_length=1, max_length=40)
    asset_id: str = Field(min_length=1, max_length=160)
    count: int = Field(default=1, ge=1, le=12)


class UnifiedDesignBrief(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_: Literal["interior.design.brief.v1"] = Field(alias="schema")
    scope: Literal["room", "home", "project", "house"]
    design_domain: str = Field(default="residential", min_length=1, max_length=80)
    room: RoomBrief | None = None
    home: WholeHomeBrief | None = None
    project: general_design.GeneralProgram | None = None
    analytic_site: dict | None = Field(default=None, description="Explicit interior.realworld.site.v1 for Room, Home or Project with analytic line/circle/ellipse boundaries, one storey, declared room_layout and optional openings and published furniture. Alternative to a rectangular room or home template.")
    analytic_requirements: AnalyticRequirements | None = Field(default=None, description="Preserve mandatory user area, room purpose counts, net area, storey count and declared clearance requirements across revisions.")
    auto_furniture: list[AutoFurnitureRequest] = Field(default_factory=list, max_length=40, description="For an analytic site or House, request published floor assets by room and count; the server chooses verified positions.")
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
        if self.analytic_requirements is not None and self.house is None and self.analytic_site is None:
            raise ValueError("analytic_requirements require an analytic site")
        if self.auto_furniture and (self.house is None and self.analytic_site is None or sum(x.count for x in self.auto_furniture)>40):
            raise ValueError("Automatic placement requires an analytic site and at most 40 requested items")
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


def _resolve_analytic(b):
    source=b.house if b.scope=="house" else b.analytic_site
    if b.auto_furniture:
        from wholehome.auto_furniture import resolve
        source,result=resolve(source,b.auto_furniture,scope=b.scope,required_outline_kind=b.required_outline_kind)
    else:
        result=house_scene.build(source,required_outline_kind=b.required_outline_kind,design_scope=b.scope)
    if b.analytic_requirements is not None:
        result["requirements_audit"]=verify_analytic_requirements(result,b.analytic_requirements)
    return source,result


def _preview_scene(evaluation, plan, scope, basis):
    """Native read-only preview of the same validated plan, never a saved draft."""
    if not evaluation.get("ok"):
        return None
    return {**scene.project(evaluation,plan), "ok":True,"saved":False,
            "viewer_url":None,"design_scope":scope,"plan_basis":basis}


def plan_design(brief: dict | UnifiedDesignBrief) -> dict:
    """Read-only; a single room or a complete dwelling uses the same gate stack."""
    b = _parsed(brief)
    blocked = _shape_error(b)
    if blocked:
        return {"schema": "interior.design.plan.v1", "scope": b.scope, **blocked}
    if b.scope == "house" or b.analytic_site is not None:
        source, result = _resolve_analytic(b)
        return {**result, "resolved_site":source} if b.auto_furniture else result
    if b.scope == "home":
        result = floorplan.generate(as_dict(b.home))
        previews = []
        if result.get("ok"):
            for row in result["variants"]:
                view=_preview_scene(row["evaluation"],row["plan"],"home",row["plan_basis"])
                if view is not None:
                    previews.append({"rank":row["rank"],"variant_id":row["variant_id"],"scene":view})
        return {**result, "schema": "interior.design.plan.v1",
                "scope": "home", "saved": False, "previews":previews}
    if b.scope == "project":
        result=general_design.plan(b.project)
        if result.get("ok"):
            plan=result["plan"]
            view=_preview_scene(validator.evaluate(plan),plan,"project",plan.get("plan_basis","agent_concept"))
            if view is not None:
                result["previews"]=[{"rank":1,"variant_id":"project_01","scene":view}]
        return result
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
            "plan": plan, "previews":[{"rank":1,"variant_id":"room_01",
                "scene":_preview_scene(checked,plan,"room","measured_clear_internal")}]}


def create_design(brief: dict | UnifiedDesignBrief, title: str = "", rank: int = 1,
                  retry_token: str | None = None, network_hash: str | None = None,
                  *, owner_id: str | None = None) -> dict:
    """Private project creation. Owner identity is derived from verified transport."""
    b = _parsed(brief)
    blocked = _shape_error(b)
    if blocked:return {"scope":b.scope,**blocked}
    if type(rank) is not int or rank<1:
        return {"ok":False,"saved":False,"error":{"code":"INVALID_VARIANT","message":"Select an available proposal"}}
    analytic=b.scope=="house" or b.analytic_site is not None
    extras={}
    if analytic:
        if rank!=1:return {"ok":False,"saved":False,"error":{"code":"INVALID_VARIANT","message":"One authored analytic site per request"}}
        source, _ = _resolve_analytic(b) if b.auto_furniture or b.analytic_requirements is not None else (b.house if b.scope=="house" else b.analytic_site, None)
        plan={"schema":"interior.house.plan.v1","plan_scope":b.scope,
              "site":source,"required_outline_kind":b.required_outline_kind}
        if b.analytic_requirements is not None:plan["analytic_requirements"]=b.analytic_requirements.model_dump()
    elif b.scope=="home":
        proposed=floorplan.generate(as_dict(b.home))
        if not proposed.get("ok"):return {"ok":False,"saved":False,"proposal":proposed}
        rows=proposed["variants"]
        if rank>len(rows):return {"ok":False,"saved":False,"error":{"code":"INVALID_VARIANT","message":"Select an available proposal"}}
        chosen=rows[rank-1];check=swing.check(chosen["evaluation"],chosen["plan"])
        if not check["pass"]:return {"ok":False,"saved":False,"error":{"code":"DOOR_SWING_BLOCKED","doors":[d for d in check["doors"] if not d["pass"]]}}
        plan={**chosen["plan"],"door_swing_required":True}
        extras={"selected_variant":chosen["variant_id"],"alternatives":[{"rank":v["rank"],"variant_id":v["variant_id"],"template":v["template"],"score":v["score"]["total"]} for v in rows],"plan_basis":chosen["plan_basis"]}
    elif b.scope=="project":
        proposed=general_design.plan(b.project)
        if not proposed["ok"]:return {"scope":"project","ok":False,"saved":False,"proposal":proposed}
        if rank!=1:return {"ok":False,"saved":False,"error":{"code":"INVALID_VARIANT","message":"One verified general layout"}}
        plan=proposed["plan"];extras={"plan_basis":plan["plan_basis"]}
    else:
        if rank!=1:return {"ok":False,"saved":False,"error":{"code":"INVALID_VARIANT","message":"One verified room proposal"}}
        plan=_room_plan(b.room)
        extras={"assumptions":{"wall_thickness_cm":b.room.assumed_wall_thickness_cm,"assumed_not_measured":True}}
    saved=project_store.create(plan,title,owner_id=owner_id,idempotency_key=retry_token,network_hash=network_hash)
    return {"scope":b.scope,**(_house_summary(saved) if analytic else integration.summary(saved)),**extras}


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
            **({"requirements_audit":r["requirements_audit"]} if "requirements_audit" in r else {}),
            "viewer_url":None,
            "warning":"Stored analytic geometry and optional interior partition geometry only; no verified "
                      "egress, operating door hardware, installation certification or unconstrained automatic layout."}


def get_design(project_id: str, owner_id: str) -> dict:
    stored=project_store.get(project_id,owner_id=owner_id)
    summary=_house_summary(stored) if stored["plan"].get("schema")=="interior.house.plan.v1" else integration.summary(stored)
    return {"ok":True,"scope":_scope_from_plan(stored["plan"]),"project":summary,
            "plan":stored["plan"],"evaluation":stored["result"]}


def edit_design(project_id: str, owner_id: str, expected_revision: int, operation: dict,
                retry_token: str | None = None) -> dict:
    stored=project_store.get(project_id,owner_id=owner_id)
    if stored["plan"].get("schema")=="interior.house.plan.v1":
        changed=project_store.mutate(project_id,operation,expected_revision,owner_id=owner_id,idempotency_key=retry_token)
        return _house_summary(changed)
    return integration.edit(project_id,None,expected_revision,operation,retry_token,owner_id=owner_id)


def undo_design(project_id: str, owner_id: str, expected_revision: int, retry_token: str | None = None) -> dict:
    stored=project_store.undo(project_id,expected_revision,owner_id=owner_id,idempotency_key=retry_token)
    return _house_summary(stored) if stored["plan"].get("schema")=="interior.house.plan.v1" else integration.summary(stored)


def get_scene(project_id: str, owner_id: str) -> dict:
    stored=project_store.get(project_id,owner_id=owner_id)
    if stored["plan"].get("schema")=="interior.house.plan.v1":
        if stored["result"].get("fingerprint")!=project_store._sha(stored["plan"]):
            raise project_store.CloudError("HOUSE_REVISION_INTEGRITY_FAILURE","Saved geometry digest does not match the revision source")
        preview=house_scene.build(stored["plan"]["site"],required_outline_kind=stored["plan"].get("required_outline_kind"),design_scope=_scope_from_plan(stored["plan"]))
        if stored["plan"].get("analytic_requirements") is not None:
            preview["requirements_audit"]=verify_analytic_requirements(preview,stored["plan"]["analytic_requirements"])
        return {**preview,"saved":True,"project_id":stored["project_id"],"revision":stored["revision"],"expires_at":stored["expires_at"],"editable_geometry":True,"editable":False}
    result=scene.project(stored["result"],stored["plan"])
    return {**result,"ok":True,"saved":True,"viewer_url":None,"project_id":project_id,"revision":stored["revision"],"design_scope":_scope_from_plan(stored["plan"])}


def delete_design(project_id: str, owner_id: str) -> dict:
    project_store.delete(project_id,owner_id=owner_id)
    return {"ok":True,"deleted":True}
