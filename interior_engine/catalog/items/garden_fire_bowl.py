"""Windows S1 #88 garden_fire_bowl/rect, physically distinct assembly; all geometry in cm.

2026-11-14 form QA round 2: parallel grate rods with discs across an open box read as a foosball
table, there was no fire bed and the bent-rod handles looked detached. Now a rectangular fire
table: four square legs with a low stretcher frame carry a wide flat rim ledge (concrete, or the
wood finish); under the rim hangs a tapered steel fire pan (one closed solid with sunken bed),
filled with a lava-rock bed around a stainless burner ring with a centre gas inlet; an ash pan
hangs under the pan floor; a gas control knob and igniter button sit on the front of the pan;
two solid U handles are welded to the pan ends under the rim overhang. Unlit, cold geometry.

2026-11-20 r23: one coherent fuel (gas). Full two-course bed of solid lava rock (basalt + scoria,
Form-local porous materials) over a closed grit fill, stainless burner pan with ported tube ring,
feed tube and inlet hub, gas line under the pan to a valve box carrying knob and igniter; the
wood-style ash pan is gone; end handles dropped low with real hand clearance.

2026-11-20 r25: end aprons matching the front/rear aprons enclose both short ends; the carry
handles are now recessed hand-grip slots in the end aprons just under the rim.
"""
import math,random
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items import _win_batch_84_93 as base
from interior_engine.catalog.items._decor import mesh_object

WOOD=("oak","walnut")


def _pan(o,n,w0,d0,w1,d1,wi,di,z_bot,z_top,z_bed,mat):
    """Closed tapered pan: outer bottom w1 x d1 at z_bot, outer top w0 x d0 at z_top, opening
    wi x di at z_top, sunken bed (flat) at z_bed with the opening's footprint."""
    def rect(a,b,z):return [(-a/2,-b/2,z),(a/2,-b/2,z),(a/2,b/2,z),(-a/2,b/2,z)]
    V=rect(w1,d1,z_bot)+rect(w0,d0,z_top)+rect(wi,di,z_top)+rect(wi*.92,di*.9,z_bed)
    F=[(3,2,1,0)]                                            # bottom (down)
    for i in range(4):
        j=(i+1)%4
        F.append((i,j,4+j,4+i))                              # outer walls
        F.append((4+i,4+j,8+j,8+i))                          # top ring
        F.append((8+i,8+j,12+j,12+i))                        # inner walls
    F.append((12,13,14,15))                                  # bed (up)
    return mesh_object(o,n,V,F,[mat],smooth=False,bevel_mm=6)


def _lava(name,base_hex,dark,light):
    """Form-local porous lava-rock material: a copy of the stock concrete PBR with a basalt colour
    ramp, finer pore scale, rougher surface and a deeper bump."""
    full="Interior/garden_fire_bowl_"+name
    m=bpy.data.materials.get(full)
    if m is not None:return m
    m=create("concrete").copy();m.name=full
    m.diffuse_color=rgba(base_hex);m.roughness=.96
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value=rgba(base_hex);n.inputs["Roughness"].default_value=.96
        elif n.type=="TEX_NOISE":
            n.inputs["Scale"].default_value=260.0
            if "Detail" in n.inputs:n.inputs["Detail"].default_value=8.0
        elif n.type=="VALTORGB":
            n.color_ramp.elements[0].position=.32;n.color_ramp.elements[0].color=rgba(dark)
            n.color_ramp.elements[1].position=.68;n.color_ramp.elements[1].color=rgba(light)
        elif n.type=="BUMP":
            n.inputs["Strength"].default_value=.55;n.inputs["Distance"].default_value=.0012
    return m


def _frustum(V,F,ax0,ay0,z0,ax1,ay1,z1):
    """Closed rectangular frustum (outward winding): half sizes ax0/ay0 at z0, ax1/ay1 at z1."""
    k=len(V)
    V+=[(-ax0,-ay0,z0),(ax0,-ay0,z0),(ax0,ay0,z0),(-ax0,ay0,z0),
        (-ax1,-ay1,z1),(ax1,-ay1,z1),(ax1,ay1,z1),(-ax1,ay1,z1)]
    F.append((k+3,k+2,k+1,k))
    for i in range(4):
        j=(i+1)%4;F.append((k+i,k+j,k+4+j,k+4+i))
    F.append((k+4,k+5,k+6,k+7))


def _rock(V,F,FM,r,cx,cy,cz,rad,mi):
    """One closed irregular rock: three jittered 8-gon rings plus top and bottom apex."""
    k=len(V);n=8
    sq=r.uniform(.62,.85)                                   # rocks sit flatter than spheres
    rot=r.uniform(0,2*math.pi);el=r.uniform(.8,1.25)
    for lat,zf in ((-.55,-.62),(0.0,0.0),(.55,.62)):
        rr=math.cos(lat*1.25)
        for t in range(n):
            a=rot+t*2*math.pi/n+r.uniform(-.18,.18)
            q=rad*rr*r.uniform(.70,1.18)
            V.append((cx+q*math.cos(a)*el,cy+q*math.sin(a)/el,cz+rad*sq*zf*r.uniform(.85,1.15)))
    V.append((cx+r.uniform(-.2,.2)*rad,cy+r.uniform(-.2,.2)*rad,cz+rad*sq*r.uniform(.85,1.05)))
    V.append((cx,cy,cz-rad*sq*.9))
    top,bot=k+3*n,k+3*n+1
    for t in range(n):
        u=(t+1)%n
        for ring in (0,1):
            a0,b0=k+ring*n,k+(ring+1)*n
            F.append((a0+t,a0+u,b0+u,b0+t));FM.append(mi)
        F.append((k+2*n+t,k+2*n+u,top));FM.append(mi)
        F.append((k+u,k+t,bot));FM.append(mi)


def _media(o,n,ax,ay,z_bed,z_wall_top,ax_top,ay_top,z_fill,tray,seed):
    """Full fire-media bed: a closed lava-grit fill covering the whole pan bed, heaped with two
    dense courses of 2-4 cm lava rocks (charcoal basalt and red scoria, both solid nuggets) that
    run wall to wall and right up to the burner pan."""
    r=random.Random(seed)
    V=[];F=[];FM=[]
    def half(z):                                            # inner pan wall half sizes at height z
        f=(z-z_bed)/(z_wall_top-z_bed)
        return ax+(ax_top-ax)*f,ay+(ay_top-ay)*f
    hx,hy=half(z_fill)
    _frustum(V,F,ax-.15,ay-.15,z_bed+.25,hx-.1,hy-.1,z_fill)
    FM+=[0]*6
    tx,ty=tray
    for course,(sp,zc,rlo,rhi) in enumerate(((2.55,z_fill+.55,1.25,1.75),(2.75,z_fill+1.55,1.15,1.65))):
        nx,ny=int(2*hx/sp),int(2*hy/sp)
        for i in range(nx):
            for j in range(ny):
                cx=-hx+(i+.5+course*.5)*2*hx/nx+r.uniform(-.55,.55)
                cy=-hy+(j+.5+course*.5)*2*hy/ny+r.uniform(-.55,.55)
                rad=r.uniform(rlo,rhi)
                cz=zc+r.uniform(-.25,.35)
                wx,wy=half(cz)
                if abs(cx)>wx-rad*.55 or abs(cy)>wy-rad*.55:continue
                if abs(cx)<tx+rad*.85 and abs(cy)<ty+rad*.85:continue
                if course==1 and r.random()<.18:continue    # upper course leaves a few gaps
                _rock(V,F,FM,r,cx,cy,cz,rad,0 if r.random()<.72 else 1)
    # r24: a raised course banked against the four pan walls so the rock fill reaches the rim
    # and no band of bare dark pan wall shows between the rocks and the ledge
    zc=z_fill+2.35;sp=2.6
    for side in range(4):
        cz0=zc
        wx,wy=half(cz0)
        along=2*wx if side<2 else 2*wy
        nr=max(2,int(along/sp))
        for t in range(nr):
            rad=r.uniform(1.2,1.55);cz=zc+r.uniform(-.2,.25)
            wx,wy=half(cz)
            inset=rad*.95
            u=-1+(t+.5)*2/nr
            if side<2:cx,cy=u*(wx-inset),(-1 if side==0 else 1)*(wy-inset)
            else:cx,cy=(-1 if side==2 else 1)*(wx-inset),u*(wy-inset)
            _rock(V,F,FM,r,cx+r.uniform(-.3,.3),cy,cz,rad,0 if r.random()<.72 else 1)
    ob=mesh_object(o,n,V,F,["ceramic_charcoal","terracotta"],FM,smooth=False)
    ob.data.materials[0]=_lava("lava_basalt","#3A3633","#2A2725","#5B5550")
    ob.data.materials[1]=_lava("lava_scoria","#5A3A30","#43291F","#74493A")
    return ob


def _tray(o,n,ax,ay,z0,z1,wall,floor,mat):
    """Burner pan: closed stainless tray, outer ax x ay half size, vertical walls, recessed floor."""
    def rect(a,b,z):return [(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)]
    V=rect(ax,ay,z0)+rect(ax,ay,z1)+rect(ax-wall,ay-wall,z1)+rect(ax-wall,ay-wall,z0+floor)
    F=[(3,2,1,0)]
    for i in range(4):
        j=(i+1)%4
        F.append((i,j,4+j,4+i));F.append((4+i,4+j,8+j,8+i));F.append((8+i,8+j,12+j,12+i))
    F.append((12,13,14,15))
    return mesh_object(o,n,V,F,[mat],smooth=False,bevel_mm=2)


def _recalc(ob):
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def _slab_hole_x(o,n,x0,x1,hy,z0,z1,gy,gz0,gz1,mat):
    """Closed slab in the YZ plane between x0 and x1 (|y|<=hy, z0..z1) with a rectangular
    through-slot |y|<=gy, gz0..gz1."""
    def rect(a,b0,b1,x):return [(x,-a,b0),(x,a,b0),(x,a,b1),(x,-a,b1)]
    V=rect(hy,z0,z1,x0)+rect(gy,gz0,gz1,x0)+rect(hy,z0,z1,x1)+rect(gy,gz0,gz1,x1)
    F=[]
    for i in range(4):
        j=(i+1)%4
        F.append((i,j,4+j,4+i))                              # outer face ring
        F.append((8+j,8+i,12+i,12+j))                        # inner face ring
        F.append((j,i,8+i,8+j))                              # slab edges
        F.append((4+i,4+j,12+j,12+i))                        # slot walls
    return _recalc(mesh_object(o,n,V,F,[mat],smooth=False))   # flat, no bevel: bevel+weighted normals flipped corners at the slot


def _cup_x(o,n,x_lip,x_back,gy,gz0,gz1,wt,mat):
    """Closed finger pocket opening toward x_lip: inner cavity |y|<=gy, gz0..gz1, walls wt,
    floor wt thick at x_back."""
    def rect(a,b0,b1,x):return [(x,-a,b0),(x,a,b0),(x,a,b1),(x,-a,b1)]
    xf=x_back+(wt if x_lip>x_back else -wt)
    V=rect(gy+wt,gz0-wt,gz1+wt,x_lip)+rect(gy,gz0,gz1,x_lip)+rect(gy,gz0,gz1,xf)+rect(gy+wt,gz0-wt,gz1+wt,x_back)
    F=[]
    for i in range(4):
        j=(i+1)%4
        F.append((i,j,4+j,4+i))                              # lip ring
        F.append((4+i,4+j,8+j,8+i))                          # cavity walls
        F.append((12+i,12+j,j,i))                            # outer walls
    F.append((8,9,10,11));F.append((15,14,13,12))           # cavity floor, back
    return _recalc(mesh_object(o,n,V,F,[mat],smooth=False))


def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("garden_fire_bowl_rect")
    rim_mat=m if m in WOOD+("terracotta",) else "concrete"
    body=m if m in ("metal_dark","metal_light","lacquer_sage","lacquer_cream") else "metal_dark"
    rim_t=3.0;rim_w=min(9.0,w*.10)
    z_rt=h;z_rb=h-rim_t
    # rim ledge: four boards forming a flat frame
    for sy in (-1,1):
        cube(o,"rim_ledge_%s"%("rear" if sy>0 else "front"),(w,rim_w,rim_t),(0,sy*(d/2-rim_w/2),z_rb+rim_t/2),rim_mat,bevel_mm=6)
    for sx in (-1,1):
        cube(o,"rim_ledge_end_%d"%sx,(rim_w,d-2*rim_w,rim_t),(sx*(w/2-rim_w/2),0,z_rb+rim_t/2),rim_mat,bevel_mm=6)
    # legs and stretchers (legs end under the rim)
    ls=4.5;lx,ly=w/2-rim_w/2,d/2-rim_w/2
    for sx in (-1,1):
        for sy in (-1,1):
            cube(o,"leg_%d_%d"%(sx,sy),(ls,ls,z_rb),(sx*lx,sy*ly,z_rb/2),body,bevel_mm=3)
            cube(o,"leg_foot_pad_%d_%d"%(sx,sy),(ls+.6,ls+.6,.8),(sx*lx,sy*ly,.4),"rubber_black",bevel_mm=2)
    sz=7.0
    for sy in (-1,1):
        cube(o,"stretcher_long_%d"%sy,(2*lx-ls,2.5,3),(0,sy*ly,sz),body,bevel_mm=2)
    for sx in (-1,1):
        cube(o,"stretcher_short_%d"%sx,(2.5,2*ly-ls,3),(sx*lx,0,sz),body,bevel_mm=2)
    # tapered fire pan hung from the rim
    wi,di=w-2*rim_w,d-2*rim_w                 # opening = rim inner edge
    w0,d0=wi+4,di+4                            # pan top flange under the rim
    depth=min(15.0,h*.36)
    z_bot=z_rb-depth
    w1,d1=wi*.78,di*.70
    z_bed=z_rb-6.5
    _pan(o,"fire_pan",w0,d0,w1,d1,wi,di,z_bot,z_rb+.05,z_bed,body)
    # Gas fire table (propane/natural gas): stainless burner pan with a tube burner ring sits in
    # the middle of a full lava-rock bed; gas runs from the burner inlet down through the pan
    # floor to the valve box that carries the control knob and igniter. No wood/ash hardware.
    z_fill=z_bed+2.6
    tx,ty=wi*.28,di*.19                        # burner pan half sizes
    tz0,tz1=z_fill-.25,z_fill+1.9
    _media(o,"lava_rock_bed",wi*.46,di*.45,z_bed,z_rb+.05,wi/2,di/2,z_fill,(tx,ty),88)
    _tray(o,"burner_pan",tx,ty,tz0,tz1,.7,.6,"stainless")
    # fine lava granules bedded in the burner pan so only the ported ring and hub stand proud
    rg=random.Random(89);GV=[];GF=[];GM=[]
    gx,gy=tx-.7,ty-.7;sp=1.15
    nx,ny=int(2*gx/sp),int(2*gy/sp)
    for i in range(nx):
        for j in range(ny):
            rad=rg.uniform(.5,.72)
            cx=-gx+(i+.5)*2*gx/nx+rg.uniform(-.2,.2);cy=-gy+(j+.5)*2*gy/ny+rg.uniform(-.2,.2)
            cx=max(-gx+rad*.6,min(gx-rad*.6,cx));cy=max(-gy+rad*.6,min(gy-rad*.6,cy))
            _rock(GV,GF,GM,rg,cx,cy,tz0+.6+rad*.55,rad,0 if rg.random()<.8 else 1)
    gr=mesh_object(o,"burner_pan_granules",GV,GF,["ceramic_charcoal","terracotta"],GM,smooth=False)
    gr.data.materials[0]=_lava("lava_basalt","#3A3633","#2A2725","#5B5550")
    gr.data.materials[1]=_lava("lava_scoria","#5A3A30","#43291F","#74493A")
    bz=tz0+.6+.85                              # burner tube centre, resting on the tray floor
    bx,by=tx-2.6,ty-2.4
    c=1.6                                      # corner radius of the ring
    ring=[]
    for cxs,cys,a0 in ((bx-c,by-c,0),(-bx+c,by-c,90),(-bx+c,-by+c,180),(bx-c,-by+c,270)):
        for s in range(4):
            a=math.radians(a0+s*30)
            ring.append((cxs+c*math.cos(a),cys+c*math.sin(a),bz))
    ring.append(ring[0])
    line(o,"burner_ring",ring,9,"stainless")
    line(o,"burner_feed_tube",[(0,-by,bz),(0,by,bz)],8,"stainless")
    cylinder(o,"gas_inlet_hub",1.5,1.6,(0,0,tz0+.6+.75),"stainless",vertices=24,bevel_mm=1)
    # burner ports: small dark holes along the top of the ring tube
    port_pts=[]
    nlong=max(4,int((2*bx-2*c)/3.4))
    for k2 in range(nlong):
        x=-bx+c+(k2+.5)*(2*bx-2*c)/nlong
        port_pts+=[(x,-by),(x,by)]
    nshort=max(1,int((2*by-2*c)/3.4))
    for k2 in range(nshort):
        y=-by+c+(k2+.5)*(2*by-2*c)/nshort
        port_pts+=[(-bx,y),(bx,y)]
    for k2,(x,y) in enumerate(port_pts):
        cylinder(o,"burner_port_%02d"%k2,.24,.36,(x,y,bz+.8),"rubber_black",vertices=10,bevel_mm=0)
    # r24: front and rear aprons (body finish) hang from the rim between the legs and run below
    # the pan bottom, so the pan, valve body and plumbing are enclosed as on a catalog fire table
    ap_t=1.0;ap_y0=ly+ls/2-1.2                 # apron outer face, inset 1.2 cm from the leg face
    ap_z0=z_bot-2.5;ap_z1=z_rb+.4               # top edge seats 4 mm into the rim ledge
    ap_len=2*(lx-ls/2)+.6                      # spans leg to leg, 3 mm into each leg
    for sy in (-1,1):
        cube(o,"apron_%s"%("rear" if sy>0 else "front"),(ap_len,ap_t,ap_z1-ap_z0),
             (0,sy*(ap_y0-ap_t/2),(ap_z0+ap_z1)/2),body,bevel_mm=2)
    # valve box hung under the front rim ledge, against the pan flange; its face stands 3 mm
    # proud of the front apron so the knob and igniter sit on the outside
    vx=-w*.18;vw,vz0,vz1=16.0,z_rb-8.0,z_rb-.02
    vy1=-(d0/2)+1.0                            # back face slightly into the pan flange
    vy0=-ap_y0-.3
    cube(o,"gas_valve_box",(vw,vy1-vy0,vz1-vz0),(vx,(vy0+vy1)/2,(vz0+vz1)/2),"stainless",bevel_mm=3)
    zk=(vz0+vz1)/2-.4
    k=cylinder(o,"gas_control_knob",2.0,2.2,(vx-2.5,vy0-1.05,zk),"stainless",vertices=32,bevel_mm=3)
    k.rotation_euler[0]=math.pi/2
    cube(o,"gas_control_knob_grip",(.8,1.0,2.9),(vx-2.5,vy0-2.45,zk),"stainless",bevel_mm=2)
    b=cylinder(o,"igniter_button",.9,1.2,(vx+4.0,vy0-.55,zk),"rubber_black",vertices=24,bevel_mm=2)
    b.rotation_euler[0]=math.pi/2
    # gas line: inlet fitting through the pan floor, flex line under the pan up to the valve box,
    # plus the brass tank-hose connector on the valve box underside
    # r24: the gas line is a short concealed run from the valve box back face straight into a
    # bulkhead fitting on the pan front wall, entirely behind the front apron; nothing hangs under
    # the pan. The tank-hose connector sits under the valve box, also behind the apron.
    zg=(vz0+vz1)/2-1.0
    yw=-(d1/2+(d0/2-d1/2)*(zg-z_bot)/depth)    # pan outer front wall at the line height
    gi=cylinder(o,"gas_inlet_fitting",1.1,1.4,(vx,yw-.5,zg),"brass",vertices=6,bevel_mm=1)
    gi.rotation_euler[0]=math.pi/2
    line(o,"gas_line",[(vx,vy1-.6,zg),(vx,yw+.4,zg)],5,"stainless")
    cylinder(o,"tank_hose_connector",.9,2.4,(vx+vw/2-3.0,(vy0+vy1)/2+1.0,vz0-1.0),"brass",vertices=6,bevel_mm=1)
    # r25: matching end aprons close both short ends between the legs (same section, height and
    # finish as the front/rear aprons), so the pan is enclosed on all four sides. Each end apron
    # carries a recessed hand-grip slot just under the rim, backed by a closed steel finger pocket
    # (the old U handles on the sloped pan wall are gone).
    ax0=lx+ls/2-1.2                            # end apron outer face, inset 1.2 cm from the leg face
    ae_len=2*(ly-ls/2)+.6                      # spans leg to leg, 3 mm into each leg
    gz1=z_rb-2.0;gz0=gz1-3.5;gy=6.5            # grip slot: 13 x 3.5 cm, top 2 cm under the rim
    for sx in (-1,1):
        xo,xi=sx*ax0,sx*(ax0-ap_t)
        _slab_hole_x(o,"apron_end_%d"%sx,xo,xi,ae_len/2,ap_z0,ap_z1,gy,gz0,gz1,body)
        e=.2;wt=.6;dp=2.6                       # pocket: 2 mm larger than the slot, 6 mm walls
        _cup_x(o,"apron_end_grip_pocket_%d"%sx,sx*(ax0-ap_t+.1),sx*(ax0-ap_t-dp),
               gy+e,gz0-e,gz1+e,wt,body)
    return base.meta(o,w,d,h,None,parts={"fire":"unlit cold reference geometry","bowl":"tapered steel pan filled with a full lava-rock bed around a stainless burner pan and ring",
                                        "gas":"burner inlet, gas line, valve box with control knob and igniter","clearance_warning":"No fire safety certification"})


def install(register):
    w,d,h=87,62,43
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical overall depth (cm)"),
        "height":number("height",h,round(h*.85,1),round(h*1.15,1),"Physical overall height (cm)"),
        "finish":choice("metal_dark",base.FIN,"Outdoor frame or body native PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
      "mount":"floor","role":"outdoor_garden",
      "clearance_cm":{"front":40,"side":15,"behind":8},"support_surfaces":[],
      "description":"garden_fire_bowl/rect, real assembled structural parts with functional shape and explicit physical constraints. Reference asset not safety/load certified."}
    register("garden_fire_bowl","rect",generate,params,metadata,[{"relation":"floor",
      "description":"Verify real support, anchoring and clearance independently; this is visual outdoor reference only."}],
      catalog_label_params=["width","depth","height","finish"])
