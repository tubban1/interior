"""Floor magazine rack: two shaped end panels with a raised handle tab, slatted long sides on a
solid base, a low centre divider and a turned carry bar between the tabs.

2026-11-18 repair r11: the r10 handle was a pair of bevelled curve lines that rendered as pointed
spikes piercing the end walls and the floor, the black divider stood proud of the walls, slats
varied in height and the end walls had notched corners. Now each end is ONE extruded panel
(profile: full-depth wall with a centred tab rising to the full height), the carry bar is a turned
rod whose ends are buried 1 cm in the tabs, every slat has the same height and runs from the base
board to a top rail that is flush with the wall tops, and the divider is a lower body-coloured
board between the end walls. Two runners lift the base off the floor. Painted bodies use a
Form-local satin lacquer variant.
"""
from interior_engine.catalog.modeling import root,cube
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items._casework import prism
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items.tableware import material_variant,use_material


def _painted(o,base,key):
    if not base.startswith("lacquer"):
        return
    mat=material_variant(base,key+"_"+base,rough=.30,bump_strength=.45)
    for ob in o.children:
        if ob.type=="MESH" and any(m and m.name=="Interior/"+base for m in ob.data.materials):
            use_material(ob,mat)


def floor(p):
    o=root("magazine_rack_floor")
    w,d,h=p["width"],p["depth"],p["height"]
    b,t=p["body"],p["trim"]
    et=2.0                       # end panel thickness
    zb0,zb1=2.0,4.0              # base board
    Hw=round(h*.62,2)            # wall / side height
    # runners and base board
    for s in (-1,1):
        cube(o,"runner_"+str(s),(3.0,d-2,zb0),(s*(w/2-5),0,zb0/2),t,.8)
    cube(o,"basket_floor",(w,d,zb1-zb0),(0,0,(zb0+zb1)/2),b,1.2)
    # end panels: wall plus centred handle tab in one closed profile (CCW seen from +X)
    prof=[(-d/2,zb1),(d/2,zb1),(d/2,Hw),(4.6,Hw),(3.3,h),(-3.3,h),(-4.6,Hw),(-d/2,Hw)]
    for s in (-1,1):
        x0=s*w/2-(et if s>0 else 0);prism(o,"end_wall_"+str(s),prof,x0,x0+et,b,2.0)
    # carry bar, ends buried in both tabs
    rod(o,"carry_handle",(-(w/2-1.0),0,h-4.2),((w/2-1.0),0,h-4.2),1.3,1.3,t,28,.3)
    # slatted long sides: equal slats from base board to the top rail
    inner=w/2-et
    rail_h=3.0
    n=7
    for s in (-1,1):
        y=s*(d/2-1.0)
        cube(o,"top_rail_"+str(s),(2*inner,2.0,rail_h),(0,y,Hw-rail_h/2),b,1.0)
        for i in range(n):
            x=-inner+(i+1)*2*inner/(n+1)
            cube(o,"slat_%d_%d"%(s,i),(2.4,1.6,Hw-rail_h-zb1),(x,y,(zb1+Hw-rail_h)/2),b,.8)
    # low centre divider between the end walls
    cube(o,"inner_divider",(2*inner,1.4,Hw-6-zb1),(0,0,(zb1+Hw-6)/2),b,1.0)
    _painted(o,b,"magazine_rack_satin_r11")
    return o


def install(register):
    install_form(register,"magazine_rack","floor",floor,[42, 31, 56],"Floor magazine rack with shaped end panels, slatted sides, centre divider and carry bar",role="equipment")
