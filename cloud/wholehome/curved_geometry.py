"""Parametric, provenance-preserving curved boundaries for Interior Whole-home V2.

Issue #208 foundation. This is a *geometry kernel*, NOT a claim that WallGraph,
the residential planner, or the released Viewer can already save curved homes.
Never replace an arc with a bounding rectangle. No Blender or third-party deps.

Units: centimetres, radians internally, CCW positive sweep. Arc area is analytic.
Numerical arc length, intersection checking and rendering explicitly state
their tolerances; tessellation is a *display approximation*, not source geometry.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math

@lru_cache(maxsize=256)
def _length_table(rx: float, ry: float, theta0: float, sweep: float) -> tuple[float, ...]:
    """Simpson arclength cumulative table, cached across all wall anchors."""
    n = 1024
    def speed(t):
        theta = theta0 + sweep * t
        return abs(sweep) * math.hypot(rx * math.sin(theta), ry * math.cos(theta))
    values = [0.0]
    for i in range(n):
        a, b = i / n, (i + 1) / n
        values.append(values[-1] + (b - a) *
                      (speed(a) + 4 * speed((a + b) / 2) + speed(b)) / 6)
    return tuple(values)


SCHEMA = "interior.curved.boundary.v0"
_CONNECT_EPS_CM = 0.01
_MAX_COORD_CM = 10_000_000.0
_MAX_RADIUS_CM = 1_000_000.0


class CurveError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


def _real(v, name: str, *, lower: float | None = None, upper: float | None = None) -> float:
    if type(v) not in (int, float) or not math.isfinite(v):
        raise CurveError("INVALID_CURVE_NUMBER", f"{name} must be a finite number")
    v = float(v)
    if lower is not None and v <= lower or upper is not None and abs(v) > upper:
        raise CurveError("CURVE_NUMBER_OUT_OF_RANGE", f"{name} is outside its valid range")
    return v


def _point(value, name: str) -> tuple[float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise CurveError("INVALID_CURVE_POINT", f"{name} must contain two coordinates")
    return (_real(value[0], name + "[0]", upper=_MAX_COORD_CM),
            _real(value[1], name + "[1]", upper=_MAX_COORD_CM))


@dataclass(frozen=True)
class Primitive:
    kind: str
    start: tuple[float, float]
    end: tuple[float, float]
    center: tuple[float, float] | None = None
    rx: float = 0.0
    ry: float = 0.0
    rotation: float = 0.0
    theta0: float = 0.0
    sweep: float = 0.0

    @classmethod
    def parse(cls, raw):
        if not isinstance(raw, dict):
            raise CurveError("INVALID_CURVE_SEGMENT", "segment must be an object")
        kind = raw.get("kind")
        if kind == "line":
            a, b = _point(raw.get("start_cm"), "start_cm"), _point(raw.get("end_cm"), "end_cm")
            if math.dist(a, b) <= _CONNECT_EPS_CM:
                raise CurveError("ZERO_LENGTH_SEGMENT", "line length must exceed 0.01 cm")
            return cls("line", a, b)
        if kind not in ("circle_arc", "ellipse_arc"):
            raise CurveError("UNKNOWN_CURVE_KIND", "expected line, circle_arc or ellipse_arc")
        c = _point(raw.get("center_cm"), "center_cm")
        if kind == "circle_arc":
            rx = ry = _real(raw.get("radius_cm"), "radius_cm", lower=0, upper=_MAX_RADIUS_CM)
        else:
            rx = _real(raw.get("radius_x_cm"), "radius_x_cm", lower=0, upper=_MAX_RADIUS_CM)
            ry = _real(raw.get("radius_y_cm"), "radius_y_cm", lower=0, upper=_MAX_RADIUS_CM)
        rotation = math.radians(_real(raw.get("rotation_deg", 0), "rotation_deg"))
        theta0 = math.radians(_real(raw.get("start_deg"), "start_deg"))
        sweep_deg = _real(raw.get("sweep_deg"), "sweep_deg")
        if abs(sweep_deg) <= 1e-8 or abs(sweep_deg) > 360.0:
            raise CurveError("INVALID_ARC_SWEEP", "arc sweep must be nonzero and <= 360 degrees")
        sweep = math.radians(sweep_deg)
        temp = cls(kind, c, c, c, rx, ry, rotation, theta0, sweep)
        return cls(kind, temp.point(0), temp.point(1), c, rx, ry, rotation, theta0, sweep)

    def point(self, t: float) -> tuple[float, float]:
        if self.kind == "line":
            return (self.start[0] + (self.end[0] - self.start[0]) * t,
                    self.start[1] + (self.end[1] - self.start[1]) * t)
        th = self.theta0 + self.sweep * t
        a = self.rx * math.cos(th)
        b = self.ry * math.sin(th)
        return (self.center[0] + math.cos(self.rotation) * a - math.sin(self.rotation) * b,
                self.center[1] + math.sin(self.rotation) * a + math.cos(self.rotation) * b)

    def tangent(self, t: float) -> tuple[float, float]:
        if self.kind == "line":
            dx, dy = self.end[0] - self.start[0], self.end[1] - self.start[1]
        else:
            th = self.theta0 + self.sweep * t
            ux, uy = -self.rx * math.sin(th) * self.sweep, self.ry * math.cos(th) * self.sweep
            dx = math.cos(self.rotation) * ux - math.sin(self.rotation) * uy
            dy = math.sin(self.rotation) * ux + math.cos(self.rotation) * uy
        length = math.hypot(dx, dy)
        return dx / length, dy / length

    def area_cm2_signed(self) -> float:
        if self.kind == "line":
            return (self.start[0] * self.end[1] - self.end[0] * self.start[1]) / 2
        # Green's theorem, exact for any elliptical arc and rotation.
        return (self.rx * self.ry * self.sweep +
                self.center[0] * (self.end[1] - self.start[1]) -
                self.center[1] * (self.end[0] - self.start[0])) / 2

    def length_cm(self, fraction: float = 1.0) -> float:
        if not 0.0 <= fraction <= 1.0:
            raise CurveError("ARC_LENGTH_OUT_OF_RANGE", "fraction must be within 0..1")
        if self.kind == "line":
            return math.dist(self.start, self.end) * fraction
        if self.kind == "circle_arc":
            return self.rx * abs(self.sweep) * fraction
        # Reuse one high-precision Simpson cumulative table. Evaluating each
        # inverse arclength anchor must not reintegrate the full arc 35 times:
        # a real wall can have hundreds of mesh segments.
        table = _length_table(self.rx, self.ry, self.theta0, self.sweep)
        n = len(table) - 1
        i = min(n - 1, int(fraction * n))
        start = i / n
        mid = (start + fraction) / 2
        def speed(t):
            th = self.theta0 + self.sweep * t
            return abs(self.sweep) * math.hypot(self.rx * math.sin(th), self.ry * math.cos(th))
        return table[i] + (fraction - start) * (
            speed(start) + 4 * speed(mid) + speed(fraction)) / 6

    def at_length(self, distance_cm: float) -> tuple[float, float]:
        total = self.length_cm()
        if distance_cm < -_CONNECT_EPS_CM or distance_cm > total + _CONNECT_EPS_CM:
            raise CurveError("ARC_LENGTH_OUT_OF_RANGE", "physical opening offset lies outside the segment")
        if total == 0:
            return self.point(0)
        lo, hi = 0.0, 1.0
        for _ in range(35):
            mid = (lo + hi) / 2
            if self.length_cm(mid) < max(0, min(distance_cm, total)):
                lo = mid
            else:
                hi = mid
        return self.point((lo + hi) / 2)

    def sampled(self, max_error_cm: float = 0.5) -> list[tuple[float, float]]:
        """Bound midpoint chord deviation; retain exact parametric source."""
        if self.kind == "line":
            return [self.start, self.end]
        if not 0.01 <= max_error_cm <= 10:
            raise CurveError("INVALID_TESSELLATION_TOLERANCE", "tolerance must be 0.01..10 cm")
        out = [self.point(0.0)]
        stack = [(0.0, 1.0, self.start, self.end, 0)]
        while stack:
            a, b, pa, pb, depth = stack.pop()
            m = (a + b) / 2
            pm = self.point(m)
            err = math.hypot(pm[0] - (pa[0] + pb[0]) / 2, pm[1] - (pa[1] + pb[1]) / 2)
            if err <= max_error_cm:
                out.append(pb)
            elif depth >= 19 or len(out) + len(stack) > 16384:
                raise CurveError("TESSELLATION_LIMIT", "curve needs finer geometry than the bounded kernel permits")
            else:
                stack.append((m, b, pm, pb, depth + 1))
                stack.append((a, m, pa, pm, depth + 1))
        return out


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _intersect(a, b, c, d):
    # Proper crossings or collinear overlap; adjacent edges are ignored by
    # the caller. Tolerance is in cm2 for the sampled chord test.
    p, q, r, s = _cross(a, b, c), _cross(a, b, d), _cross(c, d, a), _cross(c, d, b)
    if (p > 1e-6 and q < -1e-6 or p < -1e-6 and q > 1e-6) and (
            r > 1e-6 and s < -1e-6 or r < -1e-6 and s > 1e-6):
        return True
    for u, v, w, det in ((a, b, c, p), (a, b, d, q), (c, d, a, r), (c, d, b, s)):
        if abs(det) < 1e-6 and min(u[0], v[0]) - 1e-6 <= w[0] <= max(u[0], v[0]) + 1e-6 and (
                min(u[1], v[1]) - 1e-6 <= w[1] <= max(u[1], v[1]) + 1e-6):
            return True
    return False


@dataclass(frozen=True)
class Boundary:
    primitives: tuple[Primitive, ...]
    coordinate_basis: str
    winding: str

    @classmethod
    def parse(cls, raw, *, min_area_cm2: float = 10_000.0):
        if type(min_area_cm2) not in (int, float) or not math.isfinite(min_area_cm2) or min_area_cm2 < 1:
            raise CurveError("INVALID_MIN_CURVE_AREA", "minimum closed area must be at least 1 cm2")
        if not isinstance(raw, dict) or raw.get("schema") != SCHEMA:
            raise CurveError("INVALID_CURVE_SCHEMA", f"expected {SCHEMA}")
        basis = raw.get("coordinate_basis")
        if basis not in ("concept", "user_measured"):
            raise CurveError("INVALID_COORDINATE_BASIS", "must specify concept or user_measured")
        seq = raw.get("segments")
        if not isinstance(seq, list) or not 1 <= len(seq) <= 128:
            raise CurveError("INVALID_CURVE_SEGMENTS", "boundary requires 1..128 segments")
        parts = tuple(Primitive.parse(x) for x in seq)
        for i, item in enumerate(parts):
            nxt = parts[(i + 1) % len(parts)]
            if math.dist(item.end, nxt.start) > _CONNECT_EPS_CM:
                raise CurveError("OPEN_CURVE_BOUNDARY", f"segment {i} does not meet next segment")
        if len(parts) > 1 and any(abs(p.sweep) >= math.tau - 1e-9 for p in parts):
            raise CurveError("FULL_ARC_WITH_SEGMENTS", "a complete ellipse/circle must be a single closed primitive")
        signed = sum(p.area_cm2_signed() for p in parts)
        if abs(signed) < min_area_cm2:
            raise CurveError("DEGENERATE_CURVE_AREA", "closed boundary area is below its declared geometry threshold")
        boundary = cls(parts, basis, "ccw" if signed > 0 else "cw")
        if boundary.has_self_intersection():
            raise CurveError("SELF_INTERSECTING_CURVE", "curved boundary is not a simple closed loop")
        return boundary

    @property
    def area_m2(self) -> float:
        return abs(sum(p.area_cm2_signed() for p in self.primitives)) / 10_000

    @property
    def perimeter_cm(self) -> float:
        return sum(p.length_cm() for p in self.primitives)

    def outline_cm(self, max_error_cm: float = 0.5) -> list[list[float]]:
        pts = []
        for primitive in self.primitives:
            sampled = primitive.sampled(max_error_cm)
            pts.extend(sampled if not pts else sampled[1:])
        if len(pts) > 1 and math.dist(pts[0], pts[-1]) < _CONNECT_EPS_CM:
            pts.pop()
        return [[round(a, 6), round(b, 6)] for a, b in pts]

    def has_self_intersection(self) -> bool:
        pts = self.outline_cm(2.0)
        count = len(pts)
        for i in range(count):
            a, b = pts[i], pts[(i + 1) % count]
            for j in range(i + 2, count):
                if i == 0 and j == count - 1:
                    continue
                c, d = pts[j], pts[(j + 1) % count]
                if max(min(a[0], b[0]), min(c[0], d[0])) > min(max(a[0], b[0]), max(c[0], d[0])) + 1e-6:
                    continue
                if max(min(a[1], b[1]), min(c[1], d[1])) > min(max(a[1], b[1]), max(c[1], d[1])) + 1e-6:
                    continue
                if _intersect(a, b, c, d):
                    return True
        return False

    def anchor(self, offset_cm: float) -> dict:
        """Physical arclength from the boundary start; outward normal is real."""
        offset = _real(offset_cm, "offset_cm")
        perimeter = self.perimeter_cm
        if not 0 <= offset < perimeter:
            raise CurveError("ARC_LENGTH_OUT_OF_RANGE", "anchor must lie within the perimeter")
        remaining = offset
        for i, p in enumerate(self.primitives):
            seglen = p.length_cm()
            if remaining <= seglen or i == len(self.primitives) - 1:
                lo, hi = 0., 1.
                for _ in range(32):
                    mid = (lo + hi) / 2
                    if p.length_cm(mid) < remaining:
                        lo = mid
                    else:
                        hi = mid
                t = (lo + hi) / 2
                tx, ty = p.tangent(t)
                normal = (ty, -tx) if self.winding == "ccw" else (-ty, tx)
                return {"segment_index": i, "point_cm": [round(v, 6) for v in p.point(t)],
                        "tangent": [round(tx, 9), round(ty, 9)],
                        "outward_normal": [round(normal[0], 9), round(normal[1], 9)],
                        "physical_offset_cm": offset}
            remaining -= seglen
        raise AssertionError("unreachable")

    def opening(self, offset_cm: float, width_cm: float, *, height_cm: float = 210,
                sill_cm: float = 0) -> dict:
        width = _real(width_cm, "width_cm", lower=0)
        height = _real(height_cm, "height_cm", lower=0)
        sill = _real(sill_cm, "sill_cm")
        if sill < 0 or offset_cm < 0 or offset_cm + width >= self.perimeter_cm:
            raise CurveError("CURVED_OPENING_OUT_OF_RANGE", "opening must fit wholly on one perimeter lap")
        mid = self.anchor(offset_cm + width / 2)
        return {"offset_cm": offset_cm, "width_cm": width, "height_cm": height,
                "sill_cm": sill, "midpoint": mid,
                "start": self.anchor(offset_cm), "end": self.anchor(offset_cm + width)}
