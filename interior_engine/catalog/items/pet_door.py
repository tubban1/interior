"""Independent S1 parametric form pet_door/door, Windows slots 101-110.

2026-11-14 form QA r1b (oversized ~10 cm post-and-rail gate frame, flap gaps): standalone
generator (no longer forwards to _win_batch_101_110.pet_door). A real pet door is a slim
tunnel: a thin bevelled surround flange on each wall face, a liner tunnel through the wall
(depth = param depth), and a top-hung flap that fills the tunnel opening with only a 3 mm
clearance, plus a brush/magnet strip at the sill. Same params/defaults/ranges/metadata.
"""
import math
import bmesh
from interior_engine.catalog.modeling import root,cube,line,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import mesh_object
from interior_engine.catalog.items.tableware import clear_glass,use_material,material_variant

FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")  # == _win_batch_101_110.FIN


def _ring(o,part,W,H,iw,ih,y0,y1,zc,mat,bevel,outer1=None):
    """One continuous rectangular frame ring (outer W x H, opening iw x ih) from y0 to y1, centred
    at height zc: a moulded single piece with no corner joints (r13: the four butted flange bars
    showed notches at every corner)."""
    V=[];F=[]
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    for y,(oW,oH) in ((y0,(W,H)),(y1,outer1 or (W,H))):
        for hw,hh in ((oW/2,oH/2),(iw/2,ih/2)):
            for sx,sz in corners:
                V.append((sx*hw,y,zc+sz*hh))
    Of,If,Ob,Ib=[0,1,2,3],[4,5,6,7],[8,9,10,11],[12,13,14,15]
    for i in range(4):
        j=(i+1)%4
        F.append((Of[i],Of[j],If[j],If[i]))
        F.append((Ob[j],Ob[i],Ib[i],Ib[j]))
        F.append((Of[j],Of[i],Ob[i],Ob[j]))
        F.append((If[i],If[j],Ib[j],Ib[i]))
    ob=mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=bevel)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def _surround(o,part,W,H,bo,iw,ih,yw,yb,zc,mat,bevel,band=.8):
    """r17: one-piece surround ring whose wall-face perimeter keeps the exact outer W x H for a
    straight band (> 2x bevel, so the two edge bevels never meet) before chamfering back to bo at the rear face yb, so the bevel can no
    longer eat the overall size (r15 measured 44.71 x 64.71 instead of 45 x 65)."""
    s=1 if yb>yw else -1
    loops=((yw,(W,H)),(yw+s*band,(W,H)),(yb,bo))
    V=[];F=[]
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    for y,(oW,oH) in loops:
        for sx,sz in corners:
            V.append((sx*oW/2,y,zc+sz*oH/2))
    for y in (yw,yb):
        for sx,sz in corners:
            V.append((sx*iw/2,y,zc+sz*ih/2))
    O=[[4*k+i for i in range(4)] for k in range(3)]
    Iw,Ib=[12,13,14,15],[16,17,18,19]
    for i in range(4):
        j=(i+1)%4
        F.append((O[0][i],O[0][j],Iw[j],Iw[i]))
        F.append((O[2][j],O[2][i],Ib[i],Ib[j]))
        for k in range(2):
            F.append((O[k][j],O[k][i],O[k+1][i],O[k+1][j]))
        F.append((Iw[i],Iw[j],Ib[j],Ib[i]))
    ob=mesh_object(o,part,V,F,[mat],smooth=False,bevel_mm=bevel)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob


def _disc(o,part,cx,cz,rx,rz,y0,y1,mat,n=28):
    """Thin elliptic prism along y (moulded emblem pad), closed with two convex n-gon caps."""
    V=[(cx+rx*math.cos(2*math.pi*i/n),y,cz+rz*math.sin(2*math.pi*i/n)) for y in (y0,y1) for i in range(n)]
    F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    ob=mesh_object(o,part,V,F,["glass"],smooth=False)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return use_material(ob,mat)


def _screw(o,part,x,y,z,axis,mat="stainless",r=.45,t=.3):
    """Pan-head screw: short bevelled disc whose axis runs along 'y' (trim faces) or 'x' (jambs)."""
    s=cylinder(o,part,r,t,(x,y,z),mat,vertices=20,bevel_mm=.8)
    s.rotation_euler=(math.pi/2,0,0) if axis=="y" else (0,math.pi/2,0)
    return s


def _flap_vinyl(key="pet_door_smoked_vinyl_r28",color="#8A9399",alpha=.5,rough=.05,spec=.9):
    """r28 (review: the r27 alpha .74 film read as an opaque flat grey board): light smoke-tinted
    flexible vinyl on the published tableware glass recipe: transmission 0.5 (the QA rig only turns
    > 0.5 into a dark refractive slab), alpha 0.5, IOR 1.5, glossy with a raised specular level, so
    the flap catches a sheen and the tunnel is faintly seen through it in EEVEE and three.js."""
    import bpy
    m=bpy.data.materials.get("Interior/"+key)
    if m is not None:
        return m
    m=material_variant("glass",key,color=color,rough=rough,transmission=.5,preview_alpha=alpha)
    pr=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    pr.inputs["Alpha"].default_value=alpha
    pr.inputs["IOR"].default_value=1.5
    pr.inputs["Specular IOR Level"].default_value=spec
    m.surface_render_method="BLENDED"
    m.use_raytrace_refraction=False
    m.use_backface_culling=True
    return m


def _satin_alloy(key,color,metallic,rough):
    """r29: variant of the published brushed metal_dark graph (keeps its directional brushing bump)
    with a lighter alloy tone and partial metallic, so under the QA rig it reads as satin aluminium
    with a sheen instead of mirroring the dark backdrop into a black slab."""
    import bpy
    m=bpy.data.materials.get("Interior/"+key)
    if m is not None:
        return m
    m=material_variant("metal_dark",key,color=color,rough=rough)
    pr=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    pr.inputs["Metallic"].default_value=metallic
    m.metallic=metallic
    return m


FLAP_BOW=.55  # r29 (was .3; deeper bow so the gloss flap shows a running highlight)  # r28: forward bow (cm, toward the exterior) of the flexible flap at mid-height


def _bow(t):
    return FLAP_BOW*math.sin(math.pi*min(1.0,max(0.0,t)))


def _bowed_flap(o,part,fw,y,z0,z1,th,mat,rows=14):
    """r28: the flexible vinyl flap as a gently bowed sheet (pinned flat at the clamp bar and the
    bottom bar, bulging FLAP_BOW toward the exterior between), smooth shaded so the raking key light
    runs a graded gloss sheen down it instead of one flat tone."""
    V=[];F=[]
    for k in range(rows+1):
        t=k/rows; z=z0+(z1-z0)*t; yc=y-_bow(t)
        V+=[(-fw/2,yc-th/2,z),(fw/2,yc-th/2,z),(fw/2,yc+th/2,z),(-fw/2,yc+th/2,z)]
    for k in range(rows):
        a,b=4*k,4*(k+1)
        for i in range(4):
            j=(i+1)%4
            F.append((a+i,a+j,b+j,b+i))
    F.append((3,2,1,0));F.append((4*rows,4*rows+1,4*rows+2,4*rows+3))
    ob=mesh_object(o,part,V,F,["glass"],smooth=True,bevel_mm=.8)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return use_material(ob,mat)


def generate(p):
    """2026-11-20 r27 (review: an 18 cm deep oak box reads as a shadow-box, not a pet door; the
    contract depth is wall thickness): rebuilt as a THROUGH-WALL pet door kit, the real product
    whose depth spans a stud wall. Two moulded trim frames (exterior at -y, interior at +y, both in
    the finish) with stainless pan-head screws and a black rubber weather gasket on their wall
    side; between them a set-back anodised aluminium telescoping tunnel liner (two nested
    sleeves, visible overlap step and joining screws); a top-hung flexible smoked vinyl flap at the
    exterior end on an aluminium hinge rail, with brush weather seals on both jambs, a magnetic
    weighted bottom bar over a stainless sill keeper and one moulded paw emblem; and on the
    interior trim a slide-in aluminium locking panel running in two side channels and a bottom
    channel, with a rubber pull grip and a stainless slide latch."""
    w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    o=root("pet_door_door")
    # r28: satin anodised aluminium (darker cool grey, metallic, roughness .3) instead of the r27
    # pale high-key ramp that read as matte white / cream inside the tunnel.
    # r29 (review: the r28 stainless variant's ramp was ignored by the stainless graph, so the liner
    # rendered as pale matte paper): the published brushed "metal_dark" alloy, darker and metallic
    # with directional brushing, for the liner and the lock channels.
    alu=_satin_alloy("pet_door_liner_satin_r29b","#73787D",.8,.3).name[len("Interior/"):]
    bristle=material_variant("wool_knit_charcoal","pet_door_brush_r27",ramp=("#1E1E1F","#3A3936"),noise_scale=2600)
    tf=min(6.0,w*.133,h*.092)       # trim face width beyond the tunnel
    TW,TH=w-2*tf,h-2*tf             # tunnel (outer sleeve) outer size
    wl=.4                            # liner wall
    CW,CH=TW-2*wl,TH-2*wl            # clear opening in the outer sleeve
    zc=h/2; zs=tf+wl                 # sill top (inside outer sleeve)
    tt=1.6
    ye0,ye1=-d/2+.15,-d/2+.15+tt     # exterior trim: face, wall side (screw heads reach -d/2)
    yi0,yi1=d/2-1.6-tt,d/2-1.6       # interior trim: wall side, face (r28: set 1 cm deeper so the locking-panel D-pull reaches +d/2)
    bo=(w-.4,h-.4); io=(CW-.2,CH-.2)
    _surround(o,"exterior_trim_frame",w,h,bo,io[0],io[1],ye1,ye0,zc,m,2.5)
    _surround(o,"interior_trim_frame",w,h,bo,io[0],io[1],yi0,yi1,zc,m,2.5)
    # Rubber weather gaskets between each trim and the wall face (show as a dark line in profile).
    for n,y0,y1 in (("exterior",ye1-.05,ye1+.2),("interior",yi0-.2,yi0+.05)):
        _ring(o,"weather_gasket_"+n,w-2.4,h-2.4,w-3.0,h-3.0,y0,y1,zc,"rubber_black",.15)   # r29: 3 mm bead (was 8 mm bar)
    # Telescoping liner: outer sleeve from the exterior trim, inner sleeve from the interior trim,
    # overlapping across the middle of the wall; each end is buried inside its trim.
    _ring(o,"tunnel_liner_outer_sleeve",TW,TH,CW,CH,ye1-.35,1.6,zc,alu,.6)
    IW,IH=TW-.9,TH-.9
    _ring(o,"tunnel_liner_inner_sleeve",IW,IH,IW-2*wl,IH-2*wl,-1.6,yi0+.2,zc,alu,.6)
    for sx in (-1,1):
        for dz in (-12,12):
            _screw(o,"liner_joint_screw_%d_%d"%(sx>0,dz>0),sx*(IW/2-wl),0,zc+dz,"x",r=.38)
    # Trim screws: four per side on the flat band of each trim face.
    xs=(TW/2+(bo[0]/2))/2+.3
    for sx in (-1,1):
        for k,z in enumerate((tf*.56,zc-12,zc+12,h-tf*.56)):
            _screw(o,"exterior_trim_screw_%d_%d"%(sx>0,k),sx*xs,ye0,z,"y")
            _screw(o,"interior_trim_screw_%d_%d"%(sx>0,k),sx*xs,yi1,z,"y")
    # ---- exterior flap: aluminium hinge rail under the tunnel head, pivot rod, clamp bar, vinyl.
    yh=ye1+.6
    ztop=zs+CH
    # r29: slim hinge rail / clamp / bottom bar (review: thick black bars across the opening).
    cube(o,"flap_hinge_rail",(CW+.1,1.0,.9),(0,yh,ztop-.425),"metal_dark",bevel_mm=.3)
    line(o,"flap_pivot_rod",[(-CW/2-.1,yh+.5,ztop-1.0),(CW/2+.1,yh+.5,ztop-1.0)],2.5,"stainless")
    fw2=CW-1.0
    zt=ztop-.9
    cube(o,"flap_top_clamp_bar",(fw2,.7,1.0),(0,yh,zt-.45),"metal_dark",bevel_mm=.25)
    zb0=zs+.4                         # bottom bar underside, 1 mm over the keeper
    # r29: lighter, subtler tint and lower alpha so the flap reads see-through, mirror-gloss for a highlight.
    smoke=_flap_vinyl("pet_door_smoked_vinyl_r29",color="#B9C3C8",alpha=.3,rough=.015,spec=1.0)
    fz0,fz1=zb0+.6,zt-.7
    _bowed_flap(o,"flexible_vinyl_flap",fw2,yh,fz0,fz1,.3,smoke)
    cube(o,"magnetic_weighted_bottom_bar",(fw2,.7,1.1),(0,yh,zb0+.55),"metal_dark",bevel_mm=.25)
    cube(o,"sill_magnet_keeper",(fw2+.4,1.8,.35),(0,yh,zs+.125),"stainless",bevel_mm=.3)
    # Brush weather seals: aluminium holder fixed to each jamb, dense dark bristle the flap edge sits in.
    for sx,n in ((-1,"left"),(1,"right")):
        zl=ztop-1.5-(zs+.35)
        cube(o,"jamb_brush_holder_"+n,(.45,.9,zl),(sx*(CW/2-.15),yh,zs+.35+zl/2),"metal_dark",bevel_mm=.2)
        use_material(cube(o,"jamb_brush_seal_"+n,(.35,.9,zl-.2),(sx*(CW/2-.5),yh,zs+.35+zl/2),"wool_knit_charcoal",bevel_mm=.15),bristle)
    # One moulded frosted paw emblem on the exterior face only (the dense tint hides it from behind).
    # r29 (review: the opaque cream paw read as a flat sticker): a frosted, semi-translucent moulded
    # boss in the same vinyl, standing 1 mm proud, so it reads as embossed into the flap.
    frost=_flap_vinyl("pet_door_paw_frost_r29",color="#DCE3E6",alpha=.62,rough=.32,spec=.6)
    L=fz1-fz0; pz=fz0+L*.2
    pads=[(0,pz,2.4,2.0)]+[(dx,pz+dz,.95,1.15) for dx,dz in ((-2.7,2.8),(-.95,4.1),(.95,4.1),(2.7,2.8))]
    yf=yh-.15
    for k,(cx,cz,rx,rz) in enumerate(pads):
        b=_bow((cz-fz0)/L)
        _disc(o,"flap_paw_emblem_%d"%k,cx,cz,rx,rz,yf-b+.06,yf-b-.1,frost)
    # ---- interior slide-in locking panel in aluminium channels on the interior trim face.
    zc0,zc1=zs-1.9,ztop+2.9          # channel bottom / top
    xw=CW/2+1.35                      # inner face of the channel side walls
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"lock_channel_wall_"+n,(.5,.65,zc1-zc0),(sx*(xw+.25),yi1+.275,(zc0+zc1)/2),alu,bevel_mm=.15)
        cube(o,"lock_channel_lip_"+n,(1.95,.13,zc1-zc0-.1),(sx*(xw-.725),yi1+.515,(zc0+zc1)/2),alu,bevel_mm=.1)
    cube(o,"lock_channel_bottom",(2*xw-.04,.61,.45),(0,yi1+.255,zc0+.225),alu,bevel_mm=.15)
    cube(o,"lock_channel_bottom_lip",(2*xw-.04,.1,1.45),(0,yi1+.52,zc0+.05+.725),alu,bevel_mm=0)
    pz0,pz1=zc0+.5,ztop+2.5
    # r28: mid-grey moulded panel (the r27 cream slab blended with the aluminium channels), a
    # stainless D-pull handle standing proud of it, and dark end caps on the channel heads.
    # r29 (review: painted-sheet look, handle crowded at the top): brushed graphite aluminium panel
    # (published brushed metal_dark graph, lighter satin tone) with a raised moulded perimeter rim,
    # and the D-pull centred on the panel.
    panel=_satin_alloy("pet_door_lock_panel_r29b","#9A9EA3",.55,.34)
    use_material(cube(o,"slide_in_locking_panel",(2*xw-.1,.35,pz1-pz0),(0,yi1+.225,(pz0+pz1)/2),"metal_dark",bevel_mm=.6),panel)
    rx=xw-2.6; rz0,rz1=pz0+1.6,pz1-1.0
    for sx,n in ((-1,"left"),(1,"right")):
        use_material(cube(o,"locking_panel_rim_"+n,(1.0,.14,rz1-rz0+1.0),(sx*rx,yi1+.46,(rz0+rz1)/2),"metal_dark",bevel_mm=.3),panel)
    for z,n in ((rz0,"bottom"),(rz1,"top")):
        use_material(cube(o,"locking_panel_rim_"+n,(2*rx-1.0,.14,1.0),(0,yi1+.46,z),"metal_dark",bevel_mm=.3),panel)
    hz=(pz0+pz1)/2; yb=d/2-.45
    for sx in (-1,1):
        cube(o,"locking_panel_handle_post_%d"%(sx>0),(.8,yb-(yi1+.36),.8),(sx*4.0,(yi1+.36+yb)/2,hz),"stainless",bevel_mm=.2)
    line(o,"locking_panel_d_pull_handle",[(-4.4,yb,hz),(4.4,yb,hz)],4.5,"stainless")
    cube(o,"locking_panel_pull_grip",(9.8,.15,2.2),(0,yi1+.46,hz),"rubber_black",bevel_mm=.2)   # rubber backplate behind the D-pull
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"lock_channel_end_cap_"+n,(2.7,.75,.6),(sx*(xw-.4),yi1+.31,zc1+.25),"metal_dark",bevel_mm=.15)
    cube(o,"locking_panel_slide_latch",(3.2,.6,1.5),(0,yi1+.25,pz1+.95),"stainless",bevel_mm=.3)
    cube(o,"locking_panel_latch_bolt",(1.0,.2,1.2),(0,yi1+.47,pz1+.05),"stainless",bevel_mm=.2)
    set_dynamic(o,component_rules={"topology":"through-wall pet door kit: interior and exterior trim frames, telescoping aluminium tunnel liner, top-hung weather-sealed vinyl flap, slide-in locking panel",
                                   "opening_cm":[round(CW,2),round(CH,2)]},support_surfaces=[])
    return o


def install(register):
    w,d,h=45,18,65
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for pet_door/door; reference asset only, no safety certification."}
    register("pet_door","door",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
