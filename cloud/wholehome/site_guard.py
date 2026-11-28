"""Exact site-footprint constraint for arbitrary-purpose spatial projects.

The footprint is a user/agent-supplied wall-centreline polygon, not a guessed
bounding rectangle. Verify its symmetric difference against the union of
agent-proposed spaces on an exact coordinate-compressed grid. Kept in the
revision validator: edits cannot silently fill a courtyard or move the site.
No local building-regulation rules are embedded.
"""
from __future__ import annotations

import math

from . import geometry as g

GATE = "G9_site_outline"


def review(plan: dict) -> dict | None:
    """None when no fixed footprint; otherwise {ok,status,gate|errors}."""
    raw = plan.get("site_outline_cm")
    if raw is None:
        return None
    if (not isinstance(raw, list) or not 4 <= len(raw) <= 64 or
            not all(isinstance(p, list) and len(p) == 2 and all(
                type(x) in (int, float) and math.isfinite(x) for x in p)
                for p in raw)):
        return {"ok": False, "status": "invalid", "errors": [{
            "code": "INVALID_SITE_OUTLINE",
            "message": "site_outline_cm requires 4-64 finite [x,y] points"}]}
    outer = [g.pt(x) for x in raw]
    if any(not g.is_axis_aligned(a, b) for a,b in g.edges(outer)):
        return {"ok": False, "status": "unsupported", "errors": [{
            "code": "NON_RECTILINEAR_SITE_UNSUPPORTED",
            "message": "Non-orthogonal measured site geometry is not supported; the source polygon is never approximated"}]}
    poly = g.normalize(outer)
    if len(poly) < 4 or g.area(poly) < g.EPS or not g.is_simple(poly):
        return {"ok": False, "status": "invalid", "errors": [{
            "code": "INVALID_SITE_OUTLINE",
            "message": "Site outline must be a valid, non-self-intersecting polygon"}]}
    spaces = plan.get("spaces") or []
    if not isinstance(spaces, list) or not spaces or not all(
            isinstance(s, dict) and isinstance(s.get("boundary_cm"), list)
            and len(s["boundary_cm"]) >= 4 for s in spaces):
        return {"ok": False, "status": "invalid", "errors": [{
            "code": "INVALID_SITE_SPACE_GEOMETRY",
            "message": "Cannot compare the site with missing or invalid space boundaries"}]}
    try:
        rooms = [g.normalize([g.pt(v) for v in s["boundary_cm"]]) for s in spaces]
        grid = g.Grid([poly] + rooms, [])
        uncovered = outside = 0.0
        for _, _, x, y, area in grid.cells():
            site = g.contains(poly, x, y)
            covered = any(g.contains(room, x, y) for room in rooms)
            if site and not covered:
                uncovered += area
            elif covered and not site:
                outside += area
        mismatch = uncovered + outside
    except (TypeError, KeyError, ValueError, IndexError):
        return {"ok": False, "status": "invalid", "errors": [{
            "code": "INVALID_SITE_SPACE_GEOMETRY",
            "message": "Cannot compute exact centreline footprint match"}]}
    gate = {
        "id": GATE,
        "title": "Measured or conceptual site outline remains exact",
        "pass": mismatch <= 1e-5,
        "detail": {
            "site_area_m2": round(g.area(poly) / 1e4, 5),
            "uncovered_site_m2": round(uncovered / 1e4, 5),
            "space_outside_site_m2": round(outside / 1e4, 5),
            "site_unchanged": mismatch <= 1e-5,
            "method": "exact coordinate compressed symmetric difference of wall centrelines",
        },
    }
    return {"ok": gate["pass"], "status": "ok" if gate["pass"] else "invalid",
            "gate": gate}
