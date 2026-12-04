"""House authored floor placements, bound to immutable, reviewed GLB tiers.

Use exact manifest bounds and rotation, no arbitrary URLs, generated geometry,
scaling, or unsupported wall/ceiling/support-surface placement.
"""
from __future__ import annotations
import math
import re
from shapely.geometry import Polygon, LineString, box
from shapely.affinity import rotate, translate
from .curved_geometry import CurveError
from .furnish import engine


def build(specs, graph, *, usable, partitions, facade, elevation, height):
    if not isinstance(specs,list) or len(specs)>40:
        raise CurveError('HOUSE_FURNITURE_INVALID','floor furniture requires at most 40 explicit items')
    if not specs: return [], []
    rooms={r['id']:Polygon(r['outline_render_cm']) for r in (graph or {}).get('rooms',[])}
    assets={a['id']:a for a in engine.MANIFEST['assets'] if a.get('reviewed') is True and a.get('public_url')}
    items=[]; solids=[]; ids=set()
    # Keep a real approach space on both sides of every authored passable opening.
    approaches=[LineString(o['outline_cm']).buffer(75,cap_style=2) for o in facade if o['kind']!='window' and o['height_cm']>=200]
    for w in partitions:
        for op in w['openings']:
            if op['kind']=='window' or op['height_cm']<200:continue
            from .house_partitions import _OpenWall
            wall=next(row for row in graph['walls'] if row['id']==w['id'])
            path=_OpenWall(wall['geometry'])
            n=max(1,math.ceil(op['width_cm']/10))
            trace=[path.anchor(op['offset_cm']+op['width_cm']*i/n)['point_cm'] for i in range(n+1)]
            approaches.append(LineString(trace).buffer(75,cap_style=2))
    wall_solids=[LineString(span).buffer(w['thickness_cm']/2,cap_style=2) for w in partitions for span in w['solid_spans_cm']]
    safe_floor=usable.buffer(-10)
    for spec in specs:
        if not isinstance(spec,dict) or set(spec)!={'id','room_id','asset_id','position_cm','rotation_deg'}:
            raise CurveError('HOUSE_FURNITURE_INVALID','explicit id, room_id, published asset_id, position_cm and rotation_deg required')
        iid=spec['id']; room=spec['room_id']; aid=spec['asset_id']; pos=spec['position_cm']; yaw=spec['rotation_deg']
        if not isinstance(iid,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,39}',iid) or iid in ids or not isinstance(room,str) or room not in rooms:
            raise CurveError('HOUSE_FURNITURE_INVALID','unique item id and existing room required')
        if not isinstance(aid,str) or aid not in assets:
            raise CurveError('HOUSE_ASSET_NOT_PUBLISHED','choose a reviewed published asset id from the catalog')
        a=assets[aid]
        if a.get('mount')!='floor' or a.get('metadata',{}).get('mount')!='floor':
            raise CurveError('HOUSE_ASSET_MOUNT_UNSUPPORTED','only floor-mounted assets are currently supported')
        if not isinstance(pos,list) or len(pos)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e7 for x in pos) or type(yaw) not in (int,float) or not math.isfinite(yaw) or abs(yaw)>360:
            raise CurveError('HOUSE_FURNITURE_INVALID','finite centimetre XY and rotation in -360..360 degrees required')
        b=a['bbox']; lo=b['min']; hi=b['max']; item_height=hi[2]-lo[2]
        if item_height>height or item_height<=0:
            raise CurveError('HOUSE_FURNITURE_HEIGHT','published model exceeds floor clear height')
        poly=translate(rotate(box(lo[0],lo[1],hi[0],hi[1]),yaw,origin=(0,0)),*pos)
        if not safe_floor.covers(poly) or not rooms[room].covers(poly) or any(p.intersection(poly).area>0.01 for p in wall_solids):
            raise CurveError('HOUSE_FURNITURE_OUTSIDE','model bounds collide with room, wall or fixed structure')
        if any(p.intersection(poly).area>0.01 for p in approaches):
            raise CurveError('HOUSE_FURNITURE_BLOCKS_OPENING','model blocks an authored doorway approach')
        if any(p.intersection(poly).area>0.01 for _,p in solids):
            raise CurveError('HOUSE_FURNITURE_COLLISION','floor model bounds overlap another item')
        ids.add(iid); solids.append((iid,poly))
        items.append({'id':iid,'room_id':room,'asset_id':aid,'family':a['family'],'form':a['form'],'params':a['params'],'glb_url':a['public_url'],'glb_sha256':a['glb_sha256'],'position_cm':[pos[0],pos[1],elevation-lo[2]],'rotation_deg':yaw,'footprint_cm':[list(p) for p in list(poly.exterior.coords)[:-1]],'height_cm':item_height})
    return items,solids
