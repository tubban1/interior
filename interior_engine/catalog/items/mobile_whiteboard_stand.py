"""Double-sided mobile whiteboard on braked caster frame, static educational fixture."""
import math
from interior_engine.catalog.modeling import root, cube, cylinder
from interior_engine.catalog.registry import number, choice
from interior_engine.catalog.items._casework import set_dynamic

def _variant(base,key):
    """Form-local named copy of a pbr material (the export bake keeps named variants)."""
    import bpy
    from interior_engine.materials.pbr import create
    name="Interior/"+key
    m=bpy.data.materials.get(name)
    if m is not None:return m,False
    m=create(base).copy();m.name=name
    return m,True

def _dry_erase(face):
    # Glossy enamel / melamine writing face: brighter white, low roughness and a clear coat,
    # so the board shows a marker-board sheen instead of a matte grey panel.
    from interior_engine.materials.pbr import rgba
    m,fresh=_variant(face,face+"_dry_erase_gloss")
    if not fresh:return m
    nodes=list(m.node_tree.nodes)
    p=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value=.07;m.roughness=.07
    p.inputs["Coat Weight"].default_value=.6
    p.inputs["Coat Roughness"].default_value=.04
    if face=="ceramic_white":
        for n in nodes:
            if n.type!="VALTORGB" or not n.inputs["Fac"].links:continue
            src=n.inputs["Fac"].links[0].from_node
            if src.type=="TEX_NOISE" and src.inputs["Scale"].default_value>100:
                n.color_ramp.elements[0].color=rgba("#F4F4F2")
                n.color_ramp.elements[-1].color=rgba("#FFFFFF")
    return m

def _brushed(frame):
    # Brushed anodised aluminium: the fine speckle of metal_light is stretched into long
    # directional streaks (U of the baked tile = each profile's long axis) with more contrast.
    if frame!="metal_light":return None
    from interior_engine.materials.pbr import rgba
    m,fresh=_variant(frame,frame+"_brushed_profile")
    if not fresh:return m
    nt=m.node_tree;nodes=list(nt.nodes)
    p=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value=.24;m.roughness=.24
    tex=next((n for n in nodes if n.type=="TEX_NOISE"),None)
    if tex is not None and tex.inputs["Vector"].links:
        src=tex.inputs["Vector"].links[0].from_socket
        mul=nt.nodes.new("ShaderNodeVectorMath");mul.operation="MULTIPLY"
        mul.inputs[1].default_value=(.04,1.0,1.0)
        nt.links.new(src,mul.inputs[0]);nt.links.new(mul.outputs["Vector"],tex.inputs["Vector"])
        tex.inputs["Scale"].default_value=260
    ramp=next((n for n in nodes if n.type=="VALTORGB"),None)
    if ramp is not None:
        ramp.color_ramp.elements[0].color=rgba("#8E8D87")
        ramp.color_ramp.elements[-1].color=rgba("#DDDCD6")
    bump=next((n for n in nodes if n.type=="BUMP"),None)
    if bump is not None:
        bump.inputs["Strength"].default_value=.3;bump.inputs["Distance"].default_value=.00006
    return m

def double_sided(p):
    # 2026-11-17 repair r5 (review: board face flat grey without whiteboard sheen; frame and base
    # flat grey; marker tray on one face only). Now: glossy clear-coated white writing faces that
    # run into the frame on all four sides (no dark core strip), brushed aluminium profiles with
    # dark moulded corner caps / foot end caps, rubber-tyred casters with hubs, and a wide marker
    # tray with end caps, markers and an eraser on BOTH faces. Abutting parts overlap a few mm and
    # no two parts share a coplanar face.
    ob=root("mobile_whiteboard_stand_double_sided")
    w,d,h=p["width"],p["depth"],p["height"]
    board_w=w-8
    board_h=p["board_height"]
    bottom=h-3-board_h
    zc=bottom+board_h/2
    frame=p["frame"]; face=p["face"]
    gloss=_dry_erase(face);alu=_brushed(frame);cap="vinyl_charcoal"
    def fr(part,size,center,bevel):
        o=cube(ob,part,size,center,frame,bevel)
        if alu is not None:o.data.materials[0]=alu
        return o
    # Two genuine writing faces on a solid rigid core; visible from either side.
    cube(ob,"board_core",(board_w,2.0,board_h),(0,0,zc),"metal_dark",.4)
    tray_w=board_w*.8
    shelf_top=bottom
    marker_caps=("berry_red","fabric_ink","lacquer_sage")
    for side,tag in ((-1,"front"),(1,"rear")):
        ws=cube(ob,tag+"_writing_surface",(board_w-2,0.8,board_h-.2),(0,side*1.3,zc),face,.5)
        ws.data.materials[0]=gloss
        # Marker tray: shelf let into the bottom rail, raised front lip, moulded end caps.
        fr(tag+"_marker_tray",(tray_w,6.5,1.4),(0,side*4.75,shelf_top-.7),.5)
        fr(tag+"_tray_lip",(tray_w,1.0,2.8),(0,side*7.6,shelf_top-.2),.3)
        for e in (-1,1):
            cube(ob,"%s_tray_end_cap_%d"%(tag,e),(1.0,6.8,3.0),(e*(tray_w/2+.2),side*4.8,shelf_top-.2),cap,1.0)
        for i,mc in enumerate(marker_caps):
            mx=side*(-tray_w*.36+i*15.5)
            body=cylinder(ob,"%s_marker_%d"%(tag,i),.8,11,(mx,side*4.5,shelf_top+.75),"lacquer_cream",24,1.0)
            body.rotation_euler[1]=math.pi/2
            mcap=cylinder(ob,"%s_marker_cap_%d"%(tag,i),.88,3.4,(mx+6.8,side*4.5,shelf_top+.75),mc,24,1.0)
            mcap.rotation_euler[1]=math.pi/2
        ex=side*tray_w*.3
        cube(ob,tag+"_eraser_felt",(10.6,4.0,1.1),(ex,side*4.45,shelf_top+.45),"felt_sage",1.5)
        cube(ob,tag+"_eraser_body",(11.0,4.3,2.0),(ex,side*4.45,shelf_top+1.8),cap,3.0)
    for side,tag in ((-1,"left"),(1,"right")):
        x=side*(w/2-4)
        fr(tag+"_vertical_frame",(3.2,4,board_h+4),(x,0,zc),.6)
        fr(tag+"_upright",(4,5,bottom-8),(x,0,(bottom-8)/2+8),.5)
        # Moulded corner joints: top caps close the frame corners, the lower ones sleeve the
        # upright into the board frame.
        cube(ob,tag+"_top_corner_cap",(4.6,4.6,4.6),(x,0,h-2.3),cap,3.0)
        cube(ob,tag+"_lower_corner_joint",(5.0,5.6,5.0),(x,0,bottom-1.2),cap,3.0)
        fr(tag+"_base_foot",(7,d-4.8,5),(x,0,10),1.2)
        for yside,name in ((-1,"front"),(1,"back")):
            y=yside*(d/2-2.4)
            cube(ob,tag+"_"+name+"_foot_end_cap",(7.4,1.6,5.4),(x,yside*(d/2-2.9),10),cap,2.0)
            wheel=cylinder(ob,tag+"_"+name+"_caster",4,3.2,(x,y,4),"rubber_black",32,3.0)
            wheel.rotation_euler[0]=math.pi/2
            hub=cylinder(ob,tag+"_"+name+"_caster_hub",2.1,3.5,(x,y,4),"metal_light",24,1.0)
            hub.rotation_euler[0]=math.pi/2
            for face_side in (-1,1):
                cube(ob,tag+"_"+name+"_fork_"+str(face_side),(3,.8,4.5),
                     (x,y+face_side*2,6.25),frame,.4)
            cube(ob,tag+"_"+name+"_brake",(4.5,4.8,1.5),(x,y,8),cap,.4)
    # Rails are slightly slimmer than the verticals so their faces never coincide; the top rail
    # sits 3 mm under the corner caps, the bottom rail takes the board edge and both tray shelves.
    fr("top_rail",(board_w+2.6,3.6,3),(0,0,h-1.8),.6)
    fr("bottom_rail",(board_w+2.6,3.6,3),(0,0,bottom-1.2),.6)
    fr("center_crossbrace",(board_w,3,3),(0,0,28),.5)
    set_dynamic(ob,component_rules={"fixed_parts":["board_core","top_rail","bottom_rail"],"stretch_zone":["board_core","front_writing_surface","rear_writing_surface","center_crossbrace"],"material_slots":{"face":"dry_erase_surface","frame":"metal_frame"},"anchor_rules":{"floor_contact":"four_casters","mobile":True,"double_sided":True,"brakes":"visual_only_not_certified"}},support_surfaces=[])
    return ob

def install(register):
    p={"width":number("width",120,90,180,"Total width cm"),"depth":number("depth",58,45,75,"Caster footprint depth cm"),"height":number("height",185,165,210,"Total stand height cm"),"board_height":number("board_height",112,90,135,"Writing panel height cm, must leave room for caster base"),"frame":choice("metal_light",("metal_light","metal_dark"),"Frame finish"),"face":choice("ceramic_white",("ceramic_white","lacquer_cream"),"Writable face finish (enamel-like dry-erase)")}
    m={"bbox_cm":{"min":[-60,-29,0],"max":[60,29,185],"size":[120,58,185]},"mount":"floor","role":"office","clearance_cm":{"front":85,"behind":85,"left":45,"right":45},"support_surfaces":[],"description":"Mobile double-sided whiteboard with independently visible writing faces, dual trays, four braked casters and static metal frame; no rolling simulation or certified braking."}
    register("mobile_whiteboard_stand","double_sided",double_sided,p,m,[{"relation":"floor","description":"Keep writing access on both faces and avoid blocking circulation."}],catalog_label_params=["width","depth","height","board_height","frame"])
