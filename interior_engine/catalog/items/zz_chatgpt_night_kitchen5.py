"""ChatGPT original 2026-11-15 kitchen forms: five semantically distinct parameterized geometries.
Isolated worktree only; pending independent review, never auto publish.

2026-11-17 repair round 4 (base door, faucet, island, tall appliance): real frameless casework
(full-overlay fronts, top deck over the sides, recessed plinth on adjustable feet), a smooth
pull-out faucet with docked spray head, an island with a closed drawer box beside the open bay,
and a tall housing with glazed oven / microwave cavities, fillers and an upper door.
Conventions: back on +Y, fronts face -Y, x centred, floor items stand on z=0, all inputs in cm.
"""
import math
import bpy
from interior_engine.catalog.modeling import root,cube,cylinder,line,attach
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.lamp import lathe,rod,ring,tube,_round
from interior_engine.materials.pbr import create


# ---------------------------------------------------------------- shared helpers (repair round 4)
def _bar_pull(o,part,cx,cz,yf,length,horizontal,mat="stainless",stand=2.4,r=.6):
 """Bar handle on a front whose face is at y=yf; protrudes to yf-stand-r."""
 L=length
 if horizontal:
  a,b=(cx-L/2,yf-stand,cz),(cx+L/2,yf-stand,cz)
  posts=[(cx-L/2+1.5,cz),(cx+L/2-1.5,cz)]
 else:
  a,b=(cx,yf-stand,cz-L/2),(cx,yf-stand,cz+L/2)
  posts=[(cx,cz-L/2+1.5),(cx,cz+L/2-1.5)]
 rod(o,part,a,b,r,r,mat,24,min(.35,r*.5))
 for i,(px,pz) in enumerate(posts):
  rod(o,part+"_post_%d"%i,(px,yf+.2,pz),(px,yf-stand,pz),r*.72,r*.72,mat,16,.1)


def _feet(o,xs,ys,height):
 """Adjustable plastic/steel cabinet feet (stem + pad) standing on z=0 up to the carcass bottom."""
 for i,x in enumerate(xs):
  for j,y in enumerate(ys):
   rod(o,"adjustable_foot_%d_%d"%(i,j),(x,y,0),(x,y,height),1.5,1.5,"metal_dark",20,.2)
   rod(o,"adjustable_foot_pad_%d_%d"%(i,j),(x,y,0),(x,y,1.0),2.1,2.1,"metal_dark",24,.3)


def _frame(o,part,x0,x1,z0,z1,ix0,ix1,iz0,iz1,y0,y1,mat,bevel_mm=1.2):
 """Rectangular slab (x0..x1, y0..y1, z0..z1) with a rectangular window hole (ix0..ix1, iz0..iz1)
 through Y: a single closed mesh, outward normals, no internal faces."""
 O=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];I=[(ix0,iz0),(ix1,iz0),(ix1,iz1),(ix0,iz1)]
 verts=[(x/100,y0/100,z/100) for x,z in O]+[(x/100,y0/100,z/100) for x,z in I]
 verts+=[(x/100,y1/100,z/100) for x,z in O]+[(x/100,y1/100,z/100) for x,z in I]
 of,inf,ob,ib=(lambda k:k%4),(lambda k:4+k%4),(lambda k:8+k%4),(lambda k:12+k%4)
 faces=[]
 for k in range(4):
  faces.append((of(k),of(k+1),inf(k+1),inf(k)))      # front ring (-Y)
  faces.append((ob(k),ib(k),ib(k+1),ob(k+1)))        # back ring (+Y)
  faces.append((of(k),ob(k),ob(k+1),of(k+1)))        # outer sides
  faces.append((inf(k),inf(k+1),ib(k+1),ib(k)))      # window reveals
 me=bpy.data.meshes.new(part);me.from_pydata(verts,[],faces);me.update()
 ob_=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob_)
 attach(ob_,o,part)
 if bevel_mm:
  bv=ob_.modifiers.new("real_edge_radius","BEVEL");bv.width=bevel_mm/1000;bv.segments=2
  ob_.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 me.materials.append(create(mat))
 return ob_


def _slab_uv(ob,size,tile_m=.60):
 """Author 'authored_m' UVs for a stone slab: the edges are folded out of the top (veins run over
 the arris like a mitred slab) and the whole unfolded slab fits inside ONE seamless texture tile,
 so a long worktop shows no repeating vein pattern. Exporter divides these metres by the tile."""
 sx,sy,sz=(v/100 for v in size)
 k=tile_m*.94/max(sx+2*sz,sy+2*sz)
 me=ob.data;uvl=me.uv_layers.new(name="authored_m")
 for poly in me.polygons:
  n=poly.normal;ax=max(range(3),key=lambda i:abs(n[i]))
  for li in poly.loop_indices:
   x,y,z=me.vertices[me.loops[li].vertex_index].co
   dz=sz/2-z
   if ax==2:u,v=x,y
   elif ax==1:u,v=x,(sy/2+dz if n[1]>0 else -sy/2-dz)
   else:u,v=(sx/2+dz if n[0]>0 else -sx/2-dz),y
   uvl.data[li].uv=(u*k+.5,v*k+.5)


def kitchen_base_door(p):
 """Frameless base unit: top deck over both sides, full-overlay door covering the carcass front,
 concealed hinges, bar pull, recessed plinth clipped to four adjustable feet. Depth = p['depth']
 including the pull."""
 w,d,h=p["width"],p["depth"],p["height"]
 o=root("kitchen_base_door")
 car=p["carcass"];t=1.8;P=10.0;FT=1.9
 yf=-d/2+3.0            # door face; the pull protrudes exactly 3.0 cm to y=-d/2
 yc=yf+FT+.1            # carcass front edge (1 mm behind the door back)
 D=d/2-yc;cy=(yc+d/2)/2
 zs1=h-2.0              # sides stop under the top deck
 for s in (-1,1):
  cube(o,"cabinet_side_"+str(s),(t,D,zs1-P),(s*(w-t)/2,cy,(P+zs1)/2),car,1.2)
 cube(o,"carcass_deck_top",(w,D,2),(0,cy,h-1),car,1.2)
 cube(o,"carcass_deck_bottom",(w-2*t,D-.8,t),(0,cy-.4,P+t/2),car,1.0)
 cube(o,"back_board",(w-2*t,.8,zs1-P-t),(0,d/2-.4,(P+t+zs1)/2),car,.4)
 sy0,sy1=yc+2.0,d/2-.8
 cube(o,"internal_shelf",(w-2*t,sy1-sy0,t),(0,(sy0+sy1)/2,(P+t+zs1)/2),car,1.0)
 dz0,dz1=P+.3,h-.3
 cube(o,"door_face",(w-.4,FT,dz1-dz0),(0,yf+FT/2,(dz0+dz1)/2),p["door"],1.6)
 _bar_pull(o,"door_handle",0,h-9.0,yf,min(max(w*.4,16),32),True)
 # concealed cup hinges: plate on the left side's inner face, arm reaching the door back
 for i,z in enumerate((dz0+11,dz1-11)):
  xi=-w/2+t
  cube(o,"door_hinge_plate_%d"%i,(1.0,5.0,3.4),(xi+.5,yc+6.0,z),"stainless",.3)
  cube(o,"door_hinge_%d"%i,(1.2,yc+7.0-(yf+FT-.05),1.4),(xi+1.5,(yc+7.0+yf+FT-.05)/2,z),"stainless",.3)
 # recessed plinth (matches the door) clipped to the front feet
 ky=yc+5.0
 cube(o,"recessed_toe_kick",(w-.4,1.6,P),(0,ky+.8,P/2),p["door"],1.0)
 fx=(-(w/2-5),w/2-5);fy=(ky+1.6+2.5,d/2-5)
 _feet(o,fx,fy,P)
 for i,x in enumerate(fx):
  c0,c1=ky+1.5,fy[0]-1.4
  cube(o,"plinth_clip_%d"%i,(1.6,c1-c0,2.0),(x,(c0+c1)/2,4.0),"metal_dark",.2)
 set_dynamic(o,component_rules={"fixed_parts":["cabinet_side_-1","cabinet_side_1","door_face"],"material_slots":{"body":"carcass","door":"door"},"anchor_rules":{"wall_fixing_recommended":True}})
 return o


def _faucet_geometry(h,reach):
 zb=h*.45                                   # mixer body top
 Lh=8.5                                     # spray head length
 zc_min=max(Lh+3.4+4.0,zb+3.0)
 Rx=reach/2;Rz=max(4.0,min(reach/2,h-1.4-zc_min))
 zc=h-1.4-Rz                                # spring line of the swan neck
 return zb,Lh,Rx,Rz,zc


def kitchen_faucet_pullout(p):
 """Single-lever pull-down mixer: turned flange and body, swivel collar, smooth elliptical swan
 neck (dense spline, no kinks), dock collar, visible hose stub and a slim docked spray head."""
 o=root("kitchen_faucet_pullout")
 h=p["height"];reach=p["reach"];m=p["finish"]
 zb,Lh,Rx,Rz,zc=_faucet_geometry(h,reach)
 lathe(o,"deck_mount_flange",_round([(0,0),(3.4,0),(3.4,.6),(3.0,1.3),(2.6,1.5),(0,1.5)],.3),m,64)
 lathe(o,"vertical_mixer_stem",_round([(0,1.2),(2.6,1.2),(2.4,zb),(0,zb)],.4),m,64)
 lathe(o,"mixer_collared_head",_round([(0,zb-.4),(2.5,zb-.4),(2.5,zb+.6),(1.9,zb+1.6),(0,zb+1.6)],.3),m,64)
 pts=[(0,0,zb+.6),(0,0,(zb+zc)/2)]
 n=56
 for i in range(n+1):
  a=math.pi*i/n
  pts.append((0,-Rx+Rx*math.cos(a),zc+Rz*math.sin(a)))
 pts.append((0,-reach,zc-1.2))
 neck=tube(o,"curved_swan_neck",pts,14,m)
 rod(o,"pullout_dock_collar",(0,-reach,zc-.6),(0,-reach,zc-2.4),1.75,1.75,m,40,.3)
 rod(o,"pullout_hose",(0,-reach,zc-2.2),(0,-reach,zc-3.6),.6,.6,"metal_dark",20,.1)
 ht=zc-3.4
 head=lathe(o,"pullout_spray_head",_round([(0,0),(1.85,0),(1.95,.8),(1.85,Lh*.55),(1.5,Lh-1.0),(1.15,Lh),(0,Lh)],.3),m,48)
 head.location=(0,-reach/100,(ht-Lh)/100)
 face=lathe(o,"spray_nozzle",[(0,-.15),(1.5,-.15),(1.5,.25),(0,.25)],"metal_dark",48)
 face.location=(0,-reach/100,(ht-Lh)/100)
 nz=ring(o,"spray_nozzle_ring",.9,0,.12,"stainless",24)
 nz.location=(0,-reach/100,(ht-Lh-.15)/100)
 rod(o,"spray_mode_button",(0,-reach-1.5,ht-Lh*.5),(0,-reach-2.15,ht-Lh*.5),.55,.55,"metal_dark",20,.15)
 # side lever: turned hub + tapered paddle angled 25 degrees up
 zl=zb-3.0
 rod(o,"mixing_lever_hub",(2.0,0,zl),(4.2,0,zl),1.15,1.15,m,32,.3)
 a=math.radians(25)
 rod(o,"mixing_lever",(3.4,0,zl),(3.4+9*math.cos(a),0,zl+9*math.sin(a)),1.0,.65,m,24,.5)
 set_dynamic(o,component_rules={"fixed_parts":["deck_mount_flange","vertical_mixer_stem","curved_swan_neck"],"material_slots":{"body":"metal"},"anchor_rules":{"plumbing_connection":"illustrative_only"}})
 return o


def _island_dims(w,d,h):
 ox=oy=3.0;W,D=w-2*ox,d-2*oy
 return W,D


def kitchen_island_cooktop(p):
 """Island carcass: floor-length end gables, rear wall, top rail and bottom deck, a full-height
 divider closing a three-drawer bank under the hob beside an open shelf bay with equal-depth
 shelves, recessed plinths on both long sides, marble (or wood) worktop and a black glass-ceramic
 induction hob with printed zone rings and touch controls."""
 o=root("kitchen_island_cooktop");w,d,h=p["width"],p["depth"],p["height"]
 cab=p["cabinet"];te=2.0;t=1.9;P=10.0;TT=4.0
 W,D=_island_dims(w,d,h)
 zt=h-TT                                    # underside of the worktop
 zi0,zi1=P+t,zt-t                           # inner opening
 yfr=-D/2                                   # carcass front plane
 for s in (-1,1):
  cube(o,"island_end_panel_"+str(s),(te,D,zt),(s*(W-te)/2,0,zt/2),cab,1.5)
 iw=W-2*te
 cube(o,"rear_wall",(iw,t,zt-P),(0,D/2-t/2,(P+zt)/2),cab,1.0)
 cube(o,"island_base",(iw,D-t,t),(0,-t/2,P+t/2),cab,1.0)
 cube(o,"island_top_rail",(iw,D-t,t),(0,-t/2,zt-t/2),cab,1.0)
 # divider: drawer bank on the hob side (+X), open bay on the other
 bank=min(90.0,(iw-t)*.5)
 bx1=W/2-te;bx0=bx1-bank;xd=bx0-t/2
 cube(o,"bay_divider",(t,D-t,zi1-zi0),(xd,-t/2,(zi0+zi1)/2),cab,1.0)
 ox0,ox1=-W/2+te,xd-t/2
 sy0,sy1=yfr+1.0,D/2-t
 for k in (1,2):
  z=zi0+(zi1-zi0)*k/3
  cube(o,"open_storage_shelf_%d"%k,(ox1-ox0,sy1-sy0,t),((ox0+ox1)/2,(sy0+sy1)/2,z),cab,1.0)
 hs=zi1-zi0;parts=(.24,.38,.38);z=zi1;g=.3
 for i,f in enumerate(parts):
  z0,z1=z-hs*f,z;z=z0
  fz0,fz1=z0+g,z1-g
  cube(o,"drawer_front_%d"%i,(bank-2*g,1.9,fz1-fz0),((bx0+bx1)/2,yfr+.95,(fz0+fz1)/2),cab,1.6)
  hz=(fz0+fz1)/2 if fz1-fz0<20 else fz1-6.0
  _bar_pull(o,"drawer_pull_%d"%i,(bx0+bx1)/2,hz,yfr,min(max(bank*.35,16),32),True)
 for nm,yy in (("front_plinth",yfr+5.8),("rear_plinth",D/2-5.8)):
  cube(o,nm,(iw,1.6,P),(0,yy,P/2),cab,1.0)
 top=cube(o,"worktop_slab",(w,d,TT),(0,0,h-TT/2),p["top"],1.5)
 if p["top"]=="marble_white":
  _slab_uv(top,(w,d,TT))
 hw,hd=min(w*.42,80.0),min(d*.55,52.0);hx=w*.21
 cube(o,"ceramic_hob",(hw,hd,.8),(hx,0,h+.2),"glass_ceramic_black",.6)
 zr=h+.6
 zones=((-hw*.25,-hd*.23,min(hw,hd)*.18),(-hw*.25,hd*.23,min(hw,hd)*.135),
        (hw*.25,-hd*.23,min(hw,hd)*.135),(hw*.25,hd*.23,min(hw,hd)*.18))
 for i,(zx,zy,r) in enumerate(zones):
  for j,rr in enumerate((r,r*.42)):
   rg=ring(o,"induction_ring_%d_%d"%(i,j),rr,0,.12,"stone_light",64)
   rg.location=((hx+zx)/100,zy/100,zr/100)
 cube(o,"touch_slider",(hw*.28,.5,.2),(hx,-hd/2+3.2,zr),"stone_light",0)
 for i in range(4):
  cylinder(o,"touch_control_%d"%i,.55,.2,(hx+hw*.14+2.5+i*2.4,-hd/2+3.2,zr),"stone_light",20,0)
 set_dynamic(o,support_surfaces=[{"name":"island_top","kind":"countertop","surface_height_cm":h,"size_cm":[w,d],"center_cm":[0,0,h],"max_load_kg":40}],component_rules={"fixed_parts":["worktop_slab","ceramic_hob","island_base"],"material_slots":{"top":"marble","carcass":"wood"},"anchor_rules":{"electric_installation":"illustrative_only"}})
 return o

def kitchen_sink_single_bowl(p):
 from math import cos, pi, sin
 import bpy
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create

 o=root("kitchen_sink_single_bowl")
 width,depth,bowl_depth=p["width"],p["depth"],p["bowl_depth"]
 half_w,half_d=width/2,depth/2
 steps=8
 rings=[]

 def rounded_ring(x,y,r,z):
  points=[]
  for corner,(cx,cy) in enumerate(((x-r,y-r),(-x+r,y-r),(-x+r,-y+r),(x-r,-y+r))):
   for i in range(steps):
    angle=(corner+i/(steps-1))*pi/2
    points.append((cx+r*cos(angle),cy+r*sin(angle),z))
  rings.append(points)

 def drain_ring(z):
  rings.append([(3.2*cos(2*pi*i/(4*steps)),3.2*sin(2*pi*i/(4*steps)),z)
                for i in range(4*steps)])

 drain_ring(-bowl_depth)
 rounded_ring(half_w-8,half_d-8,4,-bowl_depth)
 rounded_ring(half_w-5,half_d-5,5,-bowl_depth+2.5)
 rounded_ring(half_w-4.5,half_d-4.5,5,-.4)
 rounded_ring(half_w-4,half_d-4,5,0)
 rounded_ring(half_w,half_d,2.3,0)
 rounded_ring(half_w,half_d,2.3,-.22)
 rounded_ring(half_w-4.2,half_d-4.2,5.3,-.22)
 rounded_ring(half_w-4.28,half_d-4.28,5.22,-.42)
 rounded_ring(half_w-4.78,half_d-4.78,5.22,-bowl_depth+2.42)
 rounded_ring(half_w-8,half_d-8,4,-bowl_depth-.22)
 drain_ring(-bowl_depth-.22)
 count=4*steps
 faces=[]
 for r in range(len(rings)):
  a,b=r*count,((r+1)%len(rings))*count
  for i in range(count):
   j=(i+1)%count
   faces.append((a+i,b+i,b+j,a+j))
 mesh=bpy.data.meshes.new("formed_basin")
 mesh.from_pydata([tuple(v/100 for v in point) for ring in rings for point in ring],[],faces)
 mesh.update()
 basin=bpy.data.objects.new("formed_basin",mesh)
 bpy.context.collection.objects.link(basin)
 attach(basin,o,"formed_basin")
 mesh.materials.append(create(p["finish"]))
 set_dynamic(o,component_rules={"fixed_parts":["formed_basin"],"material_slots":{"basin":p["finish"]},"anchor_rules":{"countertop_cutout_required":True,"plumbing_connection":"illustrative_only"}})
 return o

def _shell(o,part,x0,x1,y0,y1,z0,z1,mat):
 """Open-front appliance cavity (back, sides, roof, floor; 1 cm enamel walls)."""
 cube(o,part+"_back",(x1-x0,1.0,z1-z0),((x0+x1)/2,y1-.5,(z0+z1)/2),mat,.5)
 for s,x in ((0,x0+.5),(1,x1-.5)):
  cube(o,part+"_side_%d"%s,(1.0,y1-y0-1.0,z1-z0),(x,(y0+y1-1.0)/2,(z0+z1)/2),mat,.5)
 for s,z in (("floor",z0+.5),("roof",z1-.5)):
  cube(o,part+"_"+s,(x1-x0-2.0,y1-y0-1.0,1.0),((x0+x1)/2,(y0+y1-1.0)/2,z),mat,.5)


def _knob(o,part,x,z,yf,r,proud):
 rod(o,part+"_rosette",(x,yf+.2,z),(x,yf-.3,z),r+.6,r+.6,"metal_dark",32,.1)
 rod(o,part,(x,yf+.2,z),(x,yf-proud,z),r,r*.92,"stainless",32,.5)
 cube(o,part+"_mark",(.35,.4,r*.55),(x,yf-proud+.05,z+r*.45),"metal_dark",0)


def kitchen_tall_appliance(p):
 """Tall housing: carcass on a recessed plinth, bottom drawer, built-in oven (black glass door
 with a real window into an enamel cavity with racks, stainless control panel, display, proper
 knobs, full-width bar handle), combi microwave above (glazed door, turntable, keypad column,
 vertical pull), filler strips at the niche edges, and an upper door closing the top
 compartment. Overall depth = p['depth'] including the oven handle."""
 o=root("kitchen_tall_appliance");w,h,d=p["width"],p["height"],p["depth"]
 body=p["body"];t=1.9;P=10.0;FT=1.9
 yf=-d/2+4.3            # front plane of fronts and fascias; oven handle reaches y=-d/2
 yc=yf+2.0              # carcass front edge
 D=d/2-yc;cy=(yc+d/2)/2
 zs1=h-2.0
 for s in (-1,1):
  cube(o,"tower_side_"+str(s),(t,D,zs1-P),(s*(w-t)/2,cy,(P+zs1)/2),body,1.2)
 cube(o,"tower_deck_top",(w,D,2),(0,cy,h-1),body,1.2)
 cube(o,"tower_deck_bottom",(w-2*t,D-.8,t),(0,cy-.4,P+t/2),body,1.0)
 cube(o,"tower_back",(w-2*t,.8,zs1-P-t),(0,d/2-.4,(P+t+zs1)/2),body,.4)
 iw=w-2*t;aw=min(59.6,iw-.8)
 z_dr0,z_dr1=P+.3,P+30.0
 z_o0=z_dr1+.3;z_o1=z_o0+59.5
 z_m0=z_o1+.3;z_m1=z_m0+45.4
 z_u0,z_u1=z_m1+.3,h-.3
 # fixed decks behind the fascia joints (the appliances stand on them)
 dk=[(z_dr1-1.2,z_dr1+.7),(z_o1-.8,z_o1+1.1),(z_m1+.1,z_m1+2.0)]
 for i,(a,b) in enumerate(dk):
  # set 2 cm back so the filler strips (yc..yc+2) never share a face with a deck
  cube(o,"tower_shelf_%d"%i,(iw,D-2.8,b-a),(0,(yc+2.0+d/2-.8)/2,(a+b)/2),body,1.0)
 zq=(dk[2][1]+zs1)/2
 cube(o,"tower_upper_shelf",(iw,D-3.0,t),(0,cy+.7,zq),body,1.0)
 # filler strips closing the niche between the appliance fascias and the carcass sides
 if iw-aw>.3:
  fw=(iw-aw)/2-.05
  for s in (-1,1):
   cube(o,"appliance_filler_"+str(s),(fw,2.0,dk[2][0]-dk[0][1]),(s*(iw/2-fw/2),yc+1.0,(dk[0][1]+dk[2][0])/2),body,.3)
 # bottom drawer (overlay)
 cube(o,"bottom_drawer",(w-.4,FT,z_dr1-z_dr0),(0,yf+FT/2,(z_dr0+z_dr1)/2),body,1.6)
 _bar_pull(o,"bottom_drawer_pull",0,z_dr1-6.0,yf,min(max(w*.4,16),32),True)
 # ---- built-in oven
 dep_o=min(D-3.0,52.0)
 _shell(o,"oven_cavity",-aw/2,aw/2,yc+.05,yc+dep_o,dk[0][1],dk[1][0],"ceramic_charcoal")
 zd1=z_o0+48.2
 wx=aw/2-7.0;wz0,wz1=z_o0+8.0,zd1-11.0
 _frame(o,"lower_oven_face",-aw/2,aw/2,z_o0,zd1,-wx,wx,wz0,wz1,yf,yf+2.0,"glass_ceramic_black",1.2)
 cube(o,"lower_oven_glass",(2*wx+.6,.6,wz1-wz0+.6),(0,yf+1.0,(wz0+wz1)/2),"glass",.2)
 for k,zr in enumerate((z_o0+15.0,z_o0+27.0)):
  ry0,ry1=yc+4.0,yc+dep_o-4.0
  for s,yy in ((0,ry0),(1,ry1)):
   rod(o,"oven_rack_%d_bar_%d"%(k,s),(-(aw/2-.8),yy,zr),(aw/2-.8,yy,zr),.3,.3,"stainless",12,.1)
  for i in range(7):
   xx=-(aw/2-5)+i*(aw-10)/6
   rod(o,"oven_rack_%d_wire_%d"%(k,i),(xx,ry0-.2,zr),(xx,ry1+.2,zr),.22,.22,"stainless",10,.08)
 cube(o,"oven_controls",(aw,2.0,z_o1-zd1-.2),(0,yf+1.0,(zd1+.2+z_o1)/2),"stainless",.8)
 zk=(zd1+.2+z_o1)/2
 for i,s in enumerate((-1,1)):
  _knob(o,"oven_knob_%d"%i,s*(aw/2-8.0),zk,yf,1.9,2.6)
 cube(o,"oven_display",(16,.4,4.0),(0,yf+.1,zk),"display_gloss_black",.5)
 for i,x in enumerate((-13.0,-10.5,10.5,13.0)):
  rod(o,"oven_touch_%d"%i,(x,yf+.2,zk),(x,yf-.25,zk),.55,.55,"metal_dark",16,.1)
 _bar_pull(o,"oven_handle",0,zd1-4.5,yf,aw-12.0,True,"stainless",3.4,.9)
 # ---- combi microwave
 cw=14.0;dx1=aw/2-cw-.2
 dep_m=min(D-3.0,40.0)
 _shell(o,"microwave_cavity",-aw/2,aw/2,yc+.05,yc+dep_m,dk[1][1],dk[2][0],"ceramic_charcoal")
 mx0,mx1,mz0,mz1=-aw/2+5.0,dx1-7.0,z_m0+5.0,z_m1-5.0
 _frame(o,"upper_microwave_face",-aw/2,dx1,z_m0,z_m1,mx0,mx1,mz0,mz1,yf,yf+2.0,"glass_ceramic_black",1.2)
 cube(o,"upper_microwave_glass",(mx1-mx0+.6,.6,mz1-mz0+.6),((mx0+mx1)/2,yf+1.0,(mz0+mz1)/2),"glass",.2)
 tr=min(11.0,(mx1-mx0)/2-2.0)
 cylinder(o,"microwave_turntable",tr,.6,((mx0+mx1)/2,yc+dep_m/2,dk[1][1]+1.3),"glass",64,.5)
 kx=aw/2-cw/2
 cube(o,"microwave_keypad",(cw,2.0,z_m1-z_m0),(kx,yf+1.0,(z_m0+z_m1)/2),"stainless",.8)
 cube(o,"microwave_display",(cw-4,.4,3.5),(kx,yf+.1,z_m1-6.0),"display_gloss_black",.5)
 for r_ in range(3):
  for c_ in (-1,1):
   x=kx+c_*2.8;z=z_m1-12.0-r_*4.2
   rod(o,"microwave_button_%d_%d"%(r_,c_+1),(x,yf+.2,z),(x,yf-.35,z),.75,.75,"metal_dark",16,.12)
 _knob(o,"microwave_knob",kx,z_m0+11.0,yf,2.0,2.4)
 _bar_pull(o,"microwave_handle",dx1-3.5,(z_m0+z_m1)/2,yf,z_m1-z_m0-14.0,False,"stainless",2.6,.7)
 # ---- upper door closing the top compartment
 cube(o,"upper_door",(w-.4,FT,z_u1-z_u0),(0,yf+FT/2,(z_u0+z_u1)/2),body,1.6)
 _bar_pull(o,"upper_door_pull",0,z_u0+6.0,yf,min(max(w*.4,16),32),True)
 # recessed plinth on adjustable feet
 ky=yc+5.0
 cube(o,"load_bearing_plinth",(w-.4,1.6,P),(0,ky+.8,P/2),body,1.0)
 fx=(-(w/2-5),w/2-5);fy=(ky+1.6+2.5,d/2-5)
 _feet(o,fx,fy,P)
 for i,x in enumerate(fx):
  c0,c1=ky+1.5,fy[0]-1.4
  cube(o,"plinth_clip_%d"%i,(1.6,c1-c0,2.0),(x,(c0+c1)/2,4.0),"metal_dark",.2)
 set_dynamic(o,component_rules={"fixed_parts":["tower_side_-1","tower_side_1","lower_oven_face","upper_microwave_face"],"material_slots":{"carcass":"wood","appliances":"metal"},"anchor_rules":{"electrical_installation":"illustrative_only","anti_tip_required":True}})
 return o


def _repaired_bbox(f,form,dv):
 """Planning bbox (cm) at default parameters for the forms rebuilt in repair round 4, computed
 from the same constants as the geometry; None keeps the generic envelope."""
 if (f,form)==("kitchen_island","cooktop"):
  w,d,h=dv["width"],dv["depth"],dv["height"]
  return [-w/2,-d/2,0],[w/2,d/2,round(h+.72,3)]      # hob glass +0.6, printed ring tube +0.12
 if (f,form)==("kitchen_faucet","pullout"):
  h,reach=dv["height"],dv["reach"]
  zb=h*.45;a=math.radians(25)
  xmax=3.4+9*math.cos(a)+.65*math.sin(a)             # lever tip
  return [-3.4,round(-reach-2.15,3),0],[round(xmax,3),3.4,h]
 return None


def install(register):
 specs=[
 ("kitchen_base","door",kitchen_base_door,{"width":number("width",60,45,90,"Base cabinet width"),"depth":number("depth",60,50,70,"Base cabinet depth"),"height":number("height",87,75,95,"Base cabinet height"),"carcass":choice("oak",("oak","walnut","lacquer_cream"),"Carcass material"),"door":choice("lacquer_cream",("lacquer_cream","oak","walnut"),"Door material")},"floor","storage","Base kitchen cabinet with door, hinges, toe kick and internal shelf"),
 ("kitchen_faucet","pullout",kitchen_faucet_pullout,{"height":number("height",42,30,55,"Faucet top height"),"reach":number("reach",23,16,32,"Pullout spout reach"),"finish":choice("stainless",("stainless","metal_dark"),"Faucet finish")},"countertop","plumbing","Deck-mounted pullout kitchen faucet with gooseneck and separate spray head"),
 ("kitchen_island","cooktop",kitchen_island_cooktop,{"width":number("width",180,140,240,"Island width"),"depth":number("depth",95,75,115,"Island depth"),"height":number("height",92,85,100,"Worktop height"),"cabinet":choice("oak",("oak","walnut","lacquer_cream"),"Island base"),"top":choice("marble_white",("marble_white","oak","walnut"),"Worktop")},"floor","kitchen","Kitchen island with induction rings, drawers, shelves and worktop"),
 ("kitchen_sink","single_bowl",kitchen_sink_single_bowl,{"width":number("width",58,45,85,"Sink outer width"),"depth":number("depth",48,38,58,"Sink outer depth"),"bowl_depth":number("bowl_depth",20,15,28,"Sink bowl depth"),"finish":choice("stainless",("stainless","metal_dark"),"Sink material")},"countertop","plumbing","Open top single bowl sink with real walls, drain and flange"),
 ("kitchen_tall","appliance",kitchen_tall_appliance,{"width":number("width",65,55,85,"Appliance tower width"),"depth":number("depth",62,55,75,"Appliance tower depth"),"height":number("height",215,190,240,"Tower height"),"body":choice("oak",("oak","walnut","lacquer_cream"),"Cabinet finish")},"floor","kitchen","Full-height kitchen oven and microwave tower with distinct controls and glazing"),
 ]
 for f,form,fn,p,mount,role,desc in specs:
  defaults={k:v["default"] for k,v in p.items()}
  # Metadata bbox is an initial planning envelope; actual bbox is recomputed from Blender mesh.
  w=defaults.get("width",defaults.get("reach",25)*2);d=defaults.get("depth",defaults.get("reach",25)*2);h=defaults.get("height",35)
  bb={"min":[-w/2,-d/2,0],"max":[w/2,d/2,h],"size":[w,d,h]}
  rb=_repaired_bbox(f,form,defaults)
  if rb:
   lo,hi=rb;bb={"min":lo,"max":hi,"size":[round(hi[i]-lo[i],3) for i in range(3)]}
  md={"bbox_cm":bb,"mount":mount,"role":role,"clearance_cm":{"front":60,"behind":5},"support_surfaces":[],"description":desc}
  register(f,form,fn,p,md,[{"relation":mount,"description":"Illustrative non-engineered kitchen component; verify clearance and installation."}],catalog_label_params=[k for k in ("width","height","finish") if k in p])

