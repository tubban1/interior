"""Tripod guitar stand: satin black tubular steel on a low cast hub with three wide splayed legs on
rubber boots, a backward-leaning telescoping mast with a chrome height clamp, a wide foam-sleeved
lower cradle (two long arms with upturned front lips) and a rounded U-shaped foam-lined neck yoke."""
import math
from interior_engine.catalog.modeling import root,cylinder,line,cube
from interior_engine.catalog.items._night14_contract import install_form

def _resample(pts,step):
 """Arc-length resample of a cm polyline at ~step spacing, then two light Laplacian passes
 (endpoints fixed) so the swept tube has no polyline kinks or lumps."""
 P=[tuple(map(float,q)) for q in pts]
 P=[q for i,q in enumerate(P) if i==0 or math.dist(q,P[i-1])>1e-4]
 out=[P[0]]
 for a,b in zip(P,P[1:]):
  L=math.dist(a,b);n=max(1,int(math.ceil(L/step)))
  for k in range(1,n+1):
   t=k/n;out.append(tuple(a[i]+(b[i]-a[i])*t for i in range(3)))
 for _ in range(2):
  out=[out[0]]+[tuple(.25*out[i-1][j]+.5*out[i][j]+.25*out[i+1][j] for j in range(3))
                for i in range(1,len(out)-1)]+[out[-1]]
 return out

def _trim(P,d0,d1):
 """Drop d0 cm of arc length from the start and d1 cm from the end of a dense path."""
 def cut(Q,d):
  s=0.0
  for i in range(1,len(Q)):
   s+=math.dist(Q[i-1],Q[i])
   if s>=d:return Q[i:]
  return Q[-2:]
 if d0>0:P=cut(P,d0)
 if d1>0:P=cut(P[::-1],d1)[::-1]
 return P

def _sweep(parent,part,pts,r,mat,seg=32,step=.35,trim=(0,0),caps=8):
 """Constant-radius tube (cm): a circle swept along a smoothed path with rotation-minimising
 frames and hemispherical (rounded) end caps. Closed, consistently outward-normal mesh."""
 import bpy,bmesh
 from mathutils import Vector
 from interior_engine.catalog.modeling import attach
 P=[Vector(q) for q in _trim(_resample(pts,step),*trim)]
 n=len(P)
 T=[]
 for i in range(n):
  a,b=P[max(0,i-1)],P[min(n-1,i+1)];T.append((b-a).normalized())
 ref=Vector((0,0,1)) if abs(T[0].z)<.9 else Vector((1,0,0))
 N=[(ref-ref.dot(T[0])*T[0]).normalized()]
 for i in range(1,n):
  v=N[-1]-N[-1].dot(T[i])*T[i];N.append(v.normalized())
 verts=[];rings=[]
 def ring(c,t,nn,rad):
  bb=t.cross(nn);idx=[]
  for k in range(seg):
   a=2*math.pi*k/seg
   verts.append(tuple(x/100 for x in c+rad*(math.cos(a)*nn+math.sin(a)*bb)));idx.append(len(verts)-1)
  rings.append(idx)
 # start cap (pole first), body rings, end cap
 verts.append(tuple(x/100 for x in P[0]-r*T[0]));pole0=0
 for k in range(1,caps):
  ph=math.pi/2*k/caps;ring(P[0]-r*math.cos(ph)*T[0],T[0],N[0],r*math.sin(ph))
 for i in range(n):ring(P[i],T[i],N[i],r)
 for k in range(caps-1,0,-1):
  ph=math.pi/2*k/caps;ring(P[-1]+r*math.cos(ph)*T[-1],T[-1],N[-1],r*math.sin(ph))
 verts.append(tuple(x/100 for x in P[-1]+r*T[-1]));pole1=len(verts)-1
 faces=[]
 R0=rings[0];faces+=[(pole0,R0[(k+1)%seg],R0[k]) for k in range(seg)]
 for A,B in zip(rings,rings[1:]):
  faces+=[(A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]) for k in range(seg)]
 R1=rings[-1];faces+=[(R1[k],R1[(k+1)%seg],pole1) for k in range(seg)]
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.validate()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 for poly in me.polygons:poly.use_smooth=True
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,parent,part);me.materials.append(mat)
 return ob

def _arc(cx,cz,R,a0,a1,step=5):
 """(x,z) points on a circle, degrees a0->a1 (x=cx+R cos a, z=cz-R sin a)."""
 s=step if a1>=a0 else -step
 return [(cx+R*math.cos(math.radians(a)),cz-R*math.sin(math.radians(a))) for a in range(a0,a1+s,s)]

def single(p):
 # 2026-11-19 repair r16: reads as a real tripod guitar stand (Hercules / K&M type), not a camera
 # tripod. Low hub with a wide, flat leg splay (two front feet at the full width, rear foot at the
 # back edge); the mast leans back ~7 deg so a guitar rests against it; the lower cradle is a wide
 # bent-tube V with thick foam sleeves and upturned front lips spanning ~33 cm; the neck yoke is a
 # rounded tubular U fork with a foam lining. Satin black powder coat, chrome clamp collars, grey
 # open-cell foam and black rubber feet give distinct materials. The body finish is a small accent
 # (height-clamp knob + hub band). Front is -y. Outer size = width x depth x height.
 o=root("guitar_stand_single")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 # 2026-11-20 repair r26 (f18 review): one coherent U cradle (crossbar + two parallel forward
 # arms) instead of the irregular V that read as three arms near the hub; all three mast collars
 # share one dark-collar + stainless-ring style; the hub ends in a flush base flange (no tube
 # poking below); a slim concentric back-rest sleeve; textured open-cell foam; a wider sage band.
 blk=material_variant("metal_dark","guitar_stand_satin_black_r26",ramp=("#111215","#2D2F34"),rough=.27)
 # 2026-11-20 repair r27 (f29 review): the r26 foam read as pebbled grey concrete. Moulded EVA/NBR
 # instrument foam: satin dark charcoal, very fine (~0.7 mm) low-contrast grain, faint bump.
 foam=material_variant("rubber_black","guitar_stand_foam_r27",ramp=("#1B1C1F","#232529"),rough=.72,
                       noise_scale=1400,noise_detail=2,bump_strength=.12,bump_distance=.0002)
 def hw(ob):return use_material(ob,blk)
 def tube(ob):return ob if t!="metal_dark" else use_material(ob,blk)
 def fm(ob):return use_material(ob,foam)
 # --- mast axis: leans back (+y) from the hub to the yoke
 yh=-2.0                              # hub centre y
 zh=h*.21                             # hub centre height (low, wide splay)
 zb=zh+3.0                            # mast foot (inside hub top)
 zt=h-14.0                            # mast top (inside yoke mount)
 k=5.0/(zt-zb)                        # lean: +5 cm over the mast length
 th=-math.atan(k)
 def my(z):return yh+(z-zb)*k
 def mp(z):return (0,my(z),z)
 def onmast(ob):ob.rotation_euler[0]=th;return ob
 def collar(name,z,dz):
  # matching mast collar: satin black body with one stainless ring at its top edge
  onmast(hw(cylinder(o,name,2.0,dz,mp(z),"metal_dark",32,.6)))
  zr=z+dz/2-.45
  onmast(cylinder(o,name+"_ring",2.1,.5,mp(zr),"stainless",32,.15))
 # --- tripod
 fr=2.6
 feet=[(-(w/2-fr),-(d/2-fr-1.0)),((w/2-fr),-(d/2-fr-1.0)),(0,d/2-fr)]
 hw(cylinder(o,"cast_leg_hub",3.4,7.0,(0,yh,zh),"metal_dark",40,1.5))
 cylinder(o,"hub_accent_band",3.6,1.6,(0,yh,zh+1.5),b,40,.3)
 # flush base flange: bottom 2 mm above the hub floor, nothing hangs below the hub
 hw(cylinder(o,"hub_bottom_cap",3.55,.9,(0,yh,zh-3.5+.65),"metal_dark",40,.3))
 for i,(fx,fy) in enumerate(feet):
  L0=math.hypot(fx,fy-yh);ux,uy=fx/L0,(fy-yh)/L0
  sx,sy,sz=2.0*ux,yh+2.0*uy,zh-1.6
  cylinder(o,"rubber_foot_%d"%i,fr,2.4,(fx,fy,1.2),"rubber_black",32,6)
  tube(line(o,"splayed_leg_%d"%i,[(sx,sy,sz),(fx,fy,2.0)],11,t))
  vx,vy,vz=sx-fx,sy-fy,sz-2.0;L=math.sqrt(vx*vx+vy*vy+vz*vz);q=5.5/L
  fm(line(o,"leg_rubber_boot_%d"%i,[(fx,fy,1.9),(fx+vx*q,fy+vy*q,2.0+vz*q)],15,"rubber_black"))
 # --- telescoping mast with height clamp (thumb screw with body-finish knob) and a back-rest sleeve
 zk=h*.60
 tube(line(o,"mast_lower_tube",[mp(zb),mp(zk+1.2)],14,t))
 tube(line(o,"mast_upper_tube",[mp(zk-1.0),mp(zt)],11,t))
 collar("height_clamp",zk,3.4)
 kn=cylinder(o,"clamp_knob_stem",.45,1.8,(2.75,my(zk),zk),"stainless",16,.2);kn.rotation_euler[1]=math.pi/2
 kb=cylinder(o,"clamp_knob_accent",1.35,1.0,(4.0,my(zk),zk),b,12,.3);kb.rotation_euler[1]=math.pi/2
 zr0,zr1=h*.44,h*.53
 # slim sleeve, concentric with the 14 mm tube (17 mm radius), well above the cradle lips
 # r27: swept sleeve with rounded ends (the mast passes through its domes)
 _sweep(o,"mast_back_rest_foam",[mp(zr0+1.2),mp(zr1-1.2)],1.7,foam)
 # --- neck yoke: mount collar + rounded U fork. r27: the fork core and its foam are one smooth
 # constant-radius sweep each along the same centre line; the 10 mm steel core ends 2.5 cm inside
 # the 15 mm foam (no tip poking out / no coplanar seam) and the foam ends in rounded caps whose
 # apex is exactly at the item top.
 yt=my(zt)
 collar("yoke_mount",zt-.6,3.6)
 rU=4.2;cz=h-8.0;rf=1.5               # U arc radius, centre height, foam radius
 Upath=[(-rU-.8,h-rf),(-rU-.4,cz+3.2)]+_arc(0,cz,rU,180,0)+[(rU+.4,cz+3.2),(rU+.8,h-rf)]
 Upath=[(x,yt,z) for x,z in Upath]
 _sweep(o,"yoke_fork",Upath,1.0,blk,seg=24,trim=(2.5,2.5),caps=4)
 _sweep(o,"yoke_foam_lining",Upath,rf,foam)
 # cast web joining the fork bottom to the mount
 hw(cube(o,"yoke_web",(3.2,2.2,2.6),(0,yt,cz-rU-.6),"metal_dark",3))
 # --- lower cradle: one bent tube, a straight crossbar in front of the mast and two parallel
 # forward arms with upturned lips (a symmetric U seen from above), foam on the arms
 zc=h*.325
 ym=my(zc)
 collar("cradle_collar",zc,3.6)
 hw(cube(o,"cradle_bracket",(4.4,3.6,3.0),(0,ym-3.2,zc),"metal_dark",3))
 fo=2.0                               # foam sleeve radius
 ex=w*.345                            # arm half-spread
 ey=-d/2+fo+1.7                       # arm front (before the lip)
 yb=ym-5.4                            # crossbar centre line (tube front of the bracket)
 rc,rl=3.5,3.0                        # bend radii (> foam radius: no self-overlap)
 y0=ey+rl-1.7                         # lip ends at ey-1.7 (same front extent as before)
 def side(s,top):
  # crossbar -> round 90 deg corner -> straight forward arm -> round 90 deg upturn -> lip
  pts=[(s*(ex-rc-2.0),yb,zc)]
  for a in range(0,91,5):
   r=math.radians(a)
   pts.append((s*(ex-rc+rc*math.sin(r)),yb-rc+rc*math.cos(r),zc+.25*a/90))
  for a in range(0,91,5):
   r=math.radians(a)
   pts.append((s*ex,y0-rl*math.sin(r),zc+.6+rl*(1-math.cos(r))))
  pts.append((s*ex,y0-rl,top))
  return pts
 # r27: steel bent tube (one sweep; its lip ends at zc+4.0, above the upturn arc top zc+3.6 so the
 # path never folds back, and its cap stays inside the foam lips) and two constant-radius foam
 # sleeves with rounded ends; the inner foam ends stop 1.3 cm clear of the bracket.
 cm=blk if t=="metal_dark" else __import__("interior_engine.materials.pbr",fromlist=["create"]).create(t)
 _sweep(o,"cradle_tube",side(-1,zc+4.0)[::-1]+side(1,zc+4.0),1.0,cm,seg=24,caps=4)
 for s,n in ((-1,"left"),(1,"right")):
  _sweep(o,"cradle_foam_"+n,[(s*5.5,yb,zc)]+side(s,zc+4.6),fo,foam)
 return o

def install(register):
 install_form(register,"guitar_stand","single",single,[42, 39, 77],"Distinct original geometry for guitar_stand single",role="equipment")
