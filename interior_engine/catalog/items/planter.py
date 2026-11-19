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

2026-11-19 repair r20 (review: soil edge showed a scalloped band of bare wall; clay read as flat
painted MDF/plastic with crisp, separately applied square rim/bead/foot bands):
- the trough wall is one moulded clay shell swept around soft rounded corners (rounded foot roll,
  slightly tapered wall, soft bead roll, rolled lip), replacing the square applied bands;
- soil edge ring is level and buried into the inner wall; mounding fades in over 6 cm;
- fired clay gets broad firing-zone warm/cool variation, stronger kiln flashing and bloom, and a
  ~1 cm hand-pressed surface tooth in the bump.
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
    key="planter_long_box_fired_clay_r20"+("_worn" if worn else "")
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
    col=ramp(mottle,.12,.88,"#7A3822","#B8663F")  # wide fired orange-brown range, not one flat orange
    broad=noise(.55,3,.5,.4,7)                   # ~15-25 cm firing zones: warmer/cooler clay
    col=mix(col,op("MAXIMUM",op("SUBTRACT",broad,.56),0),"#C27548",2.4)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.44,broad),0),"#7C3A23",2.2)
    blush=noise(3.4,4,.55,.2,2)                  # ~3 cm darker kiln flashing
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.42,blush),0),"#62291A",2.6)
    bloom=noise(.8,4,.6,.5,1)                    # dry lime / salt bloom patches
    bt,ba=(.50,1.8) if worn else (.54,1.7)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",bloom,bt),0),"#BE9A80" if worn else "#B48C70",ba)
    if worn:                                     # scuffed paler clay on exposed edges
        scuff=noise(9,3,.6,0,5)
        col=mix(col,op("MAXIMUM",op("SUBTRACT",scuff,.58),0),"#B8805C",2.0)
    tooth=noise(7,5,.62,.15,8)                   # ~1 cm hand-pressed surface tooth (mostly bump)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",tooth,.58),0),"#C07A52",1.2)
    grit=noise(16,2,.5,0,6)                      # ~5 mm coarse grog speckle, visible at catalog distance
    col=mix(col,op("MAXIMUM",op("SUBTRACT",grit,.64),0),"#CF946C",4.0)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.35,grit),0),"#552616",4.0)
    grain=noise(48,2,.5,0,3)                     # ~2 mm sand grit flecks
    col=mix(col,op("MAXIMUM",op("SUBTRACT",grain,.64),0),"#D6A07A",5.0)
    pores=noise(60,1,.5,0,4)                     # ~1 mm open pores: dark pits
    pit=op("MAXIMUM",op("SUBTRACT",.33,pores),0)
    col=mix(col,pit,"#3A1B10",6.0)
    lk.new(col,p.inputs["Base Color"])
    bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.85;bump.inputs["Distance"].default_value=.0012
    hgt=op("ADD",op("MULTIPLY",tooth,1.4),op("SUBTRACT",op("ADD",op("ADD",op("MULTIPLY",grain,.5),op("MULTIPLY",grit,.45)),op("MULTIPLY",blush,.25)),op("MULTIPLY",pit,2.2)))
    lk.new(hgt,bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    m.diffuse_color=(.36,.15,.08,1.0)
    return key


def _soil(o,sx,sy,yc,zb,zt,seed=98,edge_cm=6.0):
    """Closed heightfield soil block wall to wall: flat bottom, gently mounded top.
    r20: the boundary ring is one constant height (soil packed level against the walls, slightly
    raised) and the undulation fades in over edge_cm, so no wavy cut line shows against the wall."""
    r=rng(seed,7)
    nx=max(16,int(sx/2.6));ny=max(6,int(sy/2.6))
    ph=[r.uniform(0,6.28) for _ in range(4)]
    jit={}
    def top(i,j):
        x=-sx/2+sx*i/nx;y=yc-sy/2+sy*j/ny
        e=min(x+sx/2,sx/2-x,y-(yc-sy/2),(yc+sy/2)-y)
        f=max(0.0,min(1.0,e/edge_cm));f=f*f*(3-2*f)
        und=.45*math.sin(x*.21+ph[0])*math.cos(y*.33+ph[1])+.3*math.sin(x*.47+y*.29+ph[2])+.18*math.sin(x*.9-y*.7+ph[3])
        if 0<i<nx and 0<j<ny:
            if (i,j) not in jit:jit[(i,j)]=r.uniform(-.28,.28)
            und+=jit[(i,j)]+.22*math.sin(x*1.7+ph[1])*math.sin(y*1.9+ph[2])
        z=zt+.3*(1-f)+f*und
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


def _shell_profile(h,z0):
    """Closed wall cross-section (outward offset cm from the rim's outer line, z cm), traversed
    bottom-inner -> outer face -> lip -> inner face. One moulded piece: rounded foot roll, a gently
    tapered outer wall, a soft bead roll and a rounded rolled lip (no separate square bands)."""
    zb=h-5.8
    return [(-4.0,z0),(-1.35,z0),(-.95,z0+.15),(-.78,z0+.55),(-.75,z0+1.3),(-.82,z0+2.0),(-1.05,z0+2.45),
            (-1.45,z0+2.75),(-1.6,z0+3.1),(-1.12,zb-1.25),(-.9,zb-.85),(-.68,zb-.42),(-.62,zb),(-.68,zb+.42),
            (-.9,zb+.85),(-1.08,zb+1.2),(-1.0,h-3.6),(-.62,h-3.35),(-.25,h-2.95),(-.05,h-2.3),(0.0,h-1.5),
            (-.05,h-.8),(-.22,h-.3),(-.55,h-.05),(-.95,h),(-2.55,h),(-2.95,h-.08),(-3.25,h-.35),(-3.38,h-.8),
            (-3.42,h-1.6)]


def _inner_offset(h,z0,z):
    """Inner wall face offset at height z (linear taper between the profile's inner points)."""
    f=(z-z0)/((h-1.6)-z0)
    return -4.0+(-3.42+4.0)*max(0.0,min(1.0,f))


def _shell(o,w,d,h,z0,mat,rc=5.5,seg=8):
    """Sweep the wall profile around a rounded-corner rectangle (outer rim = w x d): one watertight,
    outward-wound moulded trough wall with soft corners everywhere."""
    prof=_shell_profile(h,z0)
    A,B=w/2,d/2
    corners=((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180))   # CCW seen from above
    V=[]
    for off,z in prof:
        r=rc+off
        for sx,sy,a0 in corners:
            cx,cy=sx*(A-rc),sy*(B-rc)
            for k in range(seg+1):
                a=math.radians(a0+90*k/seg)
                V.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    N=4*(seg+1);P=len(prof)
    v=lambda i,j:(j%P)*N+(i%N)
    F=[(v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)) for j in range(P) for i in range(N)]
    ob=mesh_object(o,"trough_shell",V,F,[mat])
    try:ob.data.set_sharp_from_angle(angle=math.radians(42))
    except Exception:pass
    return ob


def generate(p):
    o=root("planter_long_box");w,d,h,m=float(p["width"]),float(p["depth"]),float(p["height"]),p["finish"]
    body=_clay() if m=="terracotta" else m
    yc=0.0
    z0=round(h*.31,2)           # trough bottom: sits on the stand's cradle rails
    # r20: one moulded clay shell (foot roll, tapered wall, bead roll, rolled lip) swept around soft
    # rounded corners, instead of separately applied square rim/bead/foot bands.
    _shell(o,w,d,h,z0,body)
    pi=-4.0+.3                  # bottom pan edge tucks 3 mm into the wall
    cube(o,"bottom_pan",(w+2*pi,d+2*pi,2.0),(0,yc,z0+1.1),body,bevel_mm=1)
    # One continuous soil bed wall to wall, crumbly and uneven, about 3.8 cm below the rim; its edge
    # ring is buried 3.5 mm into the inner wall so the soil meets the wall in one clean level line.
    soil_top=h-3.8
    so=_inner_offset(h,z0,soil_top)+.35
    _soil(o,w+2*so,d+2*so,yc,z0+2.05,soil_top)
    # Drainage: three rubber plugs pressed into holes in the bottom.
    for k,x in enumerate((-w*.16,0,w*.16)):
        cylinder(o,"drain_plug_%d"%k,1.1,.8,(x,yc,z0-.25),"rubber_black",vertices=24,bevel_mm=1.5)
    # Powder-coated steel floor stand under the full footprint: four corner legs on rubber glides,
    # a cradle ring + two cross rails the trough bottom rests on, low end stretchers.
    lg=2.5; rh=2.2; glide=.8
    lx=w/2-4.4; ly=d/2-4.0                # legs stay inside the rounded trough corners
    rail_top=z0+.03                       # rails tuck 0.3 mm into the trough wall foot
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
        cube(o,"stand_cross_rail_%d"%(x>0),(lg-.4,2*ly-lg+.3,rh-.2),(x,0,rail_top+.1-(rh-.2)/2),"metal_dark",bevel_mm=2)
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
