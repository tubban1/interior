"""Ceiling carbon monoxide alarm: slim mounting base, domed housing, recessed radial sensor
grille, test button, status LED and rating label on the room-facing underside.
Non-certified visual model. The Form hangs below its origin (ceiling plane z=0, max z = 0)."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._night14_contract import install_form

def _crisp(ob,deg=35):
 mod=ob.modifiers.new("crisp_edges","EDGE_SPLIT");mod.split_angle=math.radians(deg);return ob

def ceiling(p):
 o=root("co_alarm_ceiling")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # Built with the ceiling at z=h and the button face at z=0, then dropped by h at the end.
 m=min(w,d);f=.18;g0,g1=m*.275,m*.375
 cylinder(o,"outer_mount_ring",m*.41,h*.24,(0,0,h*.88),t,64,.8)
 _crisp(lathe(o,"detector_housing",[(0,f),(g0,f),(g0,f+.4),(g1,f+.4),(g1,f),(m*.42,f),(m*.455,f+h*.06),
   (m*.485,f+h*.2),(m*.5,f+h*.42),(m*.5,h*.74),(m*.49,h*.8),(0,h*.8)],b,96))
 # Sensor grille: dark annular chamber set into the face, bridged by 24 radial ribs.
 _crisp(lathe(o,"sensor_chamber",[(g0+.02,f+.22),(g1-.02,f+.22),(g1-.02,f+.5),(g0+.02,f+.5),(g0+.02,f+.22)],"glass_ceramic_black",96))
 rm=(g0+g1)/2
 for j in range(24):
  a=2*math.pi*j/24
  cube(o,"vent_rib_%d"%j,(g1-g0-.02,.42,.24),(rm*math.cos(a),rm*math.sin(a),f+.14),b,.3).rotation_euler[2]=a
 cylinder(o,"test_button_collar",m*.165,.5,(0,0,f+.19),"glass_ceramic_black",48,.5)
 cylinder(o,"central_test_button",m*.13,f+.4,(0,0,(f+.4)/2),"lacquer_sage" if b=="lacquer_cream" else "lacquer_cream",48,.8)
 cylinder(o,"status_led",.28,.4,(0,-m*.225,f+.1),"berry_red",24,.6)
 cube(o,"rating_label",(m*.17,m*.065,.14),(0,m*.22,f+.04),"book_paper",.2)
 for s in (-1,1):cube(o,"label_text_line_%d"%s,(m*.11,.1,.06),(0,m*.22+s*.2,f-.02),"wick_black",0)
 for c in o.children:c.location.z-=h/100
 return o

def _hanging(register):
 """install_form reports a floor-style box (z 0..h); this Form hangs below the ceiling plane."""
 def reg(family,form,fn,params,md,*a,**k):
  bb=md["bbox_cm"];hz=bb["size"][2]
  md=dict(md,bbox_cm={"min":list(bb["min"][:2])+[-hz],"max":list(bb["max"][:2])+[0],"size":list(bb["size"])})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):
 install_form(_hanging(register),"co_alarm","ceiling",ceiling,[12, 12, 4],'Ceiling mounted carbon monoxide alarm visual prop, not functional',mount="ceiling",role='equipment')
