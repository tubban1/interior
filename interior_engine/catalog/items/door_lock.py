"""Electronic door lock with keypad, separate deadbolt escutcheon, thumb turn and lever handle.

Round-10 repair: a slim (1.6 cm) radiused exterior escutcheon on a stainless mounting plate;
a black glass touch keypad in a stainless bezel with backlit numerals 1-9, *, 0, # and a status
LED; a round rose with a round-bar ergonomic lever; a key-override cylinder.
Round-12 repair: a matching interior unit (housing, battery cover, thumbturn, lever) across a 4 cm
door gap, joined by the spindle and two through-bolts; no free-standing latch."""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.items.tableware import material_variant,use_material
from interior_engine.catalog.items._night14_contract import install_form

# 7-segment numerals: a top, b upper right, c lower right, d bottom, e lower left, f upper left, g middle
_SEG={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc",
      "7":"abc","8":"abcdefg","9":"abcfgd"}

def _strokes(parent,part,strokes,radius_mm,material):
 """One curve object holding many short capped tube strokes (cm points)."""
 cv=bpy.data.curves.new(part,"CURVE");cv.dimensions="3D";cv.bevel_depth=radius_mm/1000
 cv.bevel_resolution=2;cv.use_fill_caps=True
 for pts in strokes:
  sp=cv.splines.new("POLY");sp.points.add(len(pts)-1)
  for it,p in zip(sp.points,pts):it.co=tuple(v/100 for v in p)+(1,)
 ob=bpy.data.objects.new(part,cv);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);cv.materials.append(material)
 return ob

def _glyph(ch,cx,cz,y,gw=.5,gh=.86):
 hx,hz=gw/2,gh/2
 P={"TL":(-hx,hz),"TR":(hx,hz),"ML":(-hx,0),"MR":(hx,0),"BL":(-hx,-hz),"BR":(hx,-hz)}
 S={"a":("TL","TR"),"b":("TR","MR"),"c":("MR","BR"),"d":("BL","BR"),"e":("ML","BL"),"f":("TL","ML"),"g":("ML","MR")}
 out=[]
 if ch in _SEG:
  for sg in _SEG[ch]:
   a,b=S[sg];out.append([(cx+P[a][0],y,cz+P[a][1]),(cx+P[b][0],y,cz+P[b][1])])
 elif ch=="*":
  for ang in (90,30,150):
   r=math.radians(ang);dx,dz=.34*math.cos(r),.34*math.sin(r)
   out.append([(cx-dx,y,cz-dz),(cx+dx,y,cz+dz)])
 elif ch=="#":
  for sx in (-.12,.12):out.append([(cx+sx,y,cz-.38),(cx+sx,y,cz+.38)])
  for sz in (-.14,.14):out.append([(cx-.3,y,cz+sz),(cx+.3,y,cz+sz)])
 return out

def electronic(p):
 o=root("door_lock_electronic");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 bw,bh,yf=w*.6,h*.92,-2.6            # escutcheon width / height, front face y
 # Slim radiused escutcheon (1.6 cm) on a stainless mounting plate.
 cube(o,"exterior_escutcheon",(bw,1.6,bh),(0,yf+.8,h*.5),b,6)
 cube(o,"stainless_mounting_plate",(bw+.5,.5,bh+.6),(0,-.9,h*.5),"stainless",1.5)
 # Touch keypad: black glass in a stainless bezel, backlit numerals and a green status LED.
 zk=h*.66
 cube(o,"keypad_bezel",(bw*.75+.4,.2,9.0),(0,yf-.02,zk),"stainless",.6)
 cube(o,"keypad_glass",(bw*.75,.3,8.6),(0,yf-.1,zk),"display_gloss_black",.8)
 yg=yf-.25
 lit=material_variant("bulb_opal","door_lock_backlight_r10",color="#F4F7FF",rough=.3)
 strokes=[]
 for r,row in enumerate(("123","456","789","*0#")):
  for c,ch in enumerate(row):strokes+=_glyph(ch,(c-1)*1.6,zk+2.85-r*1.9,yg)
 _strokes(o,"keypad_backlit_numerals",strokes,.45,lit)
 led=material_variant("glass_opal","door_lock_status_led_r10",color="#6FD58C",rough=.2)
 use_material(cube(o,"status_led",(1.6,.12,.25),(0,yg,zk+3.85),"glass_opal",.3),led)
 # Lever: rose and a round-bar lever (1.3 cm) with a gently dropped, capped grip.
 zl=h*.36
 rose=cylinder(o,"lever_rose",1.7,.7,(0,yf-.3,zl),t,48,1.5);rose.rotation_euler[0]=math.pi/2
 line(o,"lever_handle",[(0,yf-.4,zl),(0,yf-1.8,zl),(.25,yf-2.55,zl),(.9,yf-3.0,zl),(1.8,yf-3.15,zl),
      (6.0,yf-3.15,zl-.1),(9.0,yf-3.05,zl-.4),(10.2,yf-2.95,zl-.65)],6.5,t)
 cap=cylinder(o,"lever_end_cap",.65,.5,(10.35,yf-2.95,zl-.68),t,24,1.5);cap.rotation_euler[1]=math.pi/2+.2
 # Key-override cylinder below the lever.
 zc=h*.18
 cylinder(o,"key_cylinder_ring",.95,.6,(0,yf-.15,zc),"stainless",32,1.5).rotation_euler[0]=math.pi/2
 cylinder(o,"key_cylinder_plug",.6,.1,(0,yf-.47,zc),"stainless",32,.2).rotation_euler[0]=math.pi/2
 cube(o,"key_cylinder_keyway",(.16,.1,.75),(0,yf-.54,zc),"metal_dark",.1)
 # Round-12 repair (review: bare steel plate on the inside with no handle or thumbturn, a latch
 # faceplate floating at right angles with no door edge, and the lever reading as passing through
 # the rear plate). The set is now shown as fitted to a 4 cm door leaf (door itself not modelled):
 # the exterior unit's back is at y=-.65, the interior unit's mounting plate starts at y=3.35, and
 # only the square spindle and two through-bolts cross the door gap. The interior unit is a
 # matching radiused housing with a battery cover, a thumbturn on a round rose and its own lever
 # on a rose. The free-standing tubular latch and its forend are no longer modelled.
 yd0,yd1=-.65,3.35                    # door faces (4 cm leaf)
 yi=yd1+2.2                           # interior housing back face (room side)
 cube(o,"interior_mounting_plate",(bw+.5,.5,bh+.6),(0,yd1+.25,h*.5),"stainless",1.5)
 cube(o,"interior_housing",(bw,1.8,bh),(0,yi-.9,h*.5),b,6)
 cube(o,"battery_cover",(bw-1.6,.2,bh*.26),(0,yi+.05,h*.8),b,.6)
 # thumbturn: round rose and a rounded turn piece
 zt=h*.58
 tr=cylinder(o,"thumbturn_rose",1.5,.6,(0,yi+.25,zt),t,48,1.5);tr.rotation_euler[0]=math.pi/2
 cube(o,"thumbturn",(1.0,1.2,3.2),(0,yi+.5+.55,zt),t,3)
 # interior lever on a rose, pointing the same way as the exterior lever
 ir=cylinder(o,"interior_lever_rose",1.7,.7,(0,yi+.3,zl),t,48,1.5);ir.rotation_euler[0]=math.pi/2
 line(o,"interior_lever_handle",[(0,yi+.4,zl),(0,yi+1.8,zl),(.25,yi+2.55,zl),(.9,yi+3.0,zl),(1.8,yi+3.15,zl),
      (6.0,yi+3.15,zl-.1),(9.0,yi+3.05,zl-.4),(10.2,yi+2.95,zl-.65)],6.5,t)
 icap=cylinder(o,"interior_lever_end_cap",.65,.5,(10.35,yi+2.95,zl-.68),t,24,1.5);icap.rotation_euler[1]=math.pi/2+.2
 # through the door: square spindle and two through-bolts, 0.05 cm into both mounting plates
 ln=yd1-yd0+.1;yc=(yd0+yd1)/2
 cube(o,"square_spindle",(.8,ln,.8),(0,yc,zl),"stainless",.5)
 for s_,zb in ((-1,zl-4.0),(1,zt+3.0)):
  cylinder(o,"through_bolt_%s"%s_,.35,ln,(0,yc,zb),"stainless",16,.3).rotation_euler[0]=math.pi/2
 return o

def _measured(register):
 """Default-parameter bbox of the exterior + interior units (levers reach x=10.69, the interior
 lever y=9.35); install_form only knows the nominal 12x8x27 box."""
 def reg(family,form,fn,params,md,*a,**k):
  md=dict(md,bbox_cm={"min":[-3.85,-6.4,.78],"max":[10.69,9.35,26.22],"size":[14.54,15.75,25.44]})
  return register(family,form,fn,params,md,*a,**k)
 return reg

def install(register):
 install_form(_measured(register),"door_lock","electronic",electronic,[12,8,27],"Electronic door lock with keypad, separate deadbolt escutcheon, thumb turn and lever handle",role="hardware")
