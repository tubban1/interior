"""Geometry-first reality audit for buildings of varied measured shapes.

This is a deliberately new contract, not a fallback adapter from rectangular V1.
It validates independent levels, free-angle edges, analytic arcs, courtyards,
load-bearing footprints and spatially real vertical connectors. Output is
explicitly GEOMETRY_ONLY: successful shape checks do not certify a furnished,
accessible, code-compliant, edited or delivered 3D home.

Metres squared are computed from centimetre geometry. buildingSMART IFC
inspires the separation of levels/spaces/boundaries; no IFC import is claimed.
"""
from __future__ import annotations

import math
import re
from typing import Any

from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union, triangulate

from .curved_geometry import Boundary, CurveError
from .curved_mesh import wall_mesh

SCHEMA = "interior.realworld.site.v1"
_ID = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
_SUPPORTED = frozenset({
    "non_orthogonal", "concave", "curved", "internal_void",
    "fixed_obstacles", "multi_storey", "vertical_connector", "non_axis_aligned", "room_topology", "partition_geometry", "facade_openings", "published_floor_furniture", "published_fixtures",
})
_MAX_STOREYS = 12
_MAX_OBSTACLES = 128
_MAX_TRIANGLES = 12000
_TOL_CM = 0.5
_AREA_TOL_RATIO = 0.005


def _fail(code: str, explanation: str) -> None:
    raise CurveError(code, explanation)


def _number(value: Any, name: str, low: float, high: float) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        _fail("INVALID_REALWORLD_NUMBER", f"{name} must be a finite number from {low} to {high}")
    return float(value)


def _identifier(value: Any, name: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        _fail("INVALID_REALWORLD_ID", f"{name} must be a short lowercase identifier")
    return value


def _region(raw: Any) -> dict:
    if not isinstance(raw, dict):
        _fail("JURISDICTION_UNVERIFIED", "jurisdiction must be explicit, even if unknown")
    country = raw.get("country")
    if country is not None and (not isinstance(country, str)
                                or not re.fullmatch(r"[A-Z]{2}", country)):
        _fail("INVALID_REALWORLD_REGION", "country must be an ISO 3166-1 alpha-2 code")
    return {
        "country": country,
        "locality": raw.get("locality") if isinstance(raw.get("locality"), str) else None,
        "building_code_verification": "not_performed",
        "required_external_review": True,
    }


def _poly(boundary: Boundary) -> Polygon:
    poly = Polygon(boundary.outline_cm(0.5))
    if not poly.is_valid or poly.is_empty:
        _fail("INVALID_REALWORLD_BOUNDARY", "invalid or self-intersecting building outline")
    if abs(poly.area / 10000 - boundary.area_m2) / boundary.area_m2 > 0.001:
        _fail("REALWORLD_TESSELLATION_DRIFT", "sampled geometry differs from exact curve area")
    return poly


def _signature(boundary: Boundary) -> dict:
    """Compute geometry classification from actual edge angles, never a name."""
    pieces = boundary.primitives
    lines = [p for p in pieces if p.kind == "line"]
    curves = [p for p in pieces if p.kind != "line"]
    tag = "polygon"
    oblique = False
    rotated_axis = any(abs(p.end[0] - p.start[0]) > 1e-7
                       and abs(p.end[1] - p.start[1]) > 1e-7
                       for p in lines)
    concave = False
    if curves:
        if len(pieces) == 1 and abs(pieces[0].sweep) >= 2 * math.pi - 1e-8:
            tag = "circle" if abs(pieces[0].rx - pieces[0].ry) <= 0.01 else "ellipse"
        else:
            tag = "mixed_line_arc" if lines else "curved_composite"
    else:
        pts = [p.start for p in pieces]
        if len(pts) < 3:
            _fail("INVALID_REALWORLD_POLYGON", "at least three line edges are required")
        signed = sum(p.area_cm2_signed() for p in pieces)
        sign = 1 if signed > 0 else -1
        all_orthogonal = True
        for i, p in enumerate(pts):
            prev, nxt = pts[i - 1], pts[(i + 1) % len(pts)]
            a = (p[0] - prev[0], p[1] - prev[1])
            b = (nxt[0] - p[0], nxt[1] - p[1])
            dot = a[0] * b[0] + a[1] * b[1]
            cross = a[0] * b[1] - a[1] * b[0]
            den = math.hypot(*a) * math.hypot(*b)
            if den < 1e-8:
                _fail("INVALID_REALWORLD_POLYGON", "degenerate wall segment")
            if cross * sign < -den * 1e-7:
                concave = True
            if abs(cross) / den <= 1e-7:
                # A drafting vertex on a perfectly straight wall is not
                # a non-orthogonal corner. Scan-derived vectors often add
                # redundant collinear points.
                continue
            if abs(dot) / den > 1e-5:
                all_orthogonal = False
        oblique = not all_orthogonal
        if all_orthogonal:
            tag = "orthogonal_concave" if concave else "orthogonal_convex"
        else:
            tag = "oblique_concave" if concave else "oblique_convex"
    return {
        "family": tag,
        "segments": len(pieces),
        "curved_segments": len(curves),
        "non_orthogonal": oblique or bool(curves),
        "non_axis_aligned": rotated_axis,
        "concave": concave,
        "has_curves": bool(curves),
    }


def _polygon_object(value: Any, label: str, *, minimum_area_cm2: float = 10_000) -> tuple[Boundary, Polygon]:
    boundary = Boundary.parse(value, min_area_cm2=minimum_area_cm2)
    return boundary, _poly(boundary)


def _triangulated_floor(floor: Polygon, elevation_cm: float, expected_area_m2: float) -> dict:
    """Real triangle mesh, with courtyard voids cut out, never a bbox floor."""
    triangles = triangulate(floor)
    kept = [t for t in triangles if floor.covers(t)]
    if len(kept) > _MAX_TRIANGLES:
        _fail("REALWORLD_MESH_LIMIT", "more floor triangles than allowed")
    verts: list[list[float]] = []
    faces: list[list[int]] = []
    indices: dict[tuple[float, float], int] = {}
    for triangle in kept:
        coords = list(triangle.exterior.coords)[:3]
        face = []
        for x, y in coords:
            key = (round(x, 6), round(y, 6))
            if key not in indices:
                indices[key] = len(verts)
                verts.append([*key, elevation_cm])
            face.append(indices[key])
        if len(set(face)) != 3:
            _fail("REALWORLD_TRIANGLE_DEGENERATE", "floor contains degenerate triangle")
        faces.append(face)
    coverage = sum(t.area for t in kept) / 10000
    drift = abs(coverage - expected_area_m2) / expected_area_m2
    if drift > _AREA_TOL_RATIO:
        _fail("REALWORLD_TRIANGULATION_INCOMPLETE",
              "sampled floor triangulation does not cover the authentic footprint")
    return {
        "vertices_cm": verts, "triangles": faces,
        "mesh_area_m2": round(coverage, 5),
        "area_error_ratio": round(drift, 7),
        "source_type": "measured_or_analytic_not_rectangle",
    }


def audit(site: dict, *, include_meshes: bool = False) -> dict:
    if not isinstance(site, dict) or site.get("schema") != SCHEMA:
        _fail("INVALID_REALWORLD_SITE_SCHEMA", f"expected {SCHEMA}")
    region = _region(site.get("jurisdiction"))
    required = site.get("required_features")
    if not isinstance(required, list) or len(set(str(x) for x in required)) != len(required):
        _fail("INVALID_REALWORLD_REQUIREMENTS", "required_features must be a unique list")
    if any(not isinstance(x, str) or x not in _SUPPORTED for x in required):
        _fail("UNSUPPORTED_REALWORLD_FEATURE", "unknown mandatory feature cannot be silently ignored")
    raw_levels = site.get("storeys")
    if not isinstance(raw_levels, list) or not 1 <= len(raw_levels) <= _MAX_STOREYS:
        _fail("INVALID_REALWORLD_STOREYS", "site requires 1..12 storeys")
    levels = {}
    geometries = {}
    meshes = {}
    features = set()
    heights = []
    for item in raw_levels:
        if not isinstance(item, dict):
            _fail("INVALID_REALWORLD_STOREY", "storey must be an object")
        sid = _identifier(item.get("id"), "storey id")
        if sid in levels:
            _fail("DUPLICATE_REALWORLD_STOREY", sid)
        z = _number(item.get("elevation_cm"), "elevation_cm", -30000, 300000)
        h = _number(item.get("clear_height_cm"), "clear_height_cm", 180, 1500)
        heights.append((z, z + h, sid))
        shell, outline = _polygon_object(item.get("envelope"), "envelope")
        signature = _signature(shell)
        if signature["non_orthogonal"]:
            features.add("non_orthogonal")
        if signature["non_axis_aligned"]:
            features.add("non_axis_aligned")
        if signature["concave"]:
            features.add("concave")
        if signature["has_curves"]:
            features.add("curved")
        void_specs = item.get("voids", [])
        fixed_specs = item.get("fixed_obstacles", [])
        if not isinstance(void_specs, list) or not isinstance(fixed_specs, list):
            _fail("INVALID_REALWORLD_SUBGEOMETRY", "voids/obstacles must be arrays")
        if len(void_specs) > _MAX_OBSTACLES or len(fixed_specs) > _MAX_OBSTACLES:
            _fail("REALWORLD_COMPLEXITY_LIMIT", "too many obstacles or voids")
        voids, obstacles = [], []
        used_ids = set()
        for kind, source, dest in (("void", void_specs, voids),
                                   ("fixed", fixed_specs, obstacles)):
            for entry in source:
                if not isinstance(entry, dict):
                    _fail("INVALID_REALWORLD_SUBGEOMETRY", "feature must be an object")
                eid = _identifier(entry.get("id"), "feature id")
                if eid in used_ids:
                    _fail("DUPLICATE_REALWORLD_FEATURE", eid)
                used_ids.add(eid)
                allowed = (("courtyard", "atrium", "shaft", "stairs_void")
                           if kind == "void" else ("column", "core", "shaft", "retained_wall"))
                role = entry.get("kind")
                if role not in allowed:
                    _fail("INVALID_REALWORLD_SUBGEOMETRY", "invalid void or fixed element kind")
                geom, poly = _polygon_object(entry.get("boundary"), eid, minimum_area_cm2=100)
                if not outline.buffer(_TOL_CM).covers(poly):
                    _fail("REALWORLD_ELEMENT_OUTSIDE", f"{eid} lies outside the measured envelope")
                if kind == "void":
                    if outline.boundary.distance(poly) < _TOL_CM:
                        _fail("REALWORLD_VOID_TOUCHES_EXTERIOR", f"{eid} must be an internal hole")
                dest.append((eid, role, geom, poly))
        for i, (eid, role, g, poly) in enumerate(voids + obstacles):
            for other, orole, og, op in (voids + obstacles)[i + 1:]:
                if poly.intersection(op).area > 1:
                    _fail("REALWORLD_ELEMENT_OVERLAP", f"{eid} and {other} overlap")
        floor = outline.difference(unary_union([p for _, _, _, p in voids])) if voids else outline
        usable = floor.difference(unary_union([p for _, _, _, p in obstacles])) if obstacles else floor
        net_area = shell.area_m2 - sum(geom.area_m2 for _, _, geom, _ in voids)
        if net_area <= 1:
            _fail("REALWORLD_NO_FLOOR_AREA", "voids exhaust the floor")
        if abs(floor.area / 10000 - net_area) / net_area > _AREA_TOL_RATIO:
            _fail("REALWORLD_AREA_CLOSURE", "holes do not match analytic envelope accounting")
        if voids:
            features.add("internal_void")
        if obstacles:
            features.add("fixed_obstacles")
        levels[sid] = {
            "id": sid, "elevation_cm": z, "clear_height_cm": h,
            "envelope": item["envelope"], "shape": signature,
            "gross_area_m2": round(shell.area_m2, 5),
            "void_area_m2": round(sum(g.area_m2 for _, _, g, _ in voids), 5),
            "floor_area_m2": round(net_area, 5),
            "free_floor_area_m2": round(usable.area / 10000, 5),
            "voids": [{"id": eid, "kind": role, "area_m2": round(g.area_m2, 5)}
                      for eid, role, g, _ in voids],
            "fixed_obstacles": [{"id": eid, "kind": role, "area_m2": round(g.area_m2, 5)}
                                for eid, role, g, _ in obstacles],
        }
        partitions = []
        graph = None
        if "room_layout" in item:
            from . import curved_wallgraph
            layout = item["room_layout"]
            if not isinstance(layout, dict) or set(layout) - {"spaces", "wall_thickness_cm", "partition_openings"}:
                _fail("INVALID_HOUSE_ROOM_LAYOUT", "room_layout requires spaces and optional wall thickness")
            spaces = layout.get("spaces")
            if not isinstance(spaces, list) or any(
                    not isinstance(room, dict) or set(room) != {"id", "purpose", "category", "boundary"}
                    or room.get("category") != "indoor" for room in spaces):
                _fail("INVALID_HOUSE_ROOM_LAYOUT", "House room_layout only accepts explicit indoor spaces")
            graph = curved_wallgraph.build({
                "schema": curved_wallgraph.SCHEMA,
                "residential_shell": item["envelope"],
                "spaces": spaces,
                "wall_thickness_cm": layout.get("wall_thickness_cm", 20),
            }, excluded_boundaries=tuple(entry["boundary"] for entry in void_specs + fixed_specs))
            graph["level_id"] = sid
            from . import house_partitions
            partitions, passages = house_partitions.build(graph, layout.get("partition_openings", []),
                height=h, elevation=z, envelope=outline, excluded=[p for _, _, _, p in voids + obstacles])
            graph["status"] = "room_partition_geometry_validated"
            graph["partition_mesh_verified"] = True
            graph["partition_count"] = len(partitions)
            graph["interior_passages"] = passages
            graph["egress_verified"] = False
            levels[sid]["room_graph"] = graph
        partition_solids = [(w["id"], LineString(span).buffer(w["thickness_cm"]/2,cap_style=2))
                            for w in partitions for span in w["solid_spans_cm"]]
        from . import house_facade
        facade_mesh, facade = house_facade.build(shell, item.get("facade_openings", []),
            height=h, elevation=z, excluded=[p for _, _, _, p in voids + obstacles],
            partitions=[p for _, p in partition_solids], include_mesh=include_meshes)
        from . import house_furniture
        furniture, furniture_solids = house_furniture.build(item.get("furniture", []), graph, usable=usable, partitions=partitions, facade=facade, elevation=z, height=h)
        from . import house_fixtures
        fixtures, fixture_solids, closed = house_fixtures.build(item.get("fixtures", []), shell=shell, graph=graph, usable=usable, partitions=partitions, facade=facade, floor_items=furniture, elevation=z, height=h)
        if graph:
            graph["interior_passages"] = [p for p in graph["interior_passages"] if (p["wall_id"],p["id"]) not in closed]
        levels[sid]["fixtures"] = fixtures
        levels[sid]["furniture"] = furniture
        levels[sid]["facade_openings"] = facade
        levels[sid]["clearance_audit"] = house_facade.clearance(usable, graph, [p for _, p in partition_solids + furniture_solids + fixture_solids], [o for o in facade if (f"exterior_{o['segment_index']+1}",o["id"]) not in closed])
        geometries[sid] = {
            "floor": floor,
            "usable": usable,
            "vertical_voids": [(eid, role, poly) for eid, role, _, poly in voids
                               if role in ("stairs_void", "atrium", "shaft")],
            "fixed_solids": [(eid, poly) for eid, _, _, poly in obstacles],
            "partition_solids": partition_solids + furniture_solids + fixture_solids,
        }
        if include_meshes:
            floor_mesh = _triangulated_floor(floor, z, net_area)
            def translated_wall(boundary):
                geom = wall_mesh(boundary, height_cm=h)
                for vertex in geom["vertices_cm"]:
                    vertex[2] += z
                return geom
            meshes[sid] = {
                "floor": floor_mesh,
                "partitions": partitions,
                "outer_walls": facade_mesh,
                "void_walls": [
                    {"id": eid, "kind": role, "mesh": translated_wall(g)}
                    for eid, role, g, _ in voids
                ],
                "fixed_obstacle_volumes": [
                    {"id": eid, "kind": role, "mesh": translated_wall(g)}
                    for eid, role, g, _ in obstacles
                ],
            }
    if len(levels) > 1:
        features.add("multi_storey")
    # Stacked levels are allowed to overlap in XY; overlap in Z is not.
    ordered = sorted(heights)
    for i, (z, top, sid) in enumerate(ordered):
        for next_z, next_top, other in ordered[i + 1:]:
            if next_z >= top - 1e-6:
                break
            _fail("REALWORLD_STOREY_COLLISION", f"{sid}/{other} have overlapping height spans")
    links = site.get("vertical_connections", [])
    if not isinstance(links, list):
        _fail("INVALID_REALWORLD_CONNECTORS", "connectors must be a list")
    if len(links) > 64:
        _fail("REALWORLD_COMPLEXITY_LIMIT", "too many vertical connections")
    connections = []
    connection_ids = set()
    for item in links:
        if not isinstance(item, dict):
            _fail("INVALID_REALWORLD_CONNECTOR", "connector must be an object")
        name = _identifier(item.get("id"), "connector id")
        if name in connection_ids:
            _fail("DUPLICATE_REALWORLD_CONNECTOR", name)
        connection_ids.add(name)
        source, target = item.get("from"), item.get("to")
        if source not in levels or target not in levels or source == target:
            _fail("REALWORLD_CONNECTOR_LEVEL_MISSING", "connector levels must exist and differ")
        if item.get("kind") not in ("stair", "lift", "ramp"):
            _fail("INVALID_REALWORLD_CONNECTOR", "unsupported connector type")
        boundary, poly = _polygon_object(item.get("footprint"), name)
        # Stairwells/lift shafts often remove the slab on the upper floor.
        # Therefore the vertical footprint belongs inside both envelopes,
        # not necessarily inside both *usable floors*.
        for level in (source, target):
            envelope = _poly(Boundary.parse(levels[level]["envelope"]))
            if not envelope.buffer(_TOL_CM).covers(poly):
                _fail("REALWORLD_CONNECTOR_OUTSIDE",
                      f"{name} extends outside storey {level}")
        # A stair/lift/ramp cannot traverse an intact floor slab or a
        # structural core. It is invalid to claim two levels are connected
        # merely because a footprint lies within both envelopes.
        upper = max((source, target), key=lambda level: levels[level]["elevation_cm"])
        upper_openings = [opening for _, _, opening
                          in geometries[upper]["vertical_voids"]]
        if not upper_openings:
            _fail("REALWORLD_UPPER_SLAB_NOT_OPEN",
                  f"{name} has no stairwell/atrium/shaft opening on {upper}")
        open_area = poly.intersection(unary_union(upper_openings)).area
        # This contract uses the same projected connector footprint on each
        # floor, not a detailed stair shape. Requiring >=50% open prevents
        # slender incidental slits being accepted as an actual stairwell.
        if open_area < 0.5 * poly.area:
            _fail("REALWORLD_UPPER_SLAB_NOT_OPEN",
                  f"{name} vertical footprint is mostly blocked by upper slab")
        for level in (source, target):
            for obstacle_id, obstacle in geometries[level]["fixed_solids"] + geometries[level]["partition_solids"]:
                if obstacle.intersection(poly).area > 1:
                    _fail("REALWORLD_CONNECTOR_BLOCKED_BY_STRUCTURE",
                          f"{name} intersects fixed structure {obstacle_id}")
        landings = {}
        for key, level in (("from_landing_cm", source), ("to_landing_cm", target)):
            point = item.get(key)
            if not isinstance(point, (tuple, list)) or len(point) != 2:
                _fail("REALWORLD_LANDING_REQUIRED", f"{name} requires {key} coordinate")
            x = _number(point[0], key + ".x", -10_000_000, 10_000_000)
            y = _number(point[1], key + ".y", -10_000_000, 10_000_000)
            landing = Point(x, y)
            if not geometries[level]["usable"].buffer(_TOL_CM).covers(landing):
                _fail("REALWORLD_LANDING_BLOCKED",
                      f"{name} has no accessible landing on {level}")
            if any(solid.distance(landing)<25 for _,solid in geometries[level]["partition_solids"]):
                _fail("REALWORLD_LANDING_BLOCKED", f"{name} landing intersects a partition clearance")
            if landing.distance(poly) > 150:
                _fail("REALWORLD_LANDING_DISCONNECTED",
                      f"{name} landing is too far from its vertical footprint")
            landings[key] = [x, y]
        connections.append({
            "id": name, "kind": item["kind"], "from": source, "to": target,
            "footprint_area_m2": round(boundary.area_m2, 5),
            "upper_opening_coverage_ratio": round(open_area / poly.area, 5),
            **landings,
            "vertical_geometry_status": "footprint_and_landings_only_not_a_3d_stair",
        })
    if connections:
        features.add("vertical_connector")
    # Detect silently unconnected storeys without inventing stairs.
    if len(levels) > 1:
        visited = {raw_levels[0]["id"]}
        while True:
            new = visited | {c["to"] for c in connections if c["from"] in visited} | {
                c["from"] for c in connections if c["to"] in visited}
            if new == visited:
                break
            visited = new
        if visited != set(levels):
            _fail("REALWORLD_LEVELS_DISCONNECTED", "storeys need explicit connected stairs/lifts/ramps")
    if all("room_graph" in row for row in levels.values()):
        features.update(("room_topology", "partition_geometry"))
    if any(row["fixtures"] for row in levels.values()):
        features.add("published_fixtures")
    if any(row["furniture"] for row in levels.values()):
        features.add("published_floor_furniture")
    if any(row["facade_openings"] for row in levels.values()):
        features.add("facade_openings")
    missing = sorted(set(required) - features)
    if missing:
        _fail("REALWORLD_REQUIRED_FEATURE_MISSING", "required features absent: " + ", ".join(missing))
    return {
        "schema": SCHEMA,
        "status": "geometry_validated_only",
        "ok": True,
        "full_3d_complete": False,
        "release_approved": False,
        "jurisdiction": region,
        "features": sorted(features),
        "storeys": list(levels.values()),
        "vertical_connections": connections,
        "totals": {
            "floor_area_m2": round(sum(v["floor_area_m2"] for v in levels.values()), 5),
            "unobstructed_floor_area_m2": round(
                sum(v["free_floor_area_m2"] for v in levels.values()), 5),
        },
        "3d_mesh_preview": meshes if include_meshes else None,
        "outstanding_gates": ["G1-G8_CURVED", "FURNITURE_PLACEMENT", "VIEWER_EDIT_SAVE_UNDO",
                              "LOCAL_BUILDING_CODE_REVIEW", "LIVE_END_TO_END"],
    }
