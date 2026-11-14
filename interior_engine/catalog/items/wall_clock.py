"""Round wall clock with indexed dial, distinct hands and rear mounting bracket."""
import math
from interior_engine.catalog.modeling import root,cylinder,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def round(p):
 o=root("wall_clock_round");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 r=min(w,h)*.50;cy=h/2
 c=cylinder(o,"circular_clock_case",r,d*.70,(0,0,cy),b,72,1.2);c.rotation_euler[0]=math.pi/2
 c=cylinder(o,"clock_face",r*.90,.6,(0,-d*.38,cy),"lacquer_cream",72,.2);c.rotation_euler[0]=math.pi/2
 for j in range(12):
  a=2*math.pi*j/12
  x=r*.79*math.sin(a);z=cy+r*.79*math.cos(a)
  cube(o,"hour_marker_%02d"%j,(1.2,.7,2.7),(x,-d*.47,z),t,.2).rotation_euler[1]=-a
 line(o,"short_hour_hand",[(0,-d*.49,cy),(r*.34,-d*.49,cy+r*.10)],3.2,t)
 line(o,"long_minute_hand",[(0,-d*.51,cy),(-r*.13,-d*.51,cy+r*.64)],2.2,t)
 cylinder(o,"hand_axle",1.8,1.5,(0,-d*.54,cy),"brass",20,.3).rotation_euler[0]=math.pi/2
 cube(o,"wall_hook",(w*.13,d*.20,h*.10),(0,d*.32,h*.85),t,.3)
 return o
def install(register):
    def register_with_visible_body(family, form, fn, params, metadata, layout_rules, **kwargs):
        # The case uses body, the indices and hands use trim. Both enumerations
        # must change a real material; preserve the approved dark-metal look.
        params["body"]["default"] = "metal_dark"
        register(family, form, fn, params, metadata, layout_rules, **kwargs)
    install_form(register_with_visible_body,"wall_clock","round",round,(38,6,38),
        "Functional visual wall clock with round dial, twelve hour indices, two clock hands and wall bracket",
        mount="wall",role="decor")
