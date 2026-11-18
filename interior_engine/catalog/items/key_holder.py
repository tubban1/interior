"""Distinct ChatGPT-authored parametric key_holder/tabletop Form.

2026-11-18 repair r10 (machine gate: 15 faces with opposed normals): every hook polyline ended
with a segment that ran straight back along its previous segment (z .63h -> .67h at the same
x/y), so the curve tube folded onto itself and its cap faces pointed against their corner
normals. The hooks are now smooth J-hooks (Catmull-Rom, never reversing) rooted in the backboard
behind a small rosette. The tray became a real catch-all: a rounded base with a raised front lip
and side cheeks around a felt key pad, and the backboard standing on the base at the rear.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form


def _catmull(pts,per=6):
    P=[pts[0]]+list(pts)+[pts[-1]];out=[]
    for k in range(len(pts)-1):
        p0,p1,p2,p3=P[k],P[k+1],P[k+2],P[k+3]
        for i in range(per):
            t=i/per
            out.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t
                                 +(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in range(3)))
    out.append(tuple(pts[-1]));return out


def tabletop(p):
 # 2026-11-18 repair r12: charcoal wool-felt key pad (clearly not the lacquer), a capped backboard
 # with a top ledge for a phone or sunglasses, a contrasting wood face panel, six larger J-hooks
 # in two staggered rows, and two keys hanging on rings for scale.
 o=root("key_holder_tabletop")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 bh=2.2                                    # base block height
 soft(o,"base_tray",(w,d,bh),(0,0,bh/2),b,.8)
 # backboard stands on the base at the rear edge, capped by the top ledge
 bt=2.4;yb0=d/2-.1-bt                      # front face of the backboard
 cap=1.4
 cube(o,"backboard",(w*.92,bt,h-cap-bh+.2),(0,yb0+bt/2,(bh-.1+h-cap+.1)/2),b,3)
 cube(o,"top_ledge",(w*.96,bt+3.1,cap),(0,yb0+bt/2-1.55,h-cap/2),b,3)
 # contrasting wood face panel on the board front (0.4 cm proud)
 pm="walnut" if b=="oak" else "oak"
 pz0,pz1=bh+1.6,h-cap-1.6
 cube(o,"board_face_panel",(w*.92-2.8,.5,pz1-pz0),(0,yb0-.15,(pz0+pz1)/2),pm,1.5)
 ypf=yb0-.4                                # panel front face
 # catch-all tray: raised front lip and side cheeks around a charcoal felt key pad
 lip=1.3;yl=-d/2+.8
 cube(o,"tray_front_lip",(w*.96,1.2,lip+.1),(0,yl,bh+lip/2-.05),b,2.5)
 for s in (-1,1):
  cube(o,"tray_side_cheek_"+("l" if s<0 else "r"),(1.2,yb0-yl+.2,lip+.1),
       (s*(w*.48-.6),(yb0+yl)/2,bh+lip/2-.05),b,2.5)
 cube(o,"key_tray_felt",(w*.96-2.6,yb0-(yl+.6)+.1,.45),(0,(yb0+yl+.6)/2,bh+.17),"wool_knit_charcoal",1)
 # six J-hooks, two staggered rows, each rooted in the board behind a rosette
 reach=min(5.5,d*.42)
 hooks=[]
 for i in range(6):
  x=-w*.33+i*w*.132;zh=h*(.66 if i%2==0 else .50)
  c=cylinder(o,"hook_rosette_"+str(i),1.1,.5,(x,ypf-.15,zh),t,32,.8);c.rotation_euler[0]=math.pi/2
  pts=[(x,yb0+.8,zh),(x,ypf-reach*.45,zh-.3),(x,ypf-reach*.85,zh-1.0),
       (x,ypf-reach-.1,zh-.45),(x,ypf-reach-.15,zh+.6)]
  line(o,"hook_"+str(i),_catmull(pts),4.5,t);hooks.append((x,zh))
 # two keys on split rings hanging from the bottom of hooks 0 and 4 (upper row)
 for k,i in enumerate((0,4)):
  x,zh=hooks[i];yr=ypf-reach*.8;zc=zh-1.45-1.25
  ring=[(x+1.4*math.sin(math.tau*n/20),yr,zc+1.4*math.cos(math.tau*n/20)) for n in range(20)]
  line(o,"key_ring_%d"%k,ring+[ring[0]],1.5,"stainless")
  bow=cylinder(o,"key_bow_%d"%k,1.1,.3,(x,yr,zc-2.35),"brass",32,.1);bow.rotation_euler[0]=math.pi/2
  cube(o,"key_blade_%d"%k,(.8,.25,3.6),(x,yr,zc-5.0),"brass",.3)
  for n in range(3):
   cube(o,"key_tooth_%d_%d"%(k,n),(.45,.25,.45),(x+.55,yr,zc-4.4-n*.8),"brass",.1)
 return o

def install(register):
 install_form(register,"key_holder","tabletop",tabletop,[29, 13, 25],"Distinct original geometry for key_holder tabletop",role="equipment")
