"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette.

2026-11-20 repair r26: painted closed eyes, brows and rose lips on the bisque face; hair combed
back in fine strand grooves into a coiled bun; arms set off the torso with rolled sleeve cuffs and
modelled clasped hands with fingers and thumb; a smooth satin dress glaze with deeper skirt folds
and a tied sash; a stepped turned travertine plinth on a slim dark metal foot ring.

2026-11-19 repair r16: three-material stoneware sculpture (matte sage dress, raw bisque skin, matte
charcoal hair), sleeved arms growing out of real shoulders, a sculpted head with jaw, nose and a
swept hairline on a fuller neck, and soft twisting skirt folds with a rolled round hem; see small().
2026-11-19 repair r14: matte abstract Scandinavian-style stoneware sculpture (smooth loft body with
skirt fold ridges, arms as soft relief, featureless head, opaque rounded plinth).
2026-11-18 repair r12: rebuilt as a glazed standing figure in a long dress with clasped hands,
a face and a glazed hair cap on a simple plinth; the notes below are history.
2026-11-17 repair r10: rebuilt as a smooth stylised ceramic sculpture instead of primitive
cylinders. Lacquer body choices are rendered as the matching stoneware (ceramic_sage / ceramic)."""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._night14_contract import install_form


def _glazes(body):
 """Round-26 (review: speckled noise dress). Returns a dict of roles -> materials: a smooth
 satin stoneware dress glaze with soft tonal variation, raw bisque skin, matte charcoal hair (also
 used for the painted eyes and brows), rose-glazed lips and a deeper sash glaze. Oak / metal_dark
 bodies stay one monolithic material (carved wood or cast metal)."""
 from interior_engine.catalog.items.tableware import material_variant
 from interior_engine.materials.pbr import create
 dress={"lacquer_sage":("ceramic_sage",("#879380","#939F89"),("#5D6954","#6E7A64")),
        "lacquer_cream":("ceramic",("#DAD1C0","#E5DCCC"),("#7E8A72","#909B83"))}
 if body not in dress:
  m=create(body);return {r:m for r in ("dress","skin","hair","lips","sash")}
 base,ramp,sramp=dress[body]
 d=material_variant(base,"figurine_dress_r26_"+body,ramp=ramp,rough=.52,noise_scale=140,bump_strength=.05)
 sash=material_variant("ceramic_sage","figurine_sash_r26_"+body,ramp=sramp,rough=.5,noise_scale=140,bump_strength=.05)
 s=material_variant("ceramic_bisque","figurine_bisque_r26",ramp=("#B49B7E","#CDB89B"),rough=.82,noise_scale=260,bump_strength=.08)
 hair=material_variant("ceramic_charcoal","figurine_hair_r26",ramp=("#34322F","#4A4743"),rough=.6,noise_scale=260,bump_strength=.06)
 lips=material_variant("ceramic_bisque","figurine_lips_r26",ramp=("#9C6252","#B2786A"),rough=.6,noise_scale=260,bump_strength=.04)
 return {"dress":d,"skin":s,"hair":hair,"lips":lips,"sash":sash}


def _rings_to_faces(rings,seg):
 faces=[]
 for a,b in zip(rings,rings[1:]):
  if len(a)==1:faces+=[(a[0],b[(i+1)%seg],b[i]) for i in range(seg)]
  elif len(b)==1:faces+=[(a[i],a[(i+1)%seg],b[0]) for i in range(seg)]
  else:faces+=[(a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]) for i in range(seg)]
 return faces


def _loft_geo(sections,seg,folds=None):
 """Oval-section loft in design units. sections: (z, rx, ry[, cy[, cx]]); rx==0 makes a pole.
 folds(z, theta) -> relative radial offset."""
 verts=[];rings=[]
 for s in sections:
  z,rx,ry=s[:3];cy=s[3] if len(s)>3 else 0.0;cx=s[4] if len(s)>4 else 0.0
  if rx<1e-4:
   rings.append([len(verts)]);verts.append((cx,cy,z));continue
  ring=[]
  for i in range(seg):
   a=2*math.pi*i/seg;f=1+(folds(z,a) if folds else 0)
   ring.append(len(verts));verts.append((cx+rx*f*math.cos(a),cy+ry*f*math.sin(a),z))
  rings.append(ring)
 return verts,_rings_to_faces(rings,seg)


def _ellipsoid_geo(c,r,seg=48,n=18):
 cx,cy,cz=c;rx,ry,rz=r;secs=[]
 for i in range(n+1):
  t=math.pi*i/n
  if i in (0,n):secs.append((cz-rz*math.cos(t),0,0,cy,cx))
  else:secs.append((cz-rz*math.cos(t),rx*math.sin(t),ry*math.sin(t),cy,cx))
 return _loft_geo(secs,seg)


def _v(a,b,s=1.0):return tuple(x+y*s for x,y in zip(a,b))
def _dot(a,b):return sum(x*y for x,y in zip(a,b))
def _norm(a):
 l=math.sqrt(_dot(a,a)) or 1.0;return tuple(x/l for x in a)
def _cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def _sweep_geo(ctrl,radii,seg=32,n=36):
 """Smooth tube along a Catmull-Rom path (design units) with interpolated radii and rounded caps."""
 C=list(ctrl);P=[_v(_v(C[0],C[0]),C[1],-1)]+C+[_v(_v(C[-1],C[-1]),C[-2],-1)]
 m=len(ctrl)-1;pts=[];rr=[]
 for j in range(n+1):
  u=j/n*m;i=min(int(u),m-1);t=u-i
  p0,p1,p2,p3=P[i],P[i+1],P[i+2],P[i+3]
  pts.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
  rr.append(radii[i]+(radii[i+1]-radii[i])*t)
 tans=[_norm(_v(pts[min(j+1,n)],pts[max(j-1,0)],-1)) for j in range(n+1)]
 up=(0,0,1) if abs(tans[0][2])<.9 else (1,0,0)
 nrm=_norm(_v(up,tans[0],-_dot(up,tans[0])))
 verts=[];rings=[]
 def ring(c,r,nv,tv):
  bv=_cross(tv,nv);ids=[]
  for i in range(seg):
   a=2*math.pi*i/seg
   ids.append(len(verts));verts.append(tuple(cc+(x*math.cos(a)+y*math.sin(a))*r for cc,x,y in zip(c,nv,bv)))
  return ids
 frames=[]
 for j in range(n+1):
  tv=tans[j];nrm=_norm(_v(nrm,tv,-_dot(nrm,tv)));frames.append((pts[j],rr[j],nrm,tv))
 c,r,nv,tv=frames[0]
 rings.append([len(verts)]);verts.append(_v(c,tv,-r))
 for q in (.55,.87):rings.append(ring(_v(c,tv,-r*math.sqrt(1-q*q)),r*q,nv,tv))
 for c,r,nv,tv in frames:rings.append(ring(c,r,nv,tv))
 c,r,nv,tv=frames[-1]
 for q in (.87,.55):rings.append(ring(_v(c,tv,r*math.sqrt(1-q*q)),r*q,nv,tv))
 rings.append([len(verts)]);verts.append(_v(c,tv,r))
 return verts,_rings_to_faces(rings,seg)


def _head_geo(hs,seg=160,sub=10):
 """Head loft sampled smoothly (Catmull-Rom over the sections) with a hair region above a
 rounded hairline (high at the forehead, over the ears, low at the nape) that stands 0.07 proud
 of the skin. Returns (verts, faces, per-face 1=hair / 0=skin)."""
 n=len(hs);secs=[]
 for i in range(n-1):
  for j in range(sub if i<n-2 else sub+1):
   t=j/sub;q=[hs[max(i-1,0)],hs[i],hs[i+1],hs[min(i+2,n-1)]]
   secs.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for a,b,c,d in zip(*q)))
 secs[0]=hs[0];secs[-1]=hs[-1]
 verts=[];rings=[];mask=[]
 for z,rx,ry,cy in secs:
  if rx<1e-4:
   rings.append([len(verts)]);verts.append((0.0,cy,z));mask.append(1.0 if z>HAIR_Z+1 else 0.0);continue
  ring=[]
  for i in range(seg):
   a=2*math.pi*i/seg;f=-math.sin(a);H=HAIR_Z+.62*f+.48*f*f
   u=min(1.0,max(0.0,(z-H)/.16+.5));m=u*u*(3-2*u)
   # Strand grooves: hair combed back toward the low bun (lines radiate from the back pole).
   # Faded out near the groove axis (under the bun), where the grooves would crowd and fold.
   gx=rx*math.cos(a);gz=z-HAIR_Z-.35;th=math.atan2(gx,gz)
   g=min(1.0,max(0.0,(math.hypot(gx,gz)-.3)/.4));g=g*g*(3-2*g)
   k=1+m*(.1+.032*g*math.cos(28*th))
   ring.append(len(verts));verts.append((rx*k*math.cos(a),cy+ry*k*math.sin(a),z));mask.append(m)
  rings.append(ring)
 faces=_rings_to_faces(rings,seg)
 return verts,faces,[1 if sum(mask[i] for i in fc)/len(fc)>.5 else 0 for fc in faces]


def _torus_geo(c,axis,R,r,seg=48,rs=14):
 """Closed torus (design units) around `axis` through c: a rolled sleeve cuff."""
 t=_norm(axis);up=(0,0,1) if abs(t[2])<.9 else (1,0,0)
 u=_norm(_v(up,t,-_dot(up,t)));w=_cross(t,u);verts=[];faces=[]
 for i in range(seg):
  a=2*math.pi*i/seg;dv=tuple(math.cos(a)*x+math.sin(a)*y for x,y in zip(u,w))
  for j in range(rs):
   b=2*math.pi*j/rs;verts.append(tuple(cc+dd*(R+r*math.cos(b))+tt*r*math.sin(b) for cc,dd,tt in zip(c,dv,t)))
 for i in range(seg):
  for j in range(rs):
   i2=(i+1)%seg;j2=(j+1)%rs;faces.append((i*rs+j,i2*rs+j,i2*rs+j2,i*rs+j2))
 return verts,faces


def _tilt(geo,pivot,deg):
 """Rotate a (verts, faces) part about the X axis through pivot; positive tips the top toward -Y."""
 s,c=math.sin(math.radians(deg)),math.cos(math.radians(deg))
 vs=[(x,pivot[1]+(y-pivot[1])*c-(z-pivot[2])*s,pivot[2]+(y-pivot[1])*s+(z-pivot[2])*c) for x,y,z in geo[0]]
 return vs,geo[1]


def _mesh(o,part,verts,faces,mats,face_mat=None):
 """Closed smooth mesh (vertices in metres) with normals recomputed outward; optional per-face
 material index function face_mat(list_of_face_vertex_positions)."""
 import bpy,bmesh
 from interior_engine.catalog.modeling import attach
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part)
 for m in mats:me.materials.append(m)
 for poly in me.polygons:
  poly.use_smooth=True
  if isinstance(face_mat,list):poly.material_index=face_mat[poly.index]
  elif face_mat is not None:poly.material_index=face_mat([verts[i] for i in poly.vertices])
 return ob


def _arc(cx,cz,rad,a0,a1,steps=5):
 return [(cx+rad*math.cos(a0+(a1-a0)*i/steps),cz+rad*math.sin(a0+(a1-a0)*i/steps)) for i in range(steps+1)]


NECKLINE=19.9
HEAD_DROP=.3
HAIR_Z=22.25-HEAD_DROP
# Head sections (z, rx, ry, cy) before the head drop; the face features are placed on this surface.
HEAD_SECS=[(20.95,0,0,-.35),(21.02,.38,.34,-.4),(21.2,.62,.62,-.35),(21.5,.86,.9,-.22),(21.9,1.0,1.08,-.12),
           (22.4,1.06,1.17,-.07),(22.9,1.08,1.2,-.04),(23.35,1.05,1.16,-.03),(23.75,.92,1.02,-.03),
           (24.05,.66,.76,-.03),(24.22,.34,.4,-.03),(24.27,0,0,-.03)]


def _head_y(x,z,back=False,k=1.0):
 """Head surface y at (x, z) (undropped design units) on the front (or back) of the head."""
 hs=HEAD_SECS
 for (z0,a0,b0,c0),(z1,a1,b1,c1) in zip(hs,hs[1:]):
  if z0<=z<=z1:
   t=(z-z0)/(z1-z0);rx=a0+(a1-a0)*t;ry=b0+(b1-b0)*t;cy=c0+(c1-c0)*t;break
 else:return 0.0
 e=ry*k*math.sqrt(max(0.0,1-(x/(rx*k or 1))**2))
 return cy+e if back else cy-e


def _on_face(pts,inset):
 """(x, z) points -> 3D points on the face surface, sunk `inset` into it."""
 return [(x,_head_y(x,z)+inset,z) for x,z in pts]


def _drop(geo):
 return [(x,y,z-HEAD_DROP) for x,y,z in geo[0]],geo[1]


def _figure_parts():
 """All figure parts in design units (figure faces -Y, plinth top at z=0). Returns a list of
 (part, (verts, faces), role, face_role) where role is a material role and face_role is an
 optional function choosing dress (0) or skin (1) per face, or a per-face skin/hair list."""
 # Body: rolled round hem on the plinth, flared skirt, waist, chest, shoulders sloping into a
 # fuller neck (neck/head width about 0.72) that sits slightly behind the chin.
 secs=[(-.1,0,0),(-.1,3.22,2.58),(0.0,3.4,2.72),(.18,3.5,2.8),(.42,3.48,2.78),(.7,3.38,2.7),
       (1.1,3.3,2.62),(2.0,3.15,2.49),(3.0,3.0,2.36),(4.0,2.87,2.25),(5.0,2.74,2.15),(6.0,2.62,2.05),
       (7.0,2.5,1.95),(8.0,2.37,1.85),(9.0,2.25,1.75),(10.0,2.12,1.65),(11.0,2.0,1.55),(11.8,1.9,1.46),
       (12.6,1.8,1.38),(13.5,1.7,1.3),(14.3,1.72,1.3),(15.2,1.82,1.36),(16.2,1.98,1.44),(17.2,2.08,1.44),
       (18.1,2.1,1.36),(18.8,1.95,1.24),(19.3,1.66,1.1),(19.65,1.32,.98),(NECKLINE,1.05,.9,0.0),
       (20.2,.88,.8,.04),(20.6,.8,.75,.07),(21.0,.78,.74,.08),(21.6,.77,.73,.08),(21.7,0,0,.08)]
 def folds(z,a):
  # Deeper, slightly twisting fabric folds falling from under the sash (zero mean), strongest at the hem.
  amp=0.0 if z>12.4 else .105*min(1.0,(12.4-z)/9.5)**.9
  ph=a+.03*z
  return amp*(.6*math.cos(8*ph+.3)+.4*math.cos(13*ph+1.7))
 body=_loft_geo(secs,192,folds)
 parts=[("figure_body",body,"dress",lambda fv:1 if min(v[2] for v in fv)>=NECKLINE-1e-6 else 0)]
 # Stand-up rolled collar at the neckline (shortens the bare neck, finishes the bodice edge).
 collar=[(19.55,0,0,0.0),(19.55,1.36,.98,0.0),(19.7,1.4,1.06,.01),(20.0,1.13,.98,.04),(20.3,1.0,.9,.06),
         (20.4,.92,.84,.07),(20.44,.8,.74,.07),(20.44,0,0,.07)]
 parts.append(("collar",_loft_geo(collar,128),"dress",None))
 # Tied sash at the high waist: a proud band with a knot and two falling tails at the back.
 sash=[(12.62,0,0),(12.62,1.76,1.35),(12.68,1.86,1.43),(12.98,1.83,1.41),(13.04,1.73,1.33),(13.04,0,0)]
 parts.append(("sash",_loft_geo(sash,128),"sash",None))
 parts.append(("sash_knot",_ellipsoid_geo((0,1.43,12.83),(.3,.17,.22),32,12),"sash",None))
 for s in (-1,1):
  parts.append(("sash_tail_"+("left" if s<0 else "right"),
                _sweep_geo([(s*.08,1.45,12.72),(s*.22,1.5,12.0),(s*.32,1.58,11.2)],[.12,.11,.1],16,16),"sash",None))
 # Sleeved arms standing off the torso: rooted inside the shoulder, a rounded deltoid, the elbow
 # clear of the waist, the forearm wrapping forward to the clasped hands; a rolled cuff at each wrist.
 for s in (-1,1):
  tag="left" if s<0 else "right"
  ctrl=[(s*1.15,.05,18.75),(s*2.0,.08,18.3),(s*2.62,.15,16.6),(s*2.55,-.45,15.05),(s*1.7,-1.25,14.4),(s*.95,-1.5,14.25)]
  parts.append(("arm_"+tag,_sweep_geo(ctrl,[.5,.62,.52,.48,.44,.42]),"dress",None))
  e=ctrl[-1];tv=_norm(_v(e,ctrl[-2],-1))
  parts.append(("cuff_"+tag,_torus_geo(_v(e,tv,-.12),tv,.38,.11),"dress",None))
 # Clasped hands: the left palm held under, its fingers showing below the right hand; the right
 # hand resting over it with four fingers wrapping the left hand and a thumb on top.
 parts.append(("hand_left",_ellipsoid_geo((-.25,-1.65,14.05),(.72,.4,.46)),"skin",None))
 for i,zf in enumerate((13.95,13.8,13.66,13.53)):
  parts.append(("finger_left_%d"%i,_sweep_geo([(.3,-1.68,zf),(.62,-1.82,zf-.02),(.78,-2.0,zf-.04)],
                [.1,.095,.085-.008*i],16,12),"skin",None))
 parts.append(("hand_right",_ellipsoid_geo((.3,-1.86,14.4),(.6,.32,.42)),"skin",None))
 for i,zf in enumerate((14.66,14.5,14.34,14.19)):
  parts.append(("finger_right_%d"%i,_sweep_geo([(-.1,-1.98,zf),(-.42,-2.04,zf-.03),(-.6,-1.9,zf-.06)],
                [.105,.1,.088-.008*i],16,12),"skin",None))
 parts.append(("thumb_right",_sweep_geo([(.55,-1.98,14.7),(.22,-2.14,14.8),(-.02,-2.13,14.74)],[.11,.1,.09],16,12),"skin",None))
 # Head group (tilted 6 degrees down, serene): sculpted head with jaw and chin, a soft nose,
 # painted closed eyes and brows, rose lips, and charcoal hair combed back into a coiled bun.
 D=HEAD_DROP;piv=(0,.08,21.0-D)
 def T(geo):return _tilt(_drop(geo),piv,6)
 hs=[(z-D,rx,ry,cy) for z,rx,ry,cy in HEAD_SECS]
 hv,hf,hm=_head_geo(hs)
 parts.append(("head",_tilt((hv,hf),piv,6),"skin",hm))
 parts.append(("nose",T(_ellipsoid_geo((0,-1.2,22.45),(.14,.2,.34),32,12)),"skin",None))
 for s in (-1,1):
  tag="left" if s<0 else "right";xc=s*.44
  lid=[(xc+.2*u,22.68-.055*(1-u*u)) for u in (-1,-.6,-.2,.2,.6,1)]
  parts.append(("eye_"+tag,T(_sweep_geo(_on_face(lid,.03),[.05]*6,12,16)),"hair",None))
  brow=[(s*(.16+.46*t),22.93+.07*math.sin(math.pi*t)-.03*t) for t in (0,.25,.5,.75,1)]
  parts.append(("brow_"+tag,T(_sweep_geo(_on_face(brow,.025),[.045,.05,.05,.045,.035],12,16)),"hair",None))
 parts.append(("lip_upper",T(_ellipsoid_geo((0,_head_y(0,21.9)+.045,21.9),(.21,.08,.062),24,10)),"lips",None))
 parts.append(("lip_lower",T(_ellipsoid_geo((0,_head_y(0,21.79)+.045,21.79),(.17,.08,.066),24,10)),"lips",None))
 # Coiled bun: a rope spiral domed out of the back hair, with a filled centre.
 bz=22.7;R=.72;ctrl=[]
 for j in range(19):
  ang=j*math.pi/4;r=R*(1-.55*j/18);x=r*math.cos(ang);z=bz+r*math.sin(ang)
  ctrl.append((x,_head_y(x,z,True,1.1)+.08+.32*(1-r/R),z))
 # The rope tapers toward the centre so it never folds over its own tight inner turn.
 parts.append(("hair_bun",T(_sweep_geo(ctrl,[.21-.075*j/18 for j in range(19)],20,144)),"hair",None))
 parts.append(("hair_bun_core",T(_ellipsoid_geo((0,_head_y(0,bz,True,1.1)+.25,bz),(.34,.32,.34),32,12)),"hair",None))
 return parts


def small(p):
 """Round-26 repair (review: blank placeholder face, flat hair cap with a tiny bun, fused sleeve
 tubes with tiny hands, speckled dress with little fold detail, plain heavy dark plinth).
 Stylised modern stoneware sculpture of a standing woman:
 - a bisque face with painted closed eyes, soft brows, a nose and rose lips;
 - charcoal hair combed back in fine strand grooves into a coiled rope bun;
 - sleeved arms standing off the torso with rolled cuffs, and modelled clasped hands with fingers
   and a thumb;
 - a smooth satin dress glaze with deeper twisting skirt folds below a tied sash;
 - a stepped turned plinth: pale travertine top tier with a cove, on a slim foot ring in the trim
   finish (dark metal by default; brass / oak make the whole plinth in that finish).
 The figure is built in design units and scaled so its top lands exactly at the height."""
 from interior_engine.catalog.items.tableware import material_variant
 o=root("figurine_small")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # Stepped plinth (top at zp): foot ring r0 x 0.55 cm, then a recessed waist, a cove and a
 # rounded top tier r0-0.2.
 r0=min(w*.43,d*.5);zp=2.9*min(1.0,h/29)
 rf=.12;fh=.55*min(1.0,h/29)
 foot=[(0,0)]+_arc(r0-rf,rf,rf,-math.pi/2,0,4)+_arc(r0-rf,fh-rf,rf,0,math.pi/2,4)+[(0,fh)]
 lathe(o,"plinth_foot",foot,t,96)
 rt=.25;z1=fh+.45*(zp-fh)/2.35
 tier=([(0,fh-.05),(r0-.5,fh-.05),(r0-.5,z1)]+_arc(r0-.2,z1,.3,math.pi,math.pi/2,6)[1:]+
       [(r0-.2,zp-rt)]+_arc(r0-.2-rt,zp-rt,rt,0,math.pi/2,6)[1:]+[(0,zp)])
 pl=lathe(o,"display_plinth",tier,"travertine" if t=="metal_dark" else t,96)
 if t=="metal_dark":
  m=material_variant("travertine","figurine_plinth_travertine_r26",rough=.62)
  for i in range(len(pl.data.materials)):pl.data.materials[i]=m
 mats=_glazes(b)
 dress,skin,hair=mats["dress"],mats["skin"],mats["hair"]
 parts=_figure_parts()
 top=max(v[2] for _,(vs,_f),_r,_fr in parts for v in vs)
 k=(h-zp)/top
 def M(v):return (v[0]*k/100,v[1]*k/100,(zp+v[2]*k)/100)
 for part,(vs,fs),role,frole in parts:
  if frole is None:_mesh(o,part,[M(v) for v in vs],fs,[mats[role]])
  elif isinstance(frole,list):_mesh(o,part,[M(v) for v in vs],fs,[skin,hair],frole)
  else:_mesh(o,part,[M(v) for v in vs],fs,[dress,skin],lambda fv:frole([(0,0,(z*100-zp)/k) for _x,_y,z in fv]))
 return o

def install(register):
 install_form(register,"figurine","small",small,[15, 12, 29],'Small abstract human standing figurine on plinth with articulated silhouette',role="equipment")
