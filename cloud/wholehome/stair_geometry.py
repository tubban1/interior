"""Straight-flight stair treads from EXPLICIT user/agent geometry.

No fabricated flight from a connector label. A typed flight is bounded by the
validated real-world connector footprint, source/target landings and slab void.
This is a geometry/circulation proof, NOT legal stair-code certification.
"""
from __future__ import annotations
import math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

from .curved_geometry import Boundary, CurveError


def fail(code,message):
    raise CurveError(code,message)


def number(v,name,minimum,maximum):
    if type(v) not in (int,float) or not math.isfinite(v) or not minimum<=v<=maximum:
        fail("INVALID_STAIR_RUN",f"{name}: expected finite number from {minimum} to {maximum}")
    return float(v)


def xy(value,name):
    if not isinstance(value,(list,tuple)) or len(value)!=2:
        fail("INVALID_STAIR_RUN",f"{name} must contain [x,y] cm")
    return [number(value[0],name+".x",-10000000,10000000),
            number(value[1],name+".y",-10000000,10000000)]


def exit_opening(connection,levels_by_id,site):
    """Locate the REAL upper stairwell perimeter crossing for a physical exit.

    No automatic furniture 'door' is created. The returned instruction cuts
    an architectural VOID WALL that the preview otherwise mistakenly treats
    as fully solid even where the verified staircase must open.
    """
    run=connection.get("stair_run")
    if run is None:return None
    upper_id=max((connection["from"],connection["to"]),
                 key=lambda n:levels_by_id[n]["elevation_cm"])
    level=next(x for x in site["storeys"] if x["id"]==upper_id)
    if level["clear_height_cm"]<220:
        fail("STAIR_EXIT_HEADROOM_INVALID","Upper level requires >=220 cm clear height at stair exit")
    path=LineString([xy(run["start_cm"],"stair_run.start_cm"),
                     xy(run["end_cm"],"stair_run.end_cm")])
    upper_landing=Point(xy(connection["to_landing_cm"] if
                          upper_id==connection["to"] else
                          connection["from_landing_cm"],"upper_landing_cm"))
    candidates=[]
    for void in level.get("voids",[]):
        if void["kind"]!="stairs_void":continue
        boundary=Boundary.parse(void["boundary"],min_area_cm2=100)
        contour=boundary.outline_cm(.5)
        if contour[0]!=contour[-1]:contour=contour+[contour[0]]
        border=LineString(contour)
        crossing=path.intersection(border)
        if crossing.is_empty:continue
        if crossing.geom_type=="Point":locations=[crossing]
        elif crossing.geom_type=="MultiPoint":locations=list(crossing.geoms)
        else:
            fail("STAIR_EXIT_NONPOINT",
                 "Stair exit must cross the upper stairwell at a unique point")
        for point in locations:
            distance=point.distance(upper_landing)
            if distance>90:continue
            candidates.append((distance,void["id"],boundary,border,point))
    if not candidates:
        fail("STAIR_EXIT_NOT_FOUND",
             "No upper stairwell perimeter opening meets the real landing")
    candidates.sort(key=lambda row:row[0])
    _,void_id,boundary,border,point=candidates[0]
    # Projection of sampled chords is bounded by the 0.5cm display tolerance.
    # The actual authored boundary remains the analytic curve.
    arc=border.project(point)
    width=number(run["width_cm"],"stair.width_cm",80,220)+15
    offset=arc-width/2
    if offset<0 or offset+width>boundary.perimeter_cm:
        fail("STAIR_EXIT_SEAM_UNSUPPORTED",
             "The passage crosses the closed analytic loop seam")
    cum=0
    for part in boundary.primitives[:-1]:
        cum+=part.length_cm()
        if offset+1e-5<cum<offset+width-1e-5:
            fail("STAIR_EXIT_CORNER_UNSUPPORTED",
                 "Stair passage spans a sharp boundary joint; cannot form a safe cut")
    opening={"id":"stair_exit_"+connection["id"],
             "kind":"door","offset_cm":round(offset,5),
             "width_cm":round(width,5),"sill_cm":0,"height_cm":210}
    # The same analytic wall opening validator gates clear spans.
    boundary.opening(opening["offset_cm"],opening["width_cm"],
                     height_cm=opening["height_cm"],sill_cm=0)
    return {"upper_level_id":upper_id,"void_id":void_id,
            "opening":opening,"crossing_cm":[point.x,point.y],
            "source":"explicit_flight_upper_stairwell_intersection"}


def box_mesh(rows):
    verts=[]
    triangles=[]
    for points,top in rows:
        if len(verts)+8>10000:
            fail("STAIR_MESH_COMPLEXITY","Stair geometry is above complexity limit")
        origin=len(verts)
        for z in (top-3,top):
            for x,y in points:verts.append([x,y,z])
        for a,b,c in (
            (4,5,6),(4,6,7),  # upper tread, walking surface
            (0,2,1),(0,3,2),  # lower tread
            (0,1,5),(0,5,4),
            (1,2,6),(1,6,5),
            (2,3,7),(2,7,6),
            (3,0,4),(3,4,7),
        ):
            triangles.append([origin+a,origin+b,origin+c])
    return {"vertices_cm":verts,"triangles":triangles,
            "source_type":"explicit_verified_stair_run"}


def build(connection,levels_by_id,site):
    """Return one verified straight flight, or None when no run was supplied.

    Validation is performed *after* realworld.audit, not instead of it.
    Descending flights are supported by consistent from/to elevation geometry.
    """
    run=connection.get("stair_run")
    if run is None:
        return None
    if connection.get("kind")!="stair":
        fail("STAIR_RUN_WRONG_CONNECTOR","Only a stair connection can have a stair_run")
    if not isinstance(run,dict) or set(run)!={
            "start_cm","end_cm","width_cm","riser_count"}:
        fail("INVALID_STAIR_RUN","Explicit run requires start_cm, end_cm, width_cm and riser_count")
    start=xy(run["start_cm"],"start_cm")
    end=xy(run["end_cm"],"end_cm")
    width=number(run["width_cm"],"width_cm",80,220)
    risers=run["riser_count"]
    if type(risers) is not int or not 6<=risers<=40:
        fail("INVALID_STAIR_RUN","riser_count must be an integer from 6 to 40")
    dxy=[end[0]-start[0],end[1]-start[1]]
    distance=math.hypot(*dxy)
    if distance<200:
        fail("STAIR_RUN_TOO_SHORT","A stair run must be at least 200 cm")
    tread=distance/risers
    dz=levels_by_id[connection["to"]]["elevation_cm"]-levels_by_id[connection["from"]]["elevation_cm"]
    rise=abs(dz)/risers
    # Bounded structural geometry only; building codes/jurisdiction still
    # require independent approval (handrails, escape dimensions, landings).
    if not 23<=tread<=40 or not 14<=rise<=21:
        fail("STAIR_RISE_GOING_INVALID",
             f"Verified run needs 23–40 cm tread depth and 14–21 cm riser; "
             f"actual: {tread:.2f} / {rise:.2f} cm")
    for key,pt in (("from_landing_cm",start),("to_landing_cm",end)):
        landing=xy(connection.get(key),key)
        if math.dist(pt,landing)>35:
            fail("STAIR_LANDING_DISCONNECTED",
                 f"{key} is over 35 cm from the explicitly drawn stair")
    outline=Polygon(Boundary.parse(connection["footprint"]).outline_cm(0.5))
    if not outline.is_valid or outline.is_empty:
        fail("STAIR_FOOTPRINT_INVALID","Stair connector footprint invalid")
    u=[dxy[0]/distance,dxy[1]/distance]
    normal=[-u[1],u[0]]
    footprints=[]
    vertices=[]
    for i in range(risers):
        p0=[start[0]+dxy[0]*i/risers,start[1]+dxy[1]*i/risers]
        p1=[start[0]+dxy[0]*(i+1)/risers,start[1]+dxy[1]*(i+1)/risers]
        pts=[[p0[0]+normal[0]*width/2,p0[1]+normal[1]*width/2],
             [p1[0]+normal[0]*width/2,p1[1]+normal[1]*width/2],
             [p1[0]-normal[0]*width/2,p1[1]-normal[1]*width/2],
             [p0[0]-normal[0]*width/2,p0[1]-normal[1]*width/2]]
        poly=Polygon(pts)
        if not outline.buffer(0.25).covers(poly):
            fail("STAIR_OUTSIDE_FOOTPRINT",
                 f"Step {i+1} extends outside the validated stairwell footprint")
        z=levels_by_id[connection["from"]]["elevation_cm"]+(i+1)*dz/risers
        footprints.append(poly)
        vertices.append((pts,z))
    # The actual stair must pass through a real upper-floor opening. It is
    # forbidden to walk through an intact slab, even if the connector label
    # itself passed earlier >=50% opening coverage.
    upper_id=max([connection["from"],connection["to"]],
                 key=lambda n:levels_by_id[n]["elevation_cm"])
    upper_z=levels_by_id[upper_id]["elevation_cm"]
    upper=next(x for x in site["storeys"] if x["id"]==upper_id)
    openings=[Polygon(Boundary.parse(x["boundary"],min_area_cm2=100).outline_cm(.5))
              for x in upper.get("voids",[]) if x["kind"] in ("stairs_void","atrium","shaft")]
    opening=unary_union(openings) if openings else Polygon()
    for i,(poly_row,(_,z)) in enumerate(zip(footprints,vertices)):
        # Above this height any intact upper floor has insufficient headroom.
        if i!=risers-1 and upper_z-min(z,upper_z)<210 and not opening.buffer(.25).covers(poly_row):
            fail("STAIR_HEADROOM_BLOCKED",
                 f"Step {i+1} crosses solid upper slab with <210 cm clearance")
    return {
        "schema":"interior.house.stair_run.v1",
        "connector_id":connection["id"],
        "kind":"straight_stair",
        "from":connection["from"],"to":connection["to"],
        "start_cm":start,"end_cm":end,
        "width_cm":width,"riser_count":risers,
        "tread_depth_cm":round(tread,5),
        "riser_height_cm":round(rise,5),
        "bottom_elevation_cm":levels_by_id[connection["from"]]["elevation_cm"],
        "top_elevation_cm":levels_by_id[connection["to"]]["elevation_cm"],
        "mesh":box_mesh(vertices),
        "geometry_status":"parametric_stair_treads_geometry_verified",
        "code_compliance_verified":False,
        "handrails_verified":False,
        "requires_independent_review":True,
    }
