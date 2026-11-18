"""Foldable ironing board with tapered padded top and crossed collapsible legs.

2026-11-18 repair r10 (review: four loose crossed rods ending at different heights, sage cube
feet, no bracing or hinge, narrow unstable frame, a flat iron-rest sheet with stray rods and a
plain rectangular pad): rebuilt like a real board.
- Top: a perforated steel deck (pressed, with an underside hole pattern) under a padded cover,
  both with the true outline: square end with rounded corners, straight sides, elliptic pointed
  nose on +X; the cover has a contrasting edge piping all round.
- Legs: two closed tubular scissor frames (each a filleted loop: hinge axle on top, two rails,
  floor bar at the bottom), one nested inside the other, crossing at a riveted pivot on both
  sides; each frame has a cross brace. The fixed frame hangs from hinge brackets, the other
  runs in two slide tracks under the deck. Each floor bar has two rubber foot sleeves, so all
  four contacts are identical and on the floor. The floor bars are as wide as the board.
- Iron rest at the square end: a closed wire loop welded under the deck with three cross
  wires and two silicone pads, nothing protruding.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items._night14_contract import install_form


def _outline(w,d,x0,xn,n_nose=18):
    """Board outline (CCW) with outward normals: square end at x0, nose tip at xn."""
    hw=d/2;rc=4.0;x1=x0+(xn-x0)*.52;a=xn-x1
    pts=[]
    for i in range(n_nose+1):                       # upper nose quarter-ellipse, tip -> side
        th=math.pi/2*i/n_nose;pts.append((x1+a*math.cos(th),hw*math.sin(th)))
    for f in (.33,.66):pts.append((x1+(x0+rc-x1)*f,hw))
    for i in range(7):                               # rear upper corner
        th=math.pi/2+math.pi/2*i/6;pts.append((x0+rc+rc*math.cos(th),hw-rc+rc*math.sin(th)))
    pts.append((x0,0.0))
    for i in range(7):                               # rear lower corner
        th=math.pi+math.pi/2*i/6;pts.append((x0+rc+rc*math.cos(th),-hw+rc+rc*math.sin(th)))
    for f in (.34,.67):pts.append((x0+rc+(x1-x0-rc)*f,-hw))
    for i in range(n_nose):                          # lower nose quarter, side -> before tip
        th=-math.pi/2+math.pi/2*i/n_nose;pts.append((x1+a*math.cos(th),hw*math.sin(th)))
    nrm=[]
    n=len(pts)
    for k in range(n):
        ax,ay=pts[k-1];bx,by=pts[(k+1)%n]
        tx,ty=bx-ax,by-ay;L=math.hypot(tx,ty)
        nrm.append((ty/L,-tx/L))
    return pts,nrm


def _ring(outl,inset,z):
    pts,nrm=outl
    return [(x-nx*inset,y-ny*inset,z) for (x,y),(nx,ny) in zip(pts,nrm)]


def _loft(parent,part,loops,material):
    """Skin loops (same point count); a 3-tuple is a pole. Flat faces at one z are flat shaded."""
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


def _fillet(pts,R,closed=False,seg=6):
    """Round every interior corner of a polyline with a quadratic Bezier of leg length R."""
    P=list(pts);n=len(P);out=[]
    idx=range(n) if closed else range(1,n-1)
    if not closed:out.append(P[0])
    for i in idx:
        a,b,c=P[i-1],P[i],P[(i+1)%n]
        la=math.dist(a,b);lc=math.dist(b,c);r=min(R,la*.45,lc*.45)
        s=tuple(b[k]+(a[k]-b[k])*r/la for k in range(3));e=tuple(b[k]+(c[k]-b[k])*r/lc for k in range(3))
        for j in range(seg+1):
            t=j/seg
            out.append(tuple((1-t)**2*s[k]+2*(1-t)*t*b[k]+t*t*e[k] for k in range(3)))
    if closed:out.append(out[0])
    else:out.append(P[-1])
    return out


def _prism_discs(parent,part,centers,r,z0,z1,material,n=8):
    """Many small closed octagonal prisms merged into one mesh (deck perforations)."""
    V=[];F=[]
    for cx,cy in centers:
        b=len(V)
        for z in (z0,z1):
            for k in range(n):
                a=2*math.pi*k/n;V.append(((cx+r*math.cos(a))/100,(cy+r*math.sin(a))/100,z/100))
        F.append(tuple(b+k for k in reversed(range(n))))
        F.append(tuple(b+n+k for k in range(n)))
        F+=[(b+k,b+(k+1)%n,b+n+(k+1)%n,b+n+k) for k in range(n)]
    me=bpy.data.meshes.new(part);me.from_pydata(V,[],F);me.update()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,parent,part)
    me.materials.append(create(material))
    return ob


def foldable(p):
 o=root("ironing_board_foldable");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 X0,XN=-w/2+20.0,w/2                    # square end / nose tip of the board
 outl=_outline(w,d,X0,XN)
 hw=d/2
 # --- top: perforated steel deck under a padded cover with edge piping
 zd0,zd1=h-2.8,h-1.9                    # deck slab
 _loft(o,"perforated_steel_deck",[(0.0,0.0,zd0),_ring(outl,1.3,zd0),_ring(outl,1.0,zd0+.2),
       _ring(outl,1.0,zd1-.15),_ring(outl,1.2,zd1),(0.0,0.0,zd1)],"metal_light")
 holes=[]
 x=X0+4.0
 while x<XN-9.0:
  hwx=hw if x<=X0+(XN-X0)*.52 else hw*math.sqrt(max(0.0,1-((x-(X0+(XN-X0)*.52))/((XN-X0)*.48))**2))
  y=-(hw-4.0)
  while y<=hw-4.0+1e-6:
   if abs(y)<hwx-4.0:holes.append((x,y))
   y+=2.6
  x+=2.6
 _prism_discs(o,"deck_perforations",holes,.32,zd0-.08,zd0+.06,"rubber_black")
 zc0=zd1-.1
 _loft(o,"padded_cover",[(0.0,0.0,zc0),_ring(outl,1.6,zc0),_ring(outl,.6,zc0+.25),_ring(outl,.12,zc0+.6),
       _ring(outl,0.0,zc0+1.0),_ring(outl,.15,h-.4),_ring(outl,.6,h-.1),_ring(outl,1.4,h),(0.0,0.0,h)],"linen_oat")
 pip=_ring(outl,.35,zc0+.95);pip.append(pip[0])
 line(o,"cover_edge_piping",pip,3.5,b)
 # --- leg frames: closed filleted loops, frame B nested inside frame A
 tr=11                                   # tube radius (mm)
 zt,zf=zd0-2.2,1.6                       # hinge axle height, floor bar height
 xt,xf=26.0,36.0
 def frame(name,xtop,xfoot,yt,yb):
  pts=[(xtop,-yt,zt),(xfoot,-yb,zf),(xfoot,yb,zf),(xtop,yt,zt)]
  line(o,name,_fillet(pts,3.0,closed=True),tr,t)
 ya_t,ya_b=11.5,hw-1.5                   # outer frame A: slides, foot at -X
 yb_t,yb_b=9.0,hw-4.0                    # inner frame B: hinged, foot at +X
 frame("leg_frame_sliding",xt,-xf,ya_t,ya_b)
 frame("leg_frame_hinged",-xt,xf,yb_t,yb_b)
 s=xt/(xt+xf)                            # common parameter where the rails cross (x = 0)
 zx=zt+(zf-zt)*s
 for sg in (-1,1):
  ya=ya_t+(ya_b-ya_t)*s;yb=yb_t+(yb_b-yb_t)*s
  c=cylinder(o,"scissor_pivot_rivet_"+("l" if sg<0 else "r"),.8,(ya-yb)+2.0,(0,sg*(ya+yb)/2,zx),"metal_light",20,1.5)
  c.rotation_euler[0]=math.pi/2
 # cross braces at 20 cm on both frames
 zb=20.0;sb=(zt-zb)/(zt-zf)
 for name,xtop,xfoot,yt,yb in (("sliding",xt,-xf,ya_t,ya_b),("hinged",-xt,xf,yb_t,yb_b)):
  xx=xtop+(xfoot-xtop)*sb;yy=yt+(yb-yt)*sb
  line(o,"cross_brace_"+name,[(xx,-yy,zb),(xx,yy,zb)],8,t)
 # rubber foot sleeves on both floor bars (identical, on the floor)
 for name,xx,yy in (("sliding",-xf,ya_b-6.0),("hinged",xf,yb_b-6.0)):
  for sg in (-1,1):
   c=cylinder(o,"rubber_foot_%s_%s"%(name,"l" if sg<0 else "r"),1.6,5.0,(xx,sg*yy,zf),"rubber_black",24,3)
   c.rotation_euler[0]=math.pi/2
 # hinge brackets (fixed frame) and slide tracks (sliding frame) under the deck
 for sg in (-1,1):
  cube(o,"hinge_bracket_"+("l" if sg<0 else "r"),(4.0,1.6,zd0-zt+1.6),(-xt,sg*yb_t,(zt-1.4+zd0+.2)/2),t,2)
  cube(o,"slide_track_"+("l" if sg<0 else "r"),(24.0,2.4,zd0-zt+1.4),(xt,sg*ya_t,(zt-1.2+zd0+.2)/2),t,2)
 # --- iron rest at the square end: welded wire loop, cross wires, silicone pads
 zr=zd0-.2;rx0,rx1,ry=-w/2+.5,X0+7.0,11.0
 loop=_fillet([(rx0,-ry,zr),(rx1,-ry,zr),(rx1,ry,zr),(rx0,ry,zr)],3.0,closed=True)
 line(o,"iron_rest_wire_loop",loop,5,t)
 for j,xx in enumerate((rx0+4.0,rx0+10.0,rx0+16.0)):
  line(o,"iron_rest_cross_wire_%d"%j,[(xx,-ry,zr),(xx,ry,zr)],4,t)
 for j,xx in enumerate((rx0+4.0,rx0+16.0)):
  cube(o,"iron_rest_silicone_pad_%d"%j,(2.6,ry*1.6,.7),(xx,0,zr+.55),"rubber_black",2)
 return o
def install(register):install_form(register,"ironing_board","foldable",foldable,(123,39,89),"Padded ironing surface, ventilated iron rest, crossed collapsing support legs and nonslip feet",role="equipment")
