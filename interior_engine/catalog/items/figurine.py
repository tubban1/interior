"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette.

2026-11-18 repair r12: rebuilt as a glazed standing figure in a long dress with clasped hands,
a face and a glazed hair cap on a simple plinth (see small()); the r10 notes below are history.
2026-11-17 repair r10: rebuilt as a smooth stylised ceramic sculpture instead of primitive
cylinders. Every body part is a turned or ellipsoid solid that overlaps its neighbour: feet, tapered
legs, an oval turned torso with hips, waist and rounded shoulders, shoulder / elbow joints, tapered
arms with hands, a neck, an egg-shaped head with nose and a hair bun, on a stepped turned plinth.
Lacquer body choices are rendered as the matching glazed stoneware (ceramic_sage / ceramic)."""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items.lamp import lathe,rod
from interior_engine.catalog.items._night14_contract import install_form

def _glaze(name):
 """Round-12: glossy glazed-stoneware Form-local variants (low roughness, a narrow colour ramp so
 the fine ceramic speckle reads as a smooth glaze instead of raw clay noise)."""
 from interior_engine.catalog.items.tableware import material_variant
 spec={"lacquer_sage":("ceramic_sage",("#879479","#97A38A")),
       "lacquer_cream":("ceramic",("#E2D9C9","#EEE7D9")),
       "charcoal":("ceramic_charcoal",("#3C3A37","#4A4844"))}
 if name not in spec:return None
 base,ramp=spec[name]
 return material_variant(base,"figurine_glaze_r12_"+name,ramp=ramp,rough=.14,bump_strength=.04)


def _use(ob,mat):
 if mat is not None:
  for i in range(len(ob.data.materials)):ob.data.materials[i]=mat
 return ob


def _ellipsoid(o,part,c,r,mat,glaze=None):
 prof=[(math.sin(math.pi*i/16),-math.cos(math.pi*i/16)) for i in range(17)]
 prof[0]=(0,-1.0);prof[-1]=(0,1.0)
 ob=lathe(o,part,prof,mat,32)
 ob.scale=tuple(r);ob.location=tuple(v/100 for v in c)
 return _use(ob,glaze)


def small(p):
 """Round-12 repair (review: a crude mannequin with tube legs, a block torso, no face, a stiff
 A-pose, tiny slipper feet, matte speckled clay and a mismatched dark metal base). Now a
 conventional glazed-stoneware figurine of a standing woman in a long dress:
 - one smooth turned body (oval section): a flared full-length skirt standing on its hem,
   a waist with a raised sash, bust and sloping shoulders, no legs or feet;
 - relaxed arms falling from rounded shoulders, elbows slightly out, the hands clasped in front
   of the waist;
 - a neck and an egg-shaped head with a nose, chin and a contrasting glazed hair cap with a
   low chignon at the back;
 - glossy glaze (sage / cream body; charcoal hair) on a simple turned plinth: the metal_dark
   trim becomes a charcoal glazed plinth, brass and oak stay brass and oak."""
 o=root("figurine_small")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 body_glaze=_glaze(b);fm=b if body_glaze is None else "ceramic_sage"
 hair_glaze=_glaze("charcoal")
 # Simple turned plinth (top at zp) with a softly rounded top edge.
 r0=min(w*.43,d*.5);zp=2.9*min(1.0,h/29)
 pl=lathe(o,"display_plinth",[(0,0),(r0,0),(r0,zp*.8),(r0-.12,zp*.95),(r0-.35,zp),(0,zp)],
          "ceramic_charcoal" if t=="metal_dark" else t,64)
 if t=="metal_dark":_use(pl,hair_glaze)
 # Figure designed 24.57 cm tall above the plinth (hair-cap top), scaled to fit h exactly.
 k=(h-zp)/24.57
 def P(x,y,z):return (x*k,y*k,zp+z*k)
 # Dress body: hem 0.1 into the plinth, flared skirt, waist, bust, shoulders closing at the neck.
 prof=[(0,-.1),(3.3,-.1),(3.45,.25),(3.35,1.0),(3.0,3.5),(2.55,7.0),(2.1,10.5),(1.7,12.9),
       (1.6,13.8),(1.72,15.0),(2.0,16.6),(2.02,17.6),(1.85,18.55),(1.35,19.25),(.75,19.65),(0,19.75)]
 tor=_use(lathe(o,"dress_body",[(r*k,zp+z*k) for r,z in prof],fm,64),body_glaze)
 tor.scale=(1,.7,1)
 # raised sash at the waist (same oval section)
 sash=[(0,zp+13.35*k),(1.74*k,zp+13.4*k),(1.78*k,zp+13.75*k),(1.74*k,zp+14.1*k),(0,zp+14.15*k)]
 sh=_use(lathe(o,"waist_sash",sash,fm,64),body_glaze);sh.scale=(1,.7,1)
 for s in (-1,1):
  tag="left" if s<0 else "right"
  _ellipsoid(o,"shoulder_"+tag,P(s*1.75,0,18.45),(.6*k,.55*k,.6*k),fm,body_glaze)
  _use(rod(o,"upper_arm_"+tag,P(s*1.8,0,18.4),P(s*2.2,.25,14.9),.5*k,.42*k,fm,32,.2*k),body_glaze)
  _ellipsoid(o,"elbow_"+tag,P(s*2.2,.25,14.9),(.42*k,.42*k,.42*k),fm,body_glaze)
  _use(rod(o,"forearm_"+tag,P(s*2.2,.25,14.9),P(s*.55,-1.35,13.75),.42*k,.34*k,fm,32,.15*k),body_glaze)
 _ellipsoid(o,"clasped_hands",P(0,-1.45,13.7),(.8*k,.45*k,.55*k),fm,body_glaze)
 # Neck, head (nose and chin), glazed hair cap and chignon.
 _use(lathe(o,"neck",[(0,zp+19.2*k),(.55*k,zp+19.2*k),(.5*k,zp+21.2*k),(0,zp+21.2*k)],fm,32),body_glaze)
 _ellipsoid(o,"head",P(0,-.1,22.6),(1.3*k,1.45*k,1.7*k),fm,body_glaze)
 _ellipsoid(o,"nose",P(0,-1.5,22.45),(.18*k,.25*k,.38*k),fm,body_glaze)
 _ellipsoid(o,"chin",P(0,-.85,21.35),(.6*k,.35*k,.45*k),fm,body_glaze)
 _ellipsoid(o,"hair_cap",P(0,.15,22.95),(1.38*k,1.5*k,1.62*k),"ceramic_charcoal",hair_glaze)
 _ellipsoid(o,"hair_chignon",P(0,1.45,22.4),(.8*k,.65*k,.7*k),"ceramic_charcoal",hair_glaze)
 return o

def install(register):
 install_form(register,"figurine","small",small,[15, 12, 29],'Small abstract human standing figurine on plinth with articulated silhouette',role="equipment")
