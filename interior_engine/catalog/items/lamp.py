"""Lamps: dome pendant, glass-globe pendant, tripod floor lamp, arc floor lamp, ceramic table lamp.

Every lamp is built from turned (lathe) profiles whose corners are rounded at 1-4 mm, so shades,
canopies, sockets and bases read as spun metal / thrown ceramic rather than primitives.
Each lamp has a separately named emitter child ``bulb`` (material Interior/bulb_opal, emission 0
= off) and fabric shades are named ``shade_glow`` (the diffuser that glows at night).
item.json metadata.light_sources carries the measured emitter position, colour temperature and
power (written through ob["interior_dynamic_metadata"], merged by the registry).

Origins: floor / surface lamps stand on z=0, centred on x=y=0. Ceiling pendants: origin is the
ceiling attachment point (canopy top), the lamp hangs down to -Z.
All inputs are centimetres. No random numbers: output is deterministic.
"""
import math, json
import bpy
from mathutils import Vector
from interior_engine.catalog.modeling import root,attach,line,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.materials.pbr import create

LUMEN_PER_WATT=90  # typical warm-white LED filament / opal bulb

# ---------------------------------------------------------------- profile helpers
def _round(points,rad,steps=3):
    """Round every interior corner of an (r,z) polyline with a quadratic fillet of radius ~rad (cm)."""
    if rad<=0 or len(points)<3:return list(points)
    out=[points[0]]
    for i in range(1,len(points)-1):
        A,P,B=Vector(points[i-1]),Vector(points[i]),Vector(points[i+1])
        la,lb=(A-P).length,(B-P).length
        if la<1e-6 or lb<1e-6:continue
        da,db=(A-P)/la,(B-P)/lb
        if da.dot(db)<-.996:  # practically straight
            out.append(points[i]);continue
        r=min(rad,la/2.2,lb/2.2)
        p1,p2=P+da*r,P+db*r
        for k in range(steps+1):
            t=k/steps
            q=p1*(1-t)**2+P*2*(1-t)*t+p2*t*t
            out.append((q.x,q.y))
    out.append(points[-1])
    return out

def _spline(ctrl,n):
    """Catmull-Rom through control (r,z) points -> n+1 smooth samples."""
    pts=[Vector(c) for c in ctrl];pts=[pts[0]]+pts+[pts[-1]]
    segs=len(ctrl)-1;out=[]
    for i in range(n+1):
        u=i/n*segs;k=min(int(u),segs-1);t=u-k
        p0,p1,p2,p3=pts[k],pts[k+1],pts[k+2],pts[k+3]
        q=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
        out.append((max(0.0,q.x),q.y))
    return out

def lathe(parent,part,profile,material,seg=64,thickness_cm=0,subsurf=0):
    """Revolve an (r,z) profile (cm) around Z. Trace the section counter-clockwise (bottom centre ->
    outward -> up -> top centre) for outward normals; r==0 points become poles.
    thickness_cm>0 turns an open profile into a solid shell (Solidify, inward)."""
    verts=[];rings=[]
    for r,z in profile:
        if r<1e-4:
            rings.append([len(verts)]);verts.append((0.0,0.0,z/100))
        else:
            ring=[]
            for k in range(seg):
                a=2*math.pi*k/seg
                ring.append(len(verts));verts.append((r*math.cos(a)/100,r*math.sin(a)/100,z/100))
            rings.append(ring)
    faces=[]
    for a,b in zip(rings,rings[1:]):
        if len(a)==1 and len(b)==1:continue
        if len(a)==1:
            faces+=[(a[0],b[(k+1)%seg],b[k]) for k in range(seg)]
        elif len(b)==1:
            faces+=[(a[k],a[(k+1)%seg],b[0]) for k in range(seg)]
        else:
            faces+=[(a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]) for k in range(seg)]
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
    attach(ob,parent,part)
    for poly in me.polygons:poly.use_smooth=True
    if thickness_cm:
        so=ob.modifiers.new("shell_thickness","SOLIDIFY");so.thickness=thickness_cm/100;so.offset=-1.0
        so.use_even_offset=True
    if subsurf:
        sub=ob.modifiers.new("soft_subdivision","SUBSURF");sub.levels=subsurf;sub.render_levels=subsurf
    me.materials.append(create(material))
    return ob

def rod(parent,part,p0,p1,r0,r1,material,seg=24,end_round=.3):
    """Turned rod from p0 (radius r0) to p1 (radius r1), cm, with rounded ends."""
    v=Vector(p1)-Vector(p0);L=v.length
    prof=_round([(0,0),(r0,0),(r1,L),(0,L)],min(end_round,r0*.6,r1*.6))
    ob=lathe(parent,part,prof,material,seg)
    ob.location=tuple(c/100 for c in p0)
    ob.rotation_mode="QUATERNION";ob.rotation_quaternion=v.normalized().to_track_quat("Z","Y")
    return ob

def ring(parent,part,radius,z,tube,material,seg=64):
    """Torus-like hem / wire ring of tube radius `tube` (cm)."""
    prof=[(radius+tube*math.cos(a),z+tube*math.sin(a)) for a in [-math.pi/2+2*math.pi*k/12 for k in range(13)]]
    return lathe(parent,part,prof,material,seg)

def tube(parent,part,points,radius_mm,material):
    """Like modeling.line() but baked to a mesh, so structural tubes count in the measured bbox."""
    cu=line(parent,part,points,radius_mm,material)
    cu.data.use_fill_caps=True  # 2026-11-11 P2: closed tube ends (no open rims at the cut ends)
    deps=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(cu.evaluated_get(deps))
    data=cu.data;bpy.data.objects.remove(cu);bpy.data.curves.remove(data)
    me.name=part
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
    attach(ob,parent,part)
    for poly in me.polygons:poly.use_smooth=True
    return ob

# ---------------------------------------------------------------- shared lamp parts
def bulb(parent,base_z,down,scale,material="bulb_opal"):
    """A60-like opal bulb, E27 base at base_z, pointing down (pendants) or up. Returns glass centre z."""
    s=scale
    prof=[(0,0),(1.3*s,.15*s),(1.35*s,2.6*s),(1.7*s,3.4*s),(2.3*s,4.7*s),(2.85*s,6.1*s)]
    c=7.4*s;R=3.0*s
    prof+=[(R*math.cos(a),c+R*math.sin(a)) for a in [math.radians(-18+108*k/10) for k in range(11)]]
    prof[-1]=(0,c+R)
    ob=lathe(parent,"bulb",prof,material,48)
    ob.location=(0,0,base_z/100)
    if down:ob.rotation_euler[0]=math.pi
    return base_z-c if down else base_z+c

def socket(parent,top_z,length,radius,material):
    prof=_round([(0,top_z-length),(radius,top_z-length),(radius,top_z),(0,top_z)],.25)
    return lathe(parent,"lamp_socket",prof,material,32)

def canopy(parent,material,r=6.0,h=2.6):
    prof=_round([(0,-h),(r-1.0,-h),(r,-.4),(r,0),(0,0)],.35)
    lathe(parent,"ceiling_canopy",prof,material,64)
    return -h

def drum_shade(parent,zb,height,r_bot,r_top,fabric,hem_material):
    """Open fabric drum / tapered shade (3 mm), rolled hems top and bottom."""
    prof=[(r_bot,zb),(r_bot+(r_top-r_bot)*.5,zb+height*.5),(r_top,zb+height)]
    sh=lathe(parent,"shade_glow",prof,fabric,96,thickness_cm=.3)
    ring(parent,"shade_hem_bottom",r_bot-.1,zb+.15,.32,fabric,96)
    ring(parent,"shade_hem_top",r_top-.1,zb+height-.15,.32,fabric,96)
    ring(parent,"shade_wire_top",r_top-.45,zb+height-.6,.12,hem_material,64)
    # 2026-11-11 P2: the overlapped glue seam of a rolled fabric shade (1 mm proud, 1.2 cm wide),
    # placed toward the back-left so it reads in three-quarter views without facing the room.
    a=math.radians(140);tilt=math.atan2(r_bot-r_top,height)
    rm=(r_bot+r_top)/2+.06;L=math.hypot(height,r_bot-r_top)-.7
    sm=cube(parent,"shade_seam",(1.2,.12,L),(rm*math.cos(a),rm*math.sin(a),zb+height/2),fabric,.4,1)
    sm.rotation_euler=(-tilt,0,a+math.pi/2)
    return sh

def spider(parent,hub_z,hub_r,top_r,top_z,material,arms=3,prefix="spider"):
    for k in range(arms):
        a=2*math.pi*k/arms+math.pi/6
        line(parent,"%s_arm_%d"%(prefix,k),[(hub_r*math.cos(a),hub_r*math.sin(a),hub_z),(top_r*math.cos(a),top_r*math.sin(a),top_z)],1.4,material)

def light_meta(ob,center,kind,direction,p,diffuser,glow):
    ls={"name":"main","object":"bulb","kind":kind,"position_cm":[round(c,2) for c in center],
        "color_temperature_k":p["color_temperature"],"power_w":p["power"],
        "luminous_flux_lm":round(p["power"]*LUMEN_PER_WATT),"glow_objects":glow}
    if direction:ls["direction"]=list(direction)
    if diffuser:ls["diffuser"]=diffuser
    ob["interior_dynamic_metadata"]=json.dumps({"light_sources":[ls]},sort_keys=True,separators=(",",":"))

# ---------------------------------------------------------------- forms
def pendant_dome(p):
    o=root("lamp_pendant_dome")
    D=p["shade_diameter"];R=D/2;H=D*.5;mat=p["shade_material"]
    fit="brass" if mat=="brass" else "metal_dark"
    cz=canopy(o,fit)
    zt=cz-p["drop"]
    line(o,"cord",[(0,0,cz),(0,0,zt+4.2)],3.2,"dark_wood")
    lathe(o,"cord_grip",_round([(0,zt+4),(.55,zt+4),(.55,zt+6.5),(0,zt+6.5)],.15),fit,16)
    # Spun dome: rim with a small rolled-out lip, rising to the neck (traced rim -> neck = outward normals).
    neck=3.3
    prof=[(R+.55,zt-H-.15),(R+.2,zt-H+.05)]
    for i in range(1,25):
        u=1-i/24
        prof.append((neck+(R-neck)*math.sin(u*math.pi/2),zt-H*(1-math.cos(u*math.pi/2))))
    thick=.5 if mat.startswith("ceramic") else .15
    lathe(o,"shade",prof,mat,96,thickness_cm=thick)
    lathe(o,"socket_cap",_round([(0,zt-.6),(neck+.35,zt-.6),(neck+.35,zt+2.6),(1.8,zt+4.1),(0,zt+4.1)],.4),fit,48)
    socket(o,zt-.5,4.0,1.9,"metal_dark")
    s=max(.6,min(1.0,(H-6.0)/10.4))
    c=bulb(o,zt-4.5,True,s)
    light_meta(o,(0,0,c),"spot",(0,0,-1),p,"shade",["bulb"])
    return o

def pendant_globe(p):
    o=root("lamp_pendant_globe")
    D=p["globe_diameter"];R=D/2;fit=p["fitting"]
    cz=canopy(o,fit)
    rn=max(3.6,R*.34)
    zneck=cz-p["drop"]
    c=zneck-math.sqrt(R*R-rn*rn)      # globe centre
    line(o,"cord",[(0,0,cz),(0,0,zneck+4.6)],3.0,"dark_wood")
    # Blown globe: bottom pole -> around -> neck, plus a short rolled collar (3 mm wall).
    a0=math.asin(rn/R)
    prof=[(0,c-R)]
    for i in range(1,33):
        th=math.pi-(math.pi-a0)*i/32   # polar angle from +Z
        prof.append((R*math.sin(th),c+R*math.cos(th)))
    prof.append((rn,zneck+1.0))
    lathe(o,"glass_globe",prof,p["glass"],96,thickness_cm=.3)
    lathe(o,"fitting_cap",_round([(0,zneck-.4),(rn+.7,zneck-.4),(rn+.7,zneck+2.6),(rn*.55,zneck+4.6),(0,zneck+4.6)],.45),fit,64)
    socket(o,zneck-.3,4.0,1.9,fit)
    s=max(.55,min(1.15,(zneck-4.3-c)/7.4))
    bc=bulb(o,zneck-4.3,True,s,"bulb_opal")
    light_meta(o,(0,0,bc),"point",None,p,"glass_globe",["bulb","glass_globe"] if p["glass"]=="glass_opal" else ["bulb"])
    return o

def floor_tripod(p):
    o=root("lamp_floor_tripod")
    Ht=p["height"];D=p["shade_diameter"];R=D/2;wood=p["wood"];fab=p["shade_fabric"]
    hs=round(D*.64,2);zb=Ht-hs
    zc=min(zb-14,Ht*.62)                # collar where the legs gather
    rs=p["leg_spread"];rcol=2.3
    lathe(o,"leg_collar",_round([(0,zc-3),(rcol+.5,zc-3),(rcol+.5,zc+3),(0,zc+3)],.35),"brass",48)
    for k in range(3):
        a=2*math.pi*k/3+math.pi/2
        foot=Vector((rs*math.cos(a),rs*math.sin(a),.9))
        top=Vector((rcol*math.cos(a),rcol*math.sin(a),zc))
        d=(top-foot).normalized()
        rod(o,"leg_%d"%k,foot,top+d*6.5,1.25,1.65,wood,24,.5)
        lathe(o,"foot_pad_%d"%k,_round([(0,0),(1.5,0),(1.5,.9),(0,.9)],.2),"dark_wood",24).location=(foot.x/100,foot.y/100,0)
    zs=zb+hs*.42                       # socket top
    rod(o,"stem",(0,0,zc+2.5),(0,0,zs-4.2),.75,.75,"brass",24,.2)
    socket(o,zs,4.2,2.0,"brass")
    c=bulb(o,zs,False,1.0)
    drum_shade(o,zb,hs,R,R*.94,fab,"brass")
    spider(o,zs+.5,2.3,R*.94-.5,Ht-.6,"brass")
    lathe(o,"spider_hub",_round([(0,zs-.2),(2.6,zs-.2),(2.6,zs+.8),(0,zs+.8)],.2),"brass",32)
    # Cord: out of the collar, down the back leg, then a short run on the floor with an inline switch.
    a=math.pi/2;ux,uy=math.cos(a),math.sin(a)
    pts=[(ux*(rcol+1.2),uy*(rcol+1.2)+0,zc-3)]
    for t in (.25,.5,.75,.97):
        r=rcol+1.2+(rs-rcol)*t
        pts.append((ux*r+1.8,uy*r,zc-3-(zc-3.9)*t))
    pts+=[(ux*(rs+5)+1.8,uy*(rs+5),.35),(ux*(rs+35)+12,uy*(rs+35),.35)]
    line(o,"power_cord",pts,2.6,"dark_wood")
    # Inline switch sits on the cord just past the foot (kept close so the bbox stays honest).
    sw=lathe(o,"inline_switch",_round([(0,0),(1.1,0),(1.1,5),(0,5)],.4),"dark_wood",16)
    t=.25;sx=1.8+(12-1.8)*t;sy=rs+5+30*t
    sw.location=(sx/100,(sy-2.5)/100,.011);sw.rotation_euler=(-math.pi/2,0,-math.atan2(10.2,30))
    light_meta(o,(0,0,c),"point",None,p,"shade_glow",["bulb","shade_glow"])
    return o

def floor_arc(p):
    o=root("lamp_floor_arc")
    Ht=p["height"];reach=p["reach"];D=p["shade_diameter"];R=D/2;H=D*.45
    # Heavy round base, slightly domed, with felt underside.
    lathe(o,"weighted_base",_round([(0,.6),(17,.6),(17,3.4),(13.5,4.6),(3,5.2),(0,5.2)],.5),"metal_dark",96)
    lathe(o,"felt_pad",[(0,0),(16.2,0),(16.2,.6),(0,.6)],"dark_wood",64)
    # Arc: vertical rise, then an elliptical quarter bending over to the shade.
    rise=Ht*.42;top=Ht-.9   # tube centre line; outer top of the arc = height
    pts=[(0,0,5)]+[(0,0,5+(rise-5)*t/4) for t in range(1,5)]
    for i in range(1,25):
        t=i/24*math.pi/2
        pts.append((reach*(1-math.cos(t)),0,rise+(top-rise)*math.sin(t)))
    tip=(reach+4,0,top-1.5)
    pts.append(tip)
    tube(o,"arc_tube",pts,9.0,"brass")
    # Dome shade hanging at the tip.
    hz=top-8;neck=3.0
    tube(o,"drop_tube",[tip,(reach+4,0,hz)],6.0,"brass")
    lathe(o,"socket_cap",_round([(0,hz-1),(neck+.4,hz-1),(neck+.4,hz+1.5),(0,hz+1.5)],.35),"brass",48).location=(( reach+4)/100,0,0)
    prof=[(R+.5,hz-H-.15),(R+.2,hz-H+.05)]
    for i in range(1,25):
        u=1-i/24
        prof.append((neck+(R-neck)*math.sin(u*math.pi/2),hz-H*(1-math.cos(u*math.pi/2))))
    lathe(o,"shade",prof,p["shade_material"],96,thickness_cm=.15).location=((reach+4)/100,0,0)
    socket(o,hz-.8,4.0,1.9,"metal_dark").location=((reach+4)/100,0,0)
    b=bulb(o,hz-4.8,True,max(.6,min(1.0,(H-6.5)/10.4)))
    for ch in o.children:
        if ch.name.split(".")[0].endswith("__bulb"):ch.location.x=(reach+4)/100  # ".001" when several instances exist
    light_meta(o,(reach+4,0,b),"spot",(0,0,-1),p,"shade",["bulb"])
    return o

def table_ceramic(p):
    o=root("lamp_table_ceramic")
    Ht=p["height"];Rb=p["body_diameter"]/2;D=p["shade_diameter"];R=D/2
    hs=round(D*.6,2);zt=Ht-2.4;zb=zt-hs
    hb=min(Ht*.5,zb-4)
    # Thrown ceramic body: unglazed foot ring, full belly, soft shoulder, narrow neck with lip.
    lathe(o,"unglazed_foot",_round([(0,0),(Rb*.56,0),(Rb*.58,.9),(0,.9)],.25),"ceramic",64)
    ctrl=[(Rb*.58,.9),(Rb*.80,hb*.10),(Rb*.98,hb*.30),(Rb*1.0,hb*.42),(Rb*.90,hb*.62),(Rb*.55,hb*.82),(Rb*.30,hb*.93),(Rb*.29,hb*.985),(Rb*.33,hb)]
    body=[(0,.9)]+_spline(ctrl,40)+[(Rb*.31,hb+.3),(0,hb+.3)]
    cb=lathe(o,"ceramic_body",_round(body,.3),p["glaze"],96)
    # 2026-11-14 form QA r1b: the exporter's box projection split this round body into flat-looking
    # bands (baked glaze/normal changed at every axis switch). Author wrap-around UVs in metres
    # (u = angle on a circumference snapped to a whole number of 0.316 m glaze tiles, v = meridian
    # arc length) in the exporter's AUTHORED_UV layer "authored_m", so the glaze runs seamlessly.
    me=cb.data;uvl=me.uv_layers.new(name="authored_m")
    tile=300.0/950.0
    circ=max(1,round(2*math.pi*(Rb/100)/tile))*tile
    zs_=sorted({round(v.co.z,6) for v in me.vertices})
    prof_r={}
    for v in me.vertices:
        k=round(v.co.z,6);prof_r[k]=max(prof_r.get(k,0.0),math.hypot(v.co.x,v.co.y))
    arc={};acc=0.0;prev=None
    for k in zs_:
        if prev is not None:acc+=math.hypot(k-prev,prof_r[k]-prof_r[prev])
        arc[k]=acc;prev=k
    for poly in me.polygons:
        angs=[]
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            angs.append(None if math.hypot(co.x,co.y)<1e-6 else math.atan2(co.y,co.x)%(2*math.pi))
        known=[a for a in angs if a is not None]
        ref=known[0] if known else 0.0
        fixed=[]
        for a in angs:
            if a is None:a=sum(known)/len(known) if known else 0.0
            if a-ref>math.pi:a-=2*math.pi
            elif ref-a>math.pi:a+=2*math.pi
            fixed.append(a)
        for li,a in zip(poly.loop_indices,fixed):
            co=me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv=(a/(2*math.pi)*circ,arc[round(co.z,6)])
    lathe(o,"neck_cap",_round([(0,hb+.2),(Rb*.36,hb+.2),(Rb*.30,hb+1.6),(1.1,hb+2.4),(0,hb+2.4)],.3),"brass",48)
    zs=zb+hs*.30
    rod(o,"stem",(0,0,hb+2.2),(0,0,zs-4.0),.55,.55,"brass",20,.15)
    socket(o,zs,4.0,1.9,"brass")
    c=bulb(o,zs,False,.85)
    # Harp: two arms from below the socket up to a saddle and finial above the shade.
    hr=4.2;hz=zs-3.6;sad=zt+.4
    pts=[(-hr,0,hz)]+[(-hr*math.cos(t*math.pi/16),0,sad-4+4*math.sin(t*math.pi/16)) for t in range(0,9)]
    pts+=[(hr*math.sin(t*math.pi/16),0,sad-4+4*math.cos(t*math.pi/16)) for t in range(1,9)]+[(hr,0,hz)]
    line(o,"harp",pts,1.6,"brass")
    lathe(o,"harp_saddle",_round([(0,hz-.6),(hr+.4,hz-.6),(hr+.4,hz+.6),(0,hz+.6)],.2),"brass",32)
    lathe(o,"finial",_round([(0,sad),(.6,sad),(.6,sad+.5)],.1)+[(1.0*math.cos(a),sad+1.0+1.0*math.sin(a)) for a in [math.radians(-80+170*k/8) for k in range(9)]],"brass",32)
    drum_shade(o,zb,hs,R,R*.80,p["shade_fabric"],"brass")
    # 2026-11-14 form QA r1b: on this tapered shade the proud glue-seam strip read as a light stripe
    # in back views; drop it for this form only (drum_shade itself is shared and unchanged).
    for ch in list(o.children):
        if ch.name.split(".")[0].endswith("__shade_seam"):
            me_=ch.data;bpy.data.objects.remove(ch,do_unlink=True)
            if me_ is not None and me_.users==0:bpy.data.meshes.remove(me_)
    line(o,"power_cord",[(0,Rb*.5,.45),(0,Rb*1.05,.4),(2,Rb+8,.4),(6,Rb+20,.4)],2.4,"dark_wood")
    light_meta(o,(0,0,c),"point",None,p,"shade_glow",["bulb","shade_glow"])
    return o

# ---------------------------------------------------------------- registration
def kelvin():
    return {"type":"number","default":2700,"minimum":2200,"maximum":4000,"description":"Bulb correlated colour temperature (written to metadata.light_sources)","unit":"kelvin"}
def watts(default):
    return {"type":"number","default":default,"minimum":2,"maximum":20,"description":"LED bulb electrical power; luminous flux ~%d lm/W"%LUMEN_PER_WATT,"unit":"watts"}

def install(register):
    def meta(box_min,box_max,mount,clear,desc,light):
        size=[round(box_max[i]-box_min[i],2) for i in range(3)]
        return {"bbox_cm":{"min":box_min,"max":box_max,"size":size},"mount":mount,"clearance_cm":clear,
                "support_surfaces":[],"role":"lighting","description":desc,"light_sources":[light]}
    def ls(pos,watt,kind="point",diffuser="shade_glow",glow=("bulb","shade_glow")):
        return {"name":"main","object":"bulb","kind":kind,"position_cm":pos,"color_temperature_k":2700,"power_w":watt,
                "luminous_flux_lm":watt*LUMEN_PER_WATT,"diffuser":diffuser,"glow_objects":list(glow)}
    pend_rules=[{"relation":"ceiling","description":"Canopy (origin) fixed to the ceiling; choose drop so the shade bottom is 65-85 cm above the table top and at least 200 cm above any walkway","room_functions":["dining","living","multi_use"]},
                {"relation":"center","description":"Centred directly above the dining table (one lamp per ~80-90 cm of table length; for 2-3 lamps space them evenly along the long axis)","room_functions":["dining"]}]
    pend_clear={"shade_bottom_above_table":75,"walkway_headroom":200,"shade_to_wall":30}
    register("lamp","pendant_dome",pendant_dome,{
        "shade_diameter":number("shade_diameter",38,25,60,"Dome shade rim diameter (shade height = 0.5 x diameter)"),
        "drop":number("drop",75,30,160,"Cord length from ceiling canopy to the top of the shade"),
        "shade_material":choice("metal_dark",["metal_dark","brass","ceramic","ceramic_sage"],"Spun-metal or glazed-ceramic shade"),
        "color_temperature":kelvin(),"power":watts(8)},
        meta([-19.55,-19.55,-96.88],[19.55,19.55,0],"ceiling",pend_clear,"Dome pendant over a dining table: ceiling canopy, fabric cord, spun-metal or ceramic dome shade, socket and opal bulb. Origin = ceiling point.",ls([0,0,-89.5],8,"spot","shade",("bulb",))),
        pend_rules,catalog_label_params=["shade_diameter","drop","shade_material"])
    register("lamp","pendant_globe",pendant_globe,{
        "globe_diameter":number("globe_diameter",25,15,40,"Blown glass globe diameter"),
        "drop":number("drop",80,30,160,"Cord length from ceiling canopy to the globe neck"),
        "glass":choice("glass",["glass","glass_opal"],"Clear or opal (milky) glass"),
        "fitting":choice("brass",["brass","metal_dark"],"Canopy, gallery and socket finish"),
        "color_temperature":kelvin(),"power":watts(6)},
        meta([-12.5,-12.5,-106.86],[12.5,12.5,0],"ceiling",pend_clear,"Glass globe pendant: ceiling canopy, cord, metal gallery, 3 mm blown globe with a visible bulb. Origin = ceiling point.",ls([0,0,-94.36],6,"point","glass_globe",("bulb",))),
        pend_rules,catalog_label_params=["globe_diameter","drop","glass","fitting"])
    floor_rules=[{"relation":"beside","description":"Beside one end of the sofa or a lounge chair, shade edge 10-25 cm behind / outside the armrest, never in a walkway","room_functions":["living","bedroom","multi_use","attic_study"]},
                 {"relation":"floor","description":"Feet / base stand on the finished floor; cord runs to the nearest wall"}]
    register("lamp","floor_tripod",floor_tripod,{
        "height":number("height",158,135,175,"Overall height to the top of the shade"),
        "shade_diameter":number("shade_diameter",45,35,55,"Drum shade bottom diameter (shade height = 0.64 x diameter)"),
        "leg_spread":number("leg_spread",28,22,36,"Radius of the three-foot footprint"),
        "shade_fabric":choice("linen_oat",["linen_oat","linen","cotton_white"],"Drum shade fabric"),
        "wood":choice("oak",["oak","walnut","dark_wood"],"Leg wood"),
        "color_temperature":kelvin(),"power":watts(9)},
        meta([-26.45,-22.72,0],[26.45,43.09,158.17],"floor",{"walkway":40,"to_wall":5},"Tripod floor lamp: three turned wooden legs gathered by a brass collar, brass stem, linen drum shade with hems and spider, opal bulb, cord with inline switch.",ls([0,0,148.7],9)),
        floor_rules,catalog_label_params=["height","shade_diameter","leg_spread","shade_fabric"])
    register("lamp","floor_arc",floor_arc,{
        "height":number("height",200,170,225,"Height of the top of the arc"),
        "reach":number("reach",150,110,200,"Horizontal reach from the base centre to the shade centre"),
        "shade_diameter":number("shade_diameter",38,30,50,"Dome shade diameter (height = 0.45 x diameter)"),
        "shade_material":choice("brass",["brass","metal_dark","ceramic"],"Dome shade finish"),
        "color_temperature":kelvin(),"power":watts(10)},
        meta([-17,-19.5,0],[173.5,19.5,200],"floor",{"walkway_headroom":195,"base_to_wall":5},"Arc floor lamp: weighted base, brass arc tube reaching over a sofa or chair, hanging dome shade. Shade is on +X.",ls([154,0,178.9],10,"spot","shade",("bulb",))),
        [{"relation":"beside","description":"Base behind or beside the sofa end; arc reaches over the seating so the shade hangs above the coffee table / reading spot, shade bottom 150-175 cm above floor","room_functions":["living","multi_use"]},
         {"relation":"floor","description":"Weighted base on the floor, not in a walkway"}],
        catalog_label_params=["height","reach","shade_diameter","shade_material"])
    register("lamp","table_ceramic",table_ceramic,{
        "height":number("height",54,40,70,"Overall height (base to finial)"),
        "body_diameter":number("body_diameter",19,12,26,"Widest diameter of the ceramic body"),
        "shade_diameter":number("shade_diameter",36,24,45,"Tapered shade bottom diameter (height = 0.6 x diameter)"),
        "glaze":choice("ceramic_sage",["ceramic_sage","ceramic"],"Body glaze"),
        "shade_fabric":choice("linen",["linen","linen_oat","cotton_white"],"Shade fabric"),
        "color_temperature":kelvin(),"power":watts(5)},
        meta([-18.22,-18.22,0],[18.22,18.22,54],"surface",{"top":15,"to_wall":5},"Ceramic table lamp: thrown glazed body with unglazed foot, brass neck, harp and finial, tapered linen shade, opal bulb.",ls([0,0,42.77],5)),
        [{"relation":"on_top","description":"Stands on a side table, nightstand or console (support_surfaces); base fully on the surface, at least 3 cm from its edges","room_functions":["living","bedroom","multi_use","attic_study"]},
         {"relation":"beside","description":"Next to the bed head or the sofa end it serves; pairs symmetrically on two nightstands"}],
        catalog_label_params=["height","body_diameter","shade_diameter","glaze"])
