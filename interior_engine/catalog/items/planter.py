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
"""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items._decor import rng,mesh_object

FIN=("jute_rug","wool_rug","oak","walnut","lacquer_sage","metal_dark","stainless","terracotta","lacquer_cream")  # == _win_batch_94_100.FIN
TILE_M=.60   # gltf_materials.tile_size_m: first noise scale < 500 -> 0.60 m bake tile


def _clay():
    """Fired terracotta: kiln mottling, faint lime bloom, sand flecks. Seamless over TILE_M in x/y;
    z enters both torus angles so vertical faces vary too (the bake plane is z = const)."""
    import bpy
    from interior_engine.materials.pbr import rgba
    key="planter_long_box_fired_clay_r18"
    if bpy.data.materials.get("Interior/"+key) is not None:
        return key
    m=bpy.data.materials.new("Interior/"+key);m.use_nodes=True
    nt=m.node_tree;ns=nt.nodes;lk=nt.links
    p=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value=.86;m.roughness=.86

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

    mottle=noise(1.3,4,.6,.25,0)                 # ~7 cm kiln mottling (first noise -> 0.60 m tile)
    col=ramp(mottle,.25,.78,"#A45A3A","#BF7651")
    bloom=noise(.7,3,.55,.4,1)                   # broad patches of dry lime bloom / weathering
    col=mix(col,op("MAXIMUM",op("SUBTRACT",bloom,.60),0),"#CB9C7C",1.5)
    blush=noise(3.2,3,.5,0,2)                    # ~3 cm darker fired blush
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.36,blush),0),"#8A4529",1.6)
    grain=noise(42,2,.5,0,3)                     # ~2 mm sand grain flecks
    col=mix(col,op("MAXIMUM",op("SUBTRACT",grain,.70),0),"#E1B08C",4.5)
    col=mix(col,op("MAXIMUM",op("SUBTRACT",.30,grain),0),"#6A3420",4.5)
    lk.new(col,p.inputs["Base Color"])
    bump=ns.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.22;bump.inputs["Distance"].default_value=.00035
    lk.new(op("ADD",op("MULTIPLY",grain,.7),op("MULTIPLY",blush,.3)),bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    m.diffuse_color=(.42,.20,.12,1.0)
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
    plate_t=.8;gap=.4           # wall plate thickness + clearance behind the trough
    bd=d-plate_t-gap            # trough outer depth incl. rim
    yc=-d/2+bd/2                # trough centre (front face at -d/2)
    z0=round(h*.31,2)           # trough bottom: sits on the bracket arms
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
    # Rolled rim band and stepped foot band: a real moulded profile, not a flat box.
    for part,zc,hh,pr in (("rim_band",h-rim_h/2,rim_h,rim),("foot_band",z0+foot_h/2,foot_h,rim*.55)):
        cube(o,part+"_front",(tw+2*pr,pr+.6,hh),(0,yc-td/2-pr/2+.3,zc),body,bevel_mm=4)
        cube(o,part+"_back",(tw+2*pr,pr+.6,hh),(0,yc+td/2+pr/2-.3,zc),body,bevel_mm=4)
        for sx,n in ((-1,"left"),(1,"right")):
            cube(o,"%s_%s"%(part,n),(pr+.6,td,hh),(sx*(tw/2+pr/2-.3),yc,zc),body,bevel_mm=4)
    # Raised moulded panel frame on the front and both ends (pressed trough detail).
    pz0=z0+foot_h+2.2;pz1=h-rim_h-2.2;ph_=pz1-pz0;sw=1.3
    if ph_>4*sw:
        pzc=(pz0+pz1)/2
        def frame(tag,span,along_x,face,out):
            # horizontal rails proud 0.35, stiles proud 0.28 and tucked 0.3 into the rails
            for zz,nm in ((pz0+sw/2,"low"),(pz1-sw/2,"top")):
                size=(span,.35+.1,sw) if along_x else (.35+.1,span,sw)
                c=(0,face+out*(.35/2-.05),zz) if along_x else (face+out*(.35/2-.05),yc,zz)
                cube(o,"panel_%s_rail_%s"%(tag,nm),size,c,body,bevel_mm=3)
            for s in (-1,1):
                hs=ph_-2*sw+.6
                if along_x:
                    cube(o,"panel_%s_stile_%d"%(tag,s>0),(sw,.28+.13,hs),(s*(span/2-sw/2),face+out*(.28/2-.065),pzc),body,bevel_mm=3)
                else:
                    cube(o,"panel_%s_stile_%d"%(tag,s>0),(.28+.13,sw,hs),(face+out*(.28/2-.065),yc+s*(span/2-sw/2),pzc),body,bevel_mm=3)
        frame("front",tw-12,True,yc-td/2,-1)
        if td-10>4*sw:
            for sx,n in ((-1,"left"),(1,"right")):
                frame(n,td-10,False,sx*tw/2,sx)
    # One continuous soil bed wall to wall, crumbly and uneven, 3.8 cm below the rim.
    soil_top=h-3.8
    ssx,ssy=tw-2*th+.1,td-2*th+.1
    top,nx,ny=_soil(o,ssx,ssy,yc,z0+2.0-.05,soil_top)
    # Drainage: three rubber plugs pressed into holes in the bottom.
    for k,x in enumerate((-w*.16,0,w*.16)):
        cylinder(o,"drain_plug_%d"%k,1.1,.8,(x,yc,z0-.25),"rubber_black",vertices=24,bevel_mm=1.5)
    # Window-box L brackets: wall plate flat to the wall behind the trough, arm under the trough,
    # diagonal flat-bar brace; screwed to the wall through the plate.
    bw=3.5
    yp=d/2-plate_t                       # plate front face
    for sx,n in ((-1,"left"),(1,"right")):
        x=sx*w*.30
        plate_h=z0+min(12.0,wall_h*.45)
        cube(o,"wall_bracket_plate_"+n,(bw,plate_t,plate_h),(x,d/2-plate_t/2,plate_h/2),"metal_dark",bevel_mm=1.5)
        ytip=-d/2+3.5
        y1=yp+.15
        cube(o,"wall_bracket_arm_"+n,(bw,y1-ytip,1.0),(x,(y1+ytip)/2,z0-.5+.03),"metal_dark",bevel_mm=2)
        # brace: from low on the plate to the arm underside, ~40 degrees
        za,zb_=1.3,z0-1.0
        yb=yp-max(4.0,(zb_-za)*1.2)
        dy,dz=yb-yp,zb_-za;L=math.hypot(dy,dz)
        br=cube(o,"wall_bracket_brace_"+n,(bw-1.0,L+.5,.9),(x,(yp+yb)/2,(za+zb_)/2),"metal_dark",bevel_mm=1.5)
        br.rotation_euler[0]=math.atan2(dz,dy)-math.pi
        for zz in (2.8+.0,plate_h-3.0):
            s=cylinder(o,"bracket_screw_%s_%d"%(n,int(zz)),.5,.35,(x,yp-.15,zz),"stainless",vertices=16,bevel_mm=.6)
            s.rotation_euler[0]=math.pi/2
    set_dynamic(o,support_surfaces=[],component_rules={"mount":"wall/railing long trough on two L wall brackets",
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
