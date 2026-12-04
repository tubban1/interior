"""Explicit analytic facade openings and bounded, per-storey clearance audit.

A doorway is an opening void, not a door product or certified exterior landing.
The clearance audit is a geometric connected-component check, not egress law.
"""
from __future__ import annotations
import math
import re
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from .curved_geometry import CurveError
from .curved_mesh import wall_mesh


def build(shell, specs, *, height, elevation, excluded, partitions, include_mesh=True):
    if not isinstance(specs,list) or len(specs)>128:
        raise CurveError('HOUSE_FACADE_INVALID','facade_openings must be an array of at most 128 entries')
    lengths=[p.length_cm() for p in shell.primitives]
    starts=[sum(lengths[:i]) for i in range(len(lengths))]
    openings=[]; details=[]; ids=set()
    for op in specs:
        if not isinstance(op,dict) or set(op)!={'id','segment_index','kind','offset_cm','width_cm','height_cm','sill_cm'}:
            raise CurveError('HOUSE_FACADE_INVALID','explicit opening fields required')
        oid=op['id']; i=op['segment_index']
        if not isinstance(oid,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,39}',oid) or oid in ids or type(i) is not int or not 0<=i<len(lengths):
            raise CurveError('HOUSE_FACADE_INVALID','unique opening id and valid segment_index required')
        if op['kind'] not in ('window','door','arch','french_window') or any(type(op[k]) not in (int,float) or not math.isfinite(op[k]) for k in ('offset_cm','width_cm','height_cm','sill_cm')):
            raise CurveError('HOUSE_FACADE_INVALID','opening kind and finite dimensions required')
        offset=op['offset_cm']; width=op['width_cm']
        if offset<20 or not 0<width<=5000 or offset+width>lengths[i]-20:
            raise CurveError('HOUSE_FACADE_RANGE','opening must fit inside one analytic facade segment with jambs')
        absolute=starts[i]+offset
        detail=shell.opening(absolute,width,height_cm=op['height_cm'],sill_cm=op['sill_cm'])
        # Reject opening obstructed by a structural feature or internal partition,
        # using the whole sampled opening trace rather than just the midpoint.
        samples=[shell.anchor(absolute+width*j/ max(1,math.ceil(width/10)))['point_cm'] for j in range(max(1,math.ceil(width/10))+1)]
        footprint=LineString(samples).buffer(10,cap_style=2)
        if any(footprint.intersection(p).area>1 for p in excluded+partitions):
            raise CurveError('HOUSE_FACADE_BLOCKED','opening overlaps structure or partition')
        ids.add(oid)
        openings.append({**{k:op[k] for k in ('id','kind','width_cm','height_cm','sill_cm')},'offset_cm':absolute})
        details.append({**op,'perimeter_offset_cm':absolute,'outline_cm':samples,'midpoint_cm':detail['midpoint']['point_cm'],'outward_normal':detail['midpoint']['outward_normal']})
    if not include_mesh and not openings:
        return None, details
    mesh=wall_mesh(shell,height_cm=height,openings=openings)
    for v in mesh['vertices_cm']:v[2]+=elevation
    return mesh,details


def clearance(usable, graph, partition_solids, facade, *, radius_cm=25):
    # Conservative 50cm diameter walking-body model: inward offset from shell,
    # voids and structural solids, then remove thick partitions and clearance.
    free=usable.buffer(-(10+radius_cm))
    if partition_solids:
        free=free.difference(unary_union(partition_solids).buffer(radius_cm))
    components=([free] if free.geom_type=='Polygon' else [p for p in getattr(free,'geoms',[]) if p.geom_type=='Polygon'])
    components=sorted([p for p in components if not p.is_empty and p.area>1],key=lambda p:(p.bounds,p.area))
    rooms=[]
    for room in (graph or {}).get('rooms',[]):
        poly=Polygon(room['outline_render_cm'])
        parts=[i for i,p in enumerate(components) if p.intersection(poly).area>1]
        rooms.append({'room_id':room['id'],'component_ids':parts})
    doors=[]
    for d in facade:
        if d['kind']=='window' or d['height_cm']<200:continue
        x,y=d['midpoint_cm']; nx,ny=d['outward_normal']
        probe=Point(x-(radius_cm+15)*nx,y-(radius_cm+15)*ny)
        # Actual chord width, not only curved arclength.
        chord=math.dist(d['outline_cm'][0],d['outline_cm'][-1])
        ids=[i for i,p in enumerate(components) if p.covers(probe)] if chord>=2*radius_cm+5 else []
        doors.append({'opening_id':d['id'],'interior_component_ids':ids,'clear_chord_cm':round(chord,4)})
    reachable={i for d in doors for i in d['interior_component_ids']}
    return {'status':'geometric_clearance_only','body_radius_cm':radius_cm,'component_count':len(components),'rooms':rooms,'facade_passages':doors,'all_rooms_connected_to_facade_passage':bool(rooms and reachable and all(r['component_ids'] and set(r['component_ids'])<=reachable for r in rooms)),'egress_verified':False}
