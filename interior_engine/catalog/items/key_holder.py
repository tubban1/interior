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
 o=root("key_holder_tabletop")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 bh=2.2                                    # base block height
 soft(o,"base_tray",(w,d,bh),(0,0,bh/2),b,.8)
 # backboard stands on the base at the rear edge
 bt=2.4;yb0=d/2-.1-bt                      # front face of the backboard
 cube(o,"backboard",(w*.92,bt,h-bh+.1),(0,yb0+bt/2,(bh-.1+h)/2),b,3)
 # catch-all tray: raised front lip and side cheeks around a felt key pad
 lip=1.3;yl=-d/2+.8
 cube(o,"tray_front_lip",(w*.96,1.2,lip+.1),(0,yl,bh+lip/2-.05),b,2.5)
 for s in (-1,1):
  cube(o,"tray_side_cheek_"+("l" if s<0 else "r"),(1.2,yb0-yl+.2,lip+.1),
       (s*(w*.48-.6),(yb0+yl)/2,bh+lip/2-.05),b,2.5)
 cube(o,"key_tray_felt",(w*.96-2.6,yb0-(yl+.6)+.1,.45),(0,(yb0+yl+.6)/2,bh+.17),"felt_sage",1)
 # five J-hooks rooted in the backboard behind a rosette
 zh=h*.70;reach=min(4.0,d*.32)
 for i in range(5):
  x=-w*.33+i*w*.165
  c=cylinder(o,"hook_rosette_"+str(i),.75,.4,(x,yb0-.1,zh),t,24,.6);c.rotation_euler[0]=math.pi/2
  pts=[(x,yb0+.8,zh),(x,yb0-reach*.45,zh-.25),(x,yb0-reach*.85,zh-.8),
       (x,yb0-reach-.1,zh-.35),(x,yb0-reach-.15,zh+.5)]
  line(o,"hook_"+str(i),_catmull(pts),3,t)
 return o

def install(register):
 install_form(register,"key_holder","tabletop",tabletop,[29, 13, 25],"Distinct original geometry for key_holder tabletop",role="equipment")
