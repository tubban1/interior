"""Freestanding floor mop and broom rack with hanging clamps and drip tray.

2026-11-18 repair r11 (review: handles were 8 mm sticks ending in sage blocks, no mop heads;
clips and blocks floated in front of a bare rectangle frame; tray had odd pockets): rebuilt as a
real utility rack. A lipped drip tray (floor slab inside four rim walls, no coplanar feet), two
square-tube uprights standing on base flanges, a top crossbar, a clamp rail and a lower
stretcher through the uprights. Five spring clamps are screwed to the rail front (back plate +
two rubber jaws biting the handle). Each tool is a real 2.4 cm handle standing on the tray floor
on its own head: string mops (cotton cone + ferrule), push brooms (stock + bristle block) and a
flat microfibre mop. Same params/defaults/bbox (83 x 36 x 155).
"""
from interior_engine.catalog.modeling import root,cube,cylinder,tapered_leg
from interior_engine.catalog.items._night14_contract import install_form


def _tool(o,i,kind,x,y,top,hw,b,t):
 """One tool standing on the tray floor (top at z=2.2) and held by its clamp."""
 if kind=="string_mop":
  tapered_leg(o,"mop_strands_%d"%i,5.0,min(12.0,hw),14,(x,y,2+7),"cotton",24)
  cylinder(o,"mop_ferrule_%d"%i,1.7,4,(x,y,17.5),"stainless",24,.4)
  start=18.5
 elif kind=="broom":
  cube(o,"broom_bristles_%d"%i,(hw-.6,3.6,7.2),(x,y,2+3.6),"jute_rug",.8)
  cube(o,"broom_stock_%d"%i,(hw,4.4,3),(x,y,10.4),"oak",1)
  cylinder(o,"broom_socket_%d"%i,1.6,3,(x,y,12.8),t,24,.4)
  start=13.5
 else:  # flat microfibre mop
  cube(o,"flat_mop_pad_%d"%i,(hw,9,1.8),(x,y,2+.9),"cotton_white",.6)
  cube(o,"flat_mop_plate_%d"%i,(hw-.9,8,1),(x,y,4.2),b,.4)
  cylinder(o,"flat_mop_swivel_%d"%i,1.1,4,(x,y,6.5),t,20,.3)
  start=8.0
 cylinder(o,"tool_handle_%d"%i,1.2,top-start,(x,y,(top+start)/2),"oak",24,.6)
 cylinder(o,"handle_end_cap_%d"%i,1.3,2.4,(x,y,top+.6),"rubber_black",24,.5)


def freestanding(p):
 o=root("mop_holder_freestanding");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # Drip tray: slab inset inside four rim walls (rim defines the outside, no coplanar faces).
 cube(o,"drip_tray_floor",(w-1.0,d-1.0,2.0),(0,0,1.2),b,.6)
 for s in (-1,1):
  cube(o,"tray_rim_long_"+str(s),(w,1.2,4.5),(0,s*(d/2-.6),2.25),b,.5)
  cube(o,"tray_rim_end_"+str(s),(1.2,d-2.0,4.4),(s*(w/2-.6),0,2.2),b,.5)
 # Frame: two 4 cm square uprights on base flanges, top crossbar, clamp rail through the posts.
 yf=8.0;ux=w/2-6
 for s in (-1,1):
  cube(o,"upright_"+str(s),(4,4,h-2-3.8),(s*ux,yf,(2+h-3.8)/2+.1),t,1)
  cube(o,"upright_base_flange_"+str(s),(8,8,1),(s*ux,yf,2.4),t,.4)
 cube(o,"top_crossbar",(2*ux+4,4.4,4),(0,yf,h-2),t,1)
 zr=h*.74
 cube(o,"clamp_rail",(2*ux+2,3,5),(0,yf,zr),t,.8)
 cube(o,"lower_stretcher",(2*ux+2,2.4,2.4),(0,yf,h*.30),t,.6)
 kinds=("string_mop","broom","flat_mop","broom","string_mop")
 hy=yf-4.4;top=h-12
 sp=(ux-6.5)/2;hw=min(12.5,sp*.86)
 for i in range(5):
  x=(i-2)*sp
  # Spring clamp: back plate screwed to the rail front face (y=yf-1.5), two rubber jaws gripping.
  cube(o,"clamp_back_plate_%d"%i,(7,1.5,6),(x,yf-2.15,zr),t,.4)
  for s in (-1,1):
   cylinder(o,"clamp_rubber_jaw_%d_%d"%(i,s),1.1,4.5,(x+s*2.1,yf-3.8,zr),"rubber_black",20,.3)
  _tool(o,i,kinds[i],x,hy,top,hw,b,t)
 return o


def install(register):install_form(register,"mop_holder","freestanding",freestanding,(83,36,155),"Freestanding five-position spring-clamp mop rack with real handles, drip tray and anti-tip feet",role="storage")
