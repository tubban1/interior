"""Triangle meshes from authentic parametric curved boundaries (Issue #208).

This module produces deterministic cm-coordinate meshes suitable for a native
Three.js BufferGeometry. It does *not* silently write rectilinear WallGraph
structures, invoke Blender, or claim an end-to-end project/editor exists.

Floor triangulation uses bounded ear clipping on a sampled curved polygon.
Wall meshes preserve opening voids, with door/window placement measured by
physical arclength along the original analytic curve.
"""
from __future__ import annotations

import math

from .curved_geometry import Boundary, CurveError, _real, _cross


def _poly_area(poly) -> float:
    return sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _inside_triangle(p, a, b, c, winding: float) -> bool:
    # Includes boundary. Clip ears only when no other active vertex is inside.
    return all(_cross(x, y, p) * winding >= -1e-8 for x, y in ((a, b), (b, c), (c, a)))


def floor_mesh(boundary: Boundary, *, tolerance_cm: float = 0.5) -> dict:
    """Return triangulated horizontal floor vertices (x,y,z) and indexed faces.

    The analytic area stays authoritative; sampled mesh area is reported
    separately with an explicit relative discretization error.
    """
    poly = [tuple(p) for p in boundary.outline_cm(tolerance_cm)]
    if len(poly) < 3:
        raise CurveError("CURVE_MESH_DEGENERATE", "not enough floor points")
    winding = 1 if _poly_area(poly) > 0 else -1
    active = list(range(len(poly)))
    triangles: list[list[int]] = []
    for _ in range(len(poly) * len(poly)):
        if len(active) == 3:
            triangles.append(active[:])
            break
        found = False
        for k in range(len(active)):
            a, b, c = active[k - 1], active[k], active[(k + 1) % len(active)]
            if _cross(poly[a], poly[b], poly[c]) * winding <= 1e-7:
                continue
            if any(_inside_triangle(poly[i], poly[a], poly[b], poly[c], winding)
                   for i in active if i not in (a, b, c)):
                continue
            triangles.append([a, b, c] if winding > 0 else [c, b, a])
            active.pop(k)
            found = True
            break
        if not found:
            raise CurveError("CURVE_MESH_TRIANGULATION", "mesh would be invalid or self-intersect")
    else:
        raise CurveError("CURVE_MESH_TRIANGULATION", "triangulation iteration limit")
    if winding < 0 and len(active) == 3 and triangles[-1] == active:
        triangles[-1] = list(reversed(active))
    vertices = [[round(x, 6), round(y, 6), 0.0] for x, y in poly]
    mesh_area = abs(sum(_cross(poly[a], poly[b], poly[c]) for a, b, c in triangles)) / 2
    return {"vertices_cm": vertices, "triangles": triangles,
            "analytic_area_m2": round(boundary.area_m2, 7),
            "mesh_area_m2": round(mesh_area / 10000, 7),
            "relative_area_error": round(abs(mesh_area / 10000 - boundary.area_m2) / boundary.area_m2, 8),
            "tolerance_cm": tolerance_cm, "provenance": boundary.coordinate_basis}


def wall_mesh(boundary: Boundary, *, height_cm: float = 270,
              thickness_cm: float = 20, max_edge_cm: float = 25,
              openings: list[dict] | None = None) -> dict:
    """Build 3-D wall solid triangles; actual opening holes are preserved.

    Openings: {id, offset_cm, width_cm, sill_cm, height_cm}, arclength along
    the analytic boundary. Prisms are capped at each chord, so this is
    manifold per prism, not a welded production CSG mesh.
    """
    height = _real(height_cm, "height_cm", lower=0)
    thickness = _real(thickness_cm, "thickness_cm", lower=0)
    step = _real(max_edge_cm, "max_edge_cm", lower=0)
    if height > 10000 or thickness > 500 or step > 200:
        raise CurveError("CURVE_WALL_RANGE", "wall height, thickness or segment size is too large")
    circumference = boundary.perimeter_cm
    op_list = []
    for idx, op in enumerate(openings or []):
        if not isinstance(op, dict):
            raise CurveError("INVALID_CURVED_OPENING", "opening must be an object")
        start = _real(op.get("offset_cm"), "offset_cm")
        width = _real(op.get("width_cm"), "width_cm", lower=0)
        sill = _real(op.get("sill_cm", 0), "sill_cm")
        door_height = _real(op.get("height_cm"), "height_cm", lower=0)
        if sill < 0 or sill + door_height >= height - 1e-6:
            raise CurveError("INVALID_CURVED_OPENING", "openings need nonnegative sill and head below wall top")
        if op.get("kind", "window") in ("door", "arch", "french_window") and (
                width < 75 or sill != 0):
            raise CurveError("CURVED_PASSAGE_UNSAFE", "passable openings require width >=75 cm and zero sill")
        boundary.opening(start, width, height_cm=door_height, sill_cm=sill)
        op_list.append({"id": op.get("id", f"opening_{idx}"), "start": start, "end": start + width,
                        "sill": sill, "head": sill + door_height})
    op_list.sort(key=lambda op: op["start"])
    for left, right in zip(op_list, op_list[1:]):
        if left["end"] > right["start"] + 1e-5:
            raise CurveError("OVERLAPPING_CURVED_OPENINGS", "opening intervals cannot overlap")
    # Include every opening cut boundary, every primitive joint and a bounded
    # physical arclength grid. No bounding-rectangle substitution occurs.
    cuts = {0.0, circumference}
    acc = 0.0
    for part in boundary.primitives:
        acc += part.length_cm()
        cuts.add(acc)
    for op in op_list:
        cuts.update((op["start"], op["end"]))
    for i in range(1, math.ceil(circumference / step)):
        cuts.add(min(circumference, i * step))
    positions = sorted(cuts)
    if len(positions) > 20000:
        raise CurveError("CURVED_MESH_LIMIT", "too many wall segments")
    verts: list[list[float]] = []
    faces: list[list[int]] = []
    spans: list[dict] = []
    def add_prism(a: float, b: float, z0: float, z1: float):
        anch_a = boundary.anchor(a) if a < circumference else boundary.anchor(0)
        anch_b = boundary.anchor(b) if b < circumference or getattr(boundary, "is_open", False) else boundary.anchor(0)
        pa, pb = anch_a["point_cm"], anch_b["point_cm"]
        na, nb = anch_a["outward_normal"], anch_b["outward_normal"]
        half = thickness / 2
        aout = [pa[0] + na[0] * half, pa[1] + na[1] * half]
        ain = [pa[0] - na[0] * half, pa[1] - na[1] * half]
        bout = [pb[0] + nb[0] * half, pb[1] + nb[1] * half]
        bin_ = [pb[0] - nb[0] * half, pb[1] - nb[1] * half]
        base = len(verts)
        verts.extend([[round(x, 6), round(y, 6), round(z, 6)]
                      for x, y in (aout, ain, bin_, bout) for z in (z0, z1)])
        # (outerStart,innerStart,innerEnd,outerEnd) bottom/top pairs.
        for a_, b_, c_, d_ in ((0, 2, 4, 6), (1, 7, 5, 3),
                               (0, 1, 3, 2), (2, 3, 5, 4),
                               (4, 5, 7, 6), (6, 7, 1, 0)):
            faces.append([base + a_, base + b_, base + c_])
            faces.append([base + a_, base + c_, base + d_])
    for a, b in zip(positions, positions[1:]):
        if b - a < 1e-6:
            continue
        midpoint = (a + b) / 2
        cut = next((op for op in op_list if op["start"] <= midpoint < op["end"]), None)
        if cut:
            raw_bands = [(0, cut["sill"]), (cut["head"], height)]
        else:
            raw_bands = [(0, height)]
        bands = [(z0, z1) for z0, z1 in raw_bands if z1 - z0 > 1e-6]
        for z0, z1 in bands:
            add_prism(a, b, z0, z1)
        spans.append({"start_cm": round(a, 5), "end_cm": round(b, 5),
                      "opening_id": cut["id"] if cut else None, "solid_bands_cm": bands})
    return {"vertices_cm": verts, "triangles": faces,
            "spans": spans, "opening_count": len(op_list),
            "analytic_perimeter_cm": round(circumference, 5),
            "thickness_cm": thickness, "height_cm": height,
            "geometry_kind": "parametric_curved_wall_prisms_v0",
            "source_basis": boundary.coordinate_basis}
