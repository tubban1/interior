"""Verified geometry-only House preview for the unified Interior card.

The exact realworld.site.v1 validator is the ONLY geometry source.
Never fabricate room geometry, stair flights from connection labels,
furniture, or project credentials. Stairwell upper-level openings are
generated ONLY at the verified intersection of an explicit stair run and
the authentic analytic upper void wall. Completion remains false.
"""
from __future__ import annotations

import json

from .curved_geometry import Boundary, CurveError
from .realworld_profile import SCHEMA as SITE_SCHEMA, audit
from . import stair_geometry
from .curved_mesh import wall_mesh

SCHEMA = "interior.house.scene.v1"
MAX_PREVIEW_TRIANGLES = 24_000
MAX_OUTLINE_POINTS = 16_384
MAX_SOURCE_BYTES = 1_000_000


def _check_keys(value, allowed, name):
    if not isinstance(value,dict):
        raise CurveError("HOUSE_SOURCE_INVALID",f"{name} must be an object")
    extras=set(value)-set(allowed)
    if extras:
        raise CurveError("HOUSE_UNVERIFIED_FIELDS",
                         f"{name}: unknown mandatory properties {sorted(extras)[:4]}")


def _check_boundary(boundary,name):
    _check_keys(boundary,{"schema","coordinate_basis","segments"},name)
    for i,part in enumerate(boundary.get("segments",[]) if isinstance(
            boundary.get("segments"),list) else []):
        kind=part.get("kind") if isinstance(part,dict) else None
        permitted=({"kind","start_cm","end_cm"} if kind=="line" else
                   {"kind","center_cm","radius_cm","rotation_deg","start_deg","sweep_deg"}
                   if kind=="circle_arc" else
                   {"kind","center_cm","radius_x_cm","radius_y_cm",
                    "rotation_deg","start_deg","sweep_deg"}
                   if kind=="ellipse_arc" else {"kind"})
        _check_keys(part,permitted,f"{name}.segments[{i}]")


def _validate_site_input(site):
    try:
        encoded=json.dumps(site,allow_nan=False,separators=(",",":"),ensure_ascii=False)
    except (ValueError,TypeError) as exc:
        raise CurveError("HOUSE_SOURCE_INVALID","House source must be finite JSON") from exc
    if len(encoded.encode("utf8"))>MAX_SOURCE_BYTES:
        raise CurveError("HOUSE_SOURCE_TOO_LARGE","House source exceeds 1MB")
    _check_keys(site,{"schema","jurisdiction","required_features",
                      "storeys","vertical_connections"},"house")
    _check_keys(site.get("jurisdiction"),{"country","locality"},"jurisdiction")
    for i,level in enumerate(site.get("storeys",[]) if isinstance(site.get("storeys"),list) else []):
        _check_keys(level,{"id","elevation_cm","clear_height_cm",
                           "envelope","voids","fixed_obstacles","room_layout","facade_openings","furniture","fixtures"},f"storeys[{i}]")
        _check_boundary(level.get("envelope"),f"storeys[{i}].envelope")
        if "room_layout" in level:
            layout=level["room_layout"]
            _check_keys(layout,{"spaces","wall_thickness_cm","partition_openings"},f"storeys[{i}].room_layout")
            if not isinstance(layout.get("spaces"),list):
                raise CurveError("INVALID_HOUSE_ROOM_LAYOUT","spaces must be an array")
            for j,room in enumerate(layout["spaces"]):
                _check_keys(room,{"id","purpose","category","boundary"},f"rooms[{j}]")
                _check_boundary(room.get("boundary"),f"rooms[{j}].boundary")
        for field in ("voids","fixed_obstacles"):
            for j,obj in enumerate(level.get(field,[]) if isinstance(level.get(field),list) else []):
                _check_keys(obj,{"id","kind","boundary"},f"{field}[{j}]")
                _check_boundary(obj.get("boundary"),f"{field}[{j}].boundary")
    for i,c in enumerate(site.get("vertical_connections",[])
                         if isinstance(site.get("vertical_connections"),list) else []):
        _check_keys(c,{"id","kind","from","to","footprint",
                       "from_landing_cm","to_landing_cm","stair_run"},f"vertical_connections[{i}]")
        _check_boundary(c.get("footprint"),f"vertical_connections[{i}].footprint")


def _surface(boundary_source: dict) -> dict:
    boundary = Boundary.parse(boundary_source, min_area_cm2=100)
    # The measured/agent concept analytic edges are authoritative; the
    # triangulated 2D outline is display-only, at max 0.5cm chord error.
    outline = boundary.outline_cm(0.5)
    if len(outline) > MAX_OUTLINE_POINTS:
        raise CurveError("HOUSE_PREVIEW_GEOMETRY_LIMIT",
                         "too many display vertices")
    walls = []
    for i, part in enumerate(boundary.primitives):
        edge = {
            "id": f"exterior_{i + 1}",
            "kind": "exterior",
            "start_cm": list(part.start),
            "end_cm": list(part.end),
            "mid_cm": list(part.point(0.5)),
            "length_cm": round(part.length_cm(), 6),
        }
        if part.kind == "circle_arc":
            edge["curve"] = {"kind": part.kind, "radius_cm": part.rx,
                             "sweep_deg": round(part.sweep * 180 / 3.141592653589793, 7)}
        if part.kind == "ellipse_arc":
            edge["curve"] = {"kind": part.kind,
                             "radius_x_cm": part.rx, "radius_y_cm": part.ry,
                             "rotation_deg": round(part.rotation * 180 / 3.141592653589793, 7),
                             "sweep_deg": round(part.sweep * 180 / 3.141592653589793, 7)}
        walls.append(edge)
    return {"outline_cm": outline, "exterior_walls": walls,
            "coordinate_basis": boundary.coordinate_basis,
            "analytic_area_m2": round(boundary.area_m2, 6)}


def build(site: dict, *, required_outline_kind: str | None = None, design_scope: str = "house") -> dict:
    """Return physical multi-storey geometry, *not* a finished editable house.

    A mandatory user shape is independently checked against the actual
    validated surface family. Unknown/unsupported requirements fail closed.
    """
    if not isinstance(site, dict) or site.get("schema") != SITE_SCHEMA:
        raise CurveError("INVALID_REALWORLD_SITE_SCHEMA", f"expected {SITE_SCHEMA}")
    _validate_site_input(site)
    if design_scope not in {"room","home","project","house"}:
        raise CurveError("INVALID_ANALYTIC_SCOPE", "Unknown analytic design scope")
    if design_scope != "house":
        if not isinstance(site.get("storeys"),list) or len(site["storeys"]) != 1 or not isinstance(site["storeys"][0],dict) or site.get("vertical_connections") != []:
            raise CurveError("INVALID_ANALYTIC_SCOPE", "Room/Home/Project analytic input requires a single floor without vertical connections")
        layout=site["storeys"][0].get("room_layout")
        spaces=layout.get("spaces",[]) if isinstance(layout,dict) else []
        if not isinstance(spaces,list) or (design_scope=="room" and len(spaces)!=1) or (design_scope=="home" and len(spaces)<2) or not spaces:
            raise CurveError("INVALID_ANALYTIC_SCOPE", "Declare exactly one Room space, multiple Home spaces or at least one Project space")
    result = audit(site, include_meshes=True)
    allowed = {"ellipse", "elliptical", "circle", "circular",
               "curved", "semicircular", "rectilinear", None}
    if required_outline_kind not in allowed:
        raise CurveError("UNSUPPORTED_REQUIRED_OUTLINE",
                         "unrecognized mandatory outside shape")
    if sum(len(s["furniture"])+len(s["fixtures"]) for s in result["storeys"]) > 120:
        raise CurveError("HOUSE_FURNITURE_LIMIT", "whole House supports up to 120 published models")
    levels = []
    triangle_count = 0
    coordinate_origins = set()
    for s in result["storeys"]:
        level = next(item for item in site["storeys"] if item["id"] == s["id"])
        shape = _surface(level["envelope"])
        coordinate_origins.add(shape["coordinate_basis"])
        family = s["shape"]["family"]
        if required_outline_kind in ("ellipse", "elliptical") and family != "ellipse":
            raise CurveError("HOUSE_MANDATORY_SHAPE_MISMATCH",
                             f"{s['id']} is {family}, not a full ellipse")
        if required_outline_kind in ("circle", "circular") and family != "circle":
            raise CurveError("HOUSE_MANDATORY_SHAPE_MISMATCH",
                             f"{s['id']} is {family}, not a full circle")
        if required_outline_kind == "semicircular":
            primitives = Boundary.parse(level["envelope"]).primitives
            semicircular = (len(primitives) == 2 and
                            sum(1 for p in primitives
                                if p.kind == "circle_arc" and abs(abs(p.sweep) - 3.141592653589793) < 1e-5) == 1)
            if not semicircular:
                raise CurveError("HOUSE_MANDATORY_SHAPE_MISMATCH",
                                 f"{s['id']} is not a semicircle")
        if required_outline_kind == "curved" and not s["shape"]["has_curves"]:
            raise CurveError("HOUSE_MANDATORY_SHAPE_MISMATCH",
                             f"{s['id']} has no analytic curve")
        if required_outline_kind == "rectilinear" and s["shape"]["has_curves"]:
            raise CurveError("HOUSE_MANDATORY_SHAPE_MISMATCH",
                             f"{s['id']} is curved, not rectilinear")
        geometry = result["3d_mesh_preview"][s["id"]]
        subvoids = []
        for v in level.get("voids", []):
            item = {"id": v["id"], "kind": v["kind"], **_surface(v["boundary"])}
            coordinate_origins.add(item["coordinate_basis"])
            subvoids.append(item)
        fixed = []
        for obj in level.get("fixed_obstacles", []):
            item = {"id": obj["id"], "kind": obj["kind"], **_surface(obj["boundary"])}
            coordinate_origins.add(item["coordinate_basis"])
            fixed.append(item)
        all_meshes = [geometry["floor"], geometry["outer_walls"],
                      *(x["mesh"] for x in geometry["partitions"]),
                      *(x["mesh"] for x in geometry["void_walls"]),
                      *(x["mesh"] for x in geometry["fixed_obstacle_volumes"])]
        for mesh in all_meshes:
            triangle_count += len(mesh.get("triangles", []))
            if triangle_count > MAX_PREVIEW_TRIANGLES:
                raise CurveError("HOUSE_PREVIEW_GEOMETRY_LIMIT",
                                 "3D preview requires more than 24,000 triangles")
        graph=s.get("room_graph")
        if graph:
            coordinate_origins.update(room["boundary"]["coordinate_basis"] for room in graph["rooms"])
        levels.append({
            **({"room_graph":graph} if graph else {}),
            "id": s["id"], "name": s["id"].replace("_", " ").title(),
            "elevation_cm": s["elevation_cm"], "clear_height_cm": s["clear_height_cm"],
            "gross_area_m2": s["gross_area_m2"], "floor_area_m2": s["floor_area_m2"],
            "shape": s["shape"], **shape,
            "voids": subvoids, "fixed_obstacles": fixed,
            "furniture": s["furniture"], "fixtures":s["fixtures"], "facade_openings": s["facade_openings"], "clearance_audit": s["clearance_audit"],
            "mesh": geometry,
            "verified": "geometry_only",
        })
    levels.sort(key=lambda s: s["elevation_cm"])
    connector_specs = {c["id"]: c for c in site["vertical_connections"]}
    connections = []
    level_map={item["id"]:item for item in result["storeys"]}
    verified_stairs=0
    stairwell_exits={}
    for row in result["vertical_connections"]:
        spec=connector_specs[row["id"]]
        footprint = _surface(spec["footprint"])
        coordinate_origins.add(footprint["coordinate_basis"])
        flight=stair_geometry.build(spec,level_map,site)
        if flight is not None:
            exit_data=stair_geometry.exit_opening(spec,level_map,site)
            flight["upper_exit_opening"]=exit_data
            stairwell_exits.setdefault((exit_data["upper_level_id"],
                                        exit_data["void_id"]),[]).append(
                                            exit_data["opening"])
            triangle_count+=len(flight["mesh"]["triangles"])
            if triangle_count>MAX_PREVIEW_TRIANGLES:
                raise CurveError("HOUSE_PREVIEW_GEOMETRY_LIMIT",
                                 "3D stair treads exceed mesh limit")
            verified_stairs+=1
        connections.append({**row, **{
            "outline_cm": footprint["outline_cm"],
            "kind": row["kind"],
            "geometry_status": flight["geometry_status"] if flight else
                               "footprint_and_landings_only",
            "stair_run": flight,
        }})
    # The original wall_mesh from realworld.audit has SOLID stairs_void
    # perimeter. When actual treads meet an upper landing, rebuild only the
    # corresponding analytic void wall with an exact door-sized gap. Deleting
    # the entire wall would fabricate a collision-free staircase.
    for level in levels:
        sid=level["id"]
        source=next(row for row in site["storeys"] if row["id"]==sid)
        specs={row["id"]:row for row in source.get("voids",[])}
        for row in level["mesh"]["void_walls"]:
            openings=stairwell_exits.get((sid,row["id"]))
            if not openings:continue
            original=Boundary.parse(specs[row["id"]]["boundary"],
                                    min_area_cm2=100)
            mesh=wall_mesh(original,height_cm=level["clear_height_cm"],
                           openings=openings)
            for vertex in mesh["vertices_cm"]:
                vertex[2]+=level["elevation_cm"]
            triangle_count+=len(mesh["triangles"])-len(row["mesh"]["triangles"])
            if triangle_count>MAX_PREVIEW_TRIANGLES:
                raise CurveError("HOUSE_PREVIEW_GEOMETRY_LIMIT",
                                 "Stairwell passage mesh exceeds complexity limit")
            row["mesh"]=mesh
            row["stair_exit_openings"]=openings
    return {
        "schema": SCHEMA, "ok": True, "saved": False,
        "scope": design_scope, "status": "geometry_validated_only",
        "full_3d_complete": False, "release_approved": False,
        "project_id": None, "editable": False,
        "plan_basis": ("user_measured" if coordinate_origins == {"user_measured"}
                       else "agent_concept" if coordinate_origins == {"concept"}
                       else "mixed_declared_sources"),
        "levels": levels,
        "vertical_connections": connections,
        "verified_straight_stair_flights":verified_stairs,
        "features": result["features"],
        "totals": result["totals"],
        "jurisdiction": result["jurisdiction"],
        "outstanding_gates": result["outstanding_gates"],
        "warning": ("Validated architecture, with 3D stair treads ONLY when an "
                    "explicit straight stair run passes geometry checks. "
                    "Authored interior partition meshes and openings are geometry only; egress, "
                    "authored floor furniture and explicitly installed fixtures use reviewed GLBs with conservative bounds; opening products are static and require exact straight host dimensions; "
                    "stair handrails and local building-code compliance unverified."),
    }
