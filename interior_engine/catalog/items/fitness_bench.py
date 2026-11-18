"""Adjustable exercise bench with back and seat pads on real steel braces and pivot axes."""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder,line
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic

# Round-10 repair: pads are gym vinyl in the chosen colour (fabric weave is sub-millimetre and read
# as flat plastic), finished with charcoal piping and stitched panel seams.
_VINYL={"fabric_ink":("#33404F","#4A5A6E"),"fabric_clay":("#8F4E3A","#AA6650"),"sofa_fabric":("#5F6E57","#788870")}


def _rrect(cx,cy,hx,hy,r,steps=4):
 """Closed rounded-rectangle loop (plan coordinates), first point repeated at the end."""
 pts=[]
 for (sx,sy,a0) in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  ox=cx+sx*(hx-r);oy=cy+sy*(hy-r)
  for k in range(steps+1):
   a=math.radians(a0+90*k/steps);pts.append((ox+r*math.cos(a),oy+r*math.sin(a)))
 return pts+[pts[0]]


def adjustable(p):
 o=root("fitness_bench_adjustable");l=p["length"];w=p["width"];h=p["height"];th=math.radians(p["recline_deg"]);f=p["metal"];cloth=p["padding"]
 from interior_engine.catalog.items.tableware import material_variant,use_material
 pad=material_variant("vinyl_charcoal","fitness_vinyl_"+cloth+"_r12",ramp=_VINYL[cloth],rough=.36,bump_strength=.38)
 # Round-12: semi-gloss black powder coat with visible sheen instead of flat matte grey.
 from interior_engine.materials.pbr import create
 fm=material_variant("metal_dark","fitness_frame_powdercoat_r12",color="#2A2C30",rough=.26) if f=="metal_dark" else create(f)
 piping="vinyl_charcoal"
 T=7.6                      # pad thickness
 zbt=h-10                   # top of the lengthwise beam
 yp=l*.156;zp=h-9           # recline pivot (hinge pin axis)
 yF=l/2-14                  # foot / upright stations
 # --- base: two cross feet with rubber pads and end caps, uprights with side gussets
 for sy,n in ((-1,"front"),(1,"rear")):
  y=sy*yF
  cube(o,"standing_foot_"+n,(w+14,7,6),(0,y,4),f,1.2)
  for sx in (-1,1):
   cube(o,"rubber_pad_%s_%d"%(n,sx),(7,8,1.2),(sx*(w/2+2),y,.6),"rubber_black",.4)
   cube(o,"foot_end_cap_%s_%d"%(n,sx),(1.2,7.6,6.4),(sx*(w/2+7.2),y,4),"rubber_black",.4)
   line(o,"upright_gusset_%s_%d"%(n,sx),[(sx*(w/2-1),y,6.8),(sx*3.3,y,20)],14,f)
  cube(o,"vertical_support_"+n,(7,7,zbt-7-6+.4),(0,y,(6.8+zbt-6.8)/2),f,1)
  # weld collars where the upright meets the foot and the beam, bolts through the foot face
  cube(o,"weld_collar_low_"+n,(8.0,8.0,1.0),(0,y,7.3),f,.4)
  cube(o,"weld_collar_high_"+n,(8.0,8.0,1.0),(0,y,zbt-7.4),f,.4)
  for sx in (-1,1):
   bt=cylinder(o,"foot_bolt_%s_%d"%(n,sx),.8,.5,(sx*(w/2-1),y+sy*3.65,4),"stainless",6,.1);bt.rotation_euler[0]=math.pi/2
 y0=-(l/2-9);y1=l/2-7
 cube(o,"main_lengthwise_frame",(8,y1-y0,7),(0,(y0+y1)/2,zbt-3.5),f,1.4)
 for y in (y0-.5,y1+.5):cube(o,"beam_end_cap_%d"%(y>0),(8.4,1.2,7.4),(0,y,zbt-3.5),"rubber_black",.4)
 # --- seat: steel mount plate, seat board, vinyl pad with top piping
 ys0=yp+(T+1.3)*math.sin(th)+.5;ys1=l/2-3;sl=ys1-ys0;yc=(ys0+ys1)/2
 cube(o,"seat_mount_plate",(10,sl-8,1.2),(0,yc,zbt+.55),f,.4)
 cube(o,"seat_board",(w-6,sl-2,1.4),(0,yc,h-T-.7),"dark_wood",.4)
 use_material(soft(o,"flat_fitness_seat",(w,sl,T),(0,yc,h-T/2),"vinyl_charcoal",3),pad)
 r=min(3,T/3);e=r*(1-math.sin(math.radians(60)));zo=r*(1-math.cos(math.radians(60)))
 line(o,"seat_piping",[(x,y,h-zo) for x,y in _rrect(0,yc,w/2-e,sl/2-e,r-e)],5,piping)
 # --- back: rotates about the pivot; local (u along the pad away from the pivot, v up normal)
 def W(u,v):return (yp-u*math.cos(th)+v*math.sin(th),zp+u*math.sin(th)+v*math.cos(th))
 def back_box(part,size_x,u0,u1,v0,v1,mat,bev,soft_round=None,x=0):
  cy,cz=W((u0+u1)/2,(v0+v1)/2)
  if soft_round:ob=use_material(soft(o,part,(size_x,u1-u0,v1-v0),(x,cy,cz),"vinyl_charcoal",soft_round),mat)
  else:ob=cube(o,part,(size_x,u1-u0,v1-v0),(x,cy,cz),mat,bev)
  ob.rotation_euler[0]=-th;return ob
 Lb=l*.61
 back_box("back_pivot_lug",6,-1.5,5,-2.6,.4,f,.4)
 back_box("back_frame_channel",6,4,Lb*.78,-2.6,.2,f,.5)
 back_box("back_board",w-6,1,Lb-2,0,1.4,"dark_wood",.4)
 back_box("inclined_long_back",w,0,Lb,1.3,1.3+T,pad,0,3)
 vt=1.3+T
 loop=[(x,u) for x,u in _rrect(0,Lb/2,w/2-e,Lb/2-e,r-e)]
 line(o,"back_piping",[(x,)+W(u,vt-zo) for x,u in loop],5,piping)
 for i,u in enumerate((Lb*.34,Lb*.67)):
  line(o,"back_panel_seam_%d"%i,[(x,)+W(u,vt-.05) for x in (-w/2+r,w/2-r)],3.5,piping)
 # --- recline hinge: clevis plates welded to the beam, pin through the back lug
 for s,side in ((-1,"left"),(1,"right")):
  cube(o,"recline_hinge_"+side,(1.2,9,8.6),(s*4.5,yp,zp-2.7),f,.4)
 pin=cylinder(o,"recline_hinge_pin",1.0,11,(0,yp,zp),"stainless",24,.3);pin.rotation_euler[1]=math.pi/2
 for s in (-1,1):
  nut=cylinder(o,"recline_pin_nut_%d"%s,1.4,.6,(s*5.4,yp,zp),"stainless",6,.1);nut.rotation_euler[1]=math.pi/2
  for k,dy in enumerate((-2.8,2.8)):
   bb=cylinder(o,"hinge_plate_bolt_%d_%d"%(s,k),.75,.5,(s*5.25,yp+dy,zp-4.6),"stainless",6,.1);bb.rotation_euler[1]=math.pi/2
 # --- ladder adjustment: strut from a crossbar under the back down to a roller between beam teeth
 ua=Lb*.51;ya,za=W(ua,-3.6)
 zr=zbt+1.75;L0=16.3;dz=za-zr
 if th>math.radians(8) and dz>0:
  yr=ya-math.sqrt(max(L0*L0-dz*dz,16.0))
  # ratchet bracket: two clevis plates welded under the back channel carry the crossbar
  for s in (-1,1):
   back_box("ratchet_bracket_%d"%s,.8,ua-3.2,ua+3.2,-5.4,-1.0,f,.3,x=s*3.4)
  bar=cylinder(o,"strut_crossbar",1.2,10,(0,ya,za),f,24,.3);bar.rotation_euler[1]=math.pi/2
  rol=cylinder(o,"strut_roller",1.2,7,(0,yr,zr),"stainless",24,.3);rol.rotation_euler[1]=math.pi/2
  # square-tube strut from the roller up to the crossbar
  dy_=ya-yr;st=cube(o,"back_angle_strut",(3.0,math.hypot(dy_,dz)+1.6,3.0),(0,(ya+yr)/2,(za+zr)/2),f,.5)
  st.rotation_euler[0]=math.atan2(dz,dy_)
 else:
  yr=-l*.23
 # toothed ladder rack bolted on the beam: the roller sits between the first two teeth
 cube(o,"ladder_rack_plate",(7,26,.6),(0,yr+5,zbt+.25),f,.3)
 for i,dy in enumerate((-5,5,15)):
  cube(o,"ladder_adjustment_stop_%d"%i,(6,1.6,2.6),(0,yr+dy,zbt+1.5),f,.4)
 # powder-coat finish on every frame part
 for ch in o.children:
  if ch.data is not None and any(m is not None and m.name=="Interior/metal_dark" for m in ch.data.materials):
   use_material(ch,fm)
 set_dynamic(o,support_surfaces=[{"name":"weight_bench","kind":"seat","surface_height_cm":h,"size_cm":[w-5,l-15],"center_cm":[0,0,h],"max_load_kg":0}],component_rules={"fixed_parts":["main_lengthwise_frame","flat_fitness_seat","inclined_long_back"],"repeat_modules":["ladder_adjustment_stop_%d"%i for i in range(3)],"material_slots":{"chassis":"metal","pads":"fabric"},"anchor_rules":{"fitness_load_safety_certification":False}})
 return o
def install(register):
 p={"length":number("length",128,112,150,"Full exercise bench length"),"width":number("width",34,30,43,"Workout pad width"),"height":number("height",46,42,54,"Seat working height"),"recline_deg":number("recline_deg",22,0,55,"Back rest angle setting"),"metal":choice("metal_dark",("metal_dark","stainless"),"Structural tube finish"),"padding":choice("fabric_ink",("fabric_ink","fabric_clay","sofa_fabric"),"Separate fitness cushion")}
 p["recline_deg"]["unit"]="degrees"
 # Round-10: default-parameter bbox recomputed for the rebuilt frame (rubber end caps x, beam cap
 # to seat end y, rounded far corner of the 22 deg back pad z).
 md={"bbox_cm":{"min":[-24.8,-56.1,0],"max":[24.8,61,73.7],"size":[49.6,117.1,73.7]},"mount":"floor","role":"workstations","clearance_cm":{"front":90,"behind":75,"side":70},"support_surfaces":[],"description":"Fixed geometry adjustable back workout bench with reclining upholstery, chassis, pivots and ladder adjustment stops. Gym loading must be independently certified."}
 register("fitness_bench","adjustable",adjustable,p,md,[{"relation":"floor","description":"Exercise requires unoccupied surrounding space and engineer-approved equipment rating."}],catalog_label_params=["length","recline_deg","padding"])
