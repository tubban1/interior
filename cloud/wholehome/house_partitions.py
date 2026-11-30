"""Physical interior walls from the shared analytic RoomGraph, never invented rooms.

Opening offsets use the lexicographically smaller physical endpoint as origin.
Only authored passages are cut; egress and construction compliance are separate.
"""
from __future__ import annotations
import math
import re
from shapely.geometry import LineString
from .curved_geometry import Primitive, CurveError
from .curved_mesh import wall_mesh


class _OpenWall:
    is_open = True
    coordinate_basis = 'derived_from_analytic_room_boundary'

    def __init__(self, raw):
        self.part = Primitive.parse(raw)
        self.primitives = [self.part]
        self.perimeter_cm = self.part.length_cm()
        self.reverse = tuple(round(x, 6) for x in self.part.start) > tuple(round(x, 6) for x in self.part.end)

    def anchor(self, distance):
        target = self.perimeter_cm-distance if self.reverse else distance
        lo, hi = 0., 1.
        for _ in range(35):
            t = (lo+hi)/2
            if self.part.length_cm(t) < target: lo = t
            else: hi = t
        t = 0. if target <= 1e-8 else 1. if target >= self.perimeter_cm-1e-8 else (lo+hi)/2
        tx,ty = self.part.tangent(t)
        if self.reverse: tx,ty = -tx,-ty
        return {'point_cm':tuple(round(x,6) for x in self.part.point(t)), 'outward_normal':(round(ty,9),round(-tx,9))}

    def opening(self, offset, width, **kwargs):
        if offset < 0 or offset+width >= self.perimeter_cm:
            raise CurveError('HOUSE_PARTITION_OPENING_RANGE','opening must fit within one physical partition')


def build(graph, opening_specs, *, height, elevation, envelope, excluded):
    if not isinstance(opening_specs,list) or len(opening_specs)>128:
        raise CurveError('HOUSE_PARTITION_OPENINGS_INVALID','partition_openings must contain at most 128 openings')
    walls={w['id']:w for w in graph['walls'] if len(w['spaces'])==2}
    # A one-sided edge must be an exterior edge, not an unmatched interior
    # seam. This rejects gaps and unsupported partial curved-wall matching.
    for w in graph['walls']:
        trace=LineString(Primitive.parse(w['geometry']).sampled(.25))
        if len(w['spaces'])==1 and trace.difference(envelope.boundary.buffer(.6)).length>1:
            raise CurveError('HOUSE_PARTITION_UNMATCHED','room boundary has an unpaired interior seam')
    grouped={k:[] for k in walls}; seen=set()
    for op in opening_specs:
        if not isinstance(op,dict) or set(op)!={'id','wall_id','kind','offset_cm','width_cm','height_cm','sill_cm'}:
            raise CurveError('HOUSE_PARTITION_OPENING_INVALID','explicit opening fields are required')
        oid=op['id']; wid=op['wall_id']
        if not isinstance(oid,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,39}',oid) or oid in seen or not isinstance(wid,str) or wid not in walls:
            raise CurveError('HOUSE_PARTITION_OPENING_INVALID','opening id must be unique and wall must be a shared interior partition')
        if op['kind'] not in ('door','window','arch','french_window') or any(type(op[k]) not in (int,float) or not math.isfinite(op[k]) for k in ('offset_cm','width_cm','height_cm','sill_cm')):
            raise CurveError('HOUSE_PARTITION_OPENING_INVALID','opening type and finite dimensions required')
        # A real jamb is required at both ends, especially at T junctions.
        if op['offset_cm']<walls[wid]['thickness_cm'] or op['offset_cm']+op['width_cm']>walls[wid]['length_cm']-walls[wid]['thickness_cm']:
            raise CurveError('HOUSE_PARTITION_OPENING_RANGE','opening too close to a partition junction')
        seen.add(oid);grouped[wid].append(op)
    out=[]; passages=[]
    for wid,w in sorted(walls.items()):
        path=_OpenWall(w['geometry'])
        footprint=LineString(path.part.sampled(.25)).buffer(w['thickness_cm']/2,cap_style=2)
        if any(footprint.intersection(p).area>1 for p in excluded):
            raise CurveError('HOUSE_PARTITION_STRUCTURE_COLLISION','physical partition overlaps a structural exclusion')
        if path.part.kind != "line" and min(path.part.rx, path.part.ry)**2/max(path.part.rx, path.part.ry) <= w["thickness_cm"]/2:
            raise CurveError("HOUSE_PARTITION_CURVATURE", "wall thickness exceeds local curvature radius")
        ops=grouped[wid]
        mesh=wall_mesh(path,height_cm=height,thickness_cm=w['thickness_cm'],openings=ops)
        for vertex in mesh['vertices_cm']: vertex[2]+=elevation
        # Expose actual solid centreline spans for plan view and spawn checks.
        spans=[]
        for span in mesh['spans']:
            a,b=span['start_cm'],span['end_cm']
            op = next((op for op in ops if op['id']==span['opening_id']), None)
            if op is None or op['kind']=='window' or op['height_cm']<200 or any(z0<1 and z1>1 for z0,z1 in span['solid_bands_cm']):
                spans.append([list(path.anchor(max(0,a))['point_cm']),list(path.anchor(min(path.perimeter_cm,b))['point_cm'])])
        for op in ops:
            if op['kind']!='window' and op['height_cm']>=200:
                passages.append({'id':op['id'],'wall_id':wid,'between':sorted(w['spaces']),'width_cm':op['width_cm']})
        out.append({'id':wid,'rooms':sorted(w['spaces']),'thickness_cm':w['thickness_cm'],'solid_spans_cm':spans,'offset_origin_cm':list(path.anchor(0)['point_cm']),
                    'length_cm':round(path.perimeter_cm,5),'openings':ops,'mesh':mesh})
    if sum(len(w["mesh"]["triangles"]) for w in out)>12000:
        raise CurveError("HOUSE_PARTITION_MESH_LIMIT", "floor partition mesh exceeds 12,000 triangles")
    return out,passages
