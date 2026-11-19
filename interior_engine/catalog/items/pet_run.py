"""ChatGPT-authored independent geometry pet_run/open.

Round 18 repair: modular powder-coated kennel run with six posts on bolted base plates,
square top/bottom rails, solid round pickets, a framed and braced hinged gate with a
spring-bolt latch, and a tensioned shade canopy over the rear half (open front half).
Round 19: pickets rise through the top rail to ball finials; heavier radiused edges on the
powder-coated tubes; the shade is a sagging woven canvas with rolled hems, panel seams,
grommets and bungee lashings around the top rails and the canopy cross bar.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,soft,line,attach
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.items._night14_contract import install_form

POST=4.0      # square post tube
PLATE=9.0     # base plate footprint (outer edge = bbox edge)
RAIL_L=3.0    # long-side rail tube
RAIL_S=2.8    # short-side rail tube (different so no coplanar faces at corners)
PICKET_MM=7   # picket radius
GAP=9.0       # picket pitch target
FINIAL=4.0    # picket rise above the top-rail centre
SHADE="pet_run_shade_cloth"  # Form-local woven shade cloth (from fabric_ochre, coarser weave)
SHADE_EDGE=7.0        # shade hem inset from the rail centre lines
SHADE_SAG=2.0         # sag of the tensioned cloth between the side rails (x only)
HEM_MM=5              # rolled hem radius: ~1 cm hem

def _shade_cloth():
    """Round 20: knitted HDPE-style shade cloth. Copy of fabric_ochre with a ~1 cm visible weave,
    a desaturated sand/khaki tone, slub mottling and a stronger thread bump."""
    nm="Interior/"+SHADE
    m=bpy.data.materials.get(nm)
    if m is not None:return m
    m=create("fabric_ochre").copy();m.name=nm
    nt=m.node_tree;ns=nt.nodes;lk=nt.links
    # Round 21: the GLB bake tile follows the FIRST noise node's scale; a near-constant first
    # noise widens the tile to 0.6 m so the coarse weave and the slub mottling both survive it.
    first=next((nd for nd in ns if nd.type=="TEX_NOISE"),None)
    if first is not None:first.inputs["Scale"].default_value=1.0
    for nd in list(ns):
        if nd.type=="TEX_WAVE":
            nd.inputs["Scale"].default_value=nd.inputs["Scale"].default_value*.62
            nd.inputs["Distortion"].default_value=.35
        elif nd.type=="VALTORGB":
            el=nd.color_ramp.elements
            el[0].position=.12;el[0].color=rgba("#6F5A3C")
            el[-1].position=.58;el[-1].color=rgba("#BBA073")
            ramp=nd
        elif nd.type=="BUMP":
            nd.inputs["Strength"].default_value=.75;nd.inputs["Distance"].default_value=.0006
            bump=nd
        elif nd.type=="BSDF_PRINCIPLED":
            nd.inputs["Roughness"].default_value=.86
            nd.inputs["Sheen Weight"].default_value=.12
            bsdf=nd
    # Large-scale slub mottling multiplied over the weave so the cloth never reads as a flat board.
    geo=ns.new("ShaderNodeNewGeometry")
    mot=ns.new("ShaderNodeTexNoise");mot.inputs["Scale"].default_value=7.0;mot.inputs["Detail"].default_value=4.0
    lk.new(geo.outputs["Position"],mot.inputs["Vector"])
    rng=ns.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value=.3;rng.inputs["From Max"].default_value=.7
    rng.inputs["To Min"].default_value=.86;rng.inputs["To Max"].default_value=1.06
    lk.new(mot.outputs["Fac"],rng.inputs["Value"])
    mul=ns.new("ShaderNodeMixRGB");mul.blend_type="MULTIPLY";mul.inputs["Fac"].default_value=1.0
    lk.new(ramp.outputs["Color"],mul.inputs["Color1"]);lk.new(rng.outputs["Result"],mul.inputs["Color2"])
    # Coarse basket weave (~2.4 cm repeat) readable at catalog distance: warp x weft sine bands,
    # darkened in the thread crossings and driving the bump so the cloth catches light per tape.
    tapes=[]
    for ax in ("X","Y"):
        wv=ns.new("ShaderNodeTexWave");wv.wave_type="BANDS";wv.bands_direction=ax
        wv.wave_profile="SIN";wv.inputs["Scale"].default_value=20.0  # ~1.6 cm tape pitch
        wv.inputs["Distortion"].default_value=.6;wv.inputs["Detail"].default_value=1.0
        lk.new(geo.outputs["Position"],wv.inputs["Vector"]);tapes.append(wv.outputs["Fac"])
    cross=ns.new("ShaderNodeMath");cross.operation="MULTIPLY"
    lk.new(tapes[0],cross.inputs[0]);lk.new(tapes[1],cross.inputs[1])
    wr=ns.new("ShaderNodeMapRange")
    wr.inputs["To Min"].default_value=.68;wr.inputs["To Max"].default_value=1.12
    lk.new(cross.outputs[0],wr.inputs["Value"])
    mul2=ns.new("ShaderNodeMixRGB");mul2.blend_type="MULTIPLY";mul2.inputs["Fac"].default_value=1.0
    lk.new(mul.outputs["Color"],mul2.inputs["Color1"]);lk.new(wr.outputs["Result"],mul2.inputs["Color2"])
    lk.new(mul2.outputs["Color"],bsdf.inputs["Base Color"])
    bump.inputs["Strength"].default_value=.85;bump.inputs["Distance"].default_value=.0016
    lk.new(cross.outputs[0],bump.inputs["Height"])
    m.diffuse_color=rgba("#9C8460")
    return m

SHADE_UNDER=SHADE+"_under"
def _shade_cloth_under():
    """Round 21: same woven cloth for the underside, a touch lighter so the shadowed face still
    reads as the same sand fabric (not a dark brown board) from low viewpoints."""
    nm="Interior/"+SHADE_UNDER
    m=bpy.data.materials.get(nm)
    if m is not None:return m
    m=_shade_cloth().copy();m.name=nm
    for nd in m.node_tree.nodes:
        if nd.type=="VALTORGB":
            el=nd.color_ramp.elements
            el[0].color=rgba("#B49E77");el[-1].color=rgba("#EADAB6")
    m.diffuse_color=rgba("#CDB892")
    return m

def _powder_coat(frame):
    """Round 20: satin powder-coat sheen on the painted frame (same colour as the chosen body)."""
    if frame not in ("lacquer_sage","lacquer_cream","metal_dark"):return frame
    key="pet_run_powdercoat_"+frame;nm="Interior/"+key
    if bpy.data.materials.get(nm) is None:
        m=create(frame).copy();m.name=nm
        for nd in m.node_tree.nodes:
            if nd.type=="BSDF_PRINCIPLED":
                nd.inputs["Roughness"].default_value=.30
                nd.inputs["Coat Weight"].default_value=.8
                nd.inputs["Coat Roughness"].default_value=.12
            elif nd.type=="BUMP":
                nd.inputs["Strength"].default_value=.16;nd.inputs["Distance"].default_value=.00012
    return key

def _ball(o,name,c,r,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r/100,location=tuple(v/100 for v in c))
    ob=attach(bpy.context.object,o,name);ob.data.materials.append(create(mat))
    for f in ob.data.polygons:f.use_smooth=True
    return ob

def _picket(o,name,x,y,zb,zt,rmm,frame,rise=FINIAL,ball=1.1):
    # Round 21: pickets are welded flush into the top rail (no ball finials). Seen in a
    # perspective front view the side-bay finials stacked into a white "coil" above each post.
    line(o,name,[(x,y,zb),(x,y,zt)],rmm,frame)

def _post(o,name,x,y,h,frame,hw):
    cube(o,name+"_plate",(PLATE,PLATE,.8),(x,y,.4),hw,1.5)
    for k,(dx,dy) in enumerate(((-3,-3),(3,3))):
        cylinder(o,"%s_anchor_%d"%(name,k),.75,.7,(x+dx,y+dy,1.0),hw,12,.6)
    top=h-.6
    cube(o,name,(POST,POST,top-.5),(x,y,(top+.5)/2),frame,6,4)
    cube(o,name+"_cap",(5.4,5.4,1.2),(x,y,h-.6),hw,4.5,4)

def _bay_x(o,name,x0,x1,y,zb,zt,frame,with_bottom=True,with_pickets=True):
    a,b=x0+POST/2-.8,x1-POST/2+.8
    cube(o,name+"_top",(b-a,RAIL_L,RAIL_L),((a+b)/2,y,zt),frame,5,4)
    if with_bottom:
        cube(o,name+"_bottom",(b-a,RAIL_L,RAIL_L),((a+b)/2,y,zb),frame,5,4)
    xs=[]
    if with_pickets:
        s,e=x0+POST/2,x1-POST/2;n=max(2,round((e-s)/GAP))
        for i in range(n):
            x=s+(e-s)*(i+.5)/n;xs.append(x)
            _picket(o,"%s_picket_%d"%(name,i),x,y,zb,zt,PICKET_MM,frame)
    return xs

def _bay_y(o,name,y0,y1,x,zb,zt,frame):
    a,b=y0+POST/2-.8,y1-POST/2+.8
    cube(o,name+"_top",(RAIL_S,b-a,RAIL_S),(x,(a+b)/2,zt),frame,5,4)
    cube(o,name+"_bottom",(RAIL_S,b-a,RAIL_S),(x,(a+b)/2,zb),frame,5,4)
    s,e=y0+POST/2,y1-POST/2;n=max(2,round((e-s)/GAP));ys=[]
    for i in range(n):
        y=s+(e-s)*(i+.5)/n;ys.append(y)
        _picket(o,"%s_picket_%d"%(name,i),x,y,zb,zt,PICKET_MM,frame)
    return ys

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
        # Gate pickets rise 2.5 cm over the 2.4 cm top rail; ball tops stay below the header rail.
        _picket(o,"gate_picket_%d"%i,x,y,pz0,pz1,6,frame,rise=1.2+2.5,ball=1.0)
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
    frame,hw=_powder_coat(p["body"]),p["trim"]
    _shade_cloth();_shade_cloth_under()
    xc,yc=w/2-PLATE/2,d/2-PLATE/2
    zb,zt=6.0,h-6.0
    posts=[(sx*xc,sy*yc) for sx in (-1,1) for sy in (-1,1)]+[(0,-yc),(0,yc),(-xc,0),(xc,0)]
    for i,(x,y) in enumerate(posts):
        _post(o,"post_%d"%i,x,y,h,frame,hw)
    # Long sides: rear fully fenced; front has a fixed left bay and a gated right bay.
    rear_xs=_bay_x(o,"rear_left",-xc,0,yc,zb,zt,frame)+_bay_x(o,"rear_right",0,xc,yc,zb,zt,frame)
    _bay_x(o,"front_left",-xc,0,-yc,zb,zt,frame)
    _bay_x(o,"front_gate_header",0,xc,-yc,zb,zt,frame,with_bottom=False,with_pickets=False)
    _gate(o,0,xc,-yc,h,frame,hw)
    side_ys=[]
    for s,nm in ((-1,"left"),(1,"right")):
        _bay_y(o,nm+"_front",-yc,0,s*xc,zb,zt,frame)
        side_ys=_bay_y(o,nm+"_rear",0,yc,s*xc,zb,zt,frame)
    # Canopy support bar between the side mid posts, then a shade canvas over the rear half.
    a=-xc+POST/2-.8
    cube(o,"canopy_cross_bar",(2*-a,2.6,2.6),(0,0,zt),frame,5,4)
    _shade(o,xc,yc,zt,rear_xs,side_ys,hw)
    return o

def _gaps(vals,lo,hi,every=3):
    """Lashing positions midway between neighbouring pickets, every few gaps, inside [lo,hi]."""
    vals=sorted(vals);mids=[(a+b)/2 for a,b in zip(vals,vals[1:]) if b-a<GAP*1.25]  # skip gaps spanning a post
    mids=[m for m in mids if lo<=m<=hi]
    if not mids:return []
    k=len(mids);step=max(1,round(k/max(1,round(k/every))))
    pick=mids[step//2::step]
    return pick

def _bump(t,anchors):
    """0 at every anchor, 1 midway between neighbouring anchors (scalloped edge between ties)."""
    for a,b in zip(anchors,anchors[1:]):
        if a<=t<=b and b>a:return math.sin(math.pi*(t-a)/(b-a))
    return 0.0

def _shade(o,xc,yc,zt,rear_xs,side_ys,hw):
    """Round 21: a real tensioned fabric shade over the rear half. The cloth is held on all four
    sides by bungee lashings (rear rail, canopy cross bar, both side rails) and by four corner
    straps tied round the corner and mid posts; it droops ~3 cm in the middle and scallops
    slightly between neighbouring tie points. Woven cloth on the top face, a matching lighter
    woven cloth on the underside, a rolled hem, edge stitching and ringed grommets."""
    E=SHADE_EDGE
    x0,x1,y0,y1=-xc+E,xc-E,E,yc-E
    z0=zt+RAIL_L/2+.8           # tie line, just above the rail tops
    gq=E+2.6                    # grommets sit just inside the hem
    tx=_gaps(rear_xs,x0+6,x1-6)
    ty=_gaps(side_ys,y0+6,y1-6,2)
    ax=[x0]+tx+[x1];ay=[y0]+ty+[y1]
    SAG,SCAL,BAND=3.0,1.3,12.0
    def zf(x,y):
        u=(x-x0)/(x1-x0);v=(y-y0)/(y1-y0)
        body=SAG*math.sin(math.pi*min(1,max(0,u)))*math.sin(math.pi*min(1,max(0,v)))
        wy=max(0.0,1-min(y-y0,y1-y)/BAND)**2;wx=max(0.0,1-min(x-x0,x1-x)/BAND)**2
        return z0-body-SCAL*(wy*_bump(x,ax)+wx*_bump(y,ay))
    nx,ny=96,24
    verts=[];faces=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx;y=y0+(y1-y0)*j/ny
            verts.append((x/100,y/100,zf(x,y)/100))
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;faces.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new("shade_canopy");me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new("shade_canopy",me);bpy.context.collection.objects.link(ob)
    attach(ob,o,"shade_canopy")
    me.materials.append(create(SHADE));me.materials.append(create(SHADE_UNDER))
    sol=ob.modifiers.new("canvas_thickness","SOLIDIFY");sol.thickness=.004;sol.offset=-1;sol.use_even_offset=True
    sol.material_offset=1;sol.material_offset_rim=0
    ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    for f in me.polygons:f.use_smooth=True
    def edge_pts(inset,dz,n=72):
        a0,a1,b0,b1=x0+inset,x1-inset,y0+inset,y1-inset
        m=max(8,n//3)
        ring=[(a0+(a1-a0)*t/n,b0) for t in range(n)]+[(a1,b0+(b1-b0)*t/m) for t in range(m)]
        ring+=[(a1-(a1-a0)*t/n,b1) for t in range(n)]+[(a0,b1-(b1-b0)*t/m) for t in range(m)]
        pts=[(x,y,zf(x,y)+dz) for x,y in ring]
        return pts+[pts[0]]
    # Rolled hem (~1 cm) following the scalloped edge, and a stitch line just inside it.
    line(o,"shade_hem",edge_pts(0,-.2),HEM_MM,SHADE)
    line(o,"shade_hem_stitch",edge_pts(4.5,.08),1.6,SHADE)
    def grommet(name,gx,gy):
        zs=zf(gx,gy)
        ring=[(gx+.85*math.cos(2*math.pi*t/12),gy+.85*math.sin(2*math.pi*t/12),zs+.12) for t in range(12)]
        line(o,name+"_grommet",ring+[ring[0]],2.2,hw)
        return zs
    def lash(name,axis,along,gq,rail_q,rail_z,half,sgn):
        # Closed bungee loop: down through the grommet, over and around the square rail.
        gx,gy=(along,gq) if axis=="x" else (gq,along)
        zs=grommet(name,gx,gy)
        r=half+.4
        qz=[(gq,zs+.35),(rail_q-sgn*r,rail_z+r),(rail_q+sgn*r,rail_z+r),(rail_q+sgn*r,rail_z-r),
            (rail_q-sgn*r,rail_z-r),(gq,zs-.85)]
        pts=[(along,q,z) if axis=="x" else (q,along,z) for q,z in qz]
        line(o,name+"_bungee",pts+[pts[0]],3,"rubber_black")
    for k,x in enumerate(tx):
        lash("shade_tie_rear_%d"%k,"x",x,yc-gq,yc,zt,RAIL_L/2,1)
        lash("shade_tie_bar_%d"%k,"x",x,gq,0,zt,1.3,-1)
    for s,nm in ((-1,"left"),(1,"right")):
        for k,y in enumerate(ty):
            lash("shade_tie_%s_%d"%(nm,k),"y",y,s*(xc-gq),s*xc,zt,RAIL_S/2,s)
    # Corner straps: each canopy corner is tied round the post it sits beside (corner posts at the
    # rear, the side mid posts at the open front edge), just under the post cap.
    r=POST/2+.25;zp=z0+.3
    for sx in (-1,1):
        for py,sy in ((yc,-1),(0,1)):
            px=sx*xc;cx,cy=(x0 if sx<0 else x1),(y1 if sy<0 else y0)
            gx,gy=cx-sx*2.6,cy+sy*2.6
            nmc="shade_corner_%s_%s"%("l" if sx<0 else "r","rear" if sy<0 else "front")
            zs=grommet(nmc,gx,gy)
            loop=[(px-r,py-r,zp),(px+r,py-r,zp),(px+r,py+r,zp),(px-r,py+r,zp)]
            line(o,nmc+"_post_loop",loop+[loop[0]],3,"rubber_black")
            line(o,nmc+"_strap",[(px-sx*r,py+sy*r,zp),(gx,gy,zs+.1)],3,"rubber_black")

def install(register):
    install_form(register,"pet_run","open",open,[230, 170, 150],"ChatGPT-authored distinct topology for pet_run/open; geometry is a visual reference, not a safety-certified product",role="equipment")
