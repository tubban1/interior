"""Deterministic bounded placement of an explicit catalog furnishing program.

The agent selects the desired models and room purposes, not coordinates.
Only accepted exact GLB bounds are persisted; no geometry or asset synthesis.
"""
from __future__ import annotations
import copy
import math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
from . import house_scene, house_facade
from .curved_geometry import CurveError
from .furnish import engine


def resolve(site, requests, *, scope, required_outline_kind):
    source=copy.deepcopy(site)
    initial=copy.deepcopy(source)
    if requests and 'published_floor_furniture' in initial.get('required_features',[]):
        initial['required_features'].remove('published_floor_furniture')
    base=house_scene.build(initial,design_scope=scope,required_outline_kind=required_outline_kind)
    if not requests:return source,base
    assets={a['id']:a for a in engine.MANIFEST['assets'] if a.get('reviewed') is True and a.get('public_url') and a.get('mount')=='floor' and a.get('metadata',{}).get('mount')=='floor'}
    levels={l['id']:l for l in base['levels']}
    pending={}
    for request in requests:
        r=request.model_dump()
        level=levels.get(r['level_id'])
        if not level or r['room_id'] not in {x['id'] for x in level.get('room_graph',{}).get('rooms',[])}:
            raise CurveError('AUTO_FURNITURE_ROOM','Select an existing level and room')
        a=assets.get(r['asset_id'])
        if not a:raise CurveError('AUTO_FURNITURE_ASSET','Select a reviewed published floor asset')
        pending.setdefault(r['level_id'],[]).append((r,a))
    clearance_checks=0
    for level_id, entries in pending.items():
        level=levels[level_id]
        raw=next(l for l in source['storeys'] if l['id']==level_id)
        specs=raw.setdefault('furniture',[])
        if len(specs)+sum(r['count'] for r,_ in entries)>40:
            raise CurveError('AUTO_FURNITURE_LIMIT','At most 40 items per floor')
        usable=Polygon(level['outline_cm']).difference(unary_union([Polygon(x['outline_cm']) for x in level['voids']+level['fixed_obstacles']]))
        graph=level['room_graph']; rooms={r['id']:Polygon(r['outline_render_cm']) for r in graph['rooms']}
        partitions=level['mesh']['partitions']
        walls=[LineString(s).buffer(w['thickness_cm']/2,cap_style=2) for w in partitions for s in w['solid_spans_cm']]
        approaches=[LineString(o['outline_cm']).buffer(75,cap_style=2) for o in level['facade_openings'] if o['kind']!='window' and o['height_cm']>=200]
        from .house_partitions import _OpenWall
        for w in partitions:
            path=_OpenWall(next(x['geometry'] for x in graph['walls'] if x['id']==w['id']))
            for o in w['openings']:
                if o['kind']=='window' or o['height_cm']<200:continue
                n=max(1,math.ceil(o['width_cm']/10))
                approaches.append(LineString([path.anchor(o['offset_cm']+o['width_cm']*i/n)['point_cm'] for i in range(n+1)]).buffer(75,cap_style=2))
        for c in base['vertical_connections']:
            if level_id not in (c['from'],c['to']):continue
            approaches.append(Polygon(c['outline_cm']).buffer(25))
            key='from_landing_cm' if c['from']==level_id else 'to_landing_cm'
            original=next(x for x in source['vertical_connections'] if x['id']==c['id'])
            approaches.append(Point(original[key]).buffer(35))
        solids=[Polygon(x['footprint_cm']) for x in level['furniture']]
        # Conservative exclusion of installed fixtures during search.
        fixture_blocks=[Polygon(x['footprint_cm']) for x in level.get('fixtures',[]) if x['blocks_walk']]
        approaches.extend(Polygon(x['footprint_cm']) for x in level.get('fixtures',[]))
        walls+=fixture_blocks
        keep=unary_union(walls+approaches)
        floor=usable.buffer(-10)
        ids={x['id'] for x in specs}|{x['id'] for x in raw.get('fixtures',[])}
        # Larger items first, stable ordering and bounded candidate search.
        entries.sort(key=lambda pair:(-pair[1]['bbox']['size'][0]*pair[1]['bbox']['size'][1],pair[0]['room_id'],pair[0]['asset_id']))
        before=level['clearance_audit']
        for r,a in entries:
            b=a['bbox'];lo=b['min'];hi=b['max']
            if hi[2]-lo[2]>level['clear_height_cm']:
                raise CurveError('AUTO_FURNITURE_HEIGHT','Model exceeds clear height')
            region=floor.intersection(rooms[r['room_id']])
            if region.is_empty:raise CurveError('AUTO_FURNITURE_NO_FIT','No usable room floor')
            x0,y0,x1,y1=region.bounds
            step=max(20,(x1-x0)/30,(y1-y0)/30)
            angles=(0,90,180,270,45,135,225,315)
            choices=[]
            for angle in angles:
                local=rotate(box(lo[0],lo[1],hi[0],hi[1]),angle,origin=(0,0))
                ax,ay,bx,by=local.bounds
                left,right=x0-ax+1,x1-bx-1
                bottom,top=y0-ay+1,y1-by-1
                if left>right or bottom>top:continue
                nx=max(1,math.ceil((right-left)/step));ny=max(1,math.ceil((top-bottom)/step))
                for i in range(nx+1):
                    for j in range(ny+1):
                        x=round(left+(right-left)*i/nx,3);y=round(bottom+(top-bottom)*j/ny,3)
                        p=translate(local,x,y)
                        if region.covers(p) and (keep.is_empty or p.intersection(keep).area<=.01):
                            # Prefer outer edges, preserving a central walkable zone.
                            choices.append((round(p.distance(region.boundary),4),angle,x,y,p))
            choices.sort(key=lambda c:c[:4])
            for _ in range(r['count']):
                placed=False
                for _,angle,x,y,p in choices:
                    if any(p.distance(q)<10 for q in solids):continue
                    clearance_checks+=1
                    if clearance_checks>1200:raise CurveError('AUTO_FURNITURE_SEARCH_LIMIT','Bounded search exhausted; reduce requested items or provide explicit positions')
                    after=house_facade.clearance(usable,graph,walls+solids+[p],[o for o in level['facade_openings'] if not any(x['mount']=='opening' and x['family']=='door' and x['source']['wall_id']==f"exterior_{o['segment_index']+1}" and x['source']['opening_id']==o['id'] for x in level.get('fixtures',[]))])
                    if after['component_count']>before['component_count'] or any(not room['component_ids'] for room in after['rooms']):continue
                    if before['all_rooms_connected_to_facade_passage'] and not after['all_rooms_connected_to_facade_passage']:continue
                    n=len(ids)+1
                    while 'auto_'+str(n) in ids:n+=1
                    iid='auto_'+str(n);ids.add(iid)
                    specs.append(dict(id=iid,room_id=r['room_id'],asset_id=a['id'],position_cm=[x,y],rotation_deg=angle))
                    solids.append(p);placed=True;break
                if not placed:raise CurveError('AUTO_FURNITURE_NO_FIT',f"Cannot place all requested models in {r['room_id']} without blocking clearance")
    final=house_scene.build(source,design_scope=scope,required_outline_kind=required_outline_kind)
    return source,final
