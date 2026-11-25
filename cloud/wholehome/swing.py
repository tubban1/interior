"""Conservative 90-degree door-leaf swept-area check for furnished plans.

Uses actual World2 floor geometry in centimetres and validated published-item
footprints. It does not silently assume a door can swing through furniture.
The result identifies the room and hinge/direction that can actually open.
"""
from __future__ import annotations
import math


def inside(poly, point):
    x, y = point
    contained = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        x1, y1 = a
        x2, y2 = b
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            contained = not contained
    return contained


def _swing_point(hinge, direct, length, degrees, ratio=1):
    a = math.radians(degrees)
    x, y = direct
    return (hinge[0] + length * ratio * (x*math.cos(a)-y*math.sin(a)),
            hinge[1] + length * ratio * (x*math.sin(a)+y*math.cos(a)))


def _collides(hinge, direct, length, degrees, boxes):
    # Approximately 2 cm sampling along the swinging leaf and 2.5 degree
    # sampling along the arc, with a 1 cm numerical safety margin.
    steps = max(12, math.ceil(length / 2))
    for i in range(1, steps + 1):
        pt = _swing_point(hinge, direct, length, degrees, i / steps)
        for x1, y1, x2, y2 in boxes:
            if x1 - 1 <= pt[0] <= x2 + 1 and y1 - 1 <= pt[1] <= y2 + 1:
                return True
    return False


def check(result: dict, plan: dict | None = None) -> dict:
    if not isinstance(result, dict) or result.get("ok") is not True:
        return {"pass": False, "code": "INVALID_PLAN", "doors": []}
    graph = result["graph"]
    rooms = {r["id"]: r for r in graph["rooms"]}
    wall_half = {w["id"]: w["thickness_cm"] / 2 for w in graph["walls"]}
    footprints = {}
    for room in result["rooms"]:
        boxes = []
        for it in room["furnishing"].get("items", []):
            z = it.get("z_range_cm", [0, 0])
            if z[0] >= 210 or z[1] <= 0:
                continue
            rect = it.get("footprint_floor_cm")
            if rect and len(rect) == 4:
                boxes.append(rect)
        footprints[room["id"]] = boxes
    doors = []
    declared = {x.get("id"): x.get("swing") for x in (plan or {}).get("openings", [])}
    for op in graph["openings"]:
        if op["type"] != "door":
            continue
        a, b = op["centerline_cm"]
        length = math.dist(a, b)
        if length < 75:
            doors.append({"id": op["id"], "pass": False, "code": "DOOR_TOO_NARROW"})
            continue
        u = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
        options = []
        for room_id in op["spaces"]:
            poly = rooms[room_id]["net_polygon_cm"]
            boxes = footprints.get(room_id, [])
            for hinge_name, hinge, base_direction in (
                ("start", a, u), ("end", b, (-u[0], -u[1]))):
                for side in (-1, 1):
                    # At 90 degrees the leaf must lie on the actual room floor.
                    endpoint = _swing_point(hinge, base_direction, length, side * 90, .86)
                    if not inside(poly, endpoint):
                        continue
                    # The full leaf must clear furniture through its entire sweep.
                    # The first 20 degrees near a wall are inspected for furniture
                    # but not against wall polygons (the hinge is at wall centre).
                    swept_clear = True
                    for angle in (2.5*i for i in range(1, 37)):
                        if _collides(hinge, base_direction, length, side*angle, boxes):
                            swept_clear = False
                            break
                        # Never accept an opening whose leaf would sweep out of
                        # the owning room or through another wall. The first few
                        # centimetres at the hinge are inside wall thickness and
                        # are exempt until past the net-wall face.
                        safe_perpendicular_cm = wall_half.get(op["wall"], 6) + 2
                        for fraction in (0.25, 0.5, 0.75, 0.98):
                            inward = length * fraction * abs(math.sin(math.radians(angle)))
                            if inward <= safe_perpendicular_cm:
                                continue
                            at = _swing_point(hinge, base_direction, length,
                                              side*angle, fraction)
                            if not inside(poly, at):
                                swept_clear = False
                                break
                        if not swept_clear:
                            break
                    if not swept_clear:
                        continue
                    options.append({
                        "room": room_id, "hinge": hinge_name,
                        "direction": "ccw" if side == 1 else "cw",
                        "hinge_cm": hinge,
                        "leaf_width_cm": round(length, 4),
                        "open_to_cm": _swing_point(hinge, base_direction, length, side * 90),
                    })
        specified = declared.get(op["id"]) or op.get("swing")
        if specified:
            options = [v for v in options if all(v.get(k) == specified.get(k)
                       for k in ("room", "hinge", "direction"))]
        doors.append({"id": op["id"], "pass": bool(options),
                      "code": "OK" if options else "DOOR_SWING_BLOCKED",
                      "selected": options[0] if options else None,
                      "valid_options": len(options)})
    return {"pass": all(x["pass"] for x in doors), "doors": doors,
            "code": "OK" if all(x["pass"] for x in doors) else "DOOR_SWING_BLOCKED"}
