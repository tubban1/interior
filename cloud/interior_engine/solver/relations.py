"""Deterministic, bpy-free relation solver. All public positions and extents are cm."""
import math
from collections import defaultdict

def issue(code, message, ids=(), reference=None, suggestion="Change placement relation or item size", level="error"):
    return {"code":code,"message":message,"suggestion":suggestion,"item_ids":list(ids),"reference":reference,"level":level}

def polygon_contains(poly,x,y):
    # Boundary is included. Works for concave L and polygon shells.
    for a,b in zip(poly,poly[1:]+poly[:1]):
        dx=b[0]-a[0]; dy=b[1]-a[1]
        cross=(x-a[0])*dy-(y-a[1])*dx
        if abs(cross)<=1e-5 and min(a[0],b[0])-1e-5<=x<=max(a[0],b[0])+1e-5 and min(a[1],b[1])-1e-5<=y<=max(a[1],b[1])+1e-5:
            return True
    inside=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            inside=not inside
    return inside

def bbox_xy(meta,angle):
    size=meta["bbox_cm"]["size"]
    c=abs(math.cos(math.radians(angle)));s=abs(math.sin(math.radians(angle)))
    return (round(size[0]*c+size[1]*s,4),round(size[0]*s+size[1]*c,4))

def wall_basis(w):
    a=w["start_cm"]; b=w["end_cm"]; dist=w["length_cm"]
    t=((b[0]-a[0])/dist,(b[1]-a[1])/dist)
    return t,(-t[1],t[0])

def centroid(poly):
    ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))
    if abs(ar)<1e-7:return [sum(p[0] for p in poly)/len(poly),sum(p[1] for p in poly)/len(poly)]
    cx=sum((a[0]+b[0])*(a[0]*b[1]-b[0]*a[1]) for a,b in zip(poly,poly[1:]+poly[:1]))/(3*ar)
    cy=sum((a[1]+b[1])*(a[0]*b[1]-b[0]*a[1]) for a,b in zip(poly,poly[1:]+poly[:1]))/(3*ar)
    return [cx,cy]

def dependencies(item):
    p=item["place"]
    return [p[k] for k in ("relative_to","around","on","attach_to") if k in p]

def rank(item):
    p=item["place"]
    return 0 if ("wall" in p or "walls" in p or "zone" in p) else 1 if "relative_to" in p else 2 if "around" in p else 3 if "on" in p else 4

def resolve(scene,space,models):
    """models maps item id -> {bbox_cm:{min,max,size}, metadata:{mount,support_surfaces,clearance_cm}}.
    No collision-driven reposition: unaffected items never drift. Conflicts are reported by validate.
    """
    walls={x["id"]:x for x in space["walls"]}
    zones={x["id"]:x for x in space["zones"]}
    items={x["id"]:x for x in scene.get("items",[])}
    problems=[]
    if len(items)!=len(scene.get("items",[])):
        problems.append(issue("DUPLICATE_ID","Item IDs must be unique",reference="items"))
    for it in scene.get("items",[]):
        for dep in dependencies(it):
            if dep not in items:
                problems.append(issue("UNKNOWN_ITEM",f"{it['id']} references missing {dep}",[it["id"]],dep))
        if it["id"] not in models:
            problems.append(issue("MISSING_ITEM_METADATA","Measured item metadata missing",[it["id"]],it["family"]+"/"+it["form"]))
    if problems:return {"ok":False,"items":[],"errors":problems,"movements":[]}
    ordered=[];pending=dict(items)
    while pending:
        ready=[it for it in pending.values() if all(dep in ordered for dep in dependencies(it))]
        if not ready:
            problems.append(issue("CYCLIC_RELATION","Cannot resolve cyclic item anchors",list(sorted(pending))))
            break
        chosen=min(ready,key=lambda i:(rank(i),i["id"]))
        ordered.append(chosen["id"]);del pending[chosen["id"]]
    results={}
    for iid in ordered:
        item=items[iid];p=item["place"];meta=models[iid]
        mount=meta["metadata"].get("mount","floor")
        # Generated parameters carry the contract's own mounting defaults.
        declared=meta.get("actual_params",{})
        base=meta["bbox_cm"];size=base["size"];rotation=0.;x=y=z=0.;reason=""; zoneid=None
        relation=next((v for v in ("wall","walls","zone","relative_to","around","on","attach_to") if v in p),None)
        if relation=="wall" or relation=="walls":
            if relation=="walls":
                ws=p["walls"]
                if len(ws)!=2 or any(q not in walls for q in ws):
                    problems.append(issue("UNKNOWN_WALL","Unknown corner wall", [iid],ws));continue
                a,b=(walls[q] for q in ws)
                corners=[u for u in (a["start_cm"],a["end_cm"]) if any(math.dist(u,v)<.001 for v in (b["start_cm"],b["end_cm"]))]
                if not corners:
                    problems.append(issue("NON_ADJACENT_WALLS","Wall pair does not share a corner",[iid],ws));continue
                center=centroid(space["outline_cm"]);corner=corners[0]
                vx=center[0]-corner[0];vy=center[1]-corner[1]
                if not polygon_contains(space["outline_cm"],corner[0]+vx*.01,corner[1]+vy*.01):
                    vx,vy=0,0
                ax=(1 if vx>=0 else -1);ay=(1 if vy>=0 else -1)
                x=corner[0]+ax*(size[0]/2+p.get("gap_cm",8))
                y=corner[1]+ay*(size[1]/2+p.get("gap_cm",8))
                reason="shared corner of "+",".join(ws)
            else:
                wid=p["wall"]
                if wid not in walls:
                    problems.append(issue("UNKNOWN_WALL","Wall not in derived space",[iid],wid));continue
                wall=walls[wid];t,n=wall_basis(wall)
                rot=math.degrees(math.atan2(n[0],-n[1]))
                rotation=rot
                half=bbox_xy(meta,rotation)
                along=p.get("along","center");gap=p.get("gap_cm",8)
                u=wall["length_cm"]/2 if along=="center" else half[0]/2+gap if along=="start" else wall["length_cm"]-half[0]/2-gap if along=="end" else float(along)
                a=wall["start_cm"]
                x=a[0]+t[0]*u+n[0]*(half[0]*abs(n[0])/2+half[1]*abs(n[1])/2+gap)
                y=a[1]+t[1]*u+n[1]*(half[0]*abs(n[0])/2+half[1]*abs(n[1])/2+gap)
                reason=f"wall {wid} along {along}, gap {gap}cm"
                # A wall item may declare which face its wall_projection_cm is measured to
                # (fraction of bbox depth in front of the back plane). Without an explicit
                # gap_cm the origin is then set so that face sits exactly that far off the wall.
                face=meta["metadata"].get("wall_face_depth_fraction")
                projection=declared.get("wall_projection_cm")
                if mount=="wall" and face is not None and projection is not None and "gap_cm" not in p:
                    off=float(projection)+base["max"][1]-size[1]*float(face)
                    x=a[0]+t[0]*u+n[0]*off
                    y=a[1]+t[1]*u+n[1]*off
                    reason=f"wall {wid} along {along}, face projection {projection}cm"
            if mount=="wall":
                z=float(p.get("height_cm",declared.get("mount_height_cm",150)))-size[2]/2-base["min"][2]
                # A wall item that declares it stands on the floor against the wall (group-05
                # lean-to greenhouse, base datum) keeps its bbox bottom on the floor unless the
                # scene gives an explicit height_cm.
                if meta["metadata"].get("wall_stands_on_floor") and "height_cm" not in p:
                    z=-base["min"][2]
                    reason+=", standing on the floor"
            elif mount=="ceiling":
                # Anchor by actual object-space top, even for nonzero bbox.min.z.
                z=float(space["parameters"]["ceiling"]["height_cm"])-base["max"][2]
        elif relation=="zone":
            zoneid=p["zone"]
            if zoneid not in zones:
                problems.append(issue("UNKNOWN_ZONE","Unknown zone",[iid],zoneid));continue
            zone=zones[zoneid];poly=zone["polygon_cm"];x,y=centroid(poly)
            region=zone["bounds_cm"];at=p.get("at","center")
            dx=region["max_x"]-region["min_x"];dy=region["max_y"]-region["min_y"]
            if at=="editor":
                off=p["offset_cm"]
                x+=off[0];y+=off[1]
            elif at=="window_side":y=min(y+min(dy*.16,25),region["max_y"]-size[1]/2-8)
            elif at=="wall_side":x-=min(dx*.2,45)
            elif at.startswith("corner_"):
                x=region["max_x"]-size[0]/2-10 if at.endswith("e") else region["min_x"]+size[0]/2+10
                y=region["max_y"]-size[1]/2-10 if "n" in at else region["min_y"]+size[1]/2+10
            reason=f"zone {zoneid} at {at}"
            if mount=="ceiling":
                from interior_engine.space.layout import roof_height
                # Keep the existing 8cm clearance but measure from actual local top.
                z=roof_height(space["parameters"],x,y)-base["max"][2]-8
            elif mount=="wall":
                z=float(p.get("height_cm",declared.get("mount_height_cm",150)))-size[2]/2
                if meta["metadata"].get("wall_stands_on_floor") and "height_cm" not in p:
                    z=-base["min"][2]
                    reason+=", standing on the floor"
        else:
            dep=dependencies(item)[0]
            host=results.get(dep)
            if host is None:
                problems.append(issue("UNRESOLVED_ANCHOR","Parent relation unresolved",[iid],dep));continue
            x,y,_=host["position_cm"];rotation=host["rotation_deg"]; zoneid=host["zone"]
            hb=models[dep]["bbox_cm"];hs=bbox_xy(models[dep],host["rotation_deg"])
            if relation=="relative_to":
                side=p.get("side","front")
                default_gap = 40
                if side == "front":
                    default_gap = models[dep].get("actual_params", {}).get("front_clearance_cm", default_gap)
                gap = float(p.get("distance_cm", default_gap))
                half=bbox_xy(meta,rotation)
                # Front is local -Y. Convert to space via host rotation.
                vec={"front":(0,-1),"back":(0,1),"left":(-1,0),"right":(1,0)}[side]
                a=math.radians(host["rotation_deg"]);vx=vec[0]*math.cos(a)-vec[1]*math.sin(a);vy=vec[0]*math.sin(a)+vec[1]*math.cos(a)
                # Relative front/back/left/right are local axes, but the world
                # AABB is rotated. Project both world extents onto the actual
                # movement vector (previously picked Y for front even at 270°).
                host_radius=(abs(vx)*hs[0]+abs(vy)*hs[1])/2
                guest_radius=(abs(vx)*half[0]+abs(vy)*half[1])/2
                dist=host_radius+guest_radius+gap
                x+=vx*dist;y+=vy*dist
                reason=f"{side} of {dep}, {gap}cm gap"
            elif relation=="around":
                n=int(p.get("count",4));k=int(p.get("index",0))
                if k>=n:problems.append(issue("INVALID_INDEX","Seat index exceeds count",[iid],dep));continue
                # For 4 seats, opposing sides of the table in a stable order.
                angle=math.pi*2*k/n
                ax=math.cos(angle);ay=math.sin(angle)
                hosthalf=bbox_xy(models[dep],host["rotation_deg"])
                myhalf=bbox_xy(meta,rotation)
                gap=float(p.get("distance_cm",10))
                x+=ax*(hosthalf[0]/2+myhalf[0]/2+gap)
                y+=ay*(hosthalf[1]/2+myhalf[1]/2+gap)
                rotation=round(math.degrees(math.atan2(-ax,ay)),4)
                reason=f"even around {dep}, index {k}/{n}"
            elif relation=="on":
                support=models[dep]["metadata"].get("support_surfaces",[])
                if not support:
                    problems.append(issue("NO_SUPPORT_SURFACE","Host has no support surface",[iid],dep));continue
                top=float(support[0].get("surface_height_cm",hb["size"][2]))+host["position_cm"][2]
                z=top-base["min"][2]
                at=p.get("at","center")
                if at.startswith("corner_"):
                    x+=(-1 if at.endswith("w") else 1)*max(0,(hs[0]-size[0])/3)
                    y+=(1 if "n" in at else -1)*max(0,(hs[1]-size[1])/3)
                reason=f"surface {support[0].get('name','top')} of {dep}"
            elif relation=="attach_to":
                if mount=="host":
                    z=host["position_cm"][2]+float(models[dep]["bbox_cm"]["size"][2])-base["max"][2]
                reason=f"attached to {dep}"
        # A hanging item may declare the clear drop under it for when no host carries it
        # (hang_clearance_below_cm: group-05 eave items, top-datum bbox). Unless it is attached
        # to or set on a host, its top then sits at the scene's explicit height_cm, else at its
        # measured height plus that clearance, instead of its top origin landing on the floor.
        drop=meta["metadata"].get("hang_clearance_below_cm")
        if mount=="host" and drop is not None and relation not in ("attach_to","on"):
            top=float(p.get("height_cm",size[2]+float(drop)))
            z=top-base["max"][2]
            reason+=f", hanging top at {round(top,4)}cm"
        if relation not in ("zone",) and zoneid is None:
            for zone in space["zones"]:
                if polygon_contains(zone["polygon_cm"],x,y):
                    zoneid=zone["id"];break
        # Face overrides do not store Euler angles in the input.
        face=item.get("rotation")
        if isinstance(face,dict):
            if "yaw_quadrant" in face:
                rotation=face["yaw_quadrant"]*90.
            elif "face_item" in face:
                target=results.get(face["face_item"])
                if target:
                    dx=target["position_cm"][0]-x;dy=target["position_cm"][1]-y
                    if math.hypot(dx,dy)>1:rotation=math.degrees(math.atan2(dx,-dy))
            elif "face_wall" in face and face["face_wall"] in walls:
                target=walls[face["face_wall"]];tx,ty=centroid([target["start_cm"],target["end_cm"]])
                rotation=math.degrees(math.atan2(tx-x,-(ty-y)))
        elif face=="face_center":
            pass
        results[iid]={"id":iid,"family":item["family"],"form":item["form"],"params":item.get("params",{}),
             "position_cm":[round(x,4),round(y,4),round(z,4)],"rotation_deg":round(rotation%360,4),
             "zone":zoneid,"basis":reason,"mount":mount,"bbox_cm":base,"extent_xy_cm":bbox_xy(meta,rotation),
             "relation":relation,"depends_on":dependencies(item)}
    return {"ok":not problems,"items":[results[k] for k in sorted(results)],"errors":problems,"movements":[]}
