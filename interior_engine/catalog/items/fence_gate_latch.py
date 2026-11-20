"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model.

Round-22 repair (Claude): hardware product shot of a heavy barrel bolt on a picket gate edge.
Left: the closing edge of a painted picket gate -- a dog-eared picket board butted against a
full-height closing stile (finish = `body`, even satin paint, eased top). Right: a square oak
gate post with a hipped (weathered) top carrying the keeper. Every member stands on the floor
and ends in a finished top; no floating or stubby cut members.
Oak uses a Form-local copy of the stock oak (as picnic_table does) with irregular, softer
latewood and a broad tonal figure, so the close-up does not read as even pinstripes; sawn
tops use a Form-local end-grain ring material. Front face is -Y.
"""
import math
import bpy,bmesh
from interior_engine.catalog.modeling import root,cube,cylinder,attach
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.items._night14_contract import install_form

def _screw(o,name,x,y_face,z,mat,rad=.3):
    s=cylinder(o,name,rad,.24,(x,y_face-.08,z),mat,20,.4)
    s.rotation_euler[0]=math.pi/2
    return s

def _xcyl(o,name,r,x0,x1,y,z,mat,verts=32,bev=1.0):
    c=cylinder(o,name,r,x1-x0,((x0+x1)/2,y,z),mat,verts,bev)
    c.rotation_euler[1]=math.pi/2
    return c

def _end_grain(key,axis,pith,species="oak"):
    """Sawn end grain: growth rings around the member's grain axis (object space, metres),
    pith offset from the section centre, plus open pores."""
    key="Interior/%s_fgl_r21_end_%s"%(species,key)
    m=bpy.data.materials.get(key)
    if m is not None:return m
    late,early={"oak":("#8A6240","#C9A272"),"walnut":("#4A3020","#7A5640")}[species]
    m=bpy.data.materials.new(key);m.use_nodes=True
    m.diffuse_color=rgba(early);m.roughness=.62
    ns=m.node_tree.nodes;ns.clear();lk=m.node_tree.links
    out=ns.new("ShaderNodeOutputMaterial");out.location=(900,0)
    p=ns.new("ShaderNodeBsdfPrincipled");p.location=(650,0)
    p.inputs["Roughness"].default_value=.62
    tc=ns.new("ShaderNodeTexCoord");tc.location=(-900,0)
    sub=ns.new("ShaderNodeVectorMath");sub.operation="SUBTRACT";sub.location=(-700,0)
    sub.inputs[1].default_value=pith
    lk.new(tc.outputs["Object"],sub.inputs[0])
    mask=ns.new("ShaderNodeVectorMath");mask.operation="MULTIPLY";mask.location=(-520,0)
    mask.inputs[1].default_value=tuple(0.0 if i==axis else 1.0 for i in range(3))
    lk.new(sub.outputs["Vector"],mask.inputs[0])
    rings=ns.new("ShaderNodeTexWave");rings.location=(-300,120)
    rings.wave_type="RINGS";rings.rings_direction="SPHERICAL";rings.wave_profile="SAW"
    rings.inputs["Scale"].default_value=62.0       # ~5 mm growth-ring spacing
    rings.inputs["Distortion"].default_value=1.6
    rings.inputs["Detail"].default_value=2.0
    rings.inputs["Detail Scale"].default_value=1.4
    lk.new(mask.outputs["Vector"],rings.inputs["Vector"])
    ramp=ns.new("ShaderNodeValToRGB");ramp.location=(-60,120)
    e=ramp.color_ramp.elements
    e[0].position=.0;e[0].color=rgba(early)
    e[1].position=.70;e[1].color=rgba(early)
    e2=ramp.color_ramp.elements.new(.9);e2.color=rgba(late)
    lk.new(rings.outputs["Fac"],ramp.inputs["Fac"])
    pores=ns.new("ShaderNodeTexNoise");pores.location=(-300,-200)
    pores.inputs["Scale"].default_value=1400.0;pores.inputs["Detail"].default_value=2.0
    lk.new(tc.outputs["Object"],pores.inputs["Vector"])
    pr=ns.new("ShaderNodeValToRGB");pr.location=(-60,-200)
    pr.color_ramp.elements[0].position=.58;pr.color_ramp.elements[0].color=(1,1,1,1)
    pr.color_ramp.elements[1].position=.72;pr.color_ramp.elements[1].color=rgba("#B09A86")
    lk.new(pores.outputs["Fac"],pr.inputs["Fac"])
    mix=ns.new("ShaderNodeMix");mix.location=(300,60);mix.data_type="RGBA";mix.blend_type="MULTIPLY"
    mix.inputs["Factor"].default_value=1.0
    lk.new(ramp.outputs["Color"],mix.inputs[6]);lk.new(pr.outputs["Color"],mix.inputs[7])
    lk.new(mix.outputs[2],p.inputs["Base Color"])
    bump=ns.new("ShaderNodeBump");bump.location=(400,-220)
    bump.inputs["Strength"].default_value=.18;bump.inputs["Distance"].default_value=.0002
    lk.new(pores.outputs["Fac"],bump.inputs["Height"])
    lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    lk.new(p.outputs["BSDF"],out.inputs["Surface"])
    return m

def _timber(o,part,size,center,face_mat,end_mat,axis,bevel=1.5):
    """Timber member: long faces in `face_mat`; the two cut ends (normal along `axis`)
    in `end_mat` (None keeps one material, e.g. painted or steel members)."""
    ob=cube(o,part,size,center,"oak",bevel)
    ob.data.materials[0]=face_mat
    if end_mat is not None:
        ob.data.materials.append(end_mat)
        for poly in ob.data.polygons:
            if abs(poly.normal[axis])>.9:poly.material_index=1
    return ob

def _oak_close():
    """Stock oak copied and retuned for a close product shot: irregular, softer latewood
    lines, wider heartwood tone range and a broad low-frequency figure multiplier."""
    key="Interior/oak_fgl_r22_close"
    m=bpy.data.materials.get(key)
    if m is not None:return m
    m=create("oak").copy();m.name=key
    ns=m.node_tree.nodes;lk=m.node_tree.links
    woodmap=None
    for n in ns:
        if n.type=="VECT_MATH" and n.operation=="MULTIPLY" and abs(n.inputs[1].default_value[0]-.035)<1e-4:
            woodmap=n
        if n.type=="TEX_WAVE":
            n.inputs["Scale"].default_value=64.0
            n.inputs["Distortion"].default_value=11.0
            n.inputs["Detail"].default_value=4.0
            n.inputs["Detail Scale"].default_value=2.4
        if n.type=="VALTORGB":
            els=n.color_ramp.elements
            if n.color_ramp.interpolation=="EASE":
                c=els[0].color;els[0].color=tuple(v+(1-v)*.45 for v in c[:3])+(1.0,)
                els[1].position=.24
            elif abs(els[0].position-.32)<1e-3 and abs(els[1].position-.70)<1e-3:
                els[0].color=rgba("#A47A4C");els[1].color=rgba("#D5B284")
                els[0].position=.26;els[1].position=.76
    p=next(n for n in ns if n.type=="BSDF_PRINCIPLED")
    src=p.inputs["Base Color"].links[0].from_socket
    fig=ns.new("ShaderNodeTexNoise");fig.location=(150,520)
    fig.inputs["Scale"].default_value=7.0;fig.inputs["Detail"].default_value=2.0
    if woodmap is not None:lk.new(woodmap.outputs["Vector"],fig.inputs["Vector"])
    fr=ns.new("ShaderNodeValToRGB");fr.location=(330,520)
    fr.color_ramp.elements[0].position=.30;fr.color_ramp.elements[0].color=(.86,.84,.82,1)
    fr.color_ramp.elements[1].position=.72;fr.color_ramp.elements[1].color=(1,1,1,1)
    lk.new(fig.outputs["Fac"],fr.inputs["Fac"])
    mx=ns.new("ShaderNodeMix");mx.location=(520,300);mx.data_type="RGBA";mx.blend_type="MULTIPLY"
    mx.inputs["Factor"].default_value=1.0
    lk.new(src,mx.inputs[6]);lk.new(fr.outputs["Color"],mx.inputs[7])
    lk.new(mx.outputs[2],p.inputs["Base Color"])
    return m

def _satin(name):
    """Even satin paint: stock lacquer with the speckle ramp collapsed to one tone and only a
    whisper of bump, so painted timber reads smooth instead of blotchy."""
    if not name.startswith("lacquer_"):return create(name)
    key="Interior/%s_fgl_r22_satin"%name
    m=bpy.data.materials.get(key)
    if m is not None:return m
    m=create(name).copy();m.name=key
    tone={"lacquer_sage":("#8C9882","#909C86"),"lacquer_cream":("#E8E0D1","#ECE4D6")}.get(name)
    for n in m.node_tree.nodes:
        if n.type=="VALTORGB" and tone:
            n.color_ramp.elements[0].color=rgba(tone[0]);n.color_ramp.elements[1].color=rgba(tone[1])
        if n.type=="TEX_NOISE":n.inputs["Detail"].default_value=0.0
        if n.type=="BUMP":n.inputs["Strength"].default_value=.02
        if n.type=="BSDF_PRINCIPLED":n.inputs["Roughness"].default_value=.40
    return m

def _mesh(o,part,verts,faces,mats,bevel_mm=2.0):
    """Closed convex member from verts (cm). mats[0] on long faces; mats[1] (if given) on faces
    whose normal is mostly vertical (sawn end grain on tops and slopes)."""
    me=bpy.data.meshes.new(part)
    me.from_pydata([tuple(c/100 for c in v) for v in verts],[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
    for mt in mats:me.materials.append(mt)
    if len(mats)>1:
        for poly in me.polygons:
            if abs(poly.normal[2])>.5:poly.material_index=1
    b=ob.modifiers.new("real_edge_radius","BEVEL");b.width=bevel_mm/1000;b.segments=3
    ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    return ob

def _hip_post(o,part,x0,x1,y0,y1,h,shoulder,inset,mats,bevel_mm=2.0):
    """Square post with a hipped weathering top: walls up to `shoulder`, four slopes up to a
    small flat at h inset by `inset`."""
    v=[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),
       (x0,y0,shoulder),(x1,y0,shoulder),(x1,y1,shoulder),(x0,y1,shoulder),
       (x0+inset,y0+inset,h),(x1-inset,y0+inset,h),(x1-inset,y1-inset,h),(x0+inset,y1-inset,h)]
    f=([(3,2,1,0)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
       +[(4+i,4+(i+1)%4,8+(i+1)%4,8+i) for i in range(4)]+[(8,9,10,11)])
    return _mesh(o,part,v,f,mats,bevel_mm)

def _dog_ear_board(o,part,x0,x1,y0,y1,h,ear,mats,bevel_mm=2.0):
    """Picket board with classic 45-degree dog-ear top corners, extruded along Y."""
    xz=[(x0,0),(x1,0),(x1,h-ear),(x1-ear,h),(x0+ear,h),(x0,h-ear)]
    n=len(xz)
    v=[(x,y0,z) for x,z in xz]+[(x,y1,z) for x,z in xz]
    f=[tuple(range(n)),tuple(n+i for i in reversed(range(n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    return _mesh(o,part,v,f,mats,bevel_mm)

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 sx,sy,sz=w/18.,d/9.,h/12.
 wood=b=="oak"

 # --- Layout (default cm): timber front faces at y=-1.5; hardware stands proud -----------
 face_y=-d/2+3.0*sy
 post_x0=w/2-6.0*sx                          # square oak gate post: 6 x 6, hipped top
 gap=.8*sx                                   # gate-to-post clearance
 leaf_x1=post_x0-gap                         # closing edge of the gate leaf
 st_w=4.5*sx                                 # closing stile, 2x4 profile on edge (4.5 x 3.8)
 st_x0=leaf_x1-st_w
 st_d=3.8*sy
 oak=_oak_close()

 # Gate post: oak long faces; sawn end grain on the hipped weathering slopes and top flat.
 _hip_post(o,"gate_post",post_x0,w/2,face_y,d/2,h,h-1.4*sz,2.2*min(sx,sy),
           [oak,_end_grain("post",2,(-.06*sx,.09*sy,0.))],2.0)

 # Gate leaf edge: full-height closing stile with an eased top and a dog-eared picket board
 # butted into it (front 1 mm behind the stile face); both stand on the floor.
 if wood:
  lm=[oak,_end_grain("stile",2,(-.05*sx,.07*sy,0.))]
 else:
  lm=[_satin(b)]                             # painted (or steel) gate: one even finish
 _timber(o,"gate_closing_stile",(st_w,st_d,h),((st_x0+leaf_x1)/2,face_y+st_d/2,h/2),
         lm[0],lm[1] if len(lm)>1 else None,2,3.0)
 bd_y0=face_y+.1;bd_y1=bd_y0+1.9*sy
 _dog_ear_board(o,"gate_picket_board",-w/2,st_x0+.05,bd_y0,bd_y1,h,1.6*min(sx,sz),lm,2.5)

 # --- Heavy barrel bolt (hero) -----------------------------------------------------------
 zb=h/2
 r=.55*min(sx,sz)                            # 11 mm bolt
 R=r+.28                                     # barrel / keeper tube
 pl_t=.3
 pl_y=face_y-pl_t/2+.15                      # plate sinks 1.5 mm into the stile, 0.5 mm into the rail
 pl_front=pl_y-pl_t/2
 by=pl_front-R+.12

 bp_x0,bp_x1=leaf_x1-10.5*sx,leaf_x1-.5*sx   # 10 cm backplate across rail and stile
 bp_h=3.4*sz
 cube(o,"bolt_backplate",(bp_x1-bp_x0,pl_t,bp_h),((bp_x0+bp_x1)/2,pl_y,zb),t,.8)
 hx=bp_x0+.62*(bp_x1-bp_x0)
 slot=.65*sx
 _xcyl(o,"bolt_barrel_rear",R,bp_x0+.3*sx,hx-slot,by,zb,t,32,1.2)
 _xcyl(o,"bolt_barrel_front",R,hx+slot,bp_x1-.15*sx,by,zb,t,32,1.2)

 kp_x0,kp_x1=post_x0+.4*sx,post_x0+3.6*sx
 kp_h=3.0*sz
 cube(o,"keeper_plate",(kp_x1-kp_x0,pl_t,kp_h),((kp_x0+kp_x1)/2,face_y-pl_t/2+.05,zb),t,.8)
 kt_x0,kt_x1=kp_x0+.2*sx,kp_x0+1.9*sx
 _xcyl(o,"keeper_tube",R,kt_x0,kt_x1,by,zb,t,32,1.2)

 _xcyl(o,"sliding_horizontal_bolt",r,bp_x0+.6*sx,kt_x1-.4*sx,by,zb,t,32,1.0)

 knob_t=.6
 stem_y0,stem_y1=by,-d/2+knob_t-.05
 stem=cylinder(o,"handle_stem",.32*min(sx,sz),stem_y0-stem_y1,(hx,(stem_y0+stem_y1)/2,zb),t,20,.6)
 stem.rotation_euler[0]=math.pi/2
 knob=cylinder(o,"handle_knob",.85*min(sx,sz),knob_t,(hx,-d/2+knob_t/2,zb),t,32,1.5)
 knob.rotation_euler[0]=math.pi/2

 sz_off=bp_h/2-.45*sz
 for i,x in enumerate((bp_x0+.45*sx,hx,bp_x1-.4*sx)):
  for j,s in enumerate((1,-1)):
   _screw(o,"backplate_screw_%d_%d"%(i,j),x,pl_front,zb+s*sz_off,t,.24)
 kp_front=face_y-pl_t+.05
 for j,s in enumerate((1,-1)):
  _screw(o,"keeper_screw_%d"%j,kp_x1-.55*sx,kp_front,zb+s*(kp_h/2-.5*sz),t,.24)

 return o

def install(register):
 install_form(register,"fence_gate_latch","manual",manual,[18, 9, 12],'Manual gate latch with keeper, striker and bolt',role='equipment')
