"""Round low beanbag lounge with sculpted fabric bulges, sewn base and folded top panel."""
import math,bpy
from interior_engine.catalog.modeling import root,attach,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create
def round(p):
 o=root("beanbag_round");d=p["diameter"];h=p["height"];cloth=p["cloth"];n=p["seams"]
 segments=96
 # The upper rings run inward and down to give the same shell a scooped seat.
 profile=((.43,0),(.62,.03),(.83,.12),(.96,.23),(1,.38),(.97,.53),
          (.91,.67),(.81,.80),(.70,.91),(.59,1),(.48,.977),(.36,.952),
          (.23,.928),(.12,.915),(.045,.912))
 def surface(r,z,a):
  lobes=1-.034*(1-math.cos(n*a))*(1-.55*z)
  radius=.5*d*r*lobes
  return radius*math.cos(a),radius*math.sin(a),h*z
 verts=[tuple(v/100 for v in surface(r,z,2*math.pi*j/segments))
        for r,z in profile for j in range(segments)]
 faces=[]
 for k in range(len(profile)-1):
  for j in range(segments):
   a=k*segments+j;b=k*segments+(j+1)%segments
   faces.append((a,b,b+segments,a+segments))
 faces.extend((tuple(reversed(range(segments))),tuple(range(len(verts)-segments,len(verts)))))
 mesh=bpy.data.meshes.new("sculpted_sewn_sack")
 mesh.from_pydata(verts,[],faces);mesh.update()
 b=bpy.data.objects.new("sculpted_sewn_sack",mesh)
 bpy.context.collection.objects.link(b);attach(b,o,"sculpted_sewn_sack")
 b.data.materials.append(create(cloth))
 for polygon in b.data.polygons:polygon.use_smooth=len(polygon.vertices)==4
 for j in range(n):
  angle=2*math.pi*j/n
  path=[]
  for r,z in profile[1:14]:
   x,y,zz=surface(r*.998,z,angle)
   path.append((x,y,zz))
  line(o,"hand_seam_%d"%j,path,1.25,p["piping"])
 set_dynamic(o,component_rules={"fixed_parts":["sculpted_sewn_sack"],"repeat_modules":["hand_seam_%d"%j for j in range(n)],"material_slots":{"cover":"fabric","seam":"fabric"},"anchor_rules":{"soft_furniture_not_structural":True}})
 return o
def install(register):
 p={"diameter":number("diameter",95,75,120,"Occupied outside diameter"),"height":number("height",59,48,74,"Soft beanbag height"),"seams":{"type":"integer","default":8,"minimum":6,"maximum":10,"description":"Actual radial stitched gussets","unit":"count"},"cloth":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Sack upholstery"),"piping":choice("linen_oat",("linen_oat","fabric_ink","sofa_fabric"),"Seam cord")}
 md={"bbox_cm":{"min":[-47.5,-47.5,0],"max":[47.5,47.5,59],"size":[95,95,59]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":30},"support_surfaces":[],"description":"Low sculpted beanbag with distinct soft-poly shell, actual stitched gussets and padded top; volume and foam are illustrative."}
 register("beanbag","round",round,p,md,[{"relation":"floor","description":"Place in an open lounge area; no fixed frame or load certification."}],catalog_label_params=["diameter","height","cloth"])
