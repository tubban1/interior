"""Pour-over filter-drip coffee maker: a clear glass server (real wall, heavy base, pulled pouring
lip, banded curved handle, brewed coffee inside) carrying a hollow cone dripper whose flange sits
on the server rim, with a paper filter and a bed of grounds."""
import math
from interior_engine.catalog.modeling import root,line
from interior_engine.catalog.items.lamp import lathe,_round,_spline
from interior_engine.catalog.items._decor import vessel_profile
from interior_engine.catalog.items.tableware import clear_glass,use_material
from interior_engine.catalog.items.carafe import _catmull,_pull_spout
from interior_engine.catalog.items._night14_contract import install_form

def _at(outer,z):
 """Outer radius of an (r,z) profile at height z (linear between samples)."""
 for (r0,z0),(r1,z1) in zip(outer,outer[1:]):
  if z0<=z<=z1:return r0+(r1-r0)*(z-z0)/max(1e-9,z1-z0)
 return outer[-1][0]

def _band(o,part,ri,ro,z0,z1,mat):
 return lathe(o,part,_round([(ri,z0),(ro,z0),(ro,z1),(ri,z1),(ri,z0)],.12),mat,64)

def filter_drip(p):
 o=root("coffee_press_filter_drip")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # ---- glass server (handle on +Y, pouring lip on -Y)
 R=w*.32;H=h*.62;wall=.4;ft=1.1
 outer=_spline([(R*.9,0),(R,1.3),(R,H*.42),(R*.9,H*.64),(R*.68,H*.82),(R*.67,H*.92),(R*.8,H)],30)
 glass=lathe(o,"coffee_carafe",vessel_profile(outer,wall,ft),"glass",64)
 use_material(glass,clear_glass("glass_coffee_server"))
 _pull_spout(glass,H,1.2,0.0)                      # "pour_spout": pulled lip, same shell as the rim
 lvl=H*.36
 pts=[(r-wall-.05,z) for r,z in outer if ft+.4<z<lvl]
 coffee=[(0.0,ft+.03),(max(.1,pts[0][0]-.4),ft+.03)]+pts+[(pts[-1][0],lvl),(0.0,lvl)]
 use_material(lathe(o,"brewed_coffee",coffee,"water_clear",48),clear_glass("coffee_brew","#3A2314",.9,.08))
 zb=H*.2;zt=H*.84
 rb=_at(outer,zb);rt=_at(outer,zt)
 _band(o,"bottom_metal_band",rb-.08,rb+.3,zb-.7,zb+.7,t)
 _band(o,"neck_metal_band",rt-.08,rt+.3,zt-.6,zt+.6,t)
 hp=[(0,rt+.2,zt),(0,rt+2.6,zt+.5),(0,rt+4.6,zt-1.6),(0,rt+4.9,(zt+zb)/2+1),(0,R+3.0,zb+2.2),(0,R+1.6,zb+.5),(0,rb+.2,zb)]
 line(o,"carafe_handle",_catmull(hp),5.5,t)
 # ---- cone dripper: stub in the server neck, flange resting on the rim, hollow 4 mm cone
 zf=H+.15;zc0=H+2.0;zr=h-1.0;Rt=w*.36
 prof=[(1.3,H-1.4),(2.2,H-1.4),(2.2,zf),(R*.98,zf),(R*.98,zf+.7),(2.9,zf+.85),(2.4,zc0),(Rt,zr),(Rt,zr+.35),
       (Rt-.42,zr+.35),(2.0,zc0+.15),(1.3,zc0-.35),(1.3,H-1.4)]
 lathe(o,"filter_cone_lower",_round(prof,.15),b,64)
 so=(Rt-2.4)/(zr-zc0);si=(Rt-.42-2.0)/(zr+.35-zc0-.15)
 rc=lambda z:2.4+(z-zc0)*so                         # outer cone radius
 rin=lambda z:2.0+(z-zc0-.15)*si                    # inner cone radius
 za=zc0+6.2;zd=zc0+2.6
 ear=[(0,rc(za)-.15,za),(0,rc(za)+1.8,za+.5),(0,rc(za)+2.4,za-1.3),(0,rc(zd)+2.0,zd+.3),(0,rc(zd)-.15,zd)]
 line(o,"dripper_handle",_catmull(ear),4.5,b)
 # paper filter lining the cone, standing 6 mm above its rim, and the coffee bed inside it
 zp=zc0+.3;ro=lambda z:rin(z)-.05
 paper=[(0,zp),(ro(zp),zp),(ro(h),h),(ro(h)-.14,h),(ro(zp+.2)-.14,zp+.2),(0,zp+.2)]
 lathe(o,"filter_cone_upper",paper,"book_paper",64)
 zg=zc0+(zr-zc0)*.55;ri=lambda z:ro(z)-.16
 grounds=[(0,zp+.18),(ri(zp+.18),zp+.18),(ri(zg),zg),(ri(zg)-1.2,zg-.15),(0,zg-.5)]
 lathe(o,"coffee_grounds",grounds,"soil",48)
 return o

def install(register):
 install_form(register,"coffee_press","filter_drip",filter_drip,[18, 18, 33],"ChatGPT-authored distinct topology for coffee_press/filter_drip; geometry is a visual reference, not a safety-certified product",role="equipment")
