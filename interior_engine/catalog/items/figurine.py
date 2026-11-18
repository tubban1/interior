"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette.

2026-11-17 repair r10: rebuilt as a smooth stylised ceramic sculpture instead of primitive
cylinders. Every body part is a turned or ellipsoid solid that overlaps its neighbour: feet, tapered
legs, an oval turned torso with hips, waist and rounded shoulders, shoulder / elbow joints, tapered
arms with hands, a neck, an egg-shaped head with nose and a hair bun, on a stepped turned plinth.
Lacquer body choices are rendered as the matching glazed stoneware (ceramic_sage / ceramic)."""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items.lamp import lathe,rod
from interior_engine.catalog.items._night14_contract import install_form

_GLAZE={"lacquer_sage":"ceramic_sage","lacquer_cream":"ceramic"}


def _ellipsoid(o,part,c,r,mat):
 prof=[(math.sin(math.pi*i/16),-math.cos(math.pi*i/16)) for i in range(17)]
 prof[0]=(0,-1.0);prof[-1]=(0,1.0)
 ob=lathe(o,part,prof,mat,32)
 ob.scale=tuple(r);ob.location=tuple(v/100 for v in c)
 return ob


def small(p):
 o=root("figurine_small")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"];fm=_GLAZE.get(b,b)
 # Stepped turned plinth (top at zp).
 r0=min(w*.43,d*.5);zp=2.9*min(1.0,h/29)
 lathe(o,"display_plinth",[(0,0),(r0,0),(r0,zp*.52),(r0-.2,zp*.59),(r0*.78,zp*.59),(r0*.78,zp*.93),
  (r0*.78-.2,zp),(0,zp)],t,64)
 # Figure designed 24.35 cm tall above the plinth, scaled to fit the height exactly.
 k=(h-zp)/24.35
 def P(x,y,z):return (x*k,y*k,zp+z*k)
 for s in (-1,1):
  tag="left" if s<0 else "right"
  _ellipsoid(o,"foot_"+tag,P(s*1.0,-.5,.45),(.6*k,1.3*k,.5*k),fm)
  rod(o,"sculpted_leg_"+tag,P(s*1.0,0,.6),P(s*1.0,0,11.1),.45*k,.95*k,fm,32,.2*k)
  _ellipsoid(o,"shoulder_"+tag,P(s*2.3,0,18.1),(.62*k,.62*k,.62*k),fm)
  rod(o,"sculpted_arm_"+tag,P(s*2.3,0,18.1),P(s*2.75,.1,14.7),.55*k,.45*k,fm,32,.2*k)
  _ellipsoid(o,"elbow_"+tag,P(s*2.75,.1,14.7),(.45*k,.45*k,.45*k),fm)
  rod(o,"forearm_"+tag,P(s*2.75,.1,14.7),P(s*2.6,-.3,11.7),.45*k,.35*k,fm,32,.15*k)
  _ellipsoid(o,"hand_"+tag,P(s*2.58,-.32,11.1),(.38*k,.3*k,.7*k),fm)
 # Oval turned torso: hips, waist, chest, rounded shoulders closing at the neck.
 prof=[(0,9.7),(1.7,9.8),(2.1,10.7),(2.15,11.7),(1.85,13.3),(1.75,14.3),(2.1,16.6),(2.55,18.4),
       (2.3,19.1),(1.4,19.6),(.7,19.8),(0,19.85)]
 tor=lathe(o,"standing_torso",[(r*k,zp+z*k) for r,z in prof],fm,64)
 tor.scale=(1,.62,1)
 lathe(o,"neck",[(0,zp+19.3*k),(.62*k,zp+19.3*k),(.55*k,zp+20.9*k),(0,zp+20.9*k)],fm,32)
 _ellipsoid(o,"head",P(0,-.1,22.5),(1.35*k,1.55*k,1.85*k),fm)
 _ellipsoid(o,"nose",P(0,-1.6,22.35),(.2*k,.3*k,.4*k),fm)
 _ellipsoid(o,"hair_bun",P(0,.9,23.5),(.7*k,.7*k,.7*k),fm)
 return o

def install(register):
 install_form(register,"figurine","small",small,[15, 12, 29],'Small abstract human standing figurine on plinth with articulated silhouette',role="equipment")
