"""Bounded, read-only catalog discovery for Agents.

No full list of Forms is ever copied to an MCP tool response.  Search returns
small ranked evidence and capability *states*, not invented GLB variants.
Public resources contain no owner keys, private GLB URLs or project secrets.
"""
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote
import unicodedata

HERE=Path(__file__).resolve().parent
SAFE_ID=re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{0,80}$")
MAX_RESULTS=8
MAX_FORMS_PAGE=12
MAX_SEARCH_OFFSET=10000
# Human synonyms that are semantically equivalent to a concrete ontology
# Family. These are aliases for discovery, never proof of published geometry.
PHRASE_ALIASES={
    "沙发床":"sofa_bed","床头柜":"bedside_table","衣柜":"wardrobe",
    "洗衣机":"washing_machine","淋浴":"shower","马桶":"toilet",
    "电视":"tv","厨房水槽":"kitchen_sink","书架":"shelf",
    "壁灯":"wall_sconce","茶几":"coffee_table","床垫":"mattress",
    "烤箱":"oven","水龙头":"tap","儿童床":"child_bed",
    "洗碗机":"dishwasher","空气净化器":"air_purifier",
    "小户型收纳":"cabinet","嵌入式冰箱":"refrigerator",
    "茶室":"tea_table","餐桌":"table","圆桌":"table",
    "台灯":"desk_lamp","地毯":"rug",
    "bedside table":"bedside_table","dining table":"table",
    "coffee table":"coffee_table","kleiderschrank":"wardrobe",
    "nachttisch":"bedside_table","esstisch":"table",
    "sofa":"sofa","couch":"sofa","kühlschrank":"refrigerator",
    "tischlampe":"desk_lamp",
}
def normalized(value:str)->str:
    return unicodedata.normalize("NFKC",value).casefold().strip()

ZH_ALIASES={
  "sofa":("沙发","贵妃椅","布艺沙发","转角沙发"),
  "table":("餐桌","桌子","圆桌","长桌"),
  "chair":("椅子","餐椅","办公椅"),
  "bed":("床","卧室"),
  "lamp":("灯","照明","吊灯","台灯"),
  "cabinet":("柜子","衣柜","收纳柜","抽屉柜"),
  "curtain":("窗帘","遮光"),
  "refrigerator":("冰箱","冷藏","冰柜"),
  "coffee_machine":("咖啡机","咖啡"),
  "shelf":("架子","货架","置物架"),
}
@lru_cache(maxsize=1)
def inventory():
    data=json.loads((HERE/"family_discovery_index.v1.json").read_text(encoding="utf-8"))
    if data.get("schema_version")!=1 or len(data.get("families",[]))<2900:
        raise RuntimeError("Invalid open-world Family discovery index")
    return data

def _safe_id(value):
    if not isinstance(value,str) or not SAFE_ID.fullmatch(value):
        raise ValueError("Invalid catalog identifier")
    return value

def family_state(family:str)->str:
    import parameter_system
    if any(f==family for f,_ in parameter_system.SOURCE_INDEX):
        return "native_source"
    return "design_only"

@lru_cache(maxsize=1)
def _form_index():
    import parameter_system
    import engine
    native={}
    published={}
    for family,form in parameter_system.SOURCE_INDEX:
        native.setdefault(family,[]).append(form)
    for a in engine.MANIFEST["assets"]:
        if a.get("reviewed") is True and a.get("public_url"):
            published[a["family"]]=published.get(a["family"],0)+1
    return native,published


def search(query:str, limit:int=MAX_RESULTS, offset:int=0)->dict:
    import parameter_system
    if not isinstance(query,str) or not query.strip() or len(query)>120:
        raise ValueError("Query must be 1–120 characters")
    query=unquote(query)
    if any(ord(ch)<32 for ch in query):
        raise ValueError("Invalid query")
    query=normalized(query)
    if not query:raise ValueError("Empty search query")
    if type(limit) is not int or not 1<=limit<=MAX_RESULTS:
        raise ValueError("Search limit outside bound")
    if type(offset) is not int or not 0<=offset<=MAX_SEARCH_OFFSET:
        raise ValueError("Search offset outside bound")
    terms=query.replace("_"," ").split()[:8]
    alias=PHRASE_ALIASES.get(query,"")
    native_index,published_index=_form_index()
    candidates=[]
    for row in inventory()["families"]:
        family=row["family"]
        category=row["category"]
        name_zh=normalized(row.get("name_zh",""))
        name_en=normalized(row.get("name_en",family.replace("_"," ")))
        label=normalized(row.get("category_zh",""))
        family_words=family.replace("_"," ")
        aliases=[normalized(x) for x in ZH_ALIASES.get(family,())]
        native=native_index.get(family,[])
        candidate=row.get("candidate_forms",())
        names=[n.replace("_"," ") for n in (*native,*candidate)]
        name_hits=(query==name_zh or query==name_en or query==family_words
                   or query==family)
        named_alias=(alias==family or query in aliases)
        score=(200 if name_hits else 0)+(180 if named_alias else 0)
        # A strict semantic name match wins over broad category relevance.
        if query in (name_zh,name_en,family_words,family):score+=50
        if query==family.replace("_"," "):score+=20
        if family.startswith(query.replace(" ","_")):score+=24
        match_sources=[name_zh,name_en,family_words,*aliases]
        for text in match_sources:
            if query and query in text:score+=14
        score+=8*sum(query in text for text in names)
        # If the query targets an exact Family or localized name, do not let
        # category-only hits drown it out (e.g. 餐桌 -> mug).
        if score==0:
            if query in label:score=1
            elif terms and all(any(term in text for text in match_sources)
                               for term in terms):score=5
        if score<=0:continue
        published=published_index.get(family,0)
        candidates.append((-score,family,{
            "family":family,"category":category,
            "name_zh":row.get("name_zh",""),"name_en":row.get("name_en",""),
            "state":"published" if published else ("native_source" if native else "design_only"),
            "native_form_count":len(native),"published_tiers":published,
            "form_discovery_uri":f"interior://catalog/family/{family}/0",
        }))
    candidates.sort(key=lambda t:(t[0],t[1]))
    total=len(candidates)
    selected=[x[-1] for x in candidates[offset:offset+limit]]
    next_offset=offset+limit if offset+limit<total else None
    return {"query":query,"results":selected,"returned":len(selected),
            "total":total,"offset":offset,"next_offset":next_offset,
            "has_more":next_offset is not None,"max_results":MAX_RESULTS}

def family(family:str, offset:int=0)->dict:
    import parameter_system
    from engine import TIERS
    family=_safe_id(family)
    if type(offset) is not int or offset<0 or offset>1000000:
        raise ValueError("Invalid offset")
    identity=next((r for r in inventory()["families"] if r["family"]==family),None)
    if identity is None: raise ValueError("Unknown family")
    native=set(_form_index()[0].get(family,[]))
    forms=sorted(native | set(identity.get("candidate_forms",[])))
    page=forms[offset:offset+MAX_FORMS_PAGE]
    return {"family":family,"category":identity["category"],
            "forms":[{"form":form,
                "state":"published" if any(a.get("reviewed") and a.get("public_url") for a in TIERS.get((family,form),()))
                   else ("native_source" if (family,form) in parameter_system.SOURCE_INDEX else "design_only"),
                "schema_uri":f"interior://catalog/form/{family}/{form}"} for form in page],
            "total":len(forms),"offset":offset,
            "next_offset":offset+MAX_FORMS_PAGE if offset+MAX_FORMS_PAGE<len(forms) else None}

def form(family:str, form:str)->dict:
    import parameter_system
    from engine import CloudError
    family=_safe_id(family);form=_safe_id(form)
    if (family,form) in parameter_system.SOURCE_INDEX:
        return parameter_system.parameter_contract(family,form)
    found=next((row for row in inventory()["families"] if row["family"]==family),None)
    if found and form in found.get("candidate_forms",()):
        return {"family":family,"form":form,"state":"design_only",
                "native_geometry":False,"published_tiers":0,
                "reason":"No audited Blender generator or renderable parameter schema yet"}
    raise ValueError("Unknown source or candidate Form")
