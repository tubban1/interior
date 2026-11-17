"""Free-standing multi-tier cat tree: carpeted base, three sisal-wrapped posts carrying a wide
first tier with an arched-door hideout, two more posts to a second tier, and a centre post into a
round bolster bed. Every tier is carried by posts that run 4-5 mm into the boards."""
import math
from interior_engine.catalog.modeling import root,cube,soft,line
from interior_engine.catalog.items.lamp import lathe,_round,tube
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items._night14_contract import install_form

CARPET={"lacquer_sage":"wool_rug_sage","lacquer_cream":"wool_rug","oak":"wool_rug_clay","metal_dark":"wool_rug_charcoal"}
PR=4.6   # post radius over the rope (cm)

def _sisal_post(o,part,x,y,z0,z1):
 """Post wound with sisal rope: one turned body whose section is a stack of 11 mm rope coils."""
 n=max(2,int(round((z1-z0)/1.1)));pitch=(z1-z0)/n
 prof=[(0,z0),(PR-.4,z0)]
 for i in range(n):
  zc=z0+i*pitch
  prof+=[(PR-.12,zc+pitch*.25),(PR,zc+pitch*.5),(PR-.12,zc+pitch*.75),(PR-.4,zc+pitch)]
 prof.append((0,z1))
 ob=lathe(o,part,prof,"jute_rug",20)
 ob.location=(x/100,y/100,0)
 return ob

def _arch_points(cx,z0,a,zs,n=14):
 """Door outline (x,z) from the left jamb foot over the arch to the right jamb foot."""
 return [(cx-a,z0)]+[(cx+a*math.cos(math.pi-math.pi*k/n),z0+zs+a*math.sin(math.pi*k/n)) for k in range(n+1)]+[(cx+a,z0)]

def _arch_front(o,part,cx,y0,y1,z0,wd,ht,a,zs,mat):
 """Front board wd x ht (y0 = outer face, towards -Y) with a real arched doorway cut to the floor."""
 P=[(cx-wd/2,z0)]+_arch_points(cx,z0,a,zs)+[(cx+wd/2,z0),(cx+wd/2,z0+ht),(cx-wd/2,z0+ht)]
 n=len(P)
 V=[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P]
 F=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
 F+=[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
 return mesh_object(o,part,V,F,[mat],smooth=False)

def multi_level(p):
 o=root("cat_tree_multi_level")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 c=CARPET.get(b,"wool_rug")
 # base
 cube(o,"weighted_footplate",(w*.9,d*.86,4),(0,0,2),c,6)
 # tier 1 on three posts (triangle around the centre of the base)
 z1=h*.30;z1t=z1+4
 for i,(x,y) in enumerate(((-w*.28,d*.23),(w*.28,d*.23),(0,-d*.25))):
  _sisal_post(o,"sisal_support_%d"%i,x,y,3.6,z1+.4)
 cube(o,"carpet_perch_0",(w*.8,d*.75,4),(0,0,z1+2),c,6)
 # hideout: carpeted box with an arched doorway, standing on tier 1; its roof is a perch
 cw,cd,chh=w*.48,d*.48,h*.2;cx,cy=-w*.13,d*.05;pt=1.6;zb=z1t-.2
 yf=cy-cd/2
 a=min(9.0,cw*.3);zs=min(11.0,chh*.4)
 _arch_front(o,"top_cat_hideout",cx,yf,yf+pt,zb,cw,chh,a,zs,c)
 cube(o,"hideout_back",(cw,pt,chh),(cx,cy+cd/2-pt/2,zb+chh/2),c,3)
 for s in (-1,1):
  cube(o,"hideout_side_%d"%s,(pt,cd-2*pt+.4,chh),(cx+s*(cw/2-pt/2-.1),cy,zb+chh/2),c,3)
 zr=zb+chh
 cube(o,"hideout_roof_perch",(cw+4,cd+4,3.2),(cx,cy,zr-.2+1.6),c,6)
 soft(o,"hideout_cushion",(cw-2*pt-3,cd-2*pt-3,3),(cx,cy,z1t+1.3),"linen_oat",1.3)
 tube(o,"hideout_entrance_trim",[(x,yf-.15,z+(.3 if k in (0,16) else 0)) for k,(x,z) in enumerate(_arch_points(cx,zb,a,zs))],5.5,t)
 # tier 2 on one post from tier 1 and one from the hideout roof
 z2=h*.675;z2t=z2+4;py=d*.13
 _sisal_post(o,"sisal_support_3",w*.28,py,z1t-.4,z2+.4)
 _sisal_post(o,"sisal_support_4",-w*.2,py,zr+3.0-.4,z2+.4)
 cube(o,"carpet_perch_1",(w*.78,d*.5,4),(0,py,z2+2),c,6)
 # top: centre post into a round bolster bed
 zbed=h-8.5;R=w*.25
 _sisal_post(o,"sisal_support_5",0,py,z2t-.4,zbed+.6)
 prof=_round([(0,0),(R-1.5,0),(R,1.2),(R+.6,5),(R-.6,8),(R-3.2,8.5),(R-5.2,7),(R-6.2,4.2),(0,3.6)],.8)
 bed=lathe(o,"carpet_perch_2",prof,c,48)
 bed.location=(0,py/100,zbed/100)
 # hanging toy under tier 2
 tx,ty=w*.3,-d*.02
 line(o,"toy_cord",[(tx,ty,z2+.3),(tx,ty,z2-15)],1.2,t)
 ball=lathe(o,"toy_pompom",[(2.4*math.sin(math.pi*k/12),-2.4*math.cos(math.pi*k/12)) for k in range(13)],"fabric_clay",24)
 ball.location=(tx/100,ty/100,(z2-16.8)/100)
 return o

def install(register):
 install_form(register,"cat_tree","multi_level",multi_level,[75, 75, 160],'Free-standing multi-tier cat climbing tower with scratching columns and perches',role="equipment")
