"""Source-explicit, geometric-only straight stair treads and walking profile.

No inferred staircase from a footprint. A saved stair profile is supplied in
the source building model; it must fit the actual stairwell opening, link
real landing positions and meet conservative geometric bounds. This does
NOT certify headroom, handrails, local building codes or structural strength.
"""
from __future__ import annotations

import math
from typing import Any

from shapely.geometry import Polygon
from shapely.ops import unary_union

from .curved_geometry import Boundary, CurveError

SCHEMA = "interior.house.stair.straight.v1"
_TOL_CM = 0.5


def _fail(code: str, message: str):
    raise CurveError(code, message)


def _number(raw: Any, label: str, lower: float, upper: float) -> float:
    if type(raw) not in (float, int) or not math.isfinite(raw) or not lower <= raw <= upper:
        _fail("INVALID_HOUSE_STAIR_NUMBER", f"{label}: expected finite number {lower}..{upper}")
    return float(raw)


def _point(raw, label: str):
    if not isinstance(raw, (tuple, list)) or len(raw) != 2:
        _fail("INVALID_HOUSE_STAIR_POINT", f"{label} requires centimetre [x,y]")
    return (_number(raw[0], label + ".x", -10_000_000, 10_000_000),
            _number(raw[1], label + ".y", -10_000_000, 10_000_000))


def _mesh(flight, lower_z: float, rise: float, steps: int) -> tuple[dict, list[dict]]:
    """Exactly one 3D prism per tread; all vertices in world cm [x,y,z]."""
    start, unit, across, run, width = flight
    vertices, triangles, treads = [], [], []
    for i in range(steps):
        start_t, end_t = i / steps, (i + 1) / steps
        p0 = (start[0] + unit[0] * run * start_t,
              start[1] + unit[1] * run * start_t)
        p1 = (start[0] + unit[0] * run * end_t,
              start[1] + unit[1] * run * end_t)
        a = (p0[0] + across[0] * width/2,p0[1] + across[1] * width/2)
        b = (p0[0] - across[0] * width/2,p0[1] - across[1] * width/2)
        c = (p1[0] - across[0] * width/2,p1[1] - across[1] * width/2)
        d = (p1[0] + across[0] * width/2,p1[1] + across[1] * width/2)
        top_z = lower_z + (i + 1)*rise
        bottom_z = lower_z
        offset = len(vertices)
        vertices += [[*p,bottom_z] for p in (a,b,c,d)] + [
            [*p,top_z] for p in (a,b,c,d)]
        # Cap, bottom and four sides. The base is conceptual solid volume,
        # not a design for structural reinforcement or stair nosings.
        faces = ((4,5,6),(4,6,7),(0,2,1),(0,3,2),
                 (0,1,5),(0,5,4),(1,2,6),(1,6,5),
                 (2,3,7),(2,7,6),(3,0,4),(3,4,7))
        triangles += [[offset+i for i in f] for f in faces]
        treads.append({"index": i + 1, "run_fraction_start": start_t,
                       "run_fraction_end": end_t,
                       "height_cm": round(top_z, 6),
                       "top_polygon_cm": [list(p) for p in (a,b,c,d)]})
    return {"vertices_cm": vertices, "triangles": triangles,
            "source_type": "explicit_straight_stair_parametric"}, treads


def validate_stair(connection: dict, site: dict) -> dict | None:
    """Return a real stair mesh, or None if the source never declared it.

    The site *must* have passed realworld_profile.audit() first.
    No stair type, landing, location or dimension is synthesized.
    """
    profile = connection.get("stair_profile")
    if profile is None:
        return None
    if connection.get("kind") != "stair":
        _fail("HOUSE_STAIR_KIND_CONFLICT", "stair_profile is only valid for a stair")
    if not isinstance(profile, dict) or profile.get("schema") != SCHEMA:
        _fail("INVALID_HOUSE_STAIR_SCHEMA", f"expected {SCHEMA}")
    if profile.get("coordinate_basis") not in ("concept", "user_measured"):
        _fail("INVALID_COORDINATE_BASIS",
              "stair_profile requires concept or user_measured provenance")
    levels = {level["id"]: level for level in site["storeys"]}
    start_level = levels[connection["from"]]
    end_level = levels[connection["to"]]
    z0 = start_level["elevation_cm"]
    z1 = end_level["elevation_cm"]
    if z1 <= z0:
        _fail("HOUSE_STAIR_DIRECTION_UNSUPPORTED",
              "straight stair profile must run from lower level to higher level")
    run_start = _point(profile.get("run_start_cm"), "run_start_cm")
    run_end = _point(profile.get("run_end_cm"), "run_end_cm")
    width = _number(profile.get("width_cm"), "width_cm", 70, 200)
    steps = profile.get("steps")
    if type(steps) is not int or not 10 <= steps <= 40:
        _fail("INVALID_HOUSE_STAIR_STEPS",
              "stairs need 10..40 explicitly supplied steps")
    rise = (z1 - z0) / steps
    run_length = math.dist(run_start, run_end)
    going = run_length / steps
    # These are geometric / physical plausibility bounds, not an assertion
    # that arbitrary Swiss/US/EU occupancy code rules have been checked.
    if not 12 <= rise <= 20 or not 25 <= going <= 35:
        _fail("HOUSE_STAIR_GEOMETRY_UNSAFE",
              "rise must be 12..20cm and tread going 25..35cm")
    if math.dist(_point(connection["from_landing_cm"], "from_landing_cm"),run_start) > 80:
        _fail("HOUSE_STAIR_LANDING_DISCONNECTED",
              "source landing more than 80cm from bottom of flight")
    target_landing = _point(connection["to_landing_cm"], "to_landing_cm")
    platform_length = math.dist(target_landing,run_end)
    if not 10 <= platform_length <= 80:
        _fail("HOUSE_STAIR_LANDING_DISCONNECTED",
              "source-defined upper landing must be 10..80cm beyond top tread")
    platform_width=_number(profile.get("top_platform_width_cm"),
                           "top_platform_width_cm",width,250)
    platform_thickness=_number(profile.get("top_platform_thickness_cm"),
                               "top_platform_thickness_cm",8,30)

    vx=(run_end[0]-run_start[0])/run_length
    vy=(run_end[1]-run_start[1])/run_length
    lateral=(-vy,vx)
    corners=[
        (run_start[0]+lateral[0]*width/2,run_start[1]+lateral[1]*width/2),
        (run_start[0]-lateral[0]*width/2,run_start[1]-lateral[1]*width/2),
        (run_end[0]-lateral[0]*width/2,run_end[1]-lateral[1]*width/2),
        (run_end[0]+lateral[0]*width/2,run_end[1]+lateral[1]*width/2),
    ]
    lane=Polygon(corners)
    exit_direction=((target_landing[0]-run_end[0])/platform_length,
                    (target_landing[1]-run_end[1])/platform_length)
    if vx*exit_direction[0]+vy*exit_direction[1]<0.95:
        _fail("HOUSE_STAIR_EXIT_DIRECTION",
              "straight stair must lead into a physically aligned upper landing")
    platform_corners=[
      (run_end[0]+lateral[0]*platform_width/2,run_end[1]+lateral[1]*platform_width/2),
      (run_end[0]-lateral[0]*platform_width/2,run_end[1]-lateral[1]*platform_width/2),
      (target_landing[0]-lateral[0]*platform_width/2,target_landing[1]-lateral[1]*platform_width/2),
      (target_landing[0]+lateral[0]*platform_width/2,target_landing[1]+lateral[1]*platform_width/2),
    ]
    platform_poly=Polygon(platform_corners)
    if not platform_poly.is_valid or platform_poly.area<=0:
        _fail("HOUSE_STAIR_EXIT_GEOMETRY_INVALID","invalid upper landing platform")
    upper_envelope=Polygon(Boundary.parse(end_level["envelope"]).outline_cm(0.5))
    if not upper_envelope.buffer(_TOL_CM).covers(platform_poly):
        _fail("HOUSE_STAIR_EXIT_OUTSIDE","top platform extends outside upper floor envelope")
    if not lane.is_valid or lane.area <= 0:
        _fail("HOUSE_STAIR_GEOMETRY_UNSAFE", "invalid stair flight polygon")
    connector=Polygon(Boundary.parse(connection["footprint"]).outline_cm(0.5))
    if not connector.buffer(_TOL_CM).covers(lane):
        _fail("HOUSE_STAIR_OUTSIDE_CONNECTOR",
              "actual steps extend beyond validated stair connector footprint")
    openings=[Polygon(Boundary.parse(v["boundary"]).outline_cm(0.5))
              for v in end_level.get("voids", [])
              if v.get("kind") == "stairs_void"]
    if not openings or not unary_union(openings).buffer(_TOL_CM).covers(lane):
        _fail("HOUSE_STAIR_UPPER_SLAB_BLOCKED",
              "all stair steps require a real upper-storey stairwell void")
    obstacles=[]
    for level in (start_level,end_level):
        obstacles += [Polygon(Boundary.parse(o["boundary"]).outline_cm(0.5))
                      for o in level.get("fixed_obstacles", [])]
    if any(lane.intersection(o).area > 1 or platform_poly.intersection(o).area > 1
           for o in obstacles):
        _fail("HOUSE_STAIR_BLOCKED_BY_STRUCTURE",
              "actual tread geometry intersects verified fixed structure")
    mesh,treads=_mesh((run_start,(vx,vy),lateral,run_length,width), z0,rise,steps)
    # Upper landing bridge is a TRUE solid, not an invisible path above a
    # courtyard hole. Source declares its width/thickness; endpoint comes
    # from the already audited upper landing.
    offset=len(mesh["vertices_cm"])
    mesh["vertices_cm"] += [[*pt,z1-platform_thickness] for pt in platform_corners]
    mesh["vertices_cm"] += [[*pt,z1] for pt in platform_corners]
    faces=((4,5,6),(4,6,7),(0,2,1),(0,3,2),
           (0,1,5),(0,5,4),(1,2,6),(1,6,5),
           (2,3,7),(2,7,6),(3,0,4),(3,4,7))
    mesh["triangles"] += [[offset+j for j in face] for face in faces]
    return {
        "schema": SCHEMA,"status":"real_straight_treads_validated",
        "coordinate_basis": profile["coordinate_basis"],
        "from": connection["from"], "to": connection["to"],
        "run_start_cm": list(run_start),"run_end_cm": list(run_end),
        "width_cm": width,"steps": steps,
        "rise_cm": round(rise,6),"going_cm": round(going,6),
        "lower_elevation_cm": z0,"upper_elevation_cm": z1,
        "lane_polygon_cm": [list(p) for p in corners],
        "top_platform_polygon_cm":[list(p) for p in platform_corners],
        "top_platform_width_cm":platform_width,
        "top_platform_thickness_cm":platform_thickness,
        "treads":treads,"mesh":mesh,
        "not_verified": ["headroom", "handrail", "fire_egress", "local_building_codes",
                         "structural_engineering"],
    }
