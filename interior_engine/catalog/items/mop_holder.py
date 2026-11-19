"""Freestanding floor mop and broom rack with hanging clamps and drip tray.

2026-11-18 repair r11: lipped drip tray, square-tube frame, five spring clamps, real tools.
2026-11-19 repair r13 (review: centre tool a bare pole on a square plate; outer tool in front of
the left upright and all tools hanging forward of a single flat frame plane; frame spindly with
no depth and a pale unrelated sage tray; crude cone / block tool heads). Rebuilt as an open box
frame: four square-tube uprights standing on base flanges in the drip tray, two closed side
ladders (top and bottom side rails), front and rear top rails, a front stretcher and a rear clamp
rail. The five tools stand INSIDE the frame depth on the tray floor, clear of every upright, held
by spring clamps on the rear rail. Tools: three string mops (ferrule + a fan of cotton strands
around a filled core) and two upright brooms (tapered bristle head + tapered stock + socket).
Tray and frame share the structural finish; the "body" colour is used for the broom stocks and
the mop ferrule collars. Same params/defaults/bbox (83 x 36 x 155).
2026-11-19 repair r15: tools now HANG from stand-off clamps with heads 5 cm above the tray;
shafts moved forward clear of rear posts/rails; tighter even spacing; symmetric side ladders and
closed top/bottom rings.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,tapered_leg,line,attach
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.materials.pbr import create


def _frustum(o,part,bot,top,z0,z1,x,y,mat,bevel_mm=1.0):
 """Closed rectangular frustum (cm): bottom bot=(wx,wy) at z0, top top=(wx,wy) at z1."""
 V=[]
 for (wx,wy),z in ((bot,z0),(top,z1)):
  for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
   V.append(((x+sx*wx/2)/100,(y+sy*wy/2)/100,z/100))
 F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 if bevel_mm:
  bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=2
  ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob


def _tool(o,i,kind,x,y,top,hw,b,t,z0=7.0):
 """One tool HANGING from its clamp: head bottom at z0, clear of the drip tray floor (2.2)."""
 L=z0-2.1
 if kind=="string_mop":
  # filled cotton core plus a fan of 16 strands hanging from the ferrule, lightly splayed
  tapered_leg(o,"mop_core_%d"%i,4.4,6.2,14.4,(x,y,L+2.1+7.2),"cotton",20)
  n=16
  for k in range(n):
   a=2*math.pi*(k+.5*(k%2))/n
   r=3.9 if k%2 else 3.5
   c,s=math.cos(a),math.sin(a)
   pts=[(x+1.6*c,y+1.6*s,L+17.2),(x+(r*.82)*c,y+(r*.82)*s,L+9.5),(x+r*c,y+r*s,L+2.6)]
   line(o,"mop_strand_%d_%02d"%(i,k),pts,5.5,"cotton")
  cylinder(o,"mop_ferrule_%d"%i,1.9,2.4,(x,y,L+17.6),b,24,.4)
  cylinder(o,"mop_ferrule_cap_%d"%i,1.5,2.4,(x,y,L+19.8),"stainless",24,.4)
  start=L+20.5
 else:  # upright broom: tapered bristle head, tapered stock and a threaded socket
  _frustum(o,"broom_bristles_%d"%i,(hw,4.2),(hw*.8,3.2),L+2.1,L+11.2,x,y,"jute_rug",1.2)
  _frustum(o,"broom_stock_%d"%i,(hw*.84,3.6),(hw*.42,2.8),L+10.8,L+15.2,x,y,b,1.5)
  cylinder(o,"broom_socket_%d"%i,1.5,3.0,(x,y,L+16.3),t,24,.4)
  start=L+17.2
 cylinder(o,"tool_handle_%d"%i,1.2,top-start,(x,y,(top+start)/2),"oak",24,.6)
 cylinder(o,"handle_end_cap_%d"%i,1.3,2.4,(x,y,top+.6),"rubber_black",24,.5)


def freestanding(p):
 o=root("mop_holder_freestanding");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 # Drip tray in the frame finish: slab inset inside four rim walls (no coplanar faces).
 cube(o,"drip_tray_floor",(w-1.0,d-1.0,2.0),(0,0,1.2),t,.6)
 for s in (-1,1):
  cube(o,"tray_rim_long_"+str(s),(w,1.2,4.5),(0,s*(d/2-.6),2.25),t,.5)
  cube(o,"tray_rim_end_"+str(s),(1.2,d-2.0,4.4),(s*(w/2-.6),0,2.2),t,.5)
 # Open box frame: four 3 cm uprights (floor of the tray to the top), 2.6 cm rails between them.
 ux=w/2-4.0;yu=d/2-5.0;u=3.0;r=2.6
 for sx in (-1,1):
  for sy in (-1,1):
   tag="%d_%d"%(sx,sy)
   cube(o,"upright_"+tag,(u,u,h-2.0),(sx*ux,sy*yu,(2.0+h)/2),t,1)
   cube(o,"upright_base_flange_"+tag,(5,5,.8),(sx*ux,sy*yu,2.55),t,.4)
 ly=2*yu-u+.4;lx=2*ux-u+.4               # rail lengths between uprights (ends 2 mm inside)
 zb,zm,zr,zt=10.0,h*.42,h*.74,h-1.6
 # Closed bottom and top rings on all four faces; identical left/right side ladders with rails
 # at the same heights as the rear rails (bottom, mid, clamp, top); front open above the kick rail.
 for sx in (-1,1):
  for z,nm in ((zb,"bottom"),(zm,"mid"),(zr,"clamp"),(zt,"top")):
   cube(o,"side_%s_rail_%d"%(nm,sx),(r,ly,r),(sx*ux,0,z),t,.8)
 cube(o,"rear_top_rail",(lx,r,r),(0,yu,zt),t,.8)
 cube(o,"front_top_rail",(lx,r,r),(0,-yu,zt),t,.8)
 cube(o,"rear_bottom_rail",(lx,r,r),(0,yu,zb),t,.8)
 cube(o,"front_kick_rail",(lx,r,r),(0,-yu,zb),t,.8)
 cube(o,"rear_mid_rail",(lx,r,r),(0,yu,zm),t,.8)
 cube(o,"clamp_rail",(lx,r,5),(0,yu,zr),t,.8)
 kinds=("string_mop","broom","string_mop","broom","string_mop")
 top=h-12
 sp=(ux-13.5)/2;hw=min(12.0,sp*.8)
 hy=yu-r/2-7.5                            # shafts held 7.5 cm in front of the clamp rail face
 face=yu-r/2
 for i in range(5):
  x=(i-2)*sp
  # Stand-off spring clamp: arm from the rail face to just behind the shaft, two rubber jaws
  # gripping the shaft at its sides. The tool hangs from it with its head clear of the tray.
  a0=hy+1.3;a1=face+.4
  cube(o,"clamp_back_plate_%d"%i,(7,a1-a0,5),(x,(a0+a1)/2,zr),t,.4)
  for s in (-1,1):
   cylinder(o,"clamp_rubber_jaw_%d_%d"%(i,s),1.1,4.5,(x+s*2.3,hy+.3,zr),"rubber_black",20,.3)
  _tool(o,i,kinds[i],x,hy,top,hw,b,t)
 return o


def install(register):install_form(register,"mop_holder","freestanding",freestanding,(83,36,155),"Freestanding five-position spring-clamp mop rack with real handles, drip tray and anti-tip feet",role="storage")
