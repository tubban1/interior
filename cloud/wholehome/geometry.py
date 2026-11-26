"""Exact rectilinear 2-D geometry for the whole-home M0.5 spike.

Pure Python, no bpy, no randomness. All lengths are centimetres in the floor
frame (+x east, +y north). Coordinates are rounded to 1e-4 cm so repeated
runs serialise byte-identically.
"""
from __future__ import annotations

import math

EPS = 1e-6
ROUND = 4


def r(value: float) -> float:
    out = round(float(value), ROUND)
    return 0.0 if out == 0 else out


def pt(p) -> tuple[float, float]:
    return (r(p[0]), r(p[1]))


def signed_area(poly) -> float:
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def area(poly) -> float:
    return abs(signed_area(poly))


def edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def is_axis_aligned(a, b) -> bool:
    return abs(a[0] - b[0]) < EPS or abs(a[1] - b[1]) < EPS


def normalize(poly) -> list[tuple[float, float]]:
    """Drop repeated/collinear vertices, force CCW, start at min (y, x).

    Starting at the lowest-then-leftmost vertex of a CCW rectilinear polygon
    makes the first edge point +x, which is exactly the initial direction the
    V1 ``polygon`` shell assumes.
    """
    pts = [pt(p) for p in poly]
    out: list[tuple[float, float]] = []
    for p in pts:
        if not out or math.dist(out[-1], p) > EPS:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= EPS:
        out.pop()
    changed = True
    while changed and len(out) >= 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cross) < EPS:
                out.pop(i)
                changed = True
                break
    if signed_area(out) < 0:
        out.reverse()
    start = min(range(len(out)), key=lambda i: (out[i][1], out[i][0]))
    return out[start:] + out[:start]


def is_rectangle(poly) -> bool:
    return len(poly) == 4 and all(is_axis_aligned(a, b) for a, b in edges(poly))


def bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def segments_cross(a, b, c, d) -> bool:
    """Proper or touching intersection of two axis-aligned segments."""
    ax0, ax1 = sorted((a[0], b[0])); ay0, ay1 = sorted((a[1], b[1]))
    cx0, cx1 = sorted((c[0], d[0])); cy0, cy1 = sorted((c[1], d[1]))
    return ax0 <= cx1 + EPS and cx0 <= ax1 + EPS and ay0 <= cy1 + EPS and cy0 <= ay1 + EPS


def is_simple(poly) -> bool:
    es = edges(poly)
    n = len(es)
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            if segments_cross(*es[i], *es[j]):
                return False
    return True


def contains(poly, x: float, y: float) -> bool:
    """Even-odd point-in-polygon; used only on cell centres (never on edges)."""
    inside = False
    for (x1, y1), (x2, y2) in edges(poly):
        if (y1 > y) != (y2 > y):
            if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def offset_inward(poly, distances) -> list[tuple[float, float]]:
    """Offset each edge of a CCW rectilinear polygon inward by its own distance.

    ``distances[i]`` applies to edge i (vertex i -> i+1). Each new vertex is
    the intersection of the two adjacent offset lines.
    """
    n = len(poly)
    lines = []
    for i, (a, b) in enumerate(edges(poly)):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length  # left normal = inward for CCW
        d = distances[i]
        lines.append(((a[0] + nx * d, a[1] + ny * d), (dx / length, dy / length)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        # vertex i is the start of edge i and end of edge i-1
        if abs(d1[0]) > abs(d1[1]):  # previous edge horizontal -> y fixed, next vertical -> x fixed
            out.append(pt((p2[0], p1[1])))
        else:
            out.append(pt((p1[0], p2[1])))
    return out


def rects_union_area(rects) -> float:
    """Exact union area of axis-aligned rectangles (x0, y0, x1, y1)."""
    if not rects:
        return 0.0
    xs = sorted({v for rc in rects for v in (rc[0], rc[2])})
    ys = sorted({v for rc in rects for v in (rc[1], rc[3])})
    total = 0.0
    for i in range(len(xs) - 1):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(len(ys) - 1):
            cy = (ys[j] + ys[j + 1]) / 2
            if any(rc[0] < cx < rc[2] and rc[1] < cy < rc[3] for rc in rects):
                total += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
    return total


class Grid:
    """Coordinate-compressed cell grid over every polygon/rect vertex.

    Every cell is wholly inside or outside each input shape, so cell sums are
    exact areas (no sampling tolerance).
    """

    def __init__(self, polys, rects, pad: float = 50.0):
        xs = {p[0] for poly in polys for p in poly} | {v for rc in rects for v in (rc[0], rc[2])}
        ys = {p[1] for poly in polys for p in poly} | {v for rc in rects for v in (rc[1], rc[3])}
        self.xs = sorted(xs | {min(xs) - pad, max(xs) + pad})
        self.ys = sorted(ys | {min(ys) - pad, max(ys) + pad})

    def cells(self):
        for i in range(len(self.xs) - 1):
            for j in range(len(self.ys) - 1):
                x0, x1, y0, y1 = self.xs[i], self.xs[i + 1], self.ys[j], self.ys[j + 1]
                yield i, j, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * (y1 - y0)
