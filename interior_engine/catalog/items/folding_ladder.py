"""A-frame household two-step ladder with hinged upper bridge and tread platforms."""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
def two_step(p):
 o=root("folding_ladder_two_step");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 for s in (-1,1):
  x=s*w*.39
  line(o,"front_rail_"+str(s),[(x,-d*.44,2),(x*.8,-d*.08,h*.9)],8,t)
  line(o,"rear_rail_"+str(s),[(x,d*.44,2),(x*.8,d*.08,h*.9)],8,t)
  line(o,"spread_limit_chain_"+str(s),[(x*.92,-d*.25,h*.38),(x*.92,d*.25,h*.38)],2.5,t)
 for i,z in enumerate((h*.29,h*.58)):
  cube(o,"nonslip_tread_%d"%i,(w*.72,d*.27,4),(0,-d*.25+(i*d*.12),z),b,1.5)
  for j in range(4):
   cube(o,"tread_grip_%d_%d"%(i,j),(w*.62,1,.35),(0,-d*.34+(i*d*.12)+j*2,z+2.2),t,.2)
 cube(o,"hinged_top_platform",(w*.66,d*.24,4),(0,0,h*.87),b,1)
 return o
def install(register):install_form(register,"folding_ladder","two_step",two_step,(46,64,85),"Two-step A-frame folding ladder with independent rails, hinged bridge and anti-slip treads",role="equipment")
