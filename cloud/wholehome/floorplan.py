"""M2 phase 1: deterministic whole-home floor-plan planner.

brief (``interior.wholehome.brief.v0``)
  -> outline (measured rectangle, or a concept rectangle / L sized to the target area)
  -> every template x aspect x mirror is sliced (``typology.layout``)
  -> doors from per-type access rules on shared walls, windows on exterior walls
  -> ``interior.wholehome.floor.v0`` plan
  -> geometry gates G1-G6 of the UNCHANGED M0.5/M1b ``validator.evaluate``
  -> score + rank, then the chosen variants are furnished through V1 and must
     pass all gates (G1-G7) to be returned.

No solver, no MILP, no randomness, no I/O. Same brief -> byte-identical result.
Statuses: ``ok``, ``needs_input`` (infeasible brief, structured reasons, rooms
are never silently dropped), ``unsupported`` (non-rectilinear or, in phase 1,
non-rectangular measured outline), ``invalid`` (malformed brief).
"""
from __future__ import annotations

import copy
import math
import re

from . import geometry as g
from . import typology as ty
from . import fixtures
from . import topology_search as ts
from . import validator
from . import wallgraph as wg

BRIEF_SCHEMA = "interior.wholehome.brief.v0"
RESULT_SCHEMA = "interior.wholehome.m2.result.v0"
WALLS = {"exterior": 24, "interior": 12}
CEILING_CM = 280
DOOR_HEIGHT_CM = 210
CORNER_CLEAR_CM = 15          # door edge to inner wall-face corner
DOOR_END_MARGIN_CM = 10       # a mid-wall door needs at least this on each side
ASPECT_RANGE = (1.4, 2.0)
AREA_ITERATIONS = 4
OUTLINE_SNAP_CM = 10
# Facade weights for daylight: south is the preferred orientation (+y north).
FACING_WEIGHT = {"south": 1.0, "east": 0.5, "west": 0.5, "north": 0.25}
SCORE_WEIGHTS = {"area": 0.25, "daylight": 0.35, "separation": 0.25, "corridor": 0.15}
# Agent priorities are SOFT ranking inputs. They never replace geometric gates
# or claim that a local building regulation was verified by Interior.
AGENT_WEIGHTS = {
    "balanced": SCORE_WEIGHTS,
    "daylight": {"area": 0.18, "daylight": 0.50, "separation": 0.20, "corridor": 0.12},
    "privacy": {"area": 0.18, "daylight": 0.25, "separation": 0.45, "corridor": 0.12},
    "circulation": {"area": 0.20, "daylight": 0.25, "separation": 0.20, "corridor": 0.35},
    "area": {"area": 0.50, "daylight": 0.20, "separation": 0.20, "corridor": 0.10},
}
WINDOW_SPEC = {  # type -> (max width, height, sill)
    "living": (240, 150, 80), "master_bedroom": (180, 150, 90), "bedroom": (160, 150, 90),
    "study": (150, 150, 90), "dining": (150, 150, 90), "kitchen": (120, 120, 100),
    "bathroom": (60, 60, 160),
}
V1_SHELL = {"width": (120, 2000), "depth": (100, 2000)}  # cm, V1 space.v1 rect shell bounds
MAX_VARIANTS = 3
MIN_VARIANTS = 2
# Protect user-facing latency when new role-generated plans need expensive G8 checks.
MAX_GENERATED_FURNISH_ATTEMPTS = 3


def _err(code, message, **extra):
    return {"code": code, "message": message, **extra}


# --------------------------------------------------------------------------- brief
def parse_brief(brief: dict):
    """Return (normalised brief, None) or (None, (status, errors))."""
    if not isinstance(brief, dict) or brief.get("schema") != BRIEF_SCHEMA:
        return None, ("invalid", [_err("INVALID_SCHEMA", f"schema must be {BRIEF_SCHEMA}")])
    bid = brief.get("id", "brief")
    if not isinstance(bid, str) or not re.match(r"^[a-z][a-z0-9_]{0,31}$", bid):
        return None, ("invalid", [_err("INVALID_BRIEF_ID", "id must match ^[a-z][a-z0-9_]{0,31}$")])
    rooms = brief.get("rooms")
    if rooms is None:
        rooms = {}
    if not isinstance(rooms, dict) or not all(isinstance(k, str) for k in rooms):
        return None, ("invalid", [_err("INVALID_ROOMS", "rooms must be an object of {room type: integer count}")])
    raw = dict(rooms)
    counts: dict[str, int] = {}
    errors = []
    if "bedrooms" in raw:  # shorthand: N bedrooms = 1 master + (N-1) bedrooms
        n = raw.pop("bedrooms")
        if type(n) is not int or n < 0:
            errors.append(_err("INVALID_ROOM_COUNT", "bedrooms must be an integer >= 0"))
        elif "master_bedroom" in raw or "bedroom" in raw:
            errors.append(_err("AMBIGUOUS_ROOM_COUNT", "Give bedrooms OR master_bedroom/bedroom, not both"))
        else:
            counts["master_bedroom"] = min(1, n)
            counts["bedroom"] = max(0, n - 1)
    if "halls" in raw:  # shorthand: 1 = living, 2 = living + dining (两厅)
        n = raw.pop("halls")
        if type(n) is not int or n not in (1, 2) or "living" in raw or "dining" in raw:
            errors.append(_err("INVALID_ROOM_COUNT", "halls must be 1 or 2 and not combined with living/dining"))
        else:
            counts["living"] = 1
            counts["dining"] = n - 1
    for t, n in sorted(raw.items()):
        if t not in ty.BRIEF_TYPES:
            errors.append(_err("UNKNOWN_ROOM_TYPE", f"{t!r} is not a supported room type",
                               supported=list(ty.BRIEF_TYPES)))
        elif type(n) is not int or not 0 <= n <= 12:
            errors.append(_err("INVALID_ROOM_COUNT", f"{t} count must be an integer 0..12"))
        else:
            counts[t] = n
    counts = {t: counts[t] for t in ty.TYPE_ORDER if counts.get(t)}
    outline = brief.get("outline_cm")
    area = brief.get("target_area_m2")
    basis = brief.get("area_basis", "gross")
    if basis not in ("gross", "net"):
        errors.append(_err("INVALID_AREA_BASIS", "area_basis must be gross or net"))
    # A supplied target is always validated, with or without a measured
    # outline: finite real number (bool excluded), 20..2000 m2. It is only
    # optional when outline_cm is given.
    if area is None:
        if outline is None:
            errors.append(_err("INVALID_TARGET_AREA", "target_area_m2 is required (20..2000) when no outline_cm is given"))
    elif not (type(area) in (int, float) and math.isfinite(area) and 20 <= area <= 2000):
        errors.append(_err("INVALID_TARGET_AREA", "target_area_m2 must be a finite number 20..2000"))
    templates = brief.get("templates")
    if templates is not None and not (isinstance(templates, list) and templates
                                      and all(isinstance(t, str) for t in templates)):
        errors.append(_err("INVALID_TEMPLATES", "templates must be a non-empty list of template ids"))
    context = brief.get("agent_context")
    if context is not None:
        if not isinstance(context, dict) or set(context) - {"language","priority","evidence","assumptions"}:
            errors.append(_err("INVALID_AGENT_CONTEXT", "agent_context has unsupported keys"))
        else:
            if context.get("priority", "balanced") not in AGENT_WEIGHTS:
                errors.append(_err("INVALID_AGENT_PRIORITY", "Unknown soft planning priority"))
            evidence = context.get("evidence", [])
            if not isinstance(evidence, list) or len(evidence) > 12 or any(
                    not isinstance(row, dict) or row.get("kind") not in
                    {"user","uploaded_document","web","inference"}
                    for row in evidence):
                errors.append(_err("INVALID_AGENT_EVIDENCE", "Provide up to 12 typed source summaries"))
            assumptions = context.get("assumptions", [])
            if not isinstance(assumptions, list) or len(assumptions) > 12:
                errors.append(_err("INVALID_AGENT_ASSUMPTIONS", "At most 12 assumptions are allowed"))
    variants = brief.get("variants", MAX_VARIANTS)
    if type(variants) is not int or not MIN_VARIANTS <= variants <= MAX_VARIANTS:
        errors.append(_err("INVALID_VARIANT_COUNT", f"variants must be {MIN_VARIANTS}..{MAX_VARIANTS}"))
    fixed = brief.get("fixed_structures")
    if fixed is not None and (not isinstance(fixed, list) or len(fixed) > 64 or
            any(not isinstance(x, dict) or x.get("kind") not in
                {"load_bearing_wall","column","shaft","stair","locked_opening"}
                for x in fixed)):
        errors.append(_err("INVALID_FIXED_STRUCTURES",
                           "fixed_structures must be a bounded list of typed structural evidence"))
    if errors:
        return None, ("invalid", errors)
    if fixed:
        # No fixed-wall/column solver exists yet. A silent skip would falsely
        # tell the Agent that immovable structural geometry was respected.
        return None, ("unsupported", [_err(
            "FIXED_STRUCTURE_NOT_GENERATIVELY_SUPPORTED",
            "Fixed walls, columns, shafts, stairs and locked openings require a structure-aware solver; no changes applied",
            kinds=sorted({x["kind"] for x in fixed}))])
    needs = []
    if not counts.get("entry"):
        needs.append(_err("ENTRY_REQUIRED", "The brief has no entry; the entrance door must open into an entry",
                          suggestion="Add rooms.entry = 1"))
    if not counts.get("living"):
        needs.append(_err("LIVING_REQUIRED", "Every phase-1 template is organised around one living room",
                          suggestion="Add rooms.living = 1"))
    if counts.get("living", 0) > 1 or counts.get("entry", 0) > 1:
        needs.append(_err("UNSUPPORTED_COUNT", "Phase 1 supports exactly one living room and one entry",
                          suggestion="Use living = 1, entry = 1"))
    if needs:
        return None, ("needs_input", needs)
    return {"id": bid, "counts": counts, "target_area_m2": area,
            "target_source": None if area is None else "brief",
            "area_basis": basis, "outline_cm": outline, "variants": variants,
            "templates": templates, "agent_context": context or {}}, None


def _outline_rect(outline):
    """Measured outline -> (x0, y0, width, depth) or (None, (status, errors))."""
    if (not isinstance(outline, list) or len(outline) < 4 or not all(
            isinstance(p, list) and len(p) == 2 and all(type(v) in (int, float) and math.isfinite(v) for v in p)
            for p in outline)):
        return None, ("invalid", [_err("INVALID_OUTLINE", "outline_cm needs >= 4 finite [x, y] points")])
    pts = [g.pt(p) for p in outline]
    closed = pts + pts[:1]
    if any(not g.is_axis_aligned(a, b) for a, b in zip(closed, closed[1:])):
        return None, ("unsupported", [_err(
            "NON_RECTILINEAR_UNSUPPORTED", "Phase 1 plans only axis-aligned (90 degree) outlines",
            suggestion="Keep the measured geometry; a rectilinear approximation needs explicit user confirmation")])
    poly = g.normalize(pts)
    if len(poly) < 4 or not g.is_simple(poly):
        return None, ("invalid", [_err("SELF_INTERSECTING_OUTLINE", "outline_cm is not a simple polygon")])
    if not g.is_rectangle(poly):
        return None, ("unsupported", [_err(
            "MEASURED_OUTLINE_NOT_RECTANGLE",
            f"Phase 1 fits templates to measured rectangles only ({len(poly)} corners given)",
            suggestion="Phase 2 will map L/U measured outlines onto template voids")])
    x0, y0, x1, y1 = g.bbox(poly)
    if (x1 - x0) % ty.GRID_CM or (y1 - y0) % ty.GRID_CM:
        return None, ("invalid", [_err("OUTLINE_OFF_GRID", f"outline dimensions must be multiples of {ty.GRID_CM} cm")])
    return (x0, y0, x1 - x0, y1 - y0), None


def minimum_gross_m2(counts: dict) -> float:
    """Conservative lower bound for a feasible plan: room minimum areas, a
    corridor allowance of 6 % and 10 % for walls."""
    net = sum(ty.ROOM_TYPES[t]["min_area_m2"] * n for t, n in counts.items())
    return round(net * 1.06 * 1.10, 2)


# --------------------------------------------------------------------------- outline geometry
def _union_perimeter(rects) -> float:
    edges_total = sum(2 * ((r[2] - r[0]) + (r[3] - r[1])) for r in rects)
    shared = 0.0
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            if a[2] == b[0] or b[2] == a[0]:
                shared += max(0, min(a[3], b[3]) - max(a[1], b[1]))
            if a[3] == b[1] or b[3] == a[1]:
                shared += max(0, min(a[2], b[2]) - max(a[0], b[0]))
    return edges_total - 2 * shared


def gross_cm2(rects) -> float:
    """Outer-face area of a simple rectilinear outline (union of room rects):
    offsetting outward by d = t_ext/2 adds P*d + 4*d^2 exactly."""
    area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in rects)
    d = WALLS["exterior"] / 2
    return area + _union_perimeter(rects) * d + 4 * d * d


# --------------------------------------------------------------------------- plan assembly
def _plan_from_rects(plan_id, rects, basis, origin=(0.0, 0.0)):
    spaces = []
    for r in rects:
        if r.get("void"):
            continue
        spec = ty.ROOM_TYPES[r["type"]]
        x0, y0, x1, y1 = (g.r(v) for v in r["rect_cm"])
        ox, oy = origin
        sp = {"id": r["room"], "name": r["name"], "function": spec["v1_function"] or r["type"],
              "room_type": r["type"],
              "boundary_cm": [[x0 + ox, y0 + oy], [x1 + ox, y0 + oy], [x1 + ox, y1 + oy], [x0 + ox, y1 + oy]]}
        if spec["min_area_m2"]:
            sp["min_net_area_m2"] = spec["min_area_m2"]
        spaces.append(sp)
    return {"schema": wg.SCHEMA, "id": plan_id, "plan_basis": basis,
            "description": "Generated by the M2 phase-1 template planner (computed, not hand-drawn).",
            "wall_thickness_cm": dict(WALLS), "ceiling_height_cm": CEILING_CM,
            "spaces": spaces, "openings": []}


def _side_interval(wall, room):
    """Along-wall interval [lo, hi] of ``room``'s net side carrying ``wall``."""
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    k = 0 if horiz else 1
    idx = next(i for i, ids in enumerate(room["side_walls"]) if wall["id"] in ids)
    net = room["net_polygon_cm"]
    a, b = net[idx], net[(idx + 1) % len(net)]
    return sorted((a[k], b[k])), k, horiz


def _wall_window(wall, rooms):
    """Usable interval of a wall: inside every adjacent room's net side and the
    wall centreline. Returns (lo, hi, binding_room_lo, binding_room_hi, k, horiz)."""
    lo, hi = sorted((wall["start_cm"][0], wall["end_cm"][0])) if wall["start_cm"][1] == wall["end_cm"][1] \
        else sorted((wall["start_cm"][1], wall["end_cm"][1]))
    b_lo = b_hi = None
    k = horiz = None
    for sid in wall["spaces"]:
        (s_lo, s_hi), k, horiz = _side_interval(wall, rooms[sid])
        if s_lo >= lo - g.EPS:
            lo, b_lo = s_lo, sid
        if s_hi <= hi + g.EPS:
            hi, b_hi = s_hi, sid
    return lo, hi, b_lo, b_hi, k, horiz


def _facing(wall, room_id):
    """Which side of the room an exterior wall is on."""
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    if horiz:
        return "south" if wall["left"] == room_id else "north"
    return "east" if wall["left"] == room_id else "west"


def _door(oid, wall, rooms, width, mode):
    lo, hi, b_lo, b_hi, k, horiz = _wall_window(wall, rooms)
    usable = hi - lo
    if mode in ("corner", "corner_high") and usable >= width + 2 * CORNER_CLEAR_CM:
        high = mode == "corner_high"
        ref = b_hi if high else b_lo
        if ref is not None:
            corner = ("east" if horiz else "north") if high else ("west" if horiz else "south")
            return {"id": oid, "type": "door", "wall": wall["id"], "width_cm": width, "height_cm": DOOR_HEIGHT_CM,
                    "from_corner": {"space": ref, "corner": corner, "clear_cm": CORNER_CLEAR_CM}}
    if usable >= width + 2 * DOOR_END_MARGIN_CM:
        start = lo + (usable - width) / 2
        start = math.floor(start)  # whole centimetres keep projections exact
        return {"id": oid, "type": "door", "wall": wall["id"], "width_cm": width, "height_cm": DOOR_HEIGHT_CM,
                "offset_cm": g.r(start - wall["start_cm"][k])}
    return None


def _usable_len(wall, rooms):
    lo, hi, *_ = _wall_window(wall, rooms)
    return hi - lo


DOOR_MODES = ("corner", "corner_high", "mid")


def place_openings(graph, rects_by_id, entrance_side, overrides=None):
    """Doors (spanning tree from the entry by access priority), entrance door,
    windows. ``overrides`` maps door id -> placement mode (repair step).
    Returns (openings, door_rows, problems)."""
    overrides = overrides or {}
    rooms = {r["id"]: r for r in graph["rooms"]}
    types = {rid: rects_by_id[rid]["type"] for rid in rooms}
    access = {rid: rects_by_id[rid].get("access") or ty.ROOM_TYPES[types[rid]]["access"] for rid in rooms}
    pair_walls: dict[tuple, list] = {}
    for w in graph["walls"]:
        if w["kind"] == "interior":
            pair_walls.setdefault(tuple(w["spaces"]), []).append(w)
    openings, doors, problems = [], [], []
    entry = next(rid for rid in sorted(rooms) if types[rid] == "entry")
    # entrance door on the entry's exterior wall, preferring the template side
    ext = [w for w in graph["walls"] if w["kind"] == "exterior" and w["spaces"] == [entry]]
    ext.sort(key=lambda w: (_facing(w, entry) != entrance_side, -_usable_len(w, rooms), w["id"]))
    ent = None
    for w in ext:
        ent = _door("door_entrance", w, rooms, ty.ROOM_TYPES["entry"]["door_cm"], "mid")
        if ent:
            break
    if ent is None:
        problems.append(_err("NO_ENTRANCE_WALL", "The entry has no exterior wall long enough for a 90 cm door",
                             room=entry))
    else:
        openings.append(ent)
    reached = {entry}
    order = [rid for t in ty.TYPE_ORDER for rid in sorted(rooms) if types[rid] == t]
    max_rank = max(len(a) for a in access.values())
    while True:
        made = False
        for rank in range(max_rank):
            for rid in order:
                if rid in reached or rank >= len(access[rid]):
                    continue
                want = access[rid][rank]
                width = min(ty.ROOM_TYPES[types[rid]]["door_cm"], 90)
                best = None
                for other in sorted(reached):
                    if types[other] != want:
                        continue
                    for w in pair_walls.get(tuple(sorted((rid, other))), []):
                        u = _usable_len(w, rooms)
                        if u >= width + 2 * DOOR_END_MARGIN_CM and (best is None or (-u, w["id"]) < best[0]):
                            best = ((-u, w["id"]), other, w)
                if best is None:
                    continue
                _, other, w = best
                mode = "mid" if types[rid] == "corridor" or types[other] == "corridor" and types[rid] in ("living", "dining") \
                    else "corner"
                mode = overrides.get(f"door_{rid}", mode)
                d = _door(f"door_{rid}", w, rooms, width, mode)
                if d is None:
                    continue
                openings.append(d)
                doors.append({"door": d["id"], "room": rid, "via": other, "via_type": want, "access_rank": rank,
                              "wall": w["id"], "placement": "from_corner" if "from_corner" in d else "mid_wall", "mode": mode})
                reached.add(rid)
                made = True
            if made:
                break
        if not made:
            break
    for rid in order:
        if rid not in reached:
            problems.append(_err("NO_ACCESS_PATH", f"{rid} has no adjacent reachable room among {access[rid]}",
                                 room=rid))
    # windows: one per room on its best exterior wall
    for rid in order:
        spec = WINDOW_SPEC.get(types[rid])
        if not spec:
            continue
        walls = [w for w in graph["walls"] if w["kind"] == "exterior" and w["spaces"] == [rid]
                 and not any(o.get("wall") == w["id"] for o in openings)]
        walls.sort(key=lambda w: (-FACING_WEIGHT[_facing(w, rid)], -_usable_len(w, rooms), w["id"]))
        for w in walls:
            lo, hi, _, _, k, _ = _wall_window(w, rooms)
            width = min(spec[0], int((hi - lo - 60) // 10 * 10))
            if width < 60:
                continue
            start = math.floor(lo + (hi - lo - width) / 2)
            openings.append({"id": f"win_{rid}", "type": "window", "wall": w["id"], "width_cm": width,
                             "height_cm": spec[1], "sill_cm": spec[2], "offset_cm": g.r(start - w["start_cm"][k])})
            break
    return openings, doors, problems


# --------------------------------------------------------------------------- checks + scoring
def room_checks(graph, types):
    rows, bad = [], []
    for r in graph["rooms"]:
        spec = ty.ROOM_TYPES[types[r["id"]]]
        x0, y0, x1, y1 = g.bbox([tuple(p) for p in r["net_polygon_cm"]])
        short, long_ = sorted((x1 - x0, y1 - y0))
        row = {"room": r["id"], "type": types[r["id"]], "net_cm": [g.r(x1 - x0), g.r(y1 - y0)],
               "net_area_m2": r["net_area_m2"], "aspect": g.r(long_ / short)}
        issues = []
        if short + g.EPS < spec["min_w"]:
            issues.append(f"short side {g.r(short)} < {spec['min_w']} cm")
        if long_ + g.EPS < spec["min_long"]:
            issues.append(f"long side {g.r(long_)} < {spec['min_long']} cm")
        if r["net_area_m2"] + 1e-9 < spec["min_area_m2"]:
            issues.append(f"area {r['net_area_m2']} < {spec['min_area_m2']} m2")
        if spec["max_aspect"] and long_ / short > spec["max_aspect"] + 1e-9:
            issues.append(f"aspect {g.r(long_ / short)} > {spec['max_aspect']}")
        # V1 space.v1 shell limits (schema/space.v1.json): x = width, y = depth
        if not (V1_SHELL["width"][0] <= x1 - x0 <= V1_SHELL["width"][1]
                and V1_SHELL["depth"][0] <= y1 - y0 <= V1_SHELL["depth"][1]):
            issues.append(f"net {g.r(x1 - x0)} x {g.r(y1 - y0)} cm outside V1 shell limits {V1_SHELL}")
        row["ok"] = not issues
        if issues:
            row["issues"] = issues
            bad.append(row)
        rows.append(row)
    return rows, bad


def privacy_check(doors, types):
    bad = []
    for d in doors:
        t = types[d["room"]]
        if t in ty.PRIVATE_TYPES and d["via_type"] not in ("corridor", "living"):
            bad.append(d)
        if t == "bathroom" and d["via_type"] not in ("corridor", "master_bedroom", "bedroom"):
            bad.append(d)
    return bad


def score(graph, types, doors, brief, measured):
    rooms = {r["id"]: r for r in graph["rooms"]}
    # area error against the requested basis
    if brief["area_basis"] == "net":
        actual = measured["net_total_m2"]
    else:
        actual = measured["gross_m2"]
    target = brief["target_area_m2"]
    if target is None:
        # No target on this basis (measured outline + net basis without a net
        # target): area is neutral for every candidate; nothing is invented.
        area_err, s_area = None, 1.0
    else:
        area_err = abs(actual - target) / target
        s_area = max(0.0, 1.0 - area_err / 0.05)
    # daylight-facing exterior length of living + bedrooms
    facade = lit = 0.0
    lit_rooms = set()
    by_room = {}
    for w in graph["walls"]:
        if w["kind"] != "exterior":
            continue
        rid = w["spaces"][0]
        wt = FACING_WEIGHT[_facing(w, rid)] * w["length_cm"]
        facade += wt
        if ty.ROOM_TYPES[types[rid]]["daylight"]:
            lit += wt
            lit_rooms.add(rid)
            by_room.setdefault(rid, {}).setdefault(_facing(w, rid), 0.0)
            by_room[rid][_facing(w, rid)] = g.r(by_room[rid][_facing(w, rid)] + w["length_cm"])
    want = sorted(rid for rid in rooms if ty.ROOM_TYPES[types[rid]]["daylight"])
    share = lit / facade if facade else 0.0
    s_day = 0.7 * min(1.0, share / 0.75) + 0.3 * (len(lit_rooms) / len(want) if want else 1.0)
    # quiet / active separation
    total_int = qa = 0.0
    for w in graph["walls"]:
        if w["kind"] != "interior":
            continue
        total_int += w["length_cm"]
        zones = {ty.ROOM_TYPES[types[s]]["zone"] for s in w["spaces"]}
        if zones == {"quiet", "active"}:
            qa += w["length_cm"]
    qa_doors = [d["door"] for d in doors if {ty.ROOM_TYPES[types[d["room"]]]["zone"],
                                             ty.ROOM_TYPES[d["via_type"]]["zone"]} == {"quiet", "active"}]
    s_sep = max(0.0, min(1.0, 1.0 - qa / total_int - 0.1 * len(qa_doors))) if total_int else 1.0
    # corridor share of net area
    net_total = sum(r["net_area_m2"] for r in graph["rooms"])
    corr = sum(r["net_area_m2"] for r in graph["rooms"] if types[r["id"]] == "corridor")
    ratio = corr / net_total if net_total else 0.0
    s_corr = 1.0 - max(0.0, min(1.0, (ratio - 0.05) / 0.12))
    parts = {"area": s_area, "daylight": s_day, "separation": s_sep, "corridor": s_corr}
    weights = AGENT_WEIGHTS[brief["agent_context"].get("priority", "balanced")]
    total = 100 * sum(weights[k] * v for k, v in parts.items())
    return {
        "total": round(total, 4),
        "weights": dict(weights),
        "components": {k: round(v, 6) for k, v in parts.items()},
        "evidence": {
            "area": {"basis": brief["area_basis"], "target_m2": target,
                     "target_source": brief["target_source"], "actual_m2": actual,
                     "error_ratio": None if area_err is None else round(area_err, 6),
                     "scoring": "neutral_no_target" if target is None else "target_error"},
            "daylight": {"facing_weights": dict(FACING_WEIGHT), "weighted_facade_cm": g.r(facade),
                         "weighted_living_bedroom_facade_cm": g.r(lit), "share": round(share, 6),
                         "rooms_with_exterior_wall": sorted(lit_rooms), "rooms_wanting_daylight": want,
                         "exterior_length_by_room_cm": {k: by_room[k] for k in sorted(by_room)}},
            "separation": {"quiet_active_wall_cm": g.r(qa), "interior_wall_cm": g.r(total_int),
                           "quiet_active_doors": qa_doors},
            "corridor": {"corridor_net_m2": g.r(corr), "net_total_m2": g.r(net_total), "ratio": round(ratio, 6)},
        },
    }


# --------------------------------------------------------------------------- candidates
def _size_concept(tree, aspect, brief, void_w):
    """Bounding box (w, d) whose sliced outline meets the target area."""
    target = brief["target_area_m2"] * 1e4
    t = WALLS["exterior"]
    # first guess: a rectangle ignoring voids
    d = (-t * (aspect + 1) + math.sqrt((t * (aspect + 1)) ** 2 - 4 * aspect * (t * t - target))) / (2 * aspect)
    w = aspect * d
    for _ in range(AREA_ITERATIONS):
        W = round(w / OUTLINE_SNAP_CM) * OUTLINE_SNAP_CM
        D = round(d / OUTLINE_SNAP_CM) * OUTLINE_SNAP_CM
        rects, _ = ty.layout(tree, W, D, void_w)
        room_rects = [r["rect_cm"] for r in rects if not r.get("void")]
        if brief["area_basis"] == "net":
            plan = _plan_from_rects("sizing", rects, "concept")
            try:
                graph = wg.build(plan)
                measured = sum(r["net_area_m2"] for r in graph["rooms"]) * 1e4
            except wg.PlanError:
                measured = gross_cm2(room_rects) * 0.85
        else:
            measured = gross_cm2(room_rects)
        f = math.sqrt(target / measured)
        w, d = W * f, D * f
    return round(w / OUTLINE_SNAP_CM) * OUTLINE_SNAP_CM, round(d / OUTLINE_SNAP_CM) * OUTLINE_SNAP_CM


def _candidate_id(brief_id, tpl_id, aspect, mirrored):
    """<brief>__<t#>_a<aspect*100>[_m]; short enough for V1 scene ids (<= 80
    with the room id appended)."""
    return f"{brief_id}__{tpl_id.split('_')[0]}_a{int(round(aspect * 100))}{'_m' if mirrored else ''}"


def _candidate(brief, tpl, aspect, mirrored, outline_rect, overrides=None, measured_void=None):
    rooms = ty.room_list(brief["counts"])
    assigned, unplaced = ty.assign_groups(tpl, rooms)
    base = {"template": tpl["id"], "aspect": aspect, "mirrored": mirrored}
    if unplaced:
        return {**base, "ok": False, "reasons": [_err(
            "TEMPLATE_CANNOT_HOST", f"{tpl['id']} has no slot for {[r['id'] for r in unplaced]}",
            rooms=[r["id"] for r in unplaced])]}
    tree = ty.expand(tpl, assigned)
    void_w = sum(ty.room_weight(lf) for lf in ty.leaves(tree) if "type" in lf)
    if outline_rect is None:
        W, D = _size_concept(tree, aspect, brief, void_w)
        origin = (0.0, 0.0)
        basis = "concept"
    else:
        origin = (outline_rect[0], outline_rect[1])
        W, D = outline_rect[2], outline_rect[3]
        basis = "measured"
    rects, violations = ty.layout(tree, W, D, void_w)
    if violations:
        return {**base, "ok": False, "bbox_cm": [W, D], "reasons": violations}
    if mirrored:
        rects = ty.mirror_x(rects, W)
    if measured_void is not None:
        voids = [r["rect_cm"] for r in rects if r.get("void")]
        if (len(voids) != 1 or
                any(abs(float(a)-float(b)) > 1e-4
                    for a,b in zip(voids[0], measured_void))):
            return {**base, "ok": False, "reasons": [_err(
                "MEASURED_OUTLINE_MISMATCH",
                "Generated footprint would modify the supplied measured outline")]}
    entrance_side = tpl["entrance_side"]
    if mirrored and entrance_side in ("east", "west"):
        entrance_side = "west" if entrance_side == "east" else "east"
    pid = _candidate_id(brief["id"], tpl["id"], aspect, mirrored)
    plan = _plan_from_rects(pid, rects, basis, origin)
    try:
        graph0 = wg.build(plan)
    except wg.PlanError as e:
        if not any(x["code"] == "MIXED_THICKNESS_ON_ROOM_SIDE" for x in e.errors):
            return {**base, "ok": False, "bbox_cm": [W, D], "reasons": e.errors}
        # A room side that is partly interior and partly exterior wall (L
        # outlines): keep it straight with the approved M1b face alignment.
        plan["wall_alignment"] = "flush_room_faces"
        try:
            graph0 = wg.build(plan)
        except wg.PlanError as e2:
            return {**base, "ok": False, "bbox_cm": [W, D], "reasons": e2.errors}
    by_id = {r["room"]: r for r in rects if not r.get("void")}
    types = {rid: r["type"] for rid, r in by_id.items()}
    checks, bad_rooms = room_checks(graph0, types)
    openings, doors, problems = place_openings(graph0, by_id, entrance_side, overrides)
    plan["openings"] = openings
    plan["entrance_opening"] = "door_entrance"
    out = {**base, "door_overrides": dict(sorted((overrides or {}).items())), "plan_id": pid, "plan_basis": basis, "bbox_cm": [W, D], "plan": plan,
           "room_checks": checks, "doors": doors, "types": types,
           "voids_cm": [r["rect_cm"] for r in rects if r.get("void")]}
    reasons = []
    if bad_rooms:
        reasons.append(_err("ROOM_MINIMUM_UNMET", "Room dimension/area/aspect rules failed", rooms=bad_rooms))
    reasons += problems
    priv = privacy_check(doors, types)
    if priv:
        reasons.append(_err("PRIVACY_RULE", "Private room opens onto a non-circulation room", doors=priv))
    if reasons:
        return {**out, "ok": False, "reasons": reasons}
    geo = validator.evaluate(plan, furnish=False)
    if not geo.get("ok"):
        return {**out, "ok": False, "reasons": [_err("GEOMETRY_GATES_FAILED", "Geometry gates failed",
                                                     failed=geo.get("failed_gates") or geo.get("errors"))]}
    g4 = next(x for x in geo["gates"] if x["id"] == "G4_area")["detail"]
    measured = {"gross_m2": g4["gross_m2"], "net_total_m2": g4["net_total_m2"], "wall_m2": g4["wall_m2"]}
    out["measured"] = measured
    out["score"] = score(geo["graph"], types, doors, brief, measured)
    out["ok"] = True
    return out


def _furnish_plan(plan, types):
    """V1 furnishing for rooms V1 has recipes for; V2 fixture recipes (phase 2)
    for kitchen, bathroom and entry. V1 RECIPES are never extended."""
    plan = copy.deepcopy(plan)
    plan["extra_gates"] = ["G8_circulation"]  # stored with the plan: re-validation reproduces G8
    policy = []
    for sp in plan["spaces"]:
        t = types[sp["id"]]
        req = ty.ROOM_TYPES[t]["furnish"]
        if req:
            sp["furnish"] = {"request": req}
            policy.append({"room": sp["id"], "type": t, "policy": "furnish_v1", "request": req})
        elif t in fixtures.V2_RECIPES:
            sp["furnish"] = {"v2_recipe": fixtures.V2_RECIPES[t]}
            policy.append({"room": sp["id"], "type": t, "policy": "furnish_v2_fixtures",
                           "recipe": fixtures.V2_RECIPES[t]})
        else:
            policy.append({"room": sp["id"], "type": t, "policy": "no_v1_recipe",
                           "note": "V1 has no recipe for this room type; left empty, V1 recipes not extended"})
    return plan, policy


MAX_DOOR_REPAIRS = 4


def _blocked_doors(res):
    """Doors a repair may move: G6 doors with furniture in their clear zone,
    and G8 frontier doors (reached on one side, not on the other with the
    furniture in place). Anything else (unreachable rooms, malformed
    entrance) is not repairable by moving a door."""
    gates = {x["id"]: x for x in res.get("gates", [])}
    doors = set()
    g6 = gates.get("G6_passage")
    if g6 is not None and not g6["pass"]:
        probs = g6["detail"]["problems"]
        if any(p["code"] != "DOOR_CLEARANCE_BLOCKED" for p in probs):
            return []
        doors |= {p["door"] for p in probs}
    g8 = gates.get("G8_circulation")
    if g8 is not None and not g8["pass"]:
        sides, by_room = {}, {}
        for row in g8["detail"].get("door_sides", []):
            sides.setdefault(row["door"], []).append(row["reached"])
            by_room.setdefault(row["room"], []).append((row["door"], row["reached"]))
        doors |= {d for d, v in sides.items() if any(v) and not all(v)}
        # Walking stops inside a room (its furniture cuts it in two): move the
        # door(s) we arrive through, so V1 lays that room out around a new
        # door position.
        for rows in by_room.values():
            if any(r for _, r in rows) and not all(r for _, r in rows):
                doors |= {d for d, r in rows if r and all(sides[d])}
    return sorted(doors)


def _furnish_with_repair(nb, c, outline_rect, templates_by_id, measured_void=None):
    """Furnish through V1 and gate. When the ONLY failure is furniture inside a
    door clear zone, move just those doors to the next placement mode
    (corner -> corner_high -> mid, cyclic) and re-run everything. Bounded and
    deterministic; every attempt is reported."""
    overrides = dict(c.get("door_overrides") or {})
    repairs = []
    tpl = templates_by_id[c["template"]]
    for attempt in range(MAX_DOOR_REPAIRS + 1):
        fplan, policy = _furnish_plan(c["plan"], c["types"])
        # Preserve full G8 evaluation for stock and for every otherwise
        # valid generated proposal. If a generated candidate already fails
        # geometry, door or furniture gates, an expensive G8 walk cannot save
        # it and is explicitly marked not_evaluated (never silently passed).
        res = validator.evaluate(
            fplan, fast_fail_circulation=c["template"].startswith("s"))
        if res["ok"] or attempt == MAX_DOOR_REPAIRS:
            return c, fplan, policy, res, repairs
        failed = set(res.get("failed_gates") or [])
        blocked = _blocked_doors(res)
        if not failed <= {"G6_passage", "G8_circulation"} or not blocked:
            return c, fplan, policy, res, repairs
        modes = {d["door"]: d["mode"] for d in c["doors"]}
        for door in blocked:
            cur = overrides.get(door, modes.get(door, "mid"))
            overrides[door] = DOOR_MODES[(DOOR_MODES.index(cur) + 1) % len(DOOR_MODES)]
        repairs.append({"attempt": attempt + 1, "blocked_doors": blocked,
                        "new_modes": {d: overrides[d] for d in blocked}})
        nxt = _candidate(nb, tpl, c["aspect"], c["mirrored"], outline_rect, overrides,
                         measured_void=measured_void)
        if not nxt["ok"]:
            return c, fplan, policy, res, repairs
        c = nxt
    return c, fplan, policy, res, repairs


def _summary_gates(result):
    return {x["id"]: x["pass"] for x in result.get("gates", [])}


def _echo_id(brief):
    """Echo the caller's id only when it is a plain string (always JSON-safe)."""
    bid = brief.get("id") if isinstance(brief, dict) else None
    return bid if isinstance(bid, str) else None


def generate(brief: dict) -> dict:
    """Plan 2-3 ranked, fully gated variants for a brief. Deterministic."""
    nb, fail = parse_brief(brief)
    if fail:
        status, errors = fail
        return {"schema": RESULT_SCHEMA, "brief_id": _echo_id(brief),
                "ok": False, "status": status, "errors": errors}
    outline_rect = None
    measured_l = None
    if nb["outline_cm"] is not None:
        outline_rect, fail = _outline_rect(nb["outline_cm"])
        if fail and fail[0] == "unsupported" and fail[1][0]["code"] == "MEASURED_OUTLINE_NOT_RECTANGLE":
            measured_l = ts.measured_l_spec(nb["outline_cm"])
            if measured_l is not None:
                outline_rect, fail = measured_l["bbox"], None
        if fail:
            return {"schema": RESULT_SCHEMA, "brief_id": nb["id"], "ok": False, "status": fail[0],
                    "errors": fail[1]}
        if measured_l is not None:
            # Gross area derives from the ORIGINAL measured polygon, not its bounding box.
            polygon = g.normalize([g.pt(p) for p in nb["outline_cm"]])
            perimeter = sum(math.dist(a,b) for a,b in g.edges(polygon))
            measured_gross = round((g.area(polygon) + perimeter*WALLS["exterior"]/2 +
                                    WALLS["exterior"]**2) / 1e4, 4)
        else:
            measured_gross = round(gross_cm2([[0, 0, outline_rect[2], outline_rect[3]]]) / 1e4, 4)
        if nb["target_area_m2"] is None and nb["area_basis"] == "gross":
            nb["target_area_m2"] = measured_gross
            nb["target_source"] = "measured_outline_gross"
    need = minimum_gross_m2(nb["counts"])
    if outline_rect is not None:
        avail = measured_gross  # the physical outline bounds feasibility
    else:
        avail = nb["target_area_m2"] if nb["area_basis"] == "gross" else nb["target_area_m2"] * 1.12
    if avail < need:
        return {"schema": RESULT_SCHEMA, "brief_id": nb["id"], "ok": False, "status": "needs_input",
                "room_counts": nb["counts"],
                "errors": [_err("AREA_TOO_SMALL",
                                f"{avail if outline_rect is not None else nb['target_area_m2']} m2 "
                                f"({'measured gross' if outline_rect is not None else nb['area_basis']}) "
                                f"cannot hold the requested rooms "
                                f"at their minimum sizes (needs about {need} m2 gross)",
                                minimum_gross_m2=need,
                                suggestion="Increase the area or reduce the room counts")]}
    templates = ts.measured_l_templates(measured_l) if measured_l else ty.load_templates()
    generated = [] if measured_l else ts.compact_templates(nb["counts"])
    if nb["templates"]:
        templates = [t for t in templates + generated if t["id"] in nb["templates"]]
    candidates = []
    def enumerate_candidates(pool):
        for tpl in pool:
            aspects = tpl["outline"]["aspects"] if outline_rect is None else [
                round(outline_rect[2] / outline_rect[3], 4)]
            for aspect in aspects:
                for mirrored in (False, True):
                    candidates.append(_candidate(nb, tpl, aspect, mirrored, outline_rect,
                                                 measured_void=(measured_l or {}).get("void_local_cm")))
    enumerate_candidates(templates)
    # Preserve established plans when the stock templates are already diverse.
    # Expand the topology search only for sparse/compact briefs, or if requested.
    stock_valid = [c for c in candidates if c["ok"]]
    if not nb["templates"] and measured_l is None and (
            len(stock_valid) < MIN_VARIANTS or
            len({c["template"] for c in stock_valid}) < MIN_VARIANTS):
        templates += generated
        enumerate_candidates(generated)
    template_lookup = {t["id"]: t for t in templates}
    valid = [c for c in candidates if c["ok"]]
    # Rank *generated* layouts for real furnishing headroom, not just a
    # visually pleasing aspect ratio. A bedroom that barely satisfies the
    # geometric minimum can be impossible to furnish with verified beds and
    # wardrobes; probing it first wasted the bounded search budget.
    # Stock templates keep their stable legacy order and golden fingerprints.
    def furnishing_headroom(c):
        ratios = [
            row["net_area_m2"] / ty.ROOM_TYPES[row["type"]]["min_area_m2"]
            for row in c["room_checks"]
            if ty.ROOM_TYPES[row["type"]]["furnish"]
            and ty.ROOM_TYPES[row["type"]]["min_area_m2"] > 0
        ]
        return min(ratios) if ratios else 1.0

    multi_bedroom = (nb["counts"].get("master_bedroom", 0) +
                     nb["counts"].get("bedroom", 0)) >= 2

    def search_order(c):
        if c["template"].startswith("s"):
            # The compact one-bedroom family has no corridor spine and uses
            # the previously verified near-square search order. Large area
            # ratios in a sliver-shaped room do NOT predict furnishing success.
            if not multi_bedroom:
                return (1, 0, abs(c["aspect"] - 1.0), c["template"],
                        c["mirrored"], -c["score"]["total"])
            # Multiple bedrooms: prefer a real corridor connecting each
            # room and favor layouts with enough floor area for published beds,
            # tables and wardrobes before spending the expensive G8 budget.
            spine = "_generated_corridor_spine" in c["template"]
            split_bedrooms = "_generated_split_bedroom_spine" in c["template"]
            if spine:
                # Bedroom area headroom is the stronger predictor here.
                return (1, 0, -furnishing_headroom(c),
                        -c["score"]["total"], c["template"], c["aspect"], c["mirrored"])
            if split_bedrooms:
                # This family already balances bedroom counts across wings;
                # stronger overall adjacency/space score selects the first
                # geometry to furnish, before fragile narrow alternatives.
                return (1, 1, -c["score"]["total"],
                        -furnishing_headroom(c), c["template"], c["aspect"], c["mirrored"])
            return (1, 2, -furnishing_headroom(c),
                    -c["score"]["total"], c["template"], c["aspect"], c["mirrored"])
        return (0, -c["score"]["total"], c["template"], c["aspect"], c["mirrored"])
    valid.sort(key=search_order)
    rejected = [{"plan": _candidate_id(nb["id"], c["template"], c["aspect"], c["mirrored"]),
                 "template": c["template"], "reasons": c["reasons"]} for c in candidates if not c["ok"]]
    # Diversity order: best of each template, then other aspects of a template,
    # and only then mirror images (same rooms, opposite handedness).
    picks, furnish_rejects = [], []

    def tier(i, c):
        before = valid[:i]
        if c["template"] not in {v["template"] for v in before}:
            return 0
        if not multi_bedroom and c["mirrored"]:
            # In a compact one-bedroom home the best-sized plan's mirrored
            # orientation is more promising than a long, thin next aspect.
            # It is still a different measured placement, not a claimed
            # different access topology.
            if any(v["template"] == c["template"] and
                   v["aspect"] == c["aspect"] and not v["mirrored"]
                   for v in before):
                return 1
        if (c["template"], c["aspect"]) not in {
                (v["template"], v["aspect"]) for v in before}:
            return 2 if not multi_bedroom else 1
        return 3 if not multi_bedroom else 2
    queue = [c for _, _, c in sorted(((tier(i, c), i, c) for i, c in enumerate(valid)), key=lambda x: x[:2])]
    generated_attempts = 0
    geometry_seen = set()
    search_budget_exhausted = False
    for c in queue:
        if len(picks) >= nb["variants"]:
            break
        # Different template names are not proof of different actual plans.
        geometry_sig = tuple(
            (sp["id"], tuple(tuple(p) for p in sp["boundary_cm"]))
            for sp in c["plan"]["spaces"])
        if geometry_sig in geometry_seen:
            continue
        geometry_seen.add(geometry_sig)
        is_generated = c["template"].startswith("s")
        if is_generated:
            if generated_attempts >= MAX_GENERATED_FURNISH_ATTEMPTS:
                search_budget_exhausted = True
                break
            generated_attempts += 1
        c, fplan, policy, res, repairs = _furnish_with_repair(nb, c, outline_rect, template_lookup,
                                                              (measured_l or {}).get("void_local_cm"))
        if not res["ok"]:
            furnish_rejects.append({"plan": c["plan_id"], "failed_gates": res.get("failed_gates"),
                                    "errors": res.get("errors"), "door_repairs": repairs})
            continue
        c["door_repairs"] = repairs
        res["fingerprint"] = validator.fingerprint(res)
        picks.append((c, fplan, policy, res))
    if len(picks) < MIN_VARIANTS:
        reasons = sorted({(r["code"], r.get("message", "")) for c in rejected for r in c["reasons"]})
        code = "SEARCH_BUDGET_EXHAUSTED" if search_budget_exhausted else "NO_FEASIBLE_LAYOUT"
        return {"schema": RESULT_SCHEMA, "brief_id": nb["id"], "ok": False, "status": "needs_input",
                "room_counts": nb["counts"], "valid_variants": len(picks),
                "errors": [_err(code,
                                f"Only {len(picks)} variant(s) were validated; at least {MIN_VARIANTS} required",
                                reason_codes=sorted({c for c, _ in reasons}),
                                suggestion=("Use a new constraint/area or retry with a narrower topology"
                                            if search_budget_exhausted else
                                            "Increase the area, change the outline or reduce the room counts"))],
                "rejected_candidates": rejected, "furnish_rejected": furnish_rejects,
                "generated_attempts": generated_attempts}
    # Search order may prioritize feasibility; published ranks always remain
    # sorted by the evaluated score, independently of search heuristics.
    picks.sort(key=lambda row: -row[0]["score"]["total"])
    variants = []
    for rank, (c, fplan, policy, res) in enumerate(picks, start=1):
        rooms_by = {r["id"]: r for r in res["rooms"]}
        for row in policy:
            fz = rooms_by[row["room"]]["furnishing"]
            row["status"] = fz["status"] if row["policy"] != "no_v1_recipe" else "no_v1_recipe"
            row["items"] = len(fz.get("items", []))
            if row["policy"] == "furnish_v2_fixtures":
                row["asset_gaps"] = fz.get("asset_gaps", [])
        counts = {}
        for t in c["types"].values():
            counts[t] = counts.get(t, 0) + 1
        g4 = next(x for x in res["gates"] if x["id"] == "G4_area")["detail"]
        ev = c["score"]["evidence"]["area"]
        variants.append({
            "variant_id": f"{nb['id']}_v{rank}",
            "rank": rank, "template": c["template"], "aspect": c["aspect"], "mirrored": c["mirrored"],
            "plan_id": c["plan_id"], "plan_basis": c["plan_basis"], "bbox_cm": c["bbox_cm"],
            "voids_cm": c["voids_cm"],
            "room_counts": {t: counts[t] for t in ty.TYPE_ORDER if t in counts},
            # target_m2 / error_ratio are the score's own values (one source);
            # gross_error_ratio exists only when the target is a gross target.
            "area": {"basis": nb["area_basis"], "target_m2": ev["target_m2"],
                     "target_source": ev["target_source"], "error_ratio": ev["error_ratio"],
                     "gross_m2": g4["gross_m2"],
                     "net_total_m2": g4["net_total_m2"], "wall_m2": g4["wall_m2"],
                     "gross_error_ratio": (round(abs(g4["gross_m2"] - ev["target_m2"]) / ev["target_m2"], 6)
                                           if ev["target_m2"] is not None and nb["area_basis"] == "gross" else None),
                     "closure_error_ratio": g4["closure_error_ratio"]},
            "score": c["score"],
            "gates": _summary_gates(res),
            "room_checks": c["room_checks"], "doors": c["doors"], "door_repairs": c["door_repairs"],
            "furnish_policy": policy,
            "plan": fplan, "evaluation_fingerprint": res["fingerprint"], "evaluation": res,
        })
    out = {"schema": RESULT_SCHEMA, "brief_id": nb["id"], "ok": True, "status": "ok",
           "room_counts": nb["counts"], "target_area_m2": nb["target_area_m2"],
           "target_source": nb["target_source"], "area_basis": nb["area_basis"],
           "plan_basis": variants[0]["plan_basis"],
           "candidates_evaluated": len(candidates), "candidates_valid": len(valid),
           "ranking": [{"rank": v["rank"], "variant_id": v["variant_id"], "template": v["template"],
                        "score": v["score"]["total"]} for v in variants],
           "variants": variants, "rejected_candidates": rejected, "furnish_rejected": furnish_rejects}
    if nb["agent_context"]:
        out["planning_context"] = {
            "priority": nb["agent_context"].get("priority", "balanced"),
            "language": nb["agent_context"].get("language"),
            "evidence_count": len(nb["agent_context"].get("evidence", [])),
            "local_code_verified_by_engine": False,
        }
    if generated_attempts:
        out["generated_attempts"] = generated_attempts
    out["fingerprint"] = validator.fingerprint(out)
    return out
