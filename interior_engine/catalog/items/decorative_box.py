"""Original independent topology: Lidded decorative keepsake box with base, visible inset lip and raised pull."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def rect(p):
 o=root("decorative_box_rect")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"bottom_panel",(w,d,1.6),(0,0,.8),b,1)
 for s in (-1,1):
  cube(o,"long_side_%d"%s,(w,1.6,h*.78),(0,s*(d-.8)/2,h*.39),b,1)
  cube(o,"end_wall_%d"%s,(1.6,d-3.2,h*.78),(s*(w-.8)/2,0,h*.39),b,1)
 cube(o,"separate_lid",(w+1.5,d+1.5,2.5),(0,0,h*.84),t,1.5)
 cube(o,"lid_recessed_panel",(w*.72,d*.69,.7),(0,0,h*.84+1.6),b,.5)
 cylinder(o,"lid_pull",2.8,2.6,(0,-d*.28,h*.91),t,24,.4)
 for s in (-1,1):
  cube(o,"corner_inlay_%d"%s,(2,d*.65,.7),(s*w*.38,0,h*.86),t,.3)
 return o

def install(register):
 install_form(register,"decorative_box","rect",rect,[33, 24, 17],'Lidded decorative keepsake box with base, visible inset lip and raised pull',role="equipment")
