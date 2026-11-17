"""Original independent topology: Acoustic drum kit: bass, snare, toms, floor tom, cymbals and metal stands."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

def acoustic(p):
 o=root("drum_kit_acoustic")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 bass=cylinder(o,"bass_drum",d*.26,32,(0,-d*.1,h*.31),b,48,2);bass.rotation_euler[0]=math.pi/2
 for i,(x,y,z,r,dep) in enumerate([(-w*.26,-d*.25,h*.53,15,17),(w*.23,-d*.22,h*.74,13,18),(0,d*.20,h*.73,16,19),(w*.31,d*.22,h*.45,20,31)]):
  cylinder(o,"tom_or_snare_shell_%d"%i,r,dep,(x,y,z),b,48,1.5)
  cylinder(o,"drum_head_%d"%i,r*.94,1.2,(x,y,z+dep/2),t,48,.4)
  for k in range(6):
   a=2*math.pi*k/6
   line(o,"tension_rod_%d_%d"%(i,k),[(x+r*.92*math.cos(a),y+r*.92*math.sin(a),z-dep*.45),(x+r*.92*math.cos(a),y+r*.92*math.sin(a),z+dep*.45)],1.5,t)
 for i,(x,y,z) in enumerate([(-w*.40,d*.25,h*.86),(w*.38,-d*.1,h*.97)]):
  line(o,"cymbal_stand_%d"%i,[(x,y,4),(x,y,z)],4,t)
  cylinder(o,"cymbal_%d"%i,20,1.1,(x,y,z),"brass",48,.3)
 for i,x in enumerate((-w*.3,w*.3)):
  line(o,"kick_stand_%d"%i,[(x,-d*.15,0),(x,-d*.15,h*.32)],3,t)
 return o

def install(register):
 install_form(register,"drum_kit","acoustic",acoustic,[160, 140, 118],'Acoustic drum kit: bass, snare, toms, floor tom, cymbals and metal stands',role="equipment")
