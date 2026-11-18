"""Desktop letter sorter: sloped side ends, back board, low labelled front wall and sloped dividers."""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic,prism
def tabletop(p):
 # 2026-11-18 repair r11: a classic desk letter sorter. Sloped side ends (low at the front, full
 # height at the back), a continuous back board flush with the side tops (no corner cut-outs), a
 # real low front wall carrying the label plates, and sloped dividers that stand on the base
 # between the front wall and the back board, so the pockets open toward the user. The staggered
 # cross ledges that poked through the dividers are gone.
 o=root("mail_sorter_tabletop");w=p["width"];d=p["depth"];h=p["height"];n=p["slots"];m=p["wood"]
 st=2.3;bt=1.8;bk=1.6;fw=1.6;fs=.3          # side, base, back, front wall thickness; front set-back
 zf=max(8.0,h*.30)                          # side height at the front edge
 zfw=zf-1.7                                 # front wall top
 xi=w/2-st                                  # inner half width
 cube(o,"base_plank",(2*xi,d,bt),(0,0,bt/2),m,1.0)
 cube(o,"back_board",(2*xi,bk,h-bt),(0,d/2-bk/2,(h+bt)/2),m,1.2)
 cube(o,"front_wall",(2*xi,fw,zfw-bt),(0,-d/2+fs+fw/2,(zfw+bt)/2),m,1.0)
 side=[(-d/2,0),(d/2,0),(d/2,h),(d/2-2.6,h),(-d/2,zf)]
 for name,s in (("left",-1),("right",1)):
  x0=-w/2 if s<0 else w/2-st
  prism(o,"side_end_"+name,side,x0,x0+st,m,1.5)
 y0,y1=-d/2+fs+fw,d/2-bk
 zt0,zt1=zfw+2.5,h-3.0
 div=[(y0,bt),(y1,bt),(y1,zt1),(y0,zt0)]
 for i in range(1,n):
  x=-xi+2*xi*i/n
  prism(o,"letter_divider_%02d"%i,div,x-.5,x+.5,p["dividers"],1.2)
 for j in range(n):
  x=-xi+2*xi*(j+.5)/n
  cube(o,"label_strip_%02d"%j,(2*xi/n-2.4,.3,1.6),(x,-d/2+.15,bt+(zfw-bt)*.55),p["labels"],.3)
 set_dynamic(o,component_rules={"fixed_parts":["base_plank","back_board","front_wall","side_end_left","side_end_right"],"repeat_modules":["letter_divider_%02d"%i for i in range(1,n)],"material_slots":{"wood":"wood","dividers":"wood_or_lacquer","label":"colour_proxy"}})
 return o
def install(register):
 p={"width":number("width",40,30,60,"Desktop organizer span"),"depth":number("depth",24,20,35,"Tray outside depth"),"height":number("height",27,22,37,"Rear vertical organizer height"),"slots":{"type":"integer","default":5,"minimum":3,"maximum":7,"description":"Actual file-pocket count","unit":"count"},"wood":choice("oak",("oak","walnut","lacquer_cream"),"Frame wood"),"dividers":choice("lacquer_sage",("lacquer_sage","oak","walnut"),"Inner separator finish"),"labels":choice("brass",("brass","metal_dark","lacquer_cream"),"Blank label plates")}
 md={"bbox_cm":{"min":[-20,-12,0],"max":[20,12,27],"size":[40,24,27]},"mount":"surface","role":"storage","clearance_cm":{"front":25,"side":5},"support_surfaces":[],"description":"Desktop letter sorter with sloped side ends, five open pockets between sloped dividers, a low front wall with blank label plates and a full back board."}
 register("mail_sorter","tabletop",tabletop,p,md,[{"relation":"on","description":"Place on flat desk or shelf; keep paper slots accessible."}],catalog_label_params=["width","slots","wood"])
