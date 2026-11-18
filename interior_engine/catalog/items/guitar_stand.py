"""Tripod guitar stand: cast hub, three splayed legs on rubber feet, foam-sleeved lower cradle arms
with upturned lips, and a tall mast ending in a foam-padded neck yoke."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form

def single(p):
 # 2026-11-17 repair r10: rebuilt as a real tripod stand. Three-point footprint (two front feet
 # wide apart, one rear foot) on rubber pads that sit on the floor (z=0); every tube starts inside
 # the cast hub and ends inside a foot, the yoke collar or under its foam sleeve. Front is -y: the
 # guitar body rests on the padded arms and leans back into the yoke. Outer size = width x depth x
 # height exactly (feet reach +-w/2, +-d/2; yoke foam tops out at h).
 o=root("guitar_stand_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 foam="rubber_black"
 hub=(0,3,h*.26)                      # cast junction block
 cube(o,"cast_leg_hub",(6.5,6.5,7.5),hub,t,1.2)
 fr=2.6                               # rubber foot radius
 feet=[(-(w/2-fr),-(d/2-fr)),((w/2-fr),-(d/2-fr)),(0,d/2-fr)]
 for i,(x,y) in enumerate(feet):
  cylinder(o,"rubber_foot_%d"%i,fr,2.4,(x,y,1.2),"rubber_black",24,.6)
  line(o,"splayed_leg_%d"%i,[(hub[0]*.5+x*.04,hub[1]+(y-hub[1])*.04,hub[2]-1.5),(x,y,1.6)],11,b)
 # mast from the hub up to the yoke collar, leaning slightly back like the guitar neck
 ytop=8.0;zc=h-10.0
 line(o,"neck_mast",[(0,hub[1],hub[2]+2),(0,ytop,zc-1.5)],13,b)
 cube(o,"yoke_collar",(10,4.6,3.6),(0,ytop,zc),t,1)
 # foam U-yoke: bottom bar buried in the collar, prongs rise to the top edge (z=h)
 line(o,"padded_neck_yoke",[(-3.8,ytop,h),(-3.8,ytop,zc+1.2),(3.8,ytop,zc+1.2),(3.8,ytop,h)],13,foam)
 # lower cradle: steel arms out of the hub, foam sleeves with upturned front lips
 for s in (-1,1):
  a0=(s*1.6,hub[1]-1.5,hub[2]+1.0);a1=(s*9.5,-12.5,hub[2]+3.5)
  line(o,"cradle_arm_"+str(s),[a0,a1],10,t)
  k=.35;m=tuple(a0[i]+(a1[i]-a0[i])*k for i in range(3))
  line(o,"cradle_foam_"+str(s),[m,a1,(s*9.5,-15.5,hub[2]+9.5)],18,foam)
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
