"""Laundry folding counter with deep worktop, two cubby bays and an open lower shelf."""
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
import math


def counter(p):
 # Round-10 repair: a real laundry folding counter. Lacquered carcass (sides to the floor, recessed
 # plinth, bottom, full-height back, middle shelf, divider running from the shelf to the worktop),
 # a solid oak worktop, two oak fold-down extension leaves hung from the worktop ends on piano
 # hinges with folding support brackets, and two woven pull-out baskets hanging by steel rims on
 # side runners in the upper bays. The open lower shelf stays free for folded linen.
 o=root("folding_station_counter");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
 X=w/2;Y=d/2;zt=h-3                     # worktop underside
 xs=X-3;xi=xs-2;inner=2*xi+.2           # side outer / inner face
 cube(o,"full_worktop",(2*(X-2),d,3),(0,0,h-1.5),"oak",4)
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"side_support_"+n,(2,d-2,zt),(s*(xs-1),0,zt/2),b,1.5)
 cube(o,"recessed_plinth",(inner,d-8,8),(0,2,4),b,.8)
 cube(o,"bottom_shelf",(inner,d-3,2),(0,0,9),b,.8)
 cube(o,"back_panel",(inner,1.2,zt-8),(0,Y-1.6,8+(zt-8)/2),b,.5)
 sy0,sy1=-Y+1.5,Y-2.1;syc=(sy0+sy1)/2
 zm=h*.43
 cube(o,"middle_shelf",(inner,sy1-sy0,2),(0,syc,zm+1),b,.8)
 cube(o,"central_divider",(2,sy1-sy0,zt-zm-2),(0,syc,(zm+2+zt)/2),b,.8)
 # pull-out baskets hanging on steel runners
 zr=zt-15.4                              # runner bottom
 by0,by1=-Y+2.5,Y*.4
 for i,s in enumerate((-1,1)):
  for k,x in enumerate((xi-.55,1.55)):
   cube(o,"basket_runner_%d_%d"%(i,k),(1.2,(Y-2.1)-(-Y+1.0),1.2),(s*x,(-Y+1.0+Y-2.1)/2,zr+.6),t,.3)
  bx=s*(xi+1)/2;bw=xi-6;z0=zm+4;z1=zr+1.6
  pre="laundry_pull_basket_%d"%i
  cube(o,pre,(bw,by1-by0,1.2),(bx,(by0+by1)/2,z0+.6),"jute_rug",.4)
  for sy,yy in (("front",by0+.6),("back",by1-.6)):
   cube(o,pre+"_wall_"+sy,(bw,1.2,z1-z0),(bx,yy,(z0+z1)/2),"jute_rug",.4)
  for sx in (-1,1):
   cube(o,pre+"_wall_side_%d"%sx,(1.2,by1-by0-2.4,z1-z0),(bx+sx*(bw/2-.6),(by0+by1)/2,(z0+z1)/2),"jute_rug",.4)
   cube(o,pre+"_rim_side_%d"%sx,(2.4,by1-by0,1.0),(bx+sx*(bw/2+.3),(by0+by1)/2,zr+1.7),t,.3)
  for sy,yy in (("front",by0),("back",by1)):
   cube(o,pre+"_rim_"+sy,(bw-1.8,1.2,1.0),(bx,yy,zr+1.7),t,.3)
  line(o,pre+"_handle",[(bx-8,by0-.1,z1-6),(bx-8,-Y+.6,z1-6),(bx+8,-Y+.6,z1-6),(bx+8,by0-.1,z1-6)],6,t)
 # fold-down oak leaves on piano hinges, folding support brackets against the side panels
 for s,n in ((-1,"left"),(1,"right")):
  cube(o,"fold_down_leaf_"+n,(2,d-11,40),(s*(X-1),0,zt-.2-20),"oak",1.5)
  hg=cylinder(o,"leaf_piano_hinge_"+n,.7,d-13,(s*(X-1.4),0,zt+.3),t,20,.2);hg.rotation_euler[0]=math.pi/2
  cube(o,"leaf_support_arm_"+n,(1.1,32,2.5),(s*(xs+.5),0,zt-2.5),t,.3)
  line(o,"leaf_support_brace_"+n,[(s*(xs+.5),-14,zt-3),(s*(xs+.5),12,zt-24)],6,t)
 return o
def install(register):install_form(register,"folding_station","counter",counter,(120,61,93),"Laundry folding counter with broad top, separate linen cubbies, basket fronts and open lower shelf")
