"""Parking curb block with concrete-like trapezoid profile and reflector recess proxy.

2026-11-19 r18 (review: cream foam-like body, decal-like reflector pads with grey discs, razor
edges): the body is now a precast-concrete grey (the "travertine" choice maps to a concrete-look
mix, "ceramic_charcoal" to a charcoal-pigmented concrete), the profile has chamfered top arrises,
a soft edge radius, two underside drainage channels and two counterbored
anchor holes with a galvanised washer and rebar pin head sitting below the top surface. The
reflectors are retro-reflective tape strips bonded flush to both sloped faces.
2026-11-19 r19: removed the asymmetric arris-chip cutters (read as boolean errors); reflectors use
a high-specular prismatic retro-reflective sheeting material instead of a matte painted look."""
import math
import bpy, bmesh
from interior_engine.catalog.modeling import root,cube,cylinder
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import prism,set_dynamic
from interior_engine.materials.pbr import create,rgba

SLOPE_RUN=3.0     # cm the sloped face steps in from base to top (unchanged footprint profile)
TOP_CHAMFER=.8    # cm chamfer on the two long top arrises
HOLE_R=2.6        # anchor counterbore radius, cm
HOLE_DEPTH=2.5    # counterbore depth below the top, cm


def _body_material(body):
    """Form-local precast concrete look: grey aggregate mix (travertine choice) or charcoal mix."""
    name="Interior/parking_stop_concrete_"+body
    m=bpy.data.materials.get(name)
    if m is not None:
        return m
    m=create("concrete").copy();m.name=name
    dark,light=("#4C4B48","#67655F") if body=="ceramic_charcoal" else ("#8E8C86","#B2B0A9")
    for n in m.node_tree.nodes:
        if n.type=="VALTORGB":
            e=n.color_ramp.elements
            e[0].color=rgba(dark);e[-1].color=rgba(light)
        if n.type=="BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value=.9
    m.diffuse_color=tuple((a+b)/2 for a,b in zip(rgba(dark)[:3],rgba(light)[:3]))+(1.0,)
    return m


def _reflector_material(base):
    """Retro-reflective prismatic sheeting (r19): a high-specular clear-coated film whose base
    colour carries a ~7 mm diamond (45 degree) prism-cell pattern inside a 2.5 cm diamond seal lattice and a
    fine micro-prism glitter, plus a faint self-luminance standing in for retro-reflected light."""
    name="Interior/parking_stop_reflector_r19_"+base
    m=bpy.data.materials.get(name)
    if m is not None:
        return m
    m=bpy.data.materials.new(name);m.use_nodes=True
    ns=m.node_tree.nodes;lk=m.node_tree.links
    for n in list(ns):
        ns.remove(n)
    hi,lo,seal=(("#F7A900","#D88A00","#8A5A08") if base=="fabric_ochre" else ("#F4F5F2","#CDD0D2","#7F8386"))
    out=ns.new("ShaderNodeOutputMaterial");out.location=(900,0)
    p=ns.new("ShaderNodeBsdfPrincipled");p.location=(600,0)
    tc=ns.new("ShaderNodeTexCoord");tc.location=(-900,0)
    mp=ns.new("ShaderNodeMapping");mp.location=(-700,0)
    mp.inputs["Rotation"].default_value=(0,math.radians(45),0)
    lk.new(tc.outputs["Object"],mp.inputs["Vector"])
    # diamond prism cells
    chk=ns.new("ShaderNodeTexChecker");chk.location=(-450,200)
    chk.inputs["Scale"].default_value=140.0
    chk.inputs["Color1"].default_value=rgba(hi);chk.inputs["Color2"].default_value=rgba(lo)
    lk.new(mp.outputs["Vector"],chk.inputs["Vector"])
    # thin seal lines on a regular ~2.5 cm diamond lattice (bonded cell grid of prismatic sheeting)
    waves=[]
    for i,axis in enumerate(("X","Z")):
        wv=ns.new("ShaderNodeTexWave");wv.location=(-450,-60-i*200)
        wv.wave_type="BANDS";wv.bands_direction=axis
        wv.inputs["Scale"].default_value=12.5;wv.inputs["Distortion"].default_value=0.0  # period 2*pi/(20*scale) m = 2.5 cm
        wv.inputs["Detail"].default_value=0.0
        lk.new(mp.outputs["Vector"],wv.inputs["Vector"])
        waves.append(wv.outputs["Fac"])
    both=ns.new("ShaderNodeMath");both.location=(-250,-100);both.operation="MAXIMUM"
    lk.new(waves[0],both.inputs[0]);lk.new(waves[1],both.inputs[1])
    line=ns.new("ShaderNodeMath");line.location=(-100,-100);line.operation="GREATER_THAN"
    line.inputs[1].default_value=.985
    lk.new(both.outputs[0],line.inputs[0])
    mix=ns.new("ShaderNodeMix");mix.location=(0,150);mix.data_type="RGBA"
    lk.new(line.outputs[0],mix.inputs["Factor"])
    lk.new(chk.outputs["Color"],mix.inputs[6]);mix.inputs[7].default_value=rgba(seal)
    lk.new(mix.outputs[2],p.inputs["Base Color"])
    # micro-prism glitter drives roughness variation (sparkle under the key light)
    gl=ns.new("ShaderNodeTexVoronoi");gl.location=(-450,-400);gl.inputs["Scale"].default_value=900.0
    lk.new(tc.outputs["Object"],gl.inputs["Vector"])
    rr=ns.new("ShaderNodeMapRange");rr.location=(-200,-400)
    rr.inputs["To Min"].default_value=.06;rr.inputs["To Max"].default_value=.22
    lk.new(gl.outputs["Distance"],rr.inputs["Value"])
    lk.new(rr.outputs["Result"],p.inputs["Roughness"])
    bump=ns.new("ShaderNodeBump");bump.location=(300,-250)
    bump.inputs["Strength"].default_value=.35;bump.inputs["Distance"].default_value=.00012
    lk.new(chk.outputs["Fac"],bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    p.inputs["Metallic"].default_value=.15
    p.inputs["Specular IOR Level"].default_value=.8
    p.inputs["Coat Weight"].default_value=1.0;p.inputs["Coat Roughness"].default_value=.03
    p.inputs["Emission Color"].default_value=rgba(hi);p.inputs["Emission Strength"].default_value=.3
    lk.new(p.outputs["BSDF"],out.inputs["Surface"])
    m.diffuse_color=rgba(hi)
    m.metallic=.15;m.roughness=.12
    return m


def _cutter_box(size,center,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=tuple(v/100 for v in center),rotation=rot)
    c=bpy.context.object;c.scale=tuple(v/100 for v in size)
    return c


def _cutter_cyl(radius,depth,center):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=radius/100,depth=depth/100,location=tuple(v/100 for v in center))
    return bpy.context.object


def _carve(target,cutters,mat):
    """Round the clean prism edges first, then apply exact boolean cuts, bake the result into
    the mesh, weld away boolean slivers and use flat face normals (no averaged corner normals
    that could oppose a sliver face). Temporary cutters are deleted."""
    bv=target.modifiers.new("real_edge_radius","BEVEL");bv.width=.005;bv.segments=2
    bv.limit_method="ANGLE";bv.angle_limit=math.radians(30)
    for i,c in enumerate(cutters):
        md=target.modifiers.new("cut%d"%i,"BOOLEAN");md.operation="DIFFERENCE";md.solver="EXACT";md.object=c
    dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    old=target.data
    target.modifiers.clear();target.data=me
    bpy.data.meshes.remove(old)
    for c in cutters:
        cm=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.meshes.remove(cm)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0003)
    bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.0003)
    # Collinear in-face vertices left by the cuts make the exporter's ngon triangulation emit
    # zero-area triangles: dissolve them, then triangulate here with the beauty method.
    loose=[v for v in bm.verts if len(v.link_edges)==2]
    if loose:
        bmesh.ops.dissolve_verts(bm,verts=loose)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method="BEAUTY",ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free()
    me.materials.clear();me.materials.append(mat)
    for poly in me.polygons:
        poly.material_index=0;poly.use_smooth=False
    me.update()


def concrete(p):
 o=root("parking_stop_concrete");w=p["width"];d=p["depth"];h=p["height"]
 body=_body_material(p["body"]);refl=_reflector_material(p["reflective"])
 # Trapezoid section with chamfered top arrises (same footprint, slope and height as before).
 slope=SLOPE_RUN/h
 yc=d/2-SLOPE_RUN*(h-TOP_CHAMFER)/h
 profile=[(-d/2,0),(d/2,0),(yc,h-TOP_CHAMFER),(yc-TOP_CHAMFER,h),(-yc+TOP_CHAMFER,h),(-yc,h-TOP_CHAMFER)]
 curb=prism(o,"wedge_curb",profile,-w/2,w/2,"concrete",0)
 ax=w*.31
 cutters=[]
 for x in (-ax,ax):  # anchor counterbores
  cutters.append(_cutter_cyl(HOLE_R,6,(x,0,h-HOLE_DEPTH+3)))
 for x in (-w*.18,w*.18):  # underside drainage channels, 10 cm wide, 1.5 cm high
  cutters.append(_cutter_box((10,d+4,3),(x,0,0)))
 _carve(curb,cutters,body)
 # Anchor fixing: galvanised washer on the counterbore floor and a rebar pin head standing proud
 # of the washer but well below the top surface; both bed slightly into the concrete.
 for x,n in ((-ax,"left"),(ax,"right")):
  cylinder(o,"anchor_washer_"+n,2.1,.34,(x,0,h-HOLE_DEPTH+.13),"stainless",40,.4)
  cylinder(o,"bolt_cap_"+n,1.0,1.6,(x,0,h-HOLE_DEPTH+.6),"metal_dark",24,.5)
 # Reflective tape strips bonded to both sloped faces, embedded so only ~2 mm stands proud.
 theta=math.atan(slope);nrm=(math.cos(theta),math.sin(theta))
 zc=h*.5;yf=d/2-SLOPE_RUN*zc/h;t=.3;off=t/2-.1
 for side,suffix in ((1,""),(-1,"back_")):
  for x,n in ((-ax,"left"),(ax,"right")):
   r=cube(o,"reflector_"+suffix+n,(w*.15,t,h*.38),(x,side*(yf+off*nrm[0]),zc+off*nrm[1]),"metal_dark",1.0)
   r.rotation_euler=(side*theta,0,0)
   r.data.materials.clear();r.data.materials.append(refl)
 for x,n in ((-w/2+4,"left"),(w/2-4,"right")):
  cube(o,"anti_chip_end_"+n,(1.2,d-6,h-3),(x,0,(h+1)/2),"concrete",1.5).data.materials[0]=body
 set_dynamic(o,component_rules={"fixed_parts":["wedge_curb","reflector_left","reflector_right"],"material_slots":{"curb":"stone_proxy","reflectors":"high_visibility_proxy","fasteners":"metal"},"anchor_rules":{"floor_contact":[0,0,0],"certified_vehicle_rating":False}})
 return o
def install(register):
 p={"width":number("width",172,150,190,"Park stop curb span"),"depth":number("depth",17,14,21,"Front-to-back tire stop depth"),"height":number("height",12,10,14,"Tire barrier rise"),"body":choice("travertine",("travertine","ceramic_charcoal"),"Illustrative concrete-look material, not load certified"),"reflective":choice("fabric_ochre",("fabric_ochre","cotton_white"),"Illustrative reflector colour")}
 md={"bbox_cm":{"min":[-86,-8.5,0],"max":[86,8.5,12],"size":[172,17,12]},"mount":"floor","role":"parking","clearance_cm":{"front":40,"behind":15},"support_surfaces":[],"description":"Physically trapezoidal wheel stop with two coloured reflector panels and fixing heads. Not certified for vehicle impacts."}
 register("parking_stop","concrete",concrete,p,md,[{"relation":"floor","description":"Place in private parking bay subject to verified tyre clearance, ground fastenings and local code."}],catalog_label_params=["width","height","body"])
