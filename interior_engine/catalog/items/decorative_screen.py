"""Freestanding three-panel folding room divider: mortised timber frames (stiles, bottom / mid /
top rails) holding evenly spaced vertical privacy slats, hinged in a self-supporting zigzag."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items._casework import boxes
from interior_engine.catalog.items._night14_contract import install_form
def slatted(p):
 o=root("decorative_screen_slatted");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 fm="walnut" if b=="oak" else "oak"     # solid timber frame around the finished slats
 T=3.2;g=.8;SW=4.4;RT=2.6               # stile thickness, hinge gap, stile width, rail thickness
 # zigzag: fold lines at (+-a/2, -+bb/2); solve so the folded screen fills exactly width x depth
 th=math.atan2(d,w/3)
 for _ in range(6):
  a=(w+2*g*math.cos(th)-T*math.sin(th))/3;bb=d+2*g*math.sin(th)-T*math.cos(th);th=math.atan2(bb,a)
 PL=math.hypot(a,bb)-2*g                # panel length between its two hinge gaps
 I=PL-2*SW                              # clear width between the stiles
 zb0,zb1=8.0,15.0;zm=h*.5;zt0,zt1=h-7.0,h-1.5
 n=max(5,int(round(I/4.95)));sw=3.4;gap=(I-n*sw)/(n+1)
 for i in range(3):
  mx=(i-1)*a;ang=th if i%2==0 else -th;c,s=math.cos(ang),math.sin(ang)
  def part(name,size,lx,z,mat,bev):
   ob=cube(o,name,size,(mx+lx*c,lx*s,z),mat,bev)
   ob.rotation_euler[2]=ang
   return ob
  for sg in (-1,1):
   lx=sg*(PL/2-SW/2)
   part("frame_upright_%d_%d"%(i,sg),(SW,T,h-1.0),lx,(h+1.0)/2,fm,2.0)
   cylinder(o,"floor_glide_%d_%d"%(i,sg),1.3,1.3,(mx+lx*c,lx*s,.65),t,20,.4)
  part("frame_rail_%d_-1"%i,(I+.6,RT,zb1-zb0),0,(zb0+zb1)/2,fm,1.5)
  part("frame_rail_%d_1"%i,(I+.6,RT,zt1-zt0),0,(zt0+zt1)/2,fm,1.5)
  part("frame_mid_rail_%d"%i,(I+.6,RT,4.5),0,zm,fm,1.5)
  items=[]
  for z0,z1 in ((zb1-.5,zm-2.25+.5),(zm+2.25-.5,zt0+.5)):   # slats are housed 5 mm into the rails
   for k in range(n):
    items.append(((sw,1.2,z1-z0),(-I/2+gap+sw/2+k*(sw+gap),0,(z0+z1)/2)))
  ob=boxes(o,"privacy_vertical_slats_%d"%i,items,b,1.5,2)
  ob.location=(mx/100,0,0);ob.rotation_euler[2]=ang
 for j,(hx,hy) in enumerate(((-a/2,bb/2),(a/2,-bb/2))):
  for k,z in enumerate((h*.16,h*.5,h*.84)):
   cylinder(o,"metal_hinge_%d_%d"%(j,k),.95,9,(hx,hy,z),t,16,.3)
 return o
def install(register):install_form(register,"decorative_screen","slatted",slatted,(180,28,170),"Three framed room divider panels with individual vertical timber slats, hinges and stabilizing feet",role="decor")
