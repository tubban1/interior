"""Pure Python space layout, zone, roof and validation layer; no bpy/mathutils imports."""
import math

def area2(poly):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2

def outline(shell):
    w=float(shell["width"]); d=float(shell["depth"])
    x=w/2; y=d/2
    t=shell["type"]
    if t in ("rect","sloped_attic"):
        return [[-x,-y],[x,-y],[x,y],[-x,y]]
    if t=="L":
        aw=float(shell.get("arm_width",200)); ad=float(shell.get("arm_depth",180))
        if not 0<aw<w or ad<=0: raise ValueError("L arm_width must be less than main width; arm_depth positive")
        if shell.get("corner","right")=="left":
            return [[-x,-y],[x,-y],[x,y],[-x+aw,y],[-x+aw,y+ad],[-x,y+ad]]
        return [[-x,-y],[x,-y],[x,y+ad],[x-aw,y+ad],[x-aw,y],[-x,y]]
    if t=="bay":
        bw=float(shell.get("bay_width",200)); bd=float(shell.get("bay_depth",60))
        if bw>=w or bw<=0 or bd<=0: raise ValueError("Bay width must be positive and less than room width")
        # Three planar glazing faces: left angled, center, right angled.
        if shell.get("bay_side","north")!="north": raise ValueError("bay_side other than north is not yet implemented")
        shoulder=bw/2; face=bw*.68/2
        return [[-x,-y],[x,-y],[x,y],[shoulder,y],[face,y+bd],[-face,y+bd],[-shoulder,y],[-x,y]]
    if t=="polygon":
        edges=shell.get("vertices",[])
        if len(edges)<3: raise ValueError("polygon requires >=3 edge/turn definitions")
        point=[0.,0.]; direction=0.; pts=[]
        for e in edges:
            pts.append(point[:])
            length=float(e["edge_length_cm"])
            point=[point[0]+length*math.cos(math.radians(direction)),point[1]+length*math.sin(math.radians(direction))]
            direction+=float(e["turn_degrees"])
        if math.dist(point,pts[0])>0.05: raise ValueError("polygon is not closed; adjust edges/turns")
        if signed_area(pts)<0: pts.reverse()
        return pts
    raise ValueError("unsupported shell: "+t)

def signed_area(poly):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))/2

def wall_dir(dx,dy):
    if abs(dx)<1e-8: return "east" if dy>0 else "west"
    if abs(dy)<1e-8: return "south" if dx>0 else "north"
    return ("south" if dx>0 else "north")+"_"+("east" if dy>0 else "west")

def roof_height(params,x,y):
    c=params["ceiling"]
    if c["type"]!="sloped": return float(c.get("height_cm",270))
    high=float(c.get("height_cm",270))
    low=float(c.get("low_height_cm",140))
    s=params["shell"]; w=float(s["width"]); d=float(s["depth"])
    side=c.get("slope_to","east")
    u={"east":(x+w/2)/w,"west":(w/2-x)/w,"north":(y+d/2)/d,"south":(d/2-y)/d}[side]
    return high+(low-high)*min(1,max(0,u))

def zones_for(params,polygon):
    s=params["shell"]; t=s["type"]; w=float(s["width"]);d=float(s["depth"])
    x=w/2;y=d/2
    z=[]
    def add(name,function,poly,notes):
        z.append({"id":"zone_%02d"%(len(z)+1),"function":function,
                  "polygon_cm":[[round(v,4) for v in p] for p in poly],
                  "bounds_cm":{"min_x":round(min(p[0] for p in poly),4),"max_x":round(max(p[0] for p in poly),4),
                               "min_y":round(min(p[1] for p in poly),4),"max_y":round(max(p[1] for p in poly),4)},
                  "area_m2":round(area2(poly)/1e4,4),"notes":notes})
    if t=="rect" and params.get("zone_plan")=="living_dining":
        # Virtual functional regions do not imply a wall or opening.
        add("living","living",[[-x,-y],[0,-y],[0,y],[-x,y]],
            "Virtual living zone, no measured divider")
        add("dining","dining",[[0,-y],[x,-y],[x,y],[0,y]],
            "Virtual dining zone, no measured divider")
    elif t=="L":
        aw=float(s.get("arm_width",200));ad=float(s.get("arm_depth",180))
        add("main_living","living",[[-x,-y],[x,-y],[x,y],[-x,y]],"Main lounge")
        mn=(-x if s.get("corner","right")=="left" else x-aw)
        add("alcove","secondary",[[mn,y],[mn+aw,y],[mn+aw,y+ad],[mn,y+ad]],"L extension usable by A4")
    elif t=="bay":
        bw=float(s.get("bay_width",200)); bd=float(s.get("bay_depth",60)); b=bw/2; f=bw*.68/2
        add("bedroom","sleep",[[-x,-y],[x,-y],[x,y],[-x,y]],"Main sleeping area")
        add("bay_seating","reading",[[-b,y],[b,y],[f,y+bd],[-f,y+bd]],"Three-facet window alcove")
    elif t=="sloped_attic":
        add("tall_side","work",[[-x,-y],[0,-y],[0,y],[-x,y]],"Higher ceiling; place desk")
        add("low_side","lounging",[[0,-y],[x,-y],[x,y],[0,y]],"Low ceiling; place low sofa/cushions")
    elif t=="rect" and params.get("room_function")=="dining":
        add("dining","dining",[[-x,-y],[x-100,-y],[x-100,y],[-x,y]],"Long narrow dining zone")
        add("window_end","daylight",[[x-100,-y],[x,-y],[x,y],[x-100,y]],"Near east end glazing")
    else: add("main",params.get("room_function","multi_use"),polygon,"Unpartitioned main space")
    return z

def validate(params,walls):
    problems=[]; lookup={w["id"]:w for w in walls}
    def error(code,msg,fix,ref=None):
        problems.append({"code":code,"message":msg,"suggestion":fix,"reference":ref})
    for i,o in enumerate(params.get("openings",[])):
        wall=lookup.get(o["wall"])
        if not wall:
            error("UNKNOWN_WALL","Opening wall missing","Choose one of "+",".join(lookup),i);continue
        off=float(o["offset_cm"]); wid=float(o["width_cm"]); h=float(o["height_cm"]);sill=float(o.get("sill_cm",0))
        if off<0 or wid<=0 or off+wid>wall["length_cm"]+.0001:
            error("OPENING_OUTSIDE_WALL","Opening does not fit "+wall["id"],
                  "Set offset_cm + width_cm <= "+str(wall["length_cm"]),i)
        t=off/max(1e-6,wall["length_cm"])
        mid=(off+wid/2)/max(1e-6,wall["length_cm"])
        start=wall["start_cm"];end=wall["end_cm"]
        for frac in (t,mid,min(1,(off+wid)/max(1e-6,wall["length_cm"]))):
            px=start[0]+(end[0]-start[0])*frac; py=start[1]+(end[1]-start[1])*frac
            if sill+h>roof_height(params,px,py)+.01:
                error("OPENING_TOO_TALL","Opening exceeds local roof","Reduce opening height/sill, or move toward high roof",i);break
        if o["type"]=="door" and sill!=0: error("DOOR_SILL","Door sill should be zero","Set sill_cm to 0",i)
    by_wall={}
    for i,o in enumerate(params.get("openings",[])):by_wall.setdefault(o["wall"],[]).append((float(o["offset_cm"]),float(o["offset_cm"])+float(o["width_cm"]),i))
    for wall, segs in by_wall.items():
        segs.sort()
        for a,b in zip(segs,segs[1:]):
            if b[0]<a[1]-.001: error("OPENINGS_OVERLAP","Openings overlap on "+wall,"Move or narrow openings",b[2])
    for i,f in enumerate(params.get("features",[])):
        if f.get("wall") not in lookup:error("UNKNOWN_FEATURE_WALL","Feature wall missing","Choose an existing wall",i)
        elif float(f.get("offset_cm",0))+float(f.get("width_cm",0))>lookup[f["wall"]]["length_cm"]+.01:
            error("FEATURE_OUTSIDE_WALL","Feature extends beyond wall","Reduce width or offset",i)
        for st,ed,oi in by_wall.get(f.get("wall"),[]):
            if f.get("type") in ("column","radiator") and max(st,float(f.get("offset_cm",0)))<min(ed,float(f.get("offset_cm",0))+float(f.get("width_cm",0))):
                # Windows above radiator may be valid; only door collisions are hard errors.
                if params["openings"][oi]["type"]=="door":
                    error("DOOR_FEATURE_COLLISION","Fixture overlaps door","Move fixture or door",i)
    return {"ok":not problems,"errors":problems,"warnings":[],"wall_count":len(walls)}


def _schema_error(code, path, problem, suggestion):
    return {"code":code,"message":f"{path}: {problem}","suggestion":suggestion,"reference":path}

def schema_errors(params):
    """stdlib-only runtime schema checks. Keeps Blender and third-party modules out."""
    from pathlib import Path
    import json, re
    schema=json.loads((Path(__file__).resolve().parents[2]/"schema"/"space.v1.json").read_text(encoding="utf-8"))
    errs=[]
    def add(code,path,why,fix):
        errs.append(_schema_error(code,path,why,fix))
    def check(value, spec, path):
        typ=spec.get("type")
        valid={"object":lambda v:isinstance(v,dict),
               "array":lambda v:isinstance(v,list),
               "string":lambda v:isinstance(v,str),
               "number":lambda v:isinstance(v,(int,float)) and not isinstance(v,bool),
               "integer":lambda v:isinstance(v,int) and not isinstance(v,bool)}
        if typ in valid and not valid[typ](value):
            add("INVALID_TYPE",path,"Expected "+typ,"Use the declared schema type")
            return
        if "enum" in spec and value not in spec["enum"]:
            code="UNKNOWN_SHELL" if path=="shell.type" else "ENUM_VIOLATION"
            add(code,path,"Value not in supported enum","Choose "+", ".join(map(str,spec["enum"])))
        if typ in ("number","integer"):
            if "minimum" in spec and value<spec["minimum"]:
                add("OUT_OF_RANGE",path,"Value below minimum","Use >= "+str(spec["minimum"]))
            if "maximum" in spec and value>spec["maximum"]:
                add("OUT_OF_RANGE",path,"Value above maximum","Use <= "+str(spec["maximum"]))
        if typ=="string" and "pattern" in spec and not re.fullmatch(spec["pattern"],value):
            add("PATTERN_MISMATCH",path,"String does not match schema","Use a valid identifier or format")
        if typ=="object":
            for key in spec.get("required",[]):
                if key not in value:
                    add("MISSING_REQUIRED",path+"."+key if path else key,"Required field is absent","Provide "+key)
            for key,val in value.items():
                prop=spec.get("properties",{}).get(key)
                p=path+"."+key if path else key
                if prop is not None:check(val,prop,p)
                elif spec.get("additionalProperties") is False:
                    add("UNEXPECTED_FIELD",p,"Unknown field","Remove this field")
        if typ=="array":
            if len(value)<spec.get("minItems",0):
                add("ARRAY_TOO_SHORT",path,"Too few entries","Add required entries")
            if "maxItems" in spec and len(value)>spec["maxItems"]:
                add("ARRAY_TOO_LONG",path,"Too many entries","Reduce entry count")
            for i,v in enumerate(value):
                check(v,spec.get("items",{}),f"{path}[{i}]")
    check(params,schema,"")
    if not isinstance(params,dict):return errs
    sh=params.get("shell",{})
    ce=params.get("ceiling",{})
    if params.get("zone_plan")=="living_dining" and (
            not isinstance(sh,dict) or sh.get("type")!="rect" or
            params.get("room_function")!="multi_use"):
        add("INVALID_ZONE_PLAN","zone_plan",
            "Dual functional zoning requires rectangular multi_use room",
            "Use rect+multi_use or omit zone_plan")
    if isinstance(sh,dict):
        t=sh.get("type")
        req={"L":["arm_width","arm_depth"],"bay":["bay_width","bay_depth"],"polygon":["vertices"]}.get(t,[])
        for k in req:
            if k not in sh:add("MISSING_REQUIRED","shell."+k,"Required for shell "+str(t),"Supply "+k)
        if t=="L" and isinstance(sh.get("arm_width"),(int,float)) and isinstance(sh.get("width"),(int,float)) and sh["arm_width"]>=sh["width"]:
            add("SHELL_GEOMETRY","shell.arm_width","Arm must be narrower than room","Reduce arm_width")
        if t=="bay" and isinstance(sh.get("bay_width"),(int,float)) and isinstance(sh.get("width"),(int,float)) and sh["bay_width"]>=sh["width"]:
            add("SHELL_GEOMETRY","shell.bay_width","Bay must be narrower than room","Reduce bay_width")
    if isinstance(ce,dict) and ce.get("type")=="sloped":
        for k in ("low_height_cm","slope_to"):
            if k not in ce:add("MISSING_REQUIRED","ceiling."+k,"Required for sloped roof","Supply "+k)
    return errs

def derive(params):
    preflight=schema_errors(params)
    if preflight:
        return {"id":params.get("id","space") if isinstance(params,dict) else "space",
                "parameters":params,"outline_cm":[],"walls":[],"zones":[],
                "floor_area_m2":0,"usable_floor_area_m2":0,
                "validation":{"ok":False,"errors":preflight,"warnings":[],"wall_count":0}}
    polygon=outline(params["shell"])
    walls=[]
    for i,(a,b) in enumerate(zip(polygon,polygon[1:]+polygon[:1])):
        dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
        wid="wall_"+chr(65+i) if i<26 else "wall_"+str(i+1)
        attached=[{"index":j,"type":o["type"],"offset_cm":o["offset_cm"],"width_cm":o["width_cm"],
                   "height_cm":o["height_cm"],"sill_cm":o.get("sill_cm",0)}
                  for j,o in enumerate(params.get("openings",[])) if o["wall"]==wid]
        walls.append({"id":wid,"start_cm":[round(c,4) for c in a],"end_cm":[round(c,4) for c in b],
                      "length_cm":round(length,4),"orientation":wall_dir(dx,dy),
                      "angle_deg":round((math.degrees(math.atan2(dy,dx))+180)%360,4),
                      "openings":attached})
    zs=zones_for(params,polygon)
    floor_area=round(area2(polygon)/1e4,4)
    col_area=sum(float(f.get("width_cm",0))*float(f.get("depth_cm",0))/1e4 for f in params.get("features",[]) if f["type"] in ("column","built_in"))
    return {"id":params.get("id","space"),"parameters":params,"outline_cm":polygon,"walls":walls,"zones":zs,
            "floor_area_m2":floor_area,"usable_floor_area_m2":round(max(0,floor_area-col_area),4),
            "validation":validate(params,walls)}
