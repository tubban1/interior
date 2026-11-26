"""M2 phase 2: G8 cross-room circulation on the furnished floor.

G6 proves that rooms are connected *through doors* and that each door's 75 cm
clear zone is free. It does not prove that a person can actually walk from the
entrance to those zones once the furniture is in: a sofa or a kitchen run can
cut a room in two without touching any door zone. G8 checks exactly that.

Method (deterministic, no I/O):

* Raster the floor at ``CELL_CM`` (5 cm). A cell is walkable when its centre is
  inside a room's net polygon, inside a passable opening's passage through the
  wall, or inside the entrance landing (75 cm outside the entrance door).
  Furniture whose body is within the walking height (G6's ``_occupies_passage``,
  2 m) blocks the cells its floor footprint covers.
* A person needs a square of ``CLEAR_WIDTH_CM`` (70 cm). A cell is *clear* when
  no blocked cell centre lies within 7 cells (chessboard distance, exact
  transform). Conservative by construction: a gap of 70 cm or less never
  passes, a gap of 80 cm or more always passes; 70–80 cm depends on grid
  alignment.
* Breadth-first search over clear cells from the entrance landing.
* Targets, each must contain at least one reached clear cell:
  * both sides' clear zone of every passable opening (so every door can be
    walked through with the furniture in place);
  * every fixture use zone reported by the V2 fixture planner (toilet front,
    vanity front, shower entry, kitchen aisle, shoe storage front).

Failures name the room and target. Diagnostics also report the reached share of
each room's free floor (informational, not gated).
"""
from __future__ import annotations

import math
from collections import deque

from . import geometry as g

CELL_CM = 5.0
CLEAR_WIDTH_CM = 70.0
HEAD_CM = 200.0
LANDING_CM = 75.0
# Chessboard radius (in cells) that must be free around a clear cell centre.
# A path then needs 2R+1 = 15 free cell centres across, which a gap between
# footprints contains only if it is wider than 70 cm, and always contains if
# it is 80 cm or wider: the raster never accepts less than CLEAR_WIDTH_CM.
_RADIUS_CELLS = int(math.ceil(CLEAR_WIDTH_CM / 2 / CELL_CM - 1e-9))
_INF = 10 ** 9


def _passage_rect(wall, opening):
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    k = 0 if horiz else 1
    lo, hi = sorted(p[k] for p in opening["centerline_cm"])
    s = wall["solid_rect_cm"]
    return [lo, s[1], hi, s[3]] if horiz else [s[0], lo, s[2], hi]


def _landing_rect(wall, opening, graph):
    """75 cm strip on the exterior side of the entrance opening."""
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    p = _passage_rect(wall, opening)
    room = opening["spaces"][0]
    net = next(r["net_polygon_cm"] for r in graph["rooms"] if r["id"] == room)
    if horiz:
        cy = sum(q[1] for q in net) / len(net)
        return [p[0], p[3], p[2], p[3] + LANDING_CM] if cy < p[1] else [p[0], p[1] - LANDING_CM, p[2], p[1]]
    cx = sum(q[0] for q in net) / len(net)
    return [p[2], p[1], p[2] + LANDING_CM, p[3]] if cx < p[0] else [p[0] - LANDING_CM, p[1], p[0], p[3]]


def _in_rect(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def _cells_in(rect, x0, y0, nx, ny):
    i0 = max(0, int(math.ceil((rect[0] - x0) / CELL_CM - 0.5 - 1e-9)))
    i1 = min(nx - 1, int(math.floor((rect[2] - x0) / CELL_CM - 0.5 + 1e-9)))
    j0 = max(0, int(math.ceil((rect[1] - y0) / CELL_CM - 0.5 - 1e-9)))
    j1 = min(ny - 1, int(math.floor((rect[3] - y0) / CELL_CM - 0.5 + 1e-9)))
    return [(i, j) for j in range(j0, j1 + 1) for i in range(i0, i1 + 1)]


def _chessboard(free, nx, ny):
    """Distance (in cells) to the nearest blocked cell; outside the grid is blocked."""
    d = [[(_INF if free[j][i] else 0) for i in range(nx)] for j in range(ny)]

    def at(j, i):
        return d[j][i] if 0 <= i < nx and 0 <= j < ny else 0
    for j in range(ny):
        row = d[j]
        for i in range(nx):
            if row[i]:
                row[i] = min(row[i], at(j, i - 1) + 1, at(j - 1, i - 1) + 1, at(j - 1, i) + 1, at(j - 1, i + 1) + 1)
    for j in range(ny - 1, -1, -1):
        row = d[j]
        for i in range(nx - 1, -1, -1):
            if row[i]:
                row[i] = min(row[i], at(j, i + 1) + 1, at(j + 1, i + 1) + 1, at(j + 1, i) + 1, at(j + 1, i - 1) + 1)
    return d


def reach_local(bounds, obstacles, seeds, targets):
    """Room-local walkability used by the fixture search (same raster, clear
    width and tolerance as G8). Returns one bool per target rect."""
    x0, y0, x1, y1 = bounds
    nx, ny = int(round((x1 - x0) / CELL_CM)), int(round((y1 - y0) / CELL_CM))
    if nx <= 0 or ny <= 0:
        return [False] * len(targets)
    free = [[True] * nx for _ in range(ny)]
    for r in obstacles:
        for i, j in _cells_in(r, x0, y0, nx, ny):
            free[j][i] = False
    dist = _chessboard(free, nx, ny)
    # The room's door side is open floor beyond the wall in reality; count the
    # grid edge as blocked (conservative) except where a seed zone touches it.
    clear = [[dist[j][i] > _RADIUS_CELLS for i in range(nx)] for j in range(ny)]
    reached = [[False] * nx for _ in range(ny)]
    q = deque()
    for s in seeds:
        for i, j in _cells_in(s, x0, y0, nx, ny):
            if free[j][i] and not reached[j][i] and _seed_ok(dist, i, j):
                reached[j][i] = True
                q.append((i, j))
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < nx and 0 <= b < ny and clear[b][a] and not reached[b][a]:
                reached[b][a] = True
                q.append((a, b))
    return [any(reached[j][i] for i, j in _cells_in(t, x0, y0, nx, ny)) for t in targets]


def _seed_ok(dist, i, j):
    return dist[j][i] > _RADIUS_CELLS


def gate_circulation(graph, furnishing, clearance_rect, occupies):
    walls = {w["id"]: w for w in graph["walls"]}
    rooms = graph["rooms"]
    nets = {r["id"]: [tuple(p) for p in r["net_polygon_cm"]] for r in rooms}
    passable = [o for o in graph["openings"] if o["type"] in ("door", "arch", "french_window")]
    ent = next((o for o in passable if o["id"] == graph.get("entrance_opening")), None)
    problems = []
    if ent is None:
        return {"id": "G8_circulation", "title": "家具布置后从入口可走到每扇门与每个功能区（净宽 70cm）",
                "pass": False, "detail": {"problems": [{"code": "NO_ENTRANCE"}]}}
    landing = _landing_rect(walls[ent["wall"]], ent, graph)
    passages = [(o, _passage_rect(walls[o["wall"]], o)) for o in passable]
    pts = [p for poly in nets.values() for p in poly] + [(landing[0], landing[1]), (landing[2], landing[3])]
    x0 = math.floor(min(p[0] for p in pts) / CELL_CM) * CELL_CM - CELL_CM
    y0 = math.floor(min(p[1] for p in pts) / CELL_CM) * CELL_CM - CELL_CM
    x1 = math.ceil(max(p[0] for p in pts) / CELL_CM) * CELL_CM + CELL_CM
    y1 = math.ceil(max(p[1] for p in pts) / CELL_CM) * CELL_CM + CELL_CM
    nx, ny = int(round((x1 - x0) / CELL_CM)), int(round((y1 - y0) / CELL_CM))
    owner = [[None] * nx for _ in range(ny)]
    room_boxes = {rid: (min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly),
                        max(p[1] for p in poly)) for rid, poly in nets.items()}
    for rid, poly in sorted(nets.items()):
        for i, j in _cells_in(room_boxes[rid], x0, y0, nx, ny):
            cx, cy = x0 + (i + 0.5) * CELL_CM, y0 + (j + 0.5) * CELL_CM
            if owner[j][i] is None and g.contains(poly, cx, cy):
                owner[j][i] = rid
    for o, pr in passages:
        for i, j in _cells_in(pr, x0, y0, nx, ny):
            if owner[j][i] is None:
                owner[j][i] = "@" + o["id"]
    for i, j in _cells_in(landing, x0, y0, nx, ny):
        if owner[j][i] is None:
            owner[j][i] = "@landing"
    free = [[owner[j][i] is not None for i in range(nx)] for j in range(ny)]
    blocked_items = 0
    for rid in sorted(furnishing):
        for it in furnishing[rid].get("items", []):
            if not occupies(it, HEAD_CM):
                continue
            blocked_items += 1
            for i, j in _cells_in(it["footprint_floor_cm"], x0, y0, nx, ny):
                free[j][i] = False
    dist = _chessboard(free, nx, ny)
    clear = [[dist[j][i] > _RADIUS_CELLS for i in range(nx)] for j in range(ny)]
    seeds = [(i, j) for (i, j) in _cells_in(landing, x0, y0, nx, ny) if clear[j][i]]
    seeds += [(i, j) for (i, j) in _cells_in(_passage_rect(walls[ent["wall"]], ent), x0, y0, nx, ny)
              if clear[j][i]]
    reached = [[False] * nx for _ in range(ny)]
    q = deque()
    for i, j in sorted(set(seeds)):
        reached[j][i] = True
        q.append((i, j))
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < nx and 0 <= b < ny and clear[b][a] and not reached[b][a]:
                reached[b][a] = True
                q.append((a, b))
    if not seeds:
        problems.append({"code": "ENTRANCE_BLOCKED", "door": ent["id"],
                         "message": "no 70 cm clear square fits at the entrance"})

    def hit(rect):
        return any(reached[j][i] for i, j in _cells_in(rect, x0, y0, nx, ny))

    doors = []
    for o, _ in passages:
        for rid in o["spaces"]:
            rect = clearance_rect(walls[o["wall"]], o, rid)
            ok = hit(rect)
            doors.append({"door": o["id"], "room": rid, "reached": ok})
            if not ok:
                problems.append({"code": "DOOR_UNREACHABLE_FURNISHED", "door": o["id"], "room": rid,
                                 "message": f"with furniture in place, {o['id']} cannot be reached on the "
                                            f"{rid} side with a {int(CLEAR_WIDTH_CM)} cm clear width"})
    zones = []
    for rid in sorted(furnishing):
        for z in furnishing[rid].get("use_zones", []):
            ok = hit(z["floor_cm"])
            zones.append({"room": rid, "zone": z["name"], "reached": ok})
            if not ok:
                problems.append({"code": "USE_ZONE_UNREACHABLE", "room": rid, "zone": z["name"],
                                 "message": f"{rid}: {z['name']} cannot be reached with a "
                                            f"{int(CLEAR_WIDTH_CM)} cm clear width"})
    per_room = {}
    for j in range(ny):
        for i in range(nx):
            rid = owner[j][i]
            if rid is None or rid.startswith("@") or not free[j][i]:
                continue
            row = per_room.setdefault(rid, [0, 0])
            row[0] += 1
            row[1] += reached[j][i]
    coverage = {rid: {"free_floor_m2": g.r(v[0] * CELL_CM * CELL_CM / 1e4),
                      "reached_clear_centres_m2": g.r(v[1] * CELL_CM * CELL_CM / 1e4)}
                for rid, v in sorted(per_room.items())}
    return {"id": "G8_circulation", "title": "家具布置后从入口可走到每扇门与每个功能区（净宽 70cm）",
            "pass": not problems,
            "detail": {"cell_cm": CELL_CM, "clear_width_cm": CLEAR_WIDTH_CM, "head_cm": HEAD_CM,
                       "grid": [nx, ny], "blocking_items": blocked_items, "entrance": ent["id"],
                       "door_sides": doors, "use_zones": zones, "room_coverage": coverage,
                       "problems": problems}}
