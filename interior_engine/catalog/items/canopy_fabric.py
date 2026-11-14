"""Independent S1 parametric form canopy_fabric/shade_sail, Windows slots 121-130.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_121_130.canopy_fabric, which was an open grid of thin lines). Now a real,
closed, solidified fabric membrane: four-corner hypar twist inside the declared height,
inward-curved (catenary) edges, slight centre sag, a dark webbing hem following the
curved edges, corner reinforcement patches, stainless D-rings, tension wires with
turnbuckles and four fixing anchor blocks at the bbox corners (two low, two high). The
finish selects a visible sail colour (the sail is never wooden). Posts cannot fit in the
declared 20 cm height; the anchors stand in for wall / post fixings.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_121_130.FIN); kept identical.
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
SAIL={"oak":"sofa_fabric","walnut":"fabric_clay","lacquer_cream":"linen","lacquer_sage":"sofa_fabric","metal_dark":"fabric_ink"}
N=28

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("canopy_fabric_shade_sail")
    sail=SAIL.get(m,"sofa_fabric")
    hem="woven_binding_ink" if sail!="fabric_ink" else "linen_oat"
    inset=16.0                                    # room for rings, wires and anchors
    cx,cy=w/2-inset,d/2-inset
    lo,hi=3.0,h-3.0
    # Corner order c00(-,-) low, c10(+,-) high, c11(+,+) low, c01(-,+) high (hypar twist).
    Z={(0,0):lo,(1,0):hi,(1,1):lo,(0,1):hi}
    curve_x=.075*2*cy                             # inward edge curvature (catenary-like)
    curve_y=.075*2*cx
    sag=min(2.0,h*.1)
    def S(u,v):
        x=-cx+2*cx*u;y=-cy+2*cy*v
        x+=curve_y*4*v*(1-v)*(1-2*u)
        y+=curve_x*4*u*(1-u)*(1-2*v)
        z=(Z[(0,0)]*(1-u)*(1-v)+Z[(1,0)]*u*(1-v)+Z[(1,1)]*u*v+Z[(0,1)]*(1-u)*v)
        z-=sag*16*u*(1-u)*v*(1-v)
        return (x,y,z)
    verts=[];faces=[]
    for j in range(N+1):
        for i in range(N+1):
            x,y,z=S(i/N,j/N);verts.append((x/100,y/100,z/100))
    for j in range(N):
        for i in range(N):
            a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
    me=bpy.data.meshes.new("sail_membrane");me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new("sail_membrane",me);bpy.context.collection.objects.link(ob)
    attach(ob,o,"sail_membrane")
    sol=ob.modifiers.new("fabric_thickness","SOLIDIFY");sol.thickness=.004;sol.offset=0.0
    for poly in me.polygons:poly.use_smooth=True
    me.materials.append(create(sail))
    # Webbing hem: four tubes that follow the curved edges exactly.
    edges={"front":[S(i/N,0) for i in range(N+1)],"right":[S(1,j/N) for j in range(N+1)],
           "rear":[S(i/N,1) for i in range(N+1)],"left":[S(0,j/N) for j in range(N+1)]}
    for name,pts in edges.items():
        line(o,"hem_webbing_"+name,pts,9,hem)
    # Two stitched panel seams across the membrane (sit 3 mm above the top face).
    for name,pts in (("seam_u",[S(.5,j/N) for j in range(1,N)]),("seam_v",[S(i/N,.5) for i in range(1,N)])):
        line(o,name,[(x,y,z+.3) for x,y,z in pts],2.5,hem)
    # Corners: reinforcement patch, D-ring, tension wire with turnbuckle, anchor block.
    for (iu,iv),zc in Z.items():
        sx=1 if iu else -1;sy=1 if iv else -1
        x,y,z=S(iu,iv)
        cube(o,"corner_patch_%d%d"%(iu,iv),(9.0,9.0,.8),(x-sx*3.2,y-sy*3.2,z),hem,bevel_mm=2)
        rx,ry=x+sx*1.5,y+sy*1.5
        bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=10,major_radius=.022,minor_radius=.005,
                                         location=(rx/100,ry/100,z/100))
        tor=attach(bpy.context.object,o,"d_ring_%d%d"%(iu,iv));tor.data.materials.append(create("stainless"))
        ax,ay=sx*(w/2-2.5),sy*(d/2-2.5)
        az=2.5 if zc==lo else h-2.5
        a=(rx+sx*1.6,ry+sy*1.6,z);b=(ax-sx*2.5,ay-sy*2.5,az)
        line(o,"tension_wire_%d%d"%(iu,iv),[a,b],2.5,"stainless")
        mid=tuple((a[k]+b[k])/2 for k in range(3))
        t0=tuple(a[k]+(b[k]-a[k])*.35 for k in range(3));t1=tuple(a[k]+(b[k]-a[k])*.65 for k in range(3))
        line(o,"turnbuckle_%d%d"%(iu,iv),[t0,mid,t1],6,"stainless")
        cube(o,"fixing_anchor_%d%d"%(iu,iv),(5.0,5.0,5.0),(ax,ay,az),"metal_dark",bevel_mm=3)
    set_dynamic(o,support_surfaces=[],component_rules={
        "topology":"solid tensioned hypar fabric membrane with curved hemmed edges, corner patches, D-rings, wires, turnbuckles and fixing anchors",
        "material_slots":{"sail":sail,"hem":hem,"hardware":"stainless"},
        "installation":"anchors represent wall or post fixings; posts not included in the declared envelope"})
    return o

def install(register):
    w,d,h=280,260,20
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for canopy_fabric/shade_sail; reference asset only, no safety certification."}
    register("canopy_fabric","shade_sail",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
