"""S0/S1 slot 65 brush_storage/cart; authored parametric Form with actual functional topology.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_64_73.brush_storage). Three-tier rolling cleaning cart: four corner posts on
swivel casters, three lipped trays, a push handle bar welded between the two taller left
posts (not floating), and readable brushes (wooden blocks on dense bristle tufts, a
dustpan with its hand brush) plus folded cloths. Everything stays inside the declared
width/depth/height; nothing rises above the handle.
"""
import math
import bpy,bmesh
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.registry import number,choice

# Same choices as the former shared builder (_win_batch_64_73.FINS); kept identical.
FINS=("lacquer_cream","lacquer_sage","metal_dark","stainless","oak","walnut","ceramic_charcoal")

def _tufts(o,part,centres,r,height,mat,sides=6):
    """Many bristle tufts (short prisms standing on z) merged into one mesh."""
    verts=[];faces=[]
    for cx,cy,z0 in centres:
        b=len(verts)
        for z in (z0,z0+height):
            for i in range(sides):
                a=i*math.tau/sides
                verts.append(((cx+r*math.cos(a))/100,(cy+r*math.sin(a))/100,z/100))
        faces.append(tuple(range(b+sides-1,b-1,-1)))
        faces.append(tuple(range(b+sides,b+2*sides)))
        for i in range(sides):
            j=(i+1)%sides
            faces.append((b+i,b+j,b+sides+j,b+sides+i))
    me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    me.materials.append(create(mat))
    return ob

def _grid(x0,x1,y0,y1,nx,ny,z):
    out=[]
    for i in range(nx):
        for j in range(ny):
            out.append((x0+(x1-x0)*(i+.5)/nx+(.18 if j%2 else 0),y0+(y1-y0)*(j+.5)/ny,z))
    return out

def _scrub_brush(o,name,cx,cy,z,length,width,block_mat,bristle):
    """Hand scrub brush lying bristles-down on a tray: visible tuft field under a wood block."""
    th=1.6
    _tufts(o,name+"_bristles",_grid(cx-length/2+.7,cx+length/2-.7,cy-width/2+.6,cy+width/2-.6,
           max(4,int(length/1.1)),max(2,int(width/1.1)),z),.36,2.0,bristle)
    cube(o,name+"_block",(length,width,th),(cx,cy,z+2.0+th/2),block_mat,bevel_mm=4)
    return z+2.0+th

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("brush_storage_cart")
    wood="oak" if m!="oak" else "walnut"
    post=2.5
    px,py=w/2-post/2,d/2-post/2
    cz=8.0                                       # caster top / post bottom
    tray_z=(cz+6.0,cz+6.0+(h-cz-14.0)*.48,h-14.0)  # tray panel tops
    tray_t=1.2;lip=4.0
    # ---- Corner posts: right pair ends at the top tray lip, left pair carries the handle ----
    for sx in (-1,1):
        for sy in (-1,1):
            top=h-1.2 if sx<0 else tray_z[2]+lip
            cube(o,"post_%s_%s"%(sx,sy),(post,post,top-cz),(sx*px,sy*py,cz+(top-cz)/2),m,bevel_mm=1.2)
            # Swivel caster: top plate, fork, wheel (axle along x), inset so it stays in plan.
            wx,wy=sx*(px-.6),sy*(py-2.3)
            cube(o,"caster_plate_%s_%s"%(sx,sy),(post,post+2.3,.6),(sx*px,sy*(py-1.15),cz-.3),"metal_dark",bevel_mm=.5)
            for fx in (-1,1):
                cube(o,"caster_fork_%s_%s_%s"%(sx,sy,fx),(.4,2.0,4.0),(wx+fx*1.3,wy,cz-2.6),"metal_dark",bevel_mm=.3)
            wh=cylinder(o,"caster_wheel_%s_%s"%(sx,sy),3.4,2.0,(wx,wy,3.4),"rubber_black",vertices=32,bevel_mm=3)
            wh.rotation_euler[1]=math.pi/2
            ax=cylinder(o,"caster_axle_%s_%s"%(sx,sy),.45,3.0,(wx,wy,3.4),"stainless",vertices=16,bevel_mm=.2)
            ax.rotation_euler[1]=math.pi/2
    # Push handle: one bar welded between the two left posts (along depth).
    hz=h-1.2
    line(o,"push_handle",[(-px,-py,hz),(-px,py,hz)],12,"stainless")
    for sy in (-1,1):
        cylinder(o,"handle_collar_%s"%sy,1.3,2.0,(-px,sy*py,hz),"stainless",vertices=24,bevel_mm=.5)
    # ---- Three lipped trays welded to the posts ----
    for i,z in enumerate(tray_z):
        cube(o,"tray_panel_%d"%i,(w-.6,d-.6,tray_t),(0,0,z-tray_t/2),wood if i==2 else m,bevel_mm=1.0)
        for sy in (-1,1):
            cube(o,"tray_lip_%d_y%s"%(i,sy),(w-2*post,.8,lip),(0,sy*(py+.45),z+lip/2-.2),m,bevel_mm=.4)
        for sx in (-1,1):
            cube(o,"tray_lip_%d_x%s"%(i,sx),(.8,d-2*post,lip),(sx*(px+.45),0,z+lip/2-.2),m,bevel_mm=.4)
    # ---- Contents ----
    bristle="jute_rug"
    zt=tray_z[2]
    _scrub_brush(o,"scrub_brush_large",-w*.17,-d*.18,zt,min(16.0,w*.38),6.0,wood,bristle)
    _scrub_brush(o,"scrub_brush_small",-w*.20,d*.20,zt,min(11.0,w*.27),4.6,"lacquer_sage",bristle)
    # Dish brush lying flat, tufts up: round head + wooden handle running toward the rear.
    hx,hy=w*.30,-d*.10
    cylinder(o,"dish_brush_head",2.4,2.0,(hx,hy,zt+1.0),wood,vertices=32,bevel_mm=3)
    _tufts(o,"dish_brush_tufts",[(hx+1.2*math.cos(a),hy+1.2*math.sin(a),zt+2.0) for a in [k*math.tau/8 for k in range(8)]]+[(hx,hy,zt+2.0)],.42,1.8,bristle)
    line(o,"dish_brush_handle",[(hx,hy+2.2,zt+1.0),(hx-1.5,min(py-1.5,hy+14.0),zt+1.6)],8,wood)
    # Middle tray: dustpan with its hand brush resting in it.
    zm=tray_z[1];dw=min(22.0,w*.5);dd=min(16.0,d*.48)
    dx,dy=-w*.08,0.0
    cube(o,"dustpan_floor",(dw,dd,.4),(dx,dy,zm+.2),"lacquer_sage",bevel_mm=.5)
    cube(o,"dustpan_back",(dw,.4,4.5),(dx,dy+dd/2-.2,zm+2.25),"lacquer_sage",bevel_mm=.5)
    for sx in (-1,1):
        cube(o,"dustpan_side_%s"%sx,(.4,dd,3.0),(dx+sx*(dw/2-.2),dy,zm+1.5),"lacquer_sage",bevel_mm=.4)
    line(o,"dustpan_handle",[(dx,dy+dd/2,zm+3.6),(dx,min(py-1.0,dy+dd/2+5.0),zm+3.6)],6,"lacquer_sage")
    _scrub_brush(o,"hand_brush",dx,dy-1.0,zm+.4,dw-4.0,4.0,wood,bristle)
    # Bottom tray: folded cleaning cloths.
    zb=tray_z[0]
    for k,(mat,dz) in enumerate((("linen_oat",0),("sofa_fabric",2.2),("linen_oat",4.4))):
        soft(o,"folded_cloth_%d"%k,(min(20.0,w*.46),min(15.0,d*.42),2.1),(-w*.12+k*.6,-d*.05,zb+1.05+dz),mat,round_cm=.8)
    set_dynamic(o,support_surfaces=[{"name":"top","kind":"shelf","surface_height_cm":round(tray_z[2],2),
        "size_cm":[round(w,2),round(d,2)],"center_cm":[0,0,round(tray_z[2],2)],"max_load_kg":12}],
        component_rules={"tiers":3,"casters":4,"push_handle":"welded between left posts",
                         "contents":["scrub_brush_large","scrub_brush_small","dish_brush","dustpan","hand_brush","folded_cloths"],
                         "material_slots":{"cart":m,"top_tray":wood,"bristles":bristle}})
    return o

def install(register):
    w,d,h,material=44,35,88,"metal_dark"
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Outside physical width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Outside physical depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Outside physical height (cm)"),
        "finish":choice(material,FINS,"Approved visible PBR material slot")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"floor","role":"laundry_utility","clearance_cm":{"front":40,"side":10,"behind":15},
        "support_surfaces":[],
        "description":"brush_storage/cart: distinct physically assembled geometry with individual components and material slots; visual reference only, not functional hardware."}
    register("brush_storage","cart",generate,params,metadata,
       [{"relation":"floor","description":"Functional clearance and mounting conditions to be checked against actual room and manufacturer."}],
       catalog_label_params=["width","depth","height","finish"])
