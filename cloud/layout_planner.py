"""Bounded, deterministic, verified multi-candidate furniture layouts.

Every trial is compiled with the production geometry solver. Candidate scores
cannot override a failed safety check, and no unreviewed GLB may enter a scene.
This is a practical layout heuristic, not a certified accessibility audit.
"""
from __future__ import annotations

import copy
import math

import engine

# Role order matters: required furniture is placed before secondary details.
# Each tuple: stable item id, preferred published family/forms, mandatory.
RECIPES = {
    # Commercial use must never fall back to a generic office arrangement.
    # These are functional identities, not misleading substitutes for missing
    # approved refrigeration/POS/glass-display hardware.
    "convenience_cafe": (
        ("retail_shelving", (("utility_shelf", "heavy_duty"),), True),
        ("service_counter", (("bar_table", "rect"),), True),
        ("drink_cooler", (("beverage_cooler", "upright"), ("display_fridge", "glass_door")), True),
        ("checkout_register", (("checkout_counter", "pos"),), True),
        ("bakery_display", (("bakery_display", "glass_case"),), True),
        ("cafe_table", (("table", "square"), ("table", "round")), False),
        ("cafe_chair", (("chair", "dining_wood"), ("chair", "upholstered")), False),
    ),
    "convenience_store": (
        ("retail_shelving", (("utility_shelf", "heavy_duty"),), True),
        ("drink_cooler", (("beverage_cooler", "upright"), ("display_fridge", "glass_door")), True),
        ("checkout_register", (("checkout_counter", "pos"),), True),
    ),
    "bakery_cafe": (
        ("service_counter", (("bar_table", "rect"),), True),
        ("bakery_display", (("bakery_display", "glass_case"),), True),
        ("cafe_table", (("table", "square"),), True),
        ("cafe_chair", (("chair", "dining_wood"),), True),
    ),
    "children_bedroom": (
        ("child_bed", (("child_bed", "low"),), True),
        ("children_desk", (("children_desk", "adjustable"),), True),
        ("wardrobe", (("wardrobe", "sliding"),), True),
        ("toy_storage", (("toy_storage", "open_bin"), ("storage_cube", "single")), False),
        ("bookcase", (("shelf", "bookcase"),), False),
    ),
    "bedroom": (
        ("bed", (("bed", "platform"), ("bed", "slatted_wood"), ("bed", "upholstered")), True),
        ("nightstand", (("cabinet", "nightstand"), ("bedside_table", "drawer")), True),
        ("wardrobe", (("wardrobe", "sliding"),), True),
        ("drawers", (("chest_of_drawers", "tall"),), False),
    ),
    "bedroom_work": (
        ("bed", (("bed", "platform"), ("bed", "slatted_wood"), ("bed", "upholstered")), True),
        ("work_desk", (("desk", "simple"), ("desk", "with_drawers")), True),
        ("work_chair", (("chair", "dining_wood"), ("chair", "upholstered")), True),
        ("reading_lamp", (("lamp", "table_ceramic"), ("lamp", "floor_tripod")), True),
        ("nightstand", (("cabinet", "nightstand"),), False),
    ),
    "living": (
        ("sofa", (("sofa", "three_seat"), ("sofa", "two_seat"), ("sofa", "L_corner")), True),
        ("coffee_table", (("coffee_table", "round"), ("coffee_table", "rect"),
                          ("coffee_table", "nesting")), True),
        ("sideboard", (("cabinet", "tv_console"), ("cabinet", "sideboard")), False),
        ("armchair", (("armchair", "wood_frame"),), False),
        ("plant", (("plant", "floor_pot"),), False),
    ),
    "living_dining": (
        ("sofa", (("sofa", "three_seat"), ("sofa", "two_seat")), True),
        ("coffee_table", (("coffee_table", "round"), ("coffee_table", "rect")), True),
        ("rug", (("rug", "rect"), ("rug", "round")), False),
        ("reading_lamp", (("lamp", "floor_tripod"), ("lamp", "floor_arc")), False),
        ("dining_table", (("table", "round"), ("table", "drop_leaf"), ("table", "square")), True),
        ("dining_chair", (("chair", "dining_wood"), ("chair", "upholstered")), True),
    ),
    "dining": (
        ("dining_table", (("table", "drop_leaf"), ("table", "round"),
                          ("table", "rect"), ("table", "square")), True),
        ("dining_chair", (("chair", "dining_wood"), ("chair", "upholstered")), True),
        ("sideboard", (("cabinet", "sideboard"),), False),
    ),
    "tea_room": (
        ("tea_table", (("table", "round"), ("table", "drop_leaf"),
                       ("table", "square")), True),
        ("tea_chair", (("chair", "dining_wood"), ("chair", "upholstered")), True),
        ("tea_set", (("tableware", "teapot_set"),), False),
        ("tea_storage", (("cabinet", "sideboard"), ("shelf", "bookcase")), False),
        ("plant", (("plant", "floor_pot"),), False),
    ),
    "multi_use": (
        ("desk", (("desk", "simple"), ("desk", "with_drawers")), True),
        ("chair", (("chair", "upholstered"), ("chair", "dining_wood")), True),
        ("storage", (("storage_organizer", "compartments"),
                     ("shelf", "bookcase")), False),
        ("armchair", (("armchair", "wood_frame"),), False),
    ),
    "study": (
        ("desk", (("desk", "with_drawers"), ("desk", "simple")), True),
        ("chair", (("chair", "upholstered"), ("chair", "dining_wood")), True),
        ("bookcase", (("shelf", "bookcase"),), True),
        ("organizer", (("storage_organizer", "compartments"),), False),
    ),
}
MAX_TRIALS = 85  # per distinct spatial strategy; bounded total 255
STRATEGIES = ("balanced", "perimeter", "opposite")


def classify(request: str, space: dict, brief: dict | None = None) -> str | None:
    """Resolve actual function before broad dining/study keyword matching.

    User-provided image observations are text, not verified camera measurements.
    Commercial intent wins over generic 'multi_use' or a cafe's 'dining'.
    """
    brief = brief or {}
    kind = brief.get("space_type")
    if kind in ("convenience_cafe", "convenience_store", "bakery_cafe"):
        return kind
    t = " ".join((request, str(brief.get("purpose") or ""),
                  str(brief.get("evidence_summary") or ""))).lower()
    shop = any(x in t for x in (
        "便利店", "零售", "小超市", "货架", "收银", "冷柜", "饮料柜",
        "convenience", "retail", "grocery", "checkout", "shelves"))
    cafe = any(x in t for x in (
        "咖啡店", "咖啡厅", "咖啡馆", "咖啡空间", "轻食", "烘焙",
        "糕点", "面包店", "吧台", "cafe", "café",
        "coffee shop", "bakery", "pastry", "coffee bar"))
    if shop and cafe:
        return "convenience_cafe"
    if shop:
        return "convenience_store"
    if cafe:
        return "bakery_cafe"
    if space.get("zone_plan")=="living_dining":
        return "living_dining"
    # An Agent may have tentatively chosen multi_use for an image-derived
    # design. Only honor generic room labels AFTER detecting real functional
    # requests, otherwise commercial use can still degrade to an office.
    # Children's plans are specialized and must not be silently changed to
    # the adult work-bedroom recipe just because "学习/工作" was also mentioned.
    children_room=(kind=="children_bedroom" or any(x in t for x in
                   ("儿童卧室","儿童房","儿童睡","kids room","children bedroom",
                    "children's bedroom","child bedroom","nursery")))
    bedroom_work=(not children_room and
                  ("卧室" in t or "bedroom" in t or kind=="bedroom") and
                  any(x in t for x in ("工作","办公","电脑","work","desk","书桌","阅读","reading")))
    if bedroom_work:
        return "bedroom_work"
    if kind in RECIPES:
        return kind
    if any(v in t for v in ("儿童卧室", "儿童房", "儿童睡", "kids room", "kid's bedroom",
                            "children bedroom", "children's bedroom", "child bedroom",
                            "nursery", "kid bedroom", "children's room")):
        return "children_bedroom"
    if any(v in t for v in ("茶室", "茶房", "茶空间", "teahouse", "tea room")):
        return "tea_room"
    if any(v in t for v in ("书房", "家庭办公室", "study room", "home office")):
        return "study"
    for label, keys in (
        ("dining", ("dining", "eat", "餐厅", "饭厅")),
        ("bedroom", ("bedroom", "sleep", "卧室", "睡")),
        ("living", ("living", "sofa", "客厅", "沙发")),
    ):
        if any(x in t for x in keys):
            return label
    name = str(space.get("room_function") or "")
    return name if name in RECIPES else None


def _assets(forms: tuple, width: float, depth: float):
    result = []
    for fam, form in forms:
        rows = (a for a in engine.TIERS.get((fam, form), ())
                if a.get("reviewed") is True and a.get("public_url"))
        for a in sorted(rows, key=lambda a: (a["bbox"]["size"][0]*a["bbox"]["size"][1], a["id"])):
            w, d, _ = a["bbox"]["size"]
            if w <= .85*width and d <= .85*depth:
                result.append(a)
    return result[:3]


def _zone_anchors(zones: tuple[str, ...], strategy: str, role: str, primary: bool):
    if primary and role in ("dining_table", "tea_table"):
        order = ("center", "corner_nw", "corner_ne", "corner_sw", "corner_se")
    elif strategy == "balanced":
        order = ("corner_nw", "corner_ne", "corner_sw", "corner_se", "center")
    elif strategy == "perimeter":
        order = ("corner_sw", "corner_se", "corner_nw", "corner_ne", "center")
    else:
        order = ("corner_ne", "corner_nw", "corner_se", "corner_sw", "center")
    if primary and role in ("sofa", "bed", "child_bed"):
        order = ("corner_nw", "corner_sw", "corner_ne", "center") if strategy == "balanced" else order
    return [{"zone": zone, "at": at} for at in order for zone in zones[:2]]


def _anchors(strategy: str, role: str, layout: dict, items: list, primary: bool):
    zones = tuple(z["id"] for z in layout["zones"])
    if (layout.get("parameters") or {}).get("zone_plan")=="living_dining":
        if role in ("dining_table","dining_chair"):
            zones=("zone_02",)
        else:
            zones=("zone_01",)
    walls = tuple(w["id"] for w in layout["walls"])
    anchors = []
    # Hosts get priority for place-dependent assets; free-standing decor never
    # enters this branch unless the reviewed manifest says it is on a surface.
    host = items[0]["id"] if items else None
    work_surface = next((item["id"] for item in items
                         if item.get("family") in ("desk","children_desk")),None)
    if role=="work_chair" and work_surface:
        anchors.extend({"relative_to":work_surface,"side":side,"distance_cm":distance}
                       for side,distance in (("front",8),("front",15),("front",25),
                                             ("back",8),("left",8),("right",8)))
    if role=="reading_lamp" and work_surface:
        anchors.extend({"relative_to":work_surface,"side":side,"distance_cm":distance}
                       for side,distance in (("left",10),("right",10),("back",10)))
    if role=="dining_table" and (layout.get("parameters") or {}).get("zone_plan")=="living_dining":
        anchors.insert(0,{"zone":"zone_02","at":"center"})
    if role == "tea_set" and host:
        anchors.append({"on": host, "at": "center"})
    if role in ("coffee_table", "nightstand", "chair") and host:
        sides = ("front", "right", "left", "back") if role != "nightstand" else ("right", "left", "back")
        anchors.extend({"relative_to": host, "side": side, "distance_cm": 22}
                       for side in sides)
    if strategy == "opposite":
        anchors.extend(_zone_anchors(zones, strategy, role, primary))
    if walls and role in ("wardrobe", "sideboard", "tea_storage", "bookcase",
                         "drawers", "organizer", "plant", "toy_storage"):
        for wall in ((walls[0], walls[2] if len(walls)>2 else walls[-1])
                     if strategy != "perimeter" else
                     (walls[2] if len(walls)>2 else walls[0], walls[0])):
            anchors.extend({"wall": wall, "along": at, "gap_cm": 12}
                           for at in ("start", "end", "center"))
    anchors.extend(_zone_anchors(zones, strategy, role, primary))
    if strategy != "opposite" and walls and primary and role not in ("dining_table", "tea_table"):
        anchors.extend({"wall": w, "along": "center", "gap_cm": 10} for w in walls[:4])
    # Dedupe with stable ordering. Keep the trials bounded.
    seen = set()
    result = []
    for a in anchors:
        key = repr(sorted(a.items()))
        if key not in seen:
            result.append(a)
            seen.add(key)
    return result


def _compile(space: dict, items: list, request: str, *, people: int | None = None):
    intent = {"notes": request}
    if people:
        intent.update({"activity": "dining", "people": people})
    return engine.compile_scene({
        "version": "1.0", "id": "scene_autolayout",
        "space": space, "items": items, "intent": intent,
    })


def _valid(space: dict, items: list, request: str, *, people=None):
    try:
        compiled = _compile(space, items, request, people=people)
    except (engine.CloudError, ValueError, KeyError, TypeError):
        return None
    return compiled if compiled["validation"].get("ok") else None


def _try_add(space, request, items, role, assets, strategy, layout, attempts, *, primary=False):
    # A small number of tested placements per piece, not raw XYZ positioning.
    for asset in assets:
        for anchor in _anchors(strategy, role, layout, items, primary):
            if attempts[0] >= MAX_TRIALS:
                return None
            attempts[0] += 1
            proposed = {"id": role, "family": asset["family"], "form": asset["form"],
                        "params": copy.deepcopy(asset["params"]), "place": anchor}
            trial = items + [proposed]
            compiled = _valid(space, trial, request)
            if compiled is not None:
                return proposed
    return None


def _score(items: list, compiled: dict, recipe: str, space: dict) -> float:
    # Verified functional coverage dominates all composition preferences.
    roles = {i["id"] for i in items}
    required = {r for r, _, needed in RECIPES[recipe] if needed}
    completion = len(roles & required) / max(1, len(required))
    score = completion*150 + len(items)*12
    # Reviewed forms have different uses. Preserve the room-specific preferred
    # model where it fits, rather than replacing a toy bin with a generic cube
    # merely because the latter is smaller.
    for item in items:
        role = item["id"].rsplit("_", 1)[0] if item["id"].rsplit("_", 1)[-1].isdigit() else item["id"]
        recipe_row = next((r for r in RECIPES[recipe] if r[0] == role), None)
        if recipe_row and (item["family"], item["form"]) == recipe_row[1][0]:
            score += 3
    # Prefer room perimeter furnishing over blocking the middle for bedrooms.
    outline = compiled["layout"]["outline_cm"]
    cx = (min(x for x,_ in outline)+max(x for x,_ in outline))/2
    cy = (min(y for _,y in outline)+max(y for _,y in outline))/2
    width = max(x for x,_ in outline)-min(x for x,_ in outline)
    depth = max(y for _,y in outline)-min(y for _,y in outline)
    center_free = 0
    for obj in compiled["solution"]["items"]:
        if obj["id"] in ("dining_table", "tea_table", "coffee_table"):
            continue
        px, py, _ = obj["position_cm"]
        relative = math.hypot((px-cx)/max(width,1), (py-cy)/max(depth,1))
        center_free += min(relative, .7)
    score += center_free*4
    score -= len(compiled["validation"].get("warnings", []))*3
    return round(score, 4)


def _seat_items(space, request, base, role, approved, count, attempts, *, max_count=8):
    if not 1 <= count <= max_count:
        return None
    anchor_table=next((item["id"] for item in reversed(base)
                       if item["id"] in ("dining_table","tea_table")),base[0]["id"])
    for asset in approved:
        if attempts[0] >= MAX_TRIALS:
            return None
        proposed = [{
            "id": role+"_"+str(i+1),
            "family": asset["family"], "form": asset["form"],
            "params": copy.deepcopy(asset["params"]),
            "place": {"around": anchor_table, "count": count, "index": i, "distance_cm": 12},
        } for i in range(count)]
        attempts[0] += 1
        if _valid(space, base+proposed, request, people=count):
            return proposed
    return None


def plan(request: str, space: dict, brief: dict | None = None,
         *, required_check=None, requested_seats: int | None = None) -> dict:
    """Return verified best candidate and honest diagnostics; no DB operations.

    If no complete set of mandatory room functions fits, return a typed
    needs_input result. Never delete requested seating/furniture to fake success.
    """
    kind = classify(request, space, brief)
    if kind not in RECIPES:
        return {"ok": False, "reason": "room_recipe_unavailable", "candidates_checked": 0}
    layout = engine.make_space(space)
    xs = [p[0] for p in layout["outline_cm"]]
    ys = [p[1] for p in layout["outline_cm"]]
    width, depth = max(xs)-min(xs), max(ys)-min(ys)
    recipe = RECIPES[kind]
    available = {role: _assets(forms, width, depth) for role, forms, required in recipe}
    missing_assets = [role for role, _, required in recipe if required and not available[role]]
    if missing_assets:
        return {"ok": False, "reason": "required_furniture_unavailable",
                "recipe": kind, "missing_roles": missing_assets,
                "available_roles": [role for role,_,_ in recipe if available[role]],
                "candidates_checked": 0}
    people = None
    if kind in ("dining", "tea_room","living_dining"):
        people = (brief or {}).get("capacity") or requested_seats or 2
        if type(people) is not int or people > 8 or people < 1:
            return {"ok": False, "reason": "required_seating_unavailable",
                    "candidates_checked": 0}
    candidates, total_checked = [], 0
    unmet_required = False
    unmet_labels=set()
    for strategy in STRATEGIES:
        attempted = [0]
        strategy_count = 0
        # Multiple genuinely different candidate anchors, assets and styles.
        # Compact dining zones need a central table for valid all-around seating.
        first_role, _, _ = recipe[0]
        first_assets = available[first_role]
        primary_anchors = _anchors(strategy, first_role, layout, [], True)
        for starter in first_assets[:2]:
            for initial in primary_anchors[:5]:
                if attempted[0] >= MAX_TRIALS:
                    break
                attempted[0] += 1
                first = [{"id": first_role, "family": starter["family"],
                          "form": starter["form"], "params": copy.deepcopy(starter["params"]),
                          "place": initial}]
                if not _valid(space, first, request):
                    continue
                rows = first[:]
                failed = []
                for role, forms, required in recipe[1:]:
                    if attempted[0] >= MAX_TRIALS:
                        if required: failed.append(role)
                        break
                    if role in ("dining_chair", "tea_chair"):
                        added = _seat_items(space, request, rows, role, available[role],
                                            people, attempted)
                        if added:
                            rows.extend(added)
                        elif required:
                            failed.append(role)
                    else:
                        added = _try_add(space, request, rows, role, available[role], strategy,
                                         layout, attempted)
                        if added:
                            rows.append(added)
                        elif required:
                            failed.append(role)
                    if failed:
                        break
                if failed:
                    continue
                compiled = _valid(space, rows, request, people=people)
                if compiled is None:
                    continue
                if required_check is not None:
                    missing=required_check(rows)
                    if missing:
                        unmet_required = True
                        unmet_labels.update(missing)
                        continue
                candidates.append((rows, compiled, _score(rows, compiled, kind, space), strategy))
                strategy_count += 1
                # Keep runtime bounded; different first orientations and
                # strategies are more informative than thousands of variants.
                if strategy_count >= 4:
                    break
            if strategy_count >= 4 or attempted[0] >= MAX_TRIALS:
                break
        total_checked += attempted[0]
    if not candidates:
        return {"ok": False,
                "reason": "required_furniture_not_placed" if unmet_required else
                ("requested_seating_not_feasible" if people else "required_layout_not_feasible"),
                "candidates_checked": total_checked,
                "unmet_requirements":sorted(unmet_labels)}
    candidates.sort(key=lambda row: (-row[2], row[3], repr(row[0])))
    chosen = candidates[0]
    best_by_strategy = {}
    for rows, _, score, strategy in candidates:
        best_by_strategy.setdefault(strategy, {"strategy": strategy,
                        "score": score, "item_count": len(rows)})
    return {"ok": True, "items": chosen[0], "compiled": chosen[1],
            "strategy": chosen[3], "score": chosen[2],
            "alternatives": list(best_by_strategy.values()),
            "valid_candidates": len(candidates), "candidates_checked": total_checked,
            "recipe": kind}
