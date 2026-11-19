"""Original independent topology: Small abstract human standing figurine on plinth with articulated silhouette.

2026-11-19 repair r14: matte abstract Scandinavian-style stoneware sculpture (smooth loft body with
skirt fold ridges, arms as soft relief, featureless head, opaque rounded plinth); see small().
2026-11-18 repair r12: rebuilt as a glazed standing figure in a long dress with clasped hands,
a face and a glazed hair cap on a simple plinth; the notes below are history.
2026-11-17 repair r10: rebuilt as a smooth stylised ceramic sculpture instead of primitive
cylinders. Lacquer body choices are rendered as the matching stoneware (ceramic_sage / ceramic)."""
import math
from interior_engine.catalog.modeling import root
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items._night14_contract import install_form


def _matte(name):
 """Round-14: matte (high roughness) Form-local stoneware variants, so neither body nor plinth
 shows specular blobs and nothing reads as glazed glass."""
 from interior_engine.catalog.items.tableware import material_variant
 spec={"lacquer_sage":("ceramic_sage",("#86927A","#949F88")),
       "lacquer_cream":("ceramic",("#DED5C5","#E9E1D3")),
       "charcoal":("ceramic_charcoal",("#3E3C39","#4A4844"))}
 if name not in spec:return None
 base,ramp=spec[name]
 return material_variant(base,"figurine_matte_r14_"+name,ramp=ramp,rough=.78,bump_strength=.12)


def _use(ob,mat):
 if mat is not None:
  for i in range(len(ob.data.materials)):ob.data.materials[i]=mat
 return ob


def _mesh(o,part,verts,faces,mat):
 """Closed smooth mesh (vertices in metres) with normals recomputed outward."""
 import bpy,bmesh
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob)
 attach(ob,o,part)
 for poly in me.polygons:poly.use_smooth=True
 me.materials.append(create(mat))
 return ob


def _rings_to_faces(rings,seg):
 faces=[]
 for a,b in zip(rings,rings[1:]):
  if len(a)==1:faces+=[(a[0],b[(i+1)%seg],b[i]) for i in range(seg)]
  elif len(b)==1:faces+=[(a[i],a[(i+1)%seg],b[0]) for i in range(seg)]
  else:faces+=[(a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]) for i in range(seg)]
 return faces


def _loft(o,part,sections,mat,seg=96,folds=None):
 """Oval-section loft. sections: (z, rx, ry) in cm; rx==0 makes a pole.
 folds(z_cm, theta) -> relative radial offset (vertical fold ridges)."""
 verts=[];rings=[]
 for z,rx,ry in sections:
  if rx<1e-4:
   rings.append([len(verts)]);verts.append((0.0,0.0,z/100));continue
  ring=[]
  for i in range(seg):
   a=2*math.pi*i/seg;f=1+(folds(z,a) if folds else 0)
   ring.append(len(verts));verts.append((rx*f*math.cos(a)/100,ry*f*math.sin(a)/100,z/100))
  rings.append(ring)
 return _mesh(o,part,verts,_rings_to_faces(rings,seg),mat)


def _sweep(o,part,ctrl,radii,mat,seg=24,n=28):
 """Smooth tube along a Catmull-Rom path (cm) with interpolated radii and rounded closed ends."""
 from mathutils import Vector
 C=[Vector(c) for c in ctrl];P=[C[0]*2-C[1]]+C+[C[-1]*2-C[-2]]
 m=len(ctrl)-1;pts=[];rr=[]
 for j in range(n+1):
  u=j/n*m;i=min(int(u),m-1);t=u-i
  p0,p1,p2,p3=P[i],P[i+1],P[i+2],P[i+3]
  pts.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
  rr.append(radii[i]+(radii[i+1]-radii[i])*t)
 tans=[(pts[min(j+1,n)]-pts[max(j-1,0)]).normalized() for j in range(n+1)]
 up=Vector((0,0,1)) if abs(tans[0].z)<.9 else Vector((1,0,0))
 nrm=(up-tans[0]*up.dot(tans[0])).normalized()
 verts=[];rings=[]
 def ring(c,r,nv,tv):
  bv=tv.cross(nv);ids=[]
  for i in range(seg):
   a=2*math.pi*i/seg;v=c+(nv*math.cos(a)+bv*math.sin(a))*r
   ids.append(len(verts));verts.append(tuple(x/100 for x in v))
  return ids
 frames=[]
 for j in range(n+1):
  tv=tans[j];nrm=(nrm-tv*nrm.dot(tv)).normalized();frames.append((pts[j],rr[j],nrm.copy(),tv))
 c,r,nv,tv=frames[0]
 rings.append([len(verts)]);verts.append(tuple(x/100 for x in c-tv*r))
 for q in (.55,.87):rings.append(ring(c-tv*r*math.sqrt(1-q*q),r*q,nv,tv))
 for c,r,nv,tv in frames:rings.append(ring(c,r,nv,tv))
 c,r,nv,tv=frames[-1]
 for q in (.87,.55):rings.append(ring(c+tv*r*math.sqrt(1-q*q),r*q,nv,tv))
 rings.append([len(verts)]);verts.append(tuple(x/100 for x in c+tv*r))
 return _mesh(o,part,verts,_rings_to_faces(rings,seg),mat)


def _ellipsoid(o,part,c,r,mat,matte=None):
 prof=[(math.sin(math.pi*i/16),-math.cos(math.pi*i/16)) for i in range(17)]
 prof[0]=(0,-1.0);prof[-1]=(0,1.0)
 ob=lathe(o,part,prof,mat,32)
 ob.scale=tuple(r);ob.location=tuple(v/100 for v in c)
 return _use(ob,matte)


def _arc(cx,cz,rad,a0,a1,steps=5):
 return [(cx+rad*math.cos(a0+(a1-a0)*i/steps),cz+rad*math.sin(a0+(a1-a0)*i/steps)) for i in range(steps+1)]


def small(p):
 """Round-14 repair (review: wooden-mannequin head / neck / arms with ball joints and a nose-only
 face, glossy hair cap with specular blobs, a glassy halo at the plinth bottom edge, a plain
 cone dress and tiny hands). Now a stylised modern decor sculpture of a standing woman in matte
 stoneware (contemporary Scandinavian style):
 - one smooth oval-section loft body: a hem standing on the plinth, a flared skirt with soft
   vertical fold ridges, waist, chest, sloping shoulders and a natural neck;
 - arms are smooth swept forms pressed into the body as soft relief (no joints), meeting in
   softly modelled clasped hands at the waist;
 - an abstract smooth egg head without facial details and a low bun at the back, in the same
   matte body glaze (no glossy hair cap);
 - a solid opaque turned plinth with tightly rounded edges (no smooth-shading halo); metal_dark
   trim is a matte charcoal stoneware plinth, brass and oak stay brass and oak."""
 o=root("figurine_small")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 body=_matte(b);fm=b if body is None else "ceramic_sage"
 # Solid turned plinth (top at zp): small rounded bottom edge, softer rounded top edge.
 r0=min(w*.43,d*.5);zp=2.9*min(1.0,h/29)
 rb,rt=.12,.35
 prof=[(0,0)]+_arc(r0-rb,rb,rb,-math.pi/2,0,4)+_arc(r0-rt,zp-rt,rt,0,math.pi/2,6)+[(0,zp)]
 pl=lathe(o,"display_plinth",prof,"ceramic_charcoal" if t=="metal_dark" else t,96)
 if t=="metal_dark":_use(pl,_matte("charcoal"))
 # Figure designed 24.55 units tall above the plinth (bun top), scaled to fit h exactly.
 k=(h-zp)/24.55
 def P(x,y,z):return (x*k,y*k,zp+z*k)
 secs=[(-.1,0,0),(-.1,3.2,2.55),(.05,3.38,2.68),(.4,3.42,2.72),(1.0,3.3,2.62),(3.0,3.0,2.36),
       (5.0,2.74,2.15),(7.0,2.5,1.95),(9.0,2.25,1.75),(11.0,2.0,1.55),(12.6,1.8,1.38),(13.5,1.7,1.3),
       (14.3,1.72,1.3),(15.2,1.82,1.36),(16.2,1.98,1.44),(17.2,2.08,1.44),(18.1,2.1,1.36),
       (18.8,1.95,1.24),(19.35,1.55,1.06),(19.75,1.05,.86),(20.05,.8,.72),(20.5,.7,.66),
       (21.2,.67,.64),(21.9,.66,.64),(22.0,0,0)]
 def folds(z,a):
  zz=(z-zp)/k
  amp=0.0 if zz>12.8 else .085*min(1.0,(12.8-zz)/11.0)**1.2
  return amp*((.5+.5*math.cos(9*a+.3))**6-.2256)
 _use(_loft(o,"figure_body",[(zp+z*k,rx*k,ry*k) for z,rx,ry in secs],fm,96,folds),body)
 # Arms as soft relief merged into the sides of the body, meeting at the clasped hands.
 for s in (-1,1):
  tag="left" if s<0 else "right"
  ctrl=[P(s*1.8,0,18.55),P(s*2.12,.05,17.1),P(s*2.02,0,15.4),P(s*1.55,-.85,14.5),P(s*.55,-1.42,14.05)]
  _use(_sweep(o,"arm_"+tag,ctrl,[.46*k,.42*k,.38*k,.36*k,.34*k],fm),body)
 _ellipsoid(o,"clasped_hands",P(0,-1.48,14.05),(.78*k,.42*k,.5*k),fm,body)
 # Abstract smooth head (no facial features) and a low bun, same matte glaze.
 _ellipsoid(o,"head",P(0,.05,22.9),(1.15*k,1.3*k,1.6*k),fm,body)
 _ellipsoid(o,"hair_bun",P(0,1.0,23.85),(.72*k,.68*k,.7*k),fm,body)
 return o

def install(register):
 install_form(register,"figurine","small",small,[15, 12, 29],'Small abstract human standing figurine on plinth with articulated silhouette',role="equipment")
