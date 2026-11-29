"""Verified straight-flight 3D stairs for an explicitly measured House.

No arbitrary 'stairs' icon is sufficient. A flight is built ONLY from
source-declared measured route, physical width, riser count, real level
elevations, a cleared upper slab opening and a wholly covered footprint.

This establishes walkable 3D geometry, not Swiss/other building-code approval.
Switchback, spiral stairs and lifts require different certified primitives.
"""
from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon, Point

from .curved_geometry import Boundary, CurveError


def _real(v, name, low, high):
    if type(v) not in (int, float) or not math.isfinite(v) or not low <= v <= high:
        raise CurveError("INVALID_STAIR_GEOMETRY", f"{name} must be finite, {low}..{high}")
    return float(v)


def _point(p, name):
    if not isinstance(p, list) or len(p) != 2:
        raise CurveError("INVALID_STAIR_GEOMETRY", f"{name} requires [x,y] centimetres")
    return [_real(p[0], name + ".x", -10_000_000, 10_000_000),
            _real(p[1], name + ".y", -10_000_000, 10_000_000)]


def _mesh_for_steps(start, end, width, count, zbottom, rise):
    dx, dy = (end[0] - start[0]) / count, (end[1] - start[1]) / count
    run = math.hypot(dx, dy)
    ux, uy = dx / run, dy / run
    nx, ny = -uy * width / 2, ux * width / 2
    vertices, triangles = [], []
    # Each step is a REAL raised solid; all dimensions derive from a validated
    # path and are not placeholders/visual representations of a fictitious stair.
    faces = ((0, 2, 1), (0, 3, 2),  # bottom
             (4, 5, 6), (4, 6, 7),  # tread
             (0, 1, 5), (0, 5, 4),
             (1, 2, 6), (1, 6, 5),
             (2, 3, 7), (2, 7, 6),
             (3, 0, 4), (3, 4, 7))
    for i in range(count):
        a = [start[0] + i * dx, start[1] + i * dy]
        b = [a[0] + dx, a[1] + dy]
        plane = [[a[0] + nx, a[1] + ny],
                 [b[0] + nx, b[1] + ny],
                 [b[0] - nx, b[1] - ny],
                 [a[0] - nx, a[1] - ny]]
        ztop = zbottom + rise * (i + 1) / count
        offset = len(vertices)
        vertices.extend([[*p, zbottom] for p in plane])
        vertices.extend([[*p, ztop] for p in plane])
        triangles.extend([[offset + a, offset + b, offset + c] for a, b, c in faces])
    return {"vertices_cm": vertices, "triangles": triangles}


def build(spec: dict, connection: dict, site: dict) -> dict:
    if not isinstance(spec, dict) or set(spec) != {
        "kind", "run_start_cm", "run_end_cm", "width_cm", "riser_count"
    } or spec["kind"] != "straight_flight":
        raise CurveError("INVALID_STAIR_GEOMETRY",
                         "Expected straight_flight with explicit run endpoints, width and riser count")
    if connection.get("kind") != "stair":
        raise CurveError("STAIR_GEOMETRY_CONNECTOR_MISMATCH", "Only stair connectors can hold flights")
    levels = {s["id"]: s for s in site["storeys"]}
    lower, upper = levels[connection["from"]], levels[connection["to"]]
    zbottom, ztop = lower["elevation_cm"], upper["elevation_cm"]
    if ztop <= zbottom:
        raise CurveError("STAIR_DIRECTION_INVALID",
                         "Straight flight source must run from lower to upper elevation")
    start = _point(spec["run_start_cm"], "run_start_cm")
    end = _point(spec["run_end_cm"], "run_end_cm")
    width = _real(spec["width_cm"], "width_cm", 75, 250)
    count = spec["riser_count"]
    if type(count) is not int or not 4 <= count <= 60:
        raise CurveError("INVALID_STAIR_GEOMETRY", "riser_count must be an integer 4..60")
    run = math.dist(start, end)
    height = float(ztop - zbottom)
    step_depth, riser_height = run / count, height / count
    # Physical plausibility guards, not a substitute for jurisdiction code.
    if not 24 <= step_depth <= 36 or not 10 <= riser_height <= 21:
        raise CurveError("STAIR_RISE_RUN_UNSAFE",
                         "Stair flight requires 24..36 cm run per tread and 10..21 cm rise")
    if math.dist(start, connection["from_landing_cm"]) > 100:
        raise CurveError("STAIR_LANDING_DISCONNECTED", "Bottom landing misses flight start")
    if math.dist(end, connection["to_landing_cm"]) > 100:
        raise CurveError("STAIR_LANDING_DISCONNECTED", "Top landing misses flight end")
    centerline = LineString([start, end])
    # Use real width, not a single line that could cut through columns or walls.
    corridor = centerline.buffer(width / 2, cap_style=2, join_style=2)
    footprint = Polygon(Boundary.parse(connection["footprint"]).outline_cm(.5))
    if not footprint.buffer(.5).covers(corridor):
        raise CurveError("STAIR_FLIGHT_OUTSIDE", "Entire flight width must fit its validated connector footprint")
    if not Polygon(Boundary.parse(lower["envelope"]).outline_cm(.5)).buffer(.5).covers(corridor):
        raise CurveError("STAIR_FLIGHT_OUTSIDE", "Stair flight falls outside lower level envelope")
    if not Polygon(Boundary.parse(upper["envelope"]).outline_cm(.5)).buffer(.5).covers(corridor):
        raise CurveError("STAIR_FLIGHT_OUTSIDE", "Stair flight falls outside upper level envelope")
    upper_openings = [v for v in upper.get("voids", []) if v.get("kind") in
                      ("stairs_void", "atrium", "shaft")]
    if not any(Polygon(Boundary.parse(v["boundary"]).outline_cm(.5)).buffer(.5).covers(corridor)
               for v in upper_openings):
        raise CurveError("STAIR_UPPER_SLAB_BLOCKED",
                         "Complete stair flight must fit inside one real upper slab opening")
    for level in (lower, upper):
        for solid in level.get("fixed_obstacles", []):
            poly = Polygon(Boundary.parse(solid["boundary"]).outline_cm(.5))
            if poly.intersection(corridor).area > 1:
                raise CurveError("STAIR_STRUCTURE_COLLISION",
                                 "Flight width intersects permanent structure")
    mesh = _mesh_for_steps(start, end, width, count, zbottom, height)
    return {
        "kind": "straight_flight",
        "from": connection["from"], "to": connection["to"],
        "run_start_cm": start, "run_end_cm": end,
        "start_elevation_cm": zbottom, "end_elevation_cm": ztop,
        "width_cm": width, "riser_count": count,
        "run_cm": round(run, 5), "rise_cm": height,
        "tread_depth_cm": round(step_depth, 5),
        "riser_height_cm": round(riser_height, 5),
        "vertical_3d_geometry_verified": True,
        "local_building_code_verified": False,
        "mesh": mesh,
    }
