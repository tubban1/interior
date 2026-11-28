"""Per-room furnishing through the UNCHANGED V1 planner and compiler."""
from __future__ import annotations

import pathlib
import sys

_CLOUD = str(pathlib.Path(__file__).resolve().parents[1])
if _CLOUD not in sys.path:
    sys.path.insert(0, _CLOUD)

import engine  # noqa: E402  (V1, read-only use)
import layout_planner  # noqa: E402  (V1, read-only use)

from . import geometry as g  # noqa: E402


def make_space(space: dict) -> dict:
    """V1 space derivation; raises engine.CloudError on invalid projection."""
    return engine.make_space(space)


def furnish(plan_id: str, room: dict, space: dict, origin) -> dict:
    spec = room.get("furnish")
    if not spec:
        return {"status": "not_requested", "items": []}
    if spec.get("v2_recipe"):  # M2 phase 2: V2-only fixture rooms (V1 RECIPES untouched)
        from . import fixtures
        return fixtures.furnish(plan_id, room, space, origin, spec["v2_recipe"])
    if "explicit_items" in spec:
        rows = spec["explicit_items"]
        if not (isinstance(rows, list) and 1 <= len(rows) <= 30):
            raise engine.CloudError("INVALID_FURNITURE_MOVE",
                                    "Editable furniture list must contain 1-30 reviewed items")
        result = {"ok": True, "items": rows, "recipe": "v2_manual",
                  "strategy": "server_verified_editor", "candidates_checked": 1}
    else:
        result = layout_planner.plan(spec["request"], space, spec.get("brief"))
        if not result.get("ok"):
            return {"status": "failed", "reason": result.get("reason"),
                    "unmet_requirements": result.get("unmet_requirements", []),
                    "candidates_checked": result.get("candidates_checked"), "items": []}
    scene = {"version": "1.0", "id": f"{plan_id}_{room['id']}", "space": space,
             "items": result["items"], "intent": {"notes": spec.get("request", "Verified editor")}}
    compiled = engine.compile_scene(scene)  # authoritative V1 compile of the chosen candidate
    ox, oy = origin
    items = []
    for row in sorted(compiled["solution"]["items"], key=lambda x: x["id"]):
        x, y, z = row["position_cm"]
        w, d = row["extent_xy_cm"]
        bb = row["bbox_cm"]
        exported = {
            "id": row["id"], "family": row["family"], "form": row["form"],
            "asset_id": row["asset_id"], "glb_url": row["glb_url"],
            "mount": row["mount"], "relation": row["relation"],
            "position_local_cm": [x, y, z],
            "position_floor_cm": [g.r(x + ox), g.r(y + oy), z],
            "rotation_deg": row["rotation_deg"],
            "extent_xy_cm": [w, d],
            "z_range_cm": [g.r(z + bb["min"][2]), g.r(z + bb["max"][2])],
            "footprint_floor_cm": [g.r(x + ox - w / 2), g.r(y + oy - d / 2), g.r(x + ox + w / 2), g.r(y + oy + d / 2)],
        }
        # Preserve V1's already-audited color treatments in the unified scene;
        # older uncolored plans keep identical JSON fingerprints.
        if row.get("appearance"):
            exported["appearance"] = row["appearance"]
            exported["appearance_materials"] = row.get("appearance_materials", {})
        items.append(exported)
    val = compiled["validation"]
    return {
        "status": "ok" if val.get("ok") else "invalid",
        "recipe": result.get("recipe"), "strategy": result.get("strategy"),
        "candidates_checked": result.get("candidates_checked"),
        "scene_items": result["items"],
        "validation": {"ok": bool(val.get("ok")),
                       "errors": sorted({e.get("code") for e in val.get("errors", [])}),
                       "warnings": sorted({e.get("code") for e in val.get("warnings", [])})},
        "items": items,
    }
