"""Machine-checkable user intent for agent-authored analytic sites.

Requirements are persisted and rechecked on every edit/undo/reopen. They do
not infer room purposes from natural language or certify building codes.
"""
from collections import Counter
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from .curved_geometry import CurveError

Purpose=Annotated[str,Field(min_length=1,max_length=120)]
Count=Annotated[int,Field(strict=True,ge=1,le=288)]


class AnalyticRequirements(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    target_area_m2: float | None=Field(default=None,gt=0,le=1e7)
    area_basis: Literal["floor_area_m2","unobstructed_floor_area_m2"]="floor_area_m2"
    area_tolerance_m2: float=Field(default=0.5,ge=0,le=100)
    storey_count: int | None=Field(default=None,strict=True,ge=1,le=12)
    exact_room_counts: dict[Purpose,Count]=Field(default_factory=dict,max_length=24,description="Exact declared room-purpose counts, with consistent semantic labels across all floors; other purposes may exist.")
    min_room_area_m2: dict[Purpose,Annotated[float,Field(gt=0,le=1e6)]]=Field(default_factory=dict,max_length=24)
    facade_connected_levels: list[Annotated[str,Field(min_length=1,max_length=40)]]=Field(default_factory=list,max_length=12,description="Require geometric interior clearance from an open facade passage on these floors; not certified egress.")
    mandatory_unverified: list[Annotated[str,Field(min_length=1,max_length=200)]]=Field(default_factory=list,max_length=20,description="Any mandatory request not representable by verified constraints blocks creation.")


def verify(preview, requirements):
    try:
        r=AnalyticRequirements.model_validate(requirements)
    except ValidationError:
        raise CurveError("ANALYTIC_REQUIREMENTS_INVALID","Invalid analytic requirements") from None
    if r.mandatory_unverified:
        raise CurveError("ANALYTIC_MANDATORY_UNVERIFIED","Mandatory request not verified: "+r.mandatory_unverified[0])
    if r.target_area_m2 is not None and abs(preview["totals"][r.area_basis]-r.target_area_m2)>r.area_tolerance_m2+1e-6:
        raise CurveError("ANALYTIC_AREA_MISMATCH","Actual analytic area does not satisfy the requested area and tolerance")
    levels=preview["levels"]
    if r.storey_count is not None and len(levels)!=r.storey_count:
        raise CurveError("ANALYTIC_STOREY_COUNT_MISMATCH","Actual number of storeys differs from the required count")
    rooms=[room for level in levels for room in level.get("room_graph",{}).get("rooms",[])]
    counts=Counter(room["purpose"].strip().casefold() for room in rooms)
    for label,expected in r.exact_room_counts.items():
        if counts[label.strip().casefold()]!=expected:
            raise CurveError("ANALYTIC_ROOM_COUNT_MISMATCH",f"Room purpose {label!r} does not satisfy count {expected}")
    for label,area in r.min_room_area_m2.items():
        matches=[room for room in rooms if room["purpose"].strip().casefold()==label.strip().casefold()]
        if not matches or any(room["net_area_m2"]+1e-6<area for room in matches):
            raise CurveError("ANALYTIC_ROOM_AREA_MISMATCH",f"Room purpose {label!r} violates required net area")
    for sid in r.facade_connected_levels:
        level=next((x for x in levels if x["id"]==sid),None)
        if not level or not level["clearance_audit"]["all_rooms_connected_to_facade_passage"]:
            raise CurveError("ANALYTIC_PASSAGE_MISMATCH","Required level has no verified connection of all rooms to open facade passage")
    return {"ok":True,"requirements":r.model_dump(),"room_counts":dict(sorted(counts.items()))}
