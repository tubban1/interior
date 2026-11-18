"""Pour-over filter-drip coffee maker: a waisted glass server (thick wall, heavy base, pulled
pouring lip, brewed coffee inside) with a neck collar that carries the handle, and a hollow cone
dripper whose base flange rests on the server rim (locating ring inside the mouth), lined with a
fluted paper filter holding a bed of grounds."""
import math
from interior_engine.catalog.modeling import root,line
from interior_engine.catalog.items.lamp import lathe,rod,_round,_spline
from interior_engine.catalog.items._decor import vessel_profile
from interior_engine.catalog.items.tableware import clear_glass,material_variant,use_material
from interior_engine.catalog.items.carafe import _catmull
from interior_engine.catalog.items._night14_contract import install_form

def _at(outer,z):
 """Outer radius of an (r,z) profile at height z (linear between samples)."""
 for (r0,z0),(r1,z1) in zip(outer,outer[1:]):
  if z0<=z<=z1:return r0+(r1-r0)*(z-z0)/max(1e-9,z1-z0)
 return outer[-1][0]

def _lip(ob,z0,z1,reach):
 """Pull the rim outward on the -Y side into a pouring lip (outer and inner wall move together,
 so the lip keeps its wall thickness). Only heights above z0 move, fully at z1 and above."""
 for v in ob.data.vertices:
  x,y,z=(c*100 for c in v.co)
  rr=math.hypot(x,y)
  if rr<1e-6 or z<=z0:continue
  k=max(0.0,-y/rr)**8*min(1.0,(z-z0)/(z1-z0))**2
  if k<=0:continue
  s=(rr+reach*k)/rr
  v.co=(x*s/100,y*s/100,z/100)
 ob.data.update()

def _flute(ob,z0,z1,amp,n):
 """Press n pleats into a lathed paper cone: radius reduced by up to amp, growing from z0 to z1."""
 for v in ob.data.vertices:
  x,y,z=(c*100 for c in v.co)
  rr=math.hypot(x,y)
  if rr<1e-6 or z<=z0:continue
  f=min(1.0,(z-z0)/(z1-z0))
  s=(rr-amp*f*(.5+.5*math.cos(n*math.atan2(y,x))))/rr
  v.co=(x*s/100,y*s/100,z/100)
 ob.data.update()

def filter_drip(p):
 o=root("coffee_press_filter_drip")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # ---- glass server (handle on +Y, pouring lip on -Y): 5.5 mm wall, 14 mm solid base
 R=w*.32;H=h*.62;wall=.55;ft=1.4
 outer=_spline([(R*.9,0),(R,1.4),(R,H*.48),(R*.94,H*.66),(R*.77,H*.80),(R*.70,H*.87),(R*.71,H-1.3),(R*.84,H)],40)
 glass=lathe(o,"coffee_carafe",vessel_profile(outer,wall,ft),"glass",64)
 use_material(glass,clear_glass("glass_coffee_server_r8","#B4B8AE",.32,.05))
 _lip(glass,H-1.3,H,1.0)                           # "pour_spout": pulled lip, same shell as the rim
 # brewed coffee: opaque dark body filling the lower part of the server
 lvl=H*.4
 pts=[(r-wall-.05,z) for r,z in outer if ft+.45<z<lvl]
 coffee=[(0.0,ft+.03),(max(.1,pts[0][0]-.4),ft+.03)]+pts+[(pts[-1][0],lvl),(0.0,lvl)]
 use_material(lathe(o,"brewed_coffee",coffee,"glass",48),material_variant("glass","coffee_brew_r8",color="#3B1E0E",rough=.12,transmission=0.0,preview_alpha=1.0))
 # neck collar hugging the waist of the server; the handle grows out of it
 zc0=H*.79;zc1=H-1.6
 neck=[(r,z) for r,z in outer if zc0<=z<=zc1]
 band=[(neck[0][0]-.12,neck[0][1])]+[(r+.32,z) for r,z in neck]+[(r-.12,z) for r,z in reversed(neck)]
 lathe(o,"neck_metal_band",band,t,64)
 zm=(zc0+zc1)/2;rc=_at(outer,zm)+.32
 hp=[(0,rc-.2,zm+.3),(0,rc+2.4,zm+.8),(0,R+3.4,zm-1.3),(0,R+3.8,H*.52),(0,R+3.1,H*.31),(0,R+1.7,H*.22)]
 line(o,"carafe_handle",_catmull(hp),6,t)
 rod(o,"carafe_handle_tip",(0,R+1.91,H*.22+.28),(0,R+1.43,H*.22-.36),.66,.66,t,20,.4)
 # ---- cone dripper: locating ring inside the server mouth, flange resting on the rim, hollow cone
 zf=H+.15;zc=H+2.0;zr=h-1.0;Rt=w*.36;Rf=R*.98
 prof=[(1.1,H-1.3),(3.0,H-1.3),(3.0,zf),(Rf,zf),(Rf,zf+.7),(2.9,zf+.85),(2.4,zc),(Rt,zr),(Rt,zr+.35),
       (Rt-.42,zr+.35),(2.0,zc+.15),(1.1,zc-.35),(1.1,H-1.3)]
 lathe(o,"filter_cone_lower",_round(prof,.15),b,64)
 si=(Rt-.42-2.0)/(zr+.35-zc-.15)
 rin=lambda z:2.0+(z-zc-.15)*si                     # inner cone radius
 # pleated paper filter lining the cone, standing 6 mm above its rim, and the coffee bed inside it
 zp=zc+.3;ro=lambda z:rin(z)-.05;amp=.45
 paper=[(0,zp),(ro(zp),zp)]+[(ro(zp+(h-zp)*k/10),zp+(h-zp)*k/10) for k in range(1,11)]
 paper+=[(ro(h)-.14,h)]+[(ro(zp+.2+(h-zp-.2)*k/10)-.14,zp+.2+(h-zp-.2)*k/10) for k in range(9,-1,-1)]+[(0,zp+.2)]
 _flute(lathe(o,"filter_cone_upper",paper,"book_paper",96),zp+.5,h,amp,16)
 fl=lambda z:amp*max(0.0,min(1.0,(z-zp-.5)/(h-zp-.5)))
 zg=zc+(zr-zc)*.55;ri=lambda z:ro(z)-.14-fl(z)-.06
 grounds=[(0,zp+.18),(ri(zp+.18),zp+.18),(ri(zg),zg),(ri(zg)-1.2,zg-.15),(0,zg-.5)]
 lathe(o,"coffee_grounds",grounds,"soil",48)
 return o

def install(register):
 install_form(register,"coffee_press","filter_drip",filter_drip,[18, 18, 33],"ChatGPT-authored distinct topology for coffee_press/filter_drip; geometry is a visual reference, not a safety-certified product",role="equipment")
