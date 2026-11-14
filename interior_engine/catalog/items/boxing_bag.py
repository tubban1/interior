"""Independent S1 parametric form boxing_bag/hanging, Windows slots 111-120.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_111_120.boxing_bag). Leather bag with six vertical panel welts, real stitch
dashes beside every welt and around both ends, rounded ends, four riveted hanging straps
with D-rings, four interlocking link chains to an O-ring, a short main chain, a swivel,
an eye bolt and a ceiling mounting plate at the top, plus a floor anchor strap at the
bottom. Cognac leather by default (black for the metal_dark finish).
"""
import math
import bpy,bmesh
from mathutils import Vector,Quaternion
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_111_120.FIN); kept identical.
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")

def _ring(o,part,r,th,pos,mat,rot=(0,0,0),stretch=1.0,seg=32):
    bpy.ops.mesh.primitive_torus_add(major_segments=seg,minor_segments=10,major_radius=r/100,minor_radius=th/100,location=(0,0,0))
    ob=attach(bpy.context.object,o,part)
    if stretch!=1.0:
        for v in ob.data.vertices:v.co.y*=stretch
    ob.location=tuple(v/100 for v in pos)
    if isinstance(rot,Quaternion):
        ob.rotation_mode="QUATERNION";ob.rotation_quaternion=rot
    else:
        ob.rotation_euler=rot
    for poly in ob.data.polygons:poly.use_smooth=True
    ob.data.materials.append(create(mat))
    return ob

def _chain(o,part,a,b,mat="stainless",pitch=2.0,r=.75,th=.2):
    """Interlocking oval links from a to b (cm); successive links turned 90 degrees."""
    va=Vector(a);vb=Vector(b);v=vb-va;L=v.length
    n=max(1,int(round(L/pitch)))
    q=v.normalized().to_track_quat('Y','Z')
    quarter=Quaternion((0.0,1.0,0.0),math.pi/2)
    for i in range(n):
        c=va+v*((i+.5)/n)
        _ring(o,"%s_link_%02d"%(part,i),r,th,tuple(c),mat,q if i%2==0 else q@quarter,stretch=1.7,seg=20)
    return n

def _dash_mesh(o,part,dashes,mat):
    """Many tiny stitch dashes in one mesh. Each dash: (centre, axis_u, axis_v, axis_n, half sizes)."""
    verts=[];faces=[]
    for c,u,v,nrm,(hu,hv,hn) in dashes:
        b=len(verts)
        for sn in (-1,1):
            for su,sv in ((-1,-1),(1,-1),(1,1),(-1,1)):
                verts.append(tuple((c[k]+su*hu*u[k]+sv*hv*v[k]+sn*hn*nrm[k])/100 for k in range(3)))
        faces+=[(b,b+1,b+2,b+3),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)]
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    me.materials.append(create(mat))
    return ob

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("boxing_bag_hanging")
    body="leather_black" if m=="metal_dark" else "leather_brown"
    strap="leather_brown" if body=="leather_black" else "leather_black"
    thread="linen_oat"
    r=min(w,d)/2-.7
    zb0=h*.10;bag_h=h*.62;zb1=zb0+bag_h
    # ---- Leather body with rounded ends ----
    cylinder(o,"leather_body",r,bag_h,(0,0,zb0+bag_h/2),body,vertices=72,bevel_mm=25)
    for name,z in (("top",zb1-2.6),("bottom",zb0+2.6)):
        _ring(o,"end_welt_"+name,r,.45,(0,0,z),body,seg=72)
    # Six vertical panel welts with stitch dashes on both sides; stitch rows around both ends.
    dashes=[]
    seam_z0,seam_z1=zb0+3.2,zb1-3.2
    for k in range(6):
        a=k*math.tau/6
        line(o,"panel_welt_%d"%k,[(math.cos(a)*(r-.12),math.sin(a)*(r-.12),seam_z0),
                                  (math.cos(a)*(r-.12),math.sin(a)*(r-.12),seam_z1)],2.6,body)
        for side in (-1,1):
            b=a+side*.95/r
            u=(0,0,1);nrm=(math.cos(b),math.sin(b),0);v=(-math.sin(b),math.cos(b),0)
            z=seam_z0+.8
            while z<seam_z1-.8:
                dashes.append(((math.cos(b)*(r+.03),math.sin(b)*(r+.03),z),u,v,nrm,(.32,.07,.08)));z+=1.5
    for z in (zb1-4.2,zb0+4.2):
        cnt=int(math.tau*r/1.5)
        for i in range(cnt):
            b=i*math.tau/cnt
            u=(-math.sin(b),math.cos(b),0);nrm=(math.cos(b),math.sin(b),0)
            dashes.append(((math.cos(b)*(r+.03),math.sin(b)*(r+.03),z),u,(0,0,1),nrm,(.32,.07,.08)))
    _dash_mesh(o,"stitching",dashes,thread)
    # ---- Four riveted hanging straps with D-rings ----
    ring_r=1.5;ring_z=zb1+3.2
    tops=[]
    for k in range(4):
        a=math.pi/4+k*math.tau/4;ca,sa=math.cos(a),math.sin(a)
        s=cube(o,"hanging_strap_side_%d"%k,(.5,3.2,11.0),(ca*(r+.2),sa*(r+.2),zb1-7.6),strap,bevel_mm=1.0)
        s.rotation_euler[2]=a
        t=cube(o,"hanging_strap_tab_%d"%k,(.5,3.2,6.6),(ca*(r-1.3),sa*(r-1.3),zb1-.4),strap,bevel_mm=1.0)
        t.rotation_euler[2]=a
        for j,z in enumerate((zb1-10.0,zb1-6.0)):
            rv=cylinder(o,"strap_rivet_%d_%d"%(k,j),.45,.3,(ca*(r+.5),sa*(r+.5),z),"brass",vertices=16,bevel_mm=.5)
            rv.rotation_euler=(0,math.pi/2,a)
        _ring(o,"d_ring_%d"%k,ring_r,.3,(ca*(r-1.3),sa*(r-1.3),ring_z),"stainless",rot=(math.pi/2,0,a+math.pi/2))
        tops.append((ca*(r-1.3),sa*(r-1.3),ring_z+ring_r))
    # ---- Chains to an O-ring, short main chain, swivel, eye bolt, ceiling plate ----
    zs=zb1+15.0;o_r=2.0
    _ring(o,"spreader_o_ring",o_r,.45,(0,0,zs),"stainless",rot=(math.pi/2,0,0))
    for k,tp in enumerate(tops):
        _chain(o,"strap_chain_%d"%k,tp,(0,0,zs-o_r+.3))
    sw0=h-10.5
    _chain(o,"main_chain",(0,0,zs+o_r-.3),(0,0,sw0+.3))
    cylinder(o,"swivel_body",1.0,3.2,(0,0,sw0+1.6),"stainless",vertices=24,bevel_mm=.8)
    _ring(o,"eye_bolt_ring",1.3,.35,(0,0,h-4.6),"stainless",rot=(math.pi/2,0,0))
    cylinder(o,"eye_bolt_shank",.45,2.2,(0,0,sw0+3.1+.1),"stainless",vertices=16,bevel_mm=.2)
    cylinder(o,"eye_bolt_stem",.45,2.0,(0,0,h-2.2),"stainless",vertices=16,bevel_mm=.2)
    cylinder(o,"ceiling_mount_plate",6.0,1.2,(0,0,h-.6),"metal_dark",vertices=48,bevel_mm=1.5)
    for k in range(3):
        a=k*math.tau/3+math.pi/6
        cylinder(o,"plate_screw_%d"%k,.55,.3,(4.2*math.cos(a),4.2*math.sin(a),h-1.35),"stainless",vertices=16,bevel_mm=.5)
    # ---- Floor anchor: bottom D-ring, bungee strap, floor plate with eye ----
    _ring(o,"bottom_d_ring",1.4,.3,(0,0,zb0-1.4),"stainless",rot=(math.pi/2,0,0))
    cylinder(o,"floor_anchor_plate",5.0,.8,(0,0,.4),"metal_dark",vertices=40,bevel_mm=1.5)
    _ring(o,"floor_anchor_eye",.9,.25,(0,0,.8+.9),"stainless",rot=(math.pi/2,0,math.pi/2))
    line(o,"anchor_bungee",[(0,0,.8+1.6),(0,0,zb0-2.6)],6,"rubber_black")
    set_dynamic(o,support_surfaces=[],component_rules={
        "topology":"stitched panel leather bag, 4 riveted straps, D-rings, link chains, O-ring, swivel, eye bolt, ceiling plate, floor anchor strap",
        "material_slots":{"body":body,"straps":strap,"hardware":"stainless","stitching":thread}})
    return o

def install(register):
    w,d,h=38,38,120
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for boxing_bag/hanging; reference asset only, no safety certification."}
    register("boxing_bag","hanging",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
