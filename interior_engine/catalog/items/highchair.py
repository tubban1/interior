"""Baby highchair: moulded seat shell (pan, back, side arms) with padded inserts and a harness, a
removable tray clipped onto the arms, a footrest at child height and four splayed steel legs braced
by stretchers, on rubber feet."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def baby(p):
 # 2026-11-17 repair r10: rebuilt from the reviewer's notes. The tray sits ON the arm tops in front
 # of the child (clips grip the arms), arms are solid shell walls joined to the pan and back, the
 # seat has padded inserts and a 3-point harness, the footrest is fixed to the front legs 24 cm
 # under the seat, and the legs are braced by side and rear stretchers. Outer size = w x d x h.
 o=root("highchair_baby")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 pad="linen_oat";strap="woven_binding_ink"
 zs=h*.62                                   # seat pan top
 # seat shell
 soft(o,"raised_seat",(38,32,4),(0,0,zs-2),b,1.5)
 soft(o,"backrest",(37.6,4.4,h-(zs-3.5)),(0,13.6,(zs-3.5+h)/2),b,1.5)
 for s in (-1,1):
  soft(o,"side_arm_%d"%(s>0),(3.8,27.2,11.5),(s*16.9,-2.0,zs+5.25),b,1.2)
 # padded inserts and harness
 soft(o,"seat_pad",(29,26,2),(0,-2.5,zs+.8),pad,.8)
 soft(o,"back_pad",(29,2,26),(0,10.6,zs+15),pad,.8)
 for s in (-1,1):
  cube(o,"shoulder_strap_%d"%(s>0),(2.2,.5,22),(s*5.5,9.45,zs+13),strap,.2)
 cube(o,"lap_belt",(30.2,.5,2.5),(0,-6,zs+6),strap,.2)
 cube(o,"crotch_strap",(2.2,.5,2.6),(0,-6,zs+2.9),strap,.2)
 cube(o,"harness_buckle",(5,1.2,4),(0,-6,zs+6),"rubber_black",.4)
 # tray resting on the arm tops, with a raised rim and two clips round the arms
 zt=zs+11.0
 cube(o,"feeding_tray",(46,20,2.2),(0,-21,zt+1.1),b,.8)
 line(o,"tray_rim",[(-22,-30,zt+2.2),(22,-30,zt+2.2),(22,-12,zt+2.2),(-22,-12,zt+2.2),(-22,-30,zt+2.2)],6,b)
 for s in (-1,1):
  cube(o,"tray_clip_%d"%(s>0),(1.6,6,4),(s*19.6,-13,zt),b,.4)
 # legs, feet and bracing
 fr=1.9;top=zs-2.5
 def leg(sx,sy,z):
  k=(top-z)/(top-1.0)             # 0 at the seat socket, 1 at the foot
  return (sx*(12+(w/2-fr-12)*k),sy*(10+(d/2-fr-10)*k),z)
 for sx in (-1,1):
  for sy in (-1,1):
   line(o,"splayed_leg_%d_%d"%(sx>0,sy>0),[(sx*12,sy*10,top),leg(sx,sy,1.0)],14,t)
   cylinder(o,"rubber_foot_%d_%d"%(sx>0,sy>0),fr,1.6,(sx*(w/2-fr),sy*(d/2-fr),.8),"rubber_black",20,.4)
  line(o,"side_stretcher_%d"%(sx>0),[leg(sx,-1,22),leg(sx,1,22)],10,t)
 line(o,"rear_stretcher",[leg(-1,1,26),leg(1,1,26)],10,t)
 zf=zs-25.0
 line(o,"footrest",[leg(-1,-1,zf),leg(1,-1,zf)],10,t)
 fy=leg(1,-1,zf)[1]
 cube(o,"footrest_plate",(30,9,1.8),(0,fy+2.0,zf+1.0+.8),b,.6)
 return o

def install(register):
 install_form(register,"highchair","baby",baby,[58, 62, 100],"Distinct original geometry for highchair baby",role="equipment")
