"""Rectangular slatted laundry hamper: painted solid-wood frame with flush-jointed slats, a linen
liner bag inside with a rolled hem over the rim, and bar handles on the rim ends.

2026-11-18 repair r11: the r10 crate had wide boards with big gaps, slats that alternated over the
corner posts, two wire handles and no liner. Now: four square corner posts, a rim of four
butt-jointed boards on top, nine courses of slim slats per side that all run *between* the posts at
the same heights (identical corner joints), a linen liner (walls, floor and a rolled hem along the
inner rim edge) visible through the gaps, and turned bar handles on standoff posts fixed into the
rim ends. Everything stays inside width x depth x height. Painted bodies use a Form-local satin
lacquer variant (lower roughness, stronger brush relief) so the paint reads as a finish.
"""
from interior_engine.catalog.modeling import root,cube,line
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.lamp import rod
from interior_engine.catalog.items.tableware import material_variant,use_material


def _painted(o,base,key):
    """Swap a lacquer body for a Form-local satin variant on every child that uses it."""
    if not base.startswith("lacquer"):
        return
    mat=material_variant(base,key+"_"+base,rough=.30,bump_strength=.45)
    for ob in o.children:
        if ob.type=="MESH" and any(m and m.name=="Interior/"+base for m in ob.data.materials):
            use_material(ob,mat)


def rect(p):
    o=root("laundry_basket_rect");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"]
    X=w/2-2.6;Y=d/2-.2            # outer half sizes of the frame (handles use the 2.4 cm reserve)
    ps=3.2                        # corner post section
    rim_t=2.4;rim_w=3.4;z_rim1=h-1.4;z_rim0=z_rim1-rim_t
    # corner posts (floor to under the rim)
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"corner_post_%s_%s"%(sx,sy),(ps,ps,z_rim0),(sx*(X-ps/2),sy*(Y-ps/2),z_rim0/2),b,1.2)
    # floor board between the posts, raised 1.5 cm
    cube(o,"solid_floor",(2*X-1.0,2*Y-1.0,1.8),(0,0,2.4),b,1)
    # rim: long boards full width, short boards butt between them
    for s in (-1,1):
        cube(o,"rim_y_"+str(s),(2*X,rim_w,rim_t),(0,s*(Y-rim_w/2),(z_rim0+z_rim1)/2),b,1.2)
        cube(o,"rim_x_"+str(s),(rim_w,2*Y-2*rim_w,rim_t),(s*(X-rim_w/2),0,(z_rim0+z_rim1)/2),b,1.2)
    # slats: same courses on all four sides, each running between the posts (0.2 cm into each)
    st,sh=1.2,3.0
    z0,z1=6.0,z_rim0-3.7
    n=9
    for i in range(n):
        z=z0+i*(z1-z0)/(n-1)
        for s in (-1,1):
            cube(o,"y_slatted_panel_%s_%d"%(s,i),(2*X-2*ps+.4,st,sh),(0,s*(Y-ps/2),z),b,.6)
            cube(o,"x_slatted_panel_%s_%d"%(s,i),(st,2*Y-2*ps+.4,sh),(s*(X-ps/2),0,z),b,.6)
    # linen liner: walls touch the inner face of the rim, floor lies on the floor board
    lt=.5;lx=X-rim_w;ly=Y-rim_w;lz0=3.3
    cube(o,"liner_floor",(2*lx,2*ly,lt),(0,0,lz0+lt/2),"linen_oat",1)
    for s in (-1,1):
        cube(o,"liner_wall_y_"+str(s),(2*lx,lt,z_rim1-lz0),(0,s*(ly-lt/2),(lz0+z_rim1)/2),"linen_oat",1.5)
        cube(o,"liner_wall_x_"+str(s),(lt,2*ly-2*lt,z_rim1-lz0),(s*(lx-lt/2),0,(lz0+z_rim1)/2),"linen_oat",1.5)
    line(o,"liner_rolled_hem",[(-lx,-ly,z_rim1),(lx,-ly,z_rim1),(lx,ly,z_rim1),(-lx,ly,z_rim1),(-lx,-ly,z_rim1)],8,"linen_oat")
    # bar handles on standoff posts fixed into the outer face of the short rim boards
    zh=(z_rim0+z_rim1)/2
    for s in (-1,1):
        xo=s*(X+1.6)
        rod(o,"handle_bar_%d"%s,(xo,-6.5,zh),(xo,6.5,zh),.55,.55,t,20,.3)
        for j,y in enumerate((-5.2,5.2)):
            rod(o,"handle_post_%d_%d"%(s,j),(s*(X-.3),y,zh),(xo,y,zh),.42,.42,t,16,.1)
    _painted(o,b,"laundry_basket_satin_r11")
    return o


def install(register):install_form(register,"laundry_basket","rect",rect,(48,36,56),"Rectangular slatted laundry hamper with linen liner, flush-jointed slats, solid rim and bar handles")
