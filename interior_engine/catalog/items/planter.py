"""S1 ranked new parametric Form 98, distinct mechanism: planter/long_box.

2026-11-14 form QA r1b (soil split by crate-like cross bars, chunky grey placeholder bracket
blocks, flat salmon walls, bbox 128.8x47.4x32.4 vs 130x40x39): standalone generator (no longer
forwards to _win_batch_94_100.planter). Wall-hung trough: walls with a rolled top rim band and
a stepped foot band (profile instead of a flat slab), one continuous slightly mounded soil bed,
and two slim powder-coated L brackets (wall plate + arm under the trough + diagonal brace)
that sit inside the declared depth. Everything fits the declared width/depth/height.

2026-11-19 repair r18 (review: flat orange plastic-looking terracotta; thin straps hanging down
the back that read detached and ended in odd angled feet; small dark tabs poking out under the
front; soil a flat slab with an inset edge, no drainage or planting detail):
- terracotta finish uses a Form-local fired-clay material (seamless torus-mapped noise): kiln
  mottling, a faint lime bloom, sand grain flecks and grain bump; other finishes unchanged;
- the trough now rests on two real window-box L brackets that are read as one fixing: a wall
  plate screwed flat to the wall directly behind the trough, a horizontal arm the trough sits
  on, and a 40 degree diagonal flat-bar brace beneath it; no strap, no loose tabs;
- raised moulded panel frames on the front and ends (pressed terracotta trough detail);
- soil is one closed, crumbly uneven heightfield running wall to wall (no inset slab);
  three rubber drainage plugs under the bottom.

2026-11-19 repair r19 (review: back-edge-only wall brackets left the front of the trough hanging
unsupported above the floor; brackets read as wall hardware standing on the floor; clay read as
smooth salmon plastic; raised panel moulding read as a wooden-planter idiom):
- the trough now sits on a full-footprint powder-coated steel floor stand: four corner legs with
  rubber glides, a top cradle ring (front, back and end rails) plus two cross rails directly
  under the trough bottom, and low end stretchers; no wall brackets;
- trough spans the full declared depth (no wall-plate gap);
- panel frames replaced by a rolled clay bead band under the rim (pressed terracotta idiom);
- fired clay re-tuned: deeper orange-brown body (less salmon), visible pore pitting and grit,
  stronger grain bump; the rim and foot bands use a worn variant (drier, dustier, scuffed
  clay) so the exposed edges read weathered.
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng,mesh_object

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")  # == _win_batch_94_100.FIN
TILE_M=.60   # gltf_materials.tile_size_m: first noise scale < 500 -> 0.60 m bake tile


def _clay(worn=False):
    """Fired terracotta: kiln mottling, lime bloom, pore pits, sand grit. Seamless over TILE_M in x/y;
    z enters both torus angles so vertical faces vary too (the bake plane is z = const).
    worn=True: the rim/foot-band variant with heavier chalky bloom and paler scuffed clay."""
    import bpy
    from interior_engine.materials.pbr import rgba
    key="planter_long_box_fired_clay_r19"+("_worn" if worn else "")
    if bpy.data.materials.get("Interior/"+key) is not None:
        return key
    m=bpy.data.materials.new("Interior/"+key);m.use_nodes=True
    nt=m.node_tree;ns=nt.nodes;lk=nt.links
    p=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value=.93;m.roughness=.93
    if "Specular IOR Level" in p.inputs:p.inputs["Specular IOR Level"].default_value=.25

    def op(kind,a,b=None):
        n=ns.new("ShaderNodeMath");n.operation=kind
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:lk.new(v,n.inputs[i])
        return n.outputs[0]
    sep=ns.new("ShaderNodeSeparateXYZ");lk.new(ns.new("ShaderNodeNewGeometry").outputs["Position"],sep.inputs[0])
    w=2*math.pi/TILE_M
    u=op("MULTIPLY",op("ADD",sep.outputs["X"],op("MULTIPLY",sep.outputs["Z"],.61)),w)
    v=op("MULTIPLY",op("ADD",sep.outputs["Y"],op("MULTIPLY",sep.outputs["Z"],.79)),w)
    cu,su,cv,sv=op("COSINE",u),op("SINE",u),op("COSINE",v),op("SINE",v)

    def noise(scale,detail,rough,distort,seed):
        c=ns.new("ShaderNodeCombineXYZ")
        lk.new(op("ADD",cu,seed*1.7),c.inputs[0]);lk.new(op("ADD",su,seed*2.3),c.inputs[1]);lk.new(op("ADD",cv,seed*3.1),c.inputs[2])
        n=ns.new("ShaderNodeTexNoise");n.noise_dimensions="4D"
        lk.new(c.outputs[0],n.inputs["Vector"]);lk.new(op("ADD",sv,seed*4.3),n.inputs["W"])
        n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
        n.inputs["Roughness"].default_value=rough;n.inputs["Distortion"].default_value=distort
        return n.outputs["Fac"]

    def ramp(fac,a,b,ca,cb):
        r=ns.new("ShaderNodeValToRGB");lk.new(fac,r.inputs["Fac"])
        e=r.color_ramp.elements;e[0].position=a;e[0].color=rgba(ca);e[1].position=b;e[1].color=rgba(cb)
        return r.outputs["Color"]

    def mix(col,fac,colour,amount):
        n=ns.new("ShaderNodeMix");n.data_type="RGBA";n.blend_type="MIX"
        lk.new(op("MINIMUM",op("MULTIPLY",fac,amount),1.0),n.inputs[0]);lk.new(col,n.inputs[6]);n.inputs[7].default_value=rgba(colour)
        return n.outputs[2]

    mottle=noise(1.3,5,.62,.3,0)                 # ~7 cm kiln mottling (first noise -> 0.60 m tile)
    col=ramp(mottle,.20,.82,"#86432C","#A95D3B")  # deep fired orange-brown, not salmon
    blush=noise(3.4,4,.55,.2,2)                  # ~3 cm darker kiln flashing
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.40,blush),0),"#6E321C",1.9)
    bloom=noise(.8,4,.6,.5,1)                    # dry lime / salt bloom patches
    bt,ba=(.52,1.4) if worn else (.60,1.0)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",bloom,bt),0),"#B48A70" if worn else "#A97B5E",ba)
    if worn:                                     # scuffed paler clay on exposed edges
        scuff=noise(9,3,.6,0,5)
        col=mix(col,op("MAXIMUM",op("SUBTRACT",scuff,.58),0),"#B8805C",2.0)
    grit=noise(16,2,.5,0,6)                      # ~5 mm coarse grog speckle, visible at catalog distance
    col=mix(col,op("MAXIMUM",op("SUBTRACT",grit,.66),0),"#C98E68",3.6)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.33,grit),0),"#5E2C19",3.6)
    grain=noise(48,2,.5,0,3)                     # ~2 mm sand grit flecks
    col=mix(col,op("MAXIMUM",op("SUBTRACT",grain,.66),0),"#D09A74",4.5)
    pores=noise(60,1,.5,0,4)                     # ~1 mm open pores: dark pits
    pit=op("MAXIMUM",op("SUBTRACT",.32,pores),0)
    col=mix(col,pit,"#3A1B10",6.0)
    lk.new(col,p.inputs["Base Color"])
    bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.55;bump.inputs["Distance"].default_value=.0008
    hgt=op("SUBTRACT",op("ADD",op("ADD",op("MULTIPLY",grain,.5),op("MULTIPLY",grit,.35)),op("MULTIPLY",blush,.2)),op("MULTIPLY",pit,2.2))
    lk.new(hgt,bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    m.diffuse_color=(.36,.15,.08,1.0)
    return key


def _soil(o,sx,sy,yc,zb,zt,seed=98):
    """Closed heightfield soil block wall to wall: gently uneven top, flat bottom."""
    r=rng(seed,7)
    nx=max(16,int(sx/2.6));ny=max(6,int(sy/2.6))
    ph=[r.uniform(0,6.28) for _ in range(4)]
    def top(i,j):
        x=-sx/2+sx*i/nx;y=yc-sy/2+sy*j/ny
        z=zt+.45*math.sin(x*.21+ph[0])*math.cos(y*.33+ph[1])+.3*math.sin(x*.47+y*.29+ph[2])+.18*math.sin(x*.9-y*.7+ph[3])
        if 0<i<nx and 0<j<ny:z+=r.uniform(-.28,.28)+.22*math.sin(x*1.7+ph[1])*math.sin(y*1.9+ph[2])
        return (x,y,z)
    V=[top(i,j) for j in range(ny+1) for i in range(nx+1)]
    N=len(V)
    V+=[(x,y,zb) for (x,y,_) in V]
    t=lambda i,j:j*(nx+1)+i
    b=lambda i,j:N+j*(nx+1)+i
    F=[]
    for j in range(ny):
        for i in range(nx):
            F.append((t(i,j),t(i+1,j),t(i+1,j+1),t(i,j+1)))
            F.append((b(i,j),b(i,j+1),b(i+1,j+1),b(i+1,j)))
    for i in range(nx):
        F.append((b(i,0),b(i+1,0),t(i+1,0),t(i,0)))
        F.append((b(i+1,ny),b(i,ny),t(i,ny),t(i+1,ny)))
    for j in range(ny):
        F.append((b(0,j+1),b(0,j),t(0,j),t(0,j+1)))
        F.append((b(nx,j),b(nx,j+1),t(nx,j+1),t(nx,j)))
    ob=mesh_object(o,"soil_bed",V,F,["soil"])
    for k,poly in enumerate(ob.data.polygons):
        poly.use_smooth=k<2*nx*ny and k%2==0     # crumbly top smooth-shaded; bottom and sides flat
    return top,nx,ny


def generate(p):
    o=root("planter_long_box");w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    body=_clay() if m=="terracotta" else m
    edge=_clay(worn=True) if m=="terracotta" else m
    bd=d                        # trough outer depth incl. rim (full declared depth)
    yc=0.0
    z0=round(h*.31,2)           # trough bottom: sits on the stand's cradle rails
    rim=1.0                     # rim band projection
    tw,td=w-2*rim,bd-2*rim      # wall outer size below the rim band
    th=2.4                      # wall thickness
    rim_h=3.2; foot_h=2.6
    wall_h=h-z0
    for sy,n in ((-1,"front"),(1,"back")):
        cube(o,"long_wall_"+n,(tw,th,wall_h),(0,yc+sy*(td/2-th/2),z0+wall_h/2),body,bevel_mm=2)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"end_wall_"+n,(th,td-2*th+.2,wall_h),(sx*(tw/2-th/2),yc,z0+wall_h/2),body,bevel_mm=2)
    cube(o,"bottom_pan",(tw-2*th+.2,td-2*th+.2,2.0),(0,yc,z0+1.0),body,bevel_mm=1)
    # Rolled rim band and stepped foot band (worn clay on these exposed edges).
    for part,zc,hh,pr in (("rim_band",h-rim_h/2,rim_h,rim),("foot_band",z0+foot_h/2,foot_h,rim*.55)):
        cube(o,part+"_front",(tw+2*pr,pr+.6,hh),(0,yc-td/2-pr/2+.3,zc),edge,bevel_mm=4)
        cube(o,part+"_back",(tw+2*pr,pr+.6,hh),(0,yc+td/2+pr/2-.3,zc),edge,bevel_mm=4)
        for sx,n in ((-1,"left"),(1,"right")):
            cube(o,"%s_%s"%(part,n),(pr+.6,td,hh),(sx*(tw/2+pr/2-.3),yc,zc),edge,bevel_mm=4)
    # Rolled clay bead band below the rim, all four sides (pressed terracotta idiom).
    bp,bh=.55,1.3
    zb=h-rim_h-2.6
    cube(o,"bead_band_front",(tw+2*bp,bp+.5,bh),(0,yc-td/2-bp/2+.25,zb),body,bevel_mm=5)
    cube(o,"bead_band_back",(tw+2*bp,bp+.5,bh),(0,yc+td/2+bp/2-.25,zb),body,bevel_mm=5)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"bead_band_"+n,(bp+.5,td+.02,bh),(sx*(tw/2+bp/2-.25),yc,zb),body,bevel_mm=5)
    # One continuous soil bed wall to wall, crumbly and uneven, 3.8 cm below the rim.
    soil_top=h-3.8
    ssx,ssy=tw-2*th+.1,td-2*th+.1
    _soil(o,ssx,ssy,yc,z0+2.0-.05,soil_top)
    # Drainage: three rubber plugs pressed into holes in the bottom.
    for k,x in enumerate((-w*.16,0,w*.16)):
        cylinder(o,"drain_plug_%d"%k,1.1,.8,(x,yc,z0-.25),"rubber_black",vertices=24,bevel_mm=1.5)
    # Powder-coated steel floor stand under the full footprint: four corner legs on rubber glides,
    # a cradle ring + two cross rails the trough bottom rests on, low end stretchers.
    lg=2.5; rh=2.2; glide=.8
    lx=tw/2-2.8; ly=td/2-2.4
    rail_top=z0+.03                       # rails tuck 0.3 mm into the trough bottom
    rz=rail_top-rh/2
    for sx,nx_ in ((-1,"left"),(1,"right")):
        for sy,ny_ in ((-1,"front"),(1,"back")):
            lh=rail_top-.05-glide
            cube(o,"stand_leg_%s_%s"%(ny_,nx_),(lg,lg,lh),(sx*lx,sy*ly,glide+lh/2),"metal_dark",bevel_mm=2)
            cylinder(o,"stand_glide_%s_%s"%(ny_,nx_),lg*.55,glide+.1,(sx*lx,sy*ly,(glide+.1)/2),"rubber_black",vertices=24,bevel_mm=1)
    for sy,n in ((-1,"front"),(1,"back")):
        cube(o,"stand_rail_"+n,(2*lx+lg-.02,lg-.3,rh),(0,sy*ly,rz),"metal_dark",bevel_mm=2)
    for sx,n in ((-1,"left"),(1,"right")):
        cube(o,"stand_end_rail_"+n,(lg-.3,2*ly-lg+.3,rh),(sx*lx,0,rz),"metal_dark",bevel_mm=2)
        cube(o,"stand_low_stretcher_"+n,(lg-.6,2*ly-lg+.3,1.6),(sx*lx,0,glide+3.6),"metal_dark",bevel_mm=2)
    for x in (-lx/2,lx/2):
        cube(o,"stand_cross_rail_%d"%(x>0),(lg-.4,2*ly-lg+.3,rh-.2),(x,0,rail_top-(rh-.2)/2),"metal_dark",bevel_mm=2)
    set_dynamic(o,support_surfaces=[],component_rules={"mount":"floor-standing long trough on a steel stand, placed against a wall/railing",
                "drainage":"three plugged drainage holes in the bottom","not_same_as":"garden_planter/rect raised planting bed"})
    return o


def install(register):
    w,d,h=130,40,39
    params={
        "width":number("width",w,round(w*.82,1),round(w*1.18,1),"Physical assembled width in cm"),
        "depth":number("depth",d,round(d*.82,1),round(d*1.18,1),"Physical assembled depth in cm"),
        "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Physical assembled height in cm"),
        "finish":choice("terracotta",FIN,"Existing PBR finish for primary material")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
       "mount":"wall","role":"plants_floral",
       "clearance_cm":{"front":40,"side":10,"behind":10},"support_surfaces":[],
       "description":"planter/long_box, independent functional geometry with component identities and material slots. No building-code/structural certification."}
    register("planter","long_box",generate,params,metadata,
        [{"relation":"wall","description":"Observe independent mounting and access requirements; reference-scale asset only."}],
        catalog_label_params=["width","depth","height","finish"])
