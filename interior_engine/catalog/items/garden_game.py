"""Distinct ChatGPT-authored parametric garden_game/cornhole Form."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def cornhole(p):
 o=root("garden_game_cornhole")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 cube(o,"sloped_board",(w*.95,d*.94,3),(0,0,h*.55),b,1).rotation_euler[0]=-.18
 for s in (-1,1):
  cube(o,"rear_leg_"+str(s),(5,5,h*.8),(s*w*.4,d*.37,h*.4),t,1)
  cube(o,"side_rail_"+str(s),(4,d*.87,9),(s*w*.46,0,h*.47),t,1)
 cylinder(o,"hole_recess",d*.14,1.5,(0,d*.29,h*.67),"metal_dark",48,.4)
 return o

def install(register):
 install_form(register,"garden_game","cornhole",cornhole,[120, 65, 32],"Distinct original geometry for garden_game cornhole",role="equipment")
