"""Rectangular hanging planter: powder-coated wire basket frame with a coir liner and soil, hung by four
link chains from its rim corners to a ring on a ceiling hook plate."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form

def _unit(v):
 L=math.sqrt(sum(c*c for c in v)) or 1.0
 return tuple(c/L for c in v)
def _cross(a,b):
 return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _link(o,part,c,u,v,mat,a=1.3,b=.65,r=2.2,n=6):
 """One oval chain link: centreline stadium (half-length a, half-width b, cm) in the (u,v) plane."""
 pts=[]
 for end in (1,-1):
  cc=tuple(c[i]+end*(a-b)*u[i] for i in range(3))
  for k in range(n+1):
   t=-math.pi/2+math.pi*k/n
   pts.append(tuple(cc[i]+b*(math.cos(t)*end*u[i]+math.sin(t)*end*v[i]) for i in range(3)))
 pts.append(pts[0])
 line(o,part,pts,r,mat)
def _chain(o,name,p0,p1,mat,a=1.3,r=.22,start_gap=.6):
 """Interlocked links from p0 (wrapped around a wire at p0) towards p1, alternating planes."""
 u=_unit(tuple(p1[i]-p0[i] for i in range(3)))
 v1=_unit(_cross(u,(0,0,1) if abs(u[2])<.9 else (1,0,0)));v2=_cross(u,v1)
 L=math.sqrt(sum((p1[i]-p0[i])**2 for i in range(3)));pitch=2*a-4*r
 n=max(2,int(round((L-2*(a-start_gap))/pitch))+1)
 for k in range(n):
  s=a-start_gap+k*pitch
  _link(o,"%s_link_%02d"%(name,k),tuple(p0[i]+u[i]*s for i in range(3)),u,v1 if k%2==0 else v2,mat,a,.65,r*10)

def rect(p):
 # 2026-11-17 repair r10: rebuilt from the reviewer's notes. The basket is an open wire frame (rims,
 # uprights and base wires, body colour) holding a fibrous coir liner (jute) filled with soil; the
 # hanger is four real interlocked link chains, each starting with a link wrapped round a rim corner
 # and ending on one forged ring that hangs on a J-hook screwed into a ceiling plate (top = height).
 o=root("hanging_basket_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 wr=.35;A=w/2-wr;B=d/2-wr;Hb=h*.34
 # wire frame: top and bottom rim loops, uprights, base wires
 for nm,z in (("top_rim",Hb-wr),("base_rim",wr)):
  line(o,"frame_"+nm,[(-A,-B,z),(A,-B,z),(A,B,z),(-A,B,z),(-A,-B,z)],wr*10,b)
 nx=max(2,int(round(2*A/10)));ny=max(1,int(round(2*B/10)))
 for i in range(nx+1):
  x=-A+2*A*i/nx
  for s in (-1,1):line(o,"frame_upright_x%d_%d"%(i,s>0),[(x,s*B,wr),(x,s*B,Hb-wr)],wr*10,b)
  if 0<i<nx:line(o,"frame_base_wire_%d"%i,[(x,-B,wr),(x,B,wr)],wr*10,b)
 for j in range(1,ny):
  y=-B+2*B*j/ny
  for s in (-1,1):line(o,"frame_upright_y%d_%d"%(j,s>0),[(s*A,y,wr),(s*A,y,Hb-wr)],wr*10,b)
 # coir liner inside the wires (its fibre edge rises just above the rim) and soil
 la=A-wr;lb=B-wr;tl=1.5;lz0=2*wr;lz1=Hb+.3
 cube(o,"coir_liner_base",(2*la,2*lb,tl),(0,0,lz0+tl/2),"jute_rug",3)
 for s in (-1,1):
  cube(o,"coir_liner_long_%d"%(s>0),(2*la,tl,lz1-lz0-tl),(0,s*(lb-tl/2),(lz0+tl+lz1)/2),"jute_rug",3)
  cube(o,"coir_liner_short_%d"%(s>0),(tl,2*lb-2*tl,lz1-lz0-tl),(s*(la-tl/2),0,(lz0+tl+lz1)/2),"jute_rug",3)
 cube(o,"potting_soil",(2*(la-tl)+.1,2*(lb-tl)+.1,Hb-3.5-lz0-tl+.5),(0,0,(lz0+tl-.5+Hb-3.5)/2),"soil",4)
 # ceiling plate, J-hook, ring
 cylinder(o,"ceiling_hook_plate",2.8,.8,(0,0,h-.4),t,32,.6)
 hc=h-4.2;hr=1.0;wh=.3
 hook=[(-hr,0,h-.6),(-hr,0,hc)]+[(math.cos(math.pi+math.pi*k/8)*hr,0,hc+math.sin(math.pi+math.pi*k/8)*hr) for k in range(1,9)]+[(hr*math.cos(math.radians(30)),0,hc+hr*math.sin(math.radians(30)))]
 line(o,"ceiling_j_hook",hook,wh*10,t)
 rr=2.0;z0=hc-hr+2*wh+.05-rr     # ring top wire threads the bottom of the hook
 ring=[(0,rr*math.sin(math.tau*k/24),z0+rr*math.cos(math.tau*k/24)) for k in range(24)]
 line(o,"chain_ring",ring+[ring[0]],wh*10,t)
 for sx in (-1,1):
  for sy in (-1,1):
   th=math.radians(28)
   end=(0,sy*rr*math.sin(th),z0-rr*math.cos(th))
   _chain(o,"hanging_chain_%d_%d"%(sx>0,sy>0),(sx*A,sy*B,Hb-wr),end,t)
 return o
def install(register):
 install_form(register,"hanging_basket","rect",rect,[55,30,45],"Rectangular hanging planter with real open basket, perforated liner and four suspension chains",role="storage")
