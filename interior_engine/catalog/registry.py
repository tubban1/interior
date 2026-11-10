"""Strict local model registry. Parameters follow item.v1.json; only numeric overflows are clamped."""
import importlib,json, pathlib, re, math, hashlib, pkgutil
from dataclasses import dataclass
from interior_engine.catalog.modeling import bounds

SCHEMA_PATH=pathlib.Path(__file__).resolve().parents[2]/"schema"/"item.v1.json"
_REGISTRY={}
_LOADED=False
def number(name,default,minimum,maximum,description):
    return {"type":"number","default":default,"minimum":minimum,"maximum":maximum,"description":description,"unit":"cm"}
def choice(default,values,description):
    return {"type":"string","enum":list(values),"default":default,"description":description,"unit":"unitless"}

def _validate_descriptor(data):
    """Local subset validator for item.v1 structure. JSON Schema remains the source of declared fields."""
    spec=json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    missing=set(spec["required"])-set(data)
    unknown=set(data)-set(spec["properties"])
    if missing or unknown:raise ValueError("Item schema fields missing/unknown: "+str((missing,unknown)))
    for name in ("family","form"):
        patt=spec["properties"][name]["pattern"]
        if not re.fullmatch(patt,data[name]):raise ValueError("Invalid "+name)
    if data["version"]!="1.0":raise ValueError("Invalid schema version")
    md=spec["properties"]["metadata"]
    if set(md["required"])-set(data["metadata"]):raise ValueError("Missing required metadata")
    if not data["layout_rules"]:raise ValueError("No layout rules")
    allowed=spec["properties"]["params"]["additionalProperties"]["properties"]
    for name,p in data["params"].items():
        if not name or not (set(("type","default","description"))<=p.keys()):raise ValueError("Invalid param "+name)
        if set(p)-set(allowed):raise ValueError("Undeclared parameter descriptor keys")
        t=p["type"];v=p["default"]
        if t not in ("number","integer","boolean","string"):raise ValueError("Unknown type")
        if (t in ("number","integer") and (isinstance(v,bool) or not isinstance(v,(int,float)))) or (t=="string" and not isinstance(v,str)) or (t=="boolean" and not isinstance(v,bool)):raise ValueError("Default/type mismatch")
        if "minimum" in p and v<p["minimum"]:raise ValueError("Default below minimum")
        if "maximum" in p and v>p["maximum"]:raise ValueError("Default above maximum")
        if "enum" in p and v not in p["enum"]:raise ValueError("Invalid enum default")

def register(family,form,generate,params,metadata,layout_rules,thumbnail=None,catalog_label_params=None):
    key=(family,form)
    if key in _REGISTRY:raise ValueError("Duplicate registration "+str(key))
    if thumbnail is None:
        defaults={key:val['default'] for key,val in params.items()}
        raw=json.dumps({'family':family,'form':form,'params':defaults},sort_keys=True,separators=(',',':'),ensure_ascii=False)
        digest=hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]
        thumbnail=f'output/catalog/thumbnails/{family}_{form}_{digest}.png'
    spec={"version":"1.0","family":family,"form":form,"generator":generate.__module__+":"+generate.__name__,"params":params,"metadata":metadata,"layout_rules":layout_rules,"thumbnail":thumbnail}
    if catalog_label_params is not None:
        bad=[k for k in catalog_label_params if k not in params]
        if bad:raise ValueError("catalog_label_params names unknown params: "+", ".join(bad))
        spec["catalog_label_params"]=list(catalog_label_params)
    _validate_descriptor(spec)
    _REGISTRY[key]=(spec,generate)
    return spec

def load_builtin():
    global _LOADED
    if not _LOADED:
        # Auto-discover every catalog/items/<family>.py that exposes install(register).
        # Sorted by module name so registration order (and thus output) is deterministic.
        items_dir=pathlib.Path(__file__).resolve().parent/"items"
        for name in sorted(m.name for m in pkgutil.iter_modules([str(items_dir)])):
            if name.startswith("_"):continue
            mod=importlib.import_module("interior_engine.catalog.items."+name)
            if callable(getattr(mod,"install",None)):mod.install(register)
        _LOADED=True

def get(family,form):
    load_builtin()
    if (family,form) not in _REGISTRY:raise KeyError("Unregistered item "+family+"/"+form)
    return _REGISTRY[(family,form)][0]

def list_items(family=None):
    load_builtin()
    return [spec for (f,form),(spec,gen) in sorted(_REGISTRY.items()) if family is None or f==family]

def normalize(spec,raw):
    if not isinstance(raw,dict):raise TypeError("params must be a JSON object")
    unknown=set(raw)-set(spec["params"])
    if unknown:raise ValueError("Unknown parameters: "+", ".join(sorted(unknown)))
    actual={};notes=[]
    for k,d in spec["params"].items():
        v=raw.get(k,d["default"]); t=d["type"]
        if t in ("number","integer"):
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise TypeError(k+" must be finite "+t)
            if t=="integer" and not isinstance(v,int):raise TypeError(k+" must be integer")
            before=v
            v=max(d.get("minimum",-math.inf),min(d.get("maximum",math.inf),v))
            if t=="integer":v=int(v)
            if before!=v:notes.append({"param":k,"requested":before,"actual":v,"reason":"clamped_to_range"})
        elif t=="string":
            if not isinstance(v,str):raise TypeError(k+" must be string")
        elif t=="boolean":
            if not isinstance(v,bool):raise TypeError(k+" must be boolean")
        if "enum" in d and v not in d["enum"]:raise ValueError(k+" invalid enum choice: "+str(v))
        actual[k]=v
    return actual,notes

def generate(family,form,raw_params,instance_id=None):
    load_builtin()
    spec,fn=_REGISTRY[(family,form)]
    actual,notes=normalize(spec,raw_params)
    ob=fn(actual)
    ob.name=instance_id or family+"_"+form
    ob["interior_family"]=family;ob["interior_form"]=form
    ob["interior_params"]=json.dumps(actual,sort_keys=True,separators=(",",":"))
    ob["interior_mount"]=spec["metadata"]["mount"]
    measured=bounds(ob)
    meta=dict(spec["metadata"]);meta["bbox_cm"]=measured
    # Generic hook: a generator may store parameter-dependent metadata (e.g. light_sources)
    # as a JSON string in ob["interior_dynamic_metadata"]; it overrides the static defaults.
    if "interior_dynamic_metadata" in ob.keys():
        meta.update(json.loads(ob["interior_dynamic_metadata"]))
    return ob,{"version":"1.0","family":family,"form":form,"actual_params":actual,"clamps":notes,"bbox_cm":measured,"metadata":meta,"layout_rules":spec["layout_rules"],"thumbnail":spec["thumbnail"]}
