"""Round low beanbag lounge with sculpted fabric bulges, sewn base and folded top panel."""
import math,bpy
from interior_engine.catalog.modeling import root,attach,soft,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create
def round(p):
 o=root("beanbag_round");d=p["diameter"];h=p["height"];cloth=p["cloth"];n=p["seams"]
 verts=[];faces=[];steps=20;segments=64
 for k in range(steps+1):
  u=k/steps;z=h*u
  taper=.03+.97*math.sin(math.pi*u)**.56
  for j in range(segments):
   a=2*math.pi*j/segments
   rr=d*.50*taper*(1+.035*math.sin(n*a+u*4))
   verts.append((rr*math.cos(a)/100,rr*math.sin(a)/100,z/100))
 for k in range(steps):
  for j in range(segments):
   q=k*segments+j;t=k*segments+(j+1)%segments
   faces.append((q,t,t+segments,q+segments))
 faces += [tuple(reversed(range(segments))),tuple(steps*segments+j for j in range(segments))]
 mesh=bpy.data.meshes.new("sculpted_sewn_sack");mesh.from_pydata(verts,[],faces);mesh.update()
 b=bpy.data.objects.new("bag_sculpt",mesh);bpy.context.collection.objects.link(b);attach(b,o,"sculpted_sewn_sack")
 b.data.materials.append(create(cloth))
 for f in b.data.polygons:f.use_smooth=True
 soft(o,"top_relaxation_pad",(d*.58,d*.58,5),(0,0,h-3),cloth,round_cm=2.1)
 for j in range(n):
  a=2*math.pi*j/n;path=[]
  for i in range(2,17):
   u=i/20;rr=d*.50*(.03+.97*math.sin(math.pi*u)**.56)
   path.append((rr*math.cos(a),rr*math.sin(a),h*u))
  line(o,"hand_seam_%d"%j,path,2.5,p["piping"])
 set_dynamic(o,component_rules={"fixed_parts":["sculpted_sewn_sack","top_relaxation_pad"],"repeat_modules":["hand_seam_%d"%j for j in range(n)],"material_slots":{"cover":"fabric","seam":"fabric"},"anchor_rules":{"soft_furniture_not_structural":True}})
 return o
def install(register):
 p={"diameter":number("diameter",95,75,120,"Occupied outside diameter"),"height":number("height",59,48,74,"Soft beanbag height"),"seams":{"type":"integer","default":8,"minimum":6,"maximum":10,"description":"Actual radial stitched gussets","unit":"count"},"cloth":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Sack upholstery"),"piping":choice("linen_oat",("linen_oat","fabric_ink","sofa_fabric"),"Seam cord")}
 md={"bbox_cm":{"min":[-47.5,-47.5,0],"max":[47.5,47.5,59],"size":[95,95,59]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":30},"support_surfaces":[],"description":"Low sculpted beanbag with distinct soft-poly shell, actual stitched gussets and padded top; volume and foam are illustrative."}
 register("beanbag","round",round,p,md,[{"relation":"floor","description":"Place in an open lounge area; no fixed frame or load certification."}],catalog_label_params=["diameter","height","cloth"])
