"""Verified per-design material overrides, independent of baked geometry tiers.

The material slots listed here have been checked against actual published GLB
JSON chunks. Only those reviewed hashes are supported: a future Blender
re-export must be audited and explicitly admitted before inheriting a slot.
No external texture URLs, arbitrary shader injection, geometry modifications
or unreviewed model recoloring is allowed.
"""
from __future__ import annotations

import re

import parameter_system

# Frozen GLB hash -> exact exported material name. This is NOT a new published
# asset or material variant; it is a scene-local, reversible viewer treatment.
UPHOLSTERY_PROFILES = {
    ("sofa", "L_corner"): (
        "1d7e726bf4ad8c2ad1d7226aa5033c8b20ef6cfb770f0fd0c6c0fb49ffdb0f1f",
        "Interior/sofa_fabric"),
    ("sofa", "three_seat"): (
        "b540be287978e1ac1067bf9a53744d51b20a2f88b51a6b99b12abf1ccc310479",
        "Interior/sofa_fabric"),
    ("sofa", "two_seat"): (
        "68d6ca05525dbc6f85543c9f27662f917870e714e7053c60c0ffb1248284f061",
        "Interior/sofa_fabric"),
    ("armchair", "wood_frame"): (
        "fe1608dbd0fa9aa24680f6ad376f7c8a27d9c2162b6071d504700a7d87bb3c20",
        "Interior/linen_oat"),
}

COLORS = {
    "white": "#FFFFFF",
    "warm_white": "#F6F3EC",
    "cream": "#F7EBDD",
    "beige": "#D6C3AB",
    "light_gray": "#C6C9CC",
    "charcoal": "#535962",
    "navy": "#334A65",
    "sage": "#A1B39D",
    "forest": "#557667",
    "terracotta": "#B86F58",
    "black": "#26282A",
    "walnut_brown": "#72533C",
    "oak_honey": "#C39762",
}
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


def validate(appearance: dict | None, asset: dict) -> dict | None:
    from engine import CloudError
    if appearance is None:
        return None
    if not isinstance(appearance, dict) or not appearance:
        raise CloudError("INVALID_APPEARANCE",
                         "Appearance requires material_colors or a legacy upholstery_color")
    allowed={"upholstery_color","material_colors"}
    if set(appearance) - allowed:
        raise CloudError("INVALID_APPEARANCE",
                         "Only approved material_colors and upholstery_color are supported")
    colors=appearance.get("material_colors",{})
    if not isinstance(colors,dict) or len(colors)>parameter_system.MAX_MATERIAL_COLORS:
        raise CloudError("INVALID_APPEARANCE","material_colors must contain up to 16 material slots")
    verified=parameter_system.editable_slots(asset)
    if not verified:
        raise CloudError("FURNITURE_FINISH_UNAVAILABLE",
                         "This exact published GLB has no audited editable material channels")
    normalized={}
    for name,value in colors.items():
        if type(name) is not str or name not in verified:
            raise CloudError("FURNITURE_FINISH_UNAVAILABLE",
                             "Requested material slot is not audited or cannot be tinted")
        if type(value) is not str or not COLOR_RE.fullmatch(value):
            raise CloudError("INVALID_UPHOLSTERY_COLOR",
                             "Material colors require six-digit #RRGGBB")
        normalized[name]=value.upper()
    out={}
    if "upholstery_color" in appearance:
        color=appearance["upholstery_color"]
        if type(color) is not str or not COLOR_RE.fullmatch(color):
            raise CloudError("INVALID_UPHOLSTERY_COLOR",
                             "Use six-digit #RRGGBB for upholstery_color")
        legacy=UPHOLSTERY_PROFILES.get((asset["family"],asset["form"]))
        if not legacy or asset.get("glb_sha256")!=legacy[0] or legacy[1] not in verified.values():
            raise CloudError("FURNITURE_FINISH_UNAVAILABLE",
                             "This GLB has no audited legacy upholstery channel")
        corresponding=legacy[1].removeprefix("Interior/")
        if corresponding in normalized and normalized[corresponding]!=color.upper():
            raise CloudError("INVALID_APPEARANCE",
                             "Conflicting legacy upholstery and material_colors")
        out["upholstery_color"]=color.upper()
    if "material_colors" in appearance:
        if not normalized:
            raise CloudError("INVALID_APPEARANCE",
                             "material_colors must specify at least one slot")
        out["material_colors"]={key:normalized[key] for key in sorted(normalized)}
    if not out:
        raise CloudError("INVALID_APPEARANCE","No valid editable appearance provided")
    return out


def resolved_material_colors(appearance: dict, asset: dict) -> dict[str,str]:
    """Render-friendly canonical semantic slot colours."""
    value=validate(appearance,asset)
    if not value:return {}
    colors=dict(value.get("material_colors",{}))
    if "upholstery_color" in value:
        name=UPHOLSTERY_PROFILES[(asset["family"],asset["form"])][1].removeprefix("Interior/")
        colors[name]=value["upholstery_color"]
    return dict(sorted(colors.items()))


def natural_color(text: str) -> str | None:
    """Recognize deliberate upholstery colour choices, no fuzzy arbitrary RGB."""
    t = text.lower()
    # Distinguish the desired colour from a description of the original,
    # e.g. "把白色沙发改成深灰色" must choose charcoal, not existing white.
    phrases = ("改成", "换成", "变成", "调成", "改为", "换为",
               "to ", " into ", "set ")
    candidates = [t[i+len(v):] for v in phrases
                  if (i := t.rfind(v)) >= 0]
    if candidates:
        t = min(candidates, key=len)
    match = re.search(r"#[0-9a-f]{6}\b", t)
    if match:
        return match.group(0).upper()
    for name, markers in (
        ("warm_white", ("米白", "暖白", "warm white", "off-white", "off white")),
        ("cream", ("奶油白", "奶白", "cream", "ivory")),
        ("white", ("白色", "纯白", "雪白", "white")),
        ("light_gray", ("浅灰", "light grey", "light gray")),
        ("charcoal", ("深灰", "炭灰", "charcoal", "dark gray", "dark grey")),
        ("navy", ("深蓝", "藏蓝", "navy")),
        ("forest", ("墨绿", "深绿", "forest green")),
        ("sage", ("鼠尾草绿", "sage", "浅绿")),
        ("terracotta", ("陶土", "terracotta")),
        ("beige", ("米色", "beige")),
        ("black", ("黑色", "纯黑", "black")),
        ("walnut_brown", ("胡桃色", "胡桃木色", "walnut brown")),
        ("oak_honey", ("橡木色", "原木色", "oak honey")),
    ):
        if any(m in t for m in markers):
            return COLORS[name]
    return None


def natural_target_kind(text: str) -> str | None:
    t = text.lower()
    if any(k in t for k in ("扶手椅", "单人椅", "armchair", "lounge chair")):
        return "armchair"
    if any(k in t for k in ("沙发", "sofa", "couch")):
        return "sofa"
    return None


def wants_recolor(text: str) -> bool:
    t = text.lower()
    return bool(natural_target_kind(text) and natural_color(text) and (
        any(phrase in t for phrase in ("改成", "换成", "变成", "调成", "修改", "调整", "换为",
                                       "recolor", "recolour", "change", "make", "paint", "set", "改为"))
        or any(phrase in t for phrase in (
            "白色沙发", "米白沙发", "奶油白沙发", "深灰沙发", "浅灰沙发",
            "white sofa", "cream sofa", "beige sofa"))
    ))
