"""Validated room finish and procedural accent-wall edits (no new MCP tools).

Finishes modify space.surfaces, which is part of the existing strict space
schema. Decorative accent_wall is a bounded scene-intent annotation because
wall art is visual-only and must not weaken the room's geometric schema.
No mutations of glTF material or unreviewed furniture assets occur here.
"""
from __future__ import annotations

import copy
import re

import engine

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
THEMES = {"hills_stars", "night_sky", "forest", "clouds"}
ALLOWED_FINISH = {"floor", "wall", "ceiling"}
ALLOWED_MATERIALS = {"oak", "walnut", "plaster", "concrete", "tile", "paint", "linen"}

DARK_CHILDREN = {
    "floor": {"material": "walnut", "color": "#795640"},
    "wall": {"material": "paint", "color": "#647184"},
    "ceiling": {"material": "plaster", "color": "#F1E9DD"},
}
WARM_NEUTRAL = {
    "floor": {"material": "oak", "color": "#D3AE80"},
    "wall": {"material": "paint", "color": "#EBE5D8"},
    "ceiling": {"material": "plaster", "color": "#F5F1EA"},
}
ACCENT_DEFAULT = {
    "theme": "hills_stars",
    "base_color": "#273E58",
    "accent_color": "#9EB5A3",
    "highlight_color": "#E9C97A",
}

def _color(value):
    if type(value) is not str or not HEX.fullmatch(value):
        raise engine.CloudError("INVALID_FINISH_COLOR", "Colours must use six-digit #RRGGBB")
    return value.upper()


def apply_finishes(space: dict, changes: dict) -> None:
    """Only patch the three real surface finishes; no hidden geometry changes."""
    if not isinstance(changes, dict) or not changes or set(changes) - ALLOWED_FINISH:
        raise engine.CloudError("INVALID_FINISHES",
                                "Specify one or more of floor, wall, ceiling")
    surfaces = space["surfaces"]
    for surface, value in changes.items():
        if type(value) is str:
            surfaces[surface]["color"] = _color(value)
            continue
        if not isinstance(value, dict) or not value or set(value) - {"material", "color"}:
            raise engine.CloudError("INVALID_FINISHES",
                                    "Each finish accepts only color and material")
        if "material" in value:
            if type(value["material"]) is not str or value["material"] not in ALLOWED_MATERIALS:
                raise engine.CloudError("INVALID_FINISH_MATERIAL",
                                        "Unrecognised room-surface material")
            surfaces[surface]["material"] = value["material"]
        if "color" in value:
            surfaces[surface]["color"] = _color(value["color"])
    # Strict existing schema is checked again when engine.compile_scene runs.


def apply_accent(data: dict, changes: dict) -> None:
    """Bind one procedural accent to a known, opening-free actual wall."""
    if not isinstance(changes, dict) or not changes or set(changes) - {
        "wall_id", "theme", "base_color", "accent_color", "highlight_color"
    }:
        raise engine.CloudError("INVALID_WALL_THEME", "Use a supported wall theme and colours")
    theme = changes.get("theme")
    if theme == "none":
        if set(changes) != {"theme"}:
            raise engine.CloudError("INVALID_WALL_THEME",
                                    "Remove a wall theme with theme=none only")
        data.setdefault("intent", {}).pop("accent_wall", None)
        return
    if type(theme) is not str or theme not in THEMES:
        raise engine.CloudError("INVALID_WALL_THEME",
                                "Themes: hills_stars, night_sky, forest, clouds, none")
    layout = engine.make_space(data["space"])
    walls = layout["walls"]
    if not walls:
        raise engine.CloudError("NO_ACCENT_WALL", "The room has no available walls")
    wall_id = changes.get("wall_id")
    if wall_id is None:
        eligible = [w for w in walls if not w["openings"] and w["length_cm"] >= 140]
        if not eligible:
            raise engine.CloudError("NO_ACCENT_WALL",
                                    "No opening-free wall at least 140 cm wide is available")
        # Stable largest suitable wall; the actual floor plan retains its wall ID.
        chosen = sorted(eligible, key=lambda w: (-w["length_cm"], w["id"]))[0]
    else:
        chosen = next((w for w in walls if w["id"] == wall_id), None)
        if chosen is None:
            raise engine.CloudError("UNKNOWN_ACCENT_WALL",
                                    "Choose an existing wall ID from the measured layout")
        if chosen["openings"]:
            raise engine.CloudError("ACCENT_WALL_HAS_OPENINGS",
                                    "Choose a wall without doors or windows for a full-wall mural")
        if chosen["length_cm"] < 140:
            raise engine.CloudError("ACCENT_WALL_TOO_SHORT",
                                    "A decorative wall must be at least 140 cm wide")
    current = copy.deepcopy(ACCENT_DEFAULT)
    current["wall_id"] = chosen["id"]
    current["theme"] = theme
    for key in ("base_color", "accent_color", "highlight_color"):
        if key in changes:
            current[key] = _color(changes[key])
    data.setdefault("intent", {})["accent_wall"] = current


def plan_natural(instruction: str) -> list[dict] | None:
    """Conservatively recognize room styling requests, not arbitrary English.

    Verified sofa upholstery recoloring is handled by agent_service as a
    scene-local appearance parameter. Unsupported furniture finishes still
    fail closed; no GLB source material is silently replaced.
    """
    t = instruction.lower()
    # Do not silently claim other, unaudited materials can be recolored.
    if any(word in t for word in ("把床改成", "家具改成", "衣柜改成",
                                  "recolor furniture", "recolour furniture",
                                  "recolor bed")):
        raise engine.CloudError("FURNITURE_FINISH_UNAVAILABLE",
                                "Published GLB furniture finishes are fixed. Choose a reviewed variant.")
    dark = any(word in t for word in ("深色", "深蓝", "深灰", "深胡桃", "墨绿",
                                      "dark palette", "dark color scheme", "dark colour scheme",
                                      "navy", "charcoal", "dark-toned"))
    if any(negation in t for negation in ("不要深色", "不想要深色", "avoid dark", "no dark palette")):
        dark = False
    light = any(word in t for word in ("浅色系", "明亮配色", "warm neutral palette",
                                       "light color scheme", "light colour scheme"))
    walls = any(word in t for word in ("墙面", "墙壁", "背景墙", "主题墙", "墙绘",
                                       "wall", "mural", "壁画"))
    remove = walls and any(word in t for word in ("删除", "移除", "去掉", "取消", "清除", "remove mural",
                                                   "remove wall art", "clear wall theme"))
    style = None
    if any(word in t for word in ("森林", "forest")):
        style = "forest"
    elif any(word in t for word in ("山丘", "山峦", "hills", "mountain")):
        style = "hills_stars"
    elif any(word in t for word in ("星空", "星星", "星月", "starry", "stars", "night sky")):
        style = "night_sky"
    elif any(word in t for word in ("云朵", "clouds", "cloud theme")):
        style = "clouds"
    elif walls and any(word in t for word in ("儿童感", "童趣", "童真", "儿童主题", "kid-friendly", "childlike")):
        style = "hills_stars"
    # Do not interpret plain wall-color requests as arbitrary themed murals.
    ops = []
    if dark:
        ops.append({"type": "set_finishes", "changes":copy.deepcopy(DARK_CHILDREN)})
    elif light:
        ops.append({"type": "set_finishes", "changes":copy.deepcopy(WARM_NEUTRAL)})
    color = re.search(r"#[0-9a-fA-F]{6}\b", instruction)
    if color and walls and not style:
        ops.append({"type": "set_finishes", "changes":{"wall":{"color":color.group(0)}}})
    if remove:
        ops.append({"type": "set_wall_theme", "changes":{"theme":"none"}})
    elif style:
        accent = {"theme":style}
        if "墨绿" in t or "forest green" in t:
            accent["base_color"] = "#244C40"
        ops.append({"type": "set_wall_theme", "changes":accent})
    return ops or None
