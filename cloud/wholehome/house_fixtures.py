"""Conservative installation of published, unscaled models on explicit hosts.

Install only where the source proves the host geometry and physical bounds.
No assertion of load capacity, electrical work, functioning hinges or code.
"""
from __future__ import annotations
import math
import re
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate, translate
from .curved_geometry import CurveError
from .furnish import engine
from .house_partitions import _OpenWall


def fail(code,msg):raise CurveError(code,msg)


def build(specs, *, shell, graph, usable, partitions, facade, floor_items, elevation, height):
    if not isinstance(specs,list) or len(specs)>40:fail('FIXTURE_LIMIT','At most 40 authored fixtures per storey')
    if not specs:return [],[],set()
    rooms={r['id']:Polygon(r['outline_render_cm']) for r in (graph or {}).get('rooms',[])}
    assets={a['id']:a for a in engine.MANIFEST['assets'] if a.get('reviewed') is True and a.get('public_url')}
    hosts={f'exterior_{i+1}':(p,None,20) for i,p in enumerate(shell.primitives)}
    for wall in partitions:
        raw=next(w['geometry'] for w in graph['walls'] if w['id']==wall['id'])
        hosts[wall['id']]=(_OpenWall(raw).part,wall,wall['thickness_cm'])
    occupied=[(x['id'],Polygon(x['footprint_cm']),elevation,elevation+x['height_cm']) for x in floor_items]
    floors={x['id']:x for x in floor_items}; ids=set(floors); mounted=[]; solids=[]; closed=set()
    openings={}
    for op in facade:openings[(f"exterior_{op['segment_index']+1}",op['id'])]=op
    for w in partitions:
        for op in w['openings']:openings[(w['id'],op['id'])]=op
    installed_openings=set()
    for s in specs:
        if not isinstance(s,dict):fail('FIXTURE_INVALID','Fixture requires explicit fields')
        kind=s.get('mount')
        common={'id','room_id','asset_id','mount'}
        fields={'ceiling':{'position_cm','rotation_deg'},'surface':{'host_id','surface_name','position_cm','rotation_deg'},'wall':{'wall_id','offset_cm','bottom_cm'},'opening':{'wall_id','opening_id'}}
        if not isinstance(kind,str) or kind not in fields or set(s)!=common|fields[kind]:fail('FIXTURE_INVALID','Unsupported mount or missing attachment fields')
        iid=s['id']; room=s['room_id']; a=assets.get(s['asset_id']) if isinstance(s['asset_id'],str) else None
        if not isinstance(iid,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,39}',iid) or iid in ids or not isinstance(room,str) or room not in rooms or not a:fail('FIXTURE_INVALID','Unique id, existing room and reviewed asset required')
        expected='wall' if kind=='opening' else kind
        if a.get('mount')!=expected or a.get('metadata',{}).get('mount')!=expected:fail('FIXTURE_MOUNT','Asset mount mismatch')
        b=a['bbox'];lo=b['min'];hi=b['max']
        if kind in ('ceiling','surface'):
            pos=s['position_cm'];yaw=s['rotation_deg']
            if not isinstance(pos,list) or len(pos)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in pos) or type(yaw) not in (int,float) or not math.isfinite(yaw) or abs(yaw)>360:fail('FIXTURE_INVALID','Finite XY and rotation required')
            x,y=pos
            p=translate(rotate(box(lo[0],lo[1],hi[0],hi[1]),yaw,origin=(0,0)),x,y)
            if not usable.buffer(-10).covers(p) or not rooms[room].covers(p):fail('FIXTURE_OUTSIDE','Fixture outside usable room')
            if kind=='ceiling':
                if abs(hi[2])>.01 or elevation+height+lo[2]<elevation+200:fail('FIXTURE_HEADROOM','Ceiling model requires verified top anchor and 200 cm headroom')
                z=elevation+height
            else:
                host=floors.get(s['host_id']) if isinstance(s['host_id'],str) else None
                if not host or host['room_id']!=room:fail('FIXTURE_HOST','Surface host must be existing floor item in room')
                hasset=assets[host['asset_id']]
                surface=next((v for v in hasset['metadata'].get('support_surfaces',[]) if v.get('name')==s['surface_name']),None)
                if not surface or not all(k in surface for k in ('center_cm','size_cm','surface_height_cm')) or surface.get('kind')!='top':fail('FIXTURE_HOST','Explicit measured top support surface required')
                cx,cy,_=surface['center_cm'];w,d=surface['size_cm']
                support=translate(rotate(box(cx-w/2,cy-d/2,cx+w/2,cy+d/2),host['rotation_deg'],origin=(0,0)),*host['position_cm'][:2])
                if not support.covers(p):fail('FIXTURE_HOST','Model exceeds measured support surface')
                z=host['position_cm'][2]+surface['surface_height_cm']-lo[2]
        else:
            wid=s['wall_id']; host=hosts.get(wid) if isinstance(wid,str) else None
            if not host:fail('FIXTURE_HOST','Unknown wall')
            primitive,wall,thickness=host
            if primitive.kind!='line':fail('FIXTURE_CURVED_HOST','Rigid products require a straight physical host')
            start,end=primitive.start,primitive.end
            if wall and tuple(start)>tuple(end):start,end=end,start
            length=math.dist(start,end);tx=(end[0]-start[0])/length;ty=(end[1]-start[1])/length
            if kind=='opening':
                op=openings.get((wid,s['opening_id'])) if isinstance(s['opening_id'],str) else None
                if not op or op.get('kind') not in ('door','window') or a['family']!=op['kind']:fail('FIXTURE_HOST','Door or window product must match an authored opening')
                if abs((hi[0]-lo[0])-op['width_cm'])>.02 or abs((hi[2]-lo[2])-op['height_cm'])>.02 or hi[1]-lo[1]>thickness+.02:fail('FIXTURE_PRODUCT_FIT','Exact reviewed model envelope must match opening; no scaling')
                if (wid,op['id']) in installed_openings:fail('FIXTURE_HOST','Opening already has an installed product')
                installed_openings.add((wid,op['id']))
                offset=op['offset_cm']+op['width_cm']/2
                x=start[0]+tx*offset;y=start[1]+ty*offset
                nx,ny=-ty,tx
                if not any(rooms[room].covers(Point(x+sign*nx*(thickness/2+5),y+sign*ny*(thickness/2+5))) for sign in (-1,1)):fail('FIXTURE_HOST','Opening does not border selected room')
                yaw=math.degrees(math.atan2(ty,tx))
                # Center exact mesh bounds inside the opening, including asymmetric handles.
                dx=(lo[0]+hi[0])/2;dy=(lo[1]+hi[1])/2
                x-=tx*dx-ty*dy;y-=ty*dx+tx*dy
                z=elevation+op['sill_cm']-lo[2]
                if op['kind']=='door':closed.add((wid,op['id']))
            else:
                offset=s['offset_cm'];bottom=s['bottom_cm']
                if any(type(v) not in (int,float) or not math.isfinite(v) for v in (offset,bottom)):fail('FIXTURE_INVALID','Finite offset and bottom required')
                if a['family'] in ('window','door'):fail('FIXTURE_HOST','Use opening installation for doors and windows')
                if offset+lo[0]<1 or offset+hi[0]>length-1:fail('FIXTURE_HOST','Model exceeds wall segment')
                half=max(abs(lo[0]),abs(hi[0]))
                if any(key[0]==wid and op['offset_cm']<offset+half and op['offset_cm']+op['width_cm']>offset-half and op['sill_cm']<bottom+hi[2]-lo[2] and op['sill_cm']+op['height_cm']>bottom for key,op in openings.items()):fail('FIXTURE_OPENING','Wall mount intersects an opening')
                px=start[0]+tx*offset;py=start[1]+ty*offset
                # local +Y is rear; orient it toward the selected room's wall.
                nx,ny=-ty,tx
                if rooms[room].covers(Point(px+nx*(thickness/2+5),py+ny*(thickness/2+5))):
                    tx,ty=-tx,-ty;nx,ny=-nx,-ny
                if not rooms[room].covers(Point(px-nx*(thickness/2+5),py-ny*(thickness/2+5))):fail('FIXTURE_HOST','Wall does not border selected room')
                if offset-max(abs(lo[0]),abs(hi[0]))<1 or offset+max(abs(lo[0]),abs(hi[0]))>length-1:fail('FIXTURE_HOST','Model exceeds wall segment')
                x=px-nx*(thickness/2+hi[1]+.1);y=py-ny*(thickness/2+hi[1]+.1);yaw=math.degrees(math.atan2(ty,tx));z=elevation+bottom-lo[2]
            p=translate(rotate(box(lo[0],lo[1],hi[0],hi[1]),yaw,origin=(0,0)),x,y)
            if kind=='wall' and (not rooms[room].buffer(.02).covers(p) or not usable.buffer(.02).covers(p)):fail('FIXTURE_OUTSIDE','Mounted model intrudes into excluded geometry')
        # Non-opening fixtures may not protrude into any physical partition,
        # including the perpendicular wall at a junction.
        if kind!='opening' and any(p.intersection(LineString(span).buffer(w['thickness_cm']/2,cap_style=2)).area>.02 for w in partitions for span in w['solid_spans_cm']):fail('FIXTURE_STRUCTURE','Fixture intersects partition')
        bottom=z+lo[2];top=z+hi[2]
        if bottom<elevation-.02 or top>elevation+height+.02:fail('FIXTURE_HEIGHT','Fixture exceeds vertical envelope')
        if any(min(top,qhi)-max(bottom,qlo)>.01 and p.intersection(q).area>.01 for _,q,qlo,qhi in occupied):fail('FIXTURE_COLLISION','Installed model intersects another model')
        ids.add(iid);occupied.append((iid,p,bottom,top))
        if bottom<elevation+200 and kind!='opening':solids.append((iid,p))
        if kind=='opening' and a['family']=='door':solids.append((iid,p))
        mounted.append(dict(id=iid,room_id=room,asset_id=a['id'],family=a['family'],form=a['form'],params=a['params'],glb_url=a['public_url'],glb_sha256=a['glb_sha256'],position_cm=[x,y,z],rotation_deg=yaw,footprint_cm=[list(v) for v in list(p.exterior.coords)[:-1]],height_cm=hi[2]-lo[2],mount=kind,z_range_cm=[bottom,top],blocks_walk=bottom<elevation+200 and (kind!='opening' or a['family']=='door'),source=s))
    return mounted,solids,closed
