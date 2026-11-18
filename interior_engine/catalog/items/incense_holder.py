"""Distinct ChatGPT-authored parametric incense_holder/ceramic Form.

2026-11-18 repair r10 (review: stick at ~15-20 deg floating off a cylinder top with no hole, the
cylinder cutting the edge of a black mirror plate, rail grooves ending at the corners, rope-like
oak grain on the stick): the holder is now one glazed ceramic boat tray (a single lofted
rounded-rectangle shell: rounded foot, rolled rim, a real recessed ash well and floor), a small
turned holder boss on the well floor with a real drilled hole, and an incense stick (thin bare
bamboo foot and a thicker dark incense coating) inserted in that hole at a believable 32 deg.
The body slot maps to a ceramic glaze (lacquer -> glazed ceramic); trim is the holder boss.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items.tableware import material_variant

GLAZE={"lacquer_sage":"ceramic_sage","lacquer_cream":"ceramic_bisque","oak":"oak","metal_dark":"ceramic_charcoal"}
TRAY_H,WELL_FLOOR=2.0,.8                   # tray height, ash-well floor height (cm)
ANGLE,STICK_L,COAT_R=32.0,21.0,.17         # stick elevation (deg), length, coated radius


def _rr(hx,hy,rc,z,m=6):
    """Counter-clockwise rounded rectangle loop (cm)."""
    rc=max(.05,min(rc,hx-.02,hy-.02));pts=[]
    for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        ox,oy=sx*(hx-rc),sy*(hy-rc)
        for i in range(m+1):
            a=math.pi/2*(q+i/m)
            pts.append((ox+rc*math.cos(a),oy+rc*math.sin(a),z))
    return pts


def _loft(parent,part,loops,material):
    """Skin consecutive loops (same point count) like lamp.lathe; a 3-tuple is a pole.
    Loops run bottom -> outward -> up -> inward (-> down into a recess) for outward normals.
    Faces lying in one plane z=const are flat shaded, the rest smooth."""
    V=[];R=[]
    for L in loops:
        if isinstance(L,tuple):
            R.append([len(V)]);V.append(tuple(c/100 for c in L))
        else:
            R.append(list(range(len(V),len(V)+len(L))));V+=[tuple(c/100 for c in p) for p in L]
    F=[]
    for a,b in zip(R,R[1:]):
        n=max(len(a),len(b))
        if len(a)==1:F+=[(a[0],b[(k+1)%n],b[k]) for k in range(n)]
        elif len(b)==1:F+=[(a[k],a[(k+1)%n],b[0]) for k in range(n)]
        else:F+=[(a[k],a[(k+1)%n],b[(k+1)%n],b[k]) for k in range(n)]
    me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
    for poly in me.polygons:
        zs=[me.vertices[i].co.z for i in poly.vertices]
        poly.use_smooth=(max(zs)-min(zs))>1e-7
    me.materials.append(create(material))
    return ob


def _stick_geometry(w):
    """Hole mouth, unit direction and the two stick segments (shared with install's bbox)."""
    bx=w/2-3.2;btop=WELL_FLOOR+1.5
    a=math.radians(ANGLE);u=(-math.cos(a),0.0,math.sin(a))
    s=(bx-.5*u[0],0.0,btop-.5*u[2])
    def at(t):return tuple(s[i]+t*u[i] for i in range(3))
    return bx,btop,u,s,at


def ceramic(p):
 o=root("incense_holder_ceramic")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 glaze=GLAZE.get(b,"ceramic_sage")
 hx,hy=w/2,d/2;rc=min(3.0,hy*.5);H,F=TRAY_H,WELL_FLOOR;rim=.9
 # one glazed shell: foot chamfer, wall, rolled rim, recessed ash well and floor
 _loft(o,"ceramic_boat_tray",[
   (0.0,0.0,0.0),_rr(hx-1.0,hy-1.0,rc-1.0,0.0),_rr(hx-.35,hy-.35,rc-.35,.2),
   _rr(hx,hy,rc,.75),_rr(hx,hy,rc,H-.45),_rr(hx-.2,hy-.2,rc-.2,H-.1),
   _rr(hx-.5,hy-.5,rc-.5,H),_rr(hx-rim+.15,hy-rim+.15,rc-rim+.15,H-.08),
   _rr(hx-rim,hy-rim,rc-rim,H-.4),_rr(hx-rim-.15,hy-rim-.15,rc-rim-.2,F+.12),
   _rr(hx-rim-.5,hy-rim-.5,rc-rim-.5,F),(0.0,0.0,F)],glaze)
 # turned holder boss with a real drilled hole, standing on the well floor
 bx,btop,u,s,at=_stick_geometry(w)
 boss=lathe(o,"incense_holder_boss",[(0,F-.1),(1.05,F-.1),(1.0,F+.5),(.8,btop-.2),(.55,btop),
                                     (.3,btop),(.3,btop-.9),(0,btop-.9)],t,40)
 boss.location=(bx/100,0,0)
 # incense stick: bare bamboo foot in the hole, dark coated upper part
 material_variant("oak","incense_bamboo_r10",ramp=("#BE9B6C","#C9A77A"),rough=.7)
 material_variant("terracotta","incense_coating_r10",ramp=("#4E3527","#5A3E2D"),rough=.85)
 line(o,"incense_stick_bamboo",[at(0.0),at(6.0)],1.0,"incense_bamboo_r10")
 line(o,"incense_stick_coating",[at(5.6),at(STICK_L*h/8.0)],COAT_R*10,"incense_coating_r10")
 return o


def _register_with_bbox(register):
    """The inserted stick rises above the tray: report the default-parameter bbox it really has."""
    def reg(family,form,fn,params,md,rules,**kw):
        _,_,u,_,at=_stick_geometry(28)
        top=round(at(STICK_L)[2]+COAT_R*abs(u[0]),3)   # rim of the flat end cap
        md=dict(md);md["bbox_cm"]={"min":[-14.0,-6.0,0],"max":[14.0,6.0,top],"size":[28.0,12.0,top]}
        return register(family,form,fn,params,md,rules,**kw)
    return reg


def install(register):
 install_form(_register_with_bbox(register),"incense_holder","ceramic",ceramic,[28, 12, 8],"Distinct original geometry for incense_holder ceramic",role="equipment")
