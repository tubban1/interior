"""Single spring/foam mattress: upholstered border, quilted heightfield pillow top with tufting, edge piping and side handles."""
import math
import bmesh
from interior_engine.catalog.modeling import root,soft,cube,line,cylinder
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def _quilt_panel(o,part,w,l,zb,ze,amp,mat):
 """Closed quilted top panel: flat underside at zb, top heightfield = ze at every quilt seam and
 at the border, rising by `amp` to a soft puff in the middle of each ~18 cm quilt cell."""
 nx=max(3,int(round(w/18.0)));ny=max(5,int(round(l/18.0)));sp=6
 NX,NY=nx*sp,ny*sp
 V=[];F=[]
 for j in range(NY+1):
  v=j/NY;fv=(j%sp)/sp
  for i in range(NX+1):
   u=i/NX;fu=(i%sp)/sp
   puff=(math.sin(math.pi*fu)*math.sin(math.pi*fv))**.55
   V.append((-w/2+w*u,-l/2+l*v,ze+amp*puff))
 top=len(V)
 for j in range(NY+1):
  for i in range(NX+1):
   x,y,_=V[j*(NX+1)+i];V.append((x,y,zb))
 for j in range(NY):
  for i in range(NX):
   a=j*(NX+1)+i
   F.append((a,a+1,a+NX+2,a+NX+1))
   F.append((top+a,top+a+NX+1,top+a+NX+2,top+a+1))
 ring=[i for i in range(NX)]+[NX+j*(NX+1) for j in range(NY)]+[NY*(NX+1)+NX-i for i in range(NX)]+[(NY-j)*(NX+1) for j in range(NY)]
 for k in range(len(ring)):
  a,b=ring[k],ring[(k+1)%len(ring)]
  F.append((top+a,top+b,b,a))
 ob=mesh_object(o,part,V,F,[mat],smooth=True)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(ob.data);bm.free();ob.data.update()
 return ob,nx,ny
def single(p):
 # 2026-11-18 repair r11: the r10 pillow top was a flat white slab on a rounded tan box (visible
 # step, hidden seams/handles). Now one upholstered border box with a gently rounded edge carries a
 # quilted top panel that is a real heightfield: soft puffs per quilt cell sinking to the seam
 # lines, tufting buttons at the seam crossings, piping cords along the top and bottom edges that
 # cover the joins, and webbing carry handles on both long sides.
 o=root("mattress_single");w=p["width"];l=p["length"];h=p["thickness"];c=p["fabric"]
 hb=h-3.0                                   # border (side fabric) height
 soft(o,"upholstered_core",(w,l,hb),(0,0,hb/2),c,round_cm=2.5)
 inset=.8
 top,nx,ny=_quilt_panel(o,"quilted_pillow_top",w-2*inset,l-2*inset,hb-1.5,hb+.8,h-(hb+.8),p["quilt"])
 tw,tl=w-2*inset,l-2*inset
 k=0
 for i in range(1,nx):
  for j in range(1,ny):
   x=-tw/2+tw*i/nx;y=-tl/2+tl*j/ny
   cylinder(o,"tuft_button_%03d"%k,.75,.5,(x,y,hb+.85),p["binding"],12,1);k+=1
 # top cord covers the panel / border join; bottom cord sits on the lower rounded shoulder
 for z,e,name in ((hb+.1,inset,"top"),(1.0,1.0,"bottom")):
  ex,ey=w/2-e,l/2-e
  pts=[(-ex,-ey,z),(ex,-ey,z),(ex,ey,z),(-ex,ey,z),(-ex,-ey,z)]
  line(o,"stitched_edge_"+name,pts,7,p["binding"])
 for side,s in (("left",-1),("right",1)):
  for j,y in enumerate((-l/4,l/4)):
   cube(o,"carry_handle_"+side+str(j),(.8,18,3.2),(s*w/2,y,hb*.5),p["binding"],.6)
 set_dynamic(o,component_rules={"fixed_parts":["upholstered_core","quilted_pillow_top"],"repeat_modules":["tuft_button_%03d"%i for i in range(k)],"stretch_zone":["upholstered_core","quilted_pillow_top"],"material_slots":{"cover":"fabric","quilt":"fabric","binding":"fabric"}})
 return o
def install(register):
 p={"width":number("width",90,80,120,"Single mattress outside width"),"length":number("length",200,185,210,"Single mattress outside length"),"thickness":number("thickness",23,18,30,"Actual mattress overall thickness"),"fabric":choice("linen_oat",("linen_oat","sofa_fabric","fabric_clay"),"Side fabric"),"quilt":choice("cotton_white",("cotton_white","linen_oat","sofa_fabric"),"Quilted top fabric"),"binding":choice("linen_oat",("linen_oat","fabric_clay","fabric_ink"),"Sewn edge piping")}
 md={"bbox_cm":{"min":[-45.4,-100,0],"max":[45.4,100,23],"size":[90.8,200,23]},"mount":"floor","role":"sleeping","clearance_cm":{"perimeter":0},"support_surfaces":[],"description":"Single upholstered mattress with real quilted pillow top with tufting buttons, perimeter piping and fabric carrying handles; foam/spring type not certified."}
 register("mattress","single",single,p,md,[{"relation":"on","description":"Must lie on a suitable bed base with level support; load rating not certified."}],catalog_label_params=["width","length","thickness"])
