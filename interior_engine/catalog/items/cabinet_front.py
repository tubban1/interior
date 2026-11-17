"""ChatGPT-authored original topology for cabinet_front/flat; non-certified visual model."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items._night14_contract import install_form

def flat(p):
 o=root("cabinet_front_flat")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # 2026-11-17 r6 review: slab door with a real 3 mm eased edge, a proper bar pull on posts and
 # two 35 mm concealed cup hinges (flange, cup, arm, screws) let into the back. The stray strip
 # along the bottom edge is gone.
 pt=d*.63                      # door thickness (1.9 cm at the default depth)
 yf=-d/2;yb=yf+pt              # front face / back face
 cube(o,"flat_door_panel",(w,pt,h),(0,yf+pt/2,h/2),b,3,3)
 # bar pull: vertical bar on two posts with rosettes, near the free (right) edge
 L=h*.26;px=w/2-4.5;pz=h*.5;stand=2.2
 rod(o,"vertical_pull",(px,yf-stand,pz-L/2),(px,yf-stand,pz+L/2),.6,.6,t,20,.35)
 for i,z in enumerate((pz-L/2+1.6,pz+L/2-1.6)):
  rod(o,"pull_post_%d"%i,(px,yf+.2,z),(px,yf-stand,z),.42,.42,t,16,.1)
  rod(o,"pull_backplate_%d"%i,(px,yf+.05,z),(px,yf-.18,z),.85,.72,t,20,.08)
 # concealed hinges on the back, hinge side = left edge
 xc=-w/2+2.25
 for i,z in enumerate((10.0,h-10.0)):
  cube(o,"hinge_flange_%d"%i,(2.6,.2,5.4),(xc,yb+.06,z),"stainless",.6)
  cup=cylinder(o,"concealed_hinge_cup_%d"%i,1.75,1.2,(xc,yb-.34,z),"stainless",32,.6)
  cup.rotation_euler[0]=math.pi/2
  cube(o,"hinge_arm_%d"%i,(3.3,.85,1.5),(-w/2+1.75,yb+.55,z),"stainless",1.2)
  for k,dz in enumerate((-2.15,2.15)):
   s=cylinder(o,"hinge_screw_%d_%d"%(i,k),.3,.2,(xc,yb+.2,z+dz),"metal_dark",12,0)
   s.rotation_euler[0]=math.pi/2
 return o

def install(register):
 install_form(register,"cabinet_front","flat",flat,[60, 3, 80],'Single flat cabinet door front with hinge cups and pull',role='storage')
