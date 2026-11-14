"""Independent S1 parametric form balance_ball/round, Windows slots 111-120.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_111_120.balance_ball, which built an open wire lattice). Now one closed, smooth
inflated shell scaled exactly to width/depth/height, with two subtle moulded weld seams,
a polar moulding cap and a flush inflation plug, in matte rubber-like PVC.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_111_120.FIN); kept identical.
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
# The ball is never wooden: the finish selects a matching matte PVC tone.
SHELL={"oak":"lacquer_sage","walnut":"balloon_clay","lacquer_cream":"lacquer_cream",
       "lacquer_sage":"lacquer_sage","metal_dark":"vinyl_charcoal"}

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    shell=SHELL.get(m,"lacquer_sage")
    o=root("balance_ball_round")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=72,ring_count=36,radius=.5,location=(0,0,h/200))
    ball=attach(bpy.context.object,o,"inflated_shell")
    ball.dimensions=(w/100,d/100,h/100)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for poly in ball.data.polygons:poly.use_smooth=True
    ball.data.materials.append(create(shell))
    rx,ry,rz=w/2,d/2,h/2
    # Two moulded weld seams (great circles through the poles), a hair proud of the shell (tube centre just under the skin).
    for k,phi in enumerate((0.0,math.pi/2)):
        pts=[]
        for i in range(97):
            t=i*2*math.pi/96
            pts.append(((rx-.08)*math.sin(t)*math.cos(phi),(ry-.08)*math.sin(t)*math.sin(phi),rz+(rz-.08)*math.cos(t)))
        pts[-1]=pts[0]
        line(o,"weld_seam_%d"%k,pts,1.4,shell)
    # Polar moulding caps (flattened discs that follow the shell curvature closely).
    for name,z in (("top",h-.25),("bottom",.25)):
        cylinder(o,"pole_cap_"+name,2.6,.5,(0,0,z),shell,vertices=40,bevel_mm=1.5)
    # Inflation plug on the upper shoulder, oriented along the surface normal.
    th=math.radians(38);px,pz=rx*math.sin(th),rz+rz*math.cos(th)
    plug=cylinder(o,"inflation_plug",1.0,.8,(px-.2*math.sin(th),0,pz-.2*math.cos(th)),"rubber_black",vertices=24,bevel_mm=.8)
    plug.rotation_euler[1]=th
    set_dynamic(o,support_surfaces=[],component_rules={
        "topology":"closed inflated PVC shell with moulded weld seams, pole caps and inflation plug",
        "material_slots":{"shell":shell,"plug":"rubber_black"}})
    return o

def install(register):
    w,d,h=65,65,65
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for balance_ball/round; reference asset only, no safety certification."}
    register("balance_ball","round",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
