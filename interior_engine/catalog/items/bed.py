"""Beds: low wooden platform, upholstered headboard (channel / grid tufting), slatted wood headboard.

Every form shares one layered bedding stack: mattress (piped edge) -> duvet that drapes over the
sides and foot with deterministic folds -> turned-down cuff -> 2-4 shaped pillows.
Axes: +Y is the headboard (wall) side, -Y the foot, mattress centred on x=0,y=0. Inputs in cm.
No random numbers: folds and wrinkles are fixed sine patterns, so output is deterministic.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,soft,line,tapered_leg,cylinder,attach
from interior_engine.catalog.registry import number,choice
from interior_engine.materials.pbr import create

MATTRESS_LEN=200.0
SIZES={"90x200":90,"120x200":120,"150x200":150,"160x200":160,"180x200":180,"200x200":200}

def integer(default,minimum,maximum,description):
    return {"type":"integer","default":default,"minimum":minimum,"maximum":maximum,"description":description,"unit":"unitless"}

def mesh_obj(parent,part,verts,faces,material,subsurf=1,thickness_cm=0):
    me=bpy.data.meshes.new(part)
    me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces)
    me.update()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
    attach(ob,parent,part)
    for poly in me.polygons:poly.use_smooth=True
    if thickness_cm:
        so=ob.modifiers.new("cloth_thickness","SOLIDIFY");so.thickness=thickness_cm/100;so.offset=1.0
    if subsurf:
        sub=ob.modifiers.new("soft_subdivision","SUBSURF");sub.levels=subsurf;sub.render_levels=subsurf
    me.materials.append(create(material))
    return ob

# ---------------------------------------------------------------- cloth
def _profile(s,flat,r,flare=.12):
    """Cloth arc length s from the centre line -> (horizontal offset, drop below top)."""
    if s<=flat:return s,0.0
    arc=math.pi*r/2
    if s<=flat+arc:
        th=(s-flat)/r
        return flat+r*math.sin(th),r*(1-math.cos(th))
    hang=s-flat-arc
    return flat+r+hang*flare,r+hang

def drape(parent,part,W,y_head,y_foot,top_z,drop_side,drop_foot,material,thick=3.5,fold=1.0):
    """Duvet-like sheet lying on a mattress top (z=top_z) between y_head..y_foot,
    hanging drop_side over both long sides and drop_foot over the foot (0 = no foot drape)."""
    r=6.0;half=W/2+1.5
    flat_x=half-r
    sx_max=flat_x+math.pi*r/2+max(0.0,drop_side-r)
    flat_y=(y_head-y_foot)-(r if drop_foot>0 else 0)
    sy_max=flat_y+((math.pi*r/2+max(0.0,drop_foot-r)) if drop_foot>0 else 0)
    nx=max(24,int(2*sx_max/3.2));ny=max(10,int(sy_max/3.2))
    cap=max(drop_side,drop_foot)*1.15
    verts=[]
    for j in range(ny+1):
        q=sy_max*j/ny
        if drop_foot>0:
            yo,dzy=_profile(q,flat_y,r)
        else:
            yo,dzy=q,0.0
        y_row=y_head-yo
        for i in range(nx+1):
            y=y_row
            s=-sx_max+2*sx_max*i/nx
            xo,dzx=_profile(abs(s),flat_x,r)
            x=math.copysign(xo,s) if s else 0.0
            # A coupled corner fold rather than two perpendicular drapes summed into a spike.
            corner = min(1.0, dzx / 14.0) * min(1.0, dzy / 14.0)
            coupled = (dzx ** 2.4 + dzy ** 2.4) ** (1.0 / 2.4)
            gather = .8 * corner * (.5 + .5 * math.sin(0.16 * y_row + 0.11 * x))
            z = top_z - min(coupled + gather, cap)
            # hanging folds: amplitude grows with hang depth, sine along the edge
            hs=max(0.0,dzx-r);hf=max(0.0,dzy-r)
            if hs>0:
                a=fold*1.8*min(1.0,hs/12)*(1.0-.45*corner)
                x+=math.copysign(a*(.6+.4*math.sin(y_row/9.0+1.3))*math.sin(y_row/7.3),s)
                y+=a*.5*math.cos(y_row/6.1)
            if hf>0:
                a=fold*1.8*min(1.0,hf/12)*(1.0-.45*corner)
                y-=a*(.6+.4*math.sin(x/8.0+.7))*math.sin(x/6.7+.4)
                x+=a*.4*math.cos(x/5.9)
            if dzx<.01 and dzy<.01:
                # soft lofted top with low wrinkles, highest along the middle
                # Down-filled loft (2026-11-11 P1): 3-4 cm crown, broad irregular baffles and
                # a few soft diagonal ridges; falls off toward the side roll so edges stay tucked.
                edge=max(0.0,1-(abs(x)/flat_x)**4)
                loft=3.2*edge*(1-.35*(x/half)**2)
                baffle=.9*math.sin(x/17.0+.6)*math.sin(y/21.0+1.1)+.5*math.sin((x+y)/9.5)*math.sin(y/31.0)
                z+=loft+edge*fold*(baffle+.55*math.sin(x/11.0+y/23.0)*math.sin(y/13.0+.8))
            verts.append((x,y,z))
    faces=[]
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i
            faces.append((a,a+1,a+nx+2,a+nx+1))
    ob=mesh_obj(parent,part,verts,faces,material,1,thick)
    # flip so normals face up/out (rows run head->foot, cols left->right)
    ob.data.flip_normals()
    return ob

def pillow(parent,part,w,d,h,center,tilt_deg,material,piping=None):
    """Closed pillow: two superellipse shells sharing a pinched seam, tilted about X toward the headboard."""
    n,m=18,12
    cx,cy,cz=center;t=math.radians(tilt_deg);ct,st=math.cos(t),math.sin(t)
    def place(x,y,z):
        return (cx+x,cy+y*ct-z*st,cz+y*st+z*ct)
    verts=[];top={};bot={}
    for j in range(m+1):
        v=-1+2*j/m
        for i in range(n+1):
            u=-1+2*i/n
            edge=i in (0,n) or j in (0,m)
            # corners pinch inward like a real filled pillow
            x=u*w/2*(1-.06*(1-v*v));y=v*d/2*(1-.07*(1-u*u))
            th=0.0 if edge else h/2*math.sqrt(max(0.0,1-abs(u)**3))*math.sqrt(max(0.0,1-abs(v)**3))
            top[i,j]=len(verts);verts.append(place(x,y,th))
            if edge:bot[i,j]=top[i,j]
            else:bot[i,j]=len(verts);verts.append(place(x,y,-th*.85))
    faces=[]
    for j in range(m):
        for i in range(n):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            own=[k for k,c in enumerate(q) if top[c]!=bot[c]]
            ft=[top[c] for c in q];fb=[bot[c] for c in reversed(q)]
            if len(own)==1:
                # Seam corner: 3 of 4 vertices are shared by both shells. Auto-triangulating
                # along the other diagonal created the same triangle on top and bottom
                # (duplicate faces, opposed normals - QA 2026-11-11). Split through the own vertex.
                k=own[0]
                ft=[ft[(k+s)%4] for s in range(4)];fb=[bot[q[(k-s)%4]] for s in range(4)]
                faces+= [(ft[0],ft[1],ft[2]),(ft[0],ft[2],ft[3]),(fb[0],fb[1],fb[2]),(fb[0],fb[2],fb[3])]
                continue
            faces.append(tuple(ft))
            faces.append(tuple(fb))
    ob=mesh_obj(parent,part,verts,faces,material,2)
    if piping:
        ring=[(i,0) for i in range(n+1)]+[(n,j) for j in range(1,m+1)]+[(i,m) for i in range(n-1,-1,-1)]+[(0,j) for j in range(m-1,-1,-1)]
        line(parent,part+"_seam",[verts[top[k]] for k in ring],2.2,piping)
    return ob

def bedding(o,p,frame_top):
    W=SIZES[p["mattress"]];mt=p["mattress_thickness"];bed=p["bedding"];acc=p["accent"]
    T=frame_top+mt
    soft(o,"mattress",(W,MATTRESS_LEN,mt),(0,0,frame_top+mt/2),"cotton_white",5)
    e=1.2;hz=T-1.2;hw=W/2-e;hl=MATTRESS_LEN/2-e
    line(o,"mattress_top_piping",[(-hw,-hl,hz),(hw,-hl,hz),(hw,hl,hz),(-hw,hl,hz),(-hw,-hl,hz)],3.0,"linen_oat")
    drop=min(p["duvet_drop"],T-6)
    y_top=MATTRESS_LEN/2-MATTRESS_LEN*.40
    drape(o,"duvet",W,y_top,-MATTRESS_LEN/2,T+.4,drop,drop,bed,4.0,1.0)
    cuff=24.0
    drape(o,"duvet_turned_down_cuff",W+1,y_top+2,y_top-cuff,T+4.8,min(drop,14),0,bed,2.2,.7)
    line(o,"cuff_stitch",[(-W/2+3,y_top-cuff+3,T+7.4),(W/2-3,y_top-cuff+3,T+7.4)],1.4,"linen_oat")
    # pillows: back row sleeping pillows lean on the headboard, front row decorative in accent fabric
    n=p["pillow_count"];back=1 if W<110 else 2;front=max(0,n-back)
    pw=min(70.0,(W-10)/back);pd=46.0
    for k in range(back):
        x=(k-(back-1)/2)*(pw+2)
        pillow(o,"sleeping_pillow_%d"%k,pw,pd,16,(x,MATTRESS_LEN/2-pd/2-3,T+11),24,bed,"linen_oat")
    if front:
        fw=min(50.0,(W-14)/front)
        for k in range(front):
            x=(k-(front-1)/2)*(fw+3)
            pillow(o,"accent_pillow_%d"%k,fw,32,13,(x,MATTRESS_LEN/2-pd-14,T+10),32,acc)
    return T

def tufted_pad(parent,bw,hgt,y_back,z0,fab,puff=7.0):
    """One continuous padded panel (front faces -Y) pulled in at diamond-pattern buttons,
    rolling down to a thin edge all round. Replaces the old per-cell blocks."""
    cols=max(4,round(bw/26));rows=max(2,round(hgt/26))
    cw,rh=bw/cols,hgt/rows
    # diamond (offset) button pattern: odd rows shift by half a column
    buttons=[]
    for r in range(1,rows):
        shift=.5 if r%2 else 0.0
        for c in range(cols+1):
            x=-bw/2+cw*(c+shift)
            if -bw/2+cw*.4<x<bw/2-cw*.4:buttons.append((x,z0+rh*r))
    sig=min(cw,rh)*.24
    def depth(x,z):
        u=2*x/bw;v=2*(z-z0)/hgt-1
        edge=math.sqrt(max(0.0,1-abs(u)**8))*math.sqrt(max(0.0,1-abs(v)**8))
        pull=1.0
        for bx,bz in buttons:
            d2=((x-bx)**2+(z-bz)**2)/(sig*sig)
            if d2<9:pull=min(pull,1-.62*math.exp(-d2))
        return 1.2+puff*edge*pull
    nx=max(30,int(bw/2.2));nz=max(16,int(hgt/2.2))
    verts=[];front={};back={}
    for j in range(nz+1):
        z=z0+hgt*j/nz
        for i in range(nx+1):
            x=-bw/2+bw*i/nx
            edge=i in (0,nx) or j in (0,nz)
            front[i,j]=len(verts);verts.append((x,y_back-(0.0 if edge else depth(x,z)),z))
            if edge:back[i,j]=front[i,j]
            else:back[i,j]=len(verts);verts.append((x,y_back,z))
    faces=[]
    for j in range(nz):
        for i in range(nx):
            faces.append((front[i,j],front[i+1,j],front[i+1,j+1],front[i,j+1]))
            faces.append((back[i,j],back[i,j+1],back[i+1,j+1],back[i+1,j]))
    mesh_obj(parent,"tufted_pad",verts,faces,fab,1)
    for k,(bx,bz) in enumerate(buttons):
        b=cylinder(parent,"button_%02d"%k,1.1,1.0,(bx,y_back-depth(bx,bz)-.1,bz),fab,16,1.5)
        b.rotation_euler[0]=math.pi/2

# ---------------------------------------------------------------- forms
def platform(p):
    o=root("bed_platform")
    W=SIZES[p["mattress"]];fh=p["frame_height"];hb=p["headboard_height"];wood=p["wood"]
    L=MATTRESS_LEN
    cube(o,"recessed_plinth",(W-16,L-24,6),(0,0,3),"dark_wood",2)
    cube(o,"platform_frame",(W+6,L+5,fh-6),(0,-.5,6+(fh-6)/2),wood,3.5)
    cube(o,"platform_top_lip",(W+6,L+5,1.2),(0,-.5,fh-.6),wood,1.5)
    cube(o,"low_headboard_panel",(W+6,5,hb-6),(0,L/2+4.5,6+(hb-6)/2),wood,3)
    cube(o,"headboard_cap",(W+8,7,2.4),(0,L/2+4.5,hb+1.2),wood,4)
    bedding(o,p,fh)
    return o

def upholstered(p):
    o=root("bed_upholstered")
    W=SIZES[p["mattress"]];fh=p["frame_height"];hb=p["headboard_height"];wood=p["wood"];fab=p["headboard_fabric"]
    L=MATTRESS_LEN;leg=8.0
    for i,x in enumerate((-W/2+4,0,W/2-4) if W>=150 else (-W/2+4,W/2-4)):
        for j,y in enumerate((-L/2+5,L/2-2)):
            tapered_leg(o,"leg_%d_%d"%(i,j),4.6,3.4,leg,(x,y,leg/2),wood,16)
    soft(o,"upholstered_rail",(W+8,L+6,fh-leg),(0,-.5,leg+(fh-leg)/2),fab,3)
    line(o,"rail_welt",[(-W/2-4,-L/2-3.5,fh-1.5),(W/2+4,-L/2-3.5,fh-1.5)],2.0,fab)
    bw=W+14;y0=L/2+7;z0=fh-4
    cube(o,"headboard_backer",(bw,4,hb-z0),(0,y0+4,z0+(hb-z0)/2),fab,4)
    hgt=hb-z0
    if p["tufting"]=="channel":
        n=max(4,round(bw/21));cw=bw/n
        for k in range(n):
            x=-bw/2+cw*(k+.5)
            soft(o,"channel_%d"%k,(cw-.8,8,hgt-1),(x,y0-1,z0+hgt/2),fab,3.8)
    else:
        tufted_pad(o,bw,hgt,y0+2.5,z0,fab)
    bedding(o,p,fh)
    return o

def slatted_wood(p):
    o=root("bed_slatted_wood")
    W=SIZES[p["mattress"]];fh=p["frame_height"];hb=p["headboard_height"];wood=p["wood"]
    L=MATTRESS_LEN;ow=W+6
    for x,name in ((-ow/2+3,"left"),(ow/2-3,"right")):
        cube(o,name+"_side_rail",(4,L,14),(x,0,fh-7),wood,2.5)
        cube(o,name+"_foot_leg",(6,6,fh),(x,-L/2+1.5,fh/2),wood,3)
        cube(o,name+"_head_post",(6,6,hb),(x,L/2+4,hb/2),wood,3)
    cube(o,"foot_rail",(ow,4,14),(0,-L/2+1.5,fh-7),wood,2.5)
    cube(o,"hidden_slat_deck",(W-2,L-2,2),(0,0,fh-3),"oak",1)
    cube(o,"headboard_top_rail",(ow+4,7,6),(0,L/2+4,hb-3),wood,3)
    zlo=fh+p["mattress_thickness"]-8
    cube(o,"headboard_low_rail",(ow-6,4.5,5),(0,L/2+4,zlo),wood,2.5)
    span=ow-6;n=max(6,int(span/8.5));pitch=span/n
    for k in range(n):
        x=-span/2+pitch*(k+.5)
        cube(o,"slat_%02d"%k,(4.6,2.4,hb-6-zlo-2.5),(x,L/2+4,(zlo+2.5+hb-6)/2),wood,1.5)
    bedding(o,p,fh)
    return o

# ---------------------------------------------------------------- registration
def install(register):
    def meta(W,depth,h,fh,mt):
        return {"bbox_cm":{"min":[-W/2,-depth/2,0],"max":[W/2,depth/2,h],"size":[W,depth,h]},"mount":"floor",
                "clearance_cm":{"side":60,"foot":70,"headboard_wall":0},
                "support_surfaces":[{"name":"mattress_top","max_load_kg":250,"surface_height_cm":fh+mt}],
                "role":"bed","description":"Bed with layered bedding: mattress, draped duvet with folds, turned-down cuff, 2-4 pillows. Headboard is on +Y."}
    rules=[{"relation":"wall","description":"Headboard (+Y side) against a solid wall, not under a window if avoidable; keep at least 60 cm on both long sides and 70 cm at the foot","room_functions":["bedroom","multi_use","attic_study"]},
           {"relation":"floor","description":"Frame / legs rest on the finished floor"}]
    common={
        "mattress":choice("160x200",list(SIZES),"Mattress size W x L in cm (90 single, 120 small double, 150/160 double, 180/200 king)"),
        "mattress_thickness":number("mattress_thickness",22,16,30,"Mattress thickness"),
        "wood":choice("oak",["oak","walnut","dark_wood"],"Frame wood finish"),
        "bedding":choice("cotton_white",["cotton_white","linen","linen_oat","sofa_fabric","fabric_clay"],"Duvet and sleeping-pillow fabric"),
        "accent":choice("sofa_fabric",["sofa_fabric","fabric_clay","linen_oat"],"Decorative front pillow fabric"),
        "pillow_count":integer(3,2,4,"Number of pillows (back row sleeping pillows, rest are front accent pillows)"),
        "duvet_drop":number("duvet_drop",28,12,45,"How far the duvet hangs over the mattress sides and foot"),
    }
    label=["headboard_height","duvet_drop","mattress"]
    register("bed","platform",platform,{**common,
        "frame_height":number("frame_height",22,16,32,"Top of the low wooden platform (mattress underside)"),
        "headboard_height":number("headboard_height",78,60,100,"Headboard top above floor")},
        meta(180,217,80,22,22),rules,catalog_label_params=label)
    register("bed","upholstered",upholstered,{**common,
        "frame_height":number("frame_height",30,24,40,"Top of the upholstered rail (mattress underside)"),
        "headboard_height":number("headboard_height",120,95,145,"Headboard top above floor"),
        "headboard_fabric":choice("linen_oat",["linen_oat","linen","sofa_fabric","fabric_clay"],"Headboard and rail upholstery"),
        "tufting":choice("channel",["channel","grid"],"Headboard stitching: vertical channels or grid tufts with buttons")},
        meta(180,222,120,30,22),rules,catalog_label_params=["headboard_height","frame_height","mattress","tufting"])
    register("bed","slatted_wood",slatted_wood,{**common,
        "frame_height":number("frame_height",30,22,40,"Top of the side rails (mattress underside)"),
        "headboard_height":number("headboard_height",100,80,125,"Headboard top above floor")},
        meta(180,216,100,30,22),rules,catalog_label_params=label)

from interior_engine.catalog.group05_candidate.runtime import create_item as _group05_create


def group05_storage(params):
    return _group05_create(493, params)
