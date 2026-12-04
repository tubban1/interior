"""C1 parametric curved home topology and real terrace classification.

New project schema only; no backwards-compatibility layer or rectangle fallback.
Coordinates are cm. Shapely is used for bounded 2D topological validation,
while the parametric source and Green-theorem areas remain authoritative.
This module deliberately does not claim all legacy V1 G1-G8 have been reworked.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

from .curved_geometry import Boundary, CurveError, Primitive
from .curved_mesh import floor_mesh, wall_mesh

SCHEMA = "interior.curved.project.v1"
_ID = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
_MAX_SPACES = 24
_TOPOLOGY_TOL_CM = 0.5
_AREA_CLOSURE_TOL = 0.005


def _fail(code: str, message: str):
    raise CurveError(code, message)


def _poly(boundary: Boundary, *, minimum_area_cm2: float = 1000) -> Polygon:
    p = Polygon(boundary.outline_cm(0.25))
    if p.is_empty or not p.is_valid or p.area < minimum_area_cm2:
        _fail("INVALID_CURVED_POLYGON", "curved boundary has invalid sampled topology")
    sample_error = abs(p.area - boundary.area_m2 * 10000) / (boundary.area_m2 * 10000)
    if sample_error > 0.001:
        _fail("CURVED_MESH_AREA_ERROR", "sampled topology differs too far from analytic area")
    return p


def _atomic_wall_parts(boundary: Boundary, segments: list, line_endpoints: tuple):
    """Split straight walls at exact shared endpoints, including T-junctions.

    Analytic arcs remain unchanged; their partial-overlap normalization is a
    separate gate. Never snap an offset or non-collinear wall onto another.
    """
    for primitive, raw in zip(boundary.primitives, segments):
        if primitive.kind != "line":
            yield primitive, raw
            continue
        ax, ay = primitive.start
        bx, by = primitive.end
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        cuts = [0.0, 1.0]
        for x, y in line_endpoints:
            if not (min(ax, bx)-1e-6 <= x <= max(ax, bx)+1e-6 and
                    min(ay, by)-1e-6 <= y <= max(ay, by)+1e-6):
                continue
            if abs((x-ax)*dy-(y-ay)*dx)/length > 1e-6:
                continue
            t = ((x-ax)*dx+(y-ay)*dy)/(length*length)
            if 0.01/length < t < 1-0.01/length:
                cuts.append(t)
        cuts.sort()
        distinct = [cuts[0]]
        for t in cuts[1:]:
            if (t-distinct[-1])*length > 1e-6:
                distinct.append(t)
        if len(distinct) == 2:
            yield primitive, raw
            continue
        for a, b in zip(distinct, distinct[1:]):
            if (b-a)*length <= 0.01:
                _fail("CURVED_WALL_SPLIT_TOO_SMALL", "shared wall breakpoints are too close")
            part = {"kind": "line", "start_cm": list(primitive.point(a)),
                    "end_cm": list(primitive.point(b))}
            yield Primitive.parse(part), part


def build(project: dict, *, meshes: bool = False, excluded_boundaries: tuple = ()) -> dict:
    """Validate connected analytic room boundaries inside a real curved shell.

    Each indoor room must supply its own analytic closed boundary. All rooms
    collectively tile the indoor residential shell (within 0.5% of area), with
    no hidden overlap. Terraces are separate outdoor spaces and must adjoin
    the original curved facade along >=75 cm of physical boundary.
    """
    if not isinstance(project, dict) or project.get("schema") != SCHEMA:
        _fail("INVALID_CURVED_PROJECT_SCHEMA", f"expected {SCHEMA}")
    shell = Boundary.parse(project.get("residential_shell"))
    shell_poly = _poly(shell)
    # House passes only already audited void/obstacle source. Recheck the
    # exclusion geometry here so the shared room graph cannot overstate area.
    if excluded_boundaries and meshes:
        _fail("CURVED_EXCLUDED_MESH_UNSUPPORTED", "room mesh with excluded areas is not implemented")
    exclusions = []
    for raw in excluded_boundaries:
        excluded = Boundary.parse(raw, min_area_cm2=100)
        ep = _poly(excluded, minimum_area_cm2=99)
        if ep.difference(shell_poly.buffer(_TOPOLOGY_TOL_CM)).area > 1:
            _fail("CURVED_EXCLUSION_OUTSIDE", "excluded area lies outside the shell")
        if any(ep.intersection(previous).area > 1 for _, previous in exclusions):
            _fail("CURVED_EXCLUSION_OVERLAP", "excluded areas overlap")
        exclusions.append((excluded, ep))
    excluded_area_m2 = sum(b.area_m2 for b, _ in exclusions)
    usable_shell = shell_poly.difference(unary_union([ep for _, ep in exclusions])) if exclusions else shell_poly
    usable_area_m2 = shell.area_m2 - excluded_area_m2
    if usable_area_m2 <= 0:
        _fail("CURVED_NO_USABLE_AREA", "excluded areas exhaust the shell")
    specs = project.get("spaces")
    if not isinstance(specs, list) or not 1 <= len(specs) <= _MAX_SPACES:
        _fail("INVALID_CURVED_SPACES", "must provide 1..24 analytic spaces")
    wall_thickness_cm = project.get("wall_thickness_cm", 20.0)
    if type(wall_thickness_cm) not in (int, float) or not math.isfinite(wall_thickness_cm) or not 5 <= wall_thickness_cm <= 60:
        _fail("INVALID_CURVED_WALL_THICKNESS", "wall thickness must be 5..60 cm")
    by_id = {}
    indoor = []
    source_indoor = []
    outside = []
    for item in specs:
        if not isinstance(item, dict):
            _fail("INVALID_CURVED_SPACE", "space must be an object")
        sid = item.get("id")
        if not isinstance(sid, str) or not _ID.fullmatch(sid) or sid in by_id:
            _fail("INVALID_CURVED_SPACE_ID", "each space needs one unique valid id")
        category = item.get("category")
        if category not in ("indoor", "terrace"):
            _fail("INVALID_CURVED_SPACE_CATEGORY", "category must be indoor or terrace")
        purpose = item.get("purpose")
        if not isinstance(purpose, str) or not purpose.strip() or len(purpose) > 120:
            _fail("INVALID_CURVED_PURPOSE", "space purpose is required")
        boundary = Boundary.parse(item.get("boundary"))
        poly = _poly(boundary)
        room_excluded_area_m2 = 0.0
        if category == "indoor":
            if poly.difference(shell_poly.buffer(_TOPOLOGY_TOL_CM)).area > 1.0:
                _fail("CURVED_ROOM_OUTSIDE_SHELL", f"{sid} is not inside the residence")
            source_indoor.append((sid, poly))
            contained = []
            for eb, ep in exclusions:
                if poly.intersection(ep).area <= 1:
                    continue
                if ep.difference(poly).area > 1:
                    _fail("CURVED_ROOM_CROSSES_EXCLUSION", f"{sid} crosses a structural exclusion")
                contained.append(ep)
                room_excluded_area_m2 += eb.area_m2
            if contained:
                poly = poly.difference(unary_union(contained))
            if poly.is_empty or poly.geom_type != "Polygon" or poly.area < 1000:
                _fail("CURVED_ROOM_USABLE_FOOTPRINT_INVALID", f"{sid} has no connected usable footprint")
            indoor.append((sid, poly))
        else:
            if poly.intersection(shell_poly.buffer(-_TOPOLOGY_TOL_CM)).area > 1.0:
                _fail("TERRACE_OVERLAPS_INDOOR", f"{sid} intrudes into the residence")
            # Sampled curved arcs must be within 0.5cm of the true facade.
            contact = poly.boundary.intersection(
                shell_poly.boundary.buffer(_TOPOLOGY_TOL_CM)).length
            if contact < 75.0:
                _fail("TERRACE_NOT_CONNECTED", f"{sid} does not touch the true facade")
            outside.append((sid, poly))
        by_id[sid] = {
            "id": sid, "purpose": purpose, "category": category,
            "boundary": boundary, "poly": poly,
            "gross_area_m2": boundary.area_m2 - room_excluded_area_m2,
            "excluded_area_m2": room_excluded_area_m2,
            "net_area_m2": round(poly.buffer(-wall_thickness_cm / 2).area / 10000, 5),
        }

    if not indoor:
        _fail("NO_INDOOR_SPACES", "residential shell must contain indoor rooms")
    for rows in (source_indoor, outside):
        for idx, (a, ap) in enumerate(rows):
            for b, bp in rows[idx + 1:]:
                if ap.intersection(bp).area > 1.0:
                    _fail("CURVED_ROOM_OVERLAP", f"spaces {a} and {b} overlap physically")
    union = unary_union([p for _, p in indoor])
    delta = usable_shell.symmetric_difference(union).area
    if delta / usable_shell.area > _AREA_CLOSURE_TOL:
        _fail("CURVED_ROOM_TILING", "indoor rooms do not tile the curved shell")
    # Use analytic source areas for the actual total, not the shell bounding box.
    sum_analytic = sum(by_id[sid]["gross_area_m2"] for sid, _ in indoor)
    if abs(sum_analytic - usable_area_m2) / usable_area_m2 > _AREA_CLOSURE_TOL:
        _fail("CURVED_ROOM_AREA_CLOSURE", "sum of indoor analytic areas differs from shell")

    # One physical wall per geometrically identical analytic line/arc,
    # even when two room boundaries specify opposite traversal directions.
    # The original analytic source survives in wall.geometry, not a rectangle.
    wall_registry = {}
    line_endpoints = tuple(sorted({
        point for row in by_id.values()
        for primitive in row["boundary"].primitives if primitive.kind == "line"
        for point in (primitive.start, primitive.end)
    }))
    for item in specs:
        sid = item["id"]
        boundary = by_id[sid]["boundary"]
        for primitive, raw in _atomic_wall_parts(boundary, item["boundary"]["segments"], line_endpoints):
            trace = tuple(tuple(round(float(v), 3) for v in primitive.point(t))
                          for t in (0, 0.25, 0.5, 0.75, 1))
            key = (primitive.kind, min(trace, tuple(reversed(trace))))
            fingerprint = hashlib.sha256(json.dumps(key).encode("utf-8")).hexdigest()[:16]
            wall_id = "cw_" + fingerprint
            if wall_id not in wall_registry:
                wall_registry[wall_id] = {
                    "id": wall_id, "kind": primitive.kind,
                    "geometry": raw, "length_cm": round(primitive.length_cm(), 4),
                    "spaces": [], "thickness_cm": wall_thickness_cm,
                    "_primitive": primitive,
                }
            wall_registry[wall_id]["spaces"].append(sid)
            if len(wall_registry[wall_id]["spaces"]) > 2:
                _fail("CURVED_WALL_TRIPLE_CLAIM",
                      f"physical wall {wall_id} cannot belong to three rooms")
    adjacencies = []
    for i, (a, ap) in enumerate(indoor + outside):
        for b, bp in (indoor + outside)[i + 1:]:
            shared_length = ap.boundary.intersection(bp.boundary.buffer(_TOPOLOGY_TOL_CM)).length
            if shared_length >= 75:
                walls_for_pair = sorted(w["id"] for w in wall_registry.values()
                                        if set(w["spaces"]) == {a, b})
                if not walls_for_pair:
                    _fail("CURVED_SHARED_WALL_MISSING",
                          f"{a} and {b} touch but share no identical parametric wall")
                adjacencies.append({"between": [a, b],
                                    "wall_ids": walls_for_pair,
                                    "shared_length_cm": round(shared_length, 3)})
    for sid, _ in outside:
        if not any(sid in a["between"] for a in adjacencies):
            _fail("TERRACE_WITHOUT_ACCESS_WALL", f"{sid} has no shared facade with an indoor room")

    openings = []
    for item in project.get("facade_openings", []):
        if not isinstance(item, dict):
            _fail("INVALID_CURVED_OPENING", "opening must be an object")
        kind = item.get("kind")
        if kind not in ("window", "door", "arch", "french_window"):
            _fail("INVALID_CURVED_OPENING", "unknown opening kind")
        start, width = item.get("offset_cm"), item.get("width_cm")
        if type(start) not in (int, float) or type(width) not in (int, float):
            _fail("INVALID_CURVED_OPENING", "opening offset and width must be numeric")
        if not math.isfinite(start) or not math.isfinite(width):
            _fail("INVALID_CURVED_OPENING", "opening dimensions must be finite")
        if kind != "window" and (width < 75 or item.get("sill_cm", 0) != 0):
            _fail("CURVED_PASSAGE_UNSAFE",
                  "passable opening must be >=75cm wide with zero sill")
        detail = shell.opening(start, width, height_cm=item.get("height_cm", 210),
                               sill_cm=item.get("sill_cm", 0))
        midpoint = Point(detail["midpoint"]["point_cm"])
        adjacent = [sid for sid, poly in (indoor + outside)
                    if poly.boundary.distance(midpoint) <= _TOPOLOGY_TOL_CM * 2]
        if not any(sid in dict(indoor) for sid in adjacent):
            _fail("CURVED_OPENING_WITHOUT_ROOM", "opening not anchored to any interior space")
        if kind != "window" and item.get("to_terrace"):
            terrace = item["to_terrace"]
            if terrace not in dict(outside) or terrace not in adjacent:
                _fail("CURVED_TERRACE_ACCESS_MISSING", "opening is not physically connected to the terrace")
        wall_candidates = []
        for wall in wall_registry.values():
            if any(sid in adjacent for sid in wall["spaces"]):
                primitive = wall["_primitive"]
                if LineString(primitive.sampled(0.25)).distance(midpoint) <= 1.0:
                    wall_candidates.append(wall["id"])
        if not wall_candidates:
            _fail("CURVED_OPENING_WALL_MISSING", "facade opening has no real wall segment")
        opening_id = item.get("id")
        if not isinstance(opening_id, str) or not _ID.fullmatch(opening_id):
            _fail("INVALID_CURVED_OPENING_ID", "opening must have a valid unique id")
        if any(op["id"] == opening_id for op in openings):
            _fail("DUPLICATE_CURVED_OPENING_ID", "opening ids must be unique")
        openings.append({"id": opening_id, "kind": kind, "rooms": adjacent,
                         "wall_id": sorted(wall_candidates)[0], **detail})
    for sid, _ in outside:
        if not any(op["kind"] in ("door", "arch", "french_window")
                   and sid in op["rooms"] for op in openings):
            _fail("TERRACE_WITHOUT_PASSAGE",
                  f"terrace {sid} has no real passable facade opening")
    openings_sorted = sorted(openings, key=lambda op: op["offset_cm"])
    for a, b in zip(openings_sorted, openings_sorted[1:]):
        if a["offset_cm"] + a["width_cm"] > b["offset_cm"] + 1e-6:
            _fail("OVERLAPPING_CURVED_OPENINGS", "facade openings overlap")

    rooms = [
        {"id": sid, "purpose": data["purpose"], "category": data["category"],
         "area_m2": round(data["gross_area_m2"], 5),
         "excluded_area_m2": round(data["excluded_area_m2"], 5),
         "net_area_m2": data["net_area_m2"],
         "boundary": project["spaces"][i]["boundary"],
         "outline_render_cm": data["boundary"].outline_cm(0.5)}
        for i, (sid, data) in enumerate(by_id.items())
    ]
    output = {
        "schema": SCHEMA, "ok": True, "shape": "parametric_curved",
        "source_basis": shell.coordinate_basis,
        "residential_shell": project["residential_shell"],
        "gross_indoor_area_m2": round(shell.area_m2, 5),
        "gross_terrace_area_m2": round(sum(by_id[sid]["gross_area_m2"] for sid, _ in outside), 5),
        "usable_indoor_area_m2": round(usable_area_m2, 5),
        "excluded_area_m2": round(excluded_area_m2, 5),
        "area_closure_error_ratio": round(delta / usable_shell.area, 6),
        "rooms": rooms, "shared_wall_adjacencies": adjacencies,
        "walls": [{k: v for k, v in wall.items() if k != "_primitive"}
                  for wall in sorted(wall_registry.values(), key=lambda w: w["id"])],
        "facade_openings": openings,
        "wall_thickness_cm": wall_thickness_cm,
    }
    if meshes:
        output["mesh"] = {
            "residential_floor": floor_mesh(shell),
            "residential_walls": wall_mesh(
                shell, thickness_cm=wall_thickness_cm,
                openings=[{"id": op["id"], "kind": op["kind"], "offset_cm": op["offset_cm"],
                           "width_cm": op["width_cm"], "height_cm": item.get("height_cm", 210),
                           "sill_cm": item.get("sill_cm", 0)}
                          for op, item in zip(openings, project.get("facade_openings", []))]),
        }
    return output
