"""Read-only, bounded 3D scene projection of a validated Whole-home plan.

All measurements remain centimetres, all furniture is sourced from the
published asset registry embedded in the validator result. No models are faked.
"""
from __future__ import annotations


def project(result: dict, plan: dict | None = None) -> dict:
    if not isinstance(result, dict) or result.get("ok") is not True:
        raise ValueError("A successful whole-home evaluation is required")
    from . import swing
    graph = result["graph"]
    openings = graph["openings"]
    by_wall = {}
    for op in openings:
        by_wall.setdefault(op["wall"], []).append({
            "id": op["id"], "type": op["type"],
            "offset_cm": op["offset_cm"], "width_cm": op["width_cm"],
            "sill_cm": op.get("sill_cm", 0),
            "height_cm": op.get("height_cm", 210),
            "centerline_cm": op["centerline_cm"],
            "spaces": op["spaces"],
        })
    walls = [{
        "id": w["id"], "kind": w["kind"],
        "start_cm": w["start_cm"], "end_cm": w["end_cm"],
        "length_cm": w["length_cm"], "thickness_cm": w["thickness_cm"],
        "openings": sorted(by_wall.get(w["id"], []), key=lambda x: x["offset_cm"]),
    } for w in graph["walls"]]
    rooms = [{
        "id": room["id"], "name": room.get("name") or room["id"],
        "function": room.get("function"),
        "outline_cm": room["net_polygon_cm"],
        "net_area_m2": room["net_area_m2"],
    } for room in graph["rooms"]]
    # Surface colors are optional: older whole-home plans retain the exact
    # scene projection and visual defaults used before the unified UI.
    finish_rooms = (plan or {}).get("room_finishes", {})
    for room in rooms:
        if room["id"] in finish_rooms:
            compiled = next((r for r in result["rooms"] if r["id"] == room["id"]), None)
            if compiled:
                room["surfaces"] = compiled["v1_space"]["surfaces"]
    items = []
    gaps = []
    for room in result["rooms"]:
        for it in room["furnishing"].get("items", []):
            uri = it.get("glb_url", "")
            if not isinstance(uri, str) or not uri.startswith("https://"):
                gaps.append({"room": room["id"], "item": it.get("id"), "code": "UNPUBLISHED_ASSET"})
                continue
            item = {
                "room_id": room["id"], "id": it["id"], "family": it.get("family"),
                "form": it.get("form"), "glb_url": uri,
                "asset_id": it.get("asset_id"), "mount": it.get("mount"),
                "editable": (it.get("mount") == "floor" and
                             any(row["id"] == it["id"] for row in room["v1_scene_items"])),
                "extent_xy_cm": it.get("extent_xy_cm"),
                "position_cm": it["position_floor_cm"],
                "rotation_deg": it.get("rotation_deg", 0),
            }
            if it.get("appearance"):
                item["appearance"] = it["appearance"]
                item["appearance_materials"] = it.get("appearance_materials", {})
            items.append(item)
        for gap in room["furnishing"].get("asset_gaps", []):
            gaps.append({"room": room["id"], **gap})
    output = {
        "schema": "interior.wholehome.scene.v2",
        "plan_id": graph["plan_id"], "ceiling_height_cm": graph["ceiling_height_cm"],
        "rooms": rooms, "walls": walls, "items": items,
        "openings": [o for w in walls for o in w["openings"]],
        "asset_gaps": gaps, "door_swing": swing.check(result, plan),
        "validation": {"ok": True, "gates": [
            {"id": g["id"], "pass": g["pass"]} for g in result["gates"]
        ]},
    }
    if isinstance(plan, dict) and plan.get("plan_scope") == "general":
        # No residential typology fallback in the exported 3D project.
        # Preserve the exact origin of the measured/agent-concept geometry
        # so a UI cannot mistakenly label synthesized coordinates as surveyed.
        output["design_scope"] = "project"
        output["plan_basis"] = plan.get("plan_basis", "agent_concept")
        output["agent_proposed_openings"] = plan.get("agent_proposed_openings", [])
        if plan.get("site_outline_cm") is not None:
            output["site_outline_cm"] = plan["site_outline_cm"]
    return output
