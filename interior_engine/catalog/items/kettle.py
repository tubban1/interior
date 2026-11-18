"""S1 slot 74: kettle/electric, true distinct topology and authorized PBR slots.

2026-11-14 form QA round 2 (standalone generator, no longer forwards to _win_batch_74_83): the
spout was a stub tube on the same side as the handle, a flat white water-gauge plate floated off
the body and the faceted body read as noisy grey.

2026-11-18 repair r10 (review: a bulbous floating spout blob, a percolator silhouette with a wide
flat lid and cone body, a flat white window strip, a faceted handle and a thin base disc without
cord): rebuilt as a modern cordless kettle.
- Body: one hollow turned shell (outer wall, rolled rim, inner wall, inner floor) on a black
  heel band; the pouring spout is pulled out of the rim and upper wall on +X like a pressed
  steel kettle, so it is a real open channel continuous with the body, with a dark limescale
  filter visible inside it.
- Lid: a low domed lid that seats inside the rim, with a hinge at the handle and a lift knob.
- Handle on -X: one smooth Catmull-Rom tube rooted in the body at both ends, with a lid release
  button on top and the power switch at its foot.
- Water window: blue-tinted window in a black frame inset into the front wall.
- Power base: turned base with a rounded edge and a centre connector; a cord leaves through a
  rear notch and wraps along the base into its cord-storage slot.
"""
import math
import bpy
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items.lamp import lathe
from interior_engine.catalog.items.tableware import material_variant
from interior_engine.catalog.items import _win_batch_74_83 as base


def _catmull(pts,per=8):
    P=[pts[0]]+list(pts)+[pts[-1]];out=[]
    for k in range(len(pts)-1):
        p0,p1,p2,p3=P[k],P[k+1],P[k+2],P[k+3]
        for i in range(per):
            t=i/per
            out.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t
                                 +(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in range(3)))
    out.append(tuple(pts[-1]));return out


def _pull_spout(ob,zs,zr,reach,lift,power=6):
    """Pull the rim and upper wall outward / upward on +X into a pouring spout (like a pressed
    steel kettle): outer and inner wall move together, so the spout stays an open channel."""
    for v in ob.data.vertices:
        x,y,z=(c*100 for c in v.co)
        rr=math.hypot(x,y)
        if rr<1e-6:continue
        wa=max(0.0,x/rr)**power
        wz=min(1.0,max(0.0,(z-zs)/(zr-zs)))**2
        k=wa*wz
        if k<=0:continue
        s=(rr+reach*k)/rr
        v.co=(x*s/100,y*s/100,(z+lift*k)/100)
    ob.data.update()


def generate(p):
    o=root("kettle_electric");w,d,h,m=p["width"],p["depth"],p["height"],p["finish"]
    rb=min(d/2-.8,w/2-1.3)          # power base radius
    bz=3.4                           # top of the power base
    z0=bz-.1                         # kettle heel bottom (sits slightly into the base top)
    zh=z0+1.2                        # heel top / body bottom
    zr=h-3.2                         # rim height
    r1=min(w*.36,d*.38)              # body radius just above the heel
    r2=r1*.86                        # body radius at the rim
    wall=.4
    def r_at(z):return r1+(r2-r1)*(z-zh)/(zr-zh)
    # --- power base: turned, rounded edge, centre connector
    lathe(o,"power_base",[(0,0),(rb-.6,0),(rb-.1,.25),(rb,.8),(rb,bz-1.0),(rb-.35,bz-.35),
                          (rb-1.1,bz),(0,bz)],"ceramic_charcoal",96)
    lathe(o,"base_connector",[(0,bz-.1),(1.6,bz-.1),(1.4,bz+.35),(0,bz+.35)],"metal_dark",40)
    cube(o,"cord_exit_notch",(2.6,1.0,1.1),(0,rb-.35,.55),"rubber_black",bevel_mm=2)
    R=rb+.37;zc=.36
    cord=[(1.6,rb-1.0,zc),(.6,rb,zc)]   # leaves the notch tangentially (bend radius > 4x cord radius)
    for deg in range(100,171,8):
        a=math.radians(deg);cord.append((R*math.cos(a),R*math.sin(a),zc))
    a=math.radians(182);cord.append(((R-.6)*math.cos(a),(R-.6)*math.sin(a),zc))
    line(o,"power_cord",_catmull(cord,4),3.5,"rubber_black")
    # --- kettle heel band (black) and hollow turned body with pulled spout
    lathe(o,"heel_band",[(0,z0),(r1-.4,z0),(r1+.08,z0+.3),(r1+.08,zh+.1),(0,zh+.1)],"rubber_black",96)
    prof=[(0,zh),(r1-.5,zh),(r1,zh+.4)]
    n=14
    for i in range(1,n+1):
        z=zh+.4+(zr-.3-zh-.4)*i/n;prof.append((r_at(z),z))
    prof+=[(r2-.05,zr),(r2-.2,zr+.12),(r2-wall+.05,zr)]
    for i in range(n,0,-1):
        z=zh+.8+(zr-.3-zh-.8)*i/n;prof.append((r_at(z)-wall,z))
    prof+=[(r1-wall-.4,zh+.6),(0,zh+.6)]
    body=lathe(o,"stainless_body_with_spout",prof,m,96)
    zs=zr-7.0;reach=min(3.4,w/2-r2-1.0);lift=1.5
    _pull_spout(body,zs,zr,reach,lift)
    zf=zr-1.1
    cylinder(o,"spout_limescale_filter",r_at(zf)-wall-.05,.25,(0,0,zf),"metal_dark",72,.6)
    # --- domed lid seated in the rim, hinge, lift knob
    rl=r2-wall-.05
    lathe(o,"lid",[(0,zr-.6),(rl,zr-.6),(rl,zr-.05),(r2-.1,zr+.05),(r2-.1,zr+.3),(r2-.4,zr+.55),
                   (rl*.7,zr+.95),(rl*.35,zr+1.15),(0,zr+1.2)],m,96)
    kz0=zr+1.0
    lathe(o,"lid_lift_knob",[(0,kz0),(1.5,kz0),(1.55,kz0+.4),(1.35,h-.5),(1.0,h-.1),(.6,h),(0,h)],"rubber_black",48)
    cube(o,"lid_hinge",(2.2,2.6,1.0),(-(r2-.3),0,zr+.35),"rubber_black",bevel_mm=3)
    # --- handle on -X: smooth tube rooted in the body at both ends
    tr=1.2;xo=-w/2+tr
    zu,zl=zr-1.6,zh+3.8
    pts=[(-r_at(zu)+.8,0,zu),(-r_at(zu)-1.2,0,zu+.4),(xo+.4,0,zu-.6),(xo,0,zu-3.2),
         (xo,0,zl+5.0),(xo+.4,0,zl+2.1),(xo+1.4,0,zl+.6),(-r_at(zl)+.8,0,zl)]
    line(o,"handle",_catmull(pts),tr*10,"rubber_black")
    bx,_,bz2=pts[1]
    cube(o,"lid_release_button",(1.8,1.3,.6),(bx,0,bz2+tr-.15),"metal_dark",bevel_mm=2)
    zsw=zl-tr-.45
    cube(o,"power_switch",(1.8,1.5,.9),(-r_at(zsw)-.6,0,zsw),"metal_dark",bevel_mm=2)
    # --- blue-tinted water window in a black frame, inset in the front (-Y) wall
    material_variant("glass_opal","kettle_window_r10",color="#6E9FB8",rough=.12)
    wz=(zh+zr)/2-1.0;wl=(zr-zh)*.55
    tilt=math.atan2(r1-r2,zr-zh)
    fr=cube(o,"water_window_frame",(2.4,.45,wl+.8),(0,-r_at(wz)+.1,wz),"rubber_black",bevel_mm=1.5)
    fr.rotation_euler[0]=-tilt
    win=cube(o,"water_window",(1.5,.5,wl),(0,-r_at(wz)+.07,wz),"kettle_window_r10",bevel_mm=1.5)
    win.rotation_euler[0]=-tilt
    for i in range(3):
        zz=wz-wl*.3+i*wl*.3
        mk=cube(o,"water_level_mark_%d"%i,(.7,.2,.12),(0,-r_at(zz)-.23,zz),"metal_light",bevel_mm=.3)
        mk.rotation_euler[0]=-tilt
    return base.metadata(o,w,d,h,None,parts={"separate_parts":["power_base","stainless_body_with_spout","lid","handle","water_window","power_cord"],
        "layout":"spout +X, handle -X, level window -Y, cord exit +Y","not_electrically_operable":True})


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
