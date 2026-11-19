"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model.

Round-20 repair (Claude): hardware product shot. The barrel bolt is the hero, mounted on
short, believable timber offcuts: on the left a section of a close-boarded gate leaf (a
95x45-style horizontal rail screwed onto two vertical pales, finish = `body`, with raw sawn
end grain on every cut end), on the right a heavier square oak gate-post offcut carrying the
keeper. Cut ends use a Form-local end-grain material (growth rings around the grain axis);
the post and pales use a Form-local oak variant whose long grain runs vertically.
Front face is -Y.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.materials.pbr import create,rgba
from interior_engine.catalog.items._night14_contract import install_form

def _screw(o,name,x,y_face,z,mat,rad=.3):
    s=cylinder(o,name,rad,.24,(x,y_face-.08,z),mat,20,.4)
    s.rotation_euler[0]=math.pi/2
    return s

def _back_screw(o,name,x,y_face,z,mat,rad=.24):
    s=cylinder(o,name,rad,.24,(x,y_face+.08,z),mat,20,.4)
    s.rotation_euler[0]=math.pi/2
    return s

def _xcyl(o,name,r,x0,x1,y,z,mat,verts=32,bev=1.0):
    c=cylinder(o,name,r,x1-x0,((x0+x1)/2,y,z),mat,verts,bev)
    c.rotation_euler[1]=math.pi/2
    return c

def _vertical_grain(name):
    """Copy of a stock wood whose long grain runs along Z (posts, pales) instead of X."""
    key="Interior/%s_fgl_r20_vertical"%name
    m=bpy.data.materials.get(key)
    if m is not None:return m
    m=create(name).copy();m.name=key
    # Feed the whole stock wood network a (z,y,x) permuted position: identical figure,
    # latewood and pores, rotated 90 degrees about Y so the long grain runs vertically.
    nt=m.node_tree;ns=nt.nodes;lk=nt.links
    geo=next(n for n in ns if n.type=="NEW_GEOMETRY")
    sep=ns.new("ShaderNodeSeparateXYZ");sep.location=(geo.location.x+150,geo.location.y-200)
    com=ns.new("ShaderNodeCombineXYZ");com.location=(geo.location.x+300,geo.location.y-200)
    lk.new(geo.outputs["Position"],sep.inputs[0])
    lk.new(sep.outputs["Z"],com.inputs["X"]);lk.new(sep.outputs["Y"],com.inputs["Y"])
    lk.new(sep.outputs["X"],com.inputs["Z"])
    for l in [l for l in lk if l.from_node==geo and l.from_socket.name=="Position" and l.to_node!=sep]:
        to=l.to_socket;lk.remove(l);lk.new(com.outputs["Vector"],to)
    return m

def _end_grain(key,axis,pith,species="oak"):
    """Sawn end grain: growth rings around the member's grain axis (object space, metres),
    pith offset from the section centre, plus open pores."""
    key="Interior/%s_fgl_r20_end_%s"%(species,key)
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
    """Sawn timber offcut: long faces in `face_mat`; the two cut ends (normal along `axis`)
    in `end_mat` (None keeps one material, e.g. a steel section)."""
    ob=cube(o,part,size,center,"oak",bevel)
    ob.data.materials[0]=face_mat
    if end_mat is not None:
        ob.data.materials.append(end_mat)
        for poly in ob.data.polygons:
            if abs(poly.normal[axis])>.9:poly.material_index=1
    return ob

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 sx,sy,sz=w/18.,d/9.,h/12.
 steel=b=="metal_dark"
 if b=="oak":
  leaf_h,leaf_v=create("oak"),_vertical_grain("oak")
 else:
  leaf_h=leaf_v=create(b)                    # painted (or steel) gate leaf
 post_wood=_vertical_grain("oak")

 # --- Layout (default cm): timber front faces flush at y=-1.5; hardware stands proud ------
 face_y=-d/2+3.0*sy
 gap=1.0*sx                                  # gate-to-post clearance
 post_x0=w/2-6.8*sx                          # heavier post offcut: 6.8 x 6.0 x 12
 leaf_x1=post_x0-gap                         # closing end of the gate leaf
 rail_d=4.4*sy                               # 95x45-style rail, 8.5 tall
 rail_z0,rail_z1=h/2-4.25*sz,h/2+4.25*sz
 pale_y0=face_y+rail_d-.05                   # pales screwed to the rail back (0.5 mm overlap)
 pale_y1=d/2-.2                              # pale back; fixing heads stand 2 mm proud to d/2

 # Gate post offcut (sawn end grain top and bottom).
 _timber(o,"gate_post_offcut",(w/2-post_x0,d/2-face_y,h),((post_x0+w/2)/2,(face_y+d/2)/2,h/2),
         post_wood,_end_grain("post",2,(.004*sx,.006*sy,0.)),2,2.0)

 # Gate leaf section: horizontal rail screwed across two vertical pales.
 _timber(o,"gate_rail_offcut",(leaf_x1+w/2,rail_d,rail_z1-rail_z0),
         ((-w/2+leaf_x1)/2,face_y+rail_d/2,(rail_z0+rail_z1)/2),
         leaf_h,None if steel else _end_grain("rail",0,(0.,.02*sy,-.075*sz)),0,1.5)
 pg=.35*sx
 pw=(leaf_x1+w/2-pg)/2
 for i in range(2):
  x0=-w/2+i*(pw+pg)
  _timber(o,"gate_pale_%d"%i,(pw,pale_y1-pale_y0,h),(x0+pw/2,(pale_y0+pale_y1)/2,h/2),
          leaf_v,None if steel else _end_grain("pale%d"%i,2,((.03 if i else -.025)*sx,.09*sy,0.)),2,1.0)
  for j,z in enumerate((rail_z0+1.6*sz,rail_z1-1.6*sz)):
   _back_screw(o,"pale_%d_fixing_%d"%(i,j),x0+pw/2,pale_y1,z,t)

 # --- Barrel bolt (hero) -----------------------------------------------------------------
 zb=h/2
 r=.5*min(sx,sz)                             # 10 mm bolt
 R=r+.25                                     # barrel / keeper tube
 pl_t=.3
 pl_y=face_y-pl_t/2+.05                      # plate sinks 0.5 mm into the timber
 pl_front=pl_y-pl_t/2
 by=pl_front-R+.12

 bp_x0,bp_x1=leaf_x1-8.4*sx,leaf_x1-.5*sx
 bp_h=3.0*sz
 cube(o,"bolt_backplate",(bp_x1-bp_x0,pl_t,bp_h),((bp_x0+bp_x1)/2,pl_y,zb),t,.8)
 hx=bp_x0+.62*(bp_x1-bp_x0)
 slot=.6*sx
 _xcyl(o,"bolt_barrel_rear",R,bp_x0+.3*sx,hx-slot,by,zb,t,32,1.2)
 _xcyl(o,"bolt_barrel_front",R,hx+slot,bp_x1-.15*sx,by,zb,t,32,1.2)

 kp_x0,kp_x1=post_x0+.5*sx,post_x0+3.6*sx
 kp_h=2.6*sz
 cube(o,"keeper_plate",(kp_x1-kp_x0,pl_t,kp_h),((kp_x0+kp_x1)/2,pl_y,zb),t,.8)
 kt_x0,kt_x1=kp_x0+.2*sx,kp_x0+1.9*sx
 _xcyl(o,"keeper_tube",R,kt_x0,kt_x1,by,zb,t,32,1.2)

 _xcyl(o,"sliding_horizontal_bolt",r,bp_x0+.6*sx,kt_x1-.4*sx,by,zb,t,32,1.0)

 knob_t=.55
 stem_y0,stem_y1=by,-d/2+knob_t-.05
 stem=cylinder(o,"handle_stem",.3*min(sx,sz),stem_y0-stem_y1,(hx,(stem_y0+stem_y1)/2,zb),t,20,.6)
 stem.rotation_euler[0]=math.pi/2
 knob=cylinder(o,"handle_knob",.75*min(sx,sz),knob_t,(hx,-d/2+knob_t/2,zb),t,32,1.5)
 knob.rotation_euler[0]=math.pi/2

 sz_off=bp_h/2-.45*sz
 for i,x in enumerate((bp_x0+.45*sx,hx,bp_x1-.4*sx)):
  for j,s in enumerate((1,-1)):
   _screw(o,"backplate_screw_%d_%d"%(i,j),x,pl_front,zb+s*sz_off,t,.24)
 for j,s in enumerate((1,-1)):
  _screw(o,"keeper_screw_%d"%j,kp_x1-.55*sx,pl_front,zb+s*(kp_h/2-.5*sz),t,.24)

 return o

def install(register):
 install_form(register,"fence_gate_latch","manual",manual,[18, 9, 12],'Manual gate latch with keeper, striker and bolt',role='equipment')
