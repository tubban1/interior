"""Round low beanbag lounge with sculpted fabric bulges, sewn base and folded top panel."""
import math,bpy
from interior_engine.catalog.modeling import root,attach,line,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.materials.pbr import create
def _catmull(points,steps):
 """Uniform Catmull-Rom through (r,z) control points: C1-continuous side profile, no kinks."""
 pts=[points[0]]+list(points)+[points[-1]];out=[]
 for i in range(1,len(pts)-2):
  p0,p1,p2,p3=pts[i-1],pts[i],pts[i+1],pts[i+2]
  for s in range(steps):
   t=s/steps;t2=t*t;t3=t2*t
   out.append(tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0,1)))
 out.append(points[-1]);return out
def round(p):
 o=root("beanbag_round");d=p["diameter"];h=p["height"];cloth=p["cloth"];n=p["seams"]
 segments=96
 # Control profile (r,z) from the sewn base disc, over the full belly, a soft rolled
 # shoulder and down into a settled seat dish that closes at the top centre button.
 control=((.40,0),(.60,.012),(.80,.06),(.93,.16),(.995,.30),(1,.43),(.97,.57),(.90,.70),
          (.80,.81),(.68,.895),(.55,.95),(.42,.975),(.29,.978),(.17,.972),(.06,.968),(0,.967))
 raw=_catmull(control,10)
 rmax=max(r for r,_ in raw);zmax=max(z for _,z in raw)
 profile=[(r/rmax,z/zmax) for r,z in raw]
 base_ring=next(i for i,(r,z) in enumerate(profile) if z>=.02)
 button_r=.05
 half=math.pi/n
 def surface(r,z,a):
  belly=math.sin(math.pi*min(1,z/.95))
  # Round plan; only a narrow soft crease is pulled in along each stitched seam.
  off=(a+half)%(2*half)-half
  gore=1-.014*math.exp(-(off/(.22*half))**2)*(.35+.65*belly)*min(1,r/.3)
  # Low-frequency settling so the sack is not a perfect lathe solid.
  slump=1+.014*math.cos(2*a+.6)*belly
  radius=.5*d*r*gore*slump
  return radius*math.cos(a),radius*math.sin(a),h*z*(1-.02*math.cos(a+.9)*max(0,z-.8)/.2*min(1,r/.45))
 rings=[[surface(r,z,2*math.pi*j/segments) for j in range(segments)] for r,z in profile[:-1]]
 top=surface(0,profile[-1][1],0);bottom=(0,0,0)
 allpts=[v for ring in rings for v in ring]+[top,bottom]
 lo=[min(v[k] for v in allpts) for k in range(3)];hi=[max(v[k] for v in allpts) for k in range(3)]
 sx=d/(hi[0]-lo[0]);sy=d/(hi[1]-lo[1]);sz=h/(hi[2]-lo[2])
 cx=(hi[0]+lo[0])/2;cy=(hi[1]+lo[1])/2
 def fit(v):return ((v[0]-cx)*sx,(v[1]-cy)*sy,(v[2]-lo[2])*sz)
 verts=[tuple(c/100 for c in fit(v)) for ring in rings for v in ring]
 R=len(rings);top_i=len(verts);verts.append(tuple(c/100 for c in fit(top)))
 bot_i=len(verts);verts.append(tuple(c/100 for c in fit(bottom)))
 faces=[]
 for k in range(R-1):
  for j in range(segments):
   a=k*segments+j;b=k*segments+(j+1)%segments
   faces.append((a,b,b+segments,a+segments))
 last=(R-1)*segments
 for j in range(segments):
  faces.append((last+j,last+(j+1)%segments,top_i))
  faces.append(((j+1)%segments,j,bot_i))
 mesh=bpy.data.meshes.new("sculpted_sewn_sack")
 mesh.from_pydata(verts,[],faces);mesh.update()
 b=bpy.data.objects.new("sculpted_sewn_sack",mesh)
 bpy.context.collection.objects.link(b);attach(b,o,"sculpted_sewn_sack")
 b.data.materials.append(create(cloth))
 for polygon in b.data.polygons:
  polygon.use_smooth=not all(abs(verts[i][2])<1e-9 for i in polygon.vertices)
 # Base welt: closed piping ring where the gores are sewn to the base disc.
 rb,zb=profile[base_ring]
 welt=[fit(surface(rb*1.002,zb,2*math.pi*j/segments)) for j in range(segments)]
 line(o,"base_welt",welt+[welt[0]],1.6,p["piping"])
 # Radial seams run from the welt up over the shoulder and terminate under the button.
 for j in range(n):
  angle=2*math.pi*j/n
  path=[fit(surface(r*.998,z,angle)) for r,z in profile[base_ring:] if r>=button_r*.8]
  line(o,"hand_seam_%d"%j,path,1.25,p["piping"])
 tx,ty,tz=fit(top)
 cylinder(o,"top_center_button",.5*d*button_r*1.25,1.1,(tx,ty,tz+.05),p["piping"],vertices=48,bevel_mm=4)
 set_dynamic(o,component_rules={"fixed_parts":["sculpted_sewn_sack","base_welt","top_center_button"],"repeat_modules":["hand_seam_%d"%j for j in range(n)],"material_slots":{"cover":"fabric","seam":"fabric"},"anchor_rules":{"soft_furniture_not_structural":True}})
 return o
def install(register):
 p={"diameter":number("diameter",95,75,120,"Occupied outside diameter"),"height":number("height",59,48,74,"Soft beanbag height"),"seams":{"type":"integer","default":8,"minimum":6,"maximum":10,"description":"Actual radial stitched gussets","unit":"count"},"cloth":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Sack upholstery"),"piping":choice("linen_oat",("linen_oat","fabric_ink","sofa_fabric"),"Seam cord")}
 md={"bbox_cm":{"min":[-47.5,-47.5,0],"max":[47.5,47.5,59],"size":[95,95,59]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":30},"support_surfaces":[],"description":"Low sculpted beanbag with distinct soft-poly shell, actual stitched gussets and padded top; volume and foam are illustrative."}
 register("beanbag","round",round,p,md,[{"relation":"floor","description":"Place in an open lounge area; no fixed frame or load certification."}],catalog_label_params=["diameter","height","cloth"])
