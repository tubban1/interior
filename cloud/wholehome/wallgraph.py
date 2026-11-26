"""Floor-level WallGraph: one entity per physical wall run, projected per room.

Input  : ``interior.wholehome.floor.v0`` (see examples/three_space.v0.json).
Output : nodes, walls (single source of truth for shared walls and their
         openings), room net polygons, and per-room V1 ``space.v1`` params
         whose local walls/openings are a pure projection of the graph.

Conventions
-----------
* Floor frame, centimetres, +x east, +y north.
* ``boundary_cm`` of a space is its wall-CENTRELINE polygon. Spaces must tile
  without overlap; a shared edge becomes ONE interior wall, an unshared edge
  one exterior wall. Every wall is centred on its line (thickness/2 each side).
* A wall is a maximal straight run with a constant (left, right) space pair.
  Its start node is its west (horizontal) or south (vertical) end; opening
  ``offset_cm`` is measured along the centreline from that start node.
* ``wall_alignment`` (M1b, opt-in): ``"centered"`` (default, M0.5 behaviour,
  every room side must have one wall thickness) or ``"flush_room_faces"``:
  on a straight room side whose walls differ in thickness, the room's net
  edge sits at the LARGEST half-thickness and every thinner wall on that side
  is thickened toward that room (``face_offsets_cm``), so the side stays
  straight and the walls still fill exactly the space between net polygons.
* An opening is placed either with ``offset_cm`` (centreline, from the wall
  start node) or with ``from_corner: {space, corner, clear_cm}`` (M1b): the
  clear distance from that room's inner wall-face corner to the opening edge,
  converted exactly into the centreline offset.
* P0 supports only rectilinear (axis-aligned) boundaries. Anything else
  returns ``status="unsupported"``; measured geometry is never replaced by an
  approximation without explicit user confirmation.

This module never imports or mutates V1 code; V1 is only *called* by
``validator``/``furnish`` through ``engine.make_space``/``compile_scene``.
"""
from __future__ import annotations

import copy
import math
import re

from . import geometry as g

SCHEMA = "interior.wholehome.floor.v0"
EXTERIOR = "exterior"
MIN_DOOR_WIDTH_CM = 75.0          # clear opening; matches V1 75 cm door guard depth
NEAR_GAP_CM = 60.0                # facing spaces closer than this but not touching
OPENING_TYPES = ("door", "window", "french_window", "arch")
WALL_ALIGNMENTS = ("centered", "flush_room_faces")
# corner names valid for a wall orientation (horizontal walls run west->east,
# vertical walls south->north)
CORNERS = {True: ("west", "east"), False: ("south", "north")}
# Openings a person walks through. Connectivity, minimum clear width, zero
# sill and the clear-zone obstruction check all apply to EVERY type listed here.
PASSABLE_TYPES = ("door", "arch", "french_window")
V1_ROOM_FUNCTIONS = ("living", "bedroom", "study", "dining", "multi_use")
_ID = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
DEFAULT_SURFACES = {
    "floor": {"material": "oak", "color": "#C99B68"},
    "wall": {"material": "paint", "color": "#F3EDE2"},
    "ceiling": {"material": "plaster", "color": "#F5F0E7"},
}


class PlanError(Exception):
    def __init__(self, status: str, errors: list[dict]):
        super().__init__(errors[0]["code"] if errors else status)
        self.status = status
        self.errors = errors


def _err(code: str, message: str, ref=None, suggestion: str | None = None) -> dict:
    out = {"code": code, "message": message}
    if ref is not None:
        out["ref"] = ref
    if suggestion:
        out["suggestion"] = suggestion
    return out


# --------------------------------------------------------------------------- spaces
def _parse_spaces(plan: dict) -> dict:
    errors, unsupported = [], []
    spaces = plan.get("spaces")
    if not isinstance(spaces, list) or not spaces:
        raise PlanError("invalid", [_err("NO_SPACES", "Plan must list at least one space")])
    out = {}
    for idx, s in enumerate(spaces):
        sid = s.get("id") if isinstance(s, dict) else None
        if not isinstance(sid, str) or not _ID.match(sid) or sid == EXTERIOR:
            errors.append(_err("INVALID_SPACE_ID", "Space id must match ^[a-z][a-z0-9_]{0,39}$", idx))
            continue
        if sid in out:
            errors.append(_err("DUPLICATE_SPACE_ID", "Space ids must be unique", sid))
            continue
        raw = s.get("boundary_cm")
        if (not isinstance(raw, list) or len(raw) < 4 or not all(
                isinstance(p, list) and len(p) == 2 and all(
                    type(v) in (int, float) and math.isfinite(v) for v in p) for p in raw)):
            errors.append(_err("INVALID_BOUNDARY", "boundary_cm needs >=4 finite [x,y] points", sid))
            continue
        pts = [g.pt(p) for p in raw]
        closed = pts + pts[:1]
        if any(math.dist(a, b) <= g.EPS for a, b in zip(closed, closed[1:])):
            errors.append(_err("INVALID_WALL_SEGMENT", "Boundary has a zero-length wall segment", sid,
                               "Remove repeated consecutive points"))
            continue
        if any(not g.is_axis_aligned(a, b) for a, b in zip(closed, closed[1:])):
            unsupported.append(_err(
                "NON_RECTILINEAR_UNSUPPORTED",
                "P0 exact planning supports only axis-aligned (90 degree) walls", sid,
                "Keep the measured geometry; a rectilinear approximation may be proposed "
                "as a concept but requires explicit user confirmation"))
            continue
        poly = g.normalize(pts)
        if len(poly) < 4 or not g.is_simple(poly) or g.area(poly) <= g.EPS:
            errors.append(_err("SELF_INTERSECTING_BOUNDARY", "Boundary is not a simple polygon", sid))
            continue
        out[sid] = {
            "id": sid,
            "name": str(s.get("name") or sid),
            "function": str(s.get("function") or "multi_use"),
            "boundary_cm": poly,
            "min_net_area_m2": s.get("min_net_area_m2"),
            "max_net_area_m2": s.get("max_net_area_m2"),
            "furnish": copy.deepcopy(s.get("furnish")),
        }
    if unsupported:
        raise PlanError("unsupported", unsupported + errors)
    if errors:
        raise PlanError("invalid", errors)
    return out


def _tiling_checks(spaces: dict) -> list[dict]:
    """Overlap, enclosed gaps, near-miss gaps (exact compressed grid)."""
    polys = {sid: s["boundary_cm"] for sid, s in sorted(spaces.items())}
    grid = g.Grid(list(polys.values()), [])
    nx, ny = len(grid.xs) - 1, len(grid.ys) - 1
    owner = {}
    overlaps = {}
    for i, j, cx, cy, a in grid.cells():
        inside = [sid for sid, poly in polys.items() if g.contains(poly, cx, cy)]
        owner[(i, j)] = inside
        if len(inside) > 1:
            key = tuple(inside)
            overlaps[key] = overlaps.get(key, 0.0) + a
    errors = [_err("SPACE_OVERLAP", f"Spaces overlap by {area / 1e4:.4f} m2", list(ids),
                   "Adjust boundaries so spaces only share edges")
              for ids, area in sorted(overlaps.items())]
    # Flood fill empty cells from the padded outer ring; unreached empty = enclosed gap.
    seen = set()
    stack = [(i, j) for i in range(nx) for j in range(ny) if i in (0, nx - 1) or j in (0, ny - 1)]
    while stack:
        c = stack.pop()
        if c in seen or owner[c]:
            continue
        seen.add(c)
        i, j = c
        stack.extend(n for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1))
                     if 0 <= n[0] < nx and 0 <= n[1] < ny)
    gap = sum((grid.xs[i + 1] - grid.xs[i]) * (grid.ys[j + 1] - grid.ys[j])
              for (i, j), ins in owner.items() if not ins and (i, j) not in seen)
    if gap > g.EPS:
        errors.append(_err("ENCLOSED_GAP", f"Unassigned area of {gap / 1e4:.4f} m2 enclosed by spaces",
                           None, "Assign the gap to a space (e.g. corridor) or close it"))
    # Facing parallel edges of different spaces, 0 < distance < NEAR_GAP_CM.
    ids = sorted(polys)
    for ai, a in enumerate(ids):
        for b in ids[ai + 1:]:
            for (p, q) in g.edges(polys[a]):
                for (s, t) in g.edges(polys[b]):
                    for axis in (0, 1):  # axis = coordinate that is constant
                        if abs(p[axis] - q[axis]) > g.EPS or abs(s[axis] - t[axis]) > g.EPS:
                            continue
                        d = abs(p[axis] - s[axis])
                        o = 1 - axis
                        lo = max(min(p[o], q[o]), min(s[o], t[o]))
                        hi = min(max(p[o], q[o]), max(s[o], t[o]))
                        if g.EPS < d < NEAR_GAP_CM and hi - lo > g.EPS:
                            errors.append(_err("ABNORMAL_GAP",
                                               f"{a} and {b} face each other {d:g} cm apart",
                                               [a, b], "Make them share the wall line or separate by a real space"))
    return errors


# --------------------------------------------------------------------------- graph
def _elementary_segments(spaces: dict):
    """Split every boundary edge at every vertex lying on it; record sides."""
    verts = sorted({p for s in spaces.values() for p in s["boundary_cm"]})
    segs: dict[tuple, dict] = {}
    conflicts = []
    for sid, s in sorted(spaces.items()):
        for a, b in g.edges(s["boundary_cm"]):
            horiz = abs(a[1] - b[1]) < g.EPS
            o = "h" if horiz else "v"
            c = a[1] if horiz else a[0]
            k = 0 if horiz else 1
            lo, hi = sorted((a[k], b[k]))
            cuts = sorted({lo, hi} | {v[k] for v in verts
                                      if abs((v[1] if horiz else v[0]) - c) < g.EPS and lo < v[k] < hi})
            forward = b[k] > a[k]
            # CCW: interior on the left. h forward(+x) -> interior north(pos);
            # v forward(+y) -> interior west(neg).
            side = ("pos" if forward else "neg") if horiz else ("neg" if forward else "pos")
            for u, w in zip(cuts, cuts[1:]):
                key = (o, g.r(c), g.r(u), g.r(w))
                row = segs.setdefault(key, {"pos": None, "neg": None})
                if row[side] is not None:
                    conflicts.append(_err("SPACE_OVERLAP", "Two spaces claim the same wall side",
                                          sorted([row[side], sid])))
                row[side] = sid
    return segs, conflicts


def _merge_walls(segs: dict) -> list[dict]:
    runs = []
    for key in sorted(segs):
        o, c, lo, hi = key
        pair = (segs[key]["pos"], segs[key]["neg"])
        if runs and runs[-1]["o"] == o and runs[-1]["c"] == c and runs[-1]["pair"] == pair \
                and abs(runs[-1]["hi"] - lo) < g.EPS:
            runs[-1]["hi"] = hi
            runs[-1]["parts"] += 1
        else:
            runs.append({"o": o, "c": c, "lo": lo, "hi": hi, "pair": pair, "parts": 1})
    return runs


def build(plan: dict) -> dict:
    """Return the WallGraph or raise PlanError(status, errors)."""
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise PlanError("invalid", [_err("INVALID_SCHEMA", f"schema must be {SCHEMA}")])
    th = plan.get("wall_thickness_cm") or {}
    t_ext, t_int = th.get("exterior"), th.get("interior")
    if not all(type(t) in (int, float) and 5 <= t <= 60 for t in (t_ext, t_int)):
        raise PlanError("invalid", [_err("INVALID_THICKNESS", "wall_thickness_cm.exterior/interior must be 5..60")])
    alignment = plan.get("wall_alignment", "centered")
    if alignment not in WALL_ALIGNMENTS:
        raise PlanError("invalid", [_err("INVALID_WALL_ALIGNMENT",
                                         "wall_alignment must be one of " + ",".join(WALL_ALIGNMENTS),
                                         None, "Omit it for centred walls or use flush_room_faces")])
    flush = alignment == "flush_room_faces"
    spaces = _parse_spaces(plan)
    tiling = _tiling_checks(spaces)
    segs, conflicts = _elementary_segments(spaces)
    if tiling or conflicts:
        raise PlanError("invalid", tiling + conflicts)
    # Every space must share at least one wall run with the rest of the floor.
    adj = {sid: set() for sid in spaces}
    for row in segs.values():
        if row["pos"] and row["neg"]:
            adj[row["pos"]].add(row["neg"])
            adj[row["neg"]].add(row["pos"])
    first = sorted(spaces)[0]
    seen, stack = set(), [first]
    while stack:
        cur = stack.pop()
        if cur not in seen:
            seen.add(cur)
            stack.extend(sorted(adj[cur] - seen))
    if len(spaces) > 1 and seen != set(spaces):
        raise PlanError("invalid", [_err("DETACHED_SPACE", f"{sid} shares no wall with the rest of the floor", sid,
                                         "Place it against another space or add the connecting space")
                                    for sid in sorted(set(spaces) - seen)])

    runs = _merge_walls(segs)
    node_pts = sorted({(r_["lo"], r_["c"]) if r_["o"] == "h" else (r_["c"], r_["lo"]) for r_ in runs} |
                      {(r_["hi"], r_["c"]) if r_["o"] == "h" else (r_["c"], r_["hi"]) for r_ in runs},
                      key=lambda p: (p[1], p[0]))
    node_id = {p: f"N{i + 1:02d}" for i, p in enumerate(node_pts)}
    walls = []
    for i, run in enumerate(sorted(runs, key=lambda w: (w["o"], w["c"], w["lo"]))):
        pos, neg = run["pair"]
        if run["o"] == "h":
            start, end = (run["lo"], run["c"]), (run["hi"], run["c"])
            left, right = pos, neg          # heading +x: north is left
        else:
            start, end = (run["c"], run["lo"]), (run["c"], run["hi"])
            left, right = neg, pos          # heading +y: west is left
        kind = "interior" if pos and neg else "exterior"
        walls.append({
            "id": f"W{i + 1:02d}", "kind": kind,
            "thickness_cm": float(t_int if kind == "interior" else t_ext),
            "start_node": node_id[start], "end_node": node_id[end],
            "start_cm": list(start), "end_cm": list(end),
            "length_cm": g.r(run["hi"] - run["lo"]),
            "left": left or EXTERIOR, "right": right or EXTERIOR,
            "spaces": sorted(x for x in (pos, neg) if x),
            "elementary_segments": run["parts"],
            "openings": [],
        })
    if flush:
        _assign_flush_faces(spaces, walls)
        _flush_solids(walls)
    else:
        # Solid rectangle per wall; ends extended to the thickest incident wall face.
        half_at = {}
        for w in walls:
            for n in (w["start_node"], w["end_node"]):
                half_at[n] = max(half_at.get(n, 0.0), w["thickness_cm"] / 2)
        for w in walls:
            h = w["thickness_cm"] / 2
            es, ee = half_at[w["start_node"]], half_at[w["end_node"]]
            (x0, y0), (x1, y1) = w["start_cm"], w["end_cm"]
            if y0 == y1:
                w["solid_rect_cm"] = [g.r(x0 - es), g.r(y0 - h), g.r(x1 + ee), g.r(y0 + h)]
            else:
                w["solid_rect_cm"] = [g.r(x0 - h), g.r(y0 - es), g.r(x0 + h), g.r(y1 + ee)]

    rooms, side_errors = _net_rooms(spaces, walls, flush)
    if side_errors:
        raise PlanError("invalid", side_errors)
    if flush:
        junction_errors = _flush_consistency(rooms, walls)
        if junction_errors:
            raise PlanError("invalid", junction_errors)
    graph = {
        "schema": "interior.wholehome.wallgraph.v0",
        "plan_id": plan.get("id"),
        "wall_thickness_cm": {"exterior": float(t_ext), "interior": float(t_int)},
        "ceiling_height_cm": float(plan.get("ceiling_height_cm", 270)),
        "nodes": [{"id": node_id[p], "at_cm": list(p)} for p in node_pts],
        "walls": walls,
        "rooms": rooms,
        "openings": [],
    }
    if flush:
        graph["wall_alignment"] = alignment
    _attach_openings(plan, graph)
    graph["entrance_opening"] = plan.get("entrance_opening")
    return graph


def _walls_on_edge(walls, a, b):
    horiz = abs(a[1] - b[1]) < g.EPS
    k = 0 if horiz else 1
    lo, hi = sorted((a[k], b[k]))
    c = a[1] if horiz else a[0]
    out = []
    for w in walls:
        ws, we = w["start_cm"], w["end_cm"]
        if horiz != (ws[1] == we[1]):
            continue
        wc = ws[1] if horiz else ws[0]
        if abs(wc - c) > g.EPS:
            continue
        if ws[k] >= lo - g.EPS and we[k] <= hi + g.EPS:
            out.append(w)
    return out


# --------------------------------------------------------------------------- wall faces
def wall_face_offsets(wall) -> tuple[float, float]:
    """(left, right) distance from the centreline to each wall face.

    Centred walls (M0.5 default) have no ``face_offsets_cm`` and return
    thickness/2 on both sides, computed exactly as M0.5 did.
    """
    f = wall.get("face_offsets_cm")
    if f:
        return f["left"], f["right"]
    h = wall["thickness_cm"] / 2
    return h, h


def face_offset(wall, side_id: str) -> float:
    """Distance from the centreline to the face looking into ``side_id``."""
    left, right = wall_face_offsets(wall)
    return left if wall["left"] == side_id else right


def wall_face_span(wall) -> tuple[float, float]:
    """(low, high) floor coordinate of the two faces across the wall axis."""
    left, right = wall_face_offsets(wall)
    if wall["start_cm"][1] == wall["end_cm"][1]:      # heading +x: left = north
        c = wall["start_cm"][1]
        return c - right, c + left
    c = wall["start_cm"][0]                             # heading +y: left = west
    return c - left, c + right


def _assign_flush_faces(spaces, walls):
    """flush_room_faces: each room side's faces sit at its largest half-thickness."""
    for w in walls:
        h = w["thickness_cm"] / 2
        w["face_offsets_cm"] = {"left": h, "right": h}
    for sid, s in sorted(spaces.items()):
        for a, b in g.edges(s["boundary_cm"]):
            on = _walls_on_edge(walls, a, b)
            if not on:
                continue
            half = max(w["thickness_cm"] for w in on) / 2
            for w in on:
                side = "left" if w["left"] == sid else "right"
                w["face_offsets_cm"][side] = half


def _flush_solids(walls):
    """Solid rect spans both faces; each end reaches the far face of the
    perpendicular walls meeting at that node (no reach into a room beyond)."""
    at = {}
    for w in walls:
        for n in (w["start_node"], w["end_node"]):
            at.setdefault(n, []).append(w)
    for w in walls:
        horiz = w["start_cm"][1] == w["end_cm"][1]
        lo, hi = wall_face_span(w)
        reach = []
        for node, toward_low in ((w["start_node"], True), (w["end_node"], False)):
            perp = [p for p in at[node] if (p["start_cm"][1] == p["end_cm"][1]) != horiz]
            # far face of a perpendicular wall along w's axis: its low face when
            # extending toward lower coordinates, its high face otherwise.
            ext = 0.0
            for p in perp:
                plo, phi = wall_face_span(p)
                c = p["start_cm"][0] if horiz else p["start_cm"][1]
                ext = max(ext, c - plo if toward_low else phi - c)
            reach.append(ext)
        (x0, y0), (x1, y1) = w["start_cm"], w["end_cm"]
        if horiz:
            w["solid_rect_cm"] = [g.r(x0 - reach[0]), g.r(lo), g.r(x1 + reach[1]), g.r(hi)]
        else:
            w["solid_rect_cm"] = [g.r(lo), g.r(y0 - reach[0]), g.r(hi), g.r(y1 + reach[1])]


def _flush_consistency(rooms, walls):
    """Exact grid proof that flush walls neither enter a room nor leave a hole."""
    nets = {r_["id"]: [tuple(p) for p in r_["net_polygon_cm"]] for r_ in rooms}
    bounds = [[tuple(p) for p in r_["boundary_cm"]] for r_ in rooms]
    solids = [(w["id"], tuple(w["solid_rect_cm"])) for w in walls]
    grid = g.Grid(list(nets.values()) + bounds, [rc for _, rc in solids])
    errors, seen = [], set()
    for _, _, cx, cy, _a in grid.cells():
        in_net = [rid for rid, poly in nets.items() if g.contains(poly, cx, cy)]
        hit = [wid for wid, rc in solids if rc[0] < cx < rc[2] and rc[1] < cy < rc[3]]
        if in_net and hit:
            key = ("in", in_net[0], hit[0])
            if key not in seen:
                seen.add(key)
                errors.append(_err("FLUSH_JUNCTION_UNRESOLVED",
                                   f"Flush wall {hit[0]} would enter room {in_net[0]} near "
                                   f"({g.r(cx)}, {g.r(cy)})", [in_net[0], hit[0]],
                                   "Use the same wall thickness on this junction or wall_alignment centered"))
        elif not in_net and not hit and any(g.contains(b, cx, cy) for b in bounds):
            key = ("gap", g.r(cx), g.r(cy))
            if key not in seen:
                seen.add(key)
                errors.append(_err("FLUSH_JUNCTION_UNRESOLVED",
                                   f"Flush walls leave an uncovered gap near ({g.r(cx)}, {g.r(cy)})", None,
                                   "Use the same wall thickness on this junction or wall_alignment centered"))
    return errors


def _net_rooms(spaces, walls, flush=False):
    rooms, errors = [], []
    for sid, s in sorted(spaces.items()):
        poly = s["boundary_cm"]
        dists, sides = [], []
        for idx, (a, b) in enumerate(g.edges(poly)):
            on = sorted(_walls_on_edge(walls, a, b), key=lambda w: w["id"])
            thick = sorted({w["thickness_cm"] for w in on})
            covered = sum(w["length_cm"] for w in on)
            if abs(covered - math.dist(a, b)) > 1e-3:
                errors.append(_err("WALL_COVERAGE_MISMATCH", "Room side not fully covered by graph walls",
                                   [sid, idx]))
                continue
            if len(thick) != 1 and not flush:
                errors.append(_err("MIXED_THICKNESS_ON_ROOM_SIDE",
                                   "P0 requires one wall thickness along a straight room side", [sid, idx],
                                   "Use one thickness for that side, or split the side with a corner"))
                continue
            dists.append(thick[-1] / 2)
            sides.append([w["id"] for w in on])
        if len(dists) != len(poly):
            continue
        net = g.offset_inward(poly, dists)
        ok = (g.signed_area(net) > g.EPS and g.is_simple(net) and
              all(math.dist(a, b) > g.EPS for a, b in g.edges(net)) and
              all((b[0] - a[0]) * (pb[0] - pa[0]) + (b[1] - a[1]) * (pb[1] - pa[1]) > 0
                  for (a, b), (pa, pb) in zip(g.edges(net), g.edges(poly))))
        if not ok:
            errors.append(_err("NET_GEOMETRY_INVALID", "Room collapses after wall thickness is applied", sid))
            continue
        rooms.append({
            "id": sid, "name": s["name"], "function": s["function"],
            "boundary_cm": [list(p) for p in poly],
            "net_polygon_cm": [list(p) for p in net],
            "net_area_m2": g.r(g.area(net) / 1e4),
            "side_walls": sides,           # side i (net edge i == V1 wall i) -> graph wall ids
            "min_net_area_m2": s["min_net_area_m2"],
            "max_net_area_m2": s["max_net_area_m2"],
            "furnish": s["furnish"],
        })
    return rooms, errors


# --------------------------------------------------------------------------- openings
def _attach_openings(plan, graph):
    errors = []
    walls = {w["id"]: w for w in graph["walls"]}
    rooms = {r_["id"]: r_ for r_ in graph["rooms"]}
    seen = set()
    for idx, o in enumerate(plan.get("openings") or []):
        oid = o.get("id") if isinstance(o, dict) else None
        if not isinstance(oid, str) or not _ID.match(oid) or oid in seen:
            errors.append(_err("INVALID_OPENING_ID", "Opening id must be unique and match ^[a-z][a-z0-9_]*$", idx))
            continue
        seen.add(oid)
        typ = o.get("type")
        if typ not in OPENING_TYPES:
            errors.append(_err("INVALID_OPENING_TYPE", "type must be one of " + ",".join(OPENING_TYPES), oid))
            continue
        has_fc = "from_corner" in o
        if has_fc and "offset_cm" in o:
            errors.append(_err("AMBIGUOUS_OPENING_POSITION", "Give either offset_cm or from_corner, not both", oid,
                               "from_corner is converted into offset_cm; keep only one of them"))
            continue
        nums = {k: o.get(k, 0 if k == "sill_cm" or (has_fc and k == "offset_cm") else None)
                for k in ("offset_cm", "width_cm", "height_cm", "sill_cm")}
        if not all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in nums.values()):
            errors.append(_err("INVALID_OPENING_DIMENSIONS", "offset/width/height/sill must be finite >= 0", oid))
            continue
        wall = None
        if "wall" in o:
            wall = walls.get(o["wall"])
            if wall is None:
                errors.append(_err("UNKNOWN_WALL", "Opening references a wall that does not exist", oid))
                continue
        else:
            pair = o.get("between")
            if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) for x in pair)):
                errors.append(_err("INVALID_OPENING_LOCATION", "Provide wall or between:[space, space|exterior]", oid))
                continue
            for x in pair:
                if x != EXTERIOR and x not in rooms:
                    errors.append(_err("UNKNOWN_SPACE", f"Opening refers to unknown space {x}", oid))
            if any(x != EXTERIOR and x not in rooms for x in pair):
                continue
            want = sorted(pair)
            cands = [w for w in graph["walls"] if sorted([w["left"], w["right"]]) == want]
            side = o.get("side")
            if side is not None:
                if side not in _SIDE_RULE:
                    errors.append(_err("INVALID_SIDE", "side must be north/south/east/west", oid))
                    continue
                ref_room = next(x for x in pair if x != EXTERIOR)
                horiz, key = _SIDE_RULE[side]
                cands = [w for w in cands if (w["start_cm"][1] == w["end_cm"][1]) == horiz and w[key] == ref_room]
            if not cands:
                errors.append(_err("NO_SHARED_WALL", f"{pair[0]} and {pair[1]} do not share a wall", oid,
                                   "Spaces must be adjacent; a door cannot connect non-touching rooms"))
                continue
            if len(cands) > 1:
                errors.append(_err("AMBIGUOUS_WALL", "Several walls separate these spaces; give side or wall id", oid,
                                   "Use one of " + ",".join(w["id"] for w in cands)))
                continue
            wall = cands[0]
        off, wid = float(nums["offset_cm"]), float(nums["width_cm"])
        corner_row = None
        if has_fc:
            off, corner_row, bad = _offset_from_corner(o["from_corner"], wall, rooms, wid, oid)
            if bad:
                errors.append(bad)
                continue
        if wid <= 0 or off < -g.EPS or off + wid > wall["length_cm"] + g.EPS:
            errors.append(_err("OPENING_OUTSIDE_WALL", f"Opening does not fit {wall['id']} "
                               f"(length {wall['length_cm']:g} cm)", oid))
            continue
        if typ in PASSABLE_TYPES and wid < MIN_DOOR_WIDTH_CM:
            errors.append(_err("DOOR_TOO_NARROW" if typ == "door" else "PASSAGE_TOO_NARROW",
                               f"{typ} clear width {wid:g} cm < {MIN_DOOR_WIDTH_CM:g} cm", oid,
                               f"Use at least {MIN_DOOR_WIDTH_CM:g} cm"))
            continue
        if typ in PASSABLE_TYPES and float(nums["sill_cm"]) != 0:
            errors.append(_err("DOOR_SILL" if typ == "door" else "PASSAGE_SILL",
                               f"{typ} must have sill_cm 0 to be walkable", oid))
            continue
        if typ in ("window", "french_window") and wall["kind"] != "exterior":
            errors.append(_err("WINDOW_ON_INTERIOR_WALL", "Windows belong on exterior walls", oid))
            continue
        if float(nums["sill_cm"]) + float(nums["height_cm"]) > graph["ceiling_height_cm"] + g.EPS:
            errors.append(_err("OPENING_TOO_TALL", "Opening exceeds ceiling height", oid))
            continue
        (x0, y0), (x1, y1) = wall["start_cm"], wall["end_cm"]
        ux, uy = (x1 - x0) / wall["length_cm"], (y1 - y0) / wall["length_cm"]
        p0 = [g.r(x0 + ux * off), g.r(y0 + uy * off)]
        p1 = [g.r(x0 + ux * (off + wid)), g.r(y0 + uy * (off + wid))]
        row = {"id": oid, "type": typ, "wall": wall["id"], "offset_cm": g.r(off), "width_cm": g.r(wid),
               "height_cm": g.r(nums["height_cm"]), "sill_cm": g.r(nums["sill_cm"]),
               "centerline_cm": [p0, p1], "spaces": list(wall["spaces"]), "local": {}}
        if corner_row is not None:
            row["from_corner"] = corner_row
        for other in wall["openings"]:
            prev = next(x for x in graph["openings"] if x["id"] == other)
            if off < prev["offset_cm"] + prev["width_cm"] - g.EPS and prev["offset_cm"] < off + wid - g.EPS:
                errors.append(_err("OPENINGS_OVERLAP", f"Overlaps {other} on {wall['id']}", oid))
                break
        else:
            bad = _project_opening(row, wall, rooms)
            if not bad and "face_offsets_cm" in wall:
                bad = _clear_of_crossing_walls(row, wall, graph["walls"])
            if bad:
                errors.append(bad)
                continue
            wall["openings"].append(oid)
            graph["openings"].append(row)
    if errors:
        raise PlanError("invalid", errors)


def _offset_from_corner(fc, wall, rooms, width, oid):
    """Convert ``from_corner`` into the exact centreline offset.

    Returns (offset_cm, echo_row, error). The corner is the end of the
    reference room's NET side (inner wall-face corner) that carries ``wall``.
    """
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    allowed = CORNERS[horiz]
    if not isinstance(fc, dict) or set(fc) - {"space", "corner", "clear_cm"}:
        return 0.0, None, _err("INVALID_FROM_CORNER", "from_corner must be {space, corner, clear_cm}", oid)
    clear = fc.get("clear_cm")
    if type(clear) not in (int, float) or not math.isfinite(clear) or clear < 0:
        return 0.0, None, _err("INVALID_FROM_CORNER", "from_corner.clear_cm must be a finite number >= 0", oid)
    corner = fc.get("corner")
    if corner not in allowed:
        return 0.0, None, _err("INVALID_CORNER",
                               f"{wall['id']} runs {'west-east' if horiz else 'south-north'}; "
                               f"corner must be {' or '.join(allowed)}", oid,
                               "Name the end of the wall the clear distance is measured from")
    sid = fc.get("space")
    if sid is None:
        if len(wall["spaces"]) != 1:
            return 0.0, None, _err("AMBIGUOUS_CORNER_SPACE",
                                   f"{wall['id']} faces {' and '.join(wall['spaces'])}; from_corner.space is required",
                                   oid, "Wall faces differ per room, so name the room you measured in")
        sid = wall["spaces"][0]
    elif sid not in wall["spaces"]:
        return 0.0, None, _err("CORNER_SPACE_NOT_ON_WALL",
                               f"from_corner.space {sid!r} is not beside {wall['id']}", oid,
                               "Use one of " + ",".join(wall["spaces"]))
    room = rooms[sid]
    idx = next(i for i, ids in enumerate(room["side_walls"]) if wall["id"] in ids)
    net = room["net_polygon_cm"]
    s, e = net[idx], net[(idx + 1) % len(net)]
    k = 0 if horiz else 1
    lo_pt, hi_pt = sorted((s, e), key=lambda p: p[k])
    if corner == allowed[0]:
        ref, start = lo_pt, lo_pt[k] + clear
    else:
        ref, start = hi_pt, hi_pt[k] - clear - width
    off = g.r(start - wall["start_cm"][k])
    echo = {"space": sid, "corner": corner, "clear_cm": g.r(clear), "inner_corner_cm": list(ref)}
    return off, echo, None


def _clear_of_crossing_walls(row, wall, walls):
    """Flush mode: an opening may not cut a perpendicular wall solid that meets
    this wall at an intermediate node on a side that no room net edge guards."""
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    k = 0 if horiz else 1
    lo, hi = sorted(p[k] for p in row["centerline_cm"])
    for p in walls:
        if p is wall or (p["start_cm"][1] == p["end_cm"][1]) == horiz:
            continue
        if p["start_node"] not in (wall["start_node"], wall["end_node"]) and \
                p["end_node"] not in (wall["start_node"], wall["end_node"]):
            continue
        plo, phi = wall_face_span(p)
        if lo < phi - g.EPS and plo < hi - g.EPS:
            return _err("OPENING_INTO_WALL_JUNCTION",
                        f"Opening cuts crossing wall {p['id']} at the end of {wall['id']}", row["id"],
                        "Move the opening away from the corner")
    return None


def _project_opening(row, wall, rooms):
    """Map one graph opening onto every adjacent room's local V1 wall."""
    for sid in wall["spaces"]:
        room = rooms[sid]
        idx = next((i for i, ids in enumerate(room["side_walls"]) if wall["id"] in ids), None)
        if idx is None:
            return _err("PROJECTION_FAILED", f"{wall['id']} not found on {sid}", row["id"])
        net = room["net_polygon_cm"]
        s, e = net[idx], net[(idx + 1) % len(net)]
        length = math.dist(s, e)
        u = ((e[0] - s[0]) / length, (e[1] - s[1]) / length)
        t = sorted(((p[0] - s[0]) * u[0] + (p[1] - s[1]) * u[1]) for p in row["centerline_cm"])
        if t[0] < -g.EPS or t[1] > length + g.EPS:
            return _err("OPENING_INTO_WALL_JUNCTION",
                        f"Opening runs into a crossing wall inside {sid} (clear side length {length:g} cm)",
                        row["id"], "Move the opening away from the corner")
        row["local"][sid] = {"wall": _local_wall_id(idx), "offset_cm": g.r(t[0]), "width_cm": g.r(t[1] - t[0]),
                             "v1_type": v1_opening_type(row["type"])}
    return None


# side of the reference room -> (wall is horizontal, which wall side holds the room)
# horizontal walls head +x (left = north); vertical walls head +y (left = west).
_SIDE_RULE = {"south": (True, "left"), "north": (True, "right"),
              "west": (False, "right"), "east": (False, "left")}


def v1_opening_type(typ: str) -> str:
    """Every walkable opening enters V1 as ``door``.

    V1 scene_checks only keeps the 75 cm approach zone clear for ``door``
    (``french_window`` gets 55 cm, ``arch`` none), so projecting an arch as an
    arch lets the V1 planner furnish its doorway. The WallGraph keeps the real
    type; only the V1 projection is normalised for clearance semantics.
    """
    return "door" if typ in PASSABLE_TYPES else typ


def _local_wall_id(i: int) -> str:
    return "wall_" + chr(65 + i) if i < 26 else "wall_" + str(i + 1)


# --------------------------------------------------------------------------- V1 projection
def to_v1_space(graph: dict, room: dict, surfaces: dict | None = None) -> tuple[dict, list[float]]:
    """Return (space.v1 params, local_origin_cm). floor = local + origin."""
    net = [tuple(p) for p in room["net_polygon_cm"]]
    if g.is_rectangle(net):
        x0, y0, x1, y1 = g.bbox(net)
        origin = [g.r((x0 + x1) / 2), g.r((y0 + y1) / 2)]
        shell = {"type": "rect", "width": g.r(x1 - x0), "depth": g.r(y1 - y0)}
    else:
        origin = list(net[0])
        verts = []
        for i, (a, b) in enumerate(g.edges(net)):
            c = net[(i + 2) % len(net)]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            verts.append({"edge_length_cm": g.r(math.dist(a, b)), "turn_degrees": 90 if cross > 0 else -90})
        shell = {"type": "polygon", "width": g.r(g.bbox(net)[2] - g.bbox(net)[0]),
                 "depth": g.r(g.bbox(net)[3] - g.bbox(net)[1]), "vertices": verts}
    openings = []
    for o in sorted(graph["openings"], key=lambda x: x["id"]):
        loc = o["local"].get(room["id"])
        if loc:
            openings.append({"type": loc["v1_type"], "wall": loc["wall"], "offset_cm": loc["offset_cm"],
                             "width_cm": loc["width_cm"], "height_cm": o["height_cm"], "sill_cm": o["sill_cm"]})
    fn = room["function"] if room["function"] in V1_ROOM_FUNCTIONS else "multi_use"
    space = {
        "id": room["id"], "shell": shell,
        "ceiling": {"type": "flat", "height_cm": graph["ceiling_height_cm"]},
        "openings": openings, "features": [],
        "surfaces": copy.deepcopy(surfaces or DEFAULT_SURFACES),
        "context": {"orientation": "north", "time": "day"},
        "room_function": fn,
    }
    return space, origin
