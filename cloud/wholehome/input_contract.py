"""Discoverable JSON Schemas for ChatGPT-facing Whole-home V2 tools.

These schemas are descriptive input contracts. The deterministic floor-plan
validator and wall graph remain the authority on structural feasibility.
"""
from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

class RoomCounts(BaseModel):
    """Room counts. Either bedrooms/halls shorthand or explicit types."""
    model_config = ConfigDict(extra="forbid")
    entry: Literal[1] = Field(..., description="Exactly one entry/foyer (must be 1)")
    living: int = Field(default=1, ge=0, le=1, description="Required, exactly one living room; omit when using halls shorthand")
    dining: int = Field(default=0, ge=0, le=1)
    kitchen: int = Field(default=0, ge=0, le=12)
    master_bedroom: int = Field(default=0, ge=0, le=12)
    bedroom: int = Field(default=0, ge=0, le=12)
    study: int = Field(default=0, ge=0, le=12)
    bathroom: int = Field(default=0, ge=0, le=12)
    closet: int = Field(default=0, ge=0, le=12)
    laundry: int = Field(default=0, ge=0, le=12)
    balcony: int = Field(default=0, ge=0, le=12)
    bedrooms: int | None = Field(default=None, ge=0, le=12, description="Shorthand: 4 means 1 master + 3 bedrooms; do not combine with explicit bedroom or master_bedroom")
    halls: Literal[1, 2] | None = Field(default=None, description="Shorthand: 2 means living + dining; do not combine with explicit living/dining")

    @model_validator(mode="after")
    def shorthand_consistency(self):
        # The lower-level planner rejects contradictory explicit/shorthand combinations.
        if self.bedrooms is not None and ("master_bedroom" in self.model_fields_set or "bedroom" in self.model_fields_set):
            raise ValueError("Use bedrooms OR master_bedroom/bedroom, not both")
        if self.halls is not None and ("living" in self.model_fields_set or "dining" in self.model_fields_set):
            raise ValueError("Use halls OR living/dining, not both")
        return self

class AgentEvidence(BaseModel):
    """Agent-reported source; metadata is not itself proof of code compliance."""
    model_config = ConfigDict(extra="forbid")
    kind: Literal["user", "uploaded_document", "web", "inference"]
    claim: str = Field(min_length=1, max_length=240)
    reference: str | None = Field(default=None, max_length=500)


class AgentPlanningContext(BaseModel):
    """Soft preferences and provenance; no unverified jurisdiction rules."""
    model_config = ConfigDict(extra="forbid")
    language: str | None = Field(default=None, min_length=2, max_length=32)
    priority: Literal["balanced", "daylight", "privacy", "circulation", "area"] = "balanced"
    evidence: list[AgentEvidence] = Field(default_factory=list, max_length=12)
    assumptions: list[str] = Field(default_factory=list, max_length=12)


class FixedStructure(BaseModel):
    """Immovable building evidence; must NEVER be silently relocated."""
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=64)
    kind: Literal["load_bearing_wall", "column", "shaft", "stair", "locked_opening"]
    polygon_cm: list[list[float]] = Field(min_length=3)
    source: Literal["user_measurement", "verified_drawing"]


class WholeHomeBrief(BaseModel):
    """e.g. {schema:'interior.wholehome.brief.v0',target_area_m2:200,rooms:{entry:1,living:1,dining:1,kitchen:1,master_bedroom:1,bedroom:3,bathroom:2},variants:3}"""
    model_config = ConfigDict(populate_by_name=True, extra="forbid", json_schema_extra={
        "examples": [{"schema":"interior.wholehome.brief.v0", "id":"home200",
                      "target_area_m2":200, "area_basis":"gross",
                      "rooms":{"entry":1,"living":1,"dining":1,"kitchen":1,
                               "master_bedroom":1,"bedroom":3,"bathroom":2},
                      "variants":3}]
    })
    schema_: Literal["interior.wholehome.brief.v0"] = Field(
        ..., alias="schema",
        description="Required schema discriminator: interior.wholehome.brief.v0")
    id: str = Field(default="brief", pattern=r"^[a-z][a-z0-9_]{0,31}$")
    target_area_m2: float | None = Field(default=None, ge=20, le=2000,
        description="Gross or net target area in m?; required if outline_cm omitted")
    rooms: RoomCounts = Field(..., description="Exactly one entry and a living room or halls shorthand, plus requested room types")
    area_basis: Literal["gross","net"] = "gross"
    outline_cm: list[list[float]] | None = Field(default=None,
        description="Optional measured rectilinear outline in centimetres; no guessed dimensions")
    variants: int = Field(default=3, ge=2, le=3)
    templates: list[str] | None = Field(default=None, description="Optional template identifiers")
    agent_context: AgentPlanningContext | None = Field(
        default=None, description="Agent-summarized evidence and SOFT planning priority only; not a legal compliance claim")
    fixed_structures: list[FixedStructure] | None = Field(
        default=None, max_length=64,
        description="Exact immutable structural constraints. Current solver explicitly returns unsupported; never ignores these.")

    def to_planner_dict(self):
        data=self.model_dump(by_alias=True, exclude_none=True)
        # Do not inject optional zeros; the planner treats explicit shorthand as exclusive.
        data["rooms"]={k:v for k,v in data["rooms"].items()
                       if (isinstance(v,int) and v>0) or (k in ("halls","bedrooms") and v is not None)}
        if "halls" in data["rooms"]:
            data["rooms"].pop("living",None)
            data["rooms"].pop("dining",None)
        return data

class FurnishRequest(BaseModel):
    request: str = Field(min_length=1,max_length=400)
class FurnishSpace(BaseModel):
    kind: Literal["furnish_space"]
    space_id: str
    furnish: FurnishRequest | None = None

class MoveFurniture(BaseModel):
    kind: Literal["move_furniture"]
    space_id: str
    item_id: str
    position_floor_cm: list[float] = Field(
        min_length=2, max_length=2,
        description="Real-world furniture center [x,y] in cm, verified against V1 collision rules")

class OpeningInput(BaseModel):
    model_config=ConfigDict(extra="allow")
    id: str
    type: Literal["door","window","arch","french_window"]
    width_cm: float = Field(gt=0,le=600)
    height_cm: float | None = Field(default=None,gt=0,le=400)
    wall: str | None = None
    between: list[str] | None = None
    offset_cm: float | None = Field(default=None,ge=0)
    sill_cm: float | None = Field(default=None,ge=0)
    from_corner: dict[str,Any] | None = None

class SetOpening(BaseModel):
    kind: Literal["set_opening"]
    opening: OpeningInput
class RemoveOpening(BaseModel):
    kind: Literal["remove_opening"]
    opening_id: str
class SetSpaceBoundary(BaseModel):
    kind: Literal["set_space_boundary"]
    space_id: str
    boundary_cm: list[list[float]]
class ReplacePlan(BaseModel):
    kind: Literal["replace_plan"]
    plan: dict[str,Any]

HomeOperation=Annotated[FurnishSpace|MoveFurniture|SetOpening|RemoveOpening|SetSpaceBoundary|ReplacePlan,
                       Field(discriminator="kind")]

def as_dict(value):
    return value.to_planner_dict() if isinstance(value,WholeHomeBrief) else (
        value.model_dump(exclude_none=True) if isinstance(value,BaseModel) else value)
