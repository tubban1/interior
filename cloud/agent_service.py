"""Interior agent-first v2 public DTOs and deterministic design preparation.

No provider LLM dependency: the calling Agent interprets a user prompt. The
server validates structured intent, space geometry and approved asset IDs.
Raw catalogue/index, solver internals and asset production code stay private.
"""
from __future__ import annotations

import copy
import re
import uuid

import engine
import design_requirements
import item_appearance
import parameter_system
import layout_planner
import room_styling

GOALS = {"new_design", "existing_space"}
REQUEST_LIMIT = 3000
MAX_MEDIA = 4
MAX_OPERATIONS = 8
_STATUSES = {"ready", "needs_input"}

def _valid_request(value: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= REQUEST_LIMIT:
        raise engine.CloudError("INVALID_REQUEST", "Design description must be 1–3000 characters")
    return value.strip()

def _safe_goal(value: str) -> str:
    if value not in GOALS:
        raise engine.CloudError("INVALID_GOAL", "Choose new_design or existing_space; use refine_design for existing designs")
    return value

def _format_text(value, max_len=180):
    return str(value or "").strip()[:max_len]

def capabilities() -> dict:
    published = sum(
        bool(a.get("public_url")) and a.get("reviewed") is True
        for a in engine.MANIFEST.get("assets", [])
    )
    return {
        "ok": True,
        "version": "agent-first-v2-preview",
        "mcp_endpoint": "/mcp",
        "tools": ["get_capabilities", "create_design", "get_design", "refine_design",
                  "add_furniture", "remove_furniture", "undo_design", "delete_design",
                  "get_scene"],
        "design_prompts": ["design_room_concepts", "review_design_quality",
                           "extract_reference_design_brief", "edit_model_parameters"],
        "design_recipe_examples": ["children_bedroom", "tea_room", "living", "bedroom", "study",
                                  "convenience_cafe", "convenience_store", "bakery_cafe"],
        "automatic_layout": {"mode": "verified_multi_candidate",
                             "strategies": 3, "max_trials_per_strategy": 85,
                             "requires_published_assets": True,
                             "honors_exact_items": True},
        "input_modes": ["text", "measured_dimensions_cm", "structured_space",
                        "agent_extracted_image_observations"],
        "supported_room_types": ["living","dining","bedroom","multi_use"],
        "commercial_design": {
            "recognized_uses": ["convenience_cafe","convenience_store","bakery_cafe"],
            "catalog_gap_policy": "needs_input: no fallback to generic multi_use",
            "photo_upload_bridge": False,
            "reference_image_handled_by": "calling_agent",
        },
        "parameter_system": parameter_system.capability_summary(),
        "item_appearance": {
            "mode": "per_design_verified_material_override",
            "editable_models": [
                {"family": f, "form": form, "channel": "upholstery_color"}
                for f, form in sorted(item_appearance.UPHOLSTERY_PROFILES)
            ],
            "color_format": "#RRGGBB",
            "named_colors": item_appearance.COLORS,
            "baked_geometry_required": True,
            "source_glb_unchanged": True,
            "general_material_colors": "appearance.material_colors",
            "visual_only": True,
        },
        "natural_language_edits": ["add approved furniture","resize to approved tier",
                                   "room colour palette", "procedural child-themed accent wall",
                                   "remove wall decoration", "remove furniture","undo",
                                   "resume saved design","recolour sofa upholstery",
                                   "recolour verified armchair cushions"],
        "interactive_editing": {
            "surface": "embedded_mcp_app_card",
            "views": ["floor_preview", "axonometric_preview"],
            "actions": ["select", "drag", "rotate_quarter_turn", "cancel", "save"],
            "save_via": "refine_design with owner key and expected_revision",
            "host_tool_input_required": True,
            "external_glb_viewer_read_only": True,
        },
        "room_refinements": {
            "operations": ["set_finishes", "set_wall_theme"],
            "wall_themes": sorted(room_styling.THEMES),
            "dark_palette": "dark_children",
            "wall_mural": "generated geometry on an existing opening-free wall",
            "furniture_recolouring": "audited opaque material slots of all approved published GLBs",
            "surface_material_textures": False,
        },
        "style_note": "Limited surface palettes: Scandinavian, industrial, minimalist, neutral. Furniture styles depend on reviewed catalog variants.",
        "photo_upload_available": False,
        "catalog": {"published_approved_assets": published, "furniture_ready": published > 0,
                    "form_discovery": "interior://catalog/search/{query}",
                    "note": "Use bounded catalog discovery, not a full Form list"},
        "notes": "The calling Agent may read a reference image and pass its factual "
                 "observations as a structured brief; the server cannot ingest raw "
                 "image bytes/media_refs. Missing commercial fixtures block a final "
                 "design instead of being silently substituted by a home-office kit. "
                 "No unreviewed GLBs are published."
    }

def compact_capabilities() -> dict:
    """P0 model-friendly startup envelope; no O(number of Forms) arrays."""
    from catalog_discovery import inventory
    summary=parameter_system.capability_summary()
    return {
        "ok":True,
        "version":"parameter-platform-p0-v1",
        "tools":["get_capabilities","create_design","get_design","refine_design",
                 "add_furniture","remove_furniture","undo_design","delete_design","get_scene"],
        "room_types":["living","dining","bedroom","multi_use"],
        "automatic_layout":{"mode":"verified_multi_candidate","requires_published_assets":True},
        "design":"Intent or measured cm; never invent dimensions",
        "catalog":{"categories":inventory()["category_count"],
                   "family_candidates":len(inventory()["families"]),
                   "native_forms":summary["source_registered_forms"],
                   "published_assets":summary["published_glb_tiers"]},
        "parameter_system":{
            "source_registered_forms":summary["source_registered_forms"],
            "native_source_parameters":summary["native_source_parameters"],
            "published_material_assets_audited":summary["published_material_assets_audited"],
            "material_channels_verified":summary["material_channels_verified"],
            "geometry":"Approved GLB tiers only; else needs_generation",
            "material_colors":"Audited opaque channels, #RRGGBB"},
        "discovery":{
            "search":"interior://catalog/search/{query}",
            "family":"interior://catalog/family/{family}/{offset}",
            "form":"interior://catalog/form/{family}/{form}",
            "http":"/api/catalog/search?q={query}&offset=0",
            "tool_only":"create_design(goal=catalog_search, request=query | family:<id> | form:<family>/<form>, brief={offset:0,limit:8})"},
        "workflow":"create_design; add_furniture=add; refine_design=edit; get_scene=finish",
        "secret":"Keep design_key private. For safe retry use brief.retry_token (32+ random base64url); repeat unchanged input.",
    }


# Deterministic initial retrieval stays SERVER-SIDE. Agents never need the
# full private asset manifest or its scoring rules. Selection is intentionally
# conservative until a reviewed, indexed catalog supports more styles/rooms.
STARTER_ROLES = {
    "dining": (
        ("dining_table", (("table", "drop_leaf"), ("table", "rect"), ("table", "round"))),
        ("dining_chair", (("chair", "dining_wood"), ("chair", "dining_upholstered"))),
    ),
    "living": (
        ("sofa", (("sofa", "three_seat"), ("sofa", "two_seat"), ("sofa", "L_corner"))),
        ("coffee_table", (("coffee_table", "round"), ("coffee_table", "rect"))),
    ),
    "bedroom": (
        ("bed", (("bed", "platform"), ("bed", "box"))),
        ("nightstand", (("cabinet", "nightstand"),)),
    ),
}


def _infer_room(request: str, space: dict) -> str | None:
    value = str(space.get("room_function") or "").lower()
    hint = request.lower()
    if any(t in hint for t in ("tea room", "teahouse", "\u8336\u5ba4", "\u8336\u623f", "\u8336\u7a7a\u95f4")):
        return "dining"
    if any(t in hint for t in ("dining", "eat", "餐", "饭")):
        return "dining"
    if any(t in hint for t in ("bedroom", "sleep", "卧室", "睡")):
        return "bedroom"
    if any(t in hint for t in ("living", "sofa", "客厅", "沙发")):
        return "living"
    if value in STARTER_ROLES:
        return value
    return None


def _available_asset(options: tuple, *, room_width: float, room_depth: float):
    matches = []
    for family, form in options:
        for asset in engine.TIERS.get((family, form), ()):
            if asset.get("reviewed") is not True or not asset.get("public_url"):
                continue
            w, d, _ = asset["bbox"]["size"]
            if w > room_width * .85 or d > room_depth * .85:
                continue
            matches.append((w*d, family, form, asset["id"], asset))
    # Pick a typical size from those which actually fit, rather than always
    # the smallest tier. This enables the user to resize either direction.
    matches.sort(key=lambda x: (x[0], x[3]))
    return matches[len(matches)//2][-1] if matches else None


def _requested_diners(request: str) -> int | None:
    text=request.lower()
    for pattern, n in (
        (r"(?<![0-9])4\s*(people|persons|guests|seats|diners)", 4),
        (r"\bfour\s*(people|persons|guests|seats|diners)", 4),
        (r"四人|四个(人|座)|4人|四座", 4),
        (r"(?<![0-9])2\s*(people|persons|guests|seats|diners)", 2),
        (r"\btwo\s*(people|persons|guests|seats|diners)", 2),
        (r"两人|二人|两座|2人", 2),
    ):
        if re.search(pattern,text):
            return n
    return None


def measured_rectangle_in_text(text: str) -> tuple[float, float] | None:
    """Accept only an explicit dimension pair WITH written length units.

    Never turn an unlabelled 5x4 into metres; ignore unrelated numbers and
    never estimate real dimensions from photos.
    """
    pair = r"(?:x|×|\*)"
    number = r"(\d+(?:\.\d+)?)"
    unit = r"(cm|厘米|米|m)"
    patterns = (
        rf"{number}\s*{unit}\s*{pair}\s*{number}\s*{unit}",
        rf"{number}\s*{pair}\s*{number}\s*{unit}",
    )
    for i, pattern in enumerate(patterns):
        match = re.search(pattern, text, flags=re.I)
        if not match:
            continue
        if i == 0:
            first,u1,second,u2=match.groups()
        else:
            first,second,u1=match.groups()
            u2=u1
        def as_cm(v,u):
            return round(float(v) * (100 if u.lower() in ("m","米") else 1),4)
        return as_cm(first,u1),as_cm(second,u2)
    return None


def compact_room(request: str, *, width_cm: float | None,
                 depth_cm: float | None, room_function: str | None = None,
                 ceiling_height_cm: float | None = None) -> tuple[dict | None, list[str]]:
    """Turn measured compact MCP arguments into a safe, explicit basic room.

    No doorway/window is inferred. Default finishes, lighting direction and
    ceiling are only provisional visual assumptions, never actual survey data.
    """
    _valid_request(request)
    derived_from_text = False
    if width_cm is None and depth_cm is None:
        dimensions=measured_rectangle_in_text(request)
        if dimensions is not None:
            width_cm,depth_cm=dimensions
            derived_from_text=True
    if width_cm is None and depth_cm is None and room_function is None and ceiling_height_cm is None:
        return None, []
    if width_cm is None or depth_cm is None:
        raise engine.CloudError("ROOM_DIMENSIONS_REQUIRED",
                                "Supply both measured width_cm and depth_cm; do not guess dimensions")
    for label, value, minimum, maximum in (
        ("width_cm", width_cm, 120, 2000),
        ("depth_cm", depth_cm, 100, 2000),
    ):
        if type(value) not in (int, float) or not minimum <= value <= maximum:
            raise engine.CloudError("INVALID_DIMENSIONS",
                                    f"{label} must be measured centimetres between {minimum} and {maximum}")
    room_type = room_function or _infer_room(request, {})
    if room_type not in ("dining", "living", "bedroom", "multi_use"):
        raise engine.CloudError("INVALID_ROOM_FUNCTION",
                                "Choose dining, living, bedroom or multi_use")
    if ceiling_height_cm is not None and (
        type(ceiling_height_cm) not in (int, float) or
        not 120 <= ceiling_height_cm <= 700
    ):
        raise engine.CloudError("INVALID_CEILING_HEIGHT",
                                "ceiling_height_cm must be a measurement in centimetres")
    assumptions = [
        "Door and window locations are unknown; verify entrances, clearances and openings before installation.",
        "Floor/wall finishes and lighting are visual suggestions, not measured existing conditions.",
    ]
    if ceiling_height_cm is None:
        assumptions.append("Ceiling height 270 cm is provisional, not a measured value.")
    if derived_from_text:
        assumptions.append("Room footprint interpreted from the explicit dimension pair in the user's text; confirm width/depth orientation.")
    # These are design suggestions, not statements about measured surfaces.
    # Model styles remain limited by the QA-approved asset selection.
    style = "neutral"
    for name, words in (
        ("industrial", ("工业","industrial","loft")),
        ("scandinavian", ("北欧","scandinavian","nordic")),
        ("minimalist", ("极简","minimalist","minimal")),
    ):
        if any(word in request.lower() for word in words):
            style = name
            break
    finishes = {
        "neutral": (("oak","#C99B68"),("paint","#F3EDE2"),("plaster","#F5F0E7")),
        "industrial": (("concrete","#999B9A"),("paint","#CFCFCB"),("concrete","#E2E3DF")),
        "scandinavian": (("oak","#E3C9A4"),("paint","#F7F2E8"),("plaster","#FAF7EF")),
        "minimalist": (("concrete","#D4D0C8"),("paint","#F8F8F6"),("plaster","#F6F6F4")),
    }[style]
    assumptions.append(
        "Visual style "+style+" applies to suggested room surfaces; furniture matching remains limited by approved GLB variants.")
    dual_function=bool(re.search(design_requirements.MULTI_ZONE_RE,request.casefold()))
    if dual_function and room_type=="multi_use":
        assumptions.append("Living and dining zones are virtual design regions; no partition, door, window or walking-clearance survey was inferred.")
    room = {
        "id": "room_main",
        "shell": {"type": "rect", "width": width_cm, "depth": depth_cm},
        "ceiling": {"type": "flat", "height_cm": ceiling_height_cm if ceiling_height_cm is not None else 270},
        "openings": [],
        "features": [],
        "surfaces": {
            "floor": {"material": finishes[0][0], "color": finishes[0][1]},
            "wall": {"material": finishes[1][0], "color": finishes[1][1]},
            "ceiling": {"material": finishes[2][0], "color": finishes[2][1]},
        },
        "context": {"orientation": "north", "time": "day"},
        "room_function": room_type,
    }
    if dual_function and room_type=="multi_use":
        room["zone_plan"]="living_dining"
    return room, assumptions


def select_starter_items(request: str, space: dict, brief: dict | None = None) -> list[dict]:
    """Return the best fully validated room layout (legacy internal helper)."""
    result = layout_planner.plan(request, space, brief)
    return result["items"] if result["ok"] else []


# Semantic furniture intents belong in the service, not the Agent's private
# knowledge of catalog IDs, tiers, Blender internals or world coordinates.
FURNITURE_REQUESTS = (
    # The two real seven-gate published forms, before generic table/bed words.
    (("吧台桌", "吧台台面", "bar table", "bar-height table"),
     (("bar_table", "rect"),)),
    (("床头板", "床头靠背", "headboard", "bed headboard"),
     (("headboard", "freestanding"),)),
    (("落地灯", "floor lamp", "floor light", "floor standing lamp"),
     (("lamp", "floor_tripod"), ("lamp", "floor_arc"))),
    (("台灯", "table lamp", "desk lamp"),
     (("lamp", "table_ceramic"),)),
    (("吊灯", "pendant", "ceiling lamp"),
     (("lamp", "pendant_dome"), ("lamp", "pendant_globe"))),
    (("灯", "lamp", "lighting", "light fixture"),
     (("lamp", "floor_tripod"), ("lamp", "floor_arc"), ("lamp", "pendant_dome"))),
    (("地毯", "rug", "carpet"),
     (("rug", "rect"), ("rug", "round"))),
    (("绿植", "植物", "plant", "盆栽"),
     (("plant", "floor_pot"), ("plant", "tabletop"))),
    (("花束", "鲜花", "flowers", "flower bouquet"),
     (("flowers", "bouquet_in_vase"),)),
    (("花瓶", "vase"),
     (("vase", "cylinder"), ("vase", "bottle"))),
    (("茶几", "coffee table"),
     (("coffee_table", "round"), ("coffee_table", "rect"))),
    (("边桌", "side table"),
     (("side_table", "round_pedestal"), ("side_table", "c_shape"))),
    (("餐桌", "dining table"),
     (("table", "drop_leaf"), ("table", "round"))),
    (("桌", "table"),
     (("table", "rect"), ("table", "round"))),
    (("椅", "chair", "seat"),
     (("chair", "dining_wood"), ("chair", "upholstered"))),
    (("沙发", "sofa", "couch"),
     (("sofa", "two_seat"), ("sofa", "three_seat"))),
    (("床头柜", "nightstand", "bedside table"),
     (("cabinet", "nightstand"),)),
    (("床", "bed"),
     (("bed", "platform"),)),
    (("柜", "cabinet", "storage"),
     (("cabinet", "sideboard"),)),
)


def _requested_asset_forms(instruction: str):
    text = instruction.lower()
    # The object AFTER "add" is the target; objects before it are context
    # (e.g. "near tea table add a wooden chair"). For single-object add,
    # prefer the first named noun after the verb, not the first matching
    # family in a static priority table.
    action=re.search(r"增加|添加|添置|再加|放一|放置|加一|add\b|place\b",text)
    target=text[action.end():] if action else text
    first_clause=re.split(r"[,，。.;；]|\b(?:then|and then)\b",target,maxsplit=1)[0]
    matches=[]
    for index,(terms,options) in enumerate(FURNITURE_REQUESTS):
        for term in terms:
            pos=first_clause.find(term)
            if pos>=0:
                matches.append((pos,-len(term),index,options))
    if matches:
        chosen=min(matches)
        options=chosen[3]
        wooden_chair = ("chair", "dining_wood")
        if wooden_chair in options and (
            re.search(r"\b(?:(?:solid[- ]wood|wooden|wood)\s+(?:dining\s+)?chair|dining_wood)\b",
                      first_clause)
            or any(phrase in first_clause for phrase in ("木椅", "木餐椅"))
        ):
            return (wooden_chair,)
        return options
    for terms, options in FURNITURE_REQUESTS:
        if any(term in text for term in terms):
            return options
    raise engine.CloudError("FURNITURE_TYPE_REQUIRED",
                            "Describe the furniture type (for example, floor lamp, chair or plant)")


def is_add_furniture_intent(instruction: str) -> bool:
    """Detect an explicit new-furniture request for safe tool redirection.

    This does not change a draft or choose an asset. It distinguishes an
    accidental refine_design call from a valid appearance or layout edit.
    """
    if not isinstance(instruction, str):
        return False
    text=instruction.casefold()
    action=re.search(r"增加|添加|添置|再加|加一|加上|放一|放置|\badd\b|\bplace\b|\binsert\b",text)
    if not action:
        return False
    after=re.split(r"[,，。;；]|\b(?:then|and then)\b",text[action.end():],maxsplit=1)[0]
    return any(term in after for terms,_ in FURNITURE_REQUESTS for term in terms)


def select_added_furniture(row: dict, instruction: str) -> dict:
    """Resolve one private published asset and a safe relation in bounded work.

    Never move existing objects, and never expose the private directory,
    generator internals or rejected asset IDs to the calling Agent.
    """
    instruction=_valid_request(instruction)
    if re.search(r"(?:增加|添加|加上|add)\s*(?:两|二|2|三|3|四|4|two|three|four).{0,12}(?:椅|chair)",instruction,re.I):
        raise engine.CloudError("FURNITURE_QUANTITY_REQUIRED",
                                "add_furniture adds exactly one item; use two separate versioned calls or explicit structured operations")
    options = _requested_asset_forms(instruction)
    src = row.get("data") or {}
    if not isinstance(src.get("items"), list):
        raise engine.CloudError("INVALID_SCENE", "Original room data is unavailable")
    approved = []
    for family, form in options:
        approved.extend(a for a in engine.TIERS.get((family, form), ())
                        if a.get("reviewed") is True and a.get("public_url"))
    if not approved:
        raise engine.CloudError("FURNITURE_NOT_READY",
                                "No approved, published version of that furniture type is available yet")
    approved.sort(key=lambda a: (a["bbox"]["size"][0]*a["bbox"]["size"][1], a["id"]))
    ids = {i["id"] for i in src["items"]}
    family = approved[0]["family"]
    number = 1
    while f"{family}_{number}" in ids:
        number += 1
    if number > 100:
        raise engine.CloudError("ITEM_LIMIT", "The room has too many matching furniture items")
    item_id = f"{family}_{number}"
    hosts = [i for i in src["items"] if i["family"] in
             ("sofa","table","coffee_table","bed","desk","side_table","cabinet")]
    zone_ids = [z["id"] for z in (row.get("layout") or {}).get("zones", [])]
    # For a floor lamp, try near a sofa first; for table lamps/decor prefer
    # an existing support surface; then use a safe corner relationship.
    proposals = []
    for a in approved:
        mount = a.get("metadata", {}).get("mount","floor")
        if mount == "host":
            proposals += [
                (a,{"on": i["id"],"at":"center"}) for i in hosts
            ]
        if mount == "wall":
            proposals += [(a,{"wall": "wall_A","along":"center","gap_cm":8})]
        if mount != "host":
            for i in hosts:
                if a["family"] not in ("rug",):
                    for side in ("right","left","front","back"):
                        proposals.append((a,{"relative_to":i["id"],
                                             "side":side,"distance_cm":25}))
            for zone in zone_ids[:2]:
                for at in ("corner_ne","corner_nw","corner_se","corner_sw","wall_side"):
                    proposals.append((a,{"zone":zone,"at":at}))
    # A hard upper bound protects user latency and internal catalog privacy.
    for a, placement in proposals[:90]:
        new_item = {
            "id": item_id, "family":a["family"],"form":a["form"],
            "params":copy.deepcopy(a["params"]), "place":placement,
        }
        test = copy.deepcopy(src)
        test["items"].append(new_item)
        try:
            compiled = engine.compile_scene(test)
        except (engine.CloudError, ValueError, KeyError):
            continue
        if not compiled.get("validation",{}).get("ok"):
            continue
        before = {i["id"]:i for i in (row.get("solution") or {}).get("items", [])}
        after = {i["id"]:i for i in (compiled.get("solution") or {}).get("items", [])}
        if any(
            key not in after or
            any(before[key].get(field)!=after[key].get(field)
                for field in ("position_cm","rotation_deg","params"))
            for key in before
        ):
            continue
        return new_item
    raise engine.CloudError("FURNITURE_NO_FIT",
                            "No safe placement was found; choose another item or adjust the room layout")


# The calling Agent, not Interior, understands user-uploaded pictures. It may
# supply concise extracted design evidence; never a raw image, URL or guessed
# measurement represented as verified.
_BRIEF_KEYS = {
    "purpose", "style", "mood", "palette", "capacity", "must_have",
    "avoid", "evidence_summary", "measurement_status",
    "space_type", "functional_zones", "reference_observations",
    "uncertainties", "reference_kind",
}


def normalized_brief(brief: dict | None) -> dict:
    if brief is None:
        return {}
    if not isinstance(brief, dict) or set(brief) - _BRIEF_KEYS:
        raise engine.CloudError("INVALID_DESIGN_BRIEF",
                                "Provide only supported design-brief fields")
    result = {}
    for key, value in brief.items():
        if key in ("must_have", "avoid", "palette", "functional_zones",
                   "reference_observations", "uncertainties"):
            if not isinstance(value, list) or len(value) > 12 or any(
                not isinstance(x, str) or not 1 <= len(x.strip()) <= 80
                for x in value
            ):
                raise engine.CloudError("INVALID_DESIGN_BRIEF", "Invalid design list: " + key)
            result[key] = [x.strip() for x in value]
        elif key == "capacity":
            if type(value) is not int or not 1 <= value <= 30:
                raise engine.CloudError("INVALID_DESIGN_BRIEF", "capacity must be 1?30")
            result[key] = value
        elif key == "space_type":
            if value not in (set(layout_planner.RECIPES) | {"living", "dining", "bedroom", "multi_use"}):
                raise engine.CloudError("INVALID_DESIGN_BRIEF", "Unknown room use")
            result[key] = value
        elif key == "reference_kind":
            if value not in ("chat_image_observation", "text", "floorplan"):
                raise engine.CloudError("INVALID_DESIGN_BRIEF", "Invalid reference type")
            result[key] = value
        elif key == "measurement_status":
            if value not in ("verified", "estimated", "unknown"):
                raise engine.CloudError("INVALID_DESIGN_BRIEF",
                                        "measurement_status must be verified, estimated or unknown")
            result[key] = value
        elif not isinstance(value, str) or not 1 <= len(value.strip()) <= 400:
            raise engine.CloudError("INVALID_DESIGN_BRIEF", "Invalid brief field: " + key)
        else:
            result[key] = value.strip()
    return result


_REQUIRED_ROLES = (
    (("饮料冷柜", "冷藏饮料柜", "饮料冰柜", "drink cooler", "beverage cooler",
      "refrigerated drinks", "glass-door fridge", "玻璃门冷柜"), {"beverage_cooler", "display_fridge"}),
    (("烘焙展示柜", "面包展示柜", "玻璃烘焙柜", "bakery display", "pastry display",
      "glass bakery case"), {"bakery_display"}),
    (("收银台", "收银柜", "收银机", "收银区域", "checkout counter", "checkout register", "pos terminal"),
     {"checkout_counter"}),
    (("零售货架", "商品货架", "便利店货架", "retail shelves", "store shelving", "shelf racks"),
     {"utility_shelf", "retail_shelf", "gondola_shelf"}),
    (("咖啡吧台", "轻食吧台", "吧台", "coffee counter", "service counter"),
     {"bar_table", "coffee_counter"}),
    # More specific needs must precede generic 'bed' and 'storage' matching.
    (("儿童床", "child bed", "children's bed", "kids bed"), {"child_bed"}),
    (("床头柜", "nightstand", "bedside table"), {"cabinet", "bedside_table"}),
    (("学习桌", "儿童书桌", "可调节书桌", "书桌", "desk"),
     {"children_desk", "desk", "workbench_desk"}),
    (("衣柜", "wardrobe", "closet"), {"wardrobe"}),
    (("玩具收纳", "toy storage"), {"toy_storage", "storage_cube", "storage_organizer"}),
    (("床", "sleeping bed", "bed"), {"bed", "child_bed"}),
    (("\u8336\u684c", "tea table", "dining table"), {"table"}),
    (("\u5ea7\u4f4d", "\u5ea7\u6905", "\u8336\u6905", "chair", "seating", "seats"), {"chair", "armchair", "stool", "bench"}),
    (("\u6536\u7eb3", "storage", "sideboard", "cabinet"),
     {"cabinet", "shelf", "wardrobe", "toy_storage", "storage_cube",
      "storage_organizer", "chest_of_drawers"}),
    (("\u7eff\u690d", "\u76c6\u683d", "plant", "bonsai"), {"plant"}),
    (("\u706f", "lighting", "lamp", "warm light"), {"lamp"}),
    (("\u8336\u5177", "tea set", "tableware"), {"tableware"}),
)

def missing_requirements(brief: dict, items: list[dict],
                         request: str = "", layout: dict | None = None) -> list[str]:
    # Legacy explicit must-have labels are preserved for older designs, while
    # natural-language requirements are parsed from the stored original intent.
    legacy=[]
    families={i.get("family") for i in items}
    for label in brief.get("must_have", []):
        name=label.lower()
        roles=next((roles for words,roles in _REQUIRED_ROLES
                    if any(word in name for word in words)),None)
        if roles is None or not (families & roles):
            legacy.append(label)
    derived=design_requirements.unmet(request,None,items,layout)
    return list(dict.fromkeys([*legacy,*derived]))


def completion_state(items: list[dict], brief: dict | None = None,
                     request: str = "", layout: dict | None = None) -> str:
    if not items:
        return "room_shell_only"
    return "partially_furnished" if missing_requirements(
        brief or {},items,request,layout) else "furnished_scene"


def prepare_design(request: str, goal: str = "new_design", space: dict | None = None,
                   items: list[dict] | None = None, media_refs: list[str] | None = None,
                   allow_empty_room: bool = False, brief: dict | None = None):
    request = _valid_request(request)
    goal = _safe_goal(goal)
    prepared_brief = normalized_brief(brief)
    if media_refs:
        if not isinstance(media_refs, list) or len(media_refs) > MAX_MEDIA:
            raise engine.CloudError("INVALID_MEDIA", "No more than four media references")
        return {"ok": True, "status": "needs_input",
                "question": "Image ingestion is not enabled in this release. Please describe the room and provide measurements.",
                "reason": "media_upload_not_available"}
    if space is None:
        concept_type = layout_planner.classify(request, {}, prepared_brief)
        unavailable = []
        if concept_type in ("convenience_cafe", "convenience_store", "bakery_cafe"):
            unavailable = [role for role, forms, required in layout_planner.RECIPES[concept_type]
                           if required and not any(
                               a.get("reviewed") and a.get("public_url")
                               for family, form in forms
                               for a in engine.TIERS.get((family, form), ()))]
        return {"ok": True, "status": "concept",
                "saved": False, "completion": "concept_only",
                "summary": request,
                "brief": prepared_brief,
                "room_recipe": concept_type,
                "missing_roles": unavailable,
                "question": "For a measured layout, what are the room width and depth in centimetres?",
                "reason": "space_measurements_required",
                "required": ["room_width_cm", "room_depth_cm"],
                "guidance": "Concept first: discuss palette, room purpose and furniture needs without inventing surveyed dimensions. No 3D scene is persisted yet."}
    if not isinstance(space, dict):
        raise engine.CloudError("INVALID_SPACE", "Space must be a structured room object")
    auto_select = items is None and not allow_empty_room
    if auto_select:
        constraints=design_requirements.explicit_requirements(request,prepared_brief)
        if any(x["name"]=="multi_zone" for x in constraints):
            zones=engine.make_space(space).get("zones",[])
            if not (len(zones)>=2 and {"living","dining"} <=
                    {z.get("function") for z in zones}):
                return {"ok":True,"status":"needs_input","saved":False,
                        "completion":"awaiting_multizone_layout",
                        "reason":"required_functional_zones_unavailable",
                        "unmet_requirements":["独立客厅及餐区"],
                        "missing_roles":[x["label"] for x in constraints],
                        "question":"The current room geometry does not supply separate validated living and dining zones. Provide a supported zoned space; no single-zone room will be marked ready."}
    # Distinguish "Agent supplied exact furniture" from "please select
    # suitable furniture" (items=None). The user should never need to learn
    # internal model identifiers.
    planned = None
    if auto_select:
        planned = layout_planner.plan(
            request, space, prepared_brief,
            required_check=lambda rows: missing_requirements(
                prepared_brief,rows,request,engine.make_space(space)),
            requested_seats=_requested_diners(request))
        if not planned["ok"]:
            reason = planned["reason"]
            if reason == "required_furniture_unavailable":
                missing = planned.get("missing_roles", [])
                if "dining_chair" in missing or "tea_chair" in missing:
                    reason = "required_seating_unavailable"
                elif not capabilities()["catalog"]["published_approved_assets"]:
                    reason = "approved_furniture_unavailable"
            missing = planned.get("missing_roles", [])
            inferred=planned.get("unmet_requirements") or (
                [role["label"] for role in design_requirements.explicit_requirements(
                    request,prepared_brief)] if not missing else [])
            if reason == "required_furniture_unavailable":
                question = ("Required furniture roles are not yet QA-approved and "
                            "published. Changing room dimensions cannot produce "
                            "missing models; publish the missing roles or "
                            "explicitly revise the design requirements.")
            else:
                question = ("No validated layout fits the approved furniture, "
                            "room clearance and requested seating. Change room "
                            "dimensions or a requirement and retry.")
            return {"ok": True, "status": "needs_input", "reason": reason,
                    "question": question,
                    "missing_roles": missing,
                    "unmet_requirements": inferred or missing,
                    "available_roles": planned.get("available_roles", []),
                    "room_recipe": planned.get("recipe"),
                    "candidates_checked": planned.get("candidates_checked", 0),
                    "brief": prepared_brief, "saved": False,
                    "completion": "awaiting_approved_furniture"}
        items = planned["items"]
        unmet = missing_requirements(prepared_brief, items,request,engine.make_space(space))
        if unmet:
            return {"ok": True, "status": "needs_input",
                    "reason": "required_furniture_not_placed",
                    "question": "No validated arrangement fulfils every must-have furnishing.",
                    "unmet_requirements": unmet, "brief": prepared_brief,
                    "candidates_checked": planned["candidates_checked"]}
    elif items is None:
        items = []
    if not isinstance(items, list) or len(items) > engine.MAX_SCENE_ITEMS:
        raise engine.CloudError("INVALID_ITEMS", "Invalid furniture items list")
    if not items and not allow_empty_room:
        published = capabilities()["catalog"]["published_approved_assets"]
        return {
            "ok": True, "status": "needs_input",
            "reason": "approved_furniture_unavailable" if not published else "furniture_selection_required",
            "question": ("Approved furniture models are not yet published. An Agent can create "
                         "an empty measured room, but must set allow_empty_room=true explicitly."
                         if not published else
                         "Please select suitable approved furniture; set allow_empty_room=true "
                         "only if the user explicitly wants an empty room."),
            "approved_assets_count": published,
            "brief": prepared_brief,
            "saved": False, "completion": "awaiting_approved_furniture",
        }
    # The cloud compiler itself checks every selected asset against the
    # exact approved/published tier. No client-supplied GLB URL is accepted.
    content = {
        "version": "1.0",
        "id": "scene_" + uuid.uuid4().hex[:12],
        "space": copy.deepcopy(space),
        "items": copy.deepcopy(items),
        "intent": {"goal": goal, "notes": request, "brief": prepared_brief,
                   "allow_empty_room": bool(allow_empty_room)},
    }
    if space.get("zone_plan")=="living_dining":
        content["intent"]["assumptions"]=[
            "Functional living/dining regions are virtual planning zones, not surveyed walls, openings or a certified accessible circulation route."
        ]
    if planned:
        # Internal evidence only; public MCP output stays unchanged.
        content["intent"]["auto_layout"] = {
            "strategy": planned["strategy"],
            "recipe": planned["recipe"],
            "valid_candidates": planned["valid_candidates"],
            "candidates_checked": planned["candidates_checked"],
            "score": planned["score"],
            "alternatives": planned["alternatives"],
        }
    try:
        compiled = engine.compile_scene(content)
    except engine.CloudError as exc:
        if auto_select and _infer_room(request, space) == "dining" and (
            _requested_diners(request) or prepared_brief.get("capacity")
        ):
            return {"ok": True, "status": "needs_input",
                    "reason": "requested_seating_not_feasible",
                    "question": "The measured room cannot fit the requested dining seats with the available furniture and clearance. Try fewer seats, a larger room or a different layout."}
        # Never silently delete seating, lighting or storage to make a room
        # superficially valid. The Agent can choose alternate assets/layout.
        if not auto_select or len(content["items"]) <= 1:
            raise
        return {"ok": True, "status": "needs_input",
                "reason": "starter_layout_conflict",
                "question": "Selected furniture does not fit safely. Change the room plan, furniture tier or seating requirement.",
                "details": [{"code": exc.code}],
                "brief": prepared_brief}
    # Last-metre value gate: the final *compiled* geometry, not the
    # selected recipe names, must fulfill explicit user requirements.
    if not allow_empty_room:
        unmet=missing_requirements(prepared_brief,compiled["solution"]["items"],
                                   request,compiled["layout"])
        if unmet:
            return {"ok":True,"status":"needs_input","saved":False,
                    "completion":"awaiting_approved_furniture",
                    "reason":"user_requirements_not_satisfied",
                    "unmet_requirements":unmet,
                    "question":"Requested furniture or functional zones are missing from the verified design. Change requirements or provide a more explicit layout; nothing was saved."}
    if not compiled.get("validation", {}).get("ok", False):
        return {"ok": False, "status": "needs_input",
                "reason": "invalid_layout",
                "errors": (compiled.get("validation") or {}).get("errors", [])[:5]}
    return {"ok": True, "status": "ready", "data": content, "compiled": compiled,
            "summary": "Space constraints validated; " + str(len(items)) +
                       " published furniture items selected."}

def _row_unmet(row: dict) -> list[str]:
    intent=(row.get("data") or {}).get("intent") or {}
    items=(row.get("solution") or {}).get("items") or []
    if (intent.get("allow_empty_room") and not items) or (
            not items and not intent.get("auto_layout")):
        return []
    return missing_requirements(intent.get("brief") or {},items,
                                intent.get("notes") or "",row.get("layout") or {})


def render_projection(row: dict) -> dict:
    """Only fields required for viewer, never full DB row or internal manifest."""
    layout = row.get("layout") or {}
    solution = row.get("solution") or {}
    permitted_layout = {
        "outline_cm": copy.deepcopy(layout.get("outline_cm", [])),
        "walls": copy.deepcopy(layout.get("walls", [])),
        "parameters": {
            "ceiling": copy.deepcopy((layout.get("parameters") or {}).get("ceiling", {})),
            "room_function": (layout.get("parameters") or {}).get("room_function", "multi_use"),
            "surfaces": {
                name: {"color": ((layout.get("parameters") or {}).get("surfaces") or {}).get(name,{}).get("color","#F3EDE2")}
                for name in ("floor","wall","ceiling")
            },
        },
    }
    # Wall art is a visual-only intent annotation: do not relax the strict
    # physical space schema or expose the private scene intent/secret.
    accent = ((row.get("data") or {}).get("intent") or {}).get("accent_wall")
    if isinstance(accent, dict):
        permitted_layout["parameters"]["accent_wall"] = copy.deepcopy(accent)
    permitted_items = []
    for item in solution.get("items", []):
        permitted_items.append({key: copy.deepcopy(item[key])
            for key in ("id", "family", "form", "asset_id", "glb_url",
                        "position_cm", "rotation_deg", "extent_xy_cm", "zone",
                        "appearance", "appearance_material", "appearance_materials", "params")
            if key in item})
    return {
        "ok": True,
        "handle": row["handle"],
        "version": row["version"],
        "title": _format_text(row.get("title")),
        "expires_at": row["expires_at"],
        "layout": permitted_layout,
        "solution": {"items": permitted_items},
        # Never imply that provisional ceiling/door locations were surveyed.
        "completion": completion_state(solution.get("items", []),
                                       (row.get("data") or {}).get("intent", {}).get("brief", {}),
                                       (row.get("data") or {}).get("intent", {}).get("notes",""),layout),
        "unmet_requirements": _row_unmet(row),
        "assumptions": [
            _format_text(note, 180)
            for note in (row.get("data") or {}).get("intent", {}).get("assumptions", [])[:6]
        ],
    }

def design_projection(row: dict, viewer_url: str | None = None) -> dict:
    assumptions = (row.get("data") or {}).get("intent", {}).get("assumptions", [])
    return {
        "ok": True, "design_id": row["handle"], "revision": row["version"],
        "status": "partial" if _row_unmet(row) else "ready",
        "completion": completion_state(((row.get("solution") or {}).get("items") or []),
                                       (row.get("data") or {}).get("intent", {}).get("brief", {}),
                                       (row.get("data") or {}).get("intent", {}).get("notes",""),
                                       row.get("layout") or {}),
        "unmet_requirements": _row_unmet(row),
        "brief": (row.get("data") or {}).get("intent", {}).get("brief", {}),
        "summary": _format_text((row.get("data") or {}).get("intent", {}).get("notes", ""),
                                220),
        "item_count": len(((row.get("solution") or {}).get("items") or [])),
        # F06: compact Agent scene facts (positions/current params) without
        # embedding every Form's full native Schema for each placed item.
        # MCP App still uses get_scene for full editor contract and GLB UI.
        "objects": [{
            key: copy.deepcopy(item[key])
            for key in ("id","family","form","asset_id","position_cm",
                        "rotation_deg","extent_xy_cm","params","zone")
            if key in item
        } for item in ((row.get("solution") or {}).get("items") or [])],
        "item_appearances": {
            item["id"]: copy.deepcopy(item["appearance"])
            for item in ((row.get("solution") or {}).get("items") or [])
            if item.get("appearance")
        },
        "expires_at": row["expires_at"], "viewer_url": viewer_url,
        "assumptions": assumptions,
        "room_finishes": copy.deepcopy(((row.get("data") or {}).get("space") or {}).get("surfaces", {})),
        "accent_wall": copy.deepcopy((row.get("data") or {}).get("intent", {}).get("accent_wall")),
        "affected_item_ids": (row.get("data") or {}).get("intent", {}).get("affected_item_ids", []),
    }

def scene_projection(row: dict, viewer_url: str | None = None) -> dict:
    full = render_projection(row)
    return {
        "ok": True, "design_id": row["handle"], "revision": row["version"],
        "status": "partial" if _row_unmet(row) else "ready", "viewer_url": viewer_url,
        "completion": completion_state(full["solution"]["items"],
                                       (row.get("data") or {}).get("intent", {}).get("brief", {}),
                                       (row.get("data") or {}).get("intent", {}).get("notes",""),
                                       row.get("layout") or {}),
        "unmet_requirements": _row_unmet(row),
        "brief": (row.get("data") or {}).get("intent", {}).get("brief", {}),
        "assumptions": (row.get("data") or {}).get("intent", {}).get("assumptions", []),
        "affected_item_ids": (row.get("data") or {}).get("intent", {}).get("affected_item_ids", []),
        "room": {"outline_cm": full["layout"]["outline_cm"],
                 "zones": [
                     {"id": z["id"], "polygon_cm": copy.deepcopy(z["polygon_cm"])}
                     for z in (row.get("layout") or {}).get("zones", [])
                 ],
                 "room_function": full["layout"]["parameters"]["room_function"],
                 "floor_color": (full["layout"]["parameters"].get("surfaces") or {}).get("floor", {}).get("color","#C6AE8D"),
                 "wall_color": (full["layout"]["parameters"].get("surfaces") or {}).get("wall", {}).get("color","#F0E7D9"),
                 "ceiling_color": (full["layout"]["parameters"].get("surfaces") or {}).get("ceiling", {}).get("color","#F3EDE2"),
                 "accent_wall": copy.deepcopy(full["layout"]["parameters"].get("accent_wall"))},
        # These are PUBLIC placements necessary to reason about the result,
        # not raw solver internals, private catalog scores or full GLB URLs.
        "objects": [{
            **{key: item[key] for key in
                ("id", "family", "form", "asset_id", "position_cm",
                 "rotation_deg", "extent_xy_cm", "zone",
                 "appearance", "appearance_material",
                 "appearance_materials", "params") if key in item},
            "parameter_contract": parameter_system.parameter_contract(
                item["family"],item["form"],item.get("params",{})),
        } for item in full["solution"]["items"]],
    }

def plan_appearance_refinement(row: dict, instruction: str,
                               item_id: str | None = None) -> dict | None:
    """Natural colour edits are scene-local and target ONE verified model.

    Resolve the target against existing design items before touching the DB.
    For multiple matching sofas, require item_id to avoid silently recoloring
    only the first one. Non-sofa room-colour requests are not interpreted here.
    """
    text = _valid_request(instruction)
    if not item_appearance.wants_recolor(text):
        return None
    # A user explicitly asking for wood/metal/legs must be routed to
    # semantic material slots, NOT silently recolored on the fabric channel.
    if any(word in text.lower() for word in
           ("木腿","木质","橡木","胡桃木","木头","脚架","金属","不锈钢",
            "黄铜","wood","walnut","oak","legs","metal","brass","frame")):
        return None
    family = item_appearance.natural_target_kind(text)
    color = item_appearance.natural_color(text)
    items = (row.get("data") or {}).get("items") or []
    exact = next((x for x in items if x.get("id") == item_id), None) if item_id else None
    if item_id is not None and exact is None:
        raise engine.CloudError("REFINE_TARGET_REQUIRED", "Requested furniture ID was not found")
    if exact is not None:
        if exact.get("family") != family:
            raise engine.CloudError("FURNITURE_FINISH_UNAVAILABLE",
                                    "Requested item does not have that upholstery channel")
        matches = [exact]
    else:
        # Explicit ID in an instruction is allowed when it is unique.
        matches = [x for x in items if x.get("family") == family]
        named = [x for x in matches if x.get("id", "").lower() in text.lower()]
        if named:
            matches = named
    if len(matches) != 1:
        raise engine.CloudError("REFINE_TARGET_REQUIRED",
                                "Specify the sofa/armchair item_id when there are none or multiple")
    current=matches[0].get("appearance") or {}
    if "material_colors" in current:
        # The newer universal material editor already uses semantic slots.
        # Continue changing only the correct fabric material without writing
        # a conflicting legacy key into the same item.
        asset=engine.find_asset(matches[0]["family"],matches[0]["form"],
                                matches[0].get("params",{}))
        legacy=item_appearance.UPHOLSTERY_PROFILES.get(
            (asset["family"],asset["form"]))
        if legacy is None or asset.get("glb_sha256")!=legacy[0]:
            raise engine.CloudError("FURNITURE_FINISH_UNAVAILABLE",
                                    "No audited fabric channel for that model")
        field=legacy[1].removeprefix("Interior/")
        colors={**current["material_colors"],field:color}
        return {"type":"edit","item_id":matches[0]["id"],
                "changes":{"appearance":{"material_colors":colors}}}
    return {"type": "edit", "item_id": matches[0]["id"],
            "changes": {"appearance": {"upholstery_color": color}}}


_FAMILY_ALIASES = {
    "sofa": ("沙发","sofa","couch"),
    "armchair": ("扶手椅","单人椅","armchair"),
    "table": ("餐桌","圆桌","桌子","table"),
    "coffee_table": ("茶几","coffee table"),
    "desk": ("书桌","写字台","desk"),
    "chair": ("椅子","餐椅","chair"),
    "cabinet": ("柜子","柜体","床头柜","cabinet"),
    "bed": ("床","bed"),
    "lamp": ("灯","lamp"),
    "curtain": ("窗帘","curtain"),
    "shelf": ("架子","货架","shelf"),
    "rug": ("地毯","rug"),
    "banquette": ("卡座","banquette"),
}
_MATERIAL_ALIASES = {
    "oak": ("橡木","木质","木头","oak"),
    "walnut": ("胡桃木","木质","木头","walnut"),
    "dark_wood": ("深木","木质","木头","dark wood"),
    "brass": ("黄铜","金属","brass"),
    "stainless": ("不锈钢","金属","stainless"),
    "metal_dark": ("深金属","金属","metal dark"),
    "metal_light": ("金属","metal light"),
    "sofa_fabric": ("沙发布","布料","布面","面料","sofa fabric"),
    "linen_oat": ("亚麻","布料","布面","面料","linen"),
    "linen": ("亚麻","布料","布面","面料","linen"),
    "fabric_clay": ("布料","布面","面料","fabric"),
    "cotton_white": ("棉布","布料","面料","cotton"),
    "lacquer_cream": ("漆面","涂层","lacquer"),
    "lacquer_sage": ("漆面","涂层","lacquer"),
}


def plan_general_material_refinement(row: dict, instruction: str,
                                     item_id: str | None = None) -> dict | None:
    """One selected object, one audited semantic material slot.

    This is NOT replacing the material family (oak -> walnut, linen -> leather),
    which requires the Blender parameter generator and a new approved GLB.
    """
    text=_valid_request(instruction).lower()
    color=item_appearance.natural_color(text)
    commands=("改成","改为","换成","换为","变成","调成","涂成",
              "recolor","recolour","change","paint","make","set ")
    if not color or not any(word in text for word in commands):
        return None
    objects=(row.get("data") or {}).get("items") or []
    if item_id:
        target=next((x for x in objects if x["id"]==engine.safe_id(item_id)),None)
        if target is None:
            raise engine.CloudError("REFINE_TARGET_REQUIRED","Unknown item_id")
    else:
        explicit=[x for x in objects if x["id"].lower() in text]
        if len(explicit)==1:
            target=explicit[0]
        else:
            matches=[x for x in objects if any(
                a in text for a in _FAMILY_ALIASES.get(
                    x.get("family"),(x.get("family"),)))]
            if len(matches)!=1:
                return None
            target=matches[0]
    asset=engine.find_asset(target["family"],target["form"],target.get("params",{}))
    slots=parameter_system.editable_slots(asset)
    if not slots:
        raise engine.CloudError("FURNITURE_FINISH_UNAVAILABLE",
                                "This reviewed model has no color-editable material slots")
    # Resolve exact source material names first, then semantic descriptions.
    named=[name for name in slots if name in text]
    if len(named)!=1:
        named=[name for name in slots if any(
            token in text for token in _MATERIAL_ALIASES.get(name,()))]
    if len(named)>1:
        raise engine.CloudError("REFINE_MATERIAL_REQUIRED",
                                "Several material slots match; use get_scene material slots to choose")
    if len(named)==1:
        slot=named[0]
    elif len(slots)==1:
        slot=next(iter(slots))
    else:
        raise engine.CloudError("REFINE_MATERIAL_REQUIRED",
                                "Specify which surface material to recolour, e.g. oak, brass, linen")
    return {"type":"edit","item_id":target["id"],
            "changes":{"appearance":{"material_colors":{slot:color}}}}


def plan_refinement(row: dict, instruction: str,
                    item_id: str | None, changes: dict | None) -> dict:
    """Interpret conservative sizing language against *approved* private tiers.

    Never invent a param tier. If there is more than one possible target or
    no matching QA-approved variant, return an actionable error instead.
    """
    text = _valid_request(instruction).lower()
    current = (row.get("data") or {}).get("items") or []
    by_id = {item["id"]: item for item in current}
    if item_id:
        target = by_id.get(engine.safe_id(item_id))
    else:
        explicit = [i for i in current if i["id"].lower() in text]
        if len(explicit) == 1:
            target = explicit[0]
        else:
            type_matches = [i for i in current if any(
                word in text for word in {
                    "sofa": ("sofa","couch","沙发"),
                    "table": ("table","桌"),
                    "coffee_table": ("coffee table","茶几"),
                    "chair": ("chair","椅"),
                    "bed": ("bed","床"),
                    "lamp": ("lamp","灯"),
                    "rug": ("rug","地毯"),
                    "plant": ("plant","绿植","植物"),
                }.get(i.get("family"), (i.get("family"),))
            )]
            target = type_matches[0] if len(type_matches) == 1 else None
    if target is None:
        raise engine.CloudError("REFINE_TARGET_REQUIRED",
                                "Identify one furniture item to change; use get_scene to see its item_id")
    if changes is not None:
        if not isinstance(changes, dict) or not changes:
            raise engine.CloudError("REFINE_CHANGES_REQUIRED",
                                    "Specify the desired furniture changes")
        return {"type":"edit", "item_id":target["id"],"changes":changes}
    appearance_edit = plan_appearance_refinement(row, instruction, target["id"])
    if appearance_edit is not None:
        return appearance_edit
    material_edit = plan_general_material_refinement(row, instruction, target["id"])
    if material_edit is not None:
        return material_edit
    size_down = any(w in text for w in
        ("smaller","shorter","narrower","缩小","小一点","小一些","更小","窄一点","短一点"))
    size_up = any(w in text for w in
        ("larger","bigger","wider","加大","大一点","大一些","更大","宽一点","长一点"))
    if size_up == size_down:
        raise engine.CloudError("REFINE_CHANGES_REQUIRED",
                                "Specify a size direction such as smaller or larger, or provide structured changes")
    family,form = target["family"],target["form"]
    options = [a for a in engine.TIERS.get((family,form),())
               if a.get("reviewed") is True and a.get("public_url")]
    current_params = target.get("params",{})
    current_asset = next((a for a in options if a["params"] == current_params),None)
    if current_asset is None:
        raise engine.CloudError("FURNITURE_NOT_READY",
                                "The existing furniture variant has not been published for editing")
    # Respect meaningful comparative adjectives; sofa width is more useful
    # than an unrelated height variation. No hidden tier IDs in the response.
    x_axis = any(w in text for w in ("narrower","wider","窄","宽"))
    y_axis = any(w in text for w in ("deeper","shallower","浅","深"))
    axis = 0 if x_axis else 1 if y_axis else None
    def measurement(asset):
        sizes = asset["bbox"]["size"]
        return sizes[axis] if axis is not None else sizes[0]*sizes[1]
    baseline=measurement(current_asset)
    suitable = [a for a in options if
        (measurement(a)<baseline-0.01 if size_down else measurement(a)>baseline+0.01)]
    if not suitable:
        raise engine.CloudError("NO_APPROVED_SIZE",
                                "No approved published size in that direction; choose another model or direction")
    suitable.sort(key=lambda a:(abs(measurement(a)-baseline),a["id"]))
    return {"type":"edit","item_id":target["id"],
            "changes":{"params":copy.deepcopy(suitable[0]["params"])}}


def revision_transform(row: dict, expected_revision: int, instruction: str,
                       operations: list[dict]):
    """Transaction-scope transform; compare the revision INSIDE row-lock."""
    if type(expected_revision) is not int or expected_revision < 1:
        raise engine.CloudError("INVALID_REVISION", "expected_revision must be a positive integer")
    if row["version"] != expected_revision:
        raise engine.CloudError("VERSION_CONFLICT", "Refresh the latest design before modifying it")
    instruction = _valid_request(instruction)
    if not isinstance(operations, list) or not 1 <= len(operations) <= MAX_OPERATIONS:
        raise engine.CloudError("INVALID_OPERATIONS", "1–8 structured operations required")
    data = copy.deepcopy(row["data"])
    if data.get("version") != "1.0":
        raise engine.CloudError("INVALID_SCENE", "Unexpected scene schema version")
    for op in operations:
        if not isinstance(op, dict) or set(op) - {"type", "item_id", "item", "changes", "notes"}:
            raise engine.CloudError("INVALID_OPERATION", "Invalid structured change")
        action = op.get("type")
        if action == "set_finishes":
            if set(op) != {"type", "changes"}:
                raise engine.CloudError("INVALID_OPERATION",
                                        "set_finishes accepts changes only")
            room_styling.apply_finishes(data["space"], op["changes"])
        elif action == "set_wall_theme":
            if set(op) != {"type", "changes"}:
                raise engine.CloudError("INVALID_OPERATION",
                                        "set_wall_theme accepts changes only")
            room_styling.apply_accent(data, op["changes"])
        elif action == "set_intent":
            if set(op) - {"type", "notes"}:
                raise engine.CloudError("INVALID_OPERATION", "set_intent accepts notes only")
            notes = _valid_request(op.get("notes", ""))
            data.setdefault("intent", {})["notes"] = notes
        elif action == "remove":
            iid = engine.safe_id(op.get("item_id"))
            before = len(data["items"])
            data["items"] = [x for x in data["items"] if x["id"] != iid]
            if len(data["items"]) == before:
                raise engine.CloudError("UNKNOWN_ITEM", "Target furniture is not present")
        elif action == "add":
            item = op.get("item")
            if not isinstance(item, dict):
                raise engine.CloudError("INVALID_ITEM", "add requires item")
            iid = engine.safe_id(item.get("id"))
            if any(x["id"] == iid for x in data["items"]):
                raise engine.CloudError("ITEM_EXISTS", "Item ID already exists")
            data["items"].append(copy.deepcopy(item))
        elif action == "edit":
            iid = engine.safe_id(op.get("item_id"))
            target = next((x for x in data["items"] if x["id"] == iid), None)
            if target is None:
                raise engine.CloudError("UNKNOWN_ITEM", "Target furniture is not present")
            changes = op.get("changes")
            if not isinstance(changes, dict) or not changes or set(changes) - {"params", "place", "rotation", "form", "family", "appearance"}:
                raise engine.CloudError("INVALID_CHANGES", "Only approved item fields may change")
            for key, value in changes.items():
                # A new zone editor anchor REPLACES the old wall/relative/on
                # relation. Merging would leave two anchors and reject a valid
                # user move. Partial legacy edits still merge as before.
                if (key == "place" and isinstance(value, dict)
                        and any(k in value for k in
                                ("zone","wall","walls","relative_to","around",
                                 "on","attach_to"))):
                    target[key] = copy.deepcopy(value)
                elif key in ("params", "place", "appearance") and isinstance(value, dict):
                    target.setdefault(key, {}).update(copy.deepcopy(value))
                else:
                    target[key] = copy.deepcopy(value)
        else:
            raise engine.CloudError("INVALID_OPERATION",
                                    "Allowed: set_intent, set_finishes, set_wall_theme, add, edit, remove")
    data["intent"]["notes"] = instruction
    compiled = engine.compile_scene(data)
    if not compiled.get("validation", {}).get("ok", False):
        raise engine.CloudError("INVALID_LAYOUT", "Modified design violates room constraints")
    # Dependency-aware incremental mutation: a lamp anchored to the edited
    # sofa can follow that sofa, but unrelated furniture must remain fixed.
    touched = {op.get("item_id") for op in operations if op.get("item_id")}
    touched.update(op["item"]["id"] for op in operations
                   if op.get("type") == "add" and isinstance(op.get("item"), dict))
    dependents = set()
    changed = True
    while changed:
        changed = False
        for obj in data["items"]:
            if obj["id"] in touched or obj["id"] in dependents:
                continue
            if any(obj.get("place",{}).get(ref) in touched | dependents
                   for ref in ("relative_to", "around", "on", "attach_to")):
                dependents.add(obj["id"])
                changed = True
    before = {i["id"]: i for i in (row.get("solution") or {}).get("items", [])}
    after = {i["id"]: i for i in (compiled.get("solution") or {}).get("items", [])}
    affected = set(touched)
    for obj_id in before.keys() & after.keys():
        drift = any(before[obj_id].get(field) != after[obj_id].get(field)
                    for field in ("position_cm","rotation_deg","params"))
        if not drift:
            continue
        if obj_id not in touched | dependents:
            raise engine.CloudError("UNEXPECTED_ITEM_MOVE",
                                    "Refinement would move an unrelated item")
        affected.add(obj_id)
    data.setdefault("intent", {})["affected_item_ids"] = sorted(affected)
    return data, compiled, None
