"""Click-clack two-seat sleeper in sofa position: a wooden box chassis on four square legs, a
tufted seat mattress lying on the chassis, a tufted back mattress whose lower end is seated in
the chassis at the hinge line and reclines at back_angle, and two upholstered arms bolted to
the chassis ends. Folding the back flat (back_angle -> 90) gives the bed.

2026-11-18 repair r11 (review: back tilted and hovering above the seat on tiny hinge blocks;
arms floating as separate panels with gaps; flat untextured slabs; thin stick legs; arms not
connected): the back now starts inside the chassis directly behind the seat and leans back
from there, with hinge axles between back and arms; the arms are full-height upholstered blocks
overlapping the chassis ends; seat and back carry button tufting and a sewn border welt in a
Form-local coarser-weave version of the chosen fabric; the legs are square tapered-look posts.
"""
import math
from interior_engine.catalog.modeling import root,cube,soft,cylinder,tapered_leg
from interior_engine.catalog.registry import number,choice
from interior_engine.catalog.items._casework import set_dynamic
from interior_engine.catalog.items.tableware import material_variant

Q=math.pi/2


WOOD={"walnut":("#3D2818","#A0734F"),"oak":("#97693F","#E0BC8A"),"dark_wood":("#24271F","#62644F")}


def _heather(c):
 """r17: woven upholstery that reads as cloth, not as a checker grid: the stock thread weave is
 kept at its real (sub-millimetre) pitch but only lightly weighted into the colour, while a soft
 heathered slub mottle (~4-10 cm, many octaves) carries most of the colour variation; the weave
 stays in the bump at a moderate strength, so there is no high-contrast grid to alias into moire."""
 import bpy
 key="sofa_bed_%s_heather_r17"%c
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant(c,key)
 if fresh:
  nt=m.node_tree;ns=nt.nodes;lk=nt.links
  for n in list(ns):
   if n.type=="BUMP":n.inputs["Strength"].default_value=.32
  cr=next((n for n in ns if n.type=="VALTORGB"),None)
  geo=next((n for n in ns if n.type=="NEW_GEOMETRY"),None)
  if cr is not None and geo is not None and cr.inputs["Fac"].links:
   src=cr.inputs["Fac"].links[0].from_socket
   hn=ns.new("ShaderNodeTexNoise");hn.inputs["Scale"].default_value=34.0
   hn.inputs["Detail"].default_value=8.0;hn.inputs["Roughness"].default_value=.58
   lk.new(geo.outputs["Position"],hn.inputs["Vector"])
   m1=ns.new("ShaderNodeMath");m1.operation="MULTIPLY_ADD"
   lk.new(src,m1.inputs[0]);m1.inputs[1].default_value=.26;m1.inputs[2].default_value=.1
   m2=ns.new("ShaderNodeMath");m2.operation="MULTIPLY_ADD"
   lk.new(hn.outputs["Fac"],m2.inputs[0]);m2.inputs[1].default_value=.34
   lk.new(m1.outputs[0],m2.inputs[2])
   lk.new(m2.outputs[0],cr.inputs["Fac"])
 return key


def _tweed(c):
 """r19 (review: the r17 heather was a cloudy low-frequency mottle that read as a noise
 placeholder): a fine woven upholstery. No feature larger than ~2 cm: the stock thread weave
 carries a fair share of the colour, plus horizontal weft slubs (yarn streaks ~2 cm long and
 ~2-3 mm wide, a stretched noise) and fine heather flecks (~3 mm) of lighter and darker yarn.
 Each fine term is contrast-stretched (map range) so it shows as yarn structure, not as fog."""
 import bpy
 key="sofa_bed_%s_tweed_r19"%c
 fresh=bpy.data.materials.get("Interior/"+key) is None
 m=material_variant(c,key)
 if fresh:
  nt=m.node_tree;ns=nt.nodes;lk=nt.links
  for n in list(ns):
   if n.type=="BUMP":n.inputs["Strength"].default_value=.42
  cr=next((n for n in ns if n.type=="VALTORGB"),None)
  geo=next((n for n in ns if n.type=="NEW_GEOMETRY"),None)
  if cr is not None and geo is not None and cr.inputs["Fac"].links:
   src=cr.inputs["Fac"].links[0].from_socket
   def fine(stretch,scale,lo,hi,detail):
    v=ns.new("ShaderNodeVectorMath");v.operation="MULTIPLY";v.inputs[1].default_value=stretch
    lk.new(geo.outputs["Position"],v.inputs[0])
    nz=ns.new("ShaderNodeTexNoise");nz.inputs["Scale"].default_value=scale
    nz.inputs["Detail"].default_value=detail;nz.inputs["Roughness"].default_value=.5
    lk.new(v.outputs["Vector"],nz.inputs["Vector"])
    mr=ns.new("ShaderNodeMapRange");mr.inputs["From Min"].default_value=lo;mr.inputs["From Max"].default_value=hi
    mr.clamp=True;lk.new(nz.outputs["Fac"],mr.inputs["Value"])
    return mr.outputs["Result"]
   slub=fine((1.0,9.0,9.0),48.0,.50,.68,2.0)     # weft slubs: ~2 cm x 2.5 mm streaks
   fleck=fine((1.0,1.0,1.0),330.0,.36,.64,1.0)   # heather flecks: ~3 mm
   a=ns.new("ShaderNodeMath");a.operation="MULTIPLY_ADD"
   lk.new(src,a.inputs[0]);a.inputs[1].default_value=.42;a.inputs[2].default_value=.12
   b=ns.new("ShaderNodeMath");b.operation="MULTIPLY_ADD"
   lk.new(slub,b.inputs[0]);b.inputs[1].default_value=.20;lk.new(a.outputs[0],b.inputs[2])
   e=ns.new("ShaderNodeMath");e.operation="MULTIPLY_ADD"
   lk.new(fleck,e.inputs[0]);e.inputs[1].default_value=.24;lk.new(b.outputs[0],e.inputs[2])
   lk.new(e.outputs[0],cr.inputs["Fac"])
 return key


def _wood(f):
 """r17: Form-local walnut / oak / dark wood with a wider figure ramp so the grain reads at
 catalog scale (same procedural graph and bake path as the stock wood)."""
 key="sofa_bed_%s_figured_r17"%f
 material_variant(f,key,ramp=WOOD.get(f,WOOD["walnut"]))
 return key


def _quilted_mattress(o,part,W,D,H,n,crown,mapper,loc,rx,mat,r=4.0,gd=2.4,gw=2.3):
 """r22: ONE closed mattress body (W wide, D long, H thick) whose +h face carries n channels:
 each channel is crowned (+crown) and the channels are separated by sewn grooves gd deep formed
 in the same surface. All edges have an r roundover; the -h face is flat. mapper maps local
 (x along W, s along D, h through H) to object axes; loc / rx place the object."""
 import bpy,bmesh
 from interior_engine.catalog.modeling import attach
 from interior_engine.materials.pbr import create
 def axis(half,step_in,step_out):
  pts=[];v=-half
  while v<half-1e-6:
   pts.append(v);v+=step_in if (v<-half+r or v>half-r-1e-6) else step_out
  while pts and pts[-1]>half-.25:pts.pop()
  pts.append(half);return pts
 xs=axis(W/2,.5,.6);ss=axis(D/2,.5,3.0)
 pitch=W/n
 def surf(x,sv):
  qx=max(0.0,r-(W/2-abs(x)));qy=max(0.0,r-(D/2-abs(sv)))
  q=min(r,math.hypot(qx,qy));drop=r-math.sqrt(max(0.0,r*r-q*q))
  u=(x+W/2)/pitch;fr=u-math.floor(u)
  cr=crown*math.sin(math.pi*min(1.0,max(0.0,fr)))
  dx=min(fr,1-fr)*pitch;k=round(u)
  gv=gd*math.cos(math.pi*dx/(2*gw))**2 if (dx<gw and 0<k<n) else 0.0
  fade=1-.55*drop/r
  return H/2-drop+(cr-gv)*fade,-H/2+drop
 nx,ny=len(xs),len(ss);verts=[];top={};bot={}
 for i,x in enumerate(xs):
  for j,sv in enumerate(ss):
   zt,zb=surf(x,sv)
   top[i,j]=len(verts);verts.append(mapper(x,sv,zt))
   bot[i,j]=len(verts);verts.append(mapper(x,sv,zb))
 faces=[]
 for i in range(nx-1):
  for j in range(ny-1):
   faces.append((top[i,j],top[i+1,j],top[i+1,j+1],top[i,j+1]))
   faces.append((bot[i,j],bot[i,j+1],bot[i+1,j+1],bot[i+1,j]))
 ring=[(i,0) for i in range(nx-1)]+[(nx-1,j) for j in range(ny-1)]+[(i,ny-1) for i in range(nx-1,0,-1)]+[(0,j) for j in range(ny-1,0,-1)]
 for k in range(len(ring)):
  a,b=ring[k],ring[(k+1)%len(ring)]
  faces.append((top[a],bot[a],bot[b],top[b]))
 me=bpy.data.meshes.new(part);me.from_pydata([(v[0]/100,v[1]/100,v[2]/100) for v in verts],[],faces)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 me.update()
 ob=bpy.data.objects.new(part,me);bpy.context.collection.objects.link(ob);attach(ob,o,part)
 ob.location=tuple(v/100 for v in loc);ob.rotation_euler[0]=rx
 me.materials.append(create(mat))
 for poly in me.polygons:poly.use_smooth=True
 ob.modifiers.new("weighted_normals","WEIGHTED_NORMAL")
 return ob


def clickclack(p):
 # 2026-11-19 repair r17 (review: checker/moire fabric; thin seat strips over a recessed sleep
 # band; flat back panel with a proud top rail and dark tuft dots; hard boxy arms with an inset
 # panel; plain flat walnut box and skirt with square legs):
 # - heathered upholstery (weave only in the bump and lightly in the colour) -> no moire;
 # - the seat is three full-loft (17 cm) mattress sections whose deep roundovers meet in soft
 #   channel grooves; no base band, no welts, no buttons;
 # - the back is three matching full-thickness sections on a slightly narrower back core whose
 #   plain rear face is the click-clack cover; the seat tucks into the back at the hinge line;
 # - arms are softly rounded (6 cm) pads on the side rails, hinge hardware kept small in the gap;
 # - the chassis is an open walnut frame: rails with a reveal between side and front/back rails,
 #   a recessed deck, figured wood and round tapered legs.
 o=root("sofa_bed_clickclack");w=p["width"];d=p["depth"];seat=p["seat_height"];a=math.radians(p["back_angle"]);c=p["fabric"]
 fab=_tweed(c);f=_wood(p["frame"])
 sa,ca=math.sin(a),math.cos(a)
 # r20 (review: read as an ordinary 3+3-cushion sofa; tall 13 cm arms boxing in a short bed;
 # back cushions draped over a separate rear panel; hinge hardware hidden; panel slivers):
 # - ONE continuous seat mattress and ONE continuous back mattress (the click_clack_back);
 # - slim, low soft arms (8 cm, top 10 cm above the seat) that stop ahead of the hinge line, so
 #   the mattresses run 2 x 8 cm longer and the side hinge brackets are exposed;
 # - no separate rear panel: the back mattress's own finished rear face rises straight out of
 #   the frame's rear rail (the frame rear is placed where that face crosses the rail top);
 # - a visible steel click-clack bracket on each end: base plate bolted to the deck, back strap
 #   on the back mattress end, ratchet disc and pivot bolt at the hinge.
 # r21 (review: arms stopped halfway back leaving bare deck and fully exposed black hinge
 # plates; thin arms gapped from the seat; backrest a plain slab):
 # - full-depth 13 cm upholstered arms from the seat front to the frame rear, sitting tight
 #   (3 mm) against the mattress ends, so no deck shows and the hinge hardware is concealed;
 # - the hinge mechanism lives between arm and mattress; only the pivot pin shows, as a small
 #   metal cap and bolt on each arm's outer face at the true pivot point;
 # - seat and back are continuous mattresses with a vertically channel-quilted top layer.
 # r22 (review: pivot cap on the arm's outer face, not connected to the back; 13 cm arms left a
 # ~156 cm bed; channels stacked on a separate panel showed a doubled outline; the seat read as
 # 7 pads on a second slab):
 # - slim 6 cm soft arms -> the mattresses are ~171 cm long (the most the 185 cm width allows
 #   while keeping the contract's soft arms);
 # - seat and back are each ONE mattress body whose quilted face has the channel grooves formed
 #   in it (_quilted_mattress), no stacked layers;
 # - the arms stop at the back's front face; behind them the real click-clack mechanism shows on
 #   each mattress end: a steel seat plate along the seat end, a back plate on the back end and a
 #   ratchet disc + pivot bolt joining them at the hinge point.
 # r27 (review: 6 cm flat slab arms stopping at y=16 left the deck corner and side rail bare and
 # the hinge plates / ratchet exposed in the gap; square arm tops with no upholstery softness):
 # - the arms are the adjustable (fold-flat) pillow arms of real click-clack sofa beds: one
 #   plump upholstered body each (7.5 cm, rounded all round, outer face crowned), running the
 #   full frame depth from the seat front to the rear rail, tucked 2 cm into the rail/deck;
 # - the click-clack hinge plates, ratchet and pivot now sit in the arm/mattress joint, fully
 #   shrouded by the full-depth arm (no bare deck, no exposed hardware).
 at=7.5;xo=w/2-.4;xi=xo-at;g=.5         # arm thickness, arm outer / inner face, arm gap
 zc0,zc1=seat-29.0,seat-16.0            # frame rails bottom / top (14 / 27 cm at defaults)
 sd=d*.62;yf=-d/2;sr=yf+sd              # seat depth, front, rear
 t=18.0;L=d*.64;by,bz=sr-3,zc1-2
 cy=by+t/2*ca+L/2*sa;cz=bz-t/2*sa+L/2*ca
 def on_back(lx,ly,lz):return (lx,cy+ly*ca+lz*sa,cz-ly*sa+lz*ca)
 lz_c=(zc1-cz+t/2*sa)/ca                # back-local z where the rear face crosses the rail top
 yr=on_back(0,t/2,lz_c)[1]+.6           # frame rear: rail top meets the back's rear face
 rt=3.5;fy0=yf+2.0                      # rail thickness, frame front face
 # ---- open walnut frame: full-depth side rails, front/rear rails set 4 mm lower (reveal)
 for side,s in (("left",-1),("right",1)):
  cube(o,"frame_side_rail_"+side,(rt,yr-fy0,zc1-zc0),(s*(w/2-rt/2),(fy0+yr)/2,(zc0+zc1)/2),f,8)
 rl=w-2*rt+.6
 cube(o,"frame_front_rail",(rl,rt,zc1-zc0-.8),(0,fy0+rt/2,(zc0+zc1)/2),f,8)
 cube(o,"frame_rear_rail",(rl,rt,zc1-zc0),(0,yr-rt/2,(zc0+zc1)/2),f,8)
 cube(o,"frame_centre_stretcher",(4,yr-fy0-2*rt+.6,8),(0,(fy0+yr)/2,zc0+4.4),f,4)
 cube(o,"slatted_deck",(w-2*rt+.6,yr-fy0-2*rt+.6,2),(0,(fy0+yr)/2,zc1-1.6),f,3)
 lx=w/2-4.5
 for i,x in enumerate((-lx,0.0,lx)):
  for j,y in enumerate((fy0+4.5,yr-4.5)):
   if x!=0.0:cube(o,"corner_block_%d_%d"%(i,j),(8,8,8),(math.copysign(w/2-rt-3.6,x),y+(2.7 if j==0 else -2.7),zc0+4.4),f,3)
   tapered_leg(o,"leg_%d_%d"%(i,j),5.6,3.4,zc0+1.0,(x,y,(zc0+1.0)/2),f,20)
 # ---- ONE channel-quilted seat mattress lying on the deck (crown peaks at seat height)
 sw=2*(xi-g);zs0=zc1-1.0;sdd=sd+2.5;nch=7;crown=.9
 hs=seat-zs0-crown
 _quilted_mattress(o,"front_sleep_seat",sw,sdd,hs,nch,crown,lambda x,s_,h:(x,s_,h),(0,yf+sdd/2,zs0+hs/2),0.0,fab)
 # ---- ONE channel-quilted back mattress: quilted face forward (-ly), plain finished rear face
 hb=17.2;lyc=t/2-hb/2
 _quilted_mattress(o,"click_clack_back",sw,L,hb,nch,crown,lambda x,s_,h:(x,-h,s_),on_back(0,lyc,0),-a,fab)
 # ---- slim soft arms on the side rails, from the seat front back to the back's front face
 ya0=yf+.5;za0=zc1-2.0;za1=seat+17
 ply=lyc+.6
 plz=((seat-10.0)-cz+ply*sa)/ca         # pivot on the back end, at seat-plate height
 _,hy,hz=on_back(0,ply,plz)
 ya1=yr-.3                              # r27: full-depth arm, ends flush with the rear rail
 ah=za1-za0;ad=ya1-ya0;ayc=(ya0+ya1)/2;azc=(za0+za1)/2
 for s,side in ((-1,"left"),(1,"right")):
  xc=s*(xo-at/2-.35)                  # crowned outer face peaks at x=+-(w/2-.35), inside the frame
  # pillow arm: W = height (z), D = depth (y), H = thickness (x, +h = outward, crowned)
  _quilted_mattress(o,"soft_side_arm_"+side,ah,ad,at,1,.4,
   (lambda x,s_,h,s=s:(s*h,s_,x)),(xc,ayc,azc),0.0,fab,r=3.4)
 # ---- click-clack mechanism on each mattress end, exposed behind the arm
 hm=p["hinge"]
 for side,s in (("left",-1),("right",1)):
  xp=s*(sw/2+.15)
  cube(o,"clickclack_seat_plate_"+side,(.4,26.0,4.0),(xp,hy-12.0,hz),hm,1)
  bp=cube(o,"clickclack_back_plate_"+side,(.4,4.0,18.0),on_back(xp,ply,plz+7.0),hm,1);bp.rotation_euler[0]=-a
  h=cylinder(o,"hinge_ratchet_disc_"+side,2.6,.5,(s*(sw/2+.55),hy,hz),hm,40,1.0);h.rotation_euler[1]=Q
  bt=cylinder(o,"hinge_pivot_bolt_"+side,1.0,.6,(s*(sw/2+.9),hy,hz),"stainless",24,.4);bt.rotation_euler[1]=Q
  for k,(sx,sy,sz) in enumerate(((xp,hy-7.5,hz),on_back(xp,ply,plz+6.0),on_back(xp,ply,plz+13.0))):
   sc=cylinder(o,"clickclack_screw_%s_%d"%(side,k),.45,.3,(s*(sw/2+.4),sy,sz),"stainless",16,.3);sc.rotation_euler[1]=Q
 set_dynamic(o,support_surfaces=[{"name":"seat","kind":"seat","surface_height_cm":seat,"size_cm":[sw-8,sd-8],"center_cm":[0,yf+sd/2-2,seat],"max_load_kg":170}],component_rules={"fixed_parts":["frame_side_rail_left","frame_side_rail_right","front_sleep_seat","click_clack_back"],"reposition_supports":["hinge_ratchet_disc_left","hinge_ratchet_disc_right"],"material_slots":{"upholstery":"fabric","chassis":"wood","hinges":"metal"},"anchor_rules":{"folding_mechanism_not_certified":True}})
 return o
def install(register):
 p={"width":number("width",185,155,215,"Full sofa-bed outside width"),"depth":number("depth",94,85,108,"Seat and back assembly depth"),"seat_height":number("seat_height",43,40,49,"Sofa seat deck height"),"back_angle":number("back_angle",17,5,45,"Static back recline from vertical"),"frame":choice("walnut",("walnut","oak","dark_wood"),"Box chassis"),"fabric":choice("sofa_fabric",("sofa_fabric","linen_oat","fabric_clay"),"Independent soft modules"),"hinge":choice("metal_dark",("metal_dark","stainless"),"Clickclack hinge metal")}
 p["back_angle"]["unit"]="degrees"
 # bbox measured from the r22 preview build at the defaults (frame rails x=+-92.5, seat front
 # y=-47.0, back mattress rear-top roll y=42.02 / z=81.34).
 md={"bbox_cm":{"min":[-92.5,-47.0,0],"max":[92.5,42.02,81.34],"size":[185,89.02,81.34]},"mount":"floor","role":"sleeping","clearance_cm":{"front":110,"behind":75,"side":50},"support_surfaces":[],"description":"Reclining sofa bed with two independent upholstered modules, frame, real side hinge pins and soft arms. Geometry illustrates click-clack folding positions."}
 register("sofa_bed","clickclack",clickclack,p,md,[{"relation":"floor","description":"Requires substantial front and rear clearance when converted for sleeping."}],catalog_label_params=["width","back_angle","fabric"])
