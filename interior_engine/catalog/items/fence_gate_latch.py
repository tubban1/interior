"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model.

Round-27 rebuild (Claude): the hardware alone, at true size. The item is a heavy-duty lockable box
slide-bolt for gates, shown mounted. There is no stub timber context.
Gate half (left): a 4.5 mm powder-coated steel mounting plate (12 cm tall strap) carrying a cast
box housing. The housing has a front slot, rounded cast end bosses and a 16 mm zinc-plated bolt.
The pull handle is a stem with a collar and a mushroom knob, with a padlock tab on the stem.
The padlock staple tab is on the housing boss.
Post half (right): a matching 4.5 mm keeper plate with a cast keeper block that receives the bolt.
The two plates sit side by side with a 14 mm gate-to-post clearance. The bolt is shot across the
gap into the keeper, and a brass padlock locks the handle tab to the staple.
Pan-head screws: six on the gate plate and four on the keeper.
`body` is the housing, plate and keeper finish (Form-local fine-texture powder coat; oak uses the
close oak). `trim` is the handle, knob and hasp tabs. The back (mounting) plane is +Y and the
front is -Y.
"""
import math
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.items._night14_contract import install_form

def _oak_close():
    """Stock oak copied and retuned for a close product shot (used only for body=oak)."""
    key="Interior/oak_fgl_r22_close"
    m=bpy.data.materials.get(key)
    if m is not None:return m
    m=create("oak").copy();m.name=key
    for n in m.node_tree.nodes:
        if n.type=="TEX_WAVE":
            n.inputs["Scale"].default_value=64.0
            n.inputs["Distortion"].default_value=11.0
    return m

_POWDER={"lacquer_sage":("#717D68","#78846E"),"lacquer_cream":("#DCD3C1","#E2DAC9"),
         "metal_dark":("#272725","#2D2D2A")}

def _powder(body):
    """Fine-texture powder coat: object-space orange peel (~0.4 mm) bump, a +-5 % broad tonal
    drift in base colour, satin roughness. Object coordinates avoid any UV stretching."""
    if body=="oak":return _oak_close()
    key="Interior/powdercoat_fgl_r27_"+body
    m=bpy.data.materials.get(key)
    if m is not None:return m
    lo,hi=_POWDER[body]
    m=bpy.data.materials.new(key);m.use_nodes=True
    m.diffuse_color=rgba(lo);m.roughness=.52;m.metallic=0
    ns=m.node_tree.nodes;ns.clear();lk=m.node_tree.links
    out=ns.new("ShaderNodeOutputMaterial");out.location=(900,0)
    p=ns.new("ShaderNodeBsdfPrincipled");p.location=(600,0)
    p.inputs["Roughness"].default_value=.52;p.inputs["Metallic"].default_value=0.0
    p.inputs["Coat Weight"].default_value=.12;p.inputs["Coat Roughness"].default_value=.35
    tc=ns.new("ShaderNodeTexCoord");tc.location=(-800,0)
    drift=ns.new("ShaderNodeTexNoise");drift.location=(-500,150)
    drift.inputs["Scale"].default_value=30.0;drift.inputs["Detail"].default_value=3.0
    lk.new(tc.outputs["Object"],drift.inputs["Vector"])
    ramp=ns.new("ShaderNodeValToRGB");ramp.location=(-250,150)
    ramp.color_ramp.elements[0].position=.3;ramp.color_ramp.elements[0].color=rgba(lo)
    ramp.color_ramp.elements[1].position=.7;ramp.color_ramp.elements[1].color=rgba(hi)
    lk.new(drift.outputs["Fac"],ramp.inputs["Fac"])
    lk.new(ramp.outputs["Color"],p.inputs["Base Color"])
    peel=ns.new("ShaderNodeTexNoise");peel.location=(-500,-200)
    peel.inputs["Scale"].default_value=2500.0;peel.inputs["Detail"].default_value=2.0
    lk.new(tc.outputs["Object"],peel.inputs["Vector"])
    bump=ns.new("ShaderNodeBump");bump.location=(300,-200)
    bump.inputs["Strength"].default_value=.10;bump.inputs["Distance"].default_value=.00025
    lk.new(peel.outputs["Fac"],bump.inputs["Height"])
    lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    lk.new(p.outputs["BSDF"],out.inputs["Surface"])
    return m

def _cell_prism(o,part,ys,zs,filled,x0,x1,mat,bevel_mm=2.0):
    """Extrude a YZ cross-section made of filled grid cells (ys x zs breaks, cm) along X.
    Caps and walls are quads that share grid vertices: manifold, with no T-junctions and no
    degenerate triangles. The angle-limited bevel rounds only real corners."""
    bm=bmesh.new();V={}
    def v(e,i,j):
        k=(e,i,j)
        if k not in V:V[k]=bm.verts.new(((x0 if e==0 else x1)/100,ys[i]/100,zs[j]/100))
        return V[k]
    for (i,j) in filled:
        for e in (0,1):bm.faces.new((v(e,i,j),v(e,i+1,j),v(e,i+1,j+1),v(e,i,j+1)))
        for (di,dj),(p,q) in (((-1,0),((i,j),(i,j+1))),((1,0),((i+1,j),(i+1,j+1))),
                              ((0,-1),((i,j),(i+1,j))),((0,1),((i,j+1),(i+1,j+1)))):
            if (i+di,j+dj) in filled:continue
            bm.faces.new((v(0,*p),v(0,*q),v(1,*q),v(1,*p)))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(part);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    me.materials.append(mat)
    bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=3
    bv.limit_method="ANGLE";bv.angle_limit=math.radians(30)
    ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    return ob

def _plate(o,part,x0,x1,z0,z1,y0,y1,rad,mat,bevel_mm=1.5):
    """Mounting plate: rounded-corner rectangle in XZ, thickness along Y (cm)."""
    pts=[]
    for cx,cz,a0 in ((x1-rad,z0+rad,-90),(x1-rad,z1-rad,0),(x0+rad,z1-rad,90),(x0+rad,z0+rad,180)):
        for k in range(9):
            t=math.radians(a0+k*90/8)
            pts.append((cx+rad*math.cos(t),cz+rad*math.sin(t)))
    bm=bmesh.new()
    a=[bm.verts.new((x/100,y0/100,z/100)) for x,z in pts]
    b=[bm.verts.new((x/100,y1/100,z/100)) for x,z in pts]
    n=len(pts)
    for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(a);bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(part);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    me.materials.append(mat)
    for poly in me.polygons:poly.use_smooth=abs(poly.normal[1])<.5
    bv=ob.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=3
    bv.limit_method="ANGLE";bv.angle_limit=math.radians(30)
    ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    return ob

def _ycyl(o,name,r,y0,y1,x,z,mat,verts=32,bev=1.0):
    c=cylinder(o,name,r,abs(y1-y0),(x,(y0+y1)/2,z),mat,verts,bev)
    c.rotation_euler[0]=math.pi/2
    return c

def _xcyl(o,name,r,x0,x1,y,z,mat,verts=32,bev=1.0):
    c=cylinder(o,name,r,x1-x0,((x0+x1)/2,y,z),mat,verts,bev)
    c.rotation_euler[1]=math.pi/2
    return c

def _assign(ob,mat):
    ob.data.materials.clear();ob.data.materials.append(mat)
    return ob

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 body,trim=p["body"],p["trim"]
 sx,sy,sz=w/18.,d/9.,h/12.
 X=lambda v:v*sx
 Y=lambda v:v*sy
 Z=lambda v:v*sz
 ryz=min(sy,sz);rxz=min(sx,sz)
 coat=_powder(body)
 steel="stainless"                              # zinc-plated bolt, screws, shackle
 hw=trim if trim!="oak" else "metal_dark"       # handle/tab metal (an oak trim gives an oak knob)
 knob_mat=trim

 back=Y(4.5);pl_t=Y(.45)                        # 4.5 mm plates on the mounting plane (+Y)
 pl_front=back-pl_t
 # --- Gate half --------------------------------------------------------------------------
 _plate(o,"gate_mounting_plate",X(-9.0),X(1.6),0.0,h,pl_front,back,1.5*rxz,coat)
 zc=Z(6.0)
 hy0=pl_front+Y(.05)                            # housing back sinks 0.5 mm into the plate
 # Slotted cast housing section: walls, front lips around the handle slot, closed back.
 ys=[Y(-.2),Y(.8),Y(3.3),hy0];zs=[Z(3.4),Z(4.4),Z(5.1),Z(6.9),Z(7.6),Z(8.6)]
 cells={(0,0),(1,0),(2,0),(0,1),(2,1),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)}
 _cell_prism(o,"bolt_housing_slotted_body",ys,zs,cells,X(-7.8),X(1.0),coat,2.5)
 for nm,x0,x1 in (("housing_end_boss",-8.3,-7.6),("housing_bolt_guide_boss",.8,1.5)):
  _assign(cube(o,nm,(X(x1-x0),hy0-Y(-.35),Z(5.5)),(X((x0+x1)/2),(hy0+Y(-.35))/2,zc),"metal_dark",3.0),coat)

 by=Y(2.05);rb=.8*ryz                           # 16 mm bolt
 _xcyl(o,"sliding_bolt_16mm",rb,X(-7.0),X(6.6),by,zc,steel,40,2.0)

 hx=X(-.6)                                      # handle in the shot (locked) position
 _ycyl(o,"handle_stem",.55*rxz,by,Y(-2.45),hx,zc,hw,28,1.0)
 _ycyl(o,"handle_collar",.8*rxz,Y(-2.0),Y(-2.45),hx,zc,hw,32,1.2)
 _ycyl(o,"handle_mushroom_knob",1.25*rxz,Y(-2.4),-d/2,hx,zc,knob_mat,40,4.5)

 # Padlock tabs: one on the handle stem, one on the guide boss; holes on a common X axis.
 tab=.4*sx
 cube(o,"handle_padlock_tab",(tab,Y(1.3),Z(2.2)),(X(-.1),Y(-1.65),Z(5.1)),hw,1.2)
 cube(o,"housing_padlock_staple",(tab,Y(2.2),Z(1.6)),(X(1.15),Y(-1.2),Z(4.8)),hw,1.2)

 # --- Post half ---------------------------------------------------------------------------
 _plate(o,"post_keeper_plate",X(3.0),X(9.0),0.0,h,pl_front,back,1.5*rxz,coat)
 _assign(_xcyl(o,"keeper_bolt_socket_collar",1.05*ryz,X(3.65),X(4.2),by,zc,"metal_dark",40,1.5),coat)
 _assign(cube(o,"cast_keeper_block",(X(3.6),hy0-Y(.4),Z(3.6)),(X(5.8),(hy0+Y(.4))/2,zc),"metal_dark",3.0),coat)

 # --- Brass padlock locking handle tab to staple ---------------------------------------------
 ly=Y(-1.65)
 cx,cz0,r=X(.55),Z(3.45),1.25*rxz
 pts=[(cx-r,ly,Z(2.9))]+[(cx-r*math.cos(math.radians(a)),ly,cz0+r*math.sin(math.radians(a)))
                        for a in range(0,181,12)]+[(cx+r,ly,Z(2.9))]
 line(o,"padlock_shackle",pts,3.0*rxz,steel)
 cube(o,"padlock_body",(X(3.4),Y(1.4),Z(2.8)),(X(.55),ly,Z(1.9)),"brass",3.5)
 _ycyl(o,"padlock_keyway",.28*rxz,ly-Y(.75),ly-Y(.6),X(.55),Z(1.5),"metal_dark",20,.3)

 # --- Pan-head fixing screws ----------------------------------------------------------------
 sr=.45*rxz
 scr=[(-8.0,1.0),(-8.0,11.0),(-3.7,1.0),(-3.7,11.0),(.6,1.0),(.6,11.0),
      (4.0,1.0),(8.0,1.0),(4.0,11.0),(8.0,11.0)]
 for i,(x,z) in enumerate(scr):
  _ycyl(o,"fixing_screw_%d"%i,sr,pl_front+Y(.03),pl_front-Y(.28),X(x),Z(z),steel,24,1.2)
 return o

def install(register):
 install_form(register,"fence_gate_latch","manual",manual,[18, 9, 12],'Manual gate latch with keeper, striker and bolt',role='equipment')
