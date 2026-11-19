"""Distinct ChatGPT-authored parametric outdoor_climbing_frame/metal Form."""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.items._night14_contract import install_form
from interior_engine.catalog.items.tableware import material_variant

# 2026-11-19 Claude r20 repair (reviewer: 14/16 cm head-entrapment gaps between the long-side
# guard rail, handrail and top rail; 34 cm fall opening above the ladder-end guards; identical
# rounded-square puck holds in fabric/terracotta materials; climbing wall route dead-ending at
# the top stretcher). Now: vertical infill balusters (clear gap < 9 cm) close every guard bay
# from the guard rail up to the top rail on both long sides, both sides of the ladder entry and
# both sides of a framed monkey-bar access opening on the deck's inner end (new guard panels
# there too); the holds are four moulded resin shapes (jugs, slopers, pinches, crimps) in
# Form-local textured resin materials, each with a stainless bolt head; two top-out grab poles
# with a cross grab bar run from the wall's top stretcher to the monkey-bar end rail.

_RESIN=(("r20_climb_resin_orange",("#C9652A","#DE7C3A")),
        ("r20_climb_resin_teal",("#246F78","#33878F")),
        ("r20_climb_resin_charcoal",("#26292D","#383B40")),
        ("r20_climb_resin_yellow",("#C99A2A","#DDB441")))

def _resin(k):
    key,ramp=_RESIN[k%len(_RESIN)]
    return material_variant("lacquer_cream",key,ramp=ramp,rough=.58,noise_scale=900,bump_strength=.25)

def _set_mat(ob,mat):
    if ob.data.materials:ob.data.materials[0]=mat
    else:ob.data.materials.append(mat)
    return ob

def _ellipsoid(o,n,radii,c,mat,rx=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=tuple(v/100 for v in c))
    ob=attach(bpy.context.object,o,n)
    ob.scale=tuple(r/100 for r in radii)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for poly in ob.data.polygons:poly.use_smooth=True
    ob.rotation_euler[0]=rx
    return _set_mat(ob,mat)

def _hold(o,k,shape,fx,y,z,mat,tilt):
    """Bolt-on resin hold on the wall face plane x=fx, projecting +x (max x <= fx+4.3)."""
    n="climbing_hold_%d_%s"%(k,shape)
    if shape=="jug":
        _ellipsoid(o,n,(2.6,5.2,3.6),(fx+1.6,y,z),mat,tilt)
        _ellipsoid(o,n+"_lip",(1.9,4.0,1.5),(fx+2.1,y,z-2.2),mat,tilt)
        front=fx+4.2
    elif shape=="sloper":
        _ellipsoid(o,n,(2.2,6.4,4.8),(fx+1.3,y,z),mat,tilt)
        front=fx+3.5
    elif shape=="pinch":
        # r21: the base disc used to be tilted about the cone axis' perpendicular, so a tilted pinch
        # dug through the 2.5 cm panel and showed on its back. Now the cone axis is the wall
        # normal (+x) and the tilt only spins the elongated footprint about that normal (ZYX
        # order => R = Rx(tilt)*Ry(90deg)); the base sits 0.1 cm into the front face.
        bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.034,radius2=.017,depth=.04,
                                        location=((fx+1.9)/100,y/100,z/100))
        ob=attach(bpy.context.object,o,n)
        ob.scale=(1.0,1.45,1.0)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.rotation_mode="ZYX";ob.rotation_euler=(tilt,math.pi/2,0.0)
        b=ob.modifiers.new("moulded_round","BEVEL");b.width=.006;b.segments=3
        for poly in ob.data.polygons:poly.use_smooth=True
        _set_mat(ob,mat)
        front=fx+3.9                                              # bolt on the cone tip
    else:
        ob=cube(o,n,(3.0,10.0,2.8),(fx+.8,y,z),"lacquer_cream",9)
        ob.rotation_euler[0]=tilt
        _set_mat(ob,mat)
        front=fx+2.3
    bolt=cylinder(o,"hold_bolt_%d"%k,.75,.5,(front-.15,y,z),"stainless",12,.3)
    bolt.rotation_euler[1]=math.pi/2
    return y,z

def _tnut(o,k,bx,y,z):
    """Flush T-nut flange with the bolt tip on the panel back face plane x=bx (facing -x)."""
    fl=cylinder(o,"hold_tnut_%d"%k,2.0,.4,(bx-.15,y,z),"metal_light",20,.6)
    fl.rotation_euler[1]=math.pi/2
    tip=cylinder(o,"hold_bolt_tip_%d"%k,.6,.6,(bx-.5,y,z),"stainless",12,.2)
    tip.rotation_euler[1]=math.pi/2

def _balusters(o,name,a,b,n,zg,zt,mat,axis):
    """n vertical infill bars evenly between two upright centrelines a and b (along x or y)."""
    for k in range(1,n+1):
        v=a+(b-a)*k/(n+1)
        p0=(v,axis,zg) if name[0]=="x" else (axis,v,zg)
        line(o,name[2:]+"_%d"%(k-1),[p0,(p0[0],p0[1],zt)],17,mat)

# 2026-11-19 Claude r18 repair (reviewer: floating ladder stubs, braces ending in mid-air, no
# platform/play surface, hairline splayed posts with offset duplicate segments, flat placeholder
# colours, bbox 223x115x192 vs declared 250x140x205). Rebuilt as a real two-bay play frame.
# 2026-11-19 Claude r19 repair (reviewer: ladder rungs only near the ground, stacked foot plates
# on the ladder leg, J-stub guard uprights and oak slivers beside the guard panels, scaffold-like
# X bracing, monkey bars out of reach from a mid-height deck). Now: the deck is raised to 60 % of
# the height; an inclined ladder stands outside the platform end on its own feet with evenly
# spaced rungs up to the deck and stiles that rise into closed hoop grab rails tied to the corner
# posts; end guard panels close the ladder opening; deck boards stop inside the posts; the X
# braces are replaced by an HDPE climbing wall with resin holds; scaffold knee braces become
# bent-tube fillet gussets; posts get moulded junction collars; monkey bars are thicker with
# rubber grip sleeves. The evaluated bbox stays exactly on the declared w x d x h.

def _arc_gusset(o,name,corner,dx,dy,r,zt,mat):
    """Quarter-circle bent-tube fillet between a post and a top rail (ends on both centrelines)."""
    # Fillet centred at (corner + r*dir, zt - r): a=0 lies on the post at zt-r, a=90 on the rail
    # at corner + r*dir; the arc is tangent to both tubes.
    x,y=corner
    c=(x+dx*r,y+dy*r,zt-r)
    pts=[(c[0]-dx*r*math.cos(math.radians(90*k/8)),c[1]-dy*r*math.cos(math.radians(90*k/8)),
          c[2]+r*math.sin(math.radians(90*k/8))) for k in range(9)]
    line(o,name,pts,16,mat)

def metal(p):
 o=root("outdoor_climbing_frame_metal")
 w,d,h=p["width"],p["depth"],p["height"]
 b,t=p["body"],p["trim"]
 xp=w/2-5;yp=d/2-5                    # outer post centrelines (5 cm in from the plate edge)
 run=round(w*.16,1)                   # ladder horizontal run outside the platform end
 xa=-xp+run                           # platform-end post pair
 xm=xa+(xp-xa)*.45                    # middle post pair: platform bay | monkey-bar bay
 zt=h-4                               # top rail centreline
 zp=round(h*.60,1)                    # platform deck top
 zb=zp-4.6                            # deck bearer centreline
 R=24;RR=21;RG=17                     # tube radii in mm: posts, rails, rungs/bars
 # Posts, base plates, moulded junction collars and domed caps.
 for i,x in enumerate((xa,xm,xp)):
  for j,y in enumerate((-yp,yp)):
   n="%d_%d"%(i,j)
   line(o,"post_"+n,[(x,y,1.0),(x,y,h-1.5)],R,t)
   cube(o,"base_plate_"+n,(10,10,1.2),(x,y,.6),t,1.5)
   cylinder(o,"post_cap_"+n,2.8,2.0,(x,y,h-1.0),"rubber_black",24,.6)
   cylinder(o,"top_collar_"+n,3.3,5.8,(x,y,zt-1.4),"rubber_black",24,1.2)
   if i<2:
    cylinder(o,"deck_collar_"+n,3.2,7.0,(x,y,zb),"rubber_black",24,1.2)
 # Perimeter top rails and end/middle top cross rails.
 for j,y in enumerate((-yp,yp)):
  line(o,"top_rail_long_%d"%j,[(xa,y,zt),(xp,y,zt)],RR,t)
 for i,x in enumerate((xa,xm,xp)):
  line(o,"top_rail_cross_%d"%i,[(x,-yp,zt),(x,yp,zt)],RR,t)
 # Bent-tube fillet gussets at the post/top-rail corners (replace the scaffold knee braces).
 r=18
 for j,y in enumerate((-yp,yp)):
  s=1 if y<0 else -1
  _arc_gusset(o,"gusset_a_%d"%j,(xa,y),1,0,r,zt,t)
  _arc_gusset(o,"gusset_ml_%d"%j,(xm,y),-1,0,r,zt,t)
  _arc_gusset(o,"gusset_mr_%d"%j,(xm,y),1,0,r,zt,t)
  _arc_gusset(o,"gusset_p_%d"%j,(xp,y),-1,0,r,zt,t)
  _arc_gusset(o,"gusset_end_a_%d"%j,(xa,y),0,s,r,zt,t)
  _arc_gusset(o,"gusset_end_p_%d"%j,(xp,y),0,s,r,zt,t)
 # Monkey bars across the second bay (ends buried in the long top rails) with rubber grips.
 L=xp-xm;nbars=max(3,int(L/24))
 for k in range(nbars):
  x=xm+L*(k+1)/(nbars+1)
  line(o,"monkey_bar_%d"%k,[(x,-yp,zt),(x,yp,zt)],RG,"metal_light")
  line(o,"monkey_grip_%d"%k,[(x,-yp*.42,zt),(x,yp*.42,zt)],21,"rubber_black")
 # Climbing wall on the monkey-bar end frame: framed HDPE panel with resin holds outside.
 zl,zw=16.0,152.0
 line(o,"wall_stretcher_low",[(xp,-yp,zl),(xp,yp,zl)],RR,t)
 line(o,"wall_stretcher_top",[(xp,-yp,zw),(xp,yp,zw)],RR,t)
 wx=xp-1.0                            # wall plane, inside the post tubes, leaves room for holds
 cube(o,"climbing_wall",(2.5,2*yp-2.0,zw-zl-2.0),(wx,0,(zl+zw)/2),b,4)
 holds=[(-.55,.12),(.35,.18),(-.10,.30),(.60,.36),(-.60,.46),(.15,.52),(-.30,.64),
        (.50,.70),(-.05,.80),(.35,.90),(-.50,.92),(.05,1.0)]
 shapes=("jug","crimp","sloper","pinch","jug","pinch","crimp","sloper","jug","crimp","pinch","jug")
 tilts=(.35,-.25,.6,0.0,-.4,.9,.2,-.7,.1,-.3,.5,0.0)
 fx=wx+1.25                           # wall face plane
 for k,(fy,fz) in enumerate(holds):
  zz=zl+8+(zw-zl-22)*fz
  hy,hz=_hold(o,k,shapes[k],fx,fy*(yp-10),zz,_resin(k*3//2),tilts[k])
  _tnut(o,k,wx-1.25,hy,hz)             # r21: visible T-nut/bolt backs on the panel rear face
 # Top-out: two grab poles from the wall's top stretcher up to the end top rail with a cross
 # grab bar, so the route continues to the monkey-bar end instead of dead-ending at z 152.
 for j,s in enumerate((-1,1)):
  line(o,"top_out_grab_pole_%d"%j,[(xp,s*18,zw),(xp,s*18,zt)],RG,t)
 line(o,"top_out_grab_bar",[(xp,-18,zw+26),(xp,18,zw+26)],RG,"metal_light")
 line(o,"top_out_grip",[(xp,-12,zw+26),(xp,12,zw+26)],21,"rubber_black")
 # Platform frame: deck bearers on post centrelines just under the boards.
 for j,y in enumerate((-yp,yp)):
  line(o,"deck_bearer_long_%d"%j,[(xa,y,zb),(xm,y,zb)],RR,t)
 for i,x in enumerate((xa,xm)):
  line(o,"deck_bearer_cross_%d"%i,[(x,-yp,zb),(x,yp,zb)],RR,t)
 line(o,"deck_joist_mid",[((xa+xm)/2,-yp,zb),((xa+xm)/2,yp,zb)],RG,t)
 line(o,"end_stretcher_low",[(xa,-yp,zl),(xa,yp,zl)],RR,t)
 # Oak deck boards along x; ends stop inside the posts so nothing shows beside the guards.
 nb=9;gap=1.0;bw=(2*yp-(nb-1)*gap)/nb;bl=xm-xa-4.0
 for k in range(nb):
  y=-yp+bw/2+k*(bw+gap)
  cube(o,"deck_board_%d"%k,(bl,bw,2.8),((xa+xm)/2,y,zp-1.4),"oak",2)
 # Guard panels on both long sides, framed by a top rail and a handrail between the posts.
 zh=zp+58;zg=zp+40
 for j,y in enumerate((-yp,yp)):
  cube(o,"guard_panel_%d"%j,(xm-xa-2.0,1.8,46),((xa+xm)/2,y,zp+17),b,4)
  line(o,"guard_top_rail_%d"%j,[(xa,y,zg),(xm,y,zg)],RR,t)
  line(o,"handrail_%d"%j,[(xa,y,zh),(xm,y,zh)],RR,t)
  # Infill bars guard rail -> top rail: 8 bars, clear gap (85.2-8*3.4)/9 = 6.4 cm < 9 cm.
  _balusters(o,"x_guard_infill_%d"%j,xa,xm,8,zg,zt,t,y)
 # Inner deck end facing the monkey bars: framed 50 cm access opening, guarded either side.
 ua=25.0
 for j,s in enumerate((-1,1)):
  line(o,"bar_access_upright_%d"%j,[(xm,s*ua,zb),(xm,s*ua,zt)],RR,t)
  pw=yp-ua
  cube(o,"inner_guard_panel_%d"%j,(1.8,pw-2.0,46),(xm,s*(ua+pw/2),zp+17),b,4)
  line(o,"inner_guard_rail_%d"%j,[(xm,s*ua,zg),(xm,s*yp,zg)],RR,t)
  line(o,"inner_handrail_%d"%j,[(xm,s*ua,zh),(xm,s*yp,zh)],RR,t)
  # 3 bars between upright (r 2.1) and post (r 2.4): clear gap (35.5-3*3.4)/4 = 6.3 cm.
  _balusters(o,"y_inner_infill_%d"%j,s*ua,s*yp,3,zg,zt,t,xm)
 # Inclined ladder outside the platform end: stiles from their own feet to the deck bearer,
 # then rising as grab handles that bend into closed hoops tied to the corner posts.
 sy=24;rb=8
 for j,s in enumerate((-1,1)):
  y=s*sy
  pts=[(xa-run,y,1.2),(xa,y,zb),(xa,y,zh-rb)]
  for k in range(1,9):
   a=math.radians(90*k/8)
   pts.append((xa,y+s*(rb-rb*math.cos(a)),zh-rb+rb*math.sin(a)))
  pts.append((xa,s*yp,zh))
  line(o,"ladder_stile_%d"%j,pts,RR,t)
  cube(o,"ladder_foot_%d"%j,(10,10,1.2),(xa-run,y,.6),t,1.5)
  # End guard panel and top rail closing the gap between the stile and the corner post.
  pw=yp-sy
  cube(o,"end_guard_panel_%d"%j,(1.8,pw,46),(xa,s*(sy+pw/2),zp+17),b,4)
  line(o,"end_guard_rail_%d"%j,[(xa,y,zg),(xa,s*yp,zg)],RR,t)
  # Infill above the end guard up to the top cross rail (the stile hoop is the handrail):
  # 3 bars between stile (r 2.1) and post (r 2.4), clear gap (36.5-3*3.4)/4 = 6.6 cm < 9 cm.
  _balusters(o,"y_end_infill_%d"%j,y,s*yp,3,zg,zt,t,xa)
 nr=5
 for k in range(1,nr+1):
  z=zb*k/(nr+1)
  x=xa-run+run*(z-1.2)/(zb-1.2)
  line(o,"ladder_rung_%d"%(k-1),[(x,-sy,z),(x,sy,z)],RG,"metal_light")
 return o

def install(register):
 install_form(register,"outdoor_climbing_frame","metal",metal,[250, 140, 205],"Distinct original geometry for outdoor_climbing_frame metal",role="equipment")
