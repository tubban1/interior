"""Ergonomic swivel chair: true five-star caster base, separate lumbar/back, arm supports."""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,soft,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
def _curved_back_shell(parent, width_cm, seat_cm, rise_cm, fabric, lumbar):
    """Closed double-surface thoracic back with lateral wings and lumbar contour."""
    cols=16; rows=14
    verts=[]; faces=[]; lumbar_face_ids=[]
    for j in range(rows+1):
        v=j/rows
        z=seat_cm+4.5+rise_cm*.67*v
        half=(width_cm-8)*.5*(.96+.045*math.sin(math.pi*v)-.10*v*v)
        for i in range(cols+1):
            u=2*i/cols-1
            x=half*u
            # Negative u^2 moves the WINGS FORWARD toward the occupant;
            # the old +u^2 mistakenly formed a convex thoracic hump.
            lumbar_lift=2.25*math.exp(-((v-.34)/.16)**2)*max(0,1-(u/.76)**4)
            front_y=(24.5+2.0*math.sin(math.pi*v)+1.5*v
                     -3.1*math.exp(-((v-.36)/.19)**2)-3.15*u*u-lumbar_lift)
            verts.extend([(x/100,front_y/100,z/100),
                          (x/100,(front_y+3.8)/100,z/100)])
    def idx(j,i,side):return (j*(cols+1)+i)*2+side
    for j in range(rows):
        for i in range(cols):
            # Integrated contour-following lumbar MATERIAL region on the
            # closed shell. No detached rectangular cushion or daylight gap.
            v_mid=(j+.5)/rows; u_mid=(2*(i+.5)/cols-1)
            if .22<v_mid<.48 and abs(u_mid)<.67:
                lumbar_face_ids.append(len(faces))
            faces.append((idx(j,i,0),idx(j,i+1,0),idx(j+1,i+1,0),idx(j+1,i,0)))
            faces.append((idx(j,i,1),idx(j+1,i,1),idx(j+1,i+1,1),idx(j,i+1,1)))
    for j in range(rows):
        faces.append((idx(j,0,0),idx(j+1,0,0),idx(j+1,0,1),idx(j,0,1)))
        faces.append((idx(j,cols,0),idx(j,cols,1),idx(j+1,cols,1),idx(j+1,cols,0)))
    for i in range(cols):
        faces.append((idx(0,i,0),idx(0,i,1),idx(0,i+1,1),idx(0,i+1,0)))
        faces.append((idx(rows,i,0),idx(rows,i+1,0),idx(rows,i+1,1),idx(rows,i,1)))
    mesh=bpy.data.meshes.new("contoured_ergonomic_back_mesh")
    mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new("curved_thoracic_back",mesh)
    bpy.context.collection.objects.link(ob)
    attach(ob,parent,"curved_thoracic_back")
    mesh.materials.append(create(fabric))
    mesh.materials.append(create(lumbar))
    for poly in mesh.polygons:poly.use_smooth=True
    for i in lumbar_face_ids:mesh.polygons[i].material_index=1
    bevel=ob.modifiers.new("rounded_shell_edges","BEVEL")
    bevel.width=.0035;bevel.segments=3
    weighted=ob.modifiers.new("supportive_shell_normals","WEIGHTED_NORMAL")
    return ob

def ergonomic(p):
 o=root("office_chair_ergonomic");w=p["width"];seat=p["seat_height"];back=p["back_height"];m=p["frame"];cloth=p["fabric"]
 cylinder(o,"swivel_column",4.2,seat-14,(0,0,(seat-14)/2+9),m,32,.6)
 # Explicit nested gas-lift spindle bridges the column to the under-seat mount:
 # the old column ended at seat-5cm and the cushion began at seat-3cm,
 # leaving a visible structural gap.
 cylinder(o,"pneumatic_upper_spindle",3.1,9.0,(0,0,seat-4.5),m,32,.5)
 cube(o,"seat_tilt_mount_plate",(19,17,3),(0,2,seat-2.5),m,.5)
 for i in range(5):
  a=math.tau*i/5;x=33*math.cos(a);y=33*math.sin(a)
  line(o,"five_star_spoke_%d"%i,[(0,0,9),(x,y,7)],22,m)
  caster=cylinder(o,"roller_caster_%d"%i,3.2,2.7,(x,y,3.2),"metal_dark",24,.5)
  caster.rotation_euler[0]=math.pi/2
  cube(o,"wheel_fork_%d"%i,(4,4,2.2),(x,y,7),m,.5)
 soft(o,"ergonomic_seat_pad",(w,52,10),(0,5,seat+2),cloth,3.3)
 _curved_back_shell(o,w,seat,back,cloth,p["lumbar"])
 # The lumbar zone is now a smooth, closed part of the contoured shell.
 # It keeps a separate PBR material parameter WITHOUT a floating pillow.
 # Horizontal steel carrier stays BELOW the upholstered seat pad; all three
 # load paths move behind the rear cushion edge (y >= 36) BEFORE rising.
 # At default seat=48, carrier top is 44.5cm, soft pad starts at z~45cm.
 cube(o,"spine_underseat_bridge",(13,32,4),(0,19,seat-5.5),m,.6)
 line(o,"seat_to_back_spine",[(0,8,seat-5.5),(0,36,seat-5.5),
                              (0,36,seat+9),(0,31.5,seat+back*.50)],12,m)
 cube(o,"spine_back_mount_boss",(8,2.4,9),(0,31,seat+back*.50),m,.5)
 for sign,side in ((-1,"left"),(1,"right")):
  # Bolted brackets project beyond the upholstered seat edge and support arms.
  ax=sign*(w/2+4)
  cube(o,"arm_underseat_bracket_"+side,(8,10,2.3),
       (sign*(w/2+2.2),4,seat-2.2),m,.6)
  cube(o,"arm_post_"+side,(3.8,4.5,31),(ax,4,seat+12.5),m,.8)
  soft(o,"padded_arm_rest_"+side,(6.2,27,4),(ax,4,seat+29),cloth,1.4)
  # The lower brace has its own metal under-seat anchor, not a free tube.
  bx=sign*(w*.20)
  cube(o,"rear_back_bracket_"+side,(9.2,34,4),(bx,19,seat-5.5),m,.7)
  line(o,"back_brace_"+side,[(bx,31,seat-5.5),
                              (bx,36,seat-5.5),(bx,36,seat+9),
                              (bx*.94,31.4,seat+back*.49)],12,m)
  cube(o,"back_brace_mount_boss_"+side,(7,2.5,8),
       (bx*.94,31,seat+back*.49),m,.5)
 # Horizontal control lever emerges from the under-seat mounting plate.
 line(o,"height_adjust_lever",[(w*.12,-3,seat-2),(w*.27,-7,seat-4)],6.5,"metal_dark")
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat+7,"size_cm":[w-6,47],"center_cm":[0,5,seat+7],"max_load_kg":0}],component_rules={"fixed_parts":["swivel_column","pneumatic_upper_spindle","seat_tilt_mount_plate","seat_to_back_spine","spine_underseat_bridge","spine_back_mount_boss","ergonomic_seat_pad","curved_thoracic_back","rear_back_bracket_left","rear_back_bracket_right"],"repeat_modules":["five_star_spoke_%d"%i for i in range(5)],"material_slots":{"base":"metal","upholstery":"fabric","lumbar":"fabric"},"anchor_rules":{"ergonomic_standard_certification":False,"recline_animation_not_supported":True}})
 return o
def install(register):
 p={"width":number("width",60,53,70,"Office chair seat width"),"seat_height":number("seat_height",48,42,58,"Office seat above floor"),"back_height":number("back_height",69,60,87,"Ergonomic backrest rise"),"frame":choice("metal_dark",("metal_dark","stainless","brass"),"Five-star frame and arm supports"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_ink"),"Seat and mesh-like back"),"lumbar":choice("linen_oat",("linen_oat","fabric_clay"),"Lumbar pad contrast")}
 md={"bbox_cm":{"min":[-37.1,-33.385,0],"max":[37.1,37.138,98.73],"size":[74.2,70.523,98.73]},"mount":"floor","role":"workstations","clearance_cm":{"front":75,"side":55},"support_surfaces":[],"description":"Fully modeled ergonomic office chair with five-star caster foundation, reclining back proxy, adjustable-height pneumatic column, armrests and lumbar zone. Ergonomic safety ratings unverified."}
 register("office_chair","ergonomic",ergonomic,p,md,[{"relation":"floor","description":"Swivel desk chair needs leg clearance and independent load/roll test."}],catalog_label_params=["seat_height","back_height","fabric"])
