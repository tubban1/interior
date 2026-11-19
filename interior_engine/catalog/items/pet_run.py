"""ChatGPT-authored independent geometry pet_run/open.

Round 18 repair: modular powder-coated kennel run with six posts on bolted base plates,
square top/bottom rails, solid round pickets, a framed and braced hinged gate with a
spring-bolt latch, and a tensioned shade canopy over the rear half (open front half).
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line
from interior_engine.catalog.items._night14_contract import install_form

POST=4.0      # square post tube
PLATE=9.0     # base plate footprint (outer edge = bbox edge)
RAIL_L=3.0    # long-side rail tube
RAIL_S=2.8    # short-side rail tube (different so no coplanar faces at corners)
PICKET_MM=7   # picket radius
GAP=9.0       # picket pitch target

def _post(o,name,x,y,h,frame,hw):
    cube(o,name+"_plate",(PLATE,PLATE,.8),(x,y,.4),hw,1.5)
    for k,(dx,dy) in enumerate(((-3,-3),(3,3))):
        cylinder(o,"%s_anchor_%d"%(name,k),.75,.7,(x+dx,y+dy,1.0),hw,12,.6)
    top=h-.6
    cube(o,name,(POST,POST,top-.5),(x,y,(top+.5)/2),frame,3)
    cube(o,name+"_cap",(5.4,5.4,1.2),(x,y,h-.6),hw,3)

def _bay_x(o,name,x0,x1,y,zb,zt,frame,with_bottom=True,with_pickets=True):
    a,b=x0+POST/2-.8,x1-POST/2+.8
    cube(o,name+"_top",(b-a,RAIL_L,RAIL_L),((a+b)/2,y,zt),frame,2.5)
    if with_bottom:
        cube(o,name+"_bottom",(b-a,RAIL_L,RAIL_L),((a+b)/2,y,zb),frame,2.5)
    if with_pickets:
        s,e=x0+POST/2,x1-POST/2;n=max(2,round((e-s)/GAP))
        for i in range(n):
            x=s+(e-s)*(i+.5)/n
            line(o,"%s_picket_%d"%(name,i),[(x,y,zb),(x,y,zt)],PICKET_MM,frame)

def _bay_y(o,name,y0,y1,x,zb,zt,frame):
    a,b=y0+POST/2-.8,y1-POST/2+.8
    cube(o,name+"_top",(RAIL_S,b-a,RAIL_S),(x,(a+b)/2,zt),frame,2.5)
    cube(o,name+"_bottom",(RAIL_S,b-a,RAIL_S),(x,(a+b)/2,zb),frame,2.5)
    s,e=y0+POST/2,y1-POST/2;n=max(2,round((e-s)/GAP))
    for i in range(n):
        y=s+(e-s)*(i+.5)/n
        line(o,"%s_picket_%d"%(name,i),[(x,y,zb),(x,y,zt)],PICKET_MM,frame)

def _gate(o,x0,x1,y,h,frame,hw):
    # Gate leaf hung in the bay between the front mid post (x0) and the front corner post (x1).
    g0,g1=x0+POST/2+2.0,x1-POST/2-2.0      # 2 cm swing clearance each side
    zb,zt=5.0,h-12.0;st=2.5
    hs,ls=g0+st/2,g1-st/2
    cube(o,"gate_hinge_stile",(st,st,zt-zb),(hs,y,(zb+zt)/2),frame,2)
    cube(o,"gate_latch_stile",(st,st,zt-zb),(ls,y,(zb+zt)/2),frame,2)
    for nm,z in (("bottom",zb+1.5),("mid",(zb+zt)/2),("top",zt-1.5)):
        cube(o,"gate_rail_"+nm,(ls-hs,2.2,2.4),((hs+ls)/2,y,z),frame,2)
    pz0,pz1=zb+1.5,zt-1.5
    s,e=hs+st/2,ls-st/2;n=max(2,round((e-s)/GAP))
    for i in range(n):
        x=s+(e-s)*(i+.5)/n
        line(o,"gate_picket_%d"%i,[(x,y,pz0),(x,y,pz1)],6,frame)
    line(o,"gate_diagonal_brace",[(s+1.0,y,pz0+1.0),(e-1.0,y,pz1-1.0)],9,frame)
    # Hinges: barrels bridge the clearance gap, leaves bolted to post and stile.
    for k,z in enumerate((zb+16,zt-16)):
        cylinder(o,"gate_hinge_barrel_%d"%k,1.3,7.0,((x0+POST/2+g0)/2,y-1.6,z),hw,16,.5)
        cube(o,"gate_hinge_leaf_post_%d"%k,(3.0,.6,5.0),(x0+POST/2-1.2,y-2.2,z),hw,.5)
        cube(o,"gate_hinge_leaf_gate_%d"%k,(3.4,.6,5.0),(g0+1.4,y-1.45,z),hw,.5)
    # Spring-bolt latch: body on the stile, keeper on the corner post, bolt spanning the gap.
    zl=h*.62
    cube(o,"gate_latch_body",(7.0,3.0,5.0),(ls-2.5,y-2.5,zl),hw,1.5)
    cube(o,"gate_latch_keeper",(3.0,2.4,6.0),(x1-.5,y-3.0,zl),hw,1)
    line(o,"gate_latch_bolt",[(ls-5.5,y-3.0,zl),(x1+.4,y-3.0,zl)],7,hw)
    line(o,"gate_latch_handle",[(ls-4.0,y-3.0,zl+1.5),(ls-4.0,y-3.0,zl+6.5)],6,hw)
    cylinder(o,"gate_latch_knob",1.0,1.6,(ls-4.0,y-3.0,zl+7.0),hw,16,.4)

def open(p):
    o=root("pet_run_open")
    w,d,h=p["width"],p["depth"],p["height"]
    frame,hw=p["body"],p["trim"]
    xc,yc=w/2-PLATE/2,d/2-PLATE/2
    zb,zt=6.0,h-6.0
    posts=[(sx*xc,sy*yc) for sx in (-1,1) for sy in (-1,1)]+[(0,-yc),(0,yc),(-xc,0),(xc,0)]
    for i,(x,y) in enumerate(posts):
        _post(o,"post_%d"%i,x,y,h,frame,hw)
    # Long sides: rear fully fenced; front has a fixed left bay and a gated right bay.
    _bay_x(o,"rear_left",-xc,0,yc,zb,zt,frame)
    _bay_x(o,"rear_right",0,xc,yc,zb,zt,frame)
    _bay_x(o,"front_left",-xc,0,-yc,zb,zt,frame)
    _bay_x(o,"front_gate_header",0,xc,-yc,zb,zt,frame,with_bottom=False,with_pickets=False)
    _gate(o,0,xc,-yc,h,frame,hw)
    for s,nm in ((-1,"left"),(1,"right")):
        _bay_y(o,nm+"_front",-yc,0,s*xc,zb,zt,frame)
        _bay_y(o,nm+"_rear",0,yc,s*xc,zb,zt,frame)
    # Canopy support bar between the side mid posts, then a shade canvas over the rear half.
    a=-xc+POST/2-.8
    cube(o,"canopy_cross_bar",(2*-a,2.6,2.6),(0,0,zt),frame,2)
    top=zt+RAIL_L/2
    cube(o,"shade_canopy",(2*xc,yc,.8),(0,yc/2,top+.3),"linen_oat",2)
    return o

def install(register):
    install_form(register,"pet_run","open",open,[230, 170, 150],"ChatGPT-authored distinct topology for pet_run/open; geometry is a visual reference, not a safety-certified product",role="equipment")
