"""ChatGPT-authored original topology for fence_gate_latch/manual; non-certified visual model.

Round-21 repair (Claude): hardware product shot of a heavy barrel bolt on a framed gate edge.
Left: the closing corner of a framed gate leaf -- a full-height closing stile with a 2x4
style mid rail tenoned into it (finish = `body`; painted members have painted, clean ends).
Right: a square oak gate-post offcut carrying the keeper. The bolt bridges the gate gap.
Oak long faces use the stock oak (the GLB bake runs its long grain along each member's
longest axis, i.e. vertically on the post), cut ends a Form-local end-grain ring material.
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

def manual(p):
 o=root("fence_gate_latch_manual")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 sx,sy,sz=w/18.,d/9.,h/12.
 wood=b=="oak"

 # --- Layout (default cm): timber front faces at y=-1.5; hardware stands proud -----------
 face_y=-d/2+3.0*sy
 post_x0=w/2-6.0*sx                          # square oak gate post offcut: 6 x 6 x 12
 gap=.8*sx                                   # gate-to-post clearance
 leaf_x1=post_x0-gap                         # closing edge of the gate leaf
 st_w=4.5*sx                                 # closing stile, 2x4 profile on edge (4.5 x 3.8)
 st_x0=leaf_x1-st_w
 st_d=3.8*sy
 rail_z0,rail_z1=h/2-3.0*sz,h/2+3.0*sz       # mid rail, 2x3 profile (6.0 x 3.6); kept shorter
                                             # than its length so the baked grain runs along it
 rail_y0,rail_y1=face_y+.1,face_y+st_d-.1    # 1 mm shadow line where it meets the stile

 # Gate post offcut: pith ~6 cm left of and 9 cm behind the section centre (sawn from a
 # large log), shared by the long-face latewood and the sawn end-grain rings top/bottom.
 pcx,pcy=(post_x0+w/2)/2,(face_y+d/2)/2
 pith_off=(-.06*sx,.09*sy)
 _timber(o,"gate_post_offcut",(w/2-post_x0,d/2-face_y,h),(pcx,pcy,h/2),
         create("oak"),_end_grain("post",2,(pith_off[0],pith_off[1],0.)),2,2.0)

 # Gate leaf corner: closing stile (full height) with the mid rail tenoned into it.
 st_cx,st_cy=(st_x0+leaf_x1)/2,face_y+st_d/2
 rl_cx,rl_cy,rl_cz=(-w/2+st_x0+.05)/2,(rail_y0+rail_y1)/2,(rail_z0+rail_z1)/2
 if wood:
  st_mat=rl_mat=create("oak")
  st_end=_end_grain("stile",2,(-.05*sx,.07*sy,0.))
  rl_end=_end_grain("rail",0,(0.,.07*sy,-.05*sz))
 else:
  st_mat=rl_mat=create(b)                    # painted (or steel) gate: ends finished too
  st_end=rl_end=None
 _timber(o,"gate_closing_stile",(st_w,st_d,h),(st_cx,st_cy,h/2),st_mat,st_end,2,1.5)
 _timber(o,"gate_mid_rail",(st_x0+.05+w/2,rail_y1-rail_y0,rail_z1-rail_z0),(rl_cx,rl_cy,rl_cz),
         rl_mat,rl_end,0,1.5)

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
