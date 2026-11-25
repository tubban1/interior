"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette.

2026-11-20 repair r29: bolder modern-ceramic stylisation; the figure is wrapped in a long cloak with
the arms absorbed into the silhouette (rounded shoulders, elbow swells, forearms as a relief folded
under the cloak front, a raised wrap edge), a soft cowl hugging a full neck, a 20% larger head and
deeper irregular skirt folds. No separate hands.

2026-11-20 repair r27: one smooth sculpted hair cap with a clean rolled hairline (no per-face
seam) and a smooth chignon; a lathed torso tapering from a rounded shoulder line to the waist;
tapered bell sleeves meeting at the front with the hands tucked in as one smooth clasped mass.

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
 lips=material_variant("ceramic_bisque","figurine_lips_r28",ramp=("#91503F","#A96253"),rough=.6,noise_scale=260,bump_strength=.04)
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


def _head_secs(hs,sub=10):
 """Dense Catmull-Rom resampling of the head sections (z, rx, ry, cy)."""
 n=len(hs);secs=[]
 for i in range(n-1):
  for j in range(sub if i<n-2 else sub+1):
   t=j/sub;q=[hs[max(i-1,0)],hs[i],hs[i+1],hs[min(i+2,n-1)]]
   secs.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3) for a,b,c,d in zip(*q)))
 secs[0]=hs[0];secs[-1]=hs[-1]
 return secs


def _sec_at(secs,z):
 for s0,s1 in zip(secs,secs[1:]):
  if s0[0]<=z<=s1[0]:
   t=(z-s0[0])/((s1[0]-s0[0]) or 1);return tuple(x+(y-x)*t for x,y in zip(s0,s1))
 return secs[-1] if z>secs[-1][0] else secs[0]


def _hair_cap_geo(secs,seg=200,nt=64,zc=22.3,k=1.06):
 """Round-27 (review: jagged sawtooth hairline). One smooth sculpted hair cap: a closed shell that
 follows the head surface scaled outward about the head centre, bounded below by a smooth
 hairline curve (high at the forehead, over the ears, low at the nape). The shell rolls in to
 meet the skin over a soft rounded lip, so the boundary is a clean curve, not a face-mask stair."""
 ztop=secs[-1][0]
 def H(a):
  f=-math.sin(a);return HAIR_Z+.55*f+.42*f*f-.72*max(0.0,-f)**3
 verts=[];rings=[]
 # Hidden inner closure point well inside the head.
 rings.append([len(verts)]);verts.append((0.0,0.0,zc))
 for j in range(nt):
  u=(j/nt)**1.5;ring=[]
  for i in range(seg):
   a=2*math.pi*i/seg;h=H(a);z=h+(ztop-h)*u
   _z,rx,ry,cy=_sec_at(secs,z)
   d=(z-h)/.3;d=min(1.0,max(0.0,d));sm=d*d*(3-2*d)
   kk=.965+(k-.965)*math.sqrt(sm)
   x=rx*math.cos(a);y=cy+ry*math.sin(a)
   # Soft centre parting running from the forehead hairline back over the crown.
   fr=min(1.0,max(0.0,-math.sin(a)*1.4+.3))
   kk-=.028*sm*fr*min(1.0,(ztop-z)/.35)*math.exp(-(x/.09)**2)
   ring.append(len(verts));verts.append((x*kk,cy+(y-cy)*kk,zc+(z-zc)*kk))
  rings.append(ring)
 rings.append([len(verts)]);verts.append((0.0,secs[-1][3],zc+(ztop-zc)*k))
 return verts,_rings_to_faces(rings,seg)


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


def _scale(geo,pivot,k):
 return [tuple(c+(v-c)*k for v,c in zip(p,pivot)) for p in geo[0]],geo[1]


def _shift(geo,d):
 return [_v(p,d) for p in geo[0]],geo[1]


def _drop(geo):
 return [(x,y,z-HEAD_DROP) for x,y,z in geo[0]],geo[1]


def _figure_parts():
 """All figure parts in design units (figure faces -Y, plinth top at z=0). Returns a list of
 (part, (verts, faces), role, face_role) where role is a material role and face_role is an
 optional function choosing dress (0) or skin (1) per face, or a per-face skin/hair list."""
 # Round-29 (review: tiny blob hands, thin neck under a stand-off collar, boxy tube torso, cone
 # hem). Bolder modern-ceramic stylisation: the figure is wrapped in one long cloak. The arms are
 # absorbed into the silhouette: rounded sloping shoulders carry the sleeves, soft elbow swells at
 # the sides and the forearms read as a diagonal relief folded under the cloak front, crossed by
 # the raised overlap edge of the wrap. A soft cowl rolls up around a full neck so the head grows
 # out of it, and the skirt falls in deep, irregular folds to the hem.
 secs=[(-.1,0,0),(-.1,3.22,2.58),(0.0,3.4,2.72),(.18,3.5,2.8),(.42,3.48,2.78),(.7,3.38,2.7),
       (1.1,3.3,2.62),(2.0,3.17,2.5),(3.0,3.04,2.4),(4.0,2.92,2.3),(5.0,2.8,2.2),(6.0,2.69,2.1),
       (7.0,2.58,2.01),(8.0,2.48,1.92),(9.0,2.39,1.84),(10.0,2.31,1.77),(11.0,2.24,1.71),(11.8,2.18,1.66),
       (12.6,2.1,1.6),(13.5,2.2,1.66,-.02),(14.5,2.34,1.72,-.05),(15.5,2.46,1.74,-.06),(16.5,2.58,1.7,-.04),
       (17.3,2.7,1.6,0.0),(17.9,2.72,1.5,.02),(18.4,2.56,1.38,.03),(18.8,2.22,1.24,.03),(19.1,1.78,1.12,.03),
       (19.35,1.38,1.02,.03),(19.6,1.14,.96,.03),(NECKLINE,1.04,.92,.05),(20.2,.99,.9,.06),(20.6,.96,.88,.08),
       (21.0,.94,.87,.1),(21.6,.92,.85,.12),(21.7,0,0,.12)]
 def folds(z,a):
  f=0.0
  if z<12.4:
   # Deep irregular skirt folds falling from the sash, strongest at the hem (zero mean).
   amp=.155*min(1.0,(12.4-z)/9.5)**.8;ph=a+.035*z
   f+=amp*(.55*math.cos(7*ph+.3)+.3*math.cos(12*ph+1.7)+.15*math.cos(19*ph+.4+.2*z))
  elif 13.2<z<18.0:
   # Gentle cloak drape from the shoulders over the bodice.
   f+=.022*math.sin(math.pi*(z-13.2)/4.8)*math.cos(9*a+.8)
  if z>12.9:
   # Forearms folded under the cloak front (one slightly higher), and soft elbow swells.
   fr=max(0.0,-math.sin(a))**2;zc=14.3+.35*math.cos(a)
   f+=.13*fr*math.exp(-((z-zc)/.6)**2)-.03*fr*math.exp(-((z-zc-1.0)/.3)**2)
   f+=.07*math.cos(a)**4*math.exp(-((z-14.9)/1.1)**2)
  return f
 body=_loft_geo(secs,192,folds)
 parts=[("figure_body",body,"dress",lambda fv:1 if min(v[2] for v in fv)>=NECKLINE-1e-6 else 0)]
 def surf(z,a,out=0.0):
  zz,rx,ry,cy=(_sec_at([s if len(s)>3 else s+(0.0,) for s in secs[1:-1]],z)+(0.0,))[:4]
  f=1+folds(z,a)
  return ((rx*f+out)*math.cos(a),cy+(ry*f+out)*math.sin(a),z)
 # Soft rolled cowl hugging the neck: its top lip tucks into the neck surface (no stand-off gap).
 cowl=[(19.25,0,0,.03),(19.25,1.66,1.18,.03),(19.5,1.72,1.24,.03),(19.85,1.58,1.18,.04),(20.2,1.34,1.08,.06),
       (20.48,1.14,1.0,.07),(20.7,1.0,.92,.08),(20.78,.9,.84,.08),(20.78,0,0,.08)]
 # Tipped back 12 degrees so the cowl rises higher at the nape and dips under the chin.
 parts.append(("collar",_tilt(_loft_geo(cowl,128,lambda z,a:.02*math.cos(6*a+1.1)*min(1.0,max(0.0,(z-19.3)/.5))),(0,.08,19.9),12),"dress",None))
 # Raised overlap edge of the wrap: from under the cowl (left shoulder) diagonally across the
 # folded forearms down into the sash on the right.
 ctrl=[surf(19.15+(13.0-19.15)*u,-math.pi/2-.62+1.12*u,.02) for u in [i/9 for i in range(10)]]
 parts.append(("wrap_edge",_sweep_geo(ctrl,[.1]*10,16,72),"dress",None))
 # Tied sash at the high waist: a proud band with a knot and two falling tails at the back.
 sash=[(12.62,0,0),(12.62,2.06,1.57),(12.68,2.18,1.68),(12.98,2.17,1.68),(13.04,2.07,1.6),(13.04,0,0)]
 parts.append(("sash",_loft_geo(sash,128),"sash",None))
 parts.append(("sash_knot",_ellipsoid_geo((0,1.82,12.83),(.34,.18,.25),32,12),"sash",None))
 for s in (-1,1):
  parts.append(("sash_tail_"+("left" if s<0 else "right"),
                _sweep_geo([(s*.08,1.76,12.72),(s*.22,1.77,12.0),(s*.32,1.79,11.2)],[.12,.11,.1],16,16),"sash",None))
 # Head group (tilted 6 degrees down, serene): sculpted head with jaw and chin, a soft nose,
 # painted closed eyes and brows, rose lips, and charcoal hair combed back into a coiled bun.
  # Round-28 (review: head poking forward on a thin neck, tiny face): the head is now upright (2
 # degree nod), set back over the fuller neck and 10% larger, with larger face features.
 D=HEAD_DROP;piv=(0,.08,21.0-D);spiv=(0,.08,20.95-D)
 def P(geo):return _shift(_scale(_tilt(geo,piv,2),spiv,1.2),(0,.2,.12))
 def T(geo):return P(_drop(geo))
 hs=_head_secs([(z-D,rx,ry,cy) for z,rx,ry,cy in HEAD_SECS])
 parts.append(("head",P(_loft_geo(hs,160)),"skin",None))
 parts.append(("hair_cap",P(_hair_cap_geo(hs)),"hair",None))
 parts.append(("nose",T(_ellipsoid_geo((0,-1.2,22.45),(.17,.24,.4),32,12)),"skin",None))
 for s in (-1,1):
  tag="left" if s<0 else "right"
  xc=s*.45
  lid=[(xc+.25*u,22.68-.085*(1-u*u)) for u in (-1,-.6,-.2,.2,.6,1)]
  parts.append(("eye_"+tag,T(_sweep_geo(_on_face(lid,.035),[.06,.072,.075,.075,.072,.06],12,16)),"hair",None))
  brow=[(s*(.14+.5*t),22.97+.09*math.sin(math.pi*t)-.04*t) for t in (0,.25,.5,.75,1)]
  parts.append(("brow_"+tag,T(_sweep_geo(_on_face(brow,.03),[.055,.065,.065,.058,.045],12,16)),"hair",None))
 parts.append(("lip_upper",T(_ellipsoid_geo((0,_head_y(0,21.93)+.05,21.93),(.27,.1,.08),24,10)),"lips",None))
 parts.append(("lip_lower",T(_ellipsoid_geo((0,_head_y(0,21.77)+.05,21.77),(.23,.1,.085),24,10)),"lips",None))
 # Smooth low chignon blending into the back of the cap (same glaze, no seam).
 bz=22.45
 parts.append(("hair_bun",T(_ellipsoid_geo((0,_head_y(0,bz,True)+.3,bz),(.62,.42,.5),48,18)),"hair",None))
 # Round-28 (review: figure slightly off-centre on the plinth): centre the whole figure's plan
 # extent exactly on the plinth axis.
 xs=[v[0] for _p,(vs,_f),_r,_fr in parts for v in vs];ys=[v[1] for _p,(vs,_f),_r,_fr in parts for v in vs]
 # Round-29: keep the head and cowl on the plinth axis in X (the fold phase makes the hem
 # extent slightly asymmetric, which previously pushed the head off-centre).
 off=(0.0,-(min(ys)+max(ys))/2,0)
 return [(pn,_shift(g,off),r,fr) for pn,g,r,fr in parts]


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
