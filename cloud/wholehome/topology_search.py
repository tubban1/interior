"""Deterministic, brief-driven room topology search and exact measured-L classification.

This module expands room roles into bounded candidate graphs; the existing
WallGraph and furnishing gates remain authoritative. It does not encode local
building regulations and does not promise universal polygon coverage.
"""
from __future__ import annotations

import copy

from . import geometry as g


def compact_templates(counts: dict) -> list[dict]:
    """Enumerate candidate public/service/private organisations from room roles."""
    if not counts.get("entry") or not counts.get("living") or sum(counts.values()) > 12:
        return []
    public = ("entry", "living", "dining", "balcony")
    service = ("kitchen", "bathroom", "laundry")
    private = ("master_bedroom", "bedroom", "study", "closet")
    out = []
    for n, (public_order, service_order, private_order, service_axis) in enumerate((
        (public, service, private, "x"),
        (public, ("kitchen", "laundry", "bathroom"), private, "x"),
        (public, service, ("bedroom", "master_bedroom", "study", "closet"), "x"),
        (public, service, private, "y"),
    ), 1):
        out.append({
            "schema": "interior.wholehome.template.v0",
            "id": f"s{n}_generated_role_graph",
            "outline": {"shape": "rect", "aspects": [0.8, 0.9, 1.0, 1.1, 1.2, 1.35]},
            "entrance_side": "south",
            "groups": {
                "public": {"accepts": list(public), "order": list(public_order)},
                "service": {"accepts": list(service), "order": list(service_order)},
                "private": {"accepts": list(private), "order": list(private_order)},
            },
            "tree": {"split": "x", "children": [
                {"group": "public", "split": "y"},
                {"split": "y", "children": [
                    {"group": "service", "split": service_axis},
                    {"group": "private", "split": "y"},
                ]},
            ]},
            "generation_method": "role_graph_search_v1",
        })
    # A genuinely different topology: compact entry/kitchen frontage with
    # living, private rooms and wet rooms across the deeper rear strip.
    # Width of the wet strip is adapted to the count of private rooms.
    private_n = sum(counts.get(t, 0) for t in private)
    wet_width = 230 if private_n <= 1 else 270 if private_n == 2 else 340
    for index, front_order, rear_order in (
        (5, ("entry", "kitchen", "laundry"), ("living", "private", "bath")),
        (6, ("kitchen", "entry", "laundry"), ("bath", "private", "living")),
    ):
        groups = {
            "front": {"accepts": ["entry", "kitchen", "laundry"],
                      "order": list(front_order)},
            "living": {"accepts": ["living", "dining", "balcony"],
                       "order": ["living", "dining", "balcony"]},
            "private": {"accepts": list(private),
                        "order": list(private)},
            "bath": {"accepts": ["bathroom"], "order": ["bathroom"]},
        }
        rear = {
            "living": {"group": "living", "split": "y"},
            "private": {"group": "private", "split": "y"},
            "bath": {"group": "bath", "split": "y", "fixed_cm": wet_width},
        }
        out.append({
            "schema": "interior.wholehome.template.v0",
            "id": f"s{index}_generated_role_graph",
            "outline": {"shape": "rect", "aspects": [1.25, 1.35, 1.45, 1.55]},
            "entrance_side": "south",
            "groups": groups,
            "tree": {"split": "y", "children": [
                {"group": "front", "split": "x"},
                {"split": "x", "children": [rear[k] for k in rear_order]},
            ]},
            "generation_method": "role_graph_search_v1",
        })
    # General corridor-spine family. The number of rooms and wet rooms come
    # entirely from the brief; no country or particular floor area is encoded.
    # Every room touches the corridor's full-length shared wall, so doors are
    # selected and verified by the usual WallGraph access search.
    # This avoids the unrealistically long one-dimensional strip that made
    # ordinary 90–120 m² families fail fixed slicing patterns.
    if sum(counts.values()) >= 5:
        baths = counts.get("bathroom", 0)
        for index, west_first in ((7, True), (8, False)):
            groups = {
                "public": {
                    "accepts": ["entry", "living", "dining", "kitchen",
                                "laundry", "balcony"] + (["bathroom"] if baths >= 2 else []),
                    "order": ["entry", "living", "kitchen", "dining",
                              "bathroom", "laundry", "balcony"],
                    "max": {"bathroom": max(0, baths - 1)},
                },
                "private": {
                    "accepts": ["master_bedroom", "bedroom", "study",
                                "closet", "bathroom"],
                    "order": ["bathroom", "master_bedroom", "bedroom",
                              "study", "closet"],
                    "max": {"bathroom": 1 if baths else 0},
                },
            }
            # The corridor must be at least 110cm clear *after* two wall
            # faces. It runs the entire depth, and the entry shares its wall.
            spine = {"room": "corridor", "fixed_cm": 145}
            public = {"group": "public", "split": "y"}
            private = {"group": "private", "split": "y"}
            children = [public, spine, private] if west_first else [
                private, spine, public]
            out.append({
                "schema": "interior.wholehome.template.v0",
                "id": f"s{index}_generated_corridor_spine",
                "outline": {"shape": "rect",
                            "aspects": [0.62, 0.68, 0.74, 0.8, 0.9, 1.0, 1.1, 1.2]},
                "entrance_side": "south",
                "groups": groups,
                "tree": {"split": "x", "children": children},
                "generation_method": "bounded_corridor_spine_search_v1",
            })
    # When there are at least two secondary bedrooms, distribute one across
    # the corridor. This is derived from room counts, not a special-case area:
    # it reduces the required length of the private wing while retaining
    # corridor access and ordinary privacy/door/furniture validation.
    if counts.get("bedroom", 0) >= 2:
        for idx, base_prefix in ((11, "s7_"), (12, "s8_")):
            base = next(t for t in out if t["id"].startswith(base_prefix))
            tpl = copy.deepcopy(base)
            tpl["id"] = f"s{idx}_generated_split_bedroom_spine"
            tpl["groups"]["public"]["accepts"].append("bedroom")
            tpl["groups"]["public"].setdefault("max", {})["bedroom"] = 1
            tpl["groups"]["private"].setdefault("max", {})["bedroom"] = (
                counts["bedroom"] - 1)
            tpl["outline"]["aspects"] = [0.74, 0.78, 0.8, 0.82, 0.85, 0.88, 0.9]
            tpl["generation_method"] = "bounded_bilateral_room_search_v1"
            out.append(tpl)
    return out


def measured_l_spec(outline: list[list[float]]) -> dict | None:
    """Recognize an axis-aligned L of exactly three filled cells (no approximation)."""
    poly = g.normalize([g.pt(p) for p in outline])
    if len(poly) != 6 or not g.is_simple(poly):
        return None
    xs, ys = sorted({p[0] for p in poly}), sorted({p[1] for p in poly})
    if len(xs) != 3 or len(ys) != 3:
        return None
    cells = [(i, j, g.contains(poly, (xs[i]+xs[i+1])/2,
                              (ys[j]+ys[j+1])/2)) for i in range(2) for j in range(2)]
    missing = [(i, j) for i, j, inside in cells if not inside]
    if len(missing) != 1 or sum(inside for _, _, inside in cells) != 3:
        return None
    i, j = missing[0]
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]
    void = [xs[i], ys[j], xs[i+1], ys[j+1]]
    if abs(g.area(poly) - ((x1-x0)*(y1-y0) -
                          (void[2]-void[0])*(void[3]-void[1]))) > 1e-4:
        return None
    return {
        "bbox": (x0, y0, x1-x0, y1-y0),
        "void_cm": void,
        "void_local_cm": [void[0]-x0, void[1]-y0, void[2]-x0, void[3]-y0],
        "missing_cell": (i, j),
        "split_x_cm": xs[1]-x0,
        "split_y_cm": ys[1]-y0,
    }


def measured_l_templates(spec: dict) -> list[dict]:
    """Generate one conservative L graph; a match must reproduce the input exactly."""
    i, j = spec["missing_cell"]
    _, _, width, depth = spec["bbox"]
    lower_full, arm_left = (j == 1), (i == 1)
    full_height = spec["split_y_cm"] if lower_full else depth-spec["split_y_cm"]
    arm_width = spec["split_x_cm"] if arm_left else width-spec["split_x_cm"]
    full = {"group": "full", "split": "x", "fixed_cm": full_height}
    arm = {"group": "arm", "split": "x", "fixed_cm": arm_width}
    void = {"void": True, "ratio": 0.1}
    arm_band = {"split": "x", "children": [arm, void] if arm_left else [void, arm]}
    tree = {"split": "y", "children": [full, arm_band] if lower_full else [arm_band, full]}
    orders = [
        (("living","entry","kitchen","dining","balcony"),
         ("bathroom","master_bedroom","bedroom","study","closet","laundry")),
        (("kitchen","entry","living","dining","balcony"),
         ("bathroom","master_bedroom","bedroom","study","closet","laundry")),
    ]
    if not arm_left:
        orders = [(tuple(reversed(a)), tuple(reversed(b))) for a,b in orders]
    result = []
    for num, (full_order, arm_order) in enumerate(orders, 9):
        result.append({
            "schema": "interior.wholehome.template.v0",
            "id": f"s{num}_measured_l_exact",
            "outline": {"shape": "L", "aspects": [round(width/depth, 6)]},
            "entrance_side": "south" if lower_full else "north",
            "groups": {
                "full": {"accepts": ["living","entry","kitchen","dining","balcony"],
                         "order": list(full_order)},
                "arm": {"accepts": ["bathroom","master_bedroom","bedroom","study","closet","laundry"],
                        "order": list(arm_order)},
            },
            "tree": tree,
            "generation_method": "exact_measured_l_v1",
        })
    return result
