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
    required_outline_kind: Literal["rectilinear", "ellipse", "elliptical", "circle", "circular",
                                   "semicircular", "curved"] | None = Field(
        default=None,
        description="MANDATORY outer shape from the user's original request. Set elliptical/ellipse for 椭圆形; curved for 弧形, semicircular for 半圆形. Never omit this to get a rectangular success: current engine cannot build curved shapes and must return unsupported. Rectangle substitution requires an explicit separate user instruction.")
    variants: int = Field(default=3, ge=2, le=3)
    templates: list[str] | None = Field(default=None, description="Optional template identifiers")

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

class AddFurniture(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["add_furniture"]
    space_id: str
    item: dict[str, Any] = Field(description="V1 relationship-anchored published item; no raw XYZ")


class RemoveFurniture(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["remove_furniture"]
    space_id: str
    item_id: str


class UpdateFurniture(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["update_furniture"]
    space_id: str
    item_id: str
    changes: dict[str, Any] = Field(description="Only approved appearance or published parameter tiers")


class SetRoomFinishes(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["set_room_finishes"]
    space_id: str
    finishes: dict[str, Any] = Field(description="V1-audited floor/wall/ceiling colors or materials")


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
    confirm_scope_upgrade: bool = False
    confirm_site_outline_change: bool = False

class HouseLevelElevation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_level_elevation"]
    level_id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,39}$")
    elevation_cm: float = Field(ge=-30000,le=300000,allow_inf_nan=False)
    confirm_geometry_change: Literal[True]


class HouseLevelEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_level_envelope"]
    level_id: str
    envelope: dict[str,Any]
    confirm_geometry_change: Literal[True]


class HouseLevelVoids(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_level_voids"]
    level_id: str
    voids: list[dict[str,Any]]
    confirm_geometry_change: Literal[True]


class HouseLevelObstacles(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_level_fixed_obstacles"]
    level_id: str
    fixed_obstacles: list[dict[str,Any]]
    confirm_geometry_change: Literal[True]


class HouseSetFixtures(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_fixtures"]
    level_id: str
    fixtures: list[dict[str,Any]]
    confirm_geometry_change: Literal[True]

class HouseSetFurniture(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_furniture"]
    level_id: str
    furniture: list[dict[str,Any]]
    confirm_geometry_change: Literal[True]

class HouseSetFacadeOpenings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_facade_openings"]
    level_id: str
    facade_openings: list[dict[str,Any]]
    confirm_geometry_change: Literal[True]

class HouseSetRoomLayout(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_room_layout"]
    level_id: str
    room_layout: dict[str,Any]
    confirm_geometry_change: Literal[True]

class HouseSetConnector(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_vertical_connection"]
    connection: dict[str,Any]
    confirm_geometry_change: Literal[True]


class HouseRemoveConnector(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_remove_vertical_connection"]
    connection_id: str
    confirm_geometry_change: Literal[True]


class HouseSetStairRun(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_set_stair_run"]
    connection_id: str
    stair_run: dict[str,Any]
    confirm_geometry_change: Literal[True]


class HouseRemoveStairRun(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["house_remove_stair_run"]
    connection_id: str
    confirm_geometry_change: Literal[True]


UnifiedOperation = Annotated[
    FurnishSpace|MoveFurniture|AddFurniture|RemoveFurniture|UpdateFurniture|
    SetRoomFinishes|SetOpening|RemoveOpening|SetSpaceBoundary|ReplacePlan|
    HouseLevelElevation|HouseLevelEnvelope|HouseLevelVoids|HouseLevelObstacles|
    HouseSetFixtures|HouseSetFurniture|HouseSetFacadeOpenings|HouseSetRoomLayout|HouseSetConnector|HouseRemoveConnector|HouseSetStairRun|HouseRemoveStairRun,
    Field(discriminator="kind")]


HomeOperation=Annotated[FurnishSpace|MoveFurniture|AddFurniture|RemoveFurniture|UpdateFurniture|
                       SetRoomFinishes|SetOpening|RemoveOpening|SetSpaceBoundary|ReplacePlan,
                       Field(discriminator="kind")]

def as_dict(value):
    return value.to_planner_dict() if isinstance(value,WholeHomeBrief) else (
        value.model_dump(exclude_none=True) if isinstance(value,BaseModel) else value)
