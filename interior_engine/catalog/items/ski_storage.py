"""Multi-ski wall rack with parallel slots, heel tray and individual top binding grips."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def _comb_board(o,part,X,yf,yr,yb,z0,z1,mat):
 """One solid comb board: outline in XY with open-front notches X[2i+1]..X[2i+2] from yf back to yr,
 extruded z0..z1; caps are split into convex quads sharing every outline vertex (no T-junctions)."""
 import bpy
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create
 n=(len(X)-2)//2;P=[(X[0],yb),(X[0],yr)]
 for k in range(n+1):
  P+=[(X[2*k],yf),(X[2*k+1],yf)]
  if k<n:P+=[(X[2*k+1],yr),(X[2*k+2],yr)]
 P+=[(X[-1],yr)]+[(x,yb) for x in reversed(X)][:-1]
 # dedupe consecutive repeats (first tine start repeats (X0,yr) path ordering)
 Q=[]
 for q in P:
  if not Q or Q[-1]!=q:Q.append(q)
 # reorder so the outline runs CCW from the front-left corner
 i0=Q.index((X[0],yf));Q=Q[i0:]+Q[:i0]
 idx={q:i for i,q in enumerate(Q)};m=len(Q)
 V=[(x/100,y/100,z0/100) for x,y in Q]+[(x/100,y/100,z1/100) for x,y in Q]
 F=[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]
 caps=[]
 for k in range(n+1):caps.append([(X[2*k],yf),(X[2*k+1],yf),(X[2*k+1],yr),(X[2*k],yr)])
 for i in range(len(X)-1):caps.append([(X[i],yr),(X[i+1],yr),(X[i+1],yb),(X[i],yb)])
 for c in caps:
  t=[idx[q] for q in c];F.append(tuple(m+v for v in t));F.append(tuple(reversed(t)))
 me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=.0012;bv.segments=2;bv.limit_method="ANGLE"
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob
def _prism(o,part,prof,x0,x1,mat):
 """Solid prism: convex (y,z) outline extruded along x from x0 to x1 (cm)."""
 import bpy
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create
 a=sum(prof[i][0]*prof[(i+1)%len(prof)][1]-prof[(i+1)%len(prof)][0]*prof[i][1] for i in range(len(prof)))
 if a<0:prof=list(reversed(prof))
 m=len(prof);V=[(x0/100,y/100,z/100) for y,z in prof]+[(x1/100,y/100,z/100) for y,z in prof]
 F=[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[tuple(range(m,2*m)),tuple(reversed(range(m)))]
 me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=.0012;bv.segments=2;bv.limit_method="ANGLE"
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob
def rack(p):
 # Wall-anchored oak ski rack: two side frames on floor runners with knee braces, slatted back the skis
 # lean on, a bracketed comb board at ski-waist height with leather-padded 7 cm slots that each hold one ski
 # pair standing tail-down in a heel bay, a flush top cap, and a stainless drip tray with heel dividers.
 o=root("ski_storage_rack");w=p["width"];h=p["height"];d=p["depth"];n=p["slots"];m=p["frame"];g=p["grip"]
 px=w/2-2.2;py=d/2-4.1;pf=py-3.9;liner="leather_brown"
 for side,s in (("left",-1),("right",1)):
  cube(o,"floor_runner_"+side,(4.4,d,7),(s*px,0,3.5),m,1.5)
  cube(o,"side_post_"+side,(4,7.8,h-4),(s*px,py,(h-4)/2),m,1.5)
  # knee brace in the post plane (hidden behind the post/runner from the front): its foot is cut level
  # and housed 0.5 cm into the runner top, its head is cut plumb and housed 0.5 cm into the post front
  # face below the lowest rail pegs, so it visibly bears on both members
  t=3.6;yF,zF=-d/2+4.5,7;yH,zH=py-3.9,h*.27;dy,dz=yH-yF,zH-zF;L=math.hypot(dy,dz);uy,uz=dy/L,dz/L
  hb=t/2
  def _cut(off,zc=None,yc=None):
   # intersection of the axis line offset by off along the normal (-uz,uy) with z=zc or y=yc
   oy,oz=yF-uz*off,zF+uy*off
   if zc is not None:return (oy+(zc-oz)*uy/uz,zc)
   return (yc,oz+(yc-oy)*uz/uy)
  zb_,yh_=zF-.5,yH+.5
  prof=[_cut(-hb,zc=zb_),_cut(-hb,yc=yh_),_cut(hb,yc=yh_),_cut(hb,zc=zb_)]
  _prism(o,"diagonal_brace_"+side,prof,s*px-1.5,s*px+1.5,m)
  # lag-bolt heads on the brace's upper face, driven into the runner and the post
  for k,(tt) in enumerate((.12,.86)):
   cy,cz=yF+dy*tt-uz*(hb+.1),zF+dz*tt+uy*(hb+.1)
   bt=cylinder(o,"brace_bolt_%s_%d"%(side,k),.75,.4,(s*px,cy,cz),"metal_dark",24,1);bt.rotation_euler[0]=math.atan2(uz,uy)
 # stainless drip tray between the runners: base plate with front/back lips
 tw=w-8.8+.4;td=d-.4
 cube(o,"base_drip_tray",(tw,td,1.6),(0,0,.8),p["tray"],.5)
 for side,s in (("front",-1),("back",1)):
  cube(o,"tray_lip_"+side,(tw,1.2,4.6),(0,s*(td/2-.6),3.8),p["tray"],.4)
 # slatted back: skis lean on these rails; rails run into the posts
 for k,f in enumerate((.14,.36,.58,.78)):
  cube(o,"vertical_backplate" if k==0 else "back_slat_%d"%k,(w-7.4,2.4,9),(0,py,h*f),m,1)
 # leather bumper strips on the slat fronts where the ski bases rest (brown, so seen through the comb
 # notches from above they do not close the sage U-lining into a frame)
 for k,f in enumerate((.14,.36,.58,.78)):
  cube(o,"slat_bumper_%d"%k,(w-14,.65,4.2),(0,py-1.2-.3,h*f),"leather_brown",.3)
 # pegged through-mortise joints: each rail's tenon passes through the post and stands 2 mm proud of
 # its outer face; a contrasting draw-bore peg is driven through the post front into the tenon
 # mid-height ski comb (waist/binding height of a ski standing tail-down in the heel bays): its own
 # back rail tenoned through the posts, a leather-lined comb board fitted between the posts and resting on
 # that rail, carried by an oak knee bracket under every tine
 zt=h*.68;zb=zt-4.5;zr0,zr1=h*.58+4,zt+.5;ry=py-.15
 cube(o,"comb_back_rail",(w-7.4,3,zr1-zr0),(0,ry,(zr0+zr1)/2),m,1)
 pk="walnut" if m!="walnut" else "oak"
 jt=[(h*f,1.6,6,py,"slat_tenon_%d_"%k) for k,f in enumerate((.14,.36,.58,.78))]+[((zr0+zr1)/2,1.8,7,ry,"comb_rail_tenon_"),(h-7,3,4,d/2-3.3,"rail_tenon_")]
 for z,ty,tz,yc,nm in jt:
  for side,s in (("left",-1),("right",1)):
   cube(o,nm+side,(4.5,ty,tz),(s*(w/2-2.25),yc,z),m,.6)
   if not nm.startswith("rail"):
    pc=cylinder(o,nm.replace("tenon","peg")+side,.55,.5,(s*px,py-3.9-.1,z),pk,24,.5);pc.rotation_euler[0]=math.pi/2
 # concealed oak wall cleat behind the top slat, between the posts, lag-screwed to the wall; its top
 # sits 5 cm below the slat top so it never shows above the rail from the front
 za=h*.78;cw=2*(px-2)+.6;cy0,cy1=py+1.2-.05,d/2-.1
 cube(o,"wall_anchor_cleat",(cw,cy1-cy0,5),(0,(cy0+cy1)/2,za-2.5),m,1)
 for k,x in enumerate((-cw*.36,0,cw*.36)):
  sc=cylinder(o,"wall_anchor_screw_%d"%k,.5,.4,(x,cy1-.1,za-2.5),"metal_dark",20,.5);sc.rotation_euler[0]=math.pi/2
 # top rail between the posts (tenoned through them) under a flush oak cap that only just covers the posts
 cube(o,"upper_support_rail",(2*(px-2)+1,6,6),(0,d/2-3.3,h-7),m,1.5)
 cube(o,"top_cap",(w,d/2-(py-4.1),4.3),(0,(d/2+py-4.1)/2,h-2.15),m,1)
 sl=7.4;xe=px-2+.3;fw=(2*xe-n*sl)/(n+1);yb=ry-1.5+.3;yf=yb-16;yr=yf+12.5;ft=.6
 xs=[-xe+fw/2+j*(fw+sl) for j in range(n+1)]
 X=[-xe]
 for i in range(n):X+=[xs[i]+fw/2,xs[i+1]-fw/2]
 X.append(xe)
 _comb_board(o,"comb_board",X,yf,yr,yb,zb,zt,m)
 for j,x in enumerate(xs):
  # knee bracket under each tine: back edge housed in the comb rail, top edge housed in the board
  _prism(o,"comb_bracket_%02d"%j,[(yb-.1,max(zb-8,zr0+.5)),(yb-.1,zb+.3),(yf+3,zb+.3)],x-1.2,x+1.2,m)
  # outermost heel dividers step inboard slightly to keep a drainage gap at the runners
  xh=x-math.copysign(max(0,8.9-fw/2),x) if j in (0,n) else x
  cube(o,"heel_divider_%02d"%j,(4,d-12,10),(xh,-1,1.6+5-.1),m,1)
 fz0,fz1=zb+.1,zt-.45
 for i in range(n):
  a0,b0=X[2*i+1],X[2*i+2];cx=(a0+b0)/2
  for side,s,xa,xb in (("left",-1,a0-.05,a0+ft),("right",1,b0-ft,b0+.05)):
   cube(o,"binding_grip_%02d_"%i+side,(xb-xa,yr+.05-(yf+.4),fz1-fz0),((xa+xb)/2,(yf+.4+yr+.05)/2,(fz0+fz1)/2),liner,.2)
  cube(o,"binding_grip_%02d"%i,(b0-a0-2*ft+.1,ft+.05,fz1-fz0),(cx,yr-ft/2+.025,(fz0+fz1)/2),liner,.2)
  cube(o,"heel_spacer_%02d"%i,(b0-a0+fw-4.4,d-6,.8),(cx,0,1.6+.35),g,.3)
 set_dynamic(o,component_rules={"fixed_parts":["vertical_backplate","base_drip_tray","upper_support_rail","comb_board"],"repeat_modules":["binding_grip_%02d"%i for i in range(n)],"material_slots":{"rails":"wood_or_metal","grips":"soft_proxy","tray":"metal"},"anchor_rules":{"wall_anchor_and_weight_rating_required":True}})
 return o
def install(register):
 p={"width":number("width",112,82,165,"Wall ski rack width"),"height":number("height",185,160,220,"Vertical ski support height"),"depth":number("depth",35,29,47,"Floor tray reach"),"slots":{"type":"integer","default":4,"minimum":3,"maximum":6,"description":"Independent ski pairs in rack","unit":"count"},"frame":choice("oak",("oak","walnut","metal_dark"),"Upright structure"),"grip":choice("metal_dark",("metal_dark","fabric_ink"),"Protective grip proxy"),"tray":choice("stainless",("stainless","metal_dark"),"Water drip receiver")}
 md={"bbox_cm":{"min":[-56,-17.5,0],"max":[56,17.5,185],"size":[112,35,185]},"mount":"floor","role":"storage","clearance_cm":{"front":60,"side":20},"support_surfaces":[],"description":"Ski equipment drying rack with separately slotted ski channels, binding grips and deep drain tray; security/load testing required."}
 register("ski_storage","rack",rack,p,md,[{"relation":"against_wall","description":"Set on level garage floor with wall anchor for tall structure."}],catalog_label_params=["slots","height","frame"])
