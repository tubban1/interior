"""Pure Python physical and semantic checks. No bpy. Units: centimetres."""
import math
from interior_engine.solver.relations import polygon_contains,issue,wall_basis
from interior_engine.space.layout import roof_height

def overlaps(a,b,epsilon=.02):
    return all(a[0][i]<b[1][i]-epsilon and b[0][i]<a[1][i]-epsilon for i in range(3))

def extents(it):
    x,y,z=it["position_cm"];w,d=it["extent_xy_cm"];bb=it["bbox_cm"]
    return ((x-w/2,y-d/2,z+bb["min"][2]),(x+w/2,y+d/2,z+bb["max"][2]))

def point_in_rect(x,y,rect):
    return rect[0][0]<=x<=rect[1][0] and rect[0][1]<=y<=rect[1][1]

def _opening_guard(w,o,depth):
    t,n=wall_basis(w);a=w["start_cm"];offset=o["offset_cm"];width=o["width_cm"]
    p=[a[0]+t[0]*offset,a[1]+t[1]*offset]
    q=[p[0]+t[0]*width,p[1]+t[1]*width]
    return [p,q,[q[0]+n[0]*depth,q[1]+n[1]*depth],[p[0]+n[0]*depth,p[1]+n[1]*depth]]

def _rect_poly_overlap(rect,poly):
    # AABB projection conservative, includes oblique bay walls.
    pts=[(rect[0][0],rect[0][1]),(rect[0][0],rect[1][1]),(rect[1][0],rect[0][1]),(rect[1][0],rect[1][1])]
    if any(polygon_contains(poly,*pt) for pt in pts):return True
    if any(point_in_rect(*pt,rect) for pt in poly):return True
    return False

def _door_window_blocks(it,box,w,opening):
    o=opening
    guard=_opening_guard(w,o,75 if o["type"]=="door" else 55)
    # Only obstruction in opening's normal protected strip.
    return _rect_poly_overlap(box,guard)

def validate(scene,space,solution,models):
    errors=list(solution.get("errors",[]));warnings=[]
    by_id={it["id"]:it for it in solution.get("items",[])}
    items={it["id"]:it for it in scene.get("items",[])}
    outer=space.get("outline_cm",[]);walls={w["id"]:w for w in space.get("walls",[])}
    if not outer:return {"ok":False,"errors":errors+[issue("INVALID_SPACE","Missing space outline")],"warnings":[]}
    for it in solution.get("items",[]):
        iid=it["id"];pos=it["position_cm"];x,y,z=pos;box=extents(it)
        corners=[(box[a][0],box[b][1]) for a in (0,1) for b in (0,1)]
        if any(not polygon_contains(outer,*p) for p in corners):
            errors.append(issue("OUT_OF_BOUNDS","Object footprint crosses room outline or wall",[iid],reference="outline_cm",suggestion="Move relation away from wall or choose smaller form"))
        mount=it["mount"];relation=it["relation"]
        if mount=="floor" and relation!="attach_to" and abs(box[0][2])>.5:
            errors.append(issue("FLOATING_OR_SUNK","Floor item must touch Z=0",[iid],reference="position_cm.z",suggestion="Use floor relation with z at min bound"))
        if relation=="on":
            dep=it["depends_on"][0];support=models[dep]["metadata"].get("support_surfaces",[])
            if support and dep in by_id:
                top=by_id[dep]["position_cm"][2]+float(support[0].get("surface_height_cm",models[dep]["bbox_cm"]["size"][2]))
                if abs(box[0][2]-top)>.6:
                    errors.append(issue("UNSUPPORTED_ITEM","Item bottom differs from supporting surface",[iid,dep],reference="support_surfaces"))
        if mount in ("surface","host") and relation not in ("on","attach_to"):
            errors.append(issue("NO_SUPPORT","Surface or host-mounted item has no host anchor",[iid],reference="place",suggestion="Use on or attach_to host"))
        if mount in ("wall","ceiling") and relation not in ("wall","zone","walls","relative_to"):
            warnings.append(issue("MOUNT_RELATION","Wall/ceiling item has a non-mount anchor",[iid],reference="place",level="warning"))
        roof_limit=min(roof_height(space["parameters"],px,py) for px,py in corners)
        if box[1][2] > roof_limit+.25:
            errors.append(issue("ROOF_CLEARANCE","Item penetrates roof",[iid],reference="roof_height",suggestion="Use lower form or move toward taller roof"))
        zone=next((zz for zz in space["zones"] if zz["id"]==it["zone"]),None)
        if zone is None:
            warnings.append(issue("NO_ZONE","Item center is not within a zone",[iid],reference="zones",level="warning"))
        elif it["family"] in ("bed","wardrobe") and zone["function"] not in ("sleep","bedroom","multi_use"):
            warnings.append(issue("ZONE_FUNCTION_MISMATCH","Sleeping item outside sleep zone",[iid],reference=zone["id"],level="warning"))
        if mount=="floor" and relation!="attach_to":
            for w in walls.values():
                for o in w["openings"]:
                    if o["type"] in ("door","french_window") and _door_window_blocks(it,box,w,o):
                        errors.append(issue("DOOR_BLOCKED" if o["type"]=="door" else "WINDOW_BLOCKED",
                                           f"Item intrudes into {o['type']} clearance",[iid],reference=w["id"],suggestion="Move item away from opening approach"))
            for f in space["parameters"].get("features",[]):
                if f["type"] not in ("column","built_in","radiator"):continue
                wall=walls.get(f.get("wall"))
                if not wall:continue
                t,n=wall_basis(wall);a=wall["start_cm"];off=float(f.get("offset_cm",0));wid=float(f.get("width_cm",0));dep=float(f.get("depth_cm",0))
                mid=(a[0]+t[0]*(off+wid/2)+n[0]*dep/2,a[1]+t[1]*(off+wid/2)+n[1]*dep/2)
                fw=abs(t[0])*wid+abs(n[0])*dep;fd=abs(t[1])*wid+abs(n[1])*dep
                fb=((mid[0]-fw/2,mid[1]-fd/2,0),(mid[0]+fw/2,mid[1]+fd/2,float(f.get("height_cm",0))))
                if overlaps(box,fb):
                    errors.append(issue("FEATURE_COLLISION","Item intersects fixed feature",[iid],reference=f.get("type"),suggestion="Leave free space beside fixed furniture or column"))
    placed=sorted(solution.get("items",[]),key=lambda z:z["id"])
    for i,a in enumerate(placed):
        for b in placed[i+1:]:
            if a["mount"] in ("wall","ceiling") or b["mount"] in ("wall","ceiling"):continue
            ar=a["relation"];br=b["relation"]
            # Rugs, tablecloths, and intentional surface placement occupy a host.
            if a["id"] in b["depends_on"] and br in ("on","attach_to"):continue
            if b["id"] in a["depends_on"] and ar in ("on","attach_to"):continue
            if a["family"] in ("rug","tablecloth") or b["family"] in ("rug","tablecloth"):continue
            if a["relation"]=="on" and b["relation"]=="on" and a["depends_on"]==b["depends_on"]:
                # Different tabletop pieces still must not collide
                pass
            if overlaps(extents(a),extents(b)):
                errors.append(issue("ITEM_COLLISION","3D bounding boxes overlap",[a["id"],b["id"]],reference="bbox_cm",suggestion="Increase relative distance or use another relation"))
    # Do not confuse feasible geometry with actually fulfilling a requested meal.
    if scene.get("intent",{}).get("activity") in ("dinner","dining","lunch"):
        target=int(scene["intent"].get("people",2))
        chairs=sum(1 for it in placed if it["family"] in ("chair","armchair") and it["relation"] in ("around","relative_to"))
        # A wall-backed banquette is a valid dining seat, not just decoration.
        # Count usable run length at configurable 60 cm per person; the L return
        # contributes only beyond the shared 62 cm corner (no double-count).
        seat_pitch=float(scene["intent"].get("banquette_seat_pitch_cm",60))
        seat_pitch=max(55.,min(65.,seat_pitch))
        bench_seats=0
        for it in placed:
            if it["family"]!="banquette" or it["relation"] not in ("wall","walls","around","relative_to"):continue
            requested=items[it["id"]].get("params",{})
            length=float(requested.get("length",it["bbox_cm"]["size"][0]))
            usable=length+(max(0.,float(requested.get("depth",it["bbox_cm"]["size"][1]))-62.) if it["form"]=="L_corner" else 0.)
            bench_seats+=max(1,int((usable+0.0001)//seat_pitch))
        seats=chairs+bench_seats
        if seats<target:
            warnings.append(issue("DINING_CAPACITY_SHORTFALL",f"Only {seats} dining seats ({chairs} chairs + {bench_seats} banquette) for {target} requested people",reference="intent.people",level="warning",suggestion="Provide enough dining seating or explicitly mark partial fulfillment"))
        if space["parameters"].get("room_function")=="bedroom":
            warnings.append(issue("PARTIAL_UNSUITABLE","Bedroom retains sleeping function; formal dinner intent is only partially suitable",reference="room_function",level="warning",suggestion="Prefer a dining space for a formal meal"))
    # Conservative unobstructed main-path bound. Uses available cross sections,
    # not a regulatory egress/continuous path certification.
    minpath=float(scene.get("intent",{}).get("min_path_cm",80))
    ground=[it for it in placed if it["mount"]=="floor" and it["family"] not in ("rug",) and it["bbox_cm"]["size"][2]>20]
    xs=[p[0] for p in outer];ys=[p[1] for p in outer]
    if len(ground)>1:
        bounds=(min(xs),max(xs),min(ys),max(ys))
        def gap_at(cross,axis):
            lo,hi=(bounds[2],bounds[3]) if axis=="x" else (bounds[0],bounds[1])
            intervals=[]
            for item in ground:
                bb=extents(item)
                if bb[0][0]<=cross<=bb[1][0] if axis=="x" else bb[0][1]<=cross<=bb[1][1]:
                    intervals.append((max(lo,bb[0][1 if axis=="x" else 0]),min(hi,bb[1][1 if axis=="x" else 0])))
            if not intervals:return hi-lo
            intervals.sort();cur=lo;best=0
            for a,b in intervals:best=max(best,a-cur);cur=max(cur,b)
            return max(best,hi-cur)
        cx=(bounds[0]+bounds[1])/2;cy=(bounds[2]+bounds[3])/2
        # Sample multiple room cross-sections; this is a coarse lower-cost safety check.
        widths=[gap_at(cx+(bounds[1]-bounds[0])*f,"x") for f in (-.25,0,.25)]
        widths += [gap_at(cy+(bounds[3]-bounds[2])*f,"y") for f in (-.25,0,.25)]
        if max(widths[:3])+.001<minpath:
            errors.append(issue("PATH_NARROW",f"No sampled unobstructed corridor reaches {minpath:g}cm",reference="intent.min_path_cm",suggestion="Reduce furnishings or use narrower furniture/alternate zone"))
        # At least one main path clear is not proof of door-to-window connectivity.
    return {"ok":not errors,"errors":errors,"warnings":warnings,"count":len(placed),"method":"3D AABB + polygon corners + sampled passage"}
