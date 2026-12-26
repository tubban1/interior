"""Deterministic, versioned Global → Trait → Family → Form compiler.

Never infer geometry: a Form's generator binding must be a real, explicitly
registered Blender callable; new inputs remain design-only until independently
validated. Existing 223 source Form descriptors round-trip byte-for-byte
semantically, including defaults, bounds, enum, units, and descriptions.

The compiled representation avoids storing complete Form Schemas:
- semantic parameters: one global base definition per compatible identity
- traits: reusable groups of semantic parameter IDs
- family profiles: common fields/overrides
- form recipes: only field names and deltas, plus generator reference
This compiler is pure Python and safe in the Vercel request path.
"""
from __future__ import annotations
from collections import Counter,defaultdict
import copy,hashlib,json,re

VERSION=1
# Declared capability vocabulary. Adding a genuine capability is a reviewed
# metadata operation, not a new MCP tool or per-Form custom API.
TRAIT_PATTERNS={
    "geometry.dimensions":r"(width|depth|height|length|diameter|radius|thickness|size|span|reach|drop|clearance|offset|overhang|leg_height)",
    "geometry.layout":r"(angle|orientation|direction|side|position|slope|curve|pitch|tilt|rotation|corner|alignment)",
    "geometry.modules":r"(count|number|quantity|rows|columns|segments|modules|panels|shelves|drawers|dividers|seats|tiers|leaves)",
    "structure.frame":r"(frame|base|legs|support|chassis|shell|structure|mount|bracket|profile|rail)",
    "mechanism.motion":r"(hinge|fold|slide|extend|open|close|swing|pull|roll|retract|adjust|mechanism|stroke)",
    "material.upholstery":r"(fabric|upholstery|cushion|padded|padding|seam|tuft|soft)",
    "material.finish":r"(wood|finish|material|color|colour|palette|texture|coating|surface|glass|metal|paint)",
    "lighting.electrical":r"(power|light|lamp|led|bulb|voltage|current|temperature|lumen|brightness|beam|watts)",
    "utility.appliance":r"(capacity|volume|cool|heat|burner|vent|duct|pump|water|pipe|drain|tank|motor|battery)",
    "design.detail":r"(style|pattern|trim|groove|edge|handle|knob|rim|ornament|seed|detail|rib)",
}
def canonical(obj)->bytes:
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")
def digest(obj)->str:
    return hashlib.sha256(canonical(obj)).hexdigest()
def trait_for(key:str)->str:
    # Deterministic first-match priority. New attribute types require a
    # vocabulary review; no silent free-form runtime parameter execution.
    for trait,pattern in TRAIT_PATTERNS.items():
        if re.search(pattern,key,re.I):return trait
    return "model.other"

def _diff(base:dict, target:dict)->dict:
    # __remove_fields__ is a compiler-owned sentinel, never accepted as a
    # user-defined parameter descriptor. It supports Form variants where
    # an inherited enum/bound is deliberately absent. Values compare by
    # canonical bytes so 44 and 44.0 stay distinct, matching digest().
    delta={key:copy.deepcopy(value) for key,value in target.items()
           if key not in base or canonical(base[key])!=canonical(value)}
    removed=sorted(set(base)-set(target))
    if removed:delta["__remove_fields__"]=removed
    return delta

def _overlay(base:dict, delta:dict)->dict:
    out=copy.deepcopy(base)
    for key,value in delta.items():
        if key!="__remove_fields__":out[key]=copy.deepcopy(value)
    for key in delta.get("__remove_fields__",()):
        out.pop(key,None)
    return out

def _choose(rows:list[dict])->dict:
    c=Counter(canonical(d) for d in rows)
    key=sorted(c,key=lambda x:(-c[x],x))[0]
    return json.loads(key)

def compile_registry(source:dict)->dict:
    forms=source.get("forms",[])
    if source.get("schema_version")!=1 or not isinstance(forms,list) or not forms:
        raise ValueError("Expected Blender source registry v1")
    # Identical names with different types/units cannot be merged. Explicit
    # semantic identity includes type and unit; future domain namespace may
    # further refine 'same spelling, different meaning' cases.
    variants=defaultdict(set)
    by_name=defaultdict(list)
    for f in forms:
        if not isinstance(f.get("params"),dict) or not f["params"]:
            raise ValueError("Empty native Form parameter schema")
        for k,d in f["params"].items():
            if not re.fullmatch(r"[a-z][a-z0-9_]*",k):
                raise ValueError("Unsafe parameter name: "+k)
            signature=(d["type"],d.get("unit","unitless"))
            variants[k].add(signature)
            by_name[(k,*signature)].append((f["family"],d))
    # Semantic collision defense: a common property name is not a global
    # concept if its allowed choices vary between Families. Scope that
    # parameter to the Family while retaining *exact* Form overrides.
    # New independent domains require a reviewed explicit source change.
    scoped=set()
    for sig,rows in by_name.items():
        families={f for f,_ in rows}
        enums={tuple(d.get("enum",())) for _,d in rows}
        if len(families)>1 and len(enums)>1 and any(enums):
            scoped.add(sig)
    def pid(name:str,desc:dict,family:str)->str:
        typ,unit=desc["type"],desc.get("unit","unitless")
        name_id=name if len(variants[name])==1 else f"{name}::{typ}::{unit}"
        if (name,typ,unit) in scoped:
            return f"{name_id}::family::{family}"
        return name_id
    values=defaultdict(list)
    for f in forms:
        for k,d in f["params"].items():
            values[pid(k,d,f["family"])].append((k,d,f["family"]))
    global_params={}
    for sid,rows in sorted(values.items()):
        name=rows[0][0]
        descs=[d for _,d,_ in rows]
        base=_choose(descs)
        kind,unit=base["type"],base.get("unit","unitless")
        global_params[sid]={
            "name":name,"type":kind,"unit":unit,"trait":trait_for(name),
            "scope":"family" if "::family::" in sid else "global",
            "base":base,
        }
    byfamily=defaultdict(list)
    for f in forms:byfamily[f["family"]].append(f)
    family_profiles={}
    form_recipes={}
    for family,arr in sorted(byfamily.items()):
        # Shared keys are inherited; for differing defaults/ranges use a
        # deterministic family baseline and store only Form overrides.
        common=set.intersection(*(set(f["params"]) for f in arr))
        fields={}
        for key in sorted(common):
            signatures={pid(key,f["params"][key],family) for f in arr}
            if len(signatures)!=1:continue
            sid=next(iter(signatures))
            baseline=_choose([f["params"][key] for f in arr])
            globalbase=global_params[sid]["base"]
            fields[key]={"ref":sid,"override":_diff(globalbase,baseline)}
        family_traits=sorted({global_params[pid(k,v,family)]["trait"] for f in arr for k,v in f["params"].items()})
        family_profiles[family]={"traits":family_traits,"shared":fields}
        for f in sorted(arr,key=lambda r:r["form"]):
            form_key=family+"/"+f["form"]
            if form_key in form_recipes:raise ValueError("Duplicate Form: "+form_key)
            recipe_fields={}
            for key,val in sorted(f["params"].items()):
                sid=pid(key,val,family)
                inherited=fields.get(key)
                if inherited and inherited["ref"]==sid:
                    base=_overlay(global_params[sid]["base"],inherited["override"])
                    delta=_diff(base,val)
                    if delta:recipe_fields[key]={"override":delta}
                else:
                    base=global_params[sid]["base"]
                    recipe_fields[key]={"ref":sid,"override":_diff(base,val)}
            form_recipes[form_key]={
                "generator":f["generator"],
                "param_keys":sorted(f["params"]),
                "delta":recipe_fields,
                "schema_sha256":digest(f["params"]),
            }
    trait_library={}
    for name in sorted({row["trait"] for row in global_params.values()}):
        trait_library[name]={"parameter_refs":sorted(pid for pid,row in global_params.items()
                                                     if row["trait"]==name)}
    result={"version":VERSION,"source_sha256":digest(source),
        "source_blender_version":source.get("blender_version"),
        "global_parameters":global_params,"traits":trait_library,
        "families":family_profiles,"forms":form_recipes,
        "metrics":{"forms":len(forms),"families":len(family_profiles),
                   "semantic_parameter_specs":len(global_params),
                    "trait_count":len(trait_library),
                   "family_scoped_semantic_specs":sum(p["scope"]=="family" for p in global_params.values()),
                   "form_override_fields":sum(len(r["delta"]) for r in form_recipes.values()),
                   "full_source_parameter_occurrences":sum(len(f["params"]) for f in forms)}}
    return result

def resolve(compiled:dict,family:str,form:str)->dict:
    if compiled.get("version")!=VERSION:raise ValueError("Unknown compiler version")
    form_key=family+"/"+form
    if form_key not in compiled["forms"]:
        raise KeyError(form_key)
    family_profile=compiled["families"][family]
    recipe=compiled["forms"][form_key]
    output={}
    for key in recipe["param_keys"]:
        part=recipe["delta"].get(key)
        inherited=family_profile["shared"].get(key)
        if part and "ref" in part:
            ref=part["ref"]
            value=copy.deepcopy(compiled["global_parameters"][ref]["base"])
        elif inherited:
            ref=inherited["ref"]
            value=copy.deepcopy(compiled["global_parameters"][ref]["base"])
            value=_overlay(value,inherited["override"])
        else:
            raise ValueError("Unbound compiled parameter: "+form_key+"/"+key)
        if part:value=_overlay(value,part.get("override",{}))
        if value.get("type")!=compiled["global_parameters"][ref]["type"]:
            raise ValueError("Incompatible compiled parameter type")
        output[key]=value
    if digest(output)!=recipe["schema_sha256"]:
        raise ValueError("Parameter Schema hash mismatch: "+form_key)
    return output
