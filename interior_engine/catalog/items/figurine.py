"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette.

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


def _matte(name):
 """Round-14: matte (high roughness) Form-local stoneware variant used by the charcoal plinth."""
 from interior_engine.catalog.items.tableware import material_variant
 spec={"lacquer_sage":("ceramic_sage",("#86927A","#949F88")),
       "lacquer_cream":("ceramic",("#DED5C5","#E9E1D3")),
       "charcoal":("ceramic_charcoal",("#3E3C39","#4A4844"))}
 if name not in spec:return None
 base,ramp=spec[name]
 return material_variant(base,"figurine_matte_r14_"+name,ramp=ramp,rough=.78,bump_strength=.12)


def _glazes(body):
 """Round-16 (review: one flat sage matte, no surface variation). Returns (dress, skin, hair)
 materials: a satin-matte speckled stoneware dress with a wider tonal range, raw unglazed
 bisque for face, neck and hands, and matte charcoal stoneware hair. Oak / metal_dark bodies
 stay one monolithic material (carved wood or cast metal)."""
 from interior_engine.catalog.items.tableware import material_variant
 from interior_engine.materials.pbr import create
 dress={"lacquer_sage":("ceramic_sage",("#7B876F","#9DA88F")),
        "lacquer_cream":("ceramic",("#D3C9B7","#EEE6D7"))}
 if body not in dress:
  m=create(body);return m,m,m
 base,ramp=dress[body]
 d=material_variant(base,"figurine_dress_r16_"+body,ramp=ramp,rough=.66,noise_scale=900,bump_strength=.2)
 s=material_variant("ceramic_bisque","figurine_bisque_r16",ramp=("#A58D70","#C2AC8F"),rough=.86,bump_strength=.16)
 hair=material_variant("ceramic_charcoal","figurine_hair_r16",ramp=("#393734","#4F4C47"),rough=.74,noise_scale=700,bump_strength=.2)
 return d,s,hair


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
   u=min(1.0,max(0.0,(z-H)/.16+.5));m=u*u*(3-2*u);k=1+.1*m
   ring.append(len(verts));verts.append((rx*k*math.cos(a),cy+ry*k*math.sin(a),z));mask.append(m)
  rings.append(ring)
 faces=_rings_to_faces(rings,seg)
 return verts,faces,[1 if sum(mask[i] for i in fc)/len(fc)>.5 else 0 for fc in faces]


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


def _figure_parts():
 """All figure parts in design units (figure faces -Y, plinth top at z=0). Returns a list of
 (part, (verts, faces), role, face_role) where role is dress / skin / hair and face_role is an
 optional function choosing dress (0) or skin (1) per face."""
 # Body: rolled round hem on the plinth, flared skirt, waist, chest, shoulders sloping into a
 # fuller neck (neck/head width about 0.72) that sits slightly behind the chin.
 secs=[(-.1,0,0),(-.1,3.22,2.58),(0.0,3.4,2.72),(.18,3.5,2.8),(.42,3.48,2.78),(.7,3.38,2.7),
       (1.1,3.3,2.62),(2.0,3.15,2.49),(3.0,3.0,2.36),(4.0,2.87,2.25),(5.0,2.74,2.15),(6.0,2.62,2.05),
       (7.0,2.5,1.95),(8.0,2.37,1.85),(9.0,2.25,1.75),(10.0,2.12,1.65),(11.0,2.0,1.55),(11.8,1.9,1.46),
       (12.6,1.8,1.38),(13.5,1.7,1.3),(14.3,1.72,1.3),(15.2,1.82,1.36),(16.2,1.98,1.44),(17.2,2.08,1.44),
       (18.1,2.1,1.36),(18.8,1.95,1.24),(19.3,1.66,1.1),(19.65,1.32,.98),(NECKLINE,1.05,.9,0.0),
       (20.2,.88,.8,.04),(20.6,.8,.75,.07),(21.0,.78,.74,.08),(21.6,.77,.73,.08),(21.7,0,0,.08)]
 def folds(z,a):
  # Soft, slightly twisting fabric folds (two summed waves, zero mean), strongest at the hem.
  amp=0.0 if z>12.6 else .07*min(1.0,(12.6-z)/10.5)**1.1
  ph=a+.03*z
  return amp*(.62*math.cos(9*ph+.3)+.38*math.cos(14*ph+1.7))
 body=_loft_geo(secs,192,folds)
 parts=[("figure_body",body,"dress",lambda fv:1 if min(v[2] for v in fv)>=NECKLINE-1e-6 else 0)]
 # Sleeved arms: rooted inside the shoulder, a rounded deltoid, the upper arm standing a little
 # off the torso, the forearm wrapping forward to the hands at the waist.
 for s in (-1,1):
  tag="left" if s<0 else "right"
  ctrl=[(s*1.1,.05,18.75),(s*1.9,.08,18.35),(s*2.38,.18,16.6),(s*2.2,-.55,15.1),(s*1.25,-1.35,14.35),(s*.62,-1.55,14.22)]
  parts.append(("arm_"+tag,_sweep_geo(ctrl,[.5,.62,.52,.48,.43,.4]),"dress",None))
 # Clasped hands: right hand resting over the left.
 parts.append(("hand_left",_ellipsoid_geo((-.22,-1.6,14.12),(.62,.42,.48)),"skin",None))
 parts.append(("hand_right",_ellipsoid_geo((.2,-1.78,14.3),(.6,.4,.46)),"skin",None))
 # Head group (tilted 6 degrees down, serene): sculpted head with jaw and chin, a soft nose,
 # charcoal hair modelled on the head above a rounded hairline and a low bun at the back.
 D=HEAD_DROP;piv=(0,.08,21.0-D)
 hs=[(z-D,rx,ry,cy) for z,rx,ry,cy in [(20.95,0,0,-.35),(21.02,.38,.34,-.4),(21.2,.62,.62,-.35),(21.5,.86,.9,-.22),(21.9,1.0,1.08,-.12),
     (22.4,1.06,1.17,-.07),(22.9,1.08,1.2,-.04),(23.35,1.05,1.16,-.03),(23.75,.92,1.02,-.03),
     (24.05,.66,.76,-.03),(24.22,.34,.4,-.03),(24.27,0,0,-.03)]]
 hv,hf,hm=_head_geo(hs)
 parts.append(("head",_tilt((hv,hf),piv,6),"skin",hm))
 parts.append(("nose",_tilt(_ellipsoid_geo((0,-1.2,22.45-D),(.14,.2,.34),32,12),piv,6),"skin",None))
 parts.append(("hair_bun",_tilt(_ellipsoid_geo((0,1.18,22.75-D),(.7,.62,.62),40,14),piv,6),"hair",None))
 return parts


def small(p):
 """Round-16 repair (review: thin sausage arms fused to the torso with a stub at the shoulder,
 a faceless egg head on a thin pinched neck, one flat sage matte, faint faceted hem folds).
 Stylised modern stoneware sculpture of a standing woman:
 - sleeved arms rooted inside the shoulders with a rounded deltoid, upper arms standing a little
   off the torso and forearms wrapping forward to two clasped hands;
 - a fuller neck (about 0.72 of head width) set behind a sculpted head with jaw, chin and a soft
   nose, tilted slightly down; charcoal hair modelled on the head above a rounded hairline and a low back bun;
 - three finishes: speckled satin-matte dress glaze, raw bisque skin (face, neck, hands) and
   matte charcoal hair; oak / metal_dark bodies stay monolithic;
 - smooth twisting skirt folds on a 192-segment loft ending in a rolled round hem.
 The figure is built in design units and scaled so its top lands exactly at the height."""
 o=root("figurine_small")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 # Solid turned plinth (top at zp): small rounded bottom edge, softer rounded top edge.
 r0=min(w*.43,d*.5);zp=2.9*min(1.0,h/29)
 rb,rt=.12,.35
 prof=[(0,0)]+_arc(r0-rb,rb,rb,-math.pi/2,0,4)+_arc(r0-rt,zp-rt,rt,0,math.pi/2,6)+[(0,zp)]
 pl=lathe(o,"display_plinth",prof,"ceramic_charcoal" if t=="metal_dark" else t,96)
 if t=="metal_dark":
  m=_matte("charcoal")
  for i in range(len(pl.data.materials)):pl.data.materials[i]=m
 dress,skin,hair=_glazes(b)
 mats={"dress":dress,"skin":skin,"hair":hair}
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
