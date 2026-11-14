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

HERE=Path(__file__).resolve().parent
SAFE_ID=re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{0,80}$")
MAX_RESULTS=8
MAX_FORMS_PAGE=12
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


def search(query:str, limit:int=MAX_RESULTS)->dict:
    import parameter_system
    from engine import TIERS
    if not isinstance(query,str) or not query.strip() or len(query)>120:
        raise ValueError("Query must be 1–120 characters")
    query=unquote(query)
    if any(ord(ch)<32 for ch in query):
        raise ValueError("Invalid query")
    query=query.strip().casefold()
    if not query:raise ValueError("Empty search query")
    if not type(limit) is int or not 1<=limit<=MAX_RESULTS:
        raise ValueError("Search limit outside bound")
    terms=query.replace("_"," ").split()[:8]
    native_index,published_index=_form_index()
    candidates=[]
    for row in inventory()["families"]:
        family=row["family"]
        category=row["category"]
        label=row.get("category_zh","")
        aliases=ZH_ALIASES.get(family,())
        form_names=native_index.get(family,[])
        haystack=" ".join((family.replace("_"," "),category.replace("_"," "),label,*aliases,
                           *(n.replace("_"," ") for n in form_names),
                           *(n.replace("_"," ") for n in row.get("candidate_forms",())))).casefold()
        # Exact Family name and token matches are strongly preferred to a
        # broad category match. Retrieval never infers 'published'.
        exact=query in (family, family.replace("_"," "))
        score=(120 if exact else 0)+(35 if family.startswith(query.replace(" ","_")) else 0)
        score+=20*sum(term in family.replace("_"," ") for term in terms)
        score+=6*sum(term in haystack for term in terms)
        if query in haystack and query not in family:score+=10
        if score<=0:continue
        native=form_names
        published=published_index.get(family,0)
        candidates.append((score,-len(family),family,{
            "family":family,"category":category,
            "state":"published" if published else ("native_source" if native else "design_only"),
            "native_form_count":len(native),"published_tiers":published,
            "form_discovery_uri":f"interior://catalog/family/{family}/0",
        }))
    candidates.sort(key=lambda t:(-t[0],-t[1],t[2]))
    return {"query":query,"results":[a[-1] for a in candidates[:limit]],
            "returned":min(limit,len(candidates)),
            "has_more":len(candidates)>limit,"max_results":MAX_RESULTS}

def family(family:str, offset:int=0)->dict:
    import parameter_system
    from engine import TIERS
    family=_safe_id(family)
    if type(offset) is not int or offset<0 or offset>1000000:
        raise ValueError("Invalid offset")
    identity=next((r for r in inventory()["families"] if r["family"]==family),None)
    if identity is None: raise ValueError("Unknown family")
    forms=sorted(f for ff,f in parameter_system.SOURCE_INDEX if ff==family)
    if not forms:
        forms=identity.get("candidate_forms",[])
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
