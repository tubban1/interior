"""M0.5 acceptance gates for a whole-home floor, computed from real geometry.

Every gate is recomputed independently of the construction code where
possible (e.g. shared lengths from raw boundaries, areas on an exact grid,
opening positions re-derived from V1's own ``derive`` output).
"""
from __future__ import annotations

import hashlib
import json
import math
from collections import deque

from . import furnish as fu
from . import geometry as g
from . import wallgraph as wg

DOOR_CLEAR_DEPTH_CM = 75.0     # same depth as V1 scene_checks door guard
AREA_CLOSURE_LIMIT = 0.005     # 0.5 %
PASSABLE = wg.PASSABLE_TYPES
RESULT_SCHEMA = "interior.wholehome.m05.result.v0"


def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fingerprint(obj) -> str:
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def _gate(gid, title, ok, detail):
    return {"id": gid, "title": title, "pass": bool(ok), "detail": detail}


# --------------------------------------------------------------------------- G1
def gate_shared_walls(graph):
    rooms = {r["id"]: r for r in graph["rooms"]}
    ids = sorted(rooms)
    pairs, mismatches = [], []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            shared = 0.0
            for p, q in g.edges([tuple(x) for x in rooms[a]["boundary_cm"]]):
                for s, t in g.edges([tuple(x) for x in rooms[b]["boundary_cm"]]):
                    for axis in (0, 1):
                        if abs(p[axis] - q[axis]) < g.EPS and abs(s[axis] - t[axis]) < g.EPS \
                                and abs(p[axis] - s[axis]) < g.EPS:
                            o = 1 - axis
                            shared += max(0.0, min(max(p[o], q[o]), max(s[o], t[o])) -
                                          max(min(p[o], q[o]), min(s[o], t[o])))
            if shared <= g.EPS:
                continue
            walls = [w for w in graph["walls"] if w["spaces"] == [a, b]]
            wall_len = sum(w["length_cm"] for w in walls)
            row = {"spaces": [a, b], "shared_length_cm": g.r(shared),
                   "wall_ids": [w["id"] for w in walls], "wall_length_cm": g.r(wall_len)}
            pairs.append(row)
            if abs(wall_len - shared) > 1e-3 or not walls or any(w["kind"] != "interior" for w in walls):
                mismatches.append(row)
    # No two wall entities may overlap along the same line (that is a duplicate wall).
    dup = []
    ws = graph["walls"]
    for i, a in enumerate(ws):
        for b in ws[i + 1:]:
            ha, hb = a["start_cm"][1] == a["end_cm"][1], b["start_cm"][1] == b["end_cm"][1]
            if ha != hb:
                continue
            k, c = (0, 1) if ha else (1, 0)
            if abs(a["start_cm"][c] - b["start_cm"][c]) > g.EPS:
                continue
            if min(a["end_cm"][k], b["end_cm"][k]) - max(a["start_cm"][k], b["start_cm"][k]) > g.EPS:
                dup.append([a["id"], b["id"]])
    detail = {"adjacent_pairs": pairs, "length_mismatches": mismatches, "duplicate_wall_pairs": dup,
              "interior_walls": sum(1 for w in ws if w["kind"] == "interior"),
              "exterior_walls": sum(1 for w in ws if w["kind"] == "exterior"),
              "naive_per_room_wall_count": sum(len(r["boundary_cm"]) for r in graph["rooms"]),
              "graph_wall_count": len(ws)}
    return _gate("G1_shared_wall", "同一物理墙只有一个 WallGraph 实体",
                 bool(pairs) and not mismatches and not dup, detail)


# --------------------------------------------------------------------------- G2
def _local_to_floor_interval(layout, origin, local):
    wall = next(w for w in layout["walls"] if w["id"] == local["wall"])
    (sx, sy), (ex, ey) = wall["start_cm"], wall["end_cm"]
    length = wall["length_cm"]
    ux, uy = (ex - sx) / length, (ey - sy) / length
    att = [o for o in wall["openings"]
           if abs(float(o["offset_cm"]) - local["offset_cm"]) < 1e-6 and abs(float(o["width_cm"]) - local["width_cm"]) < 1e-6]
    a = (sx + ux * local["offset_cm"] + origin[0], sy + uy * local["offset_cm"] + origin[1])
    b = (sx + ux * (local["offset_cm"] + local["width_cm"]) + origin[0],
         sy + uy * (local["offset_cm"] + local["width_cm"]) + origin[1])
    return a, b, bool(att)


def gate_walls_and_openings(graph, projections, grid_stats):
    rooms = {r["id"]: r for r in graph["rooms"]}
    walls = {w["id"]: w for w in graph["walls"]}
    problems, checked, corner_checked = [], [], []
    # V1 derive() walls of each room must equal the net polygon edges in floor frame.
    for rid, pr in sorted(projections.items()):
        net = rooms[rid]["net_polygon_cm"]
        for i, w in enumerate(pr["layout"]["walls"]):
            s = [g.r(w["start_cm"][0] + pr["origin"][0]), g.r(w["start_cm"][1] + pr["origin"][1])]
            if math.dist(s, net[i]) > 1e-3:
                problems.append({"code": "PROJECTION_DRIFT", "room": rid, "wall": w["id"], "v1_start": s,
                                 "net_start": net[i]})
    # Each opening: V1-derived position on every side must lie on that side's wall face,
    # with the same along-wall interval as the graph centreline (no misaligned door).
    for o in graph["openings"]:
        wall = walls[o["wall"]]
        horiz = wall["start_cm"][1] == wall["end_cm"][1]
        k, c = (0, 1) if horiz else (1, 0)
        cl = sorted(p[k] for p in o["centerline_cm"])
        line = wall["start_cm"][c]
        faces = []
        for rid in o["spaces"]:
            a, b, attached = _local_to_floor_interval(projections[rid]["layout"], projections[rid]["origin"],
                                                      o["local"][rid])
            iv = sorted((a[k], b[k]))
            off = abs(a[c] - line)
            faces.append(a[c])
            row = {"opening": o["id"], "room": rid, "floor_interval": [g.r(iv[0]), g.r(iv[1])],
                   "face_offset_cm": g.r(off), "v1_attached": attached}
            checked.append(row)
            if not attached or abs(iv[0] - cl[0]) > 1e-3 or abs(iv[1] - cl[1]) > 1e-3 \
                    or abs(off - wg.face_offset(wall, rid)) > 1e-3:
                problems.append({"code": "OPENING_MISALIGNED", **row})
            fc = o.get("from_corner")
            if fc and fc["space"] == rid:
                # Independent of the graph: inner corner from V1 derive() of that room.
                lw = next(w for w in projections[rid]["layout"]["walls"] if w["id"] == o["local"][rid]["wall"])
                ends = sorted(pt[k] + projections[rid]["origin"][k] for pt in (lw["start_cm"], lw["end_cm"]))
                low_corner = fc["corner"] in ("west", "south")
                clear = iv[0] - ends[0] if low_corner else ends[1] - iv[1]
                crow = {"opening": o["id"], "room": rid, "corner": fc["corner"],
                        "requested_clear_cm": fc["clear_cm"], "v1_clear_cm": g.r(clear)}
                corner_checked.append(crow)
                if abs(clear - fc["clear_cm"]) > 1e-3:
                    problems.append({"code": "FROM_CORNER_MISMATCH", **crow})
        if len(faces) == 2 and abs(abs(faces[0] - faces[1]) - sum(wg.wall_face_offsets(wall))) > 1e-3:
            problems.append({"code": "OPENING_FACES_NOT_ONE_WALL", "opening": o["id"]})
    ok = not problems and grid_stats["net_wall_overlap_cm2"] <= 1e-6 and grid_stats["net_net_overlap_cm2"] <= 1e-6
    detail = {"problems": problems, "openings_checked": checked,
              "net_wall_overlap_cm2": grid_stats["net_wall_overlap_cm2"]}
    if corner_checked:
        detail["from_corner_checked"] = corner_checked
    return _gate("G2_wall_thickness", "无重复墙体、重叠实体和门洞错位", ok, detail)


# --------------------------------------------------------------------------- grid areas
def grid_areas(graph):
    nets = {r["id"]: [tuple(p) for p in r["net_polygon_cm"]] for r in graph["rooms"]}
    bounds = [[tuple(p) for p in r["boundary_cm"]] for r in graph["rooms"]]
    solids = [tuple(w["solid_rect_cm"]) for w in graph["walls"]]
    grid = g.Grid(list(nets.values()) + bounds, solids)
    gross = net_cells = wall_cells = net_wall = net_net = uncovered = 0.0
    for _, _, cx, cy, a in grid.cells():
        in_net = [rid for rid, poly in nets.items() if g.contains(poly, cx, cy)]
        in_wall = any(rc[0] < cx < rc[2] and rc[1] < cy < rc[3] for rc in solids)
        in_bound = any(g.contains(poly, cx, cy) for poly in bounds)
        if in_bound or in_wall:
            gross += a
            if not in_net and not in_wall:
                uncovered += a
        if in_net:
            net_cells += a
        if in_wall:
            wall_cells += a
        if in_net and in_wall:
            net_wall += a
        if len(in_net) > 1:
            net_net += a * (len(in_net) - 1)
    return {"gross_cm2": gross, "net_grid_cm2": net_cells, "wall_grid_cm2": wall_cells,
            "net_wall_overlap_cm2": net_wall, "net_net_overlap_cm2": net_net, "uncovered_cm2": uncovered}


def gate_room_geometry(graph, grid_stats):
    ok = grid_stats["net_net_overlap_cm2"] <= 1e-6 and grid_stats["uncovered_cm2"] <= 1e-6
    return _gate("G3_room_geometry", "空间无重叠、无异常缝隙", ok, {
        "spaces": len(graph["rooms"]),
        "net_net_overlap_cm2": g.r(grid_stats["net_net_overlap_cm2"]),
        "uncovered_gap_cm2": g.r(grid_stats["uncovered_cm2"]),
        "note": "Centre-line overlaps, enclosed gaps and near-miss gaps (<60 cm) are rejected while building."})


def gate_area(graph, grid_stats):
    gross = grid_stats["gross_cm2"]
    net_sum = sum(g.area([tuple(p) for p in r["net_polygon_cm"]]) for r in graph["rooms"])
    wall = g.rects_union_area([tuple(w["solid_rect_cm"]) for w in graph["walls"]])
    closure = abs(gross - net_sum - wall) / gross if gross else 1.0
    constraint_errors = []
    for r in graph["rooms"]:
        lo, hi = r.get("min_net_area_m2"), r.get("max_net_area_m2")
        if lo is not None and hi is not None and lo > hi:
            constraint_errors.append({"code": "AREA_CONSTRAINT_CONFLICT", "room": r["id"],
                                      "message": f"min {lo} m2 > max {hi} m2"})
        elif lo is not None and r["net_area_m2"] + 1e-9 < lo:
            constraint_errors.append({"code": "AREA_CONSTRAINT_UNMET", "room": r["id"],
                                      "message": f"net {r['net_area_m2']} m2 < required {lo} m2"})
        elif hi is not None and r["net_area_m2"] > hi + 1e-9:
            constraint_errors.append({"code": "AREA_CONSTRAINT_UNMET", "room": r["id"],
                                      "message": f"net {r['net_area_m2']} m2 > allowed {hi} m2"})
    min_total = sum(r.get("min_net_area_m2") or 0 for r in graph["rooms"])
    if min_total * 1e4 > gross - wall + 1e-6:
        constraint_errors.insert(0, {"code": "AREA_CONSTRAINT_INFEASIBLE",
                                     "message": f"required net {min_total} m2 > available {(gross - wall) / 1e4:.4f} m2"})
    detail = {
        "definitions": {
            "net_area": "each room's polygon inside wall faces (shoelace on net polygon)",
            "wall_area": "exact union of all WallGraph wall solids, counted once",
            "gross_area": "union of centre-line spaces and wall solids = outer wall faces",
        },
        "gross_m2": g.r(gross / 1e4), "net_total_m2": g.r(net_sum / 1e4), "wall_m2": g.r(wall / 1e4),
        "per_room_net_m2": {r["id"]: r["net_area_m2"] for r in graph["rooms"]},
        "closure_error_ratio": g.r(closure * 1e6) / 1e6, "closure_limit_ratio": AREA_CLOSURE_LIMIT,
        "constraint_errors": constraint_errors,
    }
    return _gate("G4_area", "净面积 + 墙体占用 = 建筑总面积，误差 < 0.5%",
                 closure < AREA_CLOSURE_LIMIT and not constraint_errors, detail)


# --------------------------------------------------------------------------- G5/G6
def gate_doors_both_sides(graph, projections):
    rows, bad = [], []
    for o in graph["openings"]:
        if o["type"] not in PASSABLE or len(o["spaces"]) != 2:
            continue
        seen = {}
        for rid in o["spaces"]:
            loc = o["local"][rid]
            w = next(x for x in projections[rid]["layout"]["walls"] if x["id"] == loc["wall"])
            seen[rid] = any(a["type"] == loc["v1_type"] and abs(float(a["offset_cm"]) - loc["offset_cm"]) < 1e-6
                            for a in w["openings"])
        row = {"door": o["id"], "wall": o["wall"], "recognised_by": seen}
        rows.append(row)
        if not all(seen.values()):
            bad.append(row)
    return _gate("G5_door_both_sides", "共享门两侧空间均识别到对应洞口", bool(rows) and not bad,
                 {"interior_doors": rows, "missing": bad})


def _clearance_rect(wall, opening, room_id):
    """Door clear zone on room side: door interval x 75 cm from the wall face."""
    horiz = wall["start_cm"][1] == wall["end_cm"][1]
    k, c = (0, 1) if horiz else (1, 0)
    lo, hi = sorted(p[k] for p in opening["centerline_cm"])
    line = wall["start_cm"][c]
    # which side is the room: left/right relative to +axis heading
    left_is_pos = horiz       # horizontal heading +x: left = +y ; vertical heading +y: left = -x
    room_pos = (wall["left"] == room_id) == left_is_pos
    face = line + wg.face_offset(wall, room_id) * (1 if room_pos else -1)
    far = face + DOOR_CLEAR_DEPTH_CM * (1 if room_pos else -1)
    a, b = sorted((face, far))
    return [lo, a, hi, b] if horiz else [a, lo, b, hi]


def _occupies_passage(item, head_cm):
    """True when the item's body is inside the 0..head_cm walk volume.

    Missing z data is treated as full height (conservative). No exception for
    mount or relation: a floor object labelled ``attach_to`` still blocks.
    """
    z = item.get("z_range_cm")
    if not z:
        return True
    return z[0] < head_cm - 1e-6 and z[1] > 1e-6


def gate_passage(graph, projections, furnishing, *, single_room=False):
    rooms = {r["id"] for r in graph["rooms"]}
    walls = {w["id"]: w for w in graph["walls"]}
    ent = next((o for o in graph["openings"] if o["id"] == graph.get("entrance_opening")), None)
    problems = []
    if ent is None and single_room:
        # Editing an individual room does not prove the door's location.
        # Keep zero real openings; do not invent an exterior entrance.
        start = list(rooms)
    elif ent is None or ent["type"] not in PASSABLE or walls[ent["wall"]]["kind"] != "exterior":
        problems.append({"code": "NO_ENTRANCE", "message": "entrance_opening must be a door on an exterior wall"})
        start = []
    else:
        start = list(ent["spaces"])
    adj = {r: set() for r in rooms}
    for o in graph["openings"]:
        if o["type"] in PASSABLE and len(o["spaces"]) == 2:
            a, b = o["spaces"]
            adj[a].add(b)
            adj[b].add(a)
    reached, q = set(start), deque(start)
    while q:
        cur = q.popleft()
        for n in sorted(adj[cur]):
            if n not in reached:
                reached.add(n)
                q.append(n)
    unreachable = sorted(rooms - reached)
    for rid in unreachable:
        problems.append({"code": "UNREACHABLE_SPACE", "room": rid,
                         "message": f"{rid} cannot be reached from the entrance through doors"})
    clear = []
    for o in graph["openings"]:
        if o["type"] not in PASSABLE:
            continue
        for rid in o["spaces"]:
            rect = _clearance_rect(walls[o["wall"]], o, rid)
            items = furnishing.get(rid, {}).get("items", [])
            hits = []
            for it in items:
                # Physical occupancy only: any object whose footprint enters the
                # clear zone AND whose body is within the walkable height of the
                # opening blocks it, whatever its mount or relation name says.
                if not _occupies_passage(it, o["height_cm"]):
                    continue
                f = it["footprint_floor_cm"]
                ov = max(0, min(f[2], rect[2]) - max(f[0], rect[0])) * max(0, min(f[3], rect[3]) - max(f[1], rect[1]))
                if ov > 1e-6:
                    hits.append({"item": it["id"], "overlap_cm2": g.r(ov)})
            v1_errs = furnishing.get(rid, {}).get("validation", {}).get("errors", [])
            v1_blocked = "DOOR_BLOCKED" in v1_errs or (o["type"] == "french_window" and "WINDOW_BLOCKED" in v1_errs)
            row = {"door": o["id"], "type": o["type"], "room": rid, "clear_zone_floor_cm": [g.r(v) for v in rect],
                   "independent_hits": hits, "v1_door_blocked": v1_blocked}
            clear.append(row)
            if hits or v1_blocked:
                problems.append({"code": "DOOR_CLEARANCE_BLOCKED", **row})
    return _gate("G6_passage", "所有空间可从入口连通，门两侧通行区通过", not problems,
                 {"entrance": graph.get("entrance_opening"), "reached": sorted(reached),
                  "unreachable": unreachable, "door_clear_zones": clear, "problems": problems})


# --------------------------------------------------------------------------- G7
def gate_furniture(graph, furnishing):
    rows, bad = [], []
    nets = {r["id"]: [tuple(p) for p in r["net_polygon_cm"]] for r in graph["rooms"]}
    for r in graph["rooms"]:
        f = furnishing[r["id"]]
        if f["status"] == "not_requested":
            rows.append({"room": r["id"], "status": "not_requested"})
            continue
        outside = []
        for it in f["items"]:
            x0, y0, x1, y1 = it["footprint_floor_cm"]
            # V1 bounds rule (corners inside the room outline), re-checked in floor frame
            if not all(g.contains(nets[r["id"]], min(max(x, x0 + 1e-3), x1 - 1e-3), min(max(y, y0 + 1e-3), y1 - 1e-3))
                       for x in (x0, x1) for y in (y0, y1)):
                outside.append(it["id"])
        unpublished = [it["id"] for it in f["items"] if not (it.get("asset_id") and
                                                            str(it.get("glb_url", "")).startswith("https://"))]
        row = {"room": r["id"], "status": f["status"], "recipe": f.get("recipe"),
               "item_count": len(f["items"]), "v1_validation_ok": f.get("validation", {}).get("ok", False),
               "v1_errors": f.get("validation", {}).get("errors", []),
               "outside_room_floor_frame": outside, "unpublished": unpublished,
               "assets": sorted({it["asset_id"] for it in f["items"]})}
        if "asset_gaps" in f:  # V2 fixture rooms only; V1 rows keep their exact shape
            row["asset_gaps"] = f["asset_gaps"]
        rows.append(row)
        if f["status"] != "ok" or not f["items"] or outside or unpublished or not row["v1_validation_ok"]:
            bad.append(row)
    furnished = [x for x in rows if x["status"] != "not_requested"]
    return _gate("G7_furniture", "每个适用房间使用真实发布资产并通过 compile_scene",
                 bool(furnished) and not bad, {"rooms": rows, "failed": bad,
                                               "total_items": sum(x.get("item_count", 0) for x in rows)})


# --------------------------------------------------------------------------- pipeline
EXTRA_GATES = ("G8_circulation",)


def evaluate(plan: dict, *, furnish: bool = True, circulation: bool | None = None) -> dict:
    """Build, project, compile and gate one floor. Deterministic; no I/O.

    G8 (M2 phase 2: walking from the entrance to every door and fixture use
    zone with the furniture in place) is opt-in. A plan declares it with
    ``"extra_gates": ["G8_circulation"]`` so re-validating a stored plan gives
    the same result; ``circulation`` overrides that. Plans without the key
    (M0.5 / M1b evidence) are evaluated exactly as before."""
    if not isinstance(plan, dict):
        return {"schema": RESULT_SCHEMA, "ok": False, "status": "invalid",
                "errors": [{"code": "INVALID_PLAN", "message": "Plan must be an object"}]}
    scope = plan.get("plan_scope", "dwelling")
    if scope not in ("room", "dwelling", "general"):
        return {"schema": RESULT_SCHEMA, "ok": False, "status": "invalid",
                "errors": [{"code": "INVALID_PLAN_SCOPE", "message": "Expected room, dwelling or general"}]}
    if scope == "room" and (not isinstance(plan.get("spaces"), list) or len(plan["spaces"]) != 1):
        return {"schema": RESULT_SCHEMA, "ok": False, "status": "invalid",
                "errors": [{"code": "ROOM_SCOPE_REQUIRES_ONE_SPACE",
                            "message": "A room-scoped project must contain exactly one space"}]}
    # Exact declared site geometry is immutable under normal editing.
    # A bad or unsupported supplied outline is never turned into a rectangle,
    # and an invalid floorplan is rejected before any expensive furniture work.
    from . import site_guard
    site_check = site_guard.review(plan)
    if site_check is not None and not site_check["ok"]:
        return {"schema": RESULT_SCHEMA, "plan_id": plan.get("id"),
                "ok": False, "status": site_check["status"],
                "errors": site_check.get("errors", []),
                "gates": ([site_check["gate"]] if "gate" in site_check else []),
                "failed_gates": ([site_guard.GATE] if "gate" in site_check else [])}
    # Arbitrary-purpose single-space projects share the same correctly
    # non-applicable indoor-wall/door gates as a residential single room.
    single_room = scope == "room" or (scope == "general" and len(plan["spaces"]) == 1)
    if circulation is None:
        extra = plan.get("extra_gates") if isinstance(plan, dict) else None
        if extra is not None and (not isinstance(extra, list) or not set(extra) <= set(EXTRA_GATES)):
            return {"schema": RESULT_SCHEMA, "plan_id": plan.get("id"), "ok": False, "status": "invalid",
                    "errors": [{"code": "INVALID_EXTRA_GATES", "message": f"extra_gates must be a subset of {list(EXTRA_GATES)}"}]}
        circulation = "G8_circulation" in (extra or [])
    try:
        graph = wg.build(plan)
    except wg.PlanError as e:
        return {"schema": RESULT_SCHEMA, "plan_id": plan.get("id") if isinstance(plan, dict) else None,
                "ok": False, "status": e.status, "errors": e.errors}
    projections, errors = {}, []
    finish_specs = plan.get("room_finishes", {})
    if not isinstance(finish_specs, dict) or set(finish_specs) - set(
            r["id"] for r in graph["rooms"]):
        return {"schema": RESULT_SCHEMA, "plan_id": graph["plan_id"], "ok": False,
                "status": "invalid", "errors": [{"code": "INVALID_ROOM_FINISH_TARGET",
                "message": "Room finishes must target existing spaces"}]}
    for room in graph["rooms"]:
        space, origin = wg.to_v1_space(graph, room)
        try:
            if room["id"] in finish_specs:
                import room_styling
                room_styling.apply_finishes(space, finish_specs[room["id"]])
            layout = fu.make_space(space)
        except Exception as exc:  # engine.CloudError carries code
            errors.append({"code": getattr(exc, "code", "V1_SPACE_REJECTED"), "room": room["id"],
                           "message": str(exc)})
            continue
        projections[room["id"]] = {"space": space, "origin": origin, "layout": layout}
    if errors:
        return {"schema": RESULT_SCHEMA, "plan_id": graph["plan_id"], "ok": False, "status": "invalid",
                "errors": errors, "graph": graph}
    furnishing = {r["id"]: (fu.furnish(graph["plan_id"], r, projections[r["id"]]["space"],
                                       projections[r["id"]]["origin"]) if furnish else
                            {"status": "not_requested", "items": []})
                  for r in graph["rooms"]}
    stats = grid_areas(graph)
    shared_wall_gate = (gate_shared_walls(graph) if not single_room else
                        _gate("G1_shared_wall", "单空间无需室内共享墙", True,
                              {"not_applicable": True, "spaces": 1,
                               "interior_walls": 0}))
    interior_door_gate = (gate_doors_both_sides(graph, projections) if not single_room else
                          _gate("G5_door_both_sides", "单空间无需室内双向门", True,
                                {"not_applicable": True, "spaces": 1}))
    gates = [
        shared_wall_gate,
        gate_walls_and_openings(graph, projections, stats),
        gate_room_geometry(graph, stats),
        gate_area(graph, stats),
        interior_door_gate,
        gate_passage(graph, projections, furnishing, single_room=single_room),
    ]
    if furnish:
        empty_allowed = (
            ((single_room and plan.get("allow_empty_room") is True) or
             (scope == "general" and plan.get("allow_empty_project") is True))
            and not any(r.get("furnish") for r in graph["rooms"]))
        gates.append((_gate("G7_furniture", "用户明确要求未布置家具的空空间", True,
                            {"not_applicable": True,
                             "spaces": [r["id"] for r in graph["rooms"]]})
                      if empty_allowed else gate_furniture(graph, furnishing)))
    if furnish and circulation:
        from . import circulation as circ
        gates.append(circ.gate_circulation(graph, furnishing, _clearance_rect, _occupies_passage))
    if site_check is not None:
        gates.append(site_check["gate"])
    rooms_out = []
    for r in graph["rooms"]:
        pr = projections[r["id"]]
        fz = furnishing[r["id"]]
        rooms_out.append({
            "id": r["id"], "v1_space": pr["space"], "local_origin_cm": pr["origin"],
            "v1_walls": [{"id": w["id"], "length_cm": w["length_cm"],
                          "graph_walls": r["side_walls"][i]} for i, w in enumerate(pr["layout"]["walls"])],
            "v1_floor_area_m2": pr["layout"]["floor_area_m2"],
            "furnishing": {k: v for k, v in fz.items() if k != "scene_items"},
            "v1_scene_items": fz.get("scene_items", []),
        })
    ok = all(x["pass"] for x in gates)
    failed = [x["id"] for x in gates if not x["pass"]]
    status = "ok" if ok else ("needs_input" if any(
        e["code"].startswith("AREA_CONSTRAINT") for x in gates for e in x["detail"].get("constraint_errors", []))
        else "invalid")
    return {"schema": RESULT_SCHEMA, "plan_id": graph["plan_id"], "ok": ok, "status": status,
            "failed_gates": failed, "graph": graph, "rooms": rooms_out, "gates": gates}
