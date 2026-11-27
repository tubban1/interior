"""M2 phase 1 typology: room types, template registry and slicing-tree allocation.

Templates are hand-authored rectilinear *slicing trees* stored as data in
``cloud/wholehome/templates/*.json``. A tree node is one of

* ``{"split": "x"|"y", "children": [...]}``  children laid west->east (x) or
  south->north (y), each child spanning the full other dimension;
* ``{"group": name, "split": "x"|"y"}``       expands into the brief rooms that
  were assigned to that group, laid along ``split``;
* ``{"room": "corridor", "fixed_cm": n}``     a structural corridor of fixed
  centreline thickness along the parent split axis;
* ``{"void": true, "ratio": r}``               a notch outside the outline (L
  shapes); ``r`` is its share of the bounding box.

Allocation is a deterministic 1-D interval problem per split: fixed children
take their length, the rest share the remainder in proportion to their area
weight (largest-remainder apportionment on a 5 cm grid), and every child is
clamped up to its minimum length first. No solver, no randomness.

This module is V2-only. It does NOT touch V1 ``layout_planner.RECIPES``.
"""
from __future__ import annotations

import copy
import json
import pathlib

GRID_CM = 5                 # every centreline coordinate is a multiple of this
MAX_HALF_WALL_CM = 12.0     # half of the 24 cm exterior wall: centreline -> net margin per side
TEMPLATE_DIR = pathlib.Path(__file__).resolve().parent / "templates"
TEMPLATE_SCHEMA = "interior.wholehome.template.v0"

# Net (inside wall face) minimums. min_w = shorter side, min_long = longer side.
# weight = relative area share when splitting the floor. access = room types a
# door may lead to, in priority order (the first already-reachable, adjacent one
# wins). zone: quiet / active / service / circulation (used in scoring).
ROOM_TYPES: dict[str, dict] = {
    "living":         {"name": "客厅", "weight": 30, "min_w": 330, "min_long": 400, "min_area_m2": 15.0,
                       "max_aspect": 2.6, "zone": "active", "daylight": True,
                       "access": ["entry", "corridor", "dining"], "door_cm": 90,
                       "furnish": "客厅 沙发 茶几 电视柜", "v1_function": "living"},
    "dining":         {"name": "餐厅", "weight": 14, "min_w": 240, "min_long": 280, "min_area_m2": 7.0,
                       "max_aspect": 2.6, "zone": "active", "daylight": False,
                       "access": ["living", "entry", "corridor", "kitchen"], "door_cm": 90,
                       "furnish": "餐厅 餐桌 餐椅", "v1_function": "dining"},
    "kitchen":        {"name": "厨房", "weight": 9, "min_w": 180, "min_long": 240, "min_area_m2": 5.0,
                       "max_aspect": 3.0, "zone": "active", "daylight": False,
                       "access": ["dining", "living", "entry", "corridor"], "door_cm": 80,
                       "furnish": None, "v1_function": None},
    "entry":          {"name": "玄关", "weight": 6, "min_w": 140, "min_long": 180, "min_area_m2": 3.0,
                       "max_aspect": 3.2, "zone": "active", "daylight": False,
                       "access": [], "door_cm": 90, "furnish": None, "v1_function": None},
    "master_bedroom": {"name": "主卧", "weight": 16, "min_w": 300, "min_long": 330, "min_area_m2": 12.0,
                       "max_aspect": 2.2, "zone": "quiet", "daylight": True,
                       "access": ["corridor", "living"], "door_cm": 90,
                       "furnish": "主卧室 双人床 衣柜", "v1_function": "bedroom"},
    "bedroom":        {"name": "卧室", "weight": 12, "min_w": 270, "min_long": 300, "min_area_m2": 9.0,
                       "max_aspect": 2.2, "zone": "quiet", "daylight": True,
                       "access": ["corridor", "living"], "door_cm": 90,
                       "furnish": "卧室 床 衣柜", "v1_function": "bedroom"},
    "study":          {"name": "书房", "weight": 9, "min_w": 240, "min_long": 270, "min_area_m2": 6.5,
                       "max_aspect": 2.2, "zone": "quiet", "daylight": True,
                       "access": ["corridor", "living"], "door_cm": 90,
                       "furnish": "书房 书桌 书架", "v1_function": "study"},
    "bathroom":       {"name": "卫生间", "weight": 5, "min_w": 160, "min_long": 200, "min_area_m2": 3.2,
                       "max_aspect": 2.6, "zone": "service", "daylight": False,
                       "access": ["corridor", "master_bedroom", "bedroom"], "door_cm": 80,
                       "furnish": None, "v1_function": None},
    "closet":         {"name": "衣帽间", "weight": 4, "min_w": 120, "min_long": 180, "min_area_m2": 2.5,
                       "max_aspect": 3.0, "zone": "quiet", "daylight": False,
                       "access": ["master_bedroom", "bedroom", "corridor"], "door_cm": 80,
                       "furnish": None, "v1_function": None},
    "laundry":        {"name": "洗衣房", "weight": 4, "min_w": 150, "min_long": 180, "min_area_m2": 3.0,
                       "max_aspect": 3.0, "zone": "service", "daylight": False,
                       "access": ["kitchen", "corridor", "entry", "dining"], "door_cm": 80,
                       "furnish": None, "v1_function": None},
    "balcony":        {"name": "阳台", "weight": 6, "min_w": 140, "min_long": 240, "min_area_m2": 4.0,
                       "max_aspect": 5.0, "zone": "active", "daylight": False,
                       "access": ["living", "master_bedroom", "bedroom", "dining"], "door_cm": 90,
                       "furnish": None, "v1_function": None},
    # structural, never requested by the brief; sized by the template (fixed_cm)
    "corridor":       {"name": "走廊", "weight": 0, "min_w": 110, "min_long": 110, "min_area_m2": 0.0,
                       "max_aspect": None, "zone": "circulation", "daylight": False,
                       "access": ["living", "entry", "dining", "corridor"], "door_cm": 90,
                       "furnish": None, "v1_function": None},
}
BRIEF_TYPES = tuple(t for t in ROOM_TYPES if t != "corridor")
# Rooms whose door may only lead to circulation or the living room (privacy).
PRIVATE_TYPES = ("master_bedroom", "bedroom", "study")
# Canonical type order: room ids, group assignment and emission follow it.
TYPE_ORDER = ("living", "dining", "kitchen", "entry", "master_bedroom", "bedroom", "study",
              "bathroom", "closet", "laundry", "balcony", "corridor")


class TemplateError(Exception):
    pass


def load_templates(directory: pathlib.Path = TEMPLATE_DIR) -> list[dict]:
    """All templates sorted by id. File order on disk never matters."""
    out = []
    for path in sorted(directory.glob("*.json")):
        tpl = json.loads(path.read_text(encoding="utf-8"))
        validate_template(tpl)
        out.append(tpl)
    out.sort(key=lambda t: t["id"])
    shorts = [t["id"].split("_")[0] for t in out]
    if len(set(shorts)) != len(shorts):
        raise TemplateError("template id prefixes (before the first '_') must be unique")
    return out


def validate_template(tpl: dict) -> None:
    if tpl.get("schema") != TEMPLATE_SCHEMA:
        raise TemplateError(f"{tpl.get('id')}: schema must be {TEMPLATE_SCHEMA}")
    groups = tpl.get("groups") or {}
    for name, grp in groups.items():
        bad = [t for t in grp.get("accepts", []) if t not in BRIEF_TYPES]
        if bad:
            raise TemplateError(f"{tpl['id']}: group {name} accepts unknown types {bad}")
    seen_groups = set()

    def walk(node):
        if "split" in node and "children" in node:
            if node["split"] not in ("x", "y") or not node["children"]:
                raise TemplateError(f"{tpl['id']}: bad split node")
            for c in node["children"]:
                walk(c)
        elif "group" in node:
            if node["group"] not in groups or node.get("split") not in ("x", "y"):
                raise TemplateError(f"{tpl['id']}: bad group leaf {node}")
            seen_groups.add(node["group"])
        elif node.get("room") == "corridor":
            if not isinstance(node.get("fixed_cm"), (int, float)):
                raise TemplateError(f"{tpl['id']}: corridor needs fixed_cm")
        elif node.get("void"):
            if not 0 < float(node.get("ratio", 0)) < 0.5:
                raise TemplateError(f"{tpl['id']}: void ratio must be in (0, 0.5)")
        else:
            raise TemplateError(f"{tpl['id']}: unknown node {node}")

    walk(tpl["tree"])
    if seen_groups != set(groups):
        raise TemplateError(f"{tpl['id']}: groups declared but unused: {sorted(set(groups) - seen_groups)}")
    if tpl.get("entrance_side") not in ("north", "south", "east", "west"):
        raise TemplateError(f"{tpl['id']}: entrance_side required")


# --------------------------------------------------------------------------- brief rooms -> leaves
def room_list(counts: dict) -> list[dict]:
    """Deterministic room ids from type counts: living, bedroom_1, bedroom_2 ..."""
    rooms = []
    for t in TYPE_ORDER:
        n = int(counts.get(t, 0))
        for i in range(n):
            rid = t if n == 1 else f"{t}_{i + 1}"
            name = ROOM_TYPES[t]["name"] + ("" if n == 1 else str(i + 1))
            rooms.append({"id": rid, "type": t, "name": name})
    return rooms


def assign_groups(tpl: dict, rooms: list[dict]) -> tuple[dict, list[dict]]:
    """Assign each brief room to one accepting group, respecting ``max``.

    A group marked ``fill: true`` takes the room first (declaration order);
    otherwise the room goes to the accepting group with the least assigned
    weight so far (ties -> declaration order).
    Returns (group -> [rooms]), unplaced rooms. Nothing is silently dropped."""
    groups = tpl["groups"]
    names = list(groups)
    out = {g: [] for g in names}
    load = {g: 0.0 for g in names}
    unplaced = []
    for room in rooms:
        cands = [g for g in names if room["type"] in groups[g]["accepts"]
                 and len([r for r in out[g] if r["type"] == room["type"]]) <
                 groups[g].get("max", {}).get(room["type"], 10 ** 6)]
        if not cands:
            unplaced.append(room)
            continue
        fill = [g for g in cands if groups[g].get("fill")]
        best = fill[0] if fill else min(cands, key=lambda g: (load[g], names.index(g)))
        out[best].append(room)
        load[best] += ROOM_TYPES[room["type"]]["weight"]
    for g in names:
        order = groups[g].get("order") or list(TYPE_ORDER)
        out[g].sort(key=lambda r: (order.index(r["type"]) if r["type"] in order else len(order), r["id"]))
    return out, unplaced


def expand(tpl: dict, assigned: dict) -> dict | None:
    """Replace group leaves with concrete room leaves; prune empty branches.
    Corridors get ids corridor, corridor_2 ... in tree order."""
    counter = {"corridor": 0}

    def walk(node):
        if "children" in node:
            kids = [k for k in (walk(c) for c in node["children"]) if k is not None]
            if not kids:
                return None
            if len(kids) == 1:  # a lone child takes the whole slot; a fixed size no longer applies
                return {k: v for k, v in kids[0].items() if k != "fixed_cm"}
            return {"split": node["split"], "children": kids}
        if "group" in node:
            rooms = assigned.get(node["group"], [])
            if not rooms:
                return None
            leaves = [{"room": r["id"], "type": r["type"], "name": r["name"],
                       **({"access": tpl.get("access", {}).get(node["group"])}
                          if tpl.get("access", {}).get(node["group"]) else {})} for r in rooms]
            result = leaves[0] if len(leaves) == 1 else {"split": node["split"], "children": leaves}
            if "fixed_cm" in node:
                # Measured building dimensions must survive group expansion.
                result["fixed_cm"] = float(node["fixed_cm"])
            return result
        if node.get("room") == "corridor":
            counter["corridor"] += 1
            n = counter["corridor"]
            return {"room": "corridor" if n == 1 else f"corridor_{n}", "type": "corridor",
                    "name": ROOM_TYPES["corridor"]["name"] + ("" if n == 1 else str(n)),
                    "fixed_cm": float(node["fixed_cm"])}
        if node.get("void"):
            return {"void": True, "ratio": float(node["ratio"])}
        raise TemplateError(f"unknown node {node}")

    return walk(copy.deepcopy(tpl["tree"]))


def leaves(node):
    if "children" in node:
        for c in node["children"]:
            yield from leaves(c)
    else:
        yield node


def room_weight(leaf) -> float:
    return float(ROOM_TYPES[leaf["type"]]["weight"])


def tree_weight(node, void_weight: float) -> float:
    if "children" in node:
        return sum(tree_weight(c, void_weight) for c in node["children"] if "fixed_cm" not in c)
    if node.get("void"):
        # void share of the bounding box = ratio, so weight = W_rooms * r / (1 - r)
        return void_weight * node["ratio"] / (1.0 - node["ratio"])
    return room_weight(node)


def _units(cm: float) -> int:
    return int(-(-round(cm, 6) // GRID_CM))  # ceil to grid units


def min_len(node, axis: str) -> int:
    """Minimum centreline length (grid units) of a subtree along ``axis``."""
    if "children" in node:
        vals = [min_len(c, axis) for c in node["children"]]
        return sum(vals) if node["split"] == axis else max(vals)
    if node.get("void"):
        return 1
    if "fixed_cm" in node:
        return _units(node["fixed_cm"])
    return _units(ROOM_TYPES[node["type"]]["min_w"] + 2 * MAX_HALF_WALL_CM)


def apportion(total: int, weights: list[float], mins: list[int], fixed: list[int | None]) -> list[int] | None:
    """Integer lengths summing to ``total``: fixed ones exact, the rest
    proportional to weight with per-child minimums (water filling) and
    largest-remainder rounding (ties -> lower index). None if infeasible."""
    n = len(weights)
    out = [None] * n
    rest = total
    for i, f in enumerate(fixed):
        if f is not None:
            out[i] = max(f, mins[i])
            rest -= out[i]
    free = [i for i in range(n) if out[i] is None]
    if rest < sum(mins[i] for i in free) or rest < 0:
        return None
    clamped: set[int] = set()
    while True:
        open_ = [i for i in free if i not in clamped]
        budget = rest - sum(mins[i] for i in clamped)
        wsum = sum(weights[i] for i in open_)
        share = {i: (budget * weights[i] / wsum if wsum > 0 else budget / max(1, len(open_))) for i in open_}
        low = [i for i in open_ if share[i] < mins[i]]
        if not low:
            break
        clamped.update(low)
    for i in clamped:
        out[i] = mins[i]
    open_ = [i for i in free if i not in clamped]
    if open_:
        budget = rest - sum(mins[i] for i in clamped)
        wsum = sum(weights[i] for i in open_)
        exact = {i: (budget * weights[i] / wsum if wsum > 0 else budget / len(open_)) for i in open_}
        base = {i: max(mins[i], int(exact[i])) for i in open_}
        left = budget - sum(base.values())
        order = sorted(open_, key=lambda i: (-(exact[i] - int(exact[i])), i))
        k = 0
        while left > 0 and order:
            base[order[k % len(order)]] += 1
            left -= 1
            k += 1
        while left < 0:  # min clamps overshot: take from the largest above minimum
            j = max((i for i in open_ if base[i] > mins[i]), key=lambda i: (base[i] - mins[i], -i), default=None)
            if j is None:
                return None
            base[j] -= 1
            left += 1
        for i in open_:
            out[i] = base[i]
    return out


def layout(tree, width_cm: float, depth_cm: float, void_weight: float):
    """Slice the (0,0)-(width,depth) rectangle. Returns (rects, violations).

    rects: [{"room"|"void", "type", "rect_cm": [x0,y0,x1,y1]}] in tree order.
    violations: structured MIN_WIDTH_UNSATISFIABLE rows (empty when feasible).
    """
    rects, violations = [], []

    def walk(node, x0, y0, x1, y1, path):
        if "children" not in node:
            row = {"rect_cm": [x0 * GRID_CM, y0 * GRID_CM, x1 * GRID_CM, y1 * GRID_CM]}
            if node.get("void"):
                row["void"] = True
            else:
                row.update({"room": node["room"], "type": node["type"], "name": node["name"]})
                if node.get("access"):
                    row["access"] = node["access"]
            rects.append(row)
            return
        axis = node["split"]
        kids = node["children"]
        total = (x1 - x0) if axis == "x" else (y1 - y0)
        other = (y1 - y0) if axis == "x" else (x1 - x0)
        perp = "y" if axis == "x" else "x"
        need_perp = max(min_len(c, perp) for c in kids)
        mins = [min_len(c, axis) for c in kids]
        fixed = [(_units(c["fixed_cm"]) if "fixed_cm" in c else None) for c in kids]
        if all(f is not None for f in fixed):  # nothing to absorb the remainder: last child flexes
            fixed[-1] = None
        ws = [tree_weight(c, void_weight) if fixed[i] is None else 0.0 for i, c in enumerate(kids)]
        if other < need_perp:
            violations.append({"code": "MIN_WIDTH_UNSATISFIABLE", "node": path, "axis": perp,
                               "required_cm": need_perp * GRID_CM, "available_cm": other * GRID_CM,
                               "rooms": [lf["room"] for lf in leaves(node) if "room" in lf]})
        lens = apportion(total, ws, mins, fixed)
        if lens is None:
            violations.append({"code": "MIN_WIDTH_UNSATISFIABLE", "node": path, "axis": axis,
                               "required_cm": sum(max(m, f or 0) for m, f in zip(mins, fixed)) * GRID_CM,
                               "available_cm": total * GRID_CM,
                               "rooms": [lf["room"] for lf in leaves(node) if "room" in lf]})
            lens = apportion(total, ws, [1] * len(kids), fixed) or [total // len(kids)] * len(kids)
            lens[-1] = total - sum(lens[:-1])
        pos = x0 if axis == "x" else y0
        for i, (c, ln) in enumerate(zip(kids, lens)):
            if axis == "x":
                walk(c, pos, y0, pos + ln, y1, f"{path}/{i}")
            else:
                walk(c, x0, pos, x1, pos + ln, f"{path}/{i}")
            pos += ln

    walk(tree, 0, 0, int(round(width_cm / GRID_CM)), int(round(depth_cm / GRID_CM)), "root")
    return rects, violations


def mirror_x(rects: list[dict], width_cm: float) -> list[dict]:
    out = []
    for r in rects:
        x0, y0, x1, y1 = r["rect_cm"]
        out.append({**r, "rect_cm": [width_cm - x1, y0, width_cm - x0, y1]})
    return out
