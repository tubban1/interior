"""Freestanding suspended hammock chair with tripod support, hanging ropes and cloth sling."""
import math
from interior_engine.catalog.modeling import root,cylinder,line,soft
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
def _catmull(pts,n):
 """Uniform Catmull-Rom through (y,z) control points, n samples per segment (endpoints kept)."""
 P=[pts[0]]+list(pts)+[pts[-1]];out=[]
 for k in range(1,len(P)-2):
  p0,p1,p2,p3=P[k-1],P[k],P[k+1],P[k+2]
  for s in range(n):
   t=s/n;t2=t*t;t3=t2*t
   out.append(tuple(.5*(2*p1[c]+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t2+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t3) for c in (0,1)))
 out.append(tuple(pts[-1]));return out
def _sling(o,w,yb,zb,zs,fabric):
 """2026-11-14 form QA r2 (rigid_seat / weak_suspension): one continuous fabric pod instead of
 two rigid cushion blocks. Side profile (y,z): back hem just below the spreader, back panel
 leaning back, seat trough, rolled front lip. Across x the fabric cradles: edges curl toward
 the sitter (u^2), so it reads as a hanging sling from every view. Real 1.4 cm thickness,
 closed manifold (top, bottom, four walls)."""
 # 2026-11-17 repair r10 (machine gate: 92 opposed-normal faces on curved_seat_sling): the old
 # back hem hooked over a tight bend (sitter-side radius < 9 cm) while the edges curled 9 cm
 # toward the sitter, so the offset surface folded through itself. Smoother profile (min
 # sitter-side bend radius 11.3 cm at every height) with a 6 cm curl: no fold (pure-Python
 # normal check at heights 170/192/215). Deeper pod: the back now rises to just under the spreader.
 ctrl=[(yb+4,zb-4),(yb+8,zs+26),(yb+6,zs+8),(yb-6,zs),(yb-22,zs+2),(yb-30,zs+10)]
 C=_catmull(ctrl,6);M=len(C);NU=17;curl=6.0;t=1.4
 N=[]
 for j in range(M):
  a=C[max(j-1,0)];b=C[min(j+1,M-1)];ty=b[0]-a[0];tz=b[1]-a[1];L=math.hypot(ty,tz) or 1
  N.append((tz/L,-ty/L))     # toward the sitter (x cross tangent)
 V=[];top=[[0]*NU for _ in range(M)];bot=[[0]*NU for _ in range(M)]
 for j in range(M):
  v=j/(M-1);hw=w*(.40+.06*math.sin(math.pi*v)**.5)
  for i in range(NU):
   u=-1+2*i/(NU-1);c=curl*u*u
   y=C[j][0]+N[j][0]*c;z=C[j][1]+N[j][1]*c
   top[j][i]=len(V);V.append((u*hw,y,z))
   bot[j][i]=len(V);V.append((u*hw,y-N[j][0]*t,z-N[j][1]*t))
 F=[]
 for j in range(M-1):
  for i in range(NU-1):
   F.append((top[j][i],top[j+1][i],top[j+1][i+1],top[j][i+1]))
   F.append((bot[j][i],bot[j][i+1],bot[j+1][i+1],bot[j+1][i]))
  F.append((top[j][0],bot[j][0],bot[j+1][0],top[j+1][0]))
  F.append((top[j][NU-1],top[j+1][NU-1],bot[j+1][NU-1],bot[j][NU-1]))
 for i in range(NU-1):
  F.append((top[0][i],top[0][i+1],bot[0][i+1],bot[0][i]))
  F.append((top[M-1][i],bot[M-1][i],bot[M-1][i+1],top[M-1][i+1]))
 mesh_object(o,"curved_seat_sling",V,F,[fabric],bevel_mm=3)
 # hems: rolled fabric edges at the back top and the front lip, where the ropes tie in
 back=[V[top[0][i]] for i in range(NU)];front=[V[top[M-1][i]] for i in range(NU)]
 line(o,"hammock_back_sling",[(x,y-N[0][0]*t/2,z-N[0][1]*t/2) for x,y,z in back],13,fabric)
 line(o,"front_lip_hem",[(x,y-N[-1][0]*t/2,z-N[-1][1]*t/2) for x,y,z in front],13,fabric)
 # 2026-11-18 r12: rolled side hems along both free edges, so the whole rim is a bound edge
 sides=[]
 for nm,i in (("left",0),("right",NU-1)):
  edge=[(V[top[j][i]][0],V[top[j][i]][1]-N[j][0]*t/2,V[top[j][i]][2]-N[j][1]*t/2) for j in range(M)]
  line(o,"side_hem_"+nm,edge,11,fabric);sides.append(edge)
 return back[0],back[-1],front[0],front[-1],sides
def stand(p):
 o=root("hammock_chair_stand");w=p["width"];h=p["height"];m=p["frame"];fabric=p["fabric"]
 # 2026-11-13 Claude P1 (Mac QA: span=165 measured 149.9 cm; legs 1.02 cm below floor):
 # "span" is the outer ground footprint across. For an equilateral tripod the widest
 # dimension across is one side (R*sqrt(3)) plus both floor-grip radii, not 2R. Legs now
 # start on top of the 2 cm floor grips so the tilted tube end cap never dips below z=0.
 # 2026-11-14 form QA r2 (stand_proportions): 4.2 cm radius tubes (8.4 cm dia) on 4.5 cm grips.
 # 2026-11-18 r12: tripod turned so one leg stands straight behind the sitter (+y) and the two
 # front legs are mirror images at +-x; each leg is one smooth bent arc (quadratic Bezier, no
 # kink) ending inside a closed cast apex hub in the frame finish (no white cap). A swivel and a
 # forged eye ring hang under the hub; the ropes gather in that ring.
 grip_r=4.5;grip_h=2.0
 leg=(p["span"]-2*grip_r)/math.sqrt(3)
 for i,a in enumerate((math.pi/2,math.pi/2+math.tau/3,math.pi/2+2*math.tau/3)):
  x=leg*math.cos(a);y=leg*math.sin(a)
  P0=(x,y,grip_h);Cc=(x*.22,y*.22,h-30);P2=(0,0,h-6)
  arc=[tuple((1-u)**2*P0[k]+2*u*(1-u)*Cc[k]+u*u*P2[k] for k in range(3)) for u in [n/12 for n in range(13)]]
  line(o,"angled_tripod_leg_%d"%i,arc,42,m)
  cylinder(o,"floor_grip_%d"%i,grip_r,grip_h,(x,y,grip_h/2),"rubber_black",24,.5)
 cylinder(o,"top_suspension_eye",6.0,8.0,(0,0,h-6),m,32,1.5)
 cylinder(o,"apex_swivel",1.3,4.0,(0,0,h-11.5),"stainless",24,.3)
 eye=[(1.9*math.sin(math.tau*k/16),0,h-15.2+1.9*math.cos(math.tau*k/16)) for k in range(16)]
 line(o,"apex_eye_ring",eye+[eye[0]],6,"stainless")
 cylinder(o,"rope_gather_lashing",1.5,2.6,(0,0,h-18.6),p["rope"],24,.4)
 # Spreader hangs plumb under the eye; two ropes eye -> spreader ends, then the sling's back hem
 # and front lip are tied to the same spreader ends, so every rope ends on a real part.
 yb=0.0;zb=h*.55;zs=h*.32;xb=w*.40
 for i,x in enumerate((-xb,xb)):
  line(o,"suspension_rope_%d"%i,[(0,0,h-17.6),(x,yb,zb+1.5)],9,p["rope"])
 line(o,"wooden_spreader",[(-w*.45,yb,zb),(w*.45,yb,zb)],23,"walnut")
 for side,x in (("left",-w*.45),("right",w*.45)):
  cylinder(o,"spreader_end_cap_"+side,2.6,1.2,(x,yb,zb),"walnut",20,.3).rotation_euler=(0,math.pi/2,0)
 bl,br,fl,fr,sides=_sling(o,w,yb,zb,zs,fabric)
 for side,x,b,f,edge in (("left",-xb,bl,fl,sides[0]),("right",xb,br,fr,sides[1])):
  # rope lashing wrapped round the spreader where every rope of this side is tied on
  cylinder(o,"spreader_rope_lashing_"+side,3.1,3.2,(x,yb,zb),p["rope"],24,.5).rotation_euler=(0,math.pi/2,0)
  line(o,"back_hang_rope_"+side,[(x,yb,zb-1.5),b],9,p["rope"])
  line(o,"side_fabric_tension_"+side,[(x,yb,zb-1.5),f],9,p["rope"])
  ends=[b,f]
  for k,j in enumerate((len(edge)//3,2*len(edge)//3)):
   line(o,"side_hem_rope_%s_%d"%(side,k),[(x,yb,zb-1.5),edge[j]],8,p["rope"]);ends.append(edge[j])
  for k,e in enumerate(ends):
   cylinder(o,"hem_knot_%s_%d"%(side,k),1.4,2.4,e,p["rope"],16,.5)
 # loose seat and back cushions resting in the sling (contrasting woven fabric)
 cf="linen_oat" if fabric!="linen_oat" else "sofa_fabric"
 soft(o,"seat_cushion",(w*.56,18,8.8),(0,yb-12,zs+4.6),cf,3.2)
 soft(o,"back_cushion",(w*.52,9,28),(0,yb+2.5,zs+18),cf,3.2)
 set_dynamic(o,component_rules={"fixed_parts":["top_suspension_eye","wooden_spreader","seat_cushion","back_cushion"],"repeat_modules":["angled_tripod_leg_%d"%i for i in range(3)],"material_slots":{"stand":"metal_or_wood","sling":"fabric","ropes":"rope"},"anchor_rules":{"occupant_load_test_required":True,"swivel_not_animated":True}})
 return o
def install(register):
 p={"width":number("width",95,80,118,"Hammock seat occupied width"),"height":number("height",192,170,215,"Tripod overall height"),"span":number("span",165,145,195,"Tripod outer ground footprint across (widest, incl. floor grips)"),"frame":choice("metal_dark",("metal_dark","stainless","brass"),"Standalone mast material"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Suspended sling"),"rope":choice("linen_oat",("linen_oat","fabric_ink"),"Rope approximation")}
 md={"bbox_cm":{"min":[-82.5,-49.53,0],"max":[82.5,94.57,190],"size":[165,144.1,190]},"mount":"floor","role":"seating","clearance_cm":{"perimeter":85},"support_surfaces":[],"description":"Independent three-leg hanging chair with ropes, spreader and curved upholstered sling. Structural safety load must be tested by real manufacturer."}
 register("hammock_chair","stand",stand,p,md,[{"relation":"floor","description":"Dedicated level space and large swing clearance; this 3D design is non-load-rated."}],catalog_label_params=["height","width","fabric"])
