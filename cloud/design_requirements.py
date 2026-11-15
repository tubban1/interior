"""Conservative user-value gate for explicit room requirements.

This does not pretend to understand unrestricted language. It recognizes a
small, auditable set of high-confidence intent patterns and fails closed for
requests whose explicitly named functions cannot be independently checked.
No model, layout or user record is modified by extracting requirements.
"""
from __future__ import annotations
import re

ROLE_RULES=(
    ("coffee_table","茶几",r"茶几|coffee[\s_-]*table",("coffee_table",)),
    ("dining_table","餐桌",r"餐桌|dining[\s_-]*table|(?:四|4|两|2)人用餐",("table",)),
    ("tea_table","茶桌",r"茶桌|tea[\s_-]*table",("table",)),
    ("sofa","沙发",r"沙发|sofa|couch",("sofa",)),
    ("bed","床",r"卧室|卧房|睡眠|休息区域.*卧室|bedroom|(?<![a-z])bed(?![a-z])",("bed","child_bed")),
    ("work_desk","工作桌",r"书桌|工作桌|写字台|办公桌|电脑工作|可工作的阅读|work(?:ing)?[\s_-]*desk|workstation|home[\s_-]*office|desk",("desk","children_desk","workbench_desk")),
    ("chair","工作椅",r"工作桌椅|桌椅|办公椅|工作椅|电脑椅|desk[\s_-]*chair|office[\s_-]*chair",("chair","armchair")),
    ("rug","地毯",r"地毯|rug|carpet",("rug",)),
    ("lamp","阅读灯",r"阅读灯|台灯|照明|灯光|吊灯|落地灯|reading[\s_-]*lamp|reading[\s_-]*light|lighting|lamp",("lamp",)),
)
MULTI_ZONE_RE=r"(?:(?:客厅|起居区|living(?:[\s_-]*area|[\s_-]*room)?).{0,90}(?:餐区|用餐区|餐厅|dining(?:[\s_-]*area|[\s_-]*room)?)|(?:餐区|用餐区|餐厅|dining(?:[\s_-]*area|[\s_-]*room)?).{0,90}(?:客厅|起居区|living(?:[\s_-]*area|[\s_-]*room)?))"

def explicit_requirements(request:str,brief:dict|None=None)->list[dict]:
    text=str(request or "").casefold()
    extra=brief or {}
    # A user may pass structured must-have role names; they are never ignored.
    manual=extra.get("must_have",[]) or []
    found=[]
    for name,label,pattern,families in ROLE_RULES:
        if re.search(pattern,text) or any(re.search(pattern,str(x).casefold()) for x in manual):
            found.append({"name":name,"label":label,"families":families,"count":1})
    # Explicit "reading AND working" bedroom needs a usable desk/chair/lamp.
    bedroom=bool(re.search(r"卧室|卧房|bedroom",text))
    work=bool(re.search(r"工作|办公|电脑|work(?:ing)?|study",text))
    reading=bool(re.search(r"阅读|reading",text))
    if bedroom and work:
        for name,label,families in (
            ("work_desk","工作桌",("desk","children_desk","workbench_desk")),
            ("chair","工作椅",("chair","armchair")),
        ):
            if not any(r["name"]==name for r in found):
                found.append({"name":name,"label":label,"families":families,"count":1})
    if reading:
        if not any(r["name"]=="lamp" for r in found):
            found.append({"name":"lamp","label":"阅读灯","families":("lamp",),"count":1})
    # Exact four-person seating is not satisfied by one dining chair.
    if re.search(r"四人用餐|四个(?:人|座)|(?:\b4|four)[\s_-]*(?:人|people|diners|seats)",text):
        if not any(r["name"]=="dining_table" for r in found):
            found.append({"name":"dining_table","label":"餐桌","families":("table",),"count":1})
        found.append({"name":"dining_seating","label":"四人餐椅","families":("chair",),"count":4})
    if re.search(MULTI_ZONE_RE,text):
        found.append({"name":"multi_zone","label":"独立客厅及餐区","families":(),"count":2})
    # Unknown/opaque must-have is NOT silently considered satisfied.
    for item in manual:
        name=str(item).strip()
        if name and not any(re.search(pattern,name.casefold())
                            for _,_,pattern,_ in ROLE_RULES):
            found.append({"name":"unresolved","label":name,"families":(),"count":1})
    return found


def unmet(request:str,brief:dict|None,items:list[dict],layout:dict|None=None)->list[str]:
    rows=explicit_requirements(request,brief)
    result=[]
    for requirement in rows:
        if requirement["name"]=="multi_zone":
            zones=(layout or {}).get("zones",[])
            kinds={z.get("function") for z in zones}
            if not (len(zones)>=2 and {"living","dining"}<=kinds):
                result.append(requirement["label"])
            continue
        n=sum(item.get("family") in requirement["families"] for item in items)
        if n<requirement["count"]:
            result.append(requirement["label"]+(f"（至少{requirement['count']}件）" if requirement["count"]>1 else ""))
    return list(dict.fromkeys(result))


def missing_opening_for_instruction(instruction:str,room_space:dict)->bool:
    """Never invent a window or its wall for a relation request."""
    text=str(instruction).casefold()
    requires=bool(re.search(r"靠窗|窗边|临窗|near (?:the )?window|by (?:the )?window|next to (?:the )?window",text))
    return requires and not any(o.get("type")=="window" for o in room_space.get("openings",[]))
