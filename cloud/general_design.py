"""Open-domain spatial design adapter: agent proposes, engine verifies.

No room-type, building-type, area-band, region or template allowlists.
This is an explicit spatial proposal contract, not text-to-geometry inference:
the Agent converts natural language into a conceptual or user-measured plan.
Unknown mandatory requirements are blockers, never silently waived.
All persisted objects go through existing WallGraph/V1 asset compiler/G1–G8.
"""
from __future__ import annotations

import copy
import math
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from wholehome import wallgraph, validator
from wholehome.furnish import engine

SCHEMA = "interior.general.program.v1"


class GeneralSpace(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,39}$")
    purpose: str = Field(min_length=1, max_length=120,
                         description="User/agent semantic purpose; never restricted to residential categories")
    name: str | None = Field(default=None, max_length=120)
    boundary_cm: list[list[float]] = Field(min_length=4, max_length=64)
    min_net_area_m2: float | None = Field(default=None, ge=0)
    max_net_area_m2: float | None = Field(default=None, gt=0)
    furnish_request: str | None = Field(default=None, min_length=1, max_length=400)
    published_items: list[dict[str, Any]] | None = Field(default=None, min_length=1, max_length=30)

    @model_validator(mode="after")
    def validate_input(self):
        if self.furnish_request is not None and self.published_items is not None:
            raise ValueError("Choose either furnish_request or published_items, not both")
        for pt in self.boundary_cm:
            if (len(pt) != 2 or
                    any(type(v) not in (int, float) or not math.isfinite(v) for v in pt)):
                raise ValueError("boundary_cm must contain finite [x,y] centimetre pairs")
        if (self.min_net_area_m2 is not None and
                self.max_net_area_m2 is not None and
                self.min_net_area_m2 > self.max_net_area_m2):
            raise ValueError("Conflicting net-area bounds")
        return self


class GeneralConnection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,39}$")
    from_space: str
    to_space: str = "exterior"
    type: Literal["door", "arch", "french_window", "window"] = "door"
    width_cm: float = Field(default=90, ge=60, le=600)
    height_cm: float = Field(default=210, ge=80, le=500)
    sill_cm: float = Field(default=0, ge=0, le=250)
    wall_id: str | None = None
    offset_cm: float | None = Field(default=None, ge=0)
    entrance: bool = False

    @model_validator(mode="after")
    def consistent(self):
        if self.from_space == self.to_space:
            raise ValueError("A connection cannot join a space to itself")
        if self.entrance and (self.to_space != "exterior" or self.type not in
                              ("door", "arch", "french_window") or self.sill_cm != 0):
            raise ValueError("The designated entrance must be a passable exterior opening")
        if self.type in ("door", "arch") and self.sill_cm != 0:
            raise ValueError("Passable doors and arches require zero sill")
        return self


class GeneralProgram(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_: Literal["interior.general.program.v1"] = Field(alias="schema")
    intent: str = Field(min_length=1, max_length=1000,
                        description="Advisory natural-language design intent, not a verified requirement")
    coordinate_basis: Literal["concept", "user_measured"]
    spaces: list[GeneralSpace] = Field(min_length=1, max_length=20)
    site_outline_cm: list[list[float]] | None = Field(
        default=None, min_length=4, max_length=64,
        description="Optional fixed external wall-centreline polygon, exact match required after every edit")
    connections: list[GeneralConnection] = Field(default_factory=list, max_length=80)
    wall_thickness_cm: float = Field(default=20, ge=5, le=60)
    ceiling_height_cm: float = Field(default=270, ge=210, le=550)
    allow_empty_project: bool = False
    mandatory_unverified: list[str] = Field(
        default_factory=list, max_length=30,
        description="Mandatory constraints not representable by geometry/door/asset validators; if nonempty, block creation")

    @model_validator(mode="after")
    def check_refs(self):
        ids = [s.id for s in self.spaces]
        if self.site_outline_cm is not None and any(
                len(p) != 2 or any(
                    type(x) not in (int, float) or not math.isfinite(x) for x in p)
                for p in self.site_outline_cm):
            raise ValueError("site_outline_cm must use finite [x,y] centimetre points")
        if len(ids) != len(set(ids)):
            raise ValueError("Space IDs must be unique")
        cids = [c.id for c in self.connections]
        if len(cids) != len(set(cids)):
            raise ValueError("Connection IDs must be unique")
        for c in self.connections:
            if c.from_space not in ids or (c.to_space != "exterior" and c.to_space not in ids):
                raise ValueError("Connection references an unknown space")
        if sum(c.entrance for c in self.connections) > 1:
            raise ValueError("Only one opening may designate the main entrance")
        if len(self.spaces) > 1 and not any(c.entrance for c in self.connections):
            raise ValueError("Multi-space projects require one explicitly designated entrance")
        if self.allow_empty_project and any(s.furnish_request or s.published_items for s in self.spaces):
            raise ValueError("Empty-project mode is incompatible with requested furniture")
        return self


def _err(code: str, message: str, **other) -> dict:
    return {"code": code, "message": message, **other}


def _candidate_plan(program: GeneralProgram) -> dict:
    spaces = []
    for s in program.spaces:
        row = {
            "id": s.id, "name": s.name or s.purpose,
            # Preserve arbitrary semantics! V1 furniture compilation may use
            # multi_use internally; it must not rename the user's space.
            "function": s.purpose, "boundary_cm": copy.deepcopy(s.boundary_cm),
        }
        if s.min_net_area_m2 is not None:
            row["min_net_area_m2"] = s.min_net_area_m2
        if s.max_net_area_m2 is not None:
            row["max_net_area_m2"] = s.max_net_area_m2
        if s.published_items is not None:
            row["furnish"] = {
                "request": "Agent-authored, server-verified published furniture",
                "explicit_items": copy.deepcopy(s.published_items),
            }
        elif s.furnish_request:
            row["furnish"] = {"request": s.furnish_request}
        spaces.append(row)
    plan = {
        "schema": wallgraph.SCHEMA,
        "id": "general_design",
        "plan_scope": "general",
        "plan_basis": ("user_measured" if program.coordinate_basis == "user_measured"
                       else "agent_concept"),
        "description": program.intent,
        "wall_thickness_cm": {"exterior": program.wall_thickness_cm,
                              "interior": program.wall_thickness_cm},
        "ceiling_height_cm": program.ceiling_height_cm,
        "allow_empty_project": program.allow_empty_project,
        # Multi-room circulation and fixture access are always part of the
        # accepted generic spatial project; never stop at mere door adjacency.
        "extra_gates": ["G8_circulation"] if len(spaces) > 1 else [],
        "spaces": spaces, "openings": [],
    }
    if program.site_outline_cm is not None:
        plan["site_outline_cm"] = copy.deepcopy(program.site_outline_cm)
    return plan


def resolve(program: GeneralProgram) -> dict:
    """Translate semantic adjacency to real, shared WallGraph opening IDs.

    An Agent need only specify who connects to whom, not generated wall IDs.
    Every opening remains physically validated by the authoritative solver.
    """
    plan = _candidate_plan(program)
    if program.mandatory_unverified:
        return {"ok": False, "saved": False, "status": "needs_input",
                "errors": [_err("UNVERIFIABLE_MANDATORY_CONSTRAINT",
                                "Mandatory requirements must be represented and verified before creation",
                                requirements=program.mandatory_unverified)]}
    try:
        graph = wallgraph.build(plan)
    except wallgraph.PlanError as exc:
        return {"ok": False, "saved": False, "status": exc.status, "errors": exc.errors}
    emitted = []
    estimated_openings = []
    for connection in program.connections:
        wanted = ([connection.from_space] if connection.to_space == "exterior"
                  else sorted([connection.from_space, connection.to_space]))
        walls = [w for w in graph["walls"] if w["spaces"] == wanted]
        if connection.wall_id is not None:
            walls = [w for w in walls if w["id"] == connection.wall_id]
        if not walls:
            return {"ok": False, "saved": False, "status": "needs_input",
                    "errors": [_err("CONNECTION_WALL_MISSING",
                                    "The specified rooms do not share a matching physical wall",
                                    connection=connection.id, between=[
                                        connection.from_space, connection.to_space])]}
        # Prefer longer physically valid walls, deterministic on IDs.
        walls.sort(key=lambda w: (-w["length_cm"], w["id"]))
        chosen = next((w for w in walls if w["length_cm"] >= connection.width_cm + 20), None)
        if chosen is None:
            return {"ok": False, "saved": False, "status": "needs_input",
                    "errors": [_err("CONNECTION_WALL_TOO_SHORT",
                                    "No candidate wall leaves 10cm at each opening end",
                                    connection=connection.id, width_cm=connection.width_cm)]}
        offset = (round((chosen["length_cm"] - connection.width_cm) / 2, 3)
                  if connection.offset_cm is None else connection.offset_cm)
        if offset < 10 or offset + connection.width_cm > chosen["length_cm"] - 10:
            return {"ok": False, "saved": False, "status": "needs_input",
                    "errors": [_err("CONNECTION_OFFSET_OUTSIDE_WALL",
                                    "Opening clearance does not fit within the selected wall",
                                    connection=connection.id, wall=chosen["id"])]}
        if connection.wall_id is None or connection.offset_cm is None:
            estimated_openings.append(connection.id)
        emitted.append({
            "id": connection.id, "type": connection.type,
            "wall": chosen["id"], "offset_cm": offset,
            "width_cm": connection.width_cm,
            "height_cm": connection.height_cm, "sill_cm": connection.sill_cm,
        })
        if connection.entrance:
            plan["entrance_opening"] = connection.id
    plan["openings"] = emitted
    if estimated_openings:
        plan["agent_proposed_openings"] = sorted(estimated_openings)
    return {"ok": True, "plan": plan, "semantic_purposes": {
        space.id: space.purpose for space in program.spaces}}


def plan(program: GeneralProgram) -> dict:
    """Read-only verification: never substitute guessed rooms or fake assets."""
    structural = resolve(program)
    if not structural["ok"]:
        return {**structural, "scope": "project",
                "schema": "interior.design.plan.v1"}
    candidate = structural["plan"]
    try:
        evaluated = validator.evaluate(candidate)
    except engine.CloudError as exc:
        return {"ok": False, "saved": False, "status": "invalid",
                "scope": "project", "schema": "interior.design.plan.v1",
                "errors": [_err(exc.code, str(exc)[:180])]}
    if not evaluated.get("ok"):
        return {"ok": False, "saved": False, "scope": "project",
                "schema": "interior.design.plan.v1",
                "status": evaluated["status"],
                "failed_gates": evaluated.get("failed_gates", []),
                "errors": evaluated.get("errors", []),
                "gates": evaluated.get("gates", []),
                "plan_basis": candidate["plan_basis"],
                "semantic_purposes": structural["semantic_purposes"]}
    return {"schema": "interior.design.plan.v1", "scope": "project",
            "ok": True, "saved": False, "status": "ok",
            "plan_basis": candidate["plan_basis"], "plan": candidate,
            "gates": evaluated["gates"], "semantic_purposes": structural["semantic_purposes"],
            "limits": {
                "agent_proposed_opening_positions": candidate.get("agent_proposed_openings", []),
                "site_outline_verified": bool(candidate.get("site_outline_cm")),
                "hard_constraints_checked": ["wall geometry", "area bounds",
                                             "door adjacency/clearance", "published furniture"],
                "advisory_intent_not_verified": program.intent,
                "local_code_certified": False,
                "arbitrary_curves_supported": False,
            },
            "variants": [{
                "rank": 1, "variant_id": "agent_general_v1",
                "plan_basis": candidate["plan_basis"],
                "space_count": len(candidate["spaces"]),
                "gates": evaluated["gates"],
            }]}

