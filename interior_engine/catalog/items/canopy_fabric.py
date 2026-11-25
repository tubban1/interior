"""Independent S1 parametric form canopy_fabric/shade_sail, Windows slots 121-130.

Form QA round 2 (2026-11-14): standalone generator (previously forwarded to
_win_batch_121_130.canopy_fabric, which was an open grid of thin lines; that module starts
with "_" so the registry never loads it; this file is the only registration).

r27 (2026-11-20, review f25: flat sage plane, floating anchor cubes, drawn seam cross):
the product is a shade sail as sold and installed, inside the contract envelope (height =
the assembled hypar twist + sag of the tensioned fabric):
- solid knitted HDPE shade-cloth membrane (4 mm), hypar twist (two low / two high corners),
  inward catenary edges and centre sag; Form-local knitted-cloth shader at real scale
  (4 mm wales, 2.6 mm courses, 18 mm lock-stitch ribs with a 9 mm diagonal
  knit pattern (visible at catalogue distance), tonal mottling, knit bump);
- a 5 cm hemmed, webbing-reinforced border band (thicker shell wrapping the membrane edge)
  with a Form-local webbing shader and twin lock-stitch rows;
- triangular double-layer corner reinforcement patches with webbing straps around
  stainless D-rings;
- per corner: stainless snap hook through the D-ring, a full turnbuckle (eye, threaded rods,
  open body with bosses, eye) and a stainless pad-eye plate with screw heads: vertical wall
  plates at the two high corners, flat deck pad-eye plates on the ground at the two low ones.
No panel seams (knitted sails are one piece).
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,line,attach
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.items._casework import set_dynamic

# Same choices as the former shared builder (_win_batch_121_130.FIN); kept identical.
FIN=("oak","walnut","lacquer_cream","lacquer_sage","metal_dark")
SAIL={"oak":"sofa_fabric","walnut":"fabric_clay","lacquer_cream":"linen","lacquer_sage":"sofa_fabric","metal_dark":"fabric_ink"}
# Knitted HDPE shade-cloth yarn tones (dark, light) per sail colour.
KNIT={"sofa_fabric":("#5E6A55","#8E9A80"),"fabric_clay":("#8A4F34","#B5714F"),
      "linen":("#AE9F80","#D2C5A8"),"fabric_ink":("#30373F","#515A66")}
# Hem webbing tones (dark, light, stitch thread).
WEB={"ink":("#262D36","#3C4652","#8C939B"),"oat":("#B3A68D","#CDC1AA","#EDE6D8")}
N=40

def _n(nt,typ,**kw):
    nd=nt.nodes.new(typ)
    for k,v in kw.items():setattr(nd,k,v)
    return nd

def _wave(nt,vec,axis,scale,distortion=0.0):
    w=_n(nt,"ShaderNodeTexWave",wave_type="BANDS",bands_direction=axis,wave_profile="SIN")
    w.inputs["Scale"].default_value=scale;w.inputs["Distortion"].default_value=distortion
    w.inputs["Detail"].default_value=1.0
    nt.links.new(vec,w.inputs["Vector"]);return w.outputs["Fac"]

def _maprange(nt,val,a,b,c,d):
    m=_n(nt,"ShaderNodeMapRange");m.clamp=True
    m.inputs["From Min"].default_value=a;m.inputs["From Max"].default_value=b
    m.inputs["To Min"].default_value=c;m.inputs["To Max"].default_value=d
    nt.links.new(val,m.inputs["Value"]);return m.outputs["Result"]

def _math(nt,op,a,b=None,bv=0.0):
    m=_n(nt,"ShaderNodeMath",operation=op)
    if isinstance(a,(int,float)):m.inputs[0].default_value=a
    else:nt.links.new(a,m.inputs[0])
    if b is None:m.inputs[1].default_value=bv
    elif isinstance(b,(int,float)):m.inputs[1].default_value=b
    else:nt.links.new(b,m.inputs[1])
    return m.outputs[0]

def _mul_col(nt,col,fac):
    m=_n(nt,"ShaderNodeMixRGB",blend_type="MULTIPLY");m.inputs["Fac"].default_value=1.0
    nt.links.new(col,m.inputs["Color1"])
    if isinstance(fac,(int,float)):m.inputs["Color2"].default_value=(fac,fac,fac,1)
    else:nt.links.new(fac,m.inputs["Color2"])
    return m.outputs["Color"]

def _mix_col(nt,fac,c1,c2):
    m=_n(nt,"ShaderNodeMixRGB",blend_type="MIX")
    if isinstance(fac,(int,float)):m.inputs["Fac"].default_value=fac
    else:nt.links.new(fac,m.inputs["Fac"])
    for sock,c in (("Color1",c1),("Color2",c2)):
        if isinstance(c,tuple):m.inputs[sock].default_value=c
        else:nt.links.new(c,m.inputs[sock])
    return m.outputs["Color"]

def _noise(nt,vec,scale,detail=3.0):
    n=_n(nt,"ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail
    nt.links.new(vec,n.inputs["Vector"]);return n.outputs["Fac"]

def _base_material(name,color,rough):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=rgba(color);m.roughness=rough;m.metallic=0.0
    nt=m.node_tree;nt.nodes.clear()
    out=_n(nt,"ShaderNodeOutputMaterial");bsdf=_n(nt,"ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value=rgba(color);bsdf.inputs["Roughness"].default_value=rough
    bsdf.inputs["Metallic"].default_value=0.0
    nt.links.new(bsdf.outputs["BSDF"],out.inputs["Surface"])
    return m,nt,bsdf

def knit_material(sail):
    """Form-local knitted HDPE shade cloth, object-space (metres) so every face has the same
    real-scale texel density: 4 mm wales, 2.6 mm courses with loop wobble, 13 mm lock-stitch
    ribs, darker knit openings, fibre and 10 cm mottling, knit bump."""
    name="Interior/shade_sail_knit_"+sail
    m=bpy.data.materials.get(name)
    if m is not None:return m
    dark,light=KNIT[sail]
    m,nt,bsdf=_base_material(name,light,.74)
    tc=_n(nt,"ShaderNodeTexCoord");vec=tc.outputs["Object"]
    wale=_wave(nt,vec,"X",78.0)
    course=_wave(nt,vec,"Y",120.0,1.6)
    rib=_wave(nt,vec,"X",17.5)
    diag=_wave(nt,vec,"DIAGONAL",35.0)
    yarn=_math(nt,"MULTIPLY",wale,.55)
    m2=_n(nt,"ShaderNodeMath",operation="MULTIPLY_ADD");nt.links.new(course,m2.inputs[0])
    m2.inputs[1].default_value=.45;nt.links.new(yarn,m2.inputs[2]);yarn=m2.outputs[0]
    yarn=_maprange(nt,yarn,.16,.62,0.0,1.0)
    fibre=_noise(nt,vec,420.0,2.0)
    col=_mix_col(nt,_maprange(nt,fibre,.35,.65,0.0,1.0),rgba(dark),rgba(light))
    col=_mul_col(nt,col,_maprange(nt,yarn,0.0,1.0,.55,1.0))           # knit openings read darker
    col=_mul_col(nt,col,_maprange(nt,rib,0.0,1.0,.84,1.06))           # 18 mm lock-stitch ribs
    col=_mul_col(nt,col,_maprange(nt,diag,0.0,1.0,.91,1.04))          # 9 mm diagonal knit
    col=_mul_col(nt,col,_maprange(nt,_noise(nt,vec,5.0,4.0),.3,.7,.9,1.1))   # +-10% mottling
    nt.links.new(col,bsdf.inputs["Base Color"])
    h=_math(nt,"MULTIPLY",yarn,.75)
    m3=_n(nt,"ShaderNodeMath",operation="MULTIPLY_ADD");nt.links.new(rib,m3.inputs[0])
    m3.inputs[1].default_value=.45;nt.links.new(h,m3.inputs[2])
    bump=_n(nt,"ShaderNodeBump");bump.inputs["Strength"].default_value=.8;bump.inputs["Distance"].default_value=.0009
    nt.links.new(m3.outputs[0],bump.inputs["Height"]);nt.links.new(bump.outputs["Normal"],bsdf.inputs["Normal"])
    bsdf.inputs["Sheen Weight"].default_value=.18;bsdf.inputs["Sheen Roughness"].default_value=.4
    bsdf.inputs["Sheen Tint"].default_value=rgba(light)
    return m

def webbing_material(key):
    """Form-local polyester hem webbing on UVs in metres (u along the band, v across, 5 cm):
    1.6 mm lengthwise ribs, cross weave, two rows of 4 mm lock stitches at 6 mm from each edge."""
    name="Interior/shade_sail_webbing_"+key
    m=bpy.data.materials.get(name)
    if m is not None:return m
    dark,light,thread=WEB[key]
    m,nt,bsdf=_base_material(name,light,.8)
    tc=_n(nt,"ShaderNodeTexCoord");vec=tc.outputs["UV"]
    ribs=_wave(nt,vec,"Y",196.0);cross=_wave(nt,vec,"X",260.0)
    t=_math(nt,"MULTIPLY",ribs,.65)
    m2=_n(nt,"ShaderNodeMath",operation="MULTIPLY_ADD");nt.links.new(cross,m2.inputs[0])
    m2.inputs[1].default_value=.35;nt.links.new(t,m2.inputs[2]);t=m2.outputs[0]
    col=_mix_col(nt,t,rgba(dark),rgba(light))
    col=_mul_col(nt,col,_maprange(nt,_noise(nt,vec,9.0,3.0),.3,.7,.92,1.08))
    sep=_n(nt,"ShaderNodeSeparateXYZ");nt.links.new(vec,sep.inputs[0])
    u,v=sep.outputs["X"],sep.outputs["Y"]
    row=None
    for v0 in (.006,.044):
        d=_math(nt,"ABSOLUTE",_math(nt,"SUBTRACT",v,v0))
        r=_math(nt,"LESS_THAN",d,.0008)
        row=r if row is None else _math(nt,"MAXIMUM",row,r)
    dash=_math(nt,"LESS_THAN",_math(nt,"FRACT",_math(nt,"MULTIPLY",u,250.0)),.62)
    stitch=_math(nt,"MULTIPLY",row,dash)
    col=_mix_col(nt,stitch,col,rgba(thread))
    nt.links.new(col,bsdf.inputs["Base Color"])
    h=_math(nt,"ADD",t,_math(nt,"MULTIPLY",stitch,.8))
    bump=_n(nt,"ShaderNodeBump");bump.inputs["Strength"].default_value=.5;bump.inputs["Distance"].default_value=.0006
    nt.links.new(h,bump.inputs["Height"]);nt.links.new(bump.outputs["Normal"],bsdf.inputs["Normal"])
    return m

def _mesh(o,part,verts,faces,uvs,mat,thick_m):
    me=bpy.data.meshes.new(part);me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces);me.update()
    if uvs is not None:
        lay=me.uv_layers.new(name="UVMap")
        for lp in me.loops:lay.data[lp.index].uv=uvs[lp.vertex_index]
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    sol=ob.modifiers.new("fabric_thickness","SOLIDIFY");sol.thickness=thick_m;sol.offset=0.0
    for poly in me.polygons:poly.use_smooth=True
    me.materials.append(mat)
    return ob

def _add(a,b,k=1.0):return tuple(a[i]+b[i]*k for i in range(3))
def _unit(v):
    l=math.sqrt(sum(c*c for c in v));return tuple(c/l for c in v)
def _cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def _ring(c,ax1,ax2,r1,r2,n=20):
    pts=[_add(_add(c,ax1,r1*math.cos(2*math.pi*k/n)),ax2,r2*math.sin(2*math.pi*k/n)) for k in range(n)]
    return pts+[pts[0]]

def generate(p):
    w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    o=root("canopy_fabric_shade_sail")
    sail=SAIL.get(m,"sofa_fabric")
    knit=knit_material(sail)
    web=webbing_material("oat" if sail=="fabric_ink" else "ink")
    hyp=math.hypot(w,d)
    # --- corner hardware anchors (exactly touching the bbox) --------------------------------
    ph=min(8.0,h*.4)                     # wall plate height
    z_lo,z_hi=2.5,h-3.0                  # sail corner heights: hypar twist inside the envelope
    corners={}
    for iu,iv in ((0,0),(1,0),(1,1),(0,1)):
        sx=1 if iu else -1;sy=1 if iv else -1
        ud=(sx*w/hyp,sy*d/hyp,0.0)                       # outward diagonal
        nh=(-ud[1],ud[0],0.0)                            # horizontal perpendicular
        high=(iu,iv) in ((1,0),(0,1))
        if high:   # vertical wall plate a x t x ph, face toward the sail
            a,t=4.6,.6
            ex=a/2*abs(nh[0])+t/2*abs(ud[0]);ey=a/2*abs(nh[1])+t/2*abs(ud[1])
            C=(sx*(w/2-ex),sy*(d/2-ey),h-ph/2)
            P=_add(C,ud,-(t/2+1.9))
        else:      # flat deck pad-eye plate 7 (along nh) x 4.2 (along ud) x .5, on the ground
            a,t=7.0,4.2
            ex=a/2*abs(nh[0])+t/2*abs(ud[0]);ey=a/2*abs(nh[1])+t/2*abs(ud[1])
            C=(sx*(w/2-ex),sy*(d/2-ey),.25)
            P=(C[0],C[1],2.5)
        corners[(iu,iv)]=dict(sx=sx,sy=sy,ud=ud,nh=nh,high=high,C=C,P=P,a=a,t=t)
    pr=min(c["P"][0]*c["ud"][0]+c["P"][1]*c["ud"][1] for c in corners.values())
    rA=pr-24.0                     # D-ring apex radius (chain length >= 24 cm)
    rbar=rA-3.0                    # D-ring straight bar
    rc=rbar-1.6                    # fabric corner
    cx,cy=rc*w/hyp,rc*d/hyp
    Z={(0,0):z_lo,(1,0):z_hi,(1,1):z_lo,(0,1):z_hi}
    curve_x=.075*2*cy                             # inward edge curvature (catenary-like)
    curve_y=.075*2*cx
    sag=min(2.0,h*.1)
    def S(u,v):
        x=-cx+2*cx*u;y=-cy+2*cy*v
        x+=curve_y*4*v*(1-v)*(1-2*u)
        y+=curve_x*4*u*(1-u)*(1-2*v)
        z=(Z[(0,0)]*(1-u)*(1-v)+Z[(1,0)]*u*(1-v)+Z[(1,1)]*u*v+Z[(0,1)]*(1-u)*v)
        z-=sag*16*u*(1-u)*v*(1-v)
        return (x,y,z)
    def grid(us,vs):
        verts=[S(u,v) for v in vs for u in us];nu=len(us)
        faces=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(len(vs)-1) for i in range(nu-1)]
        return verts,faces
    # --- membrane: 4 mm knitted HDPE --------------------------------------------------------
    lin=[i/N for i in range(N+1)]
    verts,faces=grid(lin,lin)
    _mesh(o,"sail_membrane",verts,faces,None,knit,.004)
    # --- hemmed webbing border: 5 cm band wrapping the edge (front/rear 9 mm, sides 9.6 mm) ---
    e0=.0025;du=5.0/(2*cx);dv=5.0/(2*cy)
    ext=[-e0]+lin[1:-1]+[1+e0]
    bands={"front":(ext,[-e0,dv*.5,dv],"v0",.009),"rear":(ext,[1-dv,1-dv*.5,1+e0],"v1",.009),
           "left":([-e0,du*.5,du],ext,"u0",.0096),"right":([1-du,1-du*.5,1+e0],ext,"u1",.0096)}
    for name,(us,vs,side,th) in bands.items():
        verts,faces=grid(us,vs)
        along=us if side[0]=="v" else vs
        # cumulative length along the edge (m) and distance from the outer edge (m)
        acc=[0.0]
        for k in range(1,len(along)):
            a0=S(along[k-1],0) if side[0]=="v" else S(0,along[k-1])
            a1=S(along[k],0) if side[0]=="v" else S(0,along[k])
            acc.append(acc[-1]+math.dist(a0,a1)/100)
        uvs=[]
        for v in vs:
            for u in us:
                if side[0]=="v":
                    k=us.index(u);q=abs(v-(0.0 if side=="v0" else 1.0))*2*cy/100
                else:
                    k=vs.index(v);q=abs(u-(0.0 if side=="u0" else 1.0))*2*cx/100
                uvs.append((acc[k],q))
        _mesh(o,"hem_webbing_"+name,verts,faces,uvs,web,th)
    # --- corner reinforcement patches (12 mm double layer, triangular) ----------------------
    M=6;T=.11;e1=.004
    for (iu,iv) in corners:
        su=-1 if iu else 1;sv=-1 if iv else 1
        verts=[];idx={}
        for k in range(M+1):
            for i in range(M+1-k):
                aa,bb=i/M,k/M
                u=iu-su*e1+su*aa*(T*(1-.45*bb)+e1);v=iv-sv*e1+sv*bb*(T*(1-.45*aa)+e1)
                idx[(k,i)]=len(verts);verts.append(S(u,v))
        faces=[]
        for k in range(M):
            for i in range(M-k):
                tri=[(idx[(k,i)],idx[(k,i+1)],idx[(k+1,i)])]
                if i<M-k-1:tri.append((idx[(k,i+1)],idx[(k+1,i+1)],idx[(k+1,i)]))
                for f in tri:faces.append(f if su*sv>0 else f[::-1])
        uvs=[(x/100,y/100+3.0) for x,y,_ in verts]
        _mesh(o,"corner_patch_%d%d"%(iu,iv),verts,faces,uvs,web,.012)
    # --- per-corner hardware chain ---------------------------------------------------------
    for (iu,iv),c in corners.items():
        ud,nh,zc=c["ud"],c["nh"],Z[(iu,iv)]
        tag="%d%d"%(iu,iv)
        def at(r,s=0.0,z=0.0):return (ud[0]*r+nh[0]*s,ud[1]*r+nh[1]*s,zc+z)
        # webbing strap folded round the D-ring bar
        st=cube(o,"corner_strap_"+tag,(rbar+.6-(rc-2.5),2.6,1.3),at((rbar+.6+rc-2.5)/2),"woven_binding_ink",bevel_mm=3)
        st.rotation_euler=(0,0,math.atan2(ud[1],ud[0]))
        # stainless D-ring (straight bar across the strap, D bow outward)
        dpts=[at(rbar+3.0*math.cos(th),2.1*math.sin(th)) for th in [-math.pi/2+math.pi*k/16 for k in range(17)]]
        line(o,"d_ring_"+tag,dpts+[dpts[0]],3.2,"stainless")
        A=at(rA);P=c["P"]
        e=_unit(tuple(P[i]-A[i] for i in range(3)));L=math.dist(A,P)
        enh=_unit(_cross((0,0,1),e));env=_cross(e,enh)
        def ch(s,a=0.0,b=0.0,pl="v"):
            q=_add(A,e,s);return _add(q,env if pl=="v" else enh,a) if b==0.0 else _add(_add(q,env,a),enh,b)
        # snap hook (oblong link in the vertical plane, through the D-ring bow)
        hk=[]
        for k in range(10):
            th=math.pi/2+math.pi*k/9;hk.append(_add(_add(A,e,.45+1.0*math.cos(th)),env,1.0*math.sin(th)))
        for k in range(10):
            th=-math.pi/2+math.pi*k/9;hk.append(_add(_add(A,e,5.05+1.0*math.cos(th)),env,1.0*math.sin(th)))
        line(o,"snap_hook_"+tag,hk+[hk[0]],3.0,"stainless")
        line(o,"snap_hook_gate_"+tag,[_add(_add(A,e,1.2),env,.95),_add(_add(A,e,4.4),env,.55)],2.2,"stainless")
        # turnbuckle: eye, threaded rod, open body with bosses, threaded rod, eye
        line(o,"turnbuckle_eye_a_"+tag,_ring(_add(A,e,6.6),e,enh,1.0,1.0),2.8,"stainless")
        line(o,"turnbuckle_rod_a_"+tag,[_add(A,e,7.5),_add(A,e,13.0)],3.5,"stainless")
        b0,b1=10.4,L-4.4
        for s0,nm in ((b0,"a"),(b1-1.0,"b")):
            line(o,"turnbuckle_boss_%s_%s"%(nm,tag),[_add(A,e,s0),_add(A,e,s0+1.0)],5.5,"stainless")
        for sgn in (1,-1):
            line(o,"turnbuckle_body_%s_%s"%("l" if sgn>0 else "r",tag),
                 [_add(_add(A,e,b0+.5),env,sgn*.5),_add(_add(A,e,(b0+b1)/2),env,sgn*.95),_add(_add(A,e,b1-.5),env,sgn*.5)],3.0,"stainless")
        line(o,"turnbuckle_rod_b_"+tag,[_add(A,e,L-7.0),_add(A,e,L-1.45)],3.5,"stainless")
        eye_pl=enh if c["high"] else env
        line(o,"turnbuckle_eye_b_"+tag,_ring(_add(A,e,L-.55),e,eye_pl,1.0,1.0),2.8,"stainless")
        # pad-eye plate
        C=c["C"];yaw=math.atan2(nh[1],nh[0])
        if c["high"]:
            pl=cube(o,"wall_pad_eye_plate_"+tag,(c["a"],c["t"],ph),C,"stainless",bevel_mm=1.5)
            pl.rotation_euler=(0,0,yaw)
            face=_add(C,ud,-c["t"]/2)
            lp=[_add(_add(face,ud,.15-2.05*math.sin(math.pi*k/12)),(0,0,1),1.2*math.cos(math.pi*k/12)) for k in range(13)]
            line(o,"pad_eye_loop_"+tag,lp,3.0,"stainless")
            for dz in (ph/2-1.3,-(ph/2-1.3)):
                line(o,"plate_screw_%s_%s"%(tag,"t" if dz>0 else "b"),[_add(_add(face,ud,.1),(0,0,1),dz),_add(_add(face,ud,-.3),(0,0,1),dz)],4.5,"stainless")
        else:
            pl=cube(o,"deck_pad_eye_plate_"+tag,(c["a"],c["t"],.5),C,"stainless",bevel_mm=1.5)
            pl.rotation_euler=(0,0,yaw)
            top=(C[0],C[1],.5)
            lp=[_add(_add(top,nh,1.3*math.cos(math.pi*k/12)),(0,0,1),-.15+2.15*math.sin(math.pi*k/12)) for k in range(13)]
            line(o,"pad_eye_loop_"+tag,lp,3.0,"stainless")
            for ds in (2.7,-2.7):
                line(o,"plate_screw_%s_%s"%(tag,"l" if ds>0 else "r"),[_add(_add(top,nh,ds),(0,0,1),-.1),_add(_add(top,nh,ds),(0,0,1),.3)],4.5,"stainless")
    set_dynamic(o,support_surfaces=[],component_rules={
        "topology":"tensioned knitted HDPE shade sail: hypar membrane with catenary edges, hemmed webbing border, corner patches, webbing straps, D-rings, snap hooks, turnbuckles and pad-eye plates",
        "material_slots":{"sail":knit.name,"hem":web.name,"hardware":"stainless"},
        "installation":"high corners to wall pad-eye plates, low corners to deck pad-eye plates; height is the assembled twist and sag of the tensioned sail"})
    return o

def install(register):
    w,d,h=280,260,20
    params={"width":number("width",w,round(w*.85,2),round(w*1.15,2),"Assembled width cm"),
            "depth":number("depth",d,round(d*.85,2),round(d*1.15,2),"Assembled depth cm"),
            "height":number("height",h,round(h*.85,2),round(h*1.15,2),"Assembled height cm"),
            "finish":choice("oak",FIN,"Existing PBR finish")}
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
              "mount":"floor","role":"accessories",
              "clearance_cm":{"front":40,"side":10,"behind":10},
              "support_surfaces":[],
              "description":"Distinct functional topology for canopy_fabric/shade_sail; reference asset only, no safety certification."}
    register("canopy_fabric","shade_sail",generate,params,metadata,
             [{"relation":"floor","description":"Reference clearance and placement only"}],
             catalog_label_params=["width","depth","height","finish"])
