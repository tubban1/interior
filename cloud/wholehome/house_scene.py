"""Verified geometry-only House preview for the unified Interior card.

The exact realworld.site.v1 validator is the ONLY geometry source.
Never fabricate rooms, stairs, door openings, furniture, materials or editable
project credentials. Completeness is explicit and never true here.
"""
from __future__ import annotations

from .curved_geometry import Boundary, CurveError
from .realworld_profile import SCHEMA as SITE_SCHEMA, audit
from .house_stairs import validate_stair

SCHEMA = "interior.house.scene.v1"
MAX_PREVIEW_TRIANGLES = 24_000
MAX_OUTLINE_POINTS = 16_384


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


def build(site: dict, *, required_outline_kind: str | None = None) -> dict:
    """Return physical multi-storey geometry, *not* a finished editable house.

    A mandatory user shape is independently checked against the actual
    validated surface family. Unknown/unsupported requirements fail closed.
    """
    if not isinstance(site, dict) or site.get("schema") != SITE_SCHEMA:
        raise CurveError("INVALID_REALWORLD_SITE_SCHEMA", f"expected {SITE_SCHEMA}")
    result = audit(site, include_meshes=True)
    allowed = {"ellipse", "elliptical", "circle", "circular",
               "curved", "semicircular", "rectilinear", None}
    if required_outline_kind not in allowed:
        raise CurveError("UNSUPPORTED_REQUIRED_OUTLINE",
                         "unrecognized mandatory outside shape")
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
                      *(x["mesh"] for x in geometry["void_walls"]),
                      *(x["mesh"] for x in geometry["fixed_obstacle_volumes"])]
        for mesh in all_meshes:
            triangle_count += len(mesh.get("triangles", []))
            if triangle_count > MAX_PREVIEW_TRIANGLES:
                raise CurveError("HOUSE_PREVIEW_GEOMETRY_LIMIT",
                                 "3D preview requires more than 24,000 triangles")
        levels.append({
            "id": s["id"], "name": s["id"].replace("_", " ").title(),
            "elevation_cm": s["elevation_cm"], "clear_height_cm": s["clear_height_cm"],
            "gross_area_m2": s["gross_area_m2"], "floor_area_m2": s["floor_area_m2"],
            "shape": s["shape"], **shape,
            "voids": subvoids, "fixed_obstacles": fixed,
            "mesh": geometry,
            "verified": "geometry_only",
        })
    levels.sort(key=lambda s: s["elevation_cm"])
    connector_specs = {c["id"]: c for c in site["vertical_connections"]}
    connections = []
    for row in result["vertical_connections"]:
        source = connector_specs[row["id"]]
        footprint = _surface(source["footprint"])
        coordinate_origins.add(footprint["coordinate_basis"])
        explicit_stair = validate_stair(source, site)
        if explicit_stair is not None:
            coordinate_origins.add(explicit_stair["coordinate_basis"])
            triangle_count += len(explicit_stair["mesh"]["triangles"])
            if triangle_count > MAX_PREVIEW_TRIANGLES:
                raise CurveError("HOUSE_PREVIEW_GEOMETRY_LIMIT",
                                 "3D stair needs more than 24,000 triangles")
        connections.append({**row, **{
            "outline_cm": footprint["outline_cm"],
            "kind": row["kind"],
            "geometry_status": ("real_straight_treads_validated" if explicit_stair
                                else "footprint_and_landings_only"),
            "stair": explicit_stair,
        }})
    return {
        "schema": SCHEMA, "ok": True, "saved": False,
        "scope": "house", "status": "geometry_validated_only",
        "full_3d_complete": False, "release_approved": False,
        "project_id": None, "editable": False,
        "plan_basis": ("user_measured" if coordinate_origins == {"user_measured"}
                       else "agent_concept" if coordinate_origins == {"concept"}
                       else "mixed_declared_sources"),
        "levels": levels,
        "vertical_connections": connections,
        "features": result["features"],
        "totals": result["totals"],
        "jurisdiction": result["jurisdiction"],
        "outstanding_gates": result["outstanding_gates"],
        "warning": ("Verified structural floor geometry, explicit connector footprints, "
                    "and only source-declared physically validated straight stair "
                    "treads. Stair geometry does NOT certify railings/headroom/building "
                    "code or imply missing steps are modeled. Furniture, room "
                    "layout, doors/windows and full compliance are not verified."),
    }
