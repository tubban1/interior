"""S1 slot 74: kettle/electric, true distinct topology and authorized PBR slots.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_74_83): the
spout was a stub tube on the same side as the handle, a flat white water-gauge plate floated off
the body and the faceted body read as noisy grey. Now: smooth-shaded tapered body on a power
base, a tapered pouring spout on +X (rooted in the upper body), a closed loop handle on -X whose
both ends enter the body, a domed lid with knob and hinge block at the handle side, a tilted
water-level window inset into the body wall facing -Y, and a power switch at the handle foot.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.materials.pbr import create
from interior_engine.catalog.items import _win_batch_74_83 as base


def _smooth(ob):
    for poly in ob.data.polygons:poly.use_smooth=True
    return ob


def generate(p):
    o=root("kettle_electric");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    bz0=3.5                          # top of the power base
    z0,z1=bz0+.5,h-3.2               # body bottom / shoulder
    r1=min(w*.34,d*.40)              # body radius at the bottom
    r2=r1*.76                        # body radius at the shoulder
    def r_at(z):return r1+(r2-r1)*(z-z0)/(z1-z0)
    # power base and heating plate
    rb=min(d/2-.3,r1+2.4)            # power base fills the declared depth
    _smooth(cylinder(o,"power_base",rb,bz0,(0,0,bz0/2),"metal_dark",vertices=64,bevel_mm=6))
    _smooth(cylinder(o,"base_contact_ring",r1-.4,.6,(0,0,bz0+.25),"rubber_black",vertices=64,bevel_mm=1))
    # tapered body, smooth-shaded
    bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=r1/100,radius2=r2/100,depth=(z1-z0)/100,
                                    location=(0,0,(z0+z1)/200))
    body=attach(bpy.context.object,o,"tapered_water_body");body.data.materials.append(create(m))
    bv=body.modifiers.new("rounded_rim","BEVEL");bv.width=.006;bv.segments=4
    body.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
    _smooth(body)
    # lid: shallow dome, rim band and knob
    _smooth(cylinder(o,"lid_rim",r2+.15,.9,(0,0,z1+.35),"metal_dark",vertices=96,bevel_mm=2))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=16,radius=1,location=(0,0,(z1+.7)/100))
    dome=attach(bpy.context.object,o,"lid_dome");dome.scale=(r2/100,r2/100,1.2/100)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    dome.data.materials.append(create(m));_smooth(dome)
    kh=h-(z1+1.6)
    _smooth(cylinder(o,"lid_knob",1.5,kh,(0,0,h-kh/2),"brass",vertices=40,bevel_mm=3))
    # handle on -X: closed loop, both ends rooted in the body wall
    tr=1.1                           # handle tube radius (cm)
    zu,zl=z1-2.2,z0+3.0
    xo=-w/2+tr
    pts=[(-r_at(zu)+.6,0,zu),(-r_at(zu)-1.4,0,zu+.8),(xo+1.2,0,zu+.4),(xo,0,zu-1.6),
         (xo,0,zl+2.0),(xo+1.4,0,zl),(-r_at(zl)+.6,0,zl)]
    line(o,"handle_loop",pts,tr*10,"metal_dark")
    cube(o,"lid_hinge_block",(2.4,2.6,1.4),(-r2+.6,0,z1+.5),"metal_dark",bevel_mm=3)
    cube(o,"power_switch",(1.4,1.6,.9),(-r_at(zl)-.9,0,zl-tr-.2),"ceramic_charcoal",bevel_mm=2)
    # tapered pouring spout on +X, rooted inside the upper body
    za=z0+(z1-z0)*.58
    ax,az=r_at(za)-1.6,za
    bx,bz=w/2-1.3,z1-.6
    dx,dz=bx-ax,bz-az
    L=math.hypot(dx,dz)
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=2.3/100,radius2=1.15/100,depth=L/100,
                                    location=((ax+bx)/200,0,(az+bz)/200))
    sp=attach(bpy.context.object,o,"pouring_spout");sp.rotation_euler[1]=math.atan2(dx,dz)
    sp.data.materials.append(create(m));_smooth(sp)
    # water-level window inset into the body wall on the -Y side, tilted with the taper
    wz=(z0+z1)/2-1.0;wl=(z1-z0)*.50
    tilt=math.atan2(r1-r2,z1-z0)
    win=cube(o,"water_level_window",(1.5,.6,wl),(0,-r_at(wz)+.12,wz),"glass_opal",bevel_mm=2)
    win.rotation_euler[0]=-tilt
    for side,zz in (("upper",wz+wl/2+.4),("lower",wz-wl/2-.4)):
        cap=cube(o,"window_trim_"+side,(2.0,.6,.6),(0,-r_at(zz)+.12,zz),"metal_dark",bevel_mm=1.5)
        cap.rotation_euler[0]=-tilt
    return base.metadata(o,w,d,h,None,parts={"separate_parts":["power_base","tapered_water_body","lid_dome","handle_loop","pouring_spout","water_level_window"],
        "layout":"spout +X, handle -X, level window -Y","not_electrically_operable":True})


def install(register):
    w,d,h=23,22,27
    params={
        "width":number("width",w,round(w*.80,1),round(w*1.20,1),"Physical overall width (cm)"),
        "depth":number("depth",d,round(d*.80,1),round(d*1.20,1),"Physical front-to-rear depth (cm)"),
        "height":number("height",h,round(h*.82,1),round(h*1.18,1),"Physical overall height (cm)"),
        "finish":choice("stainless",base.MATS,"Native PBR finish for exterior body")
    }
    metadata={"bbox_cm":{"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]},
        "mount":"surface","role":"appliances","clearance_cm":{"front":42,"side":10,"behind":15},
        "support_surfaces":[],"description":"kettle/electric: independent physical subassemblies including functional geometry, true part names and assembly constraints. Illustrative only, no operating or safety certification."}
    register("kettle","electric",generate,params,metadata,
        [{"relation":"surface","description":"Position and clearances must follow installation constraints; decorative model not a safety-certified device."}],
        catalog_label_params=["width","depth","height","finish"])
