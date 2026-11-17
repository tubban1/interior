"""Original independent topology: Free-standing multi-tier cat climbing tower with scratching columns and perches."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def multi_level(p):
 o=root("cat_tree_multi_level")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"weighted_footplate",(w*.85,d*.85,5),(0,0,2.5),t,2)
 for i,(x,y,z,level) in enumerate([(-w*.22,0,h*.32,0),(w*.23,d*.12,h*.61,1),(-w*.15,-d*.08,h*.88,2)]):
  cylinder(o,"sisal_support_%d"%i,5.2,z-5,(x,y,(z+5)/2),"oak",24,1)
  for j in range(8):
   line(o,"sisal_rope_%d_%d"%(i,j),[(x+5.4*math.cos(a*math.pi/8),y+5.4*math.sin(a*math.pi/8),6+j*(z-7)/8) for a in range(17)],2.5,t)
  soft(o,"carpet_perch_%d"%level,(w*.58,d*.54,5),(x,y,z+2.5),b,2)
 cylinder(o,"top_cat_hideout",w*.20,27,(-w*.15,-d*.08,h*.77),b,32,2)
 cube(o,"hideout_entrance_trim",(w*.26,2,20),(-w*.15,-d*.08-d*.19,h*.77),t,1)
 return o

def install(register):
 install_form(register,"cat_tree","multi_level",multi_level,[75, 75, 160],'Free-standing multi-tier cat climbing tower with scratching columns and perches',role="equipment")
